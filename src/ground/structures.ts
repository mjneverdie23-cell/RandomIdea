/** Merged static meshes for masonry, steel, timber and road decks, built lazily per 256 m cell around the camera. */
import * as THREE from 'three';
import { applyEnv } from '../core/shading.ts';
import type { Ctx } from '../core/types.ts';
import { LAMP_GLSL, type SharedUniforms } from './material.ts';

export type V3 = [number, number, number];
function pack<T extends Int8Array | Uint8Array>(C: new (n: number) => T, a: number[], k: number, lo: number): T { const o = new C(a.length), hi = lo ? 127 : 255; for (let i = 0; i < a.length; i++) { const v = a[i] * k; o[i] = v < lo ? lo : v > hi ? hi : v; } return o; }
/** Shading modes: 0 plain, 1 road deck (procedural lines), 2 glowing by night, 3 always glowing. */
export class Mesh3 {
  pos: number[] = []; nor: number[] = []; uv: number[] = []; col: number[] = []; lay: number[] = []; idx: number[] = [];
  /** Tint and "indoors" factor (1 = no daylight) used by the next faces. */
  c: [number, number, number, number] = [1, 1, 1, 0]; l = 11; mode = 0;
  set(layer: number, r = 1, g = r, b = r, inside = 0, mode = 0) { this.l = layer; this.c = [r, g, b, inside]; this.mode = mode; return this; }
  private vert(p: V3, n: V3, u: number, v: number, inside = this.c[3]) { this.pos.push(...p); this.nor.push(...n); this.uv.push(u, v); this.col.push(this.c[0], this.c[1], this.c[2], inside); this.lay.push(this.l, this.mode); }
  /** Counter-clockwise seen from outside. uv in metres. */
  quad(a: V3, b: V3, c: V3, d: V3, u0 = 0, v0 = 0, u1?: number, v1?: number, n?: V3[], ins?: number[]) {
    const e = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], f = [d[0] - a[0], d[1] - a[1], d[2] - a[2]], g = [c[0] - a[0], c[1] - a[1], c[2] - a[2]], x = Math.hypot(e[0], e[1], e[2]) > 1e-4 ? e : g, y = Math.hypot(f[0], f[1], f[2]) > 1e-4 ? f : g;
    let nx = x[1] * y[2] - x[2] * y[1], ny = x[2] * y[0] - x[0] * y[2], nz = x[0] * y[1] - x[1] * y[0]; const l = Math.hypot(nx, ny, nz) || 1; const N: V3 = [nx / l, ny / l, nz / l], k = this.pos.length / 3;
    const U1 = u1 ?? u0 + Math.hypot(e[0], e[1], e[2]), V1 = v1 ?? v0 + Math.hypot(f[0], f[1], f[2]);
    this.vert(a, n?.[0] ?? N, u0, v0, ins?.[0]); this.vert(b, n?.[1] ?? N, U1, v0, ins?.[1]); this.vert(c, n?.[2] ?? N, U1, V1, ins?.[2]); this.vert(d, n?.[3] ?? N, u0, V1, ins?.[3]); this.idx.push(k, k + 1, k + 2, k, k + 2, k + 3);
  }
  /** Box standing at (x,y,z) = centre of its base, local x axis along rot. */
  box(x: number, y: number, z: number, hx: number, h: number, hz: number, rot = 0) { const c = Math.cos(rot), s = Math.sin(rot); this.hexa([x, y, z], [c * hx, 0, s * hx], [0, h, 0], [-s * hz, 0, c * hz]); }
  /** Bar from a to b (centre line), w wide, h high. */
  bar(a: V3, b: V3, w: number, h = w) { const dx = b[0] - a[0], dz = b[2] - a[2], l = Math.hypot(dx, dz) || 1; const c: V3 = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - h / 2, (a[2] + b[2]) / 2]; this.hexa(c, [dx / 2, (b[1] - a[1]) / 2, dz / 2], [0, h, 0], [-dz / l * w / 2, 0, dx / l * w / 2]); }
  private hexa(o: V3, X: V3, Y: V3, Z: V3) {
    const p = (i: number, j: number, k: number): V3 => [o[0] + X[0] * i + Y[0] * j + Z[0] * k, o[1] + X[1] * i + Y[1] * j + Z[1] * k, o[2] + X[2] * i + Y[2] * j + Z[2] * k];
    this.quad(p(-1, 0, 1), p(1, 0, 1), p(1, 1, 1), p(-1, 1, 1)); this.quad(p(1, 0, -1), p(-1, 0, -1), p(-1, 1, -1), p(1, 1, -1)); this.quad(p(1, 0, 1), p(1, 0, -1), p(1, 1, -1), p(1, 1, 1)); this.quad(p(-1, 0, -1), p(-1, 0, 1), p(-1, 1, 1), p(-1, 1, -1)); this.quad(p(-1, 1, 1), p(1, 1, 1), p(1, 1, -1), p(-1, 1, -1));
  }
  column(x: number, y0: number, y1: number, z: number, r: number, n = 10) { for (let i = 0; i < n; i++) { const a = i / n * Math.PI * 2, b = (i + 1) / n * Math.PI * 2, A: V3 = [Math.cos(a), 0, Math.sin(a)], B: V3 = [Math.cos(b), 0, Math.sin(b)]; this.quad([x + B[0] * r, y0, z + B[2] * r], [x + A[0] * r, y0, z + A[2] * r], [x + A[0] * r, y1, z + A[2] * r], [x + B[0] * r, y1, z + B[2] * r], b * r, 0, a * r, y1 - y0, [B, A, A, B]); } }
  /** Surface of revolution from [radius, height] pairs, optionally squashed in z. */
  lathe(x: number, y: number, z: number, prof: [number, number][], n = 10, sz = 1) {
    const S = (i: number, r: number, h: number): V3 => [x + Math.cos(i / n * Math.PI * 2) * r, y + h, z + Math.sin(i / n * Math.PI * 2) * r * sz];
    for (let k = 0; k + 1 < prof.length; k++) { const [r0, h0] = prof[k], [r1, h1] = prof[k + 1], sl = Math.hypot(r1 - r0, h1 - h0) || 1, up = (r0 - r1) / sl, o = (h1 - h0) / sl, N = (i: number): V3 => [Math.cos(i / n * Math.PI * 2) * o, up, Math.sin(i / n * Math.PI * 2) * o];
      for (let i = 0; i < n; i++) this.quad(S(i + 1, r0, h0), S(i, r0, h0), S(i, r1, h1), S(i + 1, r1, h1), i * .3, h0, i * .3 + .3, h1, [N(i + 1), N(i), N(i), N(i + 1)]); }
  }
  geometry(ox: number, oz: number): THREE.BufferGeometry | null {
    if (!this.idx.length) return null; const p = new Float32Array(this.pos); for (let i = 0; i < p.length; i += 3) { p[i] -= ox; p[i + 2] -= oz; }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(p, 3)); g.setAttribute('normal', new THREE.BufferAttribute(pack(Int8Array, this.nor, 127, -127), 3, true)); g.setAttribute('uv', new THREE.BufferAttribute(new Float32Array(this.uv), 2)); g.setAttribute('aCol', new THREE.BufferAttribute(pack(Uint8Array, this.col, 100, 0), 4, true)); g.setAttribute('aLay', new THREE.BufferAttribute(new Uint8Array(this.lay), 2));
    g.setIndex(p.length / 3 > 65535 ? new THREE.BufferAttribute(new Uint32Array(this.idx), 1) : new THREE.BufferAttribute(new Uint16Array(this.idx), 1)); g.computeBoundingSphere(); return g;
  }
}

