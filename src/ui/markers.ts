/** Map markers: registry, light columns in the world, floating distance labels and off-screen arrows. */
import * as THREE from 'three';
import type { Ctx, Marker } from '../core/types.ts';
import { dist, h, icon, setIcon, Txt } from './dom.ts';

export const COLORS = { ochre: '#f0b545', tile: '#e0694c', fjord: '#5fb6c2', moss: '#9cc26e', white: '#eef3f1' };
interface View { el: HTMLElement; ic: SVGSVGElement; tx: Txt; arrow: HTMLElement; tf: string; vis: boolean }
const v = new THREE.Vector3();
export class Markers {
  all = new Map<string, Marker>(); private root: HTMLElement; private views: View[] = []; private col: THREE.Mesh[] = []; private geo: THREE.BufferGeometry | null = null; private y = new WeakMap<Marker, number>();
  constructor(ui: HTMLElement) { this.root = h('div', 'marks', ui); }
  set(m: Marker) { this.all.set(m.id, m); }
  remove(id: string) { this.all.delete(id); }
  private ground(ctx: Ctx, m: Marker) { if (m.y !== undefined) return m.y; let y = this.y.get(m); if (y === undefined) this.y.set(m, y = ctx.world.groundAt(m.x, m.z).y); return y; }
  private mesh(i: number, scene: THREE.Scene) {
    if (this.col[i]) return this.col[i];
    if (!this.geo) { const a = new THREE.CylinderGeometry(1, 1, 1, 28, 1, true); a.translate(0, .5, 0); this.geo = a; }
    const mat = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending, uniforms: { c: { value: new THREE.Color() }, t: { value: 0 } }, vertexShader: 'varying vec2 u;void main(){u=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: 'varying vec2 u;uniform vec3 c;uniform float t;void main(){float a=pow(1.-u.y,2.2)*.5+smoothstep(.05,0.,u.y)*.6;a*=.88+.12*sin(u.y*24.-t*3.);gl_FragColor=vec4(c*a,a);}' });
    const m = new THREE.Mesh(this.geo, mat); m.renderOrder = 20; m.frustumCulled = false; m.name = 'ui-marker'; scene.add(m); return this.col[i] = m;
  }
  update(ctx: Ctx, on: boolean, W: number, H: number) {
    let n = 0; const p = ctx.player.pos;
    if (on) for (const m of this.all.values()) {
      if (!m.world) continue; const y = this.ground(ctx, m), d = Math.hypot(m.x - p.x, m.z - p.z), r = m.radius ?? 1.6; if (n >= 8) break; const k = n++;
      const c = this.mesh(k, ctx.scene); c.visible = d < 900; c.position.set(m.x, y - .3, m.z); c.scale.set(r, d < 60 ? 3.500 : Math.min(60, 4 + d * .12), r); const u = (c.material as THREE.ShaderMaterial).uniforms; u.c.value.set(m.color ?? COLORS.ochre); u.t.value = ctx.time;
      let w = this.views[k]; if (!w) { const el = h('div', 'mark', this.root), arrow = h('i', 'arrow', el), ic = icon(m.icon, el); w = this.views[k] = { el, ic, arrow, tx: new Txt(h('b', '', el)), tf: '', vis: false }; el.style.display = 'none'; }
      setIcon(w.ic, m.icon); if (el(w) !== m.color) { w.el.style.setProperty('--c', m.color ?? COLORS.ochre); w.el.dataset.c = m.color ?? ''; } w.tx.set(d < 4 ? '' : dist(d));
      v.set(m.x, y + Math.min(6, 2.4 + d * .02), m.z).project(ctx.camera); const behind = v.z > 1; let sx = v.x, sy = v.y; if (behind) { sx = -sx; sy = -1; } const mx = 1 - 60 / W, my = 1 - 76 / H, off = behind || Math.abs(sx) > mx || Math.abs(sy) > my;
      if (off && m.id === 'shop') { if (w.vis) { w.vis = false; w.el.style.display = 'none'; } continue; }      // shops only show when you look at them
      if (off) { const f = Math.max(Math.abs(sx) / mx, Math.abs(sy) / my, 1e-4); sx /= f; sy /= f; }
      const tf = `translate(${((sx + 1) * W / 2).toFixed(0)}px,${((1 - sy) * H / 2).toFixed(0)}px)`; if (tf !== w.tf) { w.tf = tf; w.el.style.transform = tf; } if (w.vis !== true) { w.vis = true; w.el.style.display = ''; }
      const cls = off ? 'mark off' : 'mark'; if (w.el.className !== cls) w.el.className = cls; if (off) { const a = `rotate(${Math.round(Math.atan2(sx * W, sy * H) * 57.3)}deg)`; if (w.arrow.style.transform !== a) w.arrow.style.transform = a; }
    }
    for (let i = n; i < this.views.length; i++) { if (this.col[i]) this.col[i].visible = false; const w = this.views[i]; if (w.vis) { w.vis = false; w.el.style.display = 'none'; } }
  }
}
const el = (w: View) => w.el.dataset.c || undefined;
