import * as THREE from 'three';
import type { Ctx, System, TrafficService, Vehicle, VehicleSpec } from '../core/types.ts';
import { Lifts } from './lifts.ts';
import { Trains } from './trains.ts';
import { Harbour } from './ships.ts';
import { LaneNet } from './lanes.ts';
import { RoadSim, type Body, type CarKind, type Obstacle } from './cars.ts';
import { ParkedField } from './parked.ts';
import { CarFleet } from './fleet.ts';
import { Bodies } from './bodies.ts';
import { busStops, tramOnly } from './crossings.ts';
import { Bybanen } from './bybanen.ts';
import { Platforms } from './platforms.ts';
import { RailView } from './railview.ts';
import { Poly } from './util.ts';
import { Rides } from './rides.ts';
import { SignalPlan } from './signals.ts';
import { SignalView } from './signalview.ts';
import type { RouteData } from './tram.ts';
import { Timetable } from './timetable.ts';
import { loadJson } from '../core/data.ts';

export function create(): System {
  let bodies: Bodies, fleet: CarFleet, table: Timetable; const off = (ctx: Ctx, k: string) => (ctx.params.get('tr') ?? '').split(',').includes('-' + k);
  const parts: { name: string; update(dt: number, ctx: Ctx): void; late?(ctx: Ctx): void }[] = [], bad = new Map<string, number>();
  const run = (name: string, f: () => void) => { if ((bad.get(name) ?? 0) > 3) return; try { f(); } catch (e) { bad.set(name, (bad.get(name) ?? 0) + 1); console.error(`traffic/${name}`, e); } };
  return {
    name: 'traffic',
    async init(ctx) {
      const service: TrafficService = { stops: [], lines: [], signal: () => null }; ctx.traffic = service;
      const routes = await loadJson<RouteData[]>('routes'), net = new LaneNet(ctx.roads, n => off(ctx, 'tram') ? new Set() : tramOnly(ctx.roads, w => n.side(w), routes.filter(r => r.kind === 'tram').map(r => new Poly(r.p)))); bodies = new Bodies(ctx);
      if (!off(ctx, 'cars')) { fleet = new CarFleet(ctx, bodies, net, new ParkedField(ctx.world, ctx.roads, net)); parts.push(fleet); }
      const rails = new RailView(ctx), plats = new Platforms(ctx), rides = new Rides(); parts.push({ name: 'rails', update() {}, late() { rails.update(); plats.update(); } });
      let tram: Bybanen | null = null, harbour: Harbour | null = null; if (!off(ctx, 'tram')) { tram = new Bybanen(ctx, bodies, fleet ?? null, routes, rails, plats, rides); parts.push(tram); }
      if (!off(ctx, 'ships')) { harbour = new Harbour(ctx, bodies, routes, rides); parts.push(harbour); }
      plats.pillars('Bygarasjen');
      let trains: Trains | null = null, lifts: Lifts | null = null; if (!off(ctx, 'trains')) { rails.masts_(routes.filter(r => r.kind === 'train' && r.dir === 0).map(r => ({ path: new Poly(r.p), tun: r.tun, from: 60, h: 5.7, every: 46 }))); parts.push(trains = new Trains(ctx, bodies, routes, rides, plats)); }
      if (!off(ctx, 'lifts')) parts.push(lifts = new Lifts(ctx, bodies, routes, rides, plats));
      const plan = new SignalPlan(net, ctx.world.props, tram ? [...new Set(tram.sim.routes.flatMap(r => r.crossings.map(c => c.c)))] : []), heads = new SignalView(ctx, plan); parts.unshift({ name: 'signals', update: dt => plan.update(dt), late: () => heads.update() }); if (fleet) { fleet.sim.lights = plan; fleet.sim.busStops = busStops(ctx.roads, net, ctx.world.props, fleet.sim.crossings); }
      service.signal = (node, edge) => { const e = ctx.roads.edges[edge]; return e ? plan.light(e.b === node ? edge * 2 : edge * 2 + 1) : null; }; service.walk = (x, z) => plan.walk(x, z);
      table = new Timetable({ plan, tram, lifts, trains, harbour }); service.share = { get quiet() { return !!fleet?.quiet; }, set quiet(q) { if (fleet) fleet.quiet = q; }, cars: () => fleet?.moving() ?? [], rides: () => rides.list, table: () => table.get(), follow: (t, age) => table.set(t, age), join: (id, v) => rides.join(ctx, id, v) };
      parts.push({ name: 'timetable', update: dt => table.update(dt) }, { name: 'rides', update: (_dt, c) => rides.update(c) }); (service as any).debug = { plan, harbour, parts, net, fleet, tram, rails, plats, rides, bodies };
    },
    update(dt, ctx) { if (dt > 0) { bodies.gather(ctx); for (const p of parts) run(p.name, () => p.update(dt, ctx)); } },
    late(_dt, ctx) { bodies.sync(); for (const p of parts) if (p.late) run(p.name, () => p.late!(ctx)); },
  };
}
void THREE; export type { Vehicle, VehicleSpec, RoadSim, Body, CarKind, Obstacle };