export function structureMaterial(ctx: Ctx, shared: SharedUniforms): THREE.MeshStandardMaterial {
  const m = new THREE.MeshStandardMaterial({ roughness: .85, metalness: 0 });
  return applyEnv(m, ctx, {
    key: 'ground-struct', snow: .9, patch: s => {
      Object.assign(s.uniforms, { uAlb: shared.uAlb, uRel: shared.uRel, uRep: shared.uRep, uMean: shared.uMean });
      s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute vec4 aCol; attribute vec2 aLay; varying vec4 vCol; varying vec2 vUvM; flat varying vec2 vLay;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvCol=aCol*2.55; vLay=aLay; vUvM=uv;');
      s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>
        varying vec4 vCol; varying vec2 vUvM; flat varying vec2 vLay; uniform highp sampler2DArray uAlb,uRel; uniform float uRep[16]; uniform vec3 uMean[16]; ${LAMP_GLSL} vec2 gTilt; vec3 gGlow; float gPool;`)
        .replace('#include <map_fragment>', `{
          int l=int(vLay.x+.5),md=int(vLay.y+.5); vec2 q=vUvM*uRep[l]; vec4 a=texture(uAlb,vec3(q.x,-q.y,float(l))); gTilt=(texture(uRel,vec3(q.x,-q.y,float(l))).rg*2.-1.)*smoothstep(90.,30.,length(vViewPosition)); gGlow=vec3(0.); gPool=0.;
          vec3 b=a.rgb*vCol.rgb; float blotch=texture(uAlb,vec3(vUvM.yx*.021,11.)).g/max(uMean[11].g,.01);
          if(md==1){ // lateral metres in x, metres along in y; tint holds half width / 20, line kind, lamp spacing / 64
            float hw=vCol.r*20.,x=vUvM.x,y=vUvM.y,px=fwidth(x)*.7+.01,line=0.; vec3 k=vec3(.8); b=a.rgb*1.52; float d=hw-abs(x);
            if(d<0.) b=texture(uAlb,vec3(vUvM*uRep[11],11.)).rgb*.8; else { b*=1.-.1*exp(-pow((d-.95)/.32,2.)); line=vCol.g>.05?smoothstep(.06+px,.06,abs(d-.25)):0.; }
            float dash=step(fract(y/8.),.375); if(vCol.g>.2){ float c=smoothstep(.06+px,.06,abs(x))*dash; if(c>line){ line=c; k=vCol.g<.4?vec3(.86,.58,.09):k; } } b=mix(b,k,line*.8);
            if(vCol.b>.02){ float sp=vCol.b*64.,u=(fract(y/sp)-.5)*sp,w=x-hw; float r2=u*u+w*w; gPool=pow(64./(r2+64.),2.)*.9; } }
          else if(md>=2) gGlow=vCol.rgb*(md==3?1.:uNight)*2.2;
          else b*=mix(1.,blotch,.55);
          diffuseColor.rgb=b; }`)
        .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
          { vec3 dp1=dFdx(-vViewPosition),dp2=dFdy(-vViewPosition); vec2 d1=dFdx(vUvM),d2=dFdy(vUvM); vec3 T=dp1*d2.y-dp2*d1.y,B=dp2*d1.x-dp1*d2.x; float m=inversesqrt(max(max(dot(T,T),dot(B,B)),1e-12)); normal=normalize(normal+(T*gTilt.x+B*gTilt.y)*m*sign(d1.x*d2.y-d1.y*d2.x)*.9); }`)
        .replace('uWet*uWetK', 'uWet*uWetK*(1.-min(vCol.a,1.))').replace('uSnow*uSnowK', 'uSnow*uSnowK*(1.-min(vCol.a,1.))')
        .replace('#include <lights_fragment_end>', `#include <lights_fragment_end>
          { float in_=clamp(vCol.a,0.,1.); reflectedLight.directDiffuse*=1.-in_; reflectedLight.directSpecular*=1.-in_; reflectedLight.indirectDiffuse*=1.-in_; reflectedLight.indirectSpecular*=1.-in_;
            float sp=abs(fract(vUvM.y/12.)-.5)*2.; reflectedLight.indirectDiffuse+=diffuseColor.rgb*vec3(1.,.86,.66)*in_*(.16+.34*pow(1.-sp,2.)); reflectedLight.indirectDiffuse+=diffuseColor.rgb*LAMP*gPool*uNight*2.2; }`)
        .replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\ntotalEmissiveRadiance+=gGlow;');
    },
  });
}

