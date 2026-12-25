/** Where all scheduled transport is right now, as a list of numbers, so that players in the same city see the same trams, lifts, trains, ferry and traffic lights. */
import type { Bybanen } from './bybanen.ts';
import type { Harbour } from './ships.ts';
import type { Lifts } from './lifts.ts';
import type { SignalPlan } from './signals.ts';
import type { Trains } from './trains.ts';
import { clamp } from './util.ts';
interface Parts { plan: SignalPlan | null; tram: Bybanen | null; lifts: Lifts | null; trains: Trains | null; harbour: Harbour | null }
const STATES = ['away', 'in', 'wait', 'out'] as const, r2 = (v: number) => Math.round(v * 100) / 100;
/** The slower a thing is corrected the less it shows; bigger gaps are closed in one step. */
const JUMP = 14, EASE = 1.6;
export class Timetable {
  private p: Parts; private fix = new Map<{ s: number }, number>();
  constructor(p: Parts) { this.p = p; }
  private pairs() { const l = this.p.lifts; return [l?.fun, l?.gon]; }
  private boats() { return this.p.harbour?.ships.filter(s => !s.loop) ?? []; }
  get(): number[] {
    const { plan, tram, trains } = this.p, o = [r2(plan?.clock ?? 0)], T = tram?.sim.trams ?? [], N = trains?.trains ?? [], B = this.boats(); o.push(T.length); for (const t of T) o.push(t.route, r2(t.s), r2(t.v), t.stop, r2(t.dwell), t.doors ? 1 : 0);
    for (const q of this.pairs()) o.push(q ? Math.round(q.x * 1e5) / 1e5 : 0, q ? r2(q.v) : 0, q?.dir ?? 1, q ? r2(q.dwell) : 0); o.push(N.length); for (const t of N) o.push(STATES.indexOf(t.state), r2(t.s), r2(t.v), r2(t.t)); o.push(B.length); for (const s of B) o.push(r2(s.s), s.dir, r2(s.v), r2(s.dwell), s.at); return o;
  }
  /** Take over someone else's timetable, written `age` seconds ago. */
  set(a: number[], age: number) {
    const { plan, tram, trains } = this.p; let i = 0; const next = () => a[i++] ?? 0; age = clamp(age, 0, 6); const clock = next(); if (plan && Math.abs(plan.clock - clock - age) > .25) plan.clock = Math.max(0, clock + age);
    const T = tram?.sim.trams ?? [], n = next(); if (n !== T.length || n > 40) return;
    for (const t of T) { const route = next(), s = next(), v = next(), stop = next(), dwell = next(), doors = next(), R = tram!.sim.routes[route]; if (!R) continue; const to = clamp(s + (dwell > 0 ? 0 : v * age), 0, R.path.len - .5); if (route !== t.route || Math.abs(to - t.s) > JUMP) { t.s = to; this.fix.delete(t); } else this.fix.set(t, to - t.s); t.route = route; t.v = clamp(v, 0, 30); t.stop = clamp(Math.round(stop), 0, R.stops.length); t.dwell = Math.max(0, dwell - age); t.doors = !!doors && t.dwell > 1.6; if (dwell > 0 && !t.dwell) t.dwell = .05; }
    for (const q of this.pairs()) { const x = next(), v = next(), dir = next(), dwell = next(); if (!q) continue; q.v = clamp(v, 0, q.top); q.dir = dir < 0 ? -1 : 1; q.dwell = Math.max(0, dwell - age); if (dwell > 0 && !q.dwell) q.dwell = .02; q.x = clamp(x + (dwell > 0 ? 0 : v * q.dir * age / q.len), 0, 1); }
    const N = trains?.trains ?? []; if (next() !== N.length) return; for (const t of N) { const st = STATES[next()] ?? 'away', s = next(), v = next(), w = next(); if (st !== t.state || Math.abs(s + v * age - t.s) > JUMP) t.s = s + v * age; else this.fix.set(t, s + v * age - t.s); t.state = st; t.v = clamp(v, 0, 40); t.t = w - age; }
    const B = this.boats(); if (next() !== B.length) return; for (const q of B) { const s = next(), dir = next(), v = next(), dwell = next(), at = next(); q.dir = dir < 0 ? -1 : 1; q.v = clamp(v, 0, 30); q.dwell = Math.max(0, dwell - age); if (dwell > 0 && !q.dwell) q.dwell = .02; q.at = clamp(Math.round(at), -1, 1); const to = clamp(s + v * q.dir * age, 0, q.path.len); if (Math.abs(to - q.s) > JUMP) q.s = to; else this.fix.set(q, to - q.s); }
  }
  /** Spread small corrections over the next seconds. */
  update(dt: number) { for (const [t, f] of this.fix) { const d = clamp(f, -EASE * dt, EASE * dt); t.s += d; if (Math.abs(f - d) < .01) this.fix.delete(t); else this.fix.set(t, f - d); } }
}
