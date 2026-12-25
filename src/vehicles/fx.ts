/** Smoke, fire, sparks, tyre smoke, spray, wakes and skid marks. One instanced quad batch plus one skid mesh. */
import * as THREE from 'three';
import type { Ctx } from '../core/types.ts';

const MAX = 640, SKID = 700;
interface P { x: number; y: number; z: number; vx: number; vy: number; vz: number; t: number; life: number; s0: number; s1: number; r: number; g: number; b: number; a: number; add: number; rise: number; flat: number; rot: number }
export type Kind = 'smoke' | 'dark' | 'fire' | 'spark' | 'tyre' | 'dust' | 'spray' | 'foam' | 'flash' | 'debris';
const K: Record<Kind, Partial<P> & { life: number; s0: number; s1: number; a: number }> = {
  smoke: { life: 2.6, s0: .5, s1: 2.4, r: .62, g: .63, b: .65, a: .3, rise: 1.5 }, dark: { life: 3.4, s0: .7, s1: 3.6, r: .05, g: .05, b: .055, a: .55, rise: 2.2 }, fire: { life: .75, s0: .9, s1: .25, r: 1.6, g: .62, b: .14, a: .7, add: 1, rise: 2.6 },
  spark: { life: .55, s0: .09, s1: .03, r: 2.6, g: 1.5, b: .6, a: 1, add: 1, rise: -9 }, tyre: { life: 1.5, s0: .5, s1: 2.6, r: .78, g: .79, b: .8, a: .26, rise: .5 }, dust: { life: 1.2, s0: .4, s1: 1.9, r: .42, g: .36, b: .28, a: .28, rise: .3 },
  spray: { life: .55, s0: .3, s1: 1.5, r: .8, g: .85, b: .9, a: .16, rise: -2 }, foam: { life: 3.2, s0: .7, s1: 3.4, r: .92, g: .96, b: .98, a: .34, flat: 1, rise: 0 }, flash: { life: .22, s0: 4, s1: 13, r: 2.4, g: 1.5, b: .7, a: 1, add: 1, rise: 0 }, debris: { life: 2.2, s0: .16, s1: .14, r: .03, g: .03, b: .03, a: 1, rise: -9.8 },
};
export class Fx {
  private ps: P[] = []; private mesh: THREE.InstancedMesh; private col: THREE.InstancedBufferAttribute; private dat: THREE.InstancedBufferAttribute; private skid: THREE.Mesh; private skidN = 0; private skidDirty = false; private last = new Map<number, [number, number, number, number, number, number]>(); private ctx: Ctx; private lightCol = new THREE.Color(); light = new THREE.PointLight(0xff8a30, 0, 45, 1.6); private flash = 0;
  constructor(ctx: Ctx) {
    this.ctx = ctx; const geo = new THREE.InstancedBufferGeometry().copy(new THREE.PlaneGeometry(1, 1) as any) as THREE.BufferGeometry; this.col = new THREE.InstancedBufferAttribute(new Float32Array(MAX * 4), 4); this.dat = new THREE.InstancedBufferAttribute(new Float32Array(MAX * 4), 4); geo.setAttribute('aCol', this.col); geo.setAttribute('aDat', this.dat);
    const mat = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, uniforms: {},
      vertexShader: 'attribute vec4 aCol,aDat; varying vec4 vC; varying vec3 vD; varying vec2 vU; void main(){ vU=uv*2.-1.; vC=aCol; vD=aDat.yzw; gl_Position=projectionMatrix*viewMatrix*instanceMatrix*vec4(position,1.); gl_Position.z-=.0004*gl_Position.w; }',
      fragmentShader: `varying vec4 vC; varying vec3 vD; varying vec2 vU; float h(vec2 p){return fract(sin(dot(p,vec2(12.9,78.2)))*43758.5);} float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
        void main(){ float r=length(vU); if(r>1.) discard; vec2 q=vU*1.7+vD.y*37.; float k=n(q)*.65+n(q*2.6)*.35, a=vC.a*smoothstep(1.,.15,r+(k-.5)*.7); gl_FragColor=vec4(vC.rgb,1.);
          #include <tonemapping_fragment>
          #include <colorspace_fragment>
          gl_FragColor=vec4(gl_FragColor.rgb*a,a*(1.-vD.x)); }` });
    this.mesh = new THREE.InstancedMesh(geo, mat, MAX); this.mesh.frustumCulled = false; this.mesh.renderOrder = 7; this.mesh.count = 0; ctx.scene.add(this.mesh, this.light); this.light.visible = true;
    const sg = new THREE.BufferGeometry(); sg.setAttribute('position', new THREE.BufferAttribute(new Float32Array(SKID * 12), 3).setUsage(THREE.DynamicDrawUsage)); const idx: number[] = []; for (let i = 0; i < SKID; i++) idx.push(i * 4, i * 4 + 1, i * 4 + 2, i * 4, i * 4 + 2, i * 4 + 3); sg.setIndex(idx);
    this.skid = new THREE.Mesh(sg, new THREE.MeshBasicMaterial({ color: 0x050505, transparent: true, opacity: .34, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -3, side: THREE.DoubleSide })); this.skid.frustumCulled = false; this.skid.renderOrder = 2; ctx.scene.add(this.skid);
  }
  emit(kind: Kind, x: number, y: number, z: number, vx = 0, vy = 0, vz = 0, k = 1) {
    if (this.ps.length >= MAX) return; const c = this.ctx.camera.position; if ((c.x - x) ** 2 + (c.z - z) ** 2 > 250 * 250) return; const o = K[kind], j = () => Math.random() - .5;
    this.ps.push({ x, y, z, vx: vx + j() * .6 * k, vy: vy + j() * .4, vz: vz + j() * .6 * k, t: 0, life: o.life * (.75 + Math.random() * .5), s0: o.s0 * k, s1: o.s1 * k, r: o.r ?? 1, g: o.g ?? 1, b: o.b ?? 1, a: o.a, add: o.add ?? 0, rise: o.rise ?? 0, flat: o.flat ?? 0, rot: Math.random() * 6.3 });
  }
  burst(x: number, y: number, z: number, big = 1) {
    this.flash = 1; this.light.position.set(x, y + 2, z); this.emit('flash', x, y + 1, z, 0, 0, 0, big); for (let i = 0; i < 26; i++) { const a = Math.random() * 6.28, s = 2 + Math.random() * 6; this.emit('fire', x, y + .6, z, Math.cos(a) * s, 2 + Math.random() * 6, Math.sin(a) * s, 2.6 * big); }
    for (let i = 0; i < 16; i++) { const a = Math.random() * 6.28, s = 1 + Math.random() * 3; this.emit('dark', x, y + 1, z, Math.cos(a) * s, 2 + Math.random() * 3, Math.sin(a) * s, 1.6 * big); } for (let i = 0; i < 24; i++) { const a = Math.random() * 6.28, s = 3 + Math.random() * 9; this.emit(i % 2 ? 'spark' : 'debris', x, y + .8, z, Math.cos(a) * s, 3 + Math.random() * 8, Math.sin(a) * s, 1.6); }
  }
  /** Lay a strip of rubber; key identifies the wheel. */
  mark(key: number, x: number, y: number, z: number, nx: number, nz: number, w: number) {
    const a = this.last.get(key), L: [number, number, number, number, number, number] = [x - nx * w, y, z - nz * w, x + nx * w, z + nz * w, this.ctx.time]; if (!a || this.ctx.time - a[5] > .2) { this.last.set(key, L); return; } if ((a[0] - L[0]) ** 2 + (a[2] - L[2]) ** 2 < .06) return;
    const p = this.skid.geometry.attributes.position as THREE.BufferAttribute, i = (this.skidN++ % SKID) * 4; p.setXYZ(i, a[0], a[1], a[2]); p.setXYZ(i + 1, a[3], a[1], a[4]); p.setXYZ(i + 2, L[3], y, L[4]); p.setXYZ(i + 3, L[0], y, L[2]); this.last.set(key, L); this.skidDirty = true;
  }
  private m = new THREE.Matrix4(); private v = new THREE.Vector3(); private q = new THREE.Quaternion(); private q2 = new THREE.Quaternion(); private s = new THREE.Vector3(); private axis = new THREE.Vector3(0, 0, 1); private down = new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(1, 0, 0), -Math.PI / 2);
  update(dt: number) {
    const L = this.ps, cam = this.ctx.camera, U = this.ctx.env.uniforms, C = this.col.array as Float32Array, D = this.dat.array as Float32Array, lit = this.lightCol.copy(U.uSkyColor.value).lerp(U.uSunColor.value, .4), m = Math.max(lit.r, lit.g, lit.b, .001), k = (1 - U.uNight.value * .88) / m; lit.multiplyScalar(k); let n = 0;
    for (let i = L.length - 1; i >= 0; i--) { const p = L[i]; p.t += dt; if (p.t >= p.life) { L[i] = L[L.length - 1]; L.pop(); continue; } p.x += (p.vx + U.uWind.value.x * .3 * (p.rise > 0 ? 1 : 0)) * dt; p.y += p.vy * dt; p.z += (p.vz + U.uWind.value.y * .3 * (p.rise > 0 ? 1 : 0)) * dt; if (p.rise < 0) p.vy += p.rise * dt; else { p.vy += (p.rise - p.vy) * dt * 2; p.vx *= 1 - dt * 1.6; p.vz *= 1 - dt * 1.6; } }
    for (const p of L) {
      const f = p.t / p.life, s = p.s0 + (p.s1 - p.s0) * Math.sqrt(f), a = p.a * Math.min(1, f * 12) * (1 - f); if (p.flat) this.q.copy(this.down).multiply(this.q2.setFromAxisAngle(this.axis, p.rot)); else this.q.copy(cam.quaternion).multiply(this.q2.setFromAxisAngle(this.axis, p.rot + f * .6));
      this.mesh.setMatrixAt(n, this.m.compose(this.v.set(p.x, p.flat ? this.ctx.env.waveHeight(p.x, p.z) + .06 : p.y, p.z), this.q, this.s.setScalar(s))); const e = p.add ? 1 : 0; C[n * 4] = p.r * (e ? 1 : lit.r); C[n * 4 + 1] = p.g * (e ? 1 - f * .4 : lit.g); C[n * 4 + 2] = p.b * (e ? 1 - f * .5 : lit.b); C[n * 4 + 3] = a; D[n * 4 + 1] = p.add; D[n * 4 + 2] = p.rot; n++;
    }
    this.mesh.count = n; this.mesh.visible = n > 0; if (n) this.mesh.instanceMatrix.needsUpdate = this.col.needsUpdate = this.dat.needsUpdate = true; if (this.skidDirty) { this.skid.geometry.attributes.position.needsUpdate = true; this.skidDirty = false; } this.flash = Math.max(0, this.flash - dt * 2.4); this.light.intensity = this.flash * 2600;
  }
}
