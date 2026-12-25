/** Loads the cleaned GLB cars (tools/assets/vehicles) and turns them into ModelDefs. */
import * as THREE from 'three';
import { loadGLB, loadTexture } from '../core/assets.ts';
import type { VehicleSpec } from '../core/types.ts';
import { CH, Geo, M, tint, type Parts, type V } from './geo.ts';
import type { ModelDef, WheelStyle } from './models.ts';

interface Source { file: string; style: WheelStyle; seat?: V; livery?: ModelDef['livery']; extra?: (g: Geo, box: THREE.Box3) => void; blue?: boolean }
const bar = (g: Geo, y: number, z: number, w: number) => { g.box(0, y, z, w, .05, .28, M.dark, .02); g.box(-w * .27, y + .04, z, w * .42, .1, .25, { c: 0x2458e8, rough: .15, ch: CH.blueA }, .03); g.box(w * .27, y + .04, z, w * .42, .1, .25, { c: 0x2458e8, rough: .15, ch: CH.blueB }, .03); };
/** Simple seats, floor and dashboard for models that come without a cabin. */
const cabin = (g: Geo) => { const c = { c: 0x17181a, rough: .85 }, d = { c: 0x232528, rough: .8 }; g.box(0, .34, .35, 1.42, .05, 2.5, c); g.box(0, .62, -.78, 1.42, .3, .34, c, .06); for (const x of [-.38, .38]) { g.box(x, .4, .12, .5, .2, .52, d, .06); g.box(x, .56, .42, .5, .62, .14, d, .06); g.box(x, 1.17, .45, .24, .16, .09, d, .04); g.box(x * 1.85, .4, .3, .06, .52, 2.2, c); } g.box(0, .4, 1.08, 1.2, .2, .5, d, .06); g.box(0, .56, 1.34, 1.2, .46, .14, d, .06); };
export const GLB: Record<string, Source> = {
  hatchback: { file: 'hatchback', style: 'multi' }, sedan: { file: 'sedan', style: 'alloy' }, estate: { file: 'estate', style: 'multi' }, suv: { file: 'suv', style: 'alloy' }, ev: { file: 'ev', style: 'multi', extra: cabin }, sports: { file: 'sports', style: 'alloy' }, truck: { file: 'truck', style: 'truck', seat: [-.58, 1.22, -2.35] },
  delivery: { file: 'delivery', style: 'steel', seat: [-.48, .98, -1.1] }, van: { file: 'van', style: 'multi', seat: [-.46, .74, -.92] },
  taxi: { file: 'estate', style: 'multi', extra: (g, b) => g.box(0, b.max.y - .015, .05, .6, .14, .19, tint(M.sign, 0xffd76a), .04) },
  police: { file: 'estate', style: 'steel', livery: 'police', blue: true, extra: (g, b) => bar(g, b.max.y - .02, .05, 1.15) },
  ambulance: { file: 'delivery', style: 'steel', seat: [-.48, .98, -1.1], livery: 'ambulance', blue: true, extra: (g, b) => { bar(g, b.max.y - .06, -1.35, 1.4); bar(g, b.max.y - .03, b.max.z - .5, 1.3); } },
};
const box = new THREE.Box3();
export async function loadModel(spec: VehicleSpec, base: ModelDef): Promise<ModelDef | null> {
  const s = GLB[spec.id]; if (!s) return null; const [g, map] = await Promise.all([loadGLB(`models/vehicles/${s.file}.glb`), loadTexture('textures/vehicles/atlas.webp', { repeat: false })]);
  const lods: Parts[] = [], head: V[] = [], tail: V[] = []; let wheels: number[][] = []; g.scene.updateMatrixWorld(true);
  g.scene.traverse(o => {
    if (o.userData.wheels) wheels = o.userData.wheels; const n = /^(solid|glass)(\d)/.exec(o.name) ?? /^(solid|glass)(\d)/.exec(o.parent?.name ?? ''); if (!(o as THREE.Mesh).isMesh || !n) return;
    const src = (o as THREE.Mesh).geometry as THREE.BufferGeometry, p = src.attributes.position, pos = new Float32Array(p.count * 3), v = new THREE.Vector3(), geo = new THREE.BufferGeometry(), a = src.attributes;
    for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i).applyMatrix4(o.matrixWorld); pos[i * 3] = v.x; pos[i * 3 + 1] = v.y; pos[i * 3 + 2] = v.z; }
    geo.setAttribute('position', new THREE.BufferAttribute(pos, 3)); geo.setAttribute('normal', a.normal); geo.setAttribute('color', a.color); geo.setAttribute('_surf', a._surf); geo.setAttribute('uv', uvs(a.uv, src, map)); geo.setIndex(src.index); geo.computeBoundingSphere();
    const l = lods[+n[2]] ??= { solid: null, glass: null }; l[n[1] as 'solid' | 'glass'] = geo; if (n[0] !== 'solid0') return; geo.computeBoundingBox(); box.copy(geo.boundingBox!);
    for (const [ch, out] of [[CH.head, head], [CH.tail, tail]] as [number, V[]][]) for (const side of [-1, 1]) { let x = 0, y = 0, z = 0, k = 0; for (let i = 0; i < p.count; i++) if (Math.round(a._surf.getW(i) * 16) === ch && pos[i * 3] * side > .2) { x += pos[i * 3]; y += pos[i * 3 + 1]; z += pos[i * 3 + 2]; k++; } if (k) out.push([x / k, y / k, z / k + (ch === CH.head ? -.12 : .1)]); }
  });
  if (!lods[0]?.solid) return null; wheels.sort((a, b) => a[1] - b[1] || a[0] - b[0]); const front = wheels.slice(0, 2).sort((a, b) => a[0] - b[0]), rear = wheels.slice(2).sort((a, b) => a[0] - b[0]);
  const extra = s.extra ? (() => { const e = new Geo(); s.extra!(e, box); return e.build(40); })() : undefined;
  return { ...base, lods, map, livery: s.livery, extra, head: head.length ? head : base.head, tail: tail.length ? tail : base.tail, blue: s.blue && extra ? base.blue : undefined, seat: s.seat ?? [base.seat[0], Math.max(box.min.y + .06, Math.min(.98, box.max.y - 1.06)), base.seat[2]], wheels: [...front, ...rear].map((w, i) => ({ x: Math.sign(w[0]) * (Math.abs(w[0]) - .0), y: w[2], z: w[1], r: w[2], w: Math.min(w[3], spec.kind === 'truck' ? .5 : .24), steer: i < 2, style: s.style })) };
}
/** Texture v runs upwards here (loadTexture flips the image), and quantised UVs carry their own transform. */
function uvs(a: THREE.BufferAttribute | THREE.InterleavedBufferAttribute, _g: THREE.BufferGeometry, _t: THREE.Texture) { const o = new Float32Array(a.count * 2); for (let i = 0; i < a.count; i++) { o[i * 2] = a.getX(i); o[i * 2 + 1] = 1 - a.getY(i); } return new THREE.BufferAttribute(o, 2); }
