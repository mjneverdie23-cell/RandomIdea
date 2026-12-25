/** Mountains and islands from the map edge out to 24 km, from a 96 m height grid. Joined to the near terrain by a strip that follows its edge. */
import * as THREE from 'three';
import type { Ctx } from '../core/types.ts';
import { HALF } from '../core/world.ts';
import { loadBin } from '../core/data.ts';
import { applyEnv } from '../core/shading.ts';

const FN = 501, FS = 96, MID = 250, IN = 43, SEA = -8;      // IN * 96 = 4128 m: first grid line outside the map
/** outer grid line and cell size (in grid lines) of each ring */
const RINGS: [number, number, number][] = [[IN, 90, 1], [90, 130, 2], [130, 250, 4]];

export async function buildFar(ctx: Ctx): Promise<THREE.Group> {
  const d = new Int16Array(await loadBin('terrain_far')), H = new Float32Array(FN * FN); for (let j = 0, k = 0; j < FN; j++) { let a = 0; for (let i = 0; i < FN; i++, k++) { a += d[k]; H[k] = a * .25 < -10 ? SEA : a * .25; } }
  const at = (i: number, j: number) => H[Math.max(0, Math.min(FN - 1, j)) * FN + Math.max(0, Math.min(FN - 1, i))], secs = Array.from({ length: 8 }, () => ({ p: [] as number[], n: [] as number[], idx: [] as number[], map: new Map<number, number>() }));
  const sector = (x: number, z: number) => Math.min(7, Math.floor((Math.atan2(z, x) / Math.PI + 1) * 4));
  const nrm = (i: number, j: number, s: number) => { const x = at(i - s, j) - at(i + s, j), z = at(i, j - s) - at(i, j + s), y = 2 * s * FS, l = Math.hypot(x, y, z); return [x / l, y / l, z / l]; };
  for (const [r0, r1, s] of RINGS) for (let j = -r1; j < r1; j += s) for (let i = -r1; i < r1; i += s) {
    if (i >= -r0 && i < r0 && j >= -r0 && j < r0) { if (i + s <= r0 && j + s <= r0) continue; }
    const c = [[i, j], [i + s, j], [i + s, j + s], [i, j + s]], h = c.map(([a, b]) => at(a + MID, b + MID)); if (Math.max(...h) <= 0) continue; const S = secs[sector((i + s / 2) * FS, (j + s / 2) * FS)];
    const v = c.map(([a, b]) => { const key = (b + MID) * FN + a + MID; let q = S.map.get(key); if (q === undefined) { q = S.p.length / 3; S.map.set(key, q);
      // where a fine ring meets a coarse one, odd points sit on the coarse edge
      let y = at(a + MID, b + MID); const m = Math.max(Math.abs(a), Math.abs(b)); if (m === r1 && s < 4) { const w = s * 2; if (Math.abs(a) === r1 && b % w) y = (at(a + MID, b - s + MID) + at(a + MID, b + s + MID)) / 2; else if (Math.abs(b) === r1 && a % w) y = (at(a - s + MID, b + MID) + at(a + s + MID, b + MID)) / 2; }
      S.p.push(a * FS, y, b * FS); S.n.push(...nrm(a + MID, b + MID, s)); } return q; });
    S.idx.push(v[0], v[2], v[1], v[0], v[3], v[2]);
  }
  // strip between the edge of the near terrain and the first grid line
  const w = ctx.world, E = IN * FS, near = (x: number, z: number) => w.isWater(x, z) ? -3 : w.heightAt(x, z) - .1, coarse = (x: number, z: number) => { const u = x / FS + MID, v = z / FS + MID, i = Math.floor(u + 1e-6), j = Math.floor(v + 1e-6), f = Math.max(0, u - i), g = Math.max(0, v - j); return (at(i, j) * (1 - f) + at(i + 1, j) * f) * (1 - g) + (at(i, j + 1) * (1 - f) + at(i + 1, j + 1) * f) * g; };
  for (let side = 0; side < 4; side++) for (let k = 0; k < 256; k++) {
    const P = (t: number, out: boolean) => { const e = out ? E : HALF - .5, u = Math.max(-e, Math.min(e, (t / 256 * 2 - 1) * (out ? E : HALF))), [x, z] = side === 0 ? [u, -e] : side === 1 ? [e, u] : side === 2 ? [-u, e] : [-e, -u]; return [x, out ? coarse(x, z) : near(x, z), z]; };
    const q = [P(k, false), P(k + 1, false), P(k + 1, true), P(k, true)]; if (Math.max(...q.map(a => a[1])) <= 0) continue; const S = secs[sector(q[0][0], q[0][2])], b = S.p.length / 3; for (const a of q) { S.p.push(...a); S.n.push(...nrm(Math.round(a[0] / FS) + MID, Math.round(a[2] / FS) + MID, 1)); } S.idx.push(b, b + 1, b + 2, b, b + 2, b + 3);
  }
  const mat = applyEnv(new THREE.MeshStandardMaterial({ roughness: 1, side: THREE.DoubleSide }), ctx, { wet: .4, key: 'far', patch: s => {
    s.fragmentShader = s.fragmentShader.replace('#include <map_fragment>', `
      { if(vEnvP.y<.25) discard; float h=vEnvP.y, up=clamp(normalize(vEnvN).y,0.,1.); vec2 p=vEnvP.xz; float a=envN(p*.0016)*.6+envN(p*.0061)*.4, b=envN(p*.019)*.55+envN(p*.055)*.45, c=envN(p*.0034+31.);
        vec3 wood=mix(vec3(.019,.034,.014),vec3(.045,.068,.024),b), field=mix(vec3(.10,.135,.045),vec3(.075,.11,.04),b), heath=mix(vec3(.085,.082,.042),vec3(.062,.072,.034),b), rock=vec3(.15,.15,.145)*(.65+.6*b);
        vec3 col=mix(wood,field,smoothstep(.55,.7,c)*smoothstep(.93,.985,up)*(1.-smoothstep(70.,170.,h))); float tl=330.+(a-.5)*260.; col=mix(col,heath,smoothstep(tl-50.,tl+70.,h)); col=mix(col,rock,clamp(smoothstep(.86,.70,up)+smoothstep(480.,820.,h)*smoothstep(.45,.62,b+.25*(a-.5)),0.,1.)); diffuseColor.rgb=col; }`)
      // scattered house lights after dark
      .replace('#include <emissivemap_fragment>', `#include <emissivemap_fragment>
      if(uNight>.05&&vEnvP.y<130.){ float d_=distance(cameraPosition,vEnvP); vec2 q=vEnvP.xz/85.,i=floor(q); float k=envH(i),t=envN(vEnvP.xz*.0021+11.); vec2 o=vec2(envH(i+3.),envH(i+7.))*.6+.2; float r=length(q-i-o)*85., R=max(5.,d_*.0011); totalEmissiveRadiance+=vec3(1.,.62,.28)*step(.45,k*t*2.)*smoothstep(R,R*.3,r)*uNight*.55*min(1.,9./R+.25)*(1.-smoothstep(60.,130.,vEnvP.y)); }`);
  } });
  const g = new THREE.Group(); g.name = 'far';
  for (const S of secs) { if (!S.idx.length) continue; const G = new THREE.BufferGeometry(); G.setAttribute('position', new THREE.Float32BufferAttribute(S.p, 3)); G.setAttribute('normal', new THREE.Float32BufferAttribute(S.n, 3)); G.setIndex(S.idx); G.computeBoundingSphere(); const m = new THREE.Mesh(G, mat); m.name = 'far'; g.add(m); }
  ctx.scene.add(g); return g;
}
