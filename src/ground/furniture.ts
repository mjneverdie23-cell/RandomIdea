/** Street furniture: simple procedural models, one instanced mesh per kind, refilled around the camera. Models face -z. */
import * as THREE from 'three';
import type { Ctx } from '../core/types.ts';
import type { Collider, Prop } from '../core/world.ts';
import { onRoad } from './build.ts';
import { FLAG } from '../core/roads.ts';
import type { Lamp, Streets } from './streets.ts';
import { Mesh3, type Cells, type V3 } from './structures.ts';

const PI = Math.PI;
const steel = (m: Mesh3, k = .3) => m.set(11, k, k * 1.02, k * 1.04), paint = (m: Mesh3, r: number, g: number, b: number) => m.set(11, r, g, b);
function post(m: Mesh3, x: number, z: number, h: number, r: number, n = 8) { m.lathe(x, 0, z, [[r * 1.7, 0], [r * 1.7, .25], [r, .4], [r * .8, h], [0, h]], n); }
function wheel(m: Mesh3, x: number, y: number, z: number, r: number) { const n = 12, p = (k: number): V3 => [x, y + Math.sin(k / n * PI * 2) * r, z + Math.cos(k / n * PI * 2) * r]; for (let i = 0; i < n; i++) m.bar(p(i), p(i + 1), .035); }
/** Bicycle along local z at (x,0,z). */
function bike(m: Mesh3, x: number, z: number, col: V3) {
  steel(m, .12); wheel(m, x, .34, z - .52, .33); wheel(m, x, .34, z + .52, .33); m.set(11, ...col); const b: V3 = [x, .32, z + .05], s: V3 = [x, .84, z + .22], h: V3 = [x, .86, z - .3], r: V3 = [x, .34, z + .52], f: V3 = [x, .34, z - .52];
  for (const [p, q] of [[b, s], [b, h], [s, h], [b, r], [s, r], [h, f]]) m.bar(p, q, .04); steel(m, .1); m.box(x, .88, z + .24, .06, .06, .13); m.bar([x - .26, .98, z - .3], [x + .26, .98, z - .3], .035); m.box(x, .84, z - .3, .02, .15, .02);
}
const ARMS: [number, number][] = [[17.2, 4.2], [20.4, 5.2], [23.4, 3.6]];
const MODELS: Record<string, (m: Mesh3) => void> = {
  lamp0(m) { m.set(11, .13); m.lathe(0, 0, 0, [[.17, 0], [.17, .12], [.11, .2], [.1, .8], [.06, .95], [.045, 3.45], [.08, 3.5], [.05, 3.55], [.05, 3.6]], 8); m.bar([-.28, 3.25, 0], [.28, 3.25, 0], .035); m.set(11, 1, .74, .42, 0, 2); m.lathe(0, 3.62, 0, [[.1, 0], [.17, .42]], 6); m.set(11, .13); m.lathe(0, 4.03, 0, [[.23, 0], [.14, .14], [.04, .2], [.03, .32], [0, .33]], 6); for (let i = 0; i < 6; i++) { const a = i / 6 * PI * 2; m.bar([Math.cos(a) * .1, 3.62, Math.sin(a) * .1], [Math.cos(a) * .175, 4.04, Math.sin(a) * .175], .02); } },
  lamp1(m) { steel(m, .5); post(m, 0, 0, 5.9, .07); m.bar([0, 5.8, 0], [0, 6, -.95], .06); steel(m, .35); m.box(0, 5.96, -1.2, .13, .09, .32); m.set(11, 1, .82, .56, 0, 2); m.box(0, 5.935, -1.22, .1, .03, .24); },
  lamp2(m) { steel(m, .52); post(m, 0, 0, 7.8, .09); m.bar([0, 7.7, 0], [0, 8, -1], .08); steel(m, .35); m.box(0, 7.95, -1.35, .17, .11, .42); m.set(11, 1, .86, .64, 0, 2); m.box(0, 7.92, -1.37, .13, .035, .32); },
  bench(m) { m.set(10, 1.05, .8, .55); for (const z of [-.18, -.04, .1]) m.box(0, .43, z, .85, .035, .055); for (const [y, z] of [[.6, .22], [.76, .26]]) m.box(0, y, z, .85, .1, .018); steel(m, .16); for (const x of [-.65, .65]) { m.bar([x, .02, -.22], [x, .43, -.18], .05); m.bar([x, .02, .24], [x, .43, .14], .05); m.bar([x, .4, .14], [x, .88, .28], .05); m.bar([x, .41, -.22], [x, .41, .16], .05); } },
  shelter(m) {
    steel(m, .26); for (const x of [-1.9, 0, 1.9]) m.box(x, 0, .62, .04, 2.35, .04); for (const x of [-1.9, 1.9]) m.box(x, 0, -.55, .04, 2.35, .04); m.box(0, 2.35, 0, 2.05, .1, .82); m.box(0, .08, .62, 1.9, .04, .02); m.box(0, 1.1, .62, 1.9, .03, .02);
    m.set(10, 1, .8, .56); m.box(-.4, .46, .38, .9, .045, .16); steel(m, .2); for (const x of [-1.1, .3]) m.box(x, 0, .38, .03, .46, .1); steel(m, .3); m.box(1.92, .35, 0, .07, 1.75, .52); m.set(11, .62, .68, .72, 0, 2); m.box(1.845, .45, 0, .012, 1.55, .45);
  },
  busstop(m) { steel(m, .5); post(m, 0, 0, 2.95, .035); for (const s of [-1, 1]) { const z = s * .022, w = s * .034; paint(m, .05, .19, .62); m.box(0, 2.3, z, .26, .62, .008); m.set(11, 2.4); m.box(0, 2.46, w, .17, .26, .003); paint(m, .05, .19, .62); m.box(0, 2.57, w * 1.12, .14, .09, .003); m.set(11, .1); for (const x of [-.09, .09]) m.box(x, 2.425, w, .03, .05, .003); } paint(m, 1.7, 1.7, 1.68); m.box(0, 1.25, 0, .17, .55, .02); },
  bollard(m) { m.set(11, .3, .3, .31); m.lathe(0, 0, 0, [[.09, 0], [.08, .8], [.095, .82], [.095, .9], [.04, .97], [0, .97]], 10); },
  mooring(m) { m.set(11, .16, .15, .15); m.lathe(0, 0, 0, [[.26, 0], [.26, .06], [.15, .1], [.14, .32], [.24, .42], [.22, .52], [0, .57]], 12); },
  bin(m) { paint(m, .16, .24, .18); m.lathe(0, .05, 0, [[.2, 0], [.24, .72], [.25, .74]], 12); steel(m, .3); m.lathe(0, .79, 0, [[.26, 0], [.26, .05], [.16, .16], [0, .19]], 12); m.set(11, .05); m.box(0, .62, -.22, .11, .09, .03); },
  recycling(m) { const c: V3[] = [[.16, .3, .2], [.18, .28, .42], [.5, .44, .16]]; for (let i = 0; i < 3; i++) { const x = (i - 1) * 1.35; m.set(11, ...c[i]); m.box(x, .08, 0, .62, 1.35, .58); m.set(11, c[i][0] * .7, c[i][1] * .7, c[i][2] * .7); m.box(x, 1.43, 0, .66, .12, .62); m.set(11, .06); m.box(x, 1.05, -.58, .22, .18, .02); m.set(11, 1.6); m.box(x, .7, -.585, .2, .22, .01); } },
  postbox(m) { steel(m, .35); m.box(0, 0, 0, .05, .75, .05); m.set(11, 1.15, .12, .09); m.box(0, .72, 0, .22, .58, .17); m.box(0, 1.3, 0, .24, .05, .2); m.set(11, .06); m.box(0, 1.16, -.17, .15, .03, .01); m.set(11, 1.9); m.box(0, .86, -.172, .1, .16, .004); },
  rack(m) { steel(m, .55); for (let i = 0; i < 6; i++) { const x = (i - 2.5) * .8; m.bar([x, 0, -.38], [x, .78, -.36], .045); m.bar([x, 0, .38], [x, .78, .36], .045); m.bar([x, .78, -.37], [x, .78, .37], .045); } },
  rackfull(m) { MODELS.rack(m); const c: V3[] = [[.12, .22, .4], [.5, .1, .1], [.1, .1, .11], [.65, .65, .62]]; [0, 1, 3, 4].forEach((i, k) => bike(m, (i - 2.5) * .8 + .12, (k % 2) * .16 - .05, c[k])); },
  citybike(m) { steel(m, .4); m.box(0, 0, -.62, 3.9, .05, .2); for (let i = 0; i < 10; i++) { const x = (i - 4.5) * .78; steel(m, .32); m.box(x, .05, -.62, .06, .72, .09); m.set(11, .1, .9, .4, 0, 3); m.box(x, .77, -.62, .03, .015, .04); if (i % 4 !== 2) bike(m, x, .1, [1.05, .38, .06]); } steel(m, .25); m.box(-4.5, 0, -.5, .28, 1.9, .06); m.set(11, .9, .45, .1, 0, 2); m.box(-4.5, 1.15, -.565, .22, .6, .008); },
  hydrant(m) { m.set(11, 1, .13, .08); m.lathe(0, 0, 0, [[.16, 0], [.16, .05], [.1, .07], [.1, .7], [.13, .72], [.13, .78], [.07, .88], [0, .9]], 10); m.bar([-.19, .52, 0], [.19, .52, 0], .1); m.box(0, .46, -.1, .05, .1, .08); },
  info(m) { m.set(10, .5, .4, .3); for (const x of [-.62, .62]) m.box(x, 0, 0, .05, 1.95, .05); m.box(0, 1.92, 0, .8, .07, .2); m.set(11, 1.5, 1.5, 1.42); m.box(0, .8, 0, .57, 1.02, .02); m.set(11, .4, .58, .42); m.box(-.14, 1.05, -.022, .36, .62, .004); m.set(11, .35, .5, .7); m.box(.36, 1.3, -.022, .13, .38, .004); m.set(11, .3); for (let i = 0; i < 4; i++) m.box(.36, .95 + i * .08, -.022, .13, .025, .004); },
  statue(m) {
    m.set(12, 1.05); m.box(0, 0, 0, .75, .25, .75); m.box(0, .25, 0, .55, 1.35, .55); m.set(11, 1); m.box(0, 1.6, 0, .63, .12, .63); m.set(11, .2, .27, .22);
    m.box(0, 1.72, 0, .33, .07, .3); for (const x of [-.12, .13]) { const z = x > 0 ? -.07 : .05; m.lathe(x, 1.78, z, [[.085, 0], [.075, .1], [.1, .45], [.13, .85]], 8); m.box(x, 1.79, z - .08, .06, .09, .15); }
    m.lathe(0, 2.5, 0, [[.27, -.12], [.23, .15], [.21, .32], [.26, .62], [.25, .78], [.1, .88], [.075, .95]], 12, .72); m.lathe(0, 3.4, -.02, [[.05, 0], [.11, .08], [.12, .18], [.08, .28], [0, .31]], 10, 1.1); m.lathe(0, 3.6, -.02, [[.2, 0], [.13, .03], [.12, .13], [0, .16]], 10);
    m.bar([-.27, 3.2, 0], [-.36, 2.85, -.02], .12); m.bar([-.36, 2.87, -.02], [-.22, 2.72, -.24], .1); m.bar([.27, 3.2, 0], [.37, 2.82, .03], .12); m.bar([.37, 2.84, .03], [.36, 2.5, -.06], .1);
  },
  bust(m) { m.set(12, 1.1); m.box(0, 0, 0, .42, .16, .42); m.box(0, .16, 0, .26, 1.3, .26); m.set(11, .22, .25, .2); m.lathe(0, 1.46, 0, [[.13, 0], [.12, .08], [.27, .2], [.25, .3], [.09, .38], [.075, .46]], 12, .7); m.lathe(0, 1.88, -.02, [[.06, 0], [.12, .09], [.135, .2], [.09, .31], [0, .35]], 12, 1.12); m.box(0, 2, -.18, .02, .07, .02); },
  sculpture(m) { m.set(12, 1); m.lathe(0, 0, 0, [[1, 0], [1, .3], [0, .3]], 16); m.set(11, .36, .27, .2); let p: V3 = [-.45, .3, 0]; for (let i = 1; i <= 14; i++) { const a = i / 14 * PI * 1.55, q: V3 = [-Math.cos(a) * .55 + .1, .3 + Math.sin(a * .62) * 2.1, Math.sin(a * 1.7) * .3]; m.bar(p, q, .3 - .012 * i, .26 - .01 * i); p = q; } },
  stone(m) { m.set(7, 1.3); m.lathe(0, -.1, 0, [[.42, 0], [.48, .25], [.4, .5], [.2, .62], [0, .65]], 8); },
  fountain(m) { m.set(12, 1.1); m.lathe(0, 0, 0, [[1.9, 0], [1.9, .5], [1.65, .5], [1.6, .2]], 20); m.set(11, .1, .16, .18); m.lathe(0, .36, 0, [[1.62, 0], [0, .001]], 20); m.set(12, .95); m.lathe(0, .1, 0, [[.4, 0], [.2, .3], [.16, .95], [.7, 1.1], [.74, 1.2], [.6, 1.18]], 14); m.set(11, 1.5, 1.7, 1.8); m.lathe(0, 1.1, 0, [[.03, 0], [.05, .8], [0, .85]], 6); for (let i = 0; i < 8; i++) { const a = i / 8 * PI * 2; m.bar([Math.cos(a) * .72, 1.25, Math.sin(a) * .72], [Math.cos(a) * .95, .4, Math.sin(a) * .95], .035); } },
  pole(m) { m.set(10, .62, .5, .4); m.lathe(0, -.3, 0, [[.14, 0], [.11, 8.8], [0, 8.8]], 8); m.box(0, 7.9, 0, .9, .12, .06); m.set(11, 1.6); for (const x of [-.75, 0, .75]) m.lathe(x, 8.02, 0, [[.04, 0], [.05, .14], [0, .16]], 6); },
  tower(m) {
    steel(m, .62); const w = (h: number) => 2.6 * (1 - Math.min(h, 21) / 25) + .55, L = [0, 5, 9.5, 13.5, 17, 20, 23, 26], P = (k: number, h: number): V3 => [[-1, 1, 1, -1][k & 3] * w(h), h, [-1, -1, 1, 1][k & 3] * w(h)];
    for (let i = 0; i + 1 < L.length; i++) for (let k = 0; k < 4; k++) { m.bar(P(k, L[i]), P(k, L[i + 1]), .16); m.bar(P(k, L[i]), P(k + 1, L[i + 1]), .08); m.bar(P(k + 1, L[i]), P(k, L[i + 1]), .08); m.bar(P(k, L[i + 1]), P(k + 1, L[i + 1]), .08); }
    for (const [h, r] of ARMS) for (const s of [-1, 1]) for (const z of [-.5, .5]) { m.bar([s * .6, h, z], [s * r, h, 0], .12); m.bar([s * .6, h + 1.1, z], [s * r, h, 0], .08); } m.set(11, .8, .9, .9); for (const [h, r] of ARMS) for (const s of [-1, 1]) m.box(s * r, h - 1.1, 0, .06, 1.1, .06);
  },
};
/** d = distance drawn, collider r or box [hx, hz], h = height, light = falls over when hit */
interface Spec { d: number; shadow?: boolean; r?: number; box?: [number, number]; h?: number; light?: boolean }
const SPEC: Record<string, Spec> = {
  lamp0: { d: 330, shadow: true, r: .13, h: 4 }, lamp1: { d: 420, shadow: true, r: .11, h: 6 }, lamp2: { d: 520, shadow: true, r: .13, h: 8 }, bench: { d: 130, shadow: true, box: [.85, .28], h: .9 }, shelter: { d: 260, shadow: true, box: [1.95, .12], h: 2.4 }, busstop: { d: 170, shadow: true, r: .06, h: 2.9, light: true },
  bollard: { d: 130, r: .1, h: .95 }, mooring: { d: 150, r: .2, h: .5 }, bin: { d: 130, shadow: true, r: .24, h: .95, light: true }, recycling: { d: 200, shadow: true, box: [2, .6], h: 1.5 }, postbox: { d: 130, r: .22, h: 1.3, light: true }, rack: { d: 130, box: [2.1, .4], h: .8 }, rackfull: { d: 130, shadow: true, box: [2.1, .75], h: 1 }, citybike: { d: 170, shadow: true, box: [3.9, .8], h: 1 },
  hydrant: { d: 130, r: .13, h: .9 }, info: { d: 150, shadow: true, box: [.68, .08], h: 1.9, light: true }, statue: { d: 300, shadow: true, box: [.7, .7], h: 3.7 }, bust: { d: 170, shadow: true, box: [.4, .4], h: 2 }, sculpture: { d: 300, shadow: true, r: 1, h: 1.5 }, stone: { d: 170, shadow: true, r: .42, h: .6 }, fountain: { d: 260, r: 1.9, h: .6 }, pole: { d: 500, r: .15, h: 8 }, tower: { d: 2400, box: [2.9, 2.9], h: 8 },
};
interface Fall { t: number; ax: number; az: number; vx: number; vz: number; x: number; z: number }
interface Item { x: number; y: number; z: number; ry: number; col: Collider | null; fall: Fall | null }
const M = new THREE.Matrix4(), X = new THREE.Matrix4(), T = new THREE.Vector3(), R = new THREE.Quaternion(), UP = new THREE.Vector3(0, 1, 0), ONE = new THREE.Vector3(1, 1, 1);
class Kind {
  mesh: THREE.InstancedMesh; count = 0; private grid = new Map<number, Item[]>(); private cap = 0; private mat: THREE.Material; private geo: THREE.BufferGeometry; private spec: Spec; private d: number; private parent: THREE.Object3D; private name: string;
  constructor(name: string, mat: THREE.Material, parent: THREE.Object3D, scale: number) { const m = new Mesh3(); MODELS[name](m); this.geo = m.geometry(0, 0)!; this.mat = mat; this.spec = SPEC[name]; this.d = this.spec.d * scale; this.parent = parent; this.name = name; this.mesh = this.alloc(32); }
  private alloc(n: number) { this.cap = n; const m = new THREE.InstancedMesh(this.geo, this.mat, n); m.name = this.name; m.frustumCulled = false; m.castShadow = !!this.spec.shadow; m.receiveShadow = true; m.count = 0; this.parent.add(m); return m; }
  add(i: Item) { this.count++; const k = Math.floor(i.x / 64) * 4096 + Math.floor(i.z / 64), a = this.grid.get(k); a ? a.push(i) : this.grid.set(k, [i]); }
  fill(cx: number, cz: number) {
    const d = this.d, out: Item[] = []; for (let j = Math.floor((cz - d) / 64); j <= Math.floor((cz + d) / 64); j++) for (let i = Math.floor((cx - d) / 64); i <= Math.floor((cx + d) / 64); i++) for (const q of this.grid.get(i * 4096 + j) ?? []) if ((q.x - cx) ** 2 + (q.z - cz) ** 2 < d * d) out.push(q);
    if (out.length > this.cap) { this.parent.remove(this.mesh); this.mesh.dispose(); this.mesh = this.alloc(Math.ceil(out.length * 1.4)); }
    out.forEach((q, i) => { M.compose(T.set(q.x, q.y, q.z), R.setFromAxisAngle(UP, -q.ry), ONE); const f = q.fall; if (f) M.premultiply(X.makeTranslation(-q.x, -q.y, -q.z)).premultiply(X.makeRotationAxis(T.set(f.ax, 0, f.az), Math.min(1, f.t * f.t * 2.2) * 1.5)).premultiply(X.makeTranslation(q.x + f.x, q.y + .05, q.z + f.z)); this.mesh.setMatrixAt(i, M); });
    const m = this.mesh; m.count = out.length; m.visible = out.length > 0; m.instanceMatrix.clearUpdateRanges(); m.instanceMatrix.addUpdateRange(0, out.length * 16); m.instanceMatrix.needsUpdate = true;
  }
}

