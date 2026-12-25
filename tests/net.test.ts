import test from 'node:test'; import assert from 'node:assert/strict';
import { beats, clean, fit, leader, LIMIT, packBody, packCar, packClock, packShared, read, VERSION, type Body, type Car, type Shared } from '../src/net/proto.ts';
import { pose, Sync, Track } from '../src/net/track.ts';

const body: Body = { t: 1234.6, x: -12.344, y: 2.5, z: 56.1, h: 1.2345, vx: 1, vy: 0, vz: -3, clip: 'run', rate: 1.1, aim: .2, again: 3, armed: true, away: false, dead: false };
const car: Car = { id: 'abc123:44', epoch: 2, spec: 'estate', color: 0x123456, x: 100.5, y: 3, z: -20.25, h: 3, pitch: .01, roll: -.02, speed: 13.4, vx: 13, vz: 1, driven: true, lights: true, braking: false, horn: true, siren: false, wreck: false, blinker: -1, health: 88 };
const shared: Shared = { id: 991, spec: 'bus', color: 0xffffff, x: 1, y: 2, z: 3, h: 1, pitch: 0, speed: 8, braking: true, lights: false, empty: false, blinker: 1 };
test('state survives the trip', () => {
  const s = read(JSON.parse(JSON.stringify({ v: VERSION, n: 'Kari', a: 3, s: packBody(body), r: [packCar(car)], c: [packShared(shared)], k: packClock({ rank: 5, hour: 13.25, weather: 'rain', auto: true }), p: ['abc:1', 2], g: [10, 20], who: { c: '#ff8800', t: 1 } })));
  assert.equal(s.name, 'Kari'); assert.equal(s.body!.clip, 'run'); assert.ok(Math.abs(s.body!.x - body.x) < .01 && s.body!.armed && !s.body!.away); assert.deepEqual({ ...s.cars[0] }, car); assert.deepEqual(s.traffic, [shared]);
  assert.deepEqual(s.clock, { rank: 5, hour: 13.25, weather: 'rain', auto: true }); assert.deepEqual(s.ride, { id: 'abc:1', seat: 2 }); assert.deepEqual(s.goal, { x: 10, z: 20 }); assert.equal(s.color, '#ff8800');
});
test('hostile or broken input never gets through', () => {
  const bad: unknown[] = [null, undefined, 1, 'x', [], {}, [[]], NaN, { length: 5 }, [null, null, null], ['__proto__', 1, 'constructor'], Array(500).fill('9'), [1e308, 1e308, -1e308, 1e308, 1e308, 1e308, 1e308, 1e308, 1e308, 1e308, 1e308, 1e308, 1e308]];
  for (const v of bad) for (const k of ['v', 'n', 'a', 's', 'r', 'c', 'k', 'm', 'p', 'g', 'o', 'u', 'who']) { const s = read({ v: VERSION, [k]: v }); const walk = (o: any): void => { for (const q of Object.values(o ?? {})) if (typeof q === 'number') assert.ok(isFinite(q)); else if (typeof q === 'object') walk(q); }; walk(s); assert.ok(s.cars.length <= 4 && (s.traffic?.length ?? 0) <= 26); }
  assert.equal(read({ v: VERSION, r: [['a b', 1, 'estate'], ['a:1', 1, '../x'], [5]] }).cars.length, 0); assert.equal(read({ who: { c: 'red;background:url(x)' } }).color, null); assert.equal(read({ v: 99, s: packBody(body) }).body, null);
  assert.equal(clean('a\u202eb\nc\u0000d  e', 20), 'a b c d e'); assert.equal(clean('x'.repeat(999), 20).length, 20); assert.equal([...clean('👍'.repeat(50), 20)].length, 20);
});
test('presence always fits the host limit', () => {
  const w = fit({ v: 1, s: packBody(body), r: Array(4).fill(packCar(car)), c: Array(26).fill(packShared({ ...shared, x: -3999.9, z: -3999.9, color: 0xffffff })), m: [1, 'ø'.repeat(120)], o: Array(110).fill(-1234.5), n: 'ø'.repeat(20) }); assert.ok(new TextEncoder().encode(JSON.stringify(w)).length <= LIMIT); assert.ok((w.c as any[]).length > 10);
});
test('everyone picks the same leader and owner', () => {
  const L = [{ peer: 'b', rank: 1 }, { peer: 'a', rank: 1 }, { peer: 'c', rank: 0 }, { peer: 'd', rank: 2 }]; assert.equal(leader(L), 'a'); assert.equal(leader([...L].reverse()), 'a'); assert.equal(leader([{ peer: 'c', rank: 0 }]), null);
  assert.ok(beats(2, 'z', 1, 'a')); assert.ok(beats(1, 'a', 1, 'b')); assert.ok(!beats(1, 'b', 1, 'a'));
});
test('motion stays smooth over a jittery line', () => {
  // a car on a circle at 14 m/s, 12 updates a second, 40-140 ms on the way, one in ten lost
  let seed = 7; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647; const R = 40, V = 14, at = (t: number) => { const a = V / R * t; return { x: Math.cos(a) * R, y: 0, z: Math.sin(a) * R, vx: -Math.sin(a) * V, vy: 0, vz: Math.cos(a) * V, h: a, pitch: 0, roll: 0, speed: V }; };
  const mail: { t: number; at: number }[] = []; for (let t = 0; t < 30; t += 1 / 12) if (rnd() > .1) mail.push({ t, at: 1000 + t + .04 + rnd() * .1 }); mail.sort((a, b) => a.at - b.at);
  const S = new Sync(), T = new Track(), o = pose(); let i = 0, px = NaN, pz = NaN, worst = 0, err = 0, n = 0; for (let now = 1000; now < 1030; now += 1 / 60) { while (i < mail.length && mail[i].at <= now) { const m = mail[i++]; S.hear(m.t * 1000, now); T.push(m.t * 1000, at(m.t)); } if (now < 1003 || !T.at(S.at(now), o)) continue; const true_ = at(S.at(now)); err += Math.hypot(o.x - true_.x, o.z - true_.z); n++; if (isFinite(px)) worst = Math.max(worst, Math.hypot(o.x - px, o.z - pz)); px = o.x; pz = o.z; }
  assert.ok(err / n < .06, `mean error ${err / n}`); assert.ok(worst < V / 60 * 2.2, `largest step ${worst}`); assert.ok(S.delay < .4, `delay ${S.delay}`);
});
test('teleports jump and silence does not glide', () => {
  const T = new Track(), o = pose(), p = pose(); T.push(0, { ...p, x: 0 }); T.push(100, { ...p, x: 900 }); T.at(.049, o); assert.equal(o.x, 0); T.at(.06, o); assert.equal(o.x, 900); T.push(5000, { ...p, x: 0, vx: 10 }); T.at(4.9, o); assert.equal(o.x, 0); T.at(9, o); assert.ok(Math.abs(o.x - 3) < 1e-9);
});
