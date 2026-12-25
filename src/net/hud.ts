/** Name tags and the list of friends on screen. Names other players typed go in as plain text. */
import * as THREE from 'three';
import type { Ctx } from '../core/types.ts';
import { dist, Flag, h } from '../ui/dom.ts';
import { tr } from '../ui/i18n.ts';
import type { Friend } from './friend.ts';
import css from './style.css?inline';

interface Tag { el: HTMLElement; name: HTMLElement; sub: HTMLElement; tf: string; key: string; vis: boolean }
const V = new THREE.Vector3();
export class NetHud {
  private ctx: Ctx; private root: HTMLElement; private off: Flag; private ros: HTMLElement; private tags = new Map<string, Tag>(); private rosKey = ''; private slow = 0;
  constructor(ctx: Ctx) {
    this.ctx = ctx; const s = document.createElement('style'); s.textContent = css; document.head.appendChild(s); const r = this.root = h('div', 'net off', document.getElementById('ui')); this.off = new Flag(r, 'off'); const b = h('div', 'nbox', r); this.ros = h('div', 'nros', b);
  }
  private tag(f: Friend): Tag { let t = this.tags.get(f.peer); if (!t) { const el = h('div', 'ntag', this.root);  t = { el, name: h('b', '', el), sub: h('small', '', el), tf: '', key: '', vis: true }; this.tags.set(f.peer, t); } return t; }
  drop(peer: string) { this.tags.get(peer)?.el.remove(); this.tags.delete(peer); }
  update(list: Friend[], real: number) {
    const c = this.ctx, m = c.state.mode, on = m === 'playing' || m === 'phone' || m === 'dead', W = innerWidth, H = innerHeight; this.off.set(!on || !list.length); if (!on) return; const slow = (this.slow -= real) < 0; if (slow) this.slow = .25;
    for (const f of list) {
      const t = this.tag(f), d = f.pos.distanceTo(c.camera.position), P = f.pos; V.set(P.x, P.y + (f.vehicle ? Math.min(3.4, f.vehicle.spec.size[1] + .35) : 2.05) + d * .012, P.z).project(c.camera); const vis = f.here && V.z < 1 && d < 420 && d > 1.2 && Math.abs(V.x) < 1.1 && Math.abs(V.y) < 1.2 && !(f.vehicle && f.vehicle === c.player.vehicle);
      if (t.vis !== vis) { t.vis = vis; t.el.style.display = vis ? '' : 'none'; } if (!vis) continue; const tf = `translate(${((V.x + 1) * W / 2).toFixed(1)}px,${((1 - V.y) * H / 2).toFixed(1)}px) translateY(-100%)`; if (tf !== t.tf) { t.tf = tf; t.el.style.transform = tf; }
      if (slow) { const sub = f.away ? tr('Away') : d > 30 ? dist(d) : '', key = [f.name, f.color, sub, f.away].join('|'); if (key !== t.key) { t.key = key; t.name.textContent = f.name; t.sub.textContent = sub; t.el.style.setProperty('--c', f.color); t.el.classList.toggle('away', f.away); } }
    }
    if (slow) { const L = list.filter(f => f.here).slice(0, 5).map(f => [f.name, f.color, f.away ? tr('Away') : dist(f.pos.distanceTo(c.player.pos))]), key = JSON.stringify(L); if (key !== this.rosKey) { this.rosKey = key; this.ros.replaceChildren(...L.map(([n, col, s]) => { const e = document.createElement('span'); e.textContent = `${n}, ${s}`; e.style.setProperty('--c', col); return e; })); } }
  }
}