export class Furniture {
  group = new THREE.Group(); kinds = new Map<string, Kind>(); private last = new THREE.Vector3(1e9, 0, 0); private falling: { k: Kind; i: Item }[] = []; private down: { k: Kind; i: Item; t: number }[] = []; private queue: Kind[] = [];
  private glow: THREE.Points | null = null; private glass: THREE.InstancedMesh | null = null; private mat: THREE.Material; private ctx: Ctx; private scale: number;
  constructor(ctx: Ctx, streets: Streets, mat: THREE.Material, far: Cells) {
    this.ctx = ctx; this.mat = mat; this.scale = { low: .5, medium: .75, high: 1, ultra: 1.2 }[ctx.settings.quality]; this.group.name = 'furniture';
    for (const l of streets.lamps) this.lamp(l); for (const p of ctx.world.props) this.prop(p); this.powerLines(far); this.shelterGlass(); this.glowPoints(streets.lamps);
  }
  put(kind: string, x: number, z: number, ry: number, y = this.ctx.world.heightAt(x, z)) {
    if (onRoad(this.ctx.roads, x, z, y, null, 3, true)) return;        // never on a bridge deck or in a tunnel mouth
    const s = SPEC[kind]; let k = this.kinds.get(kind); if (!k) this.kinds.set(kind, k = new Kind(kind, this.mat, this.group, this.scale)); const K = k, it: Item = { x, y, z, ry, col: null, fall: null }; k.add(it);
    const c: Collider = { x, z, r: s.r ?? Math.hypot(...s.box!), y0: y - .5, y1: y + (s.h ?? 1), tag: kind }; if (s.box) { c.hx = s.box[0]; c.hz = s.box[1]; c.rot = ry; if (kind === 'shelter') { c.x -= Math.sin(ry) * .62; c.z += Math.cos(ry) * .62; } }
    if (s.light) c.data = { knock: (vx: number, vz: number) => { if (it.fall) return; const l = Math.hypot(vx, vz) || 1; it.fall = { t: 0, ax: vz / l, az: -vx / l, vx: vx * .55, vz: vz * .55, x: 0, z: 0 }; this.ctx.world.removeCollider(c); this.falling.push({ k: K, i: it }); } };
    it.col = this.ctx.world.addCollider(c);
  }
  private lamp(l: Lamp) { this.put('lamp' + l.style, l.x, l.z, Math.atan2(l.dx, -l.dz), l.y); const r = l.style ? 1.2 : 0; this.ctx.env.addLamp(l.x + l.dx * r, l.y + l.h - .25, l.z + l.dz * r, l.style === 0 ? 0xffb35c : 0xffcd8e, l.style === 2 ? 20 : 15); }
  private road(x: number, z: number) { return this.ctx.roads.nearest(x, z, 12, e => e.cls <= 8 && !(e.flags & 3)); }
  /** Move a point off the carriageway; null when it would end up in a house, in the water or on another street. */
  private clear(x: number, z: number, r: number): { x: number; z: number } | null {
    const w = this.ctx.world; for (let k = 0; k < 3; k++) { const n = this.road(x, z); if (!n || n.dist > n.edge.width / 2 + r) break; const m = n.edge.width / 2 + r + .05, l = Math.hypot(x - n.x, z - n.z), nx = l < .05 ? -n.dirZ : (x - n.x) / l, nz = l < .05 ? n.dirX : (z - n.z) / l; x = n.x + nx * m; z = n.z + nz * m; }
    const n = this.road(x, z); if (n && n.dist < n.edge.width / 2 + r * .8 || w.shore(x, z) < .4) return null; for (const [a, b] of [[0, 0], [r, 0], [-r, 0], [0, r], [0, -r]]) if (w.buildingAt(x + a * .8, z + b * .8) >= 0) return null; return { x, z };
  }
  private facing(x: number, z: number, r: number) { const n = this.ctx.roads.nearest(x, z, r, e => !(e.flags & 3) && e.cls >= 5 && e.cls <= 14 && !(e.flags & FLAG.crosswalk)); return n && n.dist > .2 ? Math.atan2(n.x - x, -(n.z - z)) : null; }
  private prop(p: Prop) {
    const w = this.ctx.world, seed = Math.abs(Math.sin(p.x * 12.9 + p.z * 78.2) * 43758.5) % 1, deg = p.d !== undefined ? p.d * PI / 180 : null; let kind = '', r = .3;
    switch (p.k) {
      case 'bench': {
        const q = this.clear(p.x, p.z, .5); if (!q) return; let ry = deg ?? this.facing(q.x, q.z, 16);
        if (ry === null) { let best = -1e9; for (let i = 0; i < 8; i++) { const a = i * PI / 4, d = w.heightAt(q.x, q.z) - w.heightAt(q.x + Math.sin(a) * 12, q.z - Math.cos(a) * 12); if (d > best) { best = d; ry = a; } } }      // no path near: look down the slope
        p.x = q.x; p.z = q.z; p.y = w.heightAt(q.x, q.z); p.ry = ry; this.put('bench', q.x, q.z, ry!); return;
      }
      case 'bus_stop': this.busStop(p); return;
      case 'bollard': kind = 'bollard'; r = -1; break; case 'block': kind = 'stone'; r = -1; break; case 'waste_basket': kind = 'bin'; break; case 'post_box': kind = 'postbox'; break; case 'fire_hydrant': kind = 'hydrant'; break; case 'information': kind = 'info'; r = .5; break; case 'power_pole': kind = 'pole'; break;
      case 'recycling': kind = 'recycling'; r = 1.6; break; case 'bicycle_parking': kind = seed < .7 ? 'rackfull' : 'rack'; r = 1.4; break; case 'bicycle_rental': kind = 'citybike'; r = 1.6; break; case 'fountain': kind = 'fountain'; r = 2; break;
      case 'artwork': if (/mural|graffiti|relief|mosaic/.test(p.artwork_type ?? '')) return; kind = p.artwork_type === 'bust' ? 'bust' : p.artwork_type === 'statue' ? 'statue' : 'sculpture'; r = 1; break;
      default: return;
    }
    if (w.isWater(p.x, p.z)) return; const q = r < 0 ? p : this.clear(p.x, p.z, r); if (q) this.put(kind, q.x, q.z, deg ?? this.facing(q.x, q.z, 25) ?? seed * 6.28);
  }
  private busStop(p: Prop) {
    const w = this.ctx.world, n = this.ctx.roads.nearest(p.x, p.z, 25, e => e.cls <= 7 && !(e.flags & 3)); if (!n) return; const l = Math.hypot(p.x - n.x, p.z - n.z), nx = l < .1 ? -n.dirZ : (p.x - n.x) / l, nz = l < .1 ? n.dirX : (p.z - n.z) / l, e = n.edge.width / 2, ry = Math.atan2(-nx, nz);
    const s = this.clear(n.x + nx * (e + .5), n.z + nz * (e + .5), .35); if (s) this.put('busstop', s.x, s.z, ry + PI / 2);
    for (const o of [3.2, -3.2]) {
      const x0 = n.x + nx * (e + 2.1) + n.dirX * o, z0 = n.z + nz * (e + 2.1) + n.dirZ * o; if (Math.abs(w.heightAt(x0, z0) - w.heightAt(n.x, n.z)) > .7) continue;
      if (![[-2, -.8], [2, -.8], [-2, .8], [2, .8], [0, 0]].every(([a, b]) => { const x = x0 + n.dirX * a + nx * b, z = z0 + n.dirZ * a + nz * b, k = this.road(x, z); return w.buildingAt(x, z) < 0 && w.shore(x, z) > 1 && !(k && k.dist < k.edge.width / 2 + .25); })) continue;
      this.put('shelter', x0, z0, ry); const b = this.clear(x0 + n.dirX * 2.7 * Math.sign(o), z0 + n.dirZ * 2.7 * Math.sign(o), .3); if (b) this.put('bin', b.x, b.z, ry); return;
    }
  }
  /** Pylons turned across their line, with sagging wires between neighbours. */
  private powerLines(far: Cells) {
    const w = this.ctx.world, P = w.props.filter(p => p.k === 'power_tower'), done = new Set<Prop>(); interface On { p: Prop; t: number; a: number }
    for (const ln of w.lines) if (ln.k === 'power_line') {
      const on: On[] = []; let run = 0;
      for (let i = 0; i + 3 < ln.p.length; i += 2) { const x = ln.p[i], z = ln.p[i + 1], ex = ln.p[i + 2] - x, ez = ln.p[i + 3] - z, L = Math.hypot(ex, ez) || 1; for (const p of P) { const t = ((p.x - x) * ex + (p.z - z) * ez) / L; if (t >= -1 && t <= L + 1 && Math.abs((p.x - x) * ez - (p.z - z) * ex) / L < 3 && !on.some(o => o.p === p)) on.push({ p, t: run + t, a: Math.atan2(ex, -ez) }); } run += L; }
      on.sort((a, b) => a.t - b.t); for (const o of on) if (!done.has(o.p)) { done.add(o.p); this.put('tower', o.p.x, o.p.z, o.a); }
      const end = (o: On, h: number, r: number): V3 => [o.p.x + Math.cos(o.a) * r, w.heightAt(o.p.x, o.p.z) + h - 1.1, o.p.z + Math.sin(o.a) * r];
      for (let i = 0; i + 1 < on.length; i++) { const a = on[i], b = on[i + 1], L = b.t - a.t; if (L > 700 || L < 20) continue; const n = Math.ceil(L / 30); for (let k = 0; k < n; k++) far.add(a.p.x + (b.p.x - a.p.x) * (k + .5) / n, a.p.z + (b.p.z - a.p.z) * (k + .5) / n, m => { m.set(11, .12); for (const [h, r] of ARMS) for (const s of [-1, 1]) { const A = end(a, h, r * s), B = end(b, h, r * s), Q = (f: number): V3 => [A[0] + (B[0] - A[0]) * f, A[1] + (B[1] - A[1]) * f - 4 * f * (1 - f) * L * .03, A[2] + (B[2] - A[2]) * f]; m.bar(Q(k / n), Q((k + 1) / n), .07); } }); }
    }
    for (const p of P) if (!done.has(p)) this.put('tower', p.x, p.z, 0);
  }
  private shelterGlass() {
    const k = this.kinds.get('shelter'); if (!k) return; const m = new Mesh3(); m.box(0, .15, .62, 1.86, 2.15, .008); m.box(-1.9, .15, .05, .008, 2.15, .55); const mat = new THREE.MeshStandardMaterial({ color: 0x9fb4ba, roughness: .08, transparent: true, opacity: .22, depthWrite: false });
    this.glass = new THREE.InstancedMesh(m.geometry(0, 0)!, mat, k.count); this.glass.frustumCulled = false; this.glass.count = 0; this.group.add(this.glass);
  }
  /** Soft halo on every lamp head; from the hills this is the city's night view. */
  private glowPoints(L: Lamp[]) {
    const p = new Float32Array(L.length * 3), c = new Float32Array(L.length * 3); L.forEach((l, i) => { const r = l.style ? 1.2 : 0; p.set([l.x + l.dx * r, l.y + l.h - (l.style ? .1 : .35), l.z + l.dz * r], i * 3); c.set(l.style === 0 ? [1, .62, .28] : l.style === 1 ? [1, .74, .45] : [1, .84, .62], i * 3); });
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(p, 3)); g.setAttribute('color', new THREE.BufferAttribute(c, 3));
    const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { uNight: this.ctx.env.uniforms.uNight, uWet: this.ctx.env.uniforms.uWet, uH: { value: 540 } },
      vertexShader: 'attribute vec3 color; varying vec3 vC; varying float vA; uniform float uH,uWet; void main(){ vec4 v=viewMatrix*vec4(position,1.); float d=-v.z; gl_Position=projectionMatrix*v; float s=uH*projectionMatrix[1][1]*.5*(1.3+uWet)/max(d,.1); gl_PointSize=clamp(s,2.2,uH*.16); vC=color; vA=(min(1.,s/2.2)*.8*exp(-d*.00012)+.25*exp(-d*.0002))*smoothstep(0.,6.,d); }',
      fragmentShader: 'varying vec3 vC; varying float vA; uniform float uNight; void main(){ float r=length(gl_PointCoord-.5)*2.; float a=(exp(-r*r*7.)*.55+exp(-r*r*60.)*1.4)*smoothstep(1.,.75,r); gl_FragColor=vec4(vC*a*vA*uNight*1.5,1.);\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n}' });
    this.glow = new THREE.Points(g, m); this.glow.frustumCulled = false; this.glow.renderOrder = 5; this.glow.name = 'lamp-glow'; this.group.add(this.glow);
  }
  private refill(k: Kind) { k.fill(this.last.x, this.last.z); const g = this.glass; if (g && k === this.kinds.get('shelter')) { g.count = k.mesh.count; (g.instanceMatrix.array as Float32Array).set((k.mesh.instanceMatrix.array as Float32Array).subarray(0, g.count * 16)); g.instanceMatrix.needsUpdate = true; } }
  update(dt: number) {
    const cam = this.ctx.camera.position, moved = Math.hypot(cam.x - this.last.x, cam.z - this.last.z);
    if (moved > 14) { this.last.copy(cam); this.queue = [...this.kinds.values()]; } for (let n = moved > 100 ? 99 : 3; n-- && this.queue.length;) this.refill(this.queue.pop()!);
    if (this.glow) { this.glow.visible = this.ctx.env.uniforms.uNight.value > .04; (this.glow.material as THREE.ShaderMaterial).uniforms.uH.value = this.ctx.renderer.domElement.height; }
    if (this.falling.length) { const ks = new Set<Kind>(); for (const f of this.falling) { const q = f.i.fall!; q.t += dt; const s = Math.max(0, 1 - q.t * .8); q.x += q.vx * dt * s; q.z += q.vz * dt * s; ks.add(f.k); if (q.t > 1.3) this.down.push({ k: f.k, i: f.i, t: this.ctx.time }); } this.falling = this.falling.filter(f => f.i.fall!.t <= 1.3); for (const k of ks) this.refill(k); }
    for (let i = this.down.length - 1; i >= 0; i--) { const q = this.down[i]; if (this.ctx.time - q.t > 60 && Math.hypot(q.i.x - cam.x, q.i.z - cam.z) > 160) { q.i.fall = null; this.ctx.world.addCollider(q.i.col!); this.down.splice(i, 1); this.queue.push(q.k); } }
  }
}
