import assert from 'node:assert/strict';
import fs from 'node:fs';
import test from 'node:test';
import zlib from 'node:zlib';
import { RoadGraph, decodeNet } from '../src/core/roads.ts';
import { World, decodeBuildings, decodeTerrain } from '../src/core/world.ts';
import { RoadSim, type Body, type CarKind, type Obstacle } from '../src/traffic/cars.ts';
import { findCrossings, tramOnly } from '../src/traffic/crossings.ts';
import { LaneNet } from '../src/traffic/lanes.ts';
import { CELL, ParkedField } from '../src/traffic/parked.ts';
import { SignalPlan } from '../src/traffic/signals.ts';
import { LENGTH, MODULES, TramSim, makeRoute, type RouteData } from '../src/traffic/tram.ts';
import { Poly, rng } from '../src/traffic/util.ts';

const bin = (n: string) => { const b = zlib.inflateRawSync(fs.readFileSync(new URL(`../public/data/${n}.bin`, import.meta.url))); return b.buffer.slice(b.byteOffset, b.byteOffset + b.length) as ArrayBuffer; }, js = (n: string) => JSON.parse(Buffer.from(bin(n)).toString());
const w = new World(); w.heights = decodeTerrain(bin('terrain')); w.sdf = new Uint8Array(bin('watersdf')); w.surface = new Uint8Array(bin('surface')); w.lakes = js('water').lakes; w.areas = js('areas'); w.props = js('props'); w.setBuildings(decodeBuildings(bin('buildings'), js('buildings_meta').names));
const g = new RoadGraph(); g.set(decodeNet(js('roads')), decodeNet(js('rails')), w);
const routes: RouteData[] = js('routes'), trams = routes.filter(r => r.kind === 'tram'), net = new LaneNet(g, n => tramOnly(g, q => n.side(q), trams.map(r => new Poly(r.p))));
const lines = () => trams.map((r, i) => makeRoute(r, i ^ 1, () => 12, () => null));

test('tram routes are stitched without gaps or sharp corners', () => {
  assert.equal(trams.length, 4);
  for (const r of trams) {
    const p = new Poly(r.p), q = { x: 0, y: 0, z: 0, dx: 0, dy: 0, dz: 0 }; assert.ok(p.len > 4000, r.id); let px = 0, pz = 0;
    for (let i = 3; i < r.p.length; i += 3) assert.ok(Math.hypot(r.p[i] - r.p[i - 3], r.p[i + 2] - r.p[i - 1]) < 60, `${r.id}: gap at ${r.p[i]}, ${r.p[i + 2]}`);
    for (let s = 0; s < p.len; s += 4) { p.at(s, q); if (s) assert.ok(px * q.dx + pz * q.dz > .7, `${r.id}: corner at ${s}`); px = q.dx; pz = q.dz; }
    for (let i = 1; i < r.stops.length; i++) assert.ok(r.stops[i][1] > r.stops[i - 1][1], `${r.id}: stops in order`);
  }
});

test('trams serve every stop and never touch', () => {
  const R = lines(), S = new TramSim(R, [7, 6]), seen = new Set<string>(), M = { x: 0, y: 0, z: 0, heading: 0, pitch: 0 }; S.onStop = (t, s) => seen.add(`${t.route}:${s.name}`);
  for (let i = 0; i < 1500 * 20; i++) {
    S.update(1 / 20); if (i % 20) continue; const at = S.trams.map(t => MODULES.map((_, k) => { const m = S.module(t, k, M); return [m.x, m.y, m.z]; }));
    for (let a = 0; a < at.length; a++) for (let b = a + 1; b < at.length; b++) if (Math.hypot(at[a][3][0] - at[b][3][0], at[a][3][2] - at[b][3][2]) < LENGTH + 4) for (const p of at[a]) for (const q of at[b]) assert.ok(Math.hypot(p[0] - q[0], p[2] - q[2]) > 2 || Math.abs(p[1] - q[1]) > 3, `trams ${a} and ${b} touch at ${p}`);
  }
  assert.ok(seen.size >= R.reduce((n, r) => n + r.stops.length, 0) * .9, `${seen.size} stops served`);
});

