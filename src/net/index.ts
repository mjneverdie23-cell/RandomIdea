/** Playing together: everyone who has the game's page open and plays is in the same city. Works alone when there is no line to others. */
import * as THREE from 'three';
import type { Ctx, NetService, System, Vehicle } from '../core/types.ts';
import type { Player } from '../people/player.ts';
import { dist, store } from '../ui/dom.ts';
import { tr } from '../ui/i18n.ts';
import { Cars } from './cars.ts';
import { Friend } from './friend.ts';
import { NetHud } from './hud.ts';
import { page, type Host } from './page.ts';
import { clean, fit, leader, MAX_NAME, packBody, packCar, packClock, packShared, read, VERSION, type Body } from './proto.ts';
import { connect, hosted, type Change, type Line } from './room.ts';

const RATE = 14, NEAR = 300, FAR = 380, KEYS = ['v', 'n', 'a', 'u', 's', 'r', 'p', 'k', 'g', 'c', 'o', 'who'];
export function create(): System {
  let ctx: Ctx, line: Line | null = null, cars: Cars, hud: NetHud, status: Host['status'] = 'off', online = store.get('online') !== '0', nick = clean(store.get('nick'), MAX_NAME), look = +(store.get('look') ?? -1);
  const friends = new Map<string, Friend>(), born = Date.now(); let me = '', rank = 0, idle = 0, started = false, boss: Friend | null = null, next = 0, last = performance.now(), real = .016, again = 0, act: unknown = null, goal: { x: number; z: number } | null = null, tableAt = 0, heardTable = 0, wrapped = false, looked = false, aside = false, down = 0, chase: { f: Friend; until: number } | null = null;
  /** Milliseconds, steady like the wall clock but tied to the steps the physics has taken, so that what we send fits its time exactly. */
  let steps = 0, base = NaN, stamp = 0; const tick = () => { const t = performance.now(), e = t - steps - base; if (!(Math.abs(e) < 250)) base = t - steps; else base += e * .02; stamp = Math.max(stamp + .1, steps + base); };
  const now = () => performance.now() / 1000, list = () => [...friends.values()], player = () => ctx.player as Player;
  const lost = (e: { code: string }) => { if (e.code === 'upstream_error' || e.code === 'limit_reached') return; status = 'off'; line = null; for (const f of list()) drop(f); };

  // ---- hearing others
  const drop = (f: Friend, tell = false) => { friends.delete(f.peer); cars.forget(f.peer); hud.drop(f.peer); f.dispose(); ctx.ui.removeMarker('net-' + f.peer); ctx.ui.removeMarker('net-goal-' + f.peer); if (boss === f) boss = null; if (tell && f.told) ctx.ui.toast(`${f.name} left`); };
  const hear = (c: Change) => {
    const mine = c.peers.find(p => p.sameTab); if (mine) cars.me = me = mine.peer; for (const p of c.left) { const f = friends.get(p.peer); if (f) drop(f, true); } if (!online) return; const t = now();
    for (const p of [...c.joined, ...c.updated]) {
      if (p.sameTab || p.kind !== 'viewer') continue; const ver = p.presence.v; let f = friends.get(p.peer); if (ver === undefined || ver === null) { if (f) drop(f, true); continue; }
      if (!f) { let n = 2; while (list().some(q => q.order === n)) n++; f = new Friend(ctx, p.peer, n, p.isMe); friends.set(p.peer, f); next = 0; } const s = read(p.presence), fresh = f.hear(s, t); f.other = p.isMe;
      const id = p.by ?? s.user, F = f; if (id && !f.profile && !f.asked) { f.asked = true; line?.names([id]).then(n => { F.profile = clean(n[id], 40); }).catch(() => {}); }
      if (fresh) { cars.hear(p.peer, s.cars, s.body?.t ?? 0); cars.hearTraffic(p.peer, f === boss && ctx.traffic.share?.quiet ? s.traffic : null, s.body?.t ?? 0); }
    }
  };

  // ---- telling others
  const body = (): Body | null => {
    if (!started) return null; const p = player(), st = ctx.state, still = st.paused || document.hidden, f = p.figure; if (p.act && p.act !== act) again++; act = p.act; const v = p.vehicle, k = still ? 0 : 1;
    return { t: stamp, x: p.pos.x, y: p.pos.y, z: p.pos.z, h: p.heading, vx: p.vel.x * k, vy: v ? 0 : p.vel.y * k, vz: p.vel.z * k, clip: f?.clip ?? 'idle', rate: 1, aim: f?.aimPitch ?? 0, again, armed: !!p.armed, away: st.mode === 'menu' || still, dead: p.state === 'dead' };
  };
  const rideId = (): [string, number] | null => { const p = ctx.player, v = p.vehicle; if (!v || p.state !== 'passenger') return null; const id = cars.idOf(v); if (id) return [id, v.userData.place ?? 1]; for (const r of ctx.traffic.share?.rides() ?? []) { const i = r.cars().indexOf(v); if (i >= 0) return ['r:' + r.id, i]; } return null; };
  const send = () => {
    if (!line || !online) return; const others = list().filter(f => f.here), b = body(), S = ctx.traffic.share, lead = !boss && rank > 0 && others.length > 0; let o: number[] | null = null; const t = performance.now();
    if (lead && S) { if (t - tableAt > 5000) tableAt = t; if (t - tableAt < 700) o = [Math.round(stamp), ...S.table()]; } const p = ctx.player.pos, near = lead && S ? others.filter(f => Math.hypot(f.pos.x - p.x, f.pos.z - p.z) < FAR + 60).map(f => f.pos) : [];
    const w = fit({ v: VERSION, n: nick || null, a: look < 0 ? 0 : look, u: line.me.id, s: b && packBody(b), r: b && cars.mine.length ? cars.pack(ctx.state.paused || document.hidden).map(packCar) : null, p: b && rideId(), k: packClock({ rank, hour: ctx.state.hour, weather: ctx.state.weather, auto: ctx.state.autoWeather }), g: goal && [Math.round(goal.x), Math.round(goal.z)], c: near.length ? cars.traffic(near, 330).map(packShared) : null, o, who: line.me.color ? { c: line.me.color, t: born } : null });
    line.room.presence(w).then(() => { down = 0; }, (e: { code: string; message?: string }) => { if (++down === 1) console.warn('[net]', e?.code, e?.message ?? ''); if (['revoked', 'not_granted', 'capability_disabled', 'capability_removed', 'transform_error'].includes(e?.code)) lost(e); });
  };

  // ---- riding along and finding each other
  const free = (id: string, v: Vehicle) => { const taken = new Set(list().filter(f => f.state.ride?.id === id).map(f => f.state.ride!.seat)); for (let i = 1; i < Math.min(v.spec.seats, 9); i++) if (!taken.has(i)) return i; return 0; };
  const board = (f: Friend) => { const v = f.vehicle, id = v && cars.idOf(v); if (!v || !id || !f.driving) return false; const n = free(id, v); if (!n) { ctx.ui.toast('No free seat'); return true; } if (ctx.player.vehicle) ctx.player.exit(); v.userData.place = n; ctx.player.enter(v, true); return true; };
  const hop = (f: Friend) => { const v = f.vehicle, r = f.state.ride; return !!v && !!r?.id.startsWith('r:') && !!ctx.traffic.share?.join?.(r.id.slice(2), v); };
  const goTo = (f: Friend) => {
    (window as any).__ui?.play?.(); if (board(f) || hop(f)) return; const p = f.pos; if (f.state.ride) chase = { f, until: performance.now() + 6000 };      // a tram far away is not there yet
    const a = f.heading + 2.4; ctx.player.teleport(p.x + Math.sin(a) * 1.9, p.z - Math.cos(a) * 1.9, a + Math.PI, p.y + .5);
  };
  const setLook = (n: number, keep = true) => { look = n; if (keep) { store.set('look', String(n)); looked = true; } ctx.people.setLook?.(n); };
  const host: Host = {
    get ctx() { return ctx; }, get status() { return status; }, friends: list, get name() { return nick; }, get hint() { return line?.me.name || tr('Your name'); }, setName(n) { nick = clean(n, MAX_NAME); store.set('nick', nick); next = 0; }, get look() { return look < 0 ? ctx.people.looks?.[0] ?? 0 : look; }, setLook: n => setLook(n), get online() { return online; },
    setOnline(on) { online = on; store.set('online', on ? '1' : '0'); if (on) { next = 0; if (line) hear({ peers: line.room.peers(), joined: line.room.peers(), left: [], updated: [] }); } else { void line?.room.presence(Object.fromEntries(KEYS.map(k => [k, null]))).catch(() => {}); for (const f of list()) drop(f); } },
    describe(f) { if (!f.here) return tr('In the menu'); const d = dist(f.pos.distanceTo(ctx.player.pos)), v = f.vehicle, what = f.quiet ? tr('Away') : v ? f.driving ? `${tr('Driving')} ${v.spec.name}` : tr('Riding along') : f.away ? tr('In the menu') : tr('On foot'); return `${what}, ${d}`; },
    action: f => !started || !f.here ? null : { label: f.driving && f.vehicle && f.vehicle.spec.seats > 1 ? 'Ride along' : 'Go there', run: () => goTo(f) },
  };
  const service: NetService & { join(peer: string): void; friends: Map<string, Friend>; cars: () => Cars; send(): void } = { following: false, people: [], page: b => page(b, host), get summary() { const L = list(); return !L.length ? '' : L.length === 1 ? `${L[0].name} is here` : `${L.length} friends are here`; }, join: p => { const f = friends.get(p); if (f) goTo(f); }, friends, cars: () => cars, send };

  return {
    name: 'net',
    init(c) {
      ctx = c; ctx.net = service; cars = new Cars(ctx); hud = new NetHud(ctx); (window as any).__net = service;
      const local = ctx.params.get('net') === 'local'; if (!local && !hosted()) return; status = 'connecting';
      void connect(local).then(l => { if (!l) { status = 'off'; return; } line = l; status = 'on'; l.room.onPeers(hear, lost); next = 0; }).catch(e => { status = 'off'; console.warn('[net] no line', e); });
      document.addEventListener('visibilitychange', () => { if (document.hidden) { tick(); send(); } else next = 0; });
    },
    fixed(h) { steps += h * 1000; },
    update(dt) {
      tick();      const t = now(); real = Math.min(.25, (performance.now() - last) / 1000); last = performance.now(); const st = ctx.state, playing = !st.paused && ['playing', 'phone', 'dead', 'busted'].includes(st.mode), L = list(); if (playing && !started && ctx.player instanceof Object) started = true;
      if (!wrapped) { wrapped = true; const f = ctx.ui.setWaypoint; ctx.ui.setWaypoint = p => { goal = p; f.call(ctx.ui, p); }; if (look >= 0 && ctx.people.looks?.includes(look)) { looked = true; ctx.people.setLook?.(look); } else look = -1; }
      if (goal && Math.hypot(goal.x - ctx.player.pos.x, goal.z - ctx.player.pos.z) < 26) goal = null;
      if (!line && !L.length) return;
      // two players with the same look: the one who came last changes, unless they chose it themselves
      if (!looked && started && L.some(f => f.here)) { looked = true; const all = ctx.people.looks ?? [], used = new Set(L.map(f => f.state.look)); if (used.has(host.look)) { const n = all.filter(i => !used.has(i)); if (n.length) setLook(n[Math.floor(Math.random() * n.length)], false); } }

      // everyone starts at the same spot: whoever comes last steps aside
      if (!aside && started && L.some(f => f.shown)) { aside = true; const P = ctx.player.pos; if (!ctx.player.vehicle && L.some(f => f.shown && !f.vehicle && leader([{ peer: me, rank: rank || 1e9 }, { peer: f.peer, rank: f.state.clock.rank }]) === f.peer && Math.hypot(f.pos.x - P.x, f.pos.z - P.z) < 1.2)) { const h = ctx.player.heading, n = L.length % 2 ? 1 : -1, w = 1.7 * Math.ceil(L.length / 2) * n; ctx.player.teleport(P.x + Math.cos(h) * w, P.z + Math.sin(h) * w, h, P.y + .3); } }

      // whoever has played longest runs the clock, the weather, the timetable and the traffic
      if (playing) { idle = 0; if (!rank) rank = Math.max(0, ...L.filter(f => !f.quiet).map(f => f.state.clock.rank)) + 1; } else if ((idle += real) > 4) rank = 0;
      const top = leader([{ peer: me, rank }, ...L.filter(f => f.here && !f.quiet).map(f => ({ peer: f.peer, rank: f.state.clock.rank }))]), was = boss; boss = top && top !== me ? friends.get(top) ?? null : null; service.following = !!boss;
      if (was && was !== boss) cars.hearTraffic(was.peer, null, 0); const S = ctx.traffic.share, B = boss;
      if (B) {
        const k = B.state.clock, d = ((k.hour - st.hour) % 24 + 36) % 24 - 12; if (st.mode !== 'photo') { if (Math.abs(d) > .5) st.hour = k.hour; else if (Math.abs(d) > .01) st.hour = (st.hour + d * Math.min(1, real) + 24) % 24; if (k.weather !== st.weather) ctx.env.setWeather(k.weather, 12); }
        const o = B.state.table; if (o && o[0] !== heardTable && S) { heardTable = o[0]; S.follow(o.slice(1), B.sync.at(t) + B.sync.delay - o[0] / 1000); }
      }
      if (S) { const far = B ? Math.hypot(B.pos.x - ctx.player.pos.x, B.pos.z - ctx.player.pos.z) : 1e9; S.quiet = !!B && !!B.state.traffic && far < (S.quiet ? FAR : NEAR); if (!S.quiet && cars.guests.size && B) cars.hearTraffic(B.peer, null, 0); }

      cars.update(p => friends.get(p)?.when(t) ?? null); service.people.length = 0; let ride: { f: Friend; d: number } | null = null; const P = ctx.player;
      if (chase && (performance.now() > chase.until || ctx.player.vehicle || !friends.has(chase.f.peer) || board(chase.f) || hop(chase.f))) chase = null;
      for (const f of L) {
        f.update(t, real, cars); const id = 'net-' + f.peer; if (!f.here) { ctx.ui.removeMarker(id); ctx.ui.removeMarker('net-goal-' + f.peer); continue; } if (f.shown && !f.vehicle) service.people.push(f);
        ctx.ui.setMarker({ id, x: f.pos.x, z: f.pos.z, y: f.pos.y, icon: 'person', color: f.color, label: f.name }); if (f.state.goal) ctx.ui.setMarker({ id: 'net-goal-' + f.peer, ...f.state.goal, icon: 'flag', color: f.color, label: f.name }); else ctx.ui.removeMarker('net-goal-' + f.peer);
        if (!f.told && (f.name !== `Player ${f.order}` || performance.now() - f.since > 2500)) { f.told = true; ctx.ui.toast(`${f.name} is in the city`); }
        const v = f.vehicle; if (dt && f.driving && v && P.state === 'foot' && v.spec.seats > 1 && Math.abs(v.speed) < 6) { const d = Math.hypot(v.pos.x - P.pos.x, v.pos.z - P.pos.z) - v.spec.size[0] / 2; if (d < Math.max(2.4, v.spec.size[2] / 2 + (v.spec.kind === 'boat' ? 3 : 1)) && Math.abs(v.pos.y - P.pos.y) < 3 && (!ride || d < ride.d)) ride = { f, d }; }
      }
      if (ride) { const r = ride; P.offer({ id: 'net-ride', key: 'F', dist: Math.max(0, r.d) * .5, label: `Ride with ${r.f.name}`, run: () => { board(r.f); } }); }
    },
    late() {
      const L = list(), t = performance.now(); hud.update(L, real); if (!line || !online || t < next) return; const close = L.some(f => f.here), v = ctx.player.vel, busy = Math.abs(v.x) + Math.abs(v.z) + Math.abs(v.y) > .05 || !!ctx.player.vehicle || !!player().act;
      next = t + (!L.length ? 4000 : !close ? 1000 : ctx.state.paused ? 1000 : busy || !boss ? 1000 / RATE : 160); send();
    },
  };
}
void THREE;
