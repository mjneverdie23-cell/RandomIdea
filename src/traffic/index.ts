import * as THREE from 'three';
import type { Ctx, System, TrafficService, Vehicle, VehicleSpec } from '../core/types.ts';
import { LaneNet } from './lanes.ts';
import { RoadSim, type Body, type CarKind, type Obstacle } from './cars.ts';
import { ParkedField } from './parked.ts';
import { CarFleet } from './fleet.ts';
import { Bodies } from './bodies.ts';

export function create(): System {
  let bodies: Bodies, fleet: CarFleet; const off = (ctx: Ctx, k: string) => (ctx.params.get('tr') ?? '').split(',').includes('-' + k);
  const parts: { name: string; update(dt: number, ctx: Ctx): void; late?(ctx: Ctx): void }[] = [], bad = new Map<string, number>();
  const run = (name: string, f: () => void) => { if ((bad.get(name) ?? 0) > 3) return; try { f(); } catch (e) { bad.set(name, (bad.get(name) ?? 0) + 1); console.error(`traffic/${name}`, e); } };
  return {
    name: 'traffic',
    async init(ctx) {
      const service: TrafficService = { stops: [], lines: [], signal: () => null }; ctx.traffic = service;
      const net = new LaneNet(ctx.roads); bodies = new Bodies(ctx);
      if (!off(ctx, 'cars')) { fleet = new CarFleet(ctx, bodies, net, new ParkedField(ctx.world, ctx.roads, net)); parts.push(fleet); }
      (service as any).debug = { net, fleet };
    },
    update(dt, ctx) { if (dt > 0) { bodies.gather(ctx); for (const p of parts) run(p.name, () => p.update(dt, ctx)); } },
    late(_dt, ctx) { bodies.sync(); for (const p of parts) if (p.late) run(p.name, () => p.late!(ctx)); },
  };
}
void THREE; export type { Vehicle, VehicleSpec, RoadSim, Body, CarKind, Obstacle };