for (const [name, x, z] of [['Torget', 60, -110], ['Danmarks plass', 740, 1960]] as [string, number, number][]) test(`traffic flows around ${name}`, () => {
  const kind = (id: string, wd: number, l: number, wb: number, weight: number): CarKind => ({ id, w: wd, l, wb, weight, big: l > 7.5, bus: id === 'bus', accel: l > 7.5 ? 1.35 : 2.4 }), R = lines(), X = findCrossings(g, R.map(r => r.path)); R.forEach((r, i) => { r.crossings = X.byPath[i]; });
  const sim = new RoadSim(net, { spawn: (_k, px, y, pz, h) => ({ pos: { x: px, y, z: pz }, vel: { x: 0, y: 0, z: 0 }, heading: h, pitch: 0, roll: 0, speed: 0, mode: 'kinematic', braking: false, blinker: 0, controls: { horn: false }, userData: {} }) as Body, remove() {}, taken: () => false }, w, rng(7));
  sim.kinds = [kind('ev', 1.85, 4.6, 2.8, 10), kind('van', 2, 5.6, 3.4, 2), kind('truck', 2.5, 8.5, 5, 1), kind('bus', 2.55, 12, 6, 1)]; sim.crossings = X.byEdge; const plan = new SignalPlan(net, w.props, [...new Set(R.flatMap(r => r.crossings.map(c => c.c)))]); sim.lights = plan;
  const field = new ParkedField(w, g, net), parked: Obstacle[] = []; for (let a = -3; a <= 3; a++) for (let b = -3; b <= 3; b++) for (const s of field.cell(Math.floor(x / CELL) + a, Math.floor(z / CELL) + b)) parked.push({ x: s.x, y: s.y, z: s.z, hw: .93, hl: 2.3, sin: Math.sin(s.heading), cos: Math.cos(s.heading), vx: 0, vz: 0, agent: null, person: false, body: null });
  assert.ok(parked.length > 60, `${parked.length} parked cars`);
  const S = new TramSim(R, [7, 6]), M = { x: 0, y: 0, z: 0, heading: 0, pitch: 0 }; S.view = { x, z }; let speed = 0, n = 0; const hits = new Set<string>();
  for (let i = 0; i < 200 * 30; i++) {
    plan.update(1 / 30); const rail: Obstacle[] = []; for (const t of S.trams) for (let k = 0; k < 7; k++) { const m = S.module(t, k, M); if (Math.hypot(m.x - x, m.z - z) < 380) rail.push({ x: m.x, y: m.y, z: m.z, hw: 1.35, hl: MODULES[k] / 2, sin: Math.sin(m.heading), cos: Math.cos(m.heading), vx: 0, vz: 0, agent: null, person: false, body: null }); }
    sim.others = [...parked, ...rail]; sim.update(1 / 30, { x, z, sees: () => false }); S.obstacles = sim.boxes().concat(parked); S.update(1 / 30); if (i % 15 || i < 60) continue;
    for (const a of sim.agents) { speed += a.v; n++; for (const b of sim.agents) { if (b.id <= a.id) continue; const dx = b.body.pos.x - a.body.pos.x, dz = b.body.pos.z - a.body.pos.z; if (Math.abs(b.body.pos.y - a.body.pos.y) < 2.5 && Math.hypot(dx, dz) < 1.7) hits.add(`${a.id}-${b.id}`); } }
  }
  assert.ok(speed / n > 3, `mean speed ${(speed / n * 3.6).toFixed(1)} km/h`); assert.ok(hits.size <= 1, `${hits.size} pairs of cars inside each other`); assert.ok(sim.stats.stuck <= 2, `${sim.stats.stuck} stuck cars`);
});
