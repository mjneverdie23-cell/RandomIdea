/** Road traffic simulation. No three.js and no VehicleService here: the host hands out bodies, so node tests can run it. */
import type { World } from '../core/world.ts';
import { LaneNet, SPAWN, type Move } from './lanes.ts';
import { clamp, headingOf, pick, wrap } from './util.ts';

export interface Body { pos: { x: number; y: number; z: number }; vel: { x: number; y: number; z: number }; heading: number; pitch: number; roll: number; speed: number; mode: string; braking: boolean; blinker: number; controls: { horn: boolean }; userData: Record<string, any> }
export interface CarKind { id: string; w: number; l: number; wb: number; weight: number; big: boolean; bus: boolean; accel: number }
export interface Host { spawn(kind: CarKind, x: number, y: number, z: number, heading: number): Body | null; remove(b: Body): void; /** body was stolen, hit or driven off by somebody else */ taken(b: Body): boolean }
export type Light = 'green' | 'amber' | 'red' | null;
export interface Lights { /** light for a way entering a signalled junction */ light(way: number): Light; controlled(way: number): boolean }
/** A place where a street crosses the tram line. */
export interface Crossing { x: number; z: number; closed: boolean }
/** The same seen from the road: where along the edge it is and the stretch to keep free. */
export interface RoadCrossing { t: number; lo: number; hi: number; c: Crossing }
export interface View { x: number; z: number; /** can the player see this spot? */ sees(x: number, y: number, z: number): boolean }

/** Anything a driver must not hit. Boxes: half width, half length, heading. */
export interface Obstacle { x: number; y: number; z: number; hw: number; hl: number; sin: number; cos: number; vx: number; vz: number; agent: Agent | null; person: boolean; body: Body | null }
interface Gate { a: Agent; kind: 'junction' | 'rail' | 'stop'; s: number; e: number; move: Move | null; node: number; way: number; go: boolean; cross: Crossing | null; dwell: number }
export interface Agent {
  id: number; kind: CarKind; body: Body; X: number[]; Y: number[]; Z: number[]; S: number[]; V: number[]; ways: { w: number; inner: boolean; end: number }[]; gates: Gate[]; head: number;
  s: number; v: number; acc: number; lat: number; latT: number; latEnd: number; wait: number; why: string; hard: number; pace: number; panic: number; horn: number; mood: number; leaving: boolean; block: Obstacle | null; gap: number; held: number; /** in an ordinary queue, so nobody should try to pass */ queue: boolean; /** held up by a red light, directly or further ahead: does not count as waiting */ red: boolean;
}
const CELL = 16, BUCKETS = 2048, bucket = (cx: number, cz: number) => (Math.imul(cx, 73856093) ^ Math.imul(cz, 19349663)) & (BUCKETS - 1);
const COMFY = 2.6, HARD = 7.5;
/** Intelligent-driver acceleration towards something `gap` ahead moving at `vl`. */
const follow = (v: number, vt: number, gap: number, vl: number, s0: number, a: number) => { const want = s0 + Math.max(0, v * 1.15 + v * (v - vl) / (2 * Math.sqrt(a * COMFY))); return a * (1 - (v / Math.max(.1, vt)) ** 4 - (want / Math.max(.15, gap)) ** 2); };