type Fn = (m: Mesh3) => void; interface Cell { x: number; z: number; fns: Fn[]; mesh: THREE.Mesh | null; built: boolean }
export class Cells {
  group = new THREE.Group(); private cells = new Map<number, Cell>(); private last = new THREE.Vector3(1e9, 0, 0); private queue: Cell[] = []; private work: { c: Cell; m: Mesh3; i: number } | null = null;
  private size: number; private range: number; private mat: THREE.Material;
  constructor(size: number, range: number, mat: THREE.Material, name: string) { this.size = size; this.range = range; this.mat = mat; this.group.name = name; }
  add(x: number, z: number, f: Fn) { const cx = Math.floor(x / this.size), cz = Math.floor(z / this.size), k = cx * 4096 + cz; let c = this.cells.get(k); if (!c) this.cells.set(k, c = { x: (cx + .5) * this.size, z: (cz + .5) * this.size, fns: [], mesh: null, built: false }); c.fns.push(f); }
  update(cam: THREE.Vector3) {
    const jump = Math.hypot(cam.x - this.last.x, cam.z - this.last.z);
    if (jump > 20) {
      this.last.copy(cam); this.queue = []; for (const c of this.cells.values()) { const d = Math.max(0, Math.hypot(c.x - cam.x, c.z - cam.z) - this.size * .7); if (c.mesh) { c.mesh.visible = d < this.range; if (d > this.range * 1.6) { c.mesh.geometry.dispose(); this.group.remove(c.mesh); c.mesh = null; c.built = false; } } if (d < this.range && !c.built && c !== this.work?.c) this.queue.push(c); }
      this.queue.sort((a, b) => Math.hypot(b.x - cam.x, b.z - cam.z) - Math.hypot(a.x - cam.x, a.z - cam.z));
    }
    // build in slices of about 2 ms, everything at once after a teleport
    const all = jump > 300, end = performance.now() + 2;
    while (this.work || this.queue.length) {
      const k = this.work ??= { c: this.queue.pop()!, m: new Mesh3(), i: 0 }; while (k.i < k.c.fns.length && (all || performance.now() < end)) k.c.fns[k.i++](k.m);
      if (k.i < k.c.fns.length) return; this.work = null; k.c.built = true; this.finish(k.c, k.m); if (!all) return;
    }
  }
  private finish(c: Cell, m: Mesh3) {
    const g = m.geometry(c.x, c.z); if (!g) return; c.mesh = new THREE.Mesh(g, this.mat); c.mesh.position.set(c.x, 0, c.z); c.mesh.castShadow = c.mesh.receiveShadow = true; c.mesh.matrixAutoUpdate = false; c.mesh.updateMatrix(); this.group.add(c.mesh);
  }
}
