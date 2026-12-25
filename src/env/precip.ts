/** Rain streaks, splashes and snowflakes in a box round the camera. Drops stop at roofs, bridges and the ground. */
import * as THREE from 'three';
import type { Ctx } from '../core/types.ts';
import { rng } from './noise.ts';

const G = 64, GS = .75, BOX = 22;
const HEAD = /* glsl */`uniform sampler2D uTop; uniform vec2 uTopO; uniform vec3 uCamP,uVel; uniform float uT,uAmt; attribute vec4 seed; varying vec2 vUv; varying float vA;
float topAt(vec2 p){ vec2 q=(p-uTopO)/${(G * GS).toFixed(1)}; return texture2D(uTop,q).r; }
`;
const QUAD = () => { const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([-1, 0, 0, 1, 0, 0, 1, 1, 0, -1, 1, 0], 3)); g.setIndex([0, 1, 2, 0, 2, 3]); return g; };
const seeds = (n: number, s: number) => { const r = rng(s), a = new Float32Array(n * 4); for (let i = 0; i < a.length; i++) a[i] = r(); return new THREE.InstancedBufferAttribute(a, 4); };

export class Precip {
  private top = new Float32Array(G * G).fill(-999); private tex: THREE.DataTexture; private row = 0; private ox = 0; private oz = 0; private u: Record<string, { value: any }>; private rain: THREE.Mesh; private splash: THREE.Mesh; private flakes: THREE.Mesh; private n: number; private work = new Float32Array(G * G); private ground = { y: 0, nx: 0, ny: 1, nz: 0, surface: 1, water: false, deck: null };
  constructor(ctx: Ctx) {
    const q = ctx.settings.quality; this.n = { low: 2200, medium: 5000, high: 9000, ultra: 14000 }[q]; this.tex = new THREE.DataTexture(this.top, G, G, THREE.RedFormat, THREE.FloatType); this.tex.magFilter = this.tex.minFilter = THREE.NearestFilter;
    this.u = { uTop: { value: this.tex }, uTopO: { value: new THREE.Vector2() }, uCamP: { value: new THREE.Vector3() }, uVel: { value: new THREE.Vector3(0, -9, 0) }, uT: { value: 0 }, uAmt: { value: 0 }, uCol: { value: new THREE.Color() } };
    const mk = (n: number, s: number, vs: string, fs: string, extra = {}) => { const g = QUAD(); g.setAttribute('seed', seeds(n, s)); g.instanceCount = n; const m = new THREE.Mesh(g, new THREE.ShaderMaterial({ uniforms: { ...this.u, ...extra }, vertexShader: HEAD + vs, fragmentShader: `varying vec2 vUv; varying float vA; uniform vec3 uCol;\n${fs}`, transparent: true, depthWrite: false, side: THREE.DoubleSide })); m.frustumCulled = false; m.renderOrder = 50; m.visible = false; ctx.scene.add(m); return m; };
    const END = '\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n';
    this.rain = mk(this.n, 3, `void main(){ vec3 b=vec3(${BOX}.,18.,${BOX}.); float sp=.85+.3*seed.w; vec3 p=seed.xyz*b+uVel*uT*sp; p=mod(p-uCamP+b*.5,b)-b*.5+uCamP; float d=length(p-uCamP);
      float on=step(seed.w*.999,uAmt)*step(topAt(p.xz)-.1,p.y); vec3 a=normalize(uVel), s=normalize(cross(a,p-uCamP)); float w=.0035+d*.00075, L=(.28+.35*seed.w)*length(uVel)*.11; vec3 q=p+s*position.x*w-a*position.y*L; vUv=vec2(position.x,position.y);
      vA=on*smoothstep(.4,1.4,d)*(1.-smoothstep(8.,13.,d)*.8)*min(1.,.0055/w+.28); gl_Position=projectionMatrix*viewMatrix*vec4(q,1.); if(vA<.004) gl_Position=vec4(2.,2.,2.,1.); }`,
      `void main(){ float a=vA*(1.-abs(vUv.x))*smoothstep(0.,.25,vUv.y)*smoothstep(1.,.5,vUv.y); gl_FragColor=vec4(uCol,a*.5);${END}}`);
    this.splash = mk(this.n / 5 | 0, 5, `void main(){ float life=.22+.12*seed.w, t=uT/life+seed.w*17., c=floor(t), f=t-c; vec2 h=fract(sin(vec2(dot(seed.xy,vec2(127.1,311.7))+c*7.13,dot(seed.yz,vec2(269.5,183.3))+c*3.71))*43758.5453); vec2 p=(h-.5)*22.; p=uCamP.xz+p; float y=topAt(p); vec3 w=vec3(p.x,y+.02,p.y); vec3 to=normalize(uCamP-w), s=normalize(vec3(to.z,0.,-to.x)); float d=length(uCamP-w);
      float r=(.02+.05*seed.z)*(.5+f); vec3 q=w+s*position.x*r+vec3(0.,1.,0.)*position.y*r*1.1; vUv=vec2(position.x,position.y); vA=step(seed.w,uAmt)*(1.-f)*(1.-smoothstep(7.,11.,d))*step(-500.,y); gl_Position=projectionMatrix*viewMatrix*vec4(q,1.); if(vA<.01) gl_Position=vec4(2.,2.,2.,1.); }`,
      `void main(){ vec2 p=vUv; float r=length(vec2(p.x,p.y*1.2)); float crown=smoothstep(.25,.0,abs(r-.8))*step(.05,p.y)*(.5+.5*sin(p.x*17.)); float base=smoothstep(.35,0.,p.y)*smoothstep(1.,.3,abs(p.x)); gl_FragColor=vec4(uCol*1.1,vA*.55*max(crown,base));${END}}`);
    this.flakes = mk(this.n, 9, `void main(){ vec3 b=vec3(${BOX}.,16.,${BOX}.); vec3 v=vec3(uVel.x*.55,-1.1-.7*seed.w,uVel.z*.55); vec3 p=seed.xyz*b+v*uT+vec3(sin(uT*1.3+seed.x*40.),0.,cos(uT*1.1+seed.y*40.))*.35; p=mod(p-uCamP+b*.5,b)-b*.5+uCamP; float d=length(p-uCamP); float r=.012+.016*fract(seed.w*7.)+d*.0009;
      vec4 q=viewMatrix*vec4(p,1.); q.xy+=vec2(position.x,position.y*2.-1.)*r; vUv=vec2(position.x,position.y*2.-1.); vA=step(seed.w*.999,uAmt)*step(topAt(p.xz),p.y)*smoothstep(.3,1.2,d)*(1.-smoothstep(9.,13.,d)); gl_Position=projectionMatrix*q; if(vA<.01) gl_Position=vec4(2.,2.,2.,1.); }`,
      `void main(){ float r=dot(vUv,vUv); gl_FragColor=vec4(uCol*1.35,vA*smoothstep(1.,.15,r)*.9);${END}}`);
  }
  update(ctx: Ctx, rain: number, snow: number, wx: number, wz: number, col: THREE.Color, all = false) {
    const on = rain > .02 || snow > .02; this.rain.visible = this.splash.visible = rain > .02; this.flakes.visible = snow > .02; if (!on) return; const u = this.u, c = ctx.camera.position;
    u.uAmt.value = Math.max(rain, snow); u.uT.value = ctx.time; (u.uCamP.value as THREE.Vector3).copy(c); (u.uVel.value as THREE.Vector3).set(wx * .3, -8.5 - rain * 2, wz * .3); (u.uCol.value as THREE.Color).copy(col); this.scan(ctx, all ? G : 8);
  }
  /** Refresh the map of what lies on top of each spot near the camera, a few rows per frame. */
  private scan(ctx: Ctx, rows: number) {
    const w = ctx.world, W = this.work, cy = ctx.camera.position.y; if (this.row === 0) { this.ox = (Math.floor(ctx.camera.position.x / GS) - G / 2) * GS; this.oz = (Math.floor(ctx.camera.position.z / GS) - G / 2) * GS; }
    for (; rows-- && this.row < G; this.row++) for (let i = 0; i < G; i++) { const x = this.ox + (i + .5) * GS, z = this.oz + (this.row + .5) * GS, b = w.buildingAt(x, z); W[this.row * G + i] = b >= 0 ? w.buildings[b].base + w.buildings[b].height : w.groundAt(x, z, Infinity, this.ground as any).y; }
    if (this.row < G) return; this.row = 0; this.top.set(W); this.tex.needsUpdate = true; this.u.uTopO.value.set(this.ox, this.oz); if (cy < w.heightAt(ctx.camera.position.x, ctx.camera.position.z) - 2 && !w.isWater(ctx.camera.position.x, ctx.camera.position.z)) this.top.fill(9999);
  }
}