export class RoadSim {
  net: LaneNet; world: World | null; host: Host; kinds: CarKind[] = []; lights: Lights = { light: () => null, controlled: () => false };
  agents: Agent[] = []; /** filled by the owner before every think: trams, parked cars, people, the player */
  others: Obstacle[] = []; crossings = new Map<number, RoadCrossing[]>(); busStops = new Map<number, number[]>();
  /** wanted number of moving vehicles, and how many of them are buses */
  target = 45; buses = 5; rand: () => number; near = 95; far = 310; stats = { stuck: 0, spawned: 0, removed: 0, released: 0, /** halts at bus stops */ served: 0 };
  onTaken: (a: Agent) => void = () => {}; onHorn: (a: Agent) => void = () => {};
  private grid: Obstacle[][] = Array.from({ length: BUCKETS }, () => []); private used: number[] = []; private pool: Obstacle[] = []; private at: Map<number, Gate[]> = new Map(); private tick = 0; private seq = 1; private spawnT = 0; private cells = new Map<number, number[]>(); private buf: number[] = []; private lastX = 1e9; private lastZ = 1e9; private P = { x: 0, y: 0, z: 0 }; private Q = { x: 0, y: 0, z: 0 };
  constructor(net: LaneNet, host: Host, world: World | null, rand: () => number = Math.random) {
    this.net = net; this.host = host; this.world = world; this.rand = rand;
    // spawn index: every way sits in the 100 m cells it passes through
    for (const e of net.g.edges) for (const w of [e.id * 2, e.id * 2 + 1]) { if (!net.ok[w] || e.len < 9) continue; let last = NaN; for (let t = 0; t <= e.len; t += 25) { const p = net.g.at(e, t), k = Math.floor(p.x / 100) * 4096 + Math.floor(p.z / 100); if (k !== last) { last = k; let L = this.cells.get(k); if (!L) this.cells.set(k, L = []); if (!L.includes(w)) L.push(w); } } }
  }
  // ---- path building
  private push(a: Agent, x: number, y: number, z: number, v: number) {
    const n = a.X.length; let s = 0;
    if (n) { const l = Math.hypot(x - a.X[n - 1], z - a.Z[n - 1]); if (l < .06) return; s = a.S[n - 1] + l;
      if (n > 1) { const ax = a.X[n - 1] - a.X[n - 2], az = a.Z[n - 1] - a.Z[n - 2], la = Math.hypot(ax, az) || 1, k = Math.abs(wrap(Math.atan2(x - a.X[n - 1], a.Z[n - 1] - z) - Math.atan2(ax, -az))) / Math.max(1.4, (la + l) / 2); if (k > .004) a.V[n - 1] = Math.max(2.4, Math.min(a.V[n - 1], Math.sqrt((a.kind.big ? 1.9 : 2.7) / k))); } }
    a.X.push(x); a.Y.push(y); a.Z.push(z); a.S.push(s); a.V.push(v);
  }
  private append(a: Agent, w: number, fromT = 0) {
    const net = this.net, last = a.ways[a.ways.length - 1], e = net.edge(w), inner = e.oneway !== 0 && e.width >= 8.5 && this.rand() < .35, lim = Math.max(3, e.speed / 3.6 * a.pace), L = net.lane(w, inner);
    if (last) {
      const m = net.move(last.w, w, last.inner, inner), ctl = this.lights.controlled(last.w), i0 = a.S.length - 1, s0 = a.S[i0]; for (let i = 3; i < m.p.length; i += 3) this.push(a, m.p[i], m.p[i + 1], m.p[i + 2], lim);
      if (net.deg[m.node] >= 3 || ctl) a.gates.push({ a, kind: 'junction', s: s0 - .4, e: a.S[a.S.length - 1], move: m, node: m.node, way: ctl ? last.w : -1, go: false, cross: null, dwell: 0 });
    }
    const p = L.p; if (!a.X.length) this.push(a, p[0], p[1], p[2], lim); const base = a.S[a.S.length - 1];
    for (let i = last || a.X.length ? 3 : 0; i < p.length; i += 3) this.push(a, p[i], p[i + 1], p[i + 2], lim);
    const total = a.S[a.S.length - 1] - base, sOf = (t: number) => base + clamp((w & 1 ? e.len - t : t) - L.trimA, 0, total);
    for (const c of this.crossings.get(w >> 1) ?? []) { const from = (w & 1 ? e.len - c.hi : c.lo) - L.trimA, j = a.gates[a.gates.length - 1], back = from < -.5 && last && j?.kind === 'junction' && j.move?.to === w; a.gates.push({ a, kind: 'rail', s: back ? j.s - .05 : base + Math.min(from, total), e: base + Math.max(from + 1, (w & 1 ? e.len - c.lo : c.hi) - L.trimA), move: null, node: -1, way: -1, go: false, cross: c.c, dwell: 0 }); }
    if (a.kind.bus) for (const t of this.busStops.get(w) ?? []) a.gates.push({ a, kind: 'stop', s: sOf(t), e: sOf(t) + 1, move: null, node: -1, way: -1, go: false, cross: null, dwell: 8 + this.rand() * 7 });
    if (a.gates.length > 1) a.gates.sort((x, y) => x.s - y.s);
    a.ways.push({ w, inner, end: a.S[a.S.length - 1] }); void fromT;
  }
  /** Keep 90 m of path ahead and drop what is behind. */
  private extend(a: Agent) {
    let guard = 0;
    while (!a.leaving && a.S[a.S.length - 1] - a.s < 95 && guard++ < 30) {
      const w = a.ways[a.ways.length - 1].w, n = this.net.next(w, this.buf); if (!n.length || this.net.exits.has(this.net.end(w))) { a.leaving = true; break; }
      const seen = a.ways.map(q => q.w >> 1); this.append(a, n.length === 1 ? n[0] : pick(n, v => this.net.weight(w, v, a.kind.big) * (seen.includes(v >> 1) ? .1 : 1), this.rand()));
    }
    const cut = a.s - a.kind.l - 6; let k = 0; while (k + 2 < a.S.length && a.S[k + 1] < cut) k++;
    if (k > 40) { a.X.splice(0, k); a.Y.splice(0, k); a.Z.splice(0, k); a.S.splice(0, k); a.V.splice(0, k); a.head = Math.max(0, a.head - k); while (a.ways.length > 1 && a.ways[0].end < cut) a.ways.shift(); }
    while (a.gates.length && a.gates[0].e < a.s - a.kind.l / 2 - .5) a.gates.shift();
  }
  private idx(a: Agent, s: number, from = a.head) { let i = clamp(from, 0, a.S.length - 2); while (i > 0 && a.S[i] > s) i--; while (i < a.S.length - 2 && a.S[i + 1] < s) i++; return i; }
  private latAt(a: Agent, s: number) { const t = s > a.latEnd ? 0 : a.latT, d = s > a.latEnd ? s - Math.max(a.s, a.latEnd) : s - a.s, from = s > a.latEnd && a.latEnd > a.s ? a.latT : a.lat; return from + clamp(t - from, -Math.max(0, d) * .7, Math.max(0, d) * .7); }
  point(a: Agent, s: number, i: number, out: { x: number; y: number; z: number }, lat = this.latAt(a, s)) {
    const l = a.S[i + 1] - a.S[i] || 1e-6, f = (s - a.S[i]) / l, dx = (a.X[i + 1] - a.X[i]) / l, dz = (a.Z[i + 1] - a.Z[i]) / l; out.x = a.X[i] + dx * f * l - dz * lat; out.y = a.Y[i] + (a.Y[i + 1] - a.Y[i]) * clamp(f, 0, 1); out.z = a.Z[i] + dz * f * l + dx * lat; return out;
  }
  // ---- neighbours
  private insert(o: Obstacle) { const r = Math.hypot(o.hw, o.hl) + 1.8, x0 = Math.floor((o.x - r) / CELL), x1 = Math.floor((o.x + r) / CELL), z0 = Math.floor((o.z - r) / CELL), z1 = Math.floor((o.z + r) / CELL); for (let z = z0; z <= z1; z++) for (let x = x0; x <= x1; x++) { const k = bucket(x, z), b = this.grid[k]; if (!b.length) this.used.push(k); b.push(o); } }
  private rebuild() {
    for (const k of this.used) this.grid[k].length = 0; this.used.length = 0; for (const L of this.at.values()) L.length = 0; if (this.at.size > 4000) this.at.clear();
    this.agents.forEach((a, i) => {
      const o = this.pool[i] ??= { x: 0, y: 0, z: 0, hw: 1, hl: 2, sin: 0, cos: 1, vx: 0, vz: 0, agent: null, person: false, body: null }, b = a.body; o.x = b.pos.x; o.y = b.pos.y; o.z = b.pos.z; o.hw = a.kind.w / 2; o.hl = a.kind.l / 2; o.sin = Math.sin(b.heading); o.cos = Math.cos(b.heading); o.vx = o.sin * a.v; o.vz = -o.cos * a.v; o.agent = a; o.body = b; this.insert(o);
      for (const g of a.gates) if (g.kind === 'junction') { if (g.s - a.s > 75) break; let L = this.at.get(g.node); if (!L) this.at.set(g.node, L = []); L.push(g); }
    });
    for (const o of this.others) this.insert(o);
  }
  /** First thing in the way along the own path. Sets a.block and a.gap. lat overrides the sideways offset (for planning a way round). */
  private scan(a: Agent, reach: number, lat?: number): boolean {
    const front = a.s + a.kind.l / 2, hw = a.kind.w / 2, step = 1.7, n = Math.ceil(reach / step), P = this.P; let i = this.idx(a, front); a.block = null; a.gap = 1e9;
    for (let k = 0; k <= n; k++) {
      const s = front + k * step; if (s > a.S[a.S.length - 1]) break; while (i < a.S.length - 2 && a.S[i + 1] < s) i++; this.point(a, s, i, P, lat); const L = this.grid[bucket(Math.floor(P.x / CELL), Math.floor(P.z / CELL))]; if (!L.length) continue;
      const l = a.S[i + 1] - a.S[i] || 1e-6, dx = (a.X[i + 1] - a.X[i]) / l, dz = (a.Z[i + 1] - a.Z[i]) / l;
      for (const o of L) {
        if (o.agent === a || Math.abs(o.y - P.y) > 3.2) continue; const c = o.sin * dx - o.cos * dz, ac = Math.abs(c), wide = c < -.6 ? .06 : lat !== undefined ? .12 : o.agent ? .22 : .28, mAcross = ac * (hw + wide) + (1 - ac) * .3, mAlong = (1 - ac) * (hw + .25) + ac * .3;
        for (let pass = 0; pass < 2; pass++) {
          let ox = o.x, oz = o.z; if (pass) { if (o.agent || o.vx * o.vx + o.vz * o.vz < .09) break; const t = Math.min(1.6, k * step / Math.max(3, a.v)); ox += o.vx * t; oz += o.vz * t; }
          const x = P.x - ox, z = P.z - oz; if (Math.abs(x * o.cos + z * o.sin) > o.hw + mAcross || Math.abs(x * o.sin - z * o.cos) > o.hl + mAlong) continue;
          if (o.agent && k < 2 && o.agent.block?.agent === a && o.agent.id > a.id) continue;   // two cars nose to nose: the older one goes first
          a.block = o; a.gap = Math.max(0, k * step - .3); return true;
        }
      }
    }
    return false;
  }
  /** Does o go before m? Always decided one way or the other. */
  private prior(o: Move, m: Move): boolean { const a = this.claim(o, m), b = this.claim(m, o); return a === b ? o.id < m.id : a; }
  private claim(o: Move, m: Move): boolean {
    const ro = this.net.rank(o.from), rm = this.net.rank(m.from), d = wrap(this.net.dir(o.from, 1) - this.net.dir(m.from, 1)); if (ro < rm - .9) return true; if (rm < ro - .9) return false;
    if (Math.abs(d) > 2.4) return m.turn < -.5 && o.turn > -.5; return d < -.3;                // oncoming traffic, else the car from the right
  }
  private mustWait(a: Agent, g: Gate, D: number): boolean {
    const L = this.at.get(g.node); if (!L || L.length < 2) return false; const clear = (D + g.e - g.s + a.kind.l) / Math.max(4.2, a.v) + .7;
    for (const q of L) {
      const o = q.a; if (o === a || !q.move || !g.move || !this.net.conflict(q.move, g.move)) continue; const of = o.s + o.kind.l / 2;
      if (!q.go && o.wait > 18 && a.wait < o.wait - 8 && q.s - of < 3 && D > a.v * a.v / 5 + 1 && (q.way < 0 || this.lights.light(q.way) === 'green')) return true;   // let in someone who has waited long
      if (q.go || of > q.s + .3) { if (o.s - o.kind.l / 2 > q.e) continue; if (o.v < .2 && o.wait > 6 && a.wait > 8 && o.block?.agent === a) continue; return true; }
      if (q.way >= 0 && this.lights.light(q.way) !== 'green') continue; if (!this.prior(q.move, g.move) || o.why === 'exit' && o.v < .3) continue;
      if (a.wait > 18 && q.s - of > o.v * o.v / 5 + 1.5) continue;   // after a long wait somebody lets them in
      const d = q.s - of, t = o.v < .6 ? (d < 4 ? 1.2 : 99) : d / o.v; if (t > (a.wait > 15 ? Math.min(clear, 2) : clear)) continue; if (o.v < .3 && a.wait > 2 + (a.id % 5) * .5 && (a.wait > o.wait || a.wait > 9)) continue; return true;
    }
    return false;
  }
  /** Metres until the bus in front halts at its stop, 0 when it is no such bus. */
  private halt(o: Obstacle): number { const b = o.agent; if (!b?.kind.bus) return 0; for (const g of b.gates) { const d = g.s - b.s - b.kind.l / 2; if (d > 30) break; if (g.kind === 'stop' && g.dwell > 0) return Math.max(0, d); } return 0; }
  /** Never stop on the tracks: is there space behind the crossing? */
  private roomBeyond(a: Agent, g: Gate, D: number): boolean {
    const need = g.e - g.s + a.kind.l + 1; if (a.block && a.gap < D + need && Math.hypot(a.block.vx, a.block.vz) < 1.5) return false;
    for (const q of a.gates) { if (q === g || q.s < g.s) continue; if (q.s > g.s + need) break; if (q.kind === 'rail') { if (q.cross!.closed) return false; continue; } if (q.kind === 'stop' && q.dwell > 0) return false; if (q.way >= 0 && this.lights.light(q.way) !== 'green') return false; }
    return true;
  }
  // ---- decisions
  private think(a: Agent) {
    this.extend(a); const v = a.v, k = a.kind, front = a.s + k.l / 2, brake = v * v / (2 * COMFY), reach = brake + v * 1.4 + 9; let acc = k.accel, why = '';
    // speed limits and bends ahead
    let i = this.idx(a, a.s), vt = Math.min(a.V[i], a.V[Math.min(i + 1, a.V.length - 1)]) * (a.panic > 0 ? 1.7 : 1);
    for (let j = i + 1; j < a.S.length && a.S[j] < a.s + reach; j++) { const lim = a.V[j] * (a.panic > 0 ? 1.4 : 1); if (lim < v || lim < vt) { const now = Math.sqrt(lim * lim + 2 * 1.9 * Math.max(0, a.S[j] - a.s - 1)); if (now < vt) vt = now; } }
    if (Math.abs(a.latT - a.lat) > .2 || Math.abs(a.lat) > .5) vt = Math.min(vt, 5); if (a.held > 0) vt = 0;
    acc = v > vt + .3 ? Math.max(-4.5, (vt - v) * 1.6) : Math.min(acc, k.accel * (1 - (v / Math.max(.3, vt)) ** 4));
    // whatever stands or drives in front
    if (this.scan(a, reach)) { const o = a.block!, f = Math.max(0, o.vx * Math.sin(a.body.heading) - o.vz * Math.cos(a.body.heading)), t = follow(v, Math.max(vt, .5), a.gap, f, o.agent ? 1.9 : o.person ? 2.6 : 3.4, k.accel); if (t < acc) { acc = t; why = 'block'; } }
    let trapped = false, rails = -1e9;   // standing on the rails with a tram coming: get off, whatever the lights say
    for (const g of a.gates) {
      const D = g.s - front; if (g.kind === 'rail' && g.go) { rails = Math.max(rails, g.e); if (g.cross!.closed) trapped = true; } if (D > reach) break; if (g.go || D < -.6) { if (g.kind !== 'stop') { g.go = true; continue; } } let stop = false;
      if (g.kind === 'rail') { if (D > v * v / 14 - 1 && g.s > rails + k.l + 1 && (g.cross!.closed || D < brake + 9 && !this.roomBeyond(a, g, D))) stop = true; if (stop) why = 'rail'; }
      else if (g.kind === 'stop') { if (g.dwell <= 0 || D < -3) continue; stop = true; why = 'stop'; }
      else {
        const col = g.way >= 0 ? this.lights.light(g.way) : null; if (a.panic <= 0 && !trapped && (col === 'red' || col === 'amber' && D > v * v / 9)) { stop = true; why = 'signal'; }
        else if (this.net.deg[g.node] >= 3) {
          const minor = g.way < 0 && this.net.g.nodes[g.node].edges.some(id => (this.net.ok[id * 2] || this.net.ok[id * 2 + 1]) && this.net.rank(id * 2) < this.net.rank(g.move!.from) - .9); if (minor && a.panic <= 0) { const lim = Math.sqrt(20 + 2 * 2.2 * Math.max(0, D)); if (v > lim) acc = Math.min(acc, (lim - v) * 2); }
          if (D < brake + 7 + v * .5) { if (this.mustWait(a, g, Math.max(0, D))) { stop = true; why = 'yield'; } else if (a.block && a.gap + this.halt(a.block) < D + g.e - g.s + k.l + 2.1 && (Math.hypot(a.block.vx, a.block.vz) < 1.2 || this.halt(a.block)) && a.wait < 25 && a.gap > D - 1) { stop = true; why = 'exit'; } else if (D < Math.max(1.2, v * v / 8 + .8)) { g.go = true; continue; } }
        }
      }
      if (stop) { acc = Math.min(acc, follow(v, Math.max(vt, .5), Math.max(.05, D + .5), 0, .5, k.accel)); if (D < .5 && v < .8) acc = Math.min(acc, -2); break; }
    }
    a.acc = clamp(acc, -HARD, k.accel); a.why = v < .5 ? why : ''; a.red = why === 'signal' || why === 'block' && !!a.block?.agent?.red; a.queue = why !== '' && (why !== 'block' || !!a.block?.agent?.queue);
    if (a.wait > 3.5 && why === 'block' && a.block && !a.latT && !a.block.person) this.goRound(a);
    if (a.wait > 2.2 && why === 'block' && a.block && !a.block.agent && a.horn <= -a.mood) { a.horn = .5 + a.mood * .04; this.onHorn(a); }
  }
  /** Something stationary blocks the lane: look for room to pass it. */
  private goRound(a: Agent) {
    const o = a.block!; if (Math.hypot(o.vx, o.vz) > .3 || o.agent && (o.agent.queue || o.agent.wait < 60 && !o.agent.held) || a.kind.big && a.wait < 8) return; const end = a.s + a.kind.l / 2 + a.gap + 2 * Math.max(o.hl, o.hw) + 3, reach = end - a.s + 3, gap = a.gap;
    for (const lat of [-1.7, -2.3, -2.9, 1.5, -3.5, 2.2]) {
      if (this.scan(a, reach, lat)) { continue; } let bad = false;
      if (this.world) for (let s = a.s + 2; s < end && !bad; s += 2.5) { this.point(a, s, this.idx(a, s), this.P, lat); bad = this.world.buildingAt(this.P.x, this.P.z, this.P.y + .4, 1) >= 0 || this.world.isWater(this.P.x, this.P.z); }
      if (!bad && lat < 0) for (const q of this.agents) { if (q === a || q.v < 1) continue; const dx = q.body.pos.x - a.body.pos.x, dz = q.body.pos.z - a.body.pos.z; if (Math.hypot(dx, dz) < 38 && Math.cos(q.body.heading - a.body.heading) < -.5 && dx * Math.sin(a.body.heading) - dz * Math.cos(a.body.heading) > 0) { bad = true; break; } }
      if (bad) continue; a.latT = lat; a.latEnd = end; a.wait = 1; break;
    }
    a.block = o; a.gap = gap;
  }
  // ---- moving
  private move(a: Agent, dt: number, detail: boolean) {
    a.v = Math.max(0, a.v + a.acc * dt); if (a.v < .05 && a.acc <= 0) a.v = 0; const ds = a.v * dt; a.s += ds; a.hard = lerpTo(a.hard, a.acc, dt * 6);
    if (a.latT && a.s > a.latEnd) a.latT = 0; a.lat += clamp((a.latT || 0) - a.lat, -ds * .7, ds * .7); if (a.panic > 0) a.panic -= dt; if (a.held > 0) a.held -= dt; a.horn -= dt; if (a.v >= .3) a.wait = 0; else if (!a.red) a.wait += dt;
    const g = a.gates[0]; for (const q of a.gates) if (q.kind === 'stop' && q.dwell > 0 && a.v < .3 && q.s - a.s - a.kind.l / 2 < 1.4) { q.dwell -= dt; if (q.dwell <= 0) this.stats.served++; } void g;
    a.head = this.idx(a, a.s); const b = a.body, h = a.kind.wb / 2, i1 = this.idx(a, a.s + h), i0 = this.idx(a, a.s - h), f = this.point(a, a.s + h, i1, this.P, this.latNow(a, a.s + h)), r = this.point(a, a.s - h, i0, this.Q, this.latNow(a, a.s - h)); let fy = f.y, ry = r.y, roll = 0;
    const hd = headingOf(f.x - r.x, f.z - r.z);
    if (detail && this.world) { const W = this.world; fy = W.groundAt(f.x, f.z, f.y + .8, G).y; ry = W.groundAt(r.x, r.z, r.y + .8, G).y; const c = Math.cos(hd) * a.kind.w * .42, s = Math.sin(hd) * a.kind.w * .42, x = (f.x + r.x) / 2, z = (f.z + r.z) / 2, y = (fy + ry) / 2 + .8; roll = Math.atan2(W.groundAt(x + c, z + s, y, G).y - W.groundAt(x - c, z - s, y, G).y, a.kind.w * .84); if (Math.abs(fy - f.y) > 1.5) fy = f.y; if (Math.abs(ry - r.y) > 1.5) ry = r.y; }
    b.heading = hd; b.pos.x = (f.x + r.x) / 2; b.pos.y = (fy + ry) / 2; b.pos.z = (f.z + r.z) / 2; const e = Math.min(1, dt * 9); b.pitch += (Math.atan2(fy - ry, a.kind.wb) + clamp(a.hard * .006, -.03, .02) - b.pitch) * e; b.roll += (clamp(-roll, -.2, .2) - b.roll) * e;
    b.speed = a.v; b.vel.x = Math.sin(hd) * a.v; b.vel.z = -Math.cos(hd) * a.v; b.vel.y = 0; b.braking = a.acc < -.7 || a.v < .1; b.controls.horn = a.horn > 0;
    let bl = 0; if (a.latT || Math.abs(a.lat) > .6) bl = a.latT < 0 ? -1 : 1; for (const q of a.gates) { if (q.s - a.s > 38) break; if (q.kind === 'stop' && q.dwell > 0) { bl = 1; break; } if (q.move && Math.abs(q.move.turn) > .6 && q.e > a.s) { bl = q.move.turn > 0 ? 1 : -1; break; } } if (a.held > 0) bl = 2; b.blinker = bl;
  }
  private latNow(a: Agent, s: number) { const d = s - a.s; return a.lat + clamp((a.latT || 0) - a.lat, -Math.abs(d) * .7, Math.abs(d) * .7) * Math.sign(d) * (a.latT || Math.abs(a.lat) > .01 ? 1 : 0); }
  // ---- population
  /** Is there room for a car of this length here? */
  free(x: number, z: number, r: number): boolean { for (const a of this.agents) if (Math.hypot(a.body.pos.x - x, a.body.pos.z - z) < r + a.kind.l / 2) return false; for (const o of this.others) if (Math.hypot(o.x - x, o.z - z) < (o.person ? 4 : r * .6 + o.hl)) return false; return true; }
  add(w: number, t: number, kind: CarKind): Agent | null {
    const net = this.net, p = net.lane(w).p, a: Agent = { id: this.seq++, kind, body: null as any, X: [], Y: [], Z: [], S: [], V: [], ways: [], gates: [], head: 0, s: 0, v: 0, acc: 0, lat: 0, latT: 0, latEnd: 0, wait: 0, why: '', hard: 0, pace: .88 + this.rand() * .2, panic: 0, horn: -5, mood: 4 + this.rand() * 9, leaving: false, block: null, gap: 0, held: 0, queue: false, red: false };
    void p; this.append(a, w); const len = a.S[a.S.length - 1]; a.s = clamp(t, Math.min(len / 2, kind.l / 2 + .5), Math.max(len / 2, len - kind.l / 2 - 1)); for (const g of a.gates) if (g.s < a.s + kind.l / 2) g.go = true, g.dwell = 0;
    const i = this.idx(a, a.s), q = this.point(a, a.s, i, this.P, 0), x = q.x, y = q.y, z = q.z; if (!this.free(x, z, kind.l / 2 + 7)) return null; const b = this.host.spawn(kind, x, y, z, headingOf(a.X[i + 1] - a.X[i], a.Z[i + 1] - a.Z[i])); if (!b) return null;
    a.body = b; a.v = Math.min(a.V[i], 9) * .8; b.userData.agent = a; this.agents.push(a); this.stats.spawned++; this.extend(a); this.move(a, .001, true); return a;
  }
  remove(a: Agent) { const i = this.agents.indexOf(a); if (i >= 0) { this.agents[i] = this.agents[this.agents.length - 1]; this.agents.pop(); } delete a.body.userData.agent; }
  private trySpawn(view: View, min: number, wantBus: boolean): boolean {
    const r = Math.sqrt(min * min + this.rand() * (this.far * this.far - min * min)), th = this.rand() * 2 * Math.PI, x = view.x + Math.cos(th) * r, z = view.z + Math.sin(th) * r, L = this.cells.get(Math.floor(x / 100) * 4096 + Math.floor(z / 100)); if (!L) return false;
    const kind = pick(this.kinds.filter(k => k.bus === wantBus), k => k.weight, this.rand()); if (!kind) return false;
    const w = pick(L, q => { const e = this.net.edge(q); return kind.big && (e.cls > 4 || e.len < kind.l + 6) ? 0 : SPAWN[e.cls] * Math.min(120, e.len); }, this.rand()), e = this.net.edge(w); if (kind.big && e.cls > 4) return false;
    const t = this.rand() * e.len, p = this.net.g.at(e, t), d = Math.hypot(p.x - view.x, p.z - view.z); if (d < min || d > this.far + 60 || Math.abs(p.x) > 4060 || Math.abs(p.z) > 4060) return false; if (d < 320 && view.sees(p.x, p.y + 1.2, p.z)) return false; return !!this.add(w, t, kind);
  }
  /** Boxes of all driven cars, as of the last refresh. */
  boxes(): Obstacle[] { return this.pool.slice(0, this.agents.length); }
  frighten(x: number, z: number, r: number, secs: number) { for (const a of this.agents) if (Math.hypot(a.body.pos.x - x, a.body.pos.z - z) < r) a.panic = Math.max(a.panic, secs * (.6 + this.rand() * .6)); }
  /** Take every car away; the next update starts afresh. */
  clear() { for (const a of [...this.agents]) { this.remove(a); this.host.remove(a.body); } this.lastX = 1e9; }
  update(dt: number, view: View) {
    if (dt <= 0) return; const jump = Math.hypot(view.x - this.lastX, view.z - this.lastZ) > 150; this.lastX = view.x; this.lastZ = view.z; if (jump) this.lastX = view.x;
    this.tick++; if (this.tick % 3 === 0 || jump) this.rebuild();
    for (let i = this.agents.length - 1; i >= 0; i--) {
      const a = this.agents[i], b = a.body; if (this.host.taken(b)) { this.remove(a); this.stats.released++; this.onTaken(a); continue; }
      if ((a.id + this.tick) % 3 === 0) this.think(a); const d = Math.hypot(b.pos.x - view.x, b.pos.z - view.z); this.move(a, dt, d < 130);
      const done = a.leaving && a.s > a.S[a.S.length - 1] - a.kind.l, stuck = a.wait > 40 && a.why !== 'signal'; if (done || d > this.far + 110 || (this.tick + a.id) % 40 === 0 && (d > this.far + 25 || stuck || this.agents.length > this.target * 1.3) && !view.sees(b.pos.x, b.pos.y + 1, b.pos.z) || a.wait > 90) { if (a.wait > 40) this.stats.stuck++; this.remove(a); this.host.remove(b); this.stats.removed++; }
    }
    this.spawnT -= dt; if (jump) { for (let k = 0; k < this.target * 8 && this.agents.length < this.target; k++) this.trySpawn(view, 28, this.agents.filter(a => a.kind.bus).length < this.buses && this.rand() < .3); }
    else if (this.spawnT <= 0 && this.agents.length < this.target) { this.spawnT = .12; let nb = 0; for (const a of this.agents) if (a.kind.bus) nb++; for (let k = 0; k < 3; k++) if (this.trySpawn(view, this.near, nb < this.buses && this.rand() < .5)) break; }
  }
}
const G = { y: 0, nx: 0, ny: 1, nz: 0, surface: 1, water: false, deck: null as 'bridge' | 'tunnel' | null };
const lerpTo = (a: number, b: number, t: number) => a + (b - a) * Math.min(1, t);
