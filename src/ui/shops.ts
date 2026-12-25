/** Food stalls and garages: map markers with one simple action each. */
import type { Ctx } from '../core/types.ts';
import { addMoney, setState } from '../core/state.ts';
import { SHOPS } from './places.ts';
import { kr } from './dom.ts';
export class Shops {
  private t = 0; private near: (typeof SHOPS)[number] | null = null; private shown = '';
  init(ctx: Ctx) { for (const s of SHOPS) { const n = ctx.roads.nearest(s.x, s.z, 90, s.kind === 'garage' ? e => e.cls >= 4 && e.cls <= 8 && !(e.flags & 3) : e => e.cls >= 5 && e.cls <= 10 && !(e.flags & 3)); if (n) { const o = n.edge.width / 2 - .5, r = ctx.world.collide(n.x - n.dirZ * o, n.z + n.dirX * o, .6); s.x = r.x; s.z = r.z; } } }
  update(dt: number, ctx: Ctx) {
    const p = ctx.player; if ((this.t -= dt) < 0) { this.t = .5; let b = 70; this.near = null; for (const s of SHOPS) { const d = Math.hypot(s.x - p.pos.x, s.z - p.pos.z); if (d < b) { b = d; this.near = s; } } const id = this.near ? 'shop' : ''; if (this.near) ctx.ui.setMarker({ id: 'shop', x: this.near.x, z: this.near.z, icon: this.near.kind === 'food' ? 'food' : 'wrench', color: '#9cc26e', world: true, radius: this.near.kind === 'garage' ? 2.6 : 1 }); else if (this.shown) ctx.ui.removeMarker('shop'); this.shown = id; }
    const s = this.near, v = p.vehicle; if (!s || ctx.state.mode !== 'playing') return; const d = Math.hypot(s.x - p.pos.x, s.z - p.pos.z);
    if (s.kind === 'food' && !v && d < 2.4) p.offer({ id: 'shop', key: 'E', dist: d * .5, label: ctx.state.health >= 100 ? `${s.n}: you are full` : `Buy ${s.what}, ${kr(s.price)}`, run: () => { if (ctx.state.health >= 100) return; if (ctx.state.money < s.price) { ctx.audio.play('error'); ctx.ui.toast('Not enough money'); return; } addMoney(ctx, -s.price); setState(ctx, { health: Math.min(100, ctx.state.health + 40), stamina: 100 }); ctx.audio.play('cash'); ctx.ui.toast(`${s.n}: ${s.what}. Takk!`); } });
    if (s.kind === 'garage' && v && d < 6 && Math.abs(v.speed) < 3 && v.driver === 'player' && v.spec.kind !== 'escooter') p.offer({ id: 'shop', key: 'E', dist: .1, label: v.health >= 99 ? `${s.n}: nothing to repair` : `Repair ${v.spec.name}, ${kr(s.price)}`, run: () => { if (v.health >= 99) return; if (ctx.state.money < s.price) { ctx.audio.play('error'); ctx.ui.toast('Not enough money'); return; } addMoney(ctx, -s.price); v.health = 100; v.userData.damage = 0; ctx.audio.play('reload', { pos: v.pos }); ctx.audio.play('cash'); ctx.ui.toast('Good as new, apart from the smell'); } });
  }
}
