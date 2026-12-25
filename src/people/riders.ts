/** Drivers and riders in nearby vehicles, drawn as part of the instanced crowd. */
import type * as THREE from 'three';
import type { Ctx, Vehicle } from '../core/types.ts';
import type { Avatar, CrowdRenderer, Inst } from './avatars.ts';
import { seatFit } from './figure.ts';
import type { Crowd } from './peds.ts';
const KINDS = new Set(['car', 'van', 'truck', 'bus', 'motorcycle', 'escooter', 'bicycle', 'boat']);
export class Riders {
  private list: Vehicle[] = []; private tmp: Vehicle[] = []; private next = 0; private ctx: Ctx; private r: CrowdRenderer; private crowd: Crowd; private cops: Avatar[];
  constructor(ctx: Ctx, r: CrowdRenderer, crowd: Crowd, all: Avatar[]) { this.ctx = ctx; this.r = r; this.crowd = crowd; this.cops = all.filter(a => a.role === 'police'); }
  draw(I: Inst, f: THREE.Frustum) {
    const c = this.ctx, cam = c.camera.position; if (c.time > this.next) { this.next = c.time + .25; const L = c.vehicles.within(cam.x, cam.z, 42, this.tmp); this.list = L.filter(v => v.driver === 'ai' && KINDS.has(v.spec.kind) && !v.userData.noRider).sort((a, b) => a.pos.distanceToSquared(cam) - b.pos.distanceToSquared(cam)).slice(0, 12); }
    for (const v of this.list) { if (v.driver !== 'ai' || !f.containsPoint(v.pos) && v.pos.distanceTo(cam) > 8) continue; const s = c.vehicles.seat(v); if (s.pose === 'hidden') continue; const P = v.spec.tags?.includes('police') ? this.cops : this.crowd.civil, a = P[v.id * 7 % P.length]; if (!a.baked && !this.r.ready(a)) continue;
      I.avatar = a; I.x = s.pos.x; I.y = s.pos.y; I.z = s.pos.z; I.yaw = v.heading; I.pitch = v.pitch; I.roll = v.roll; I.rowA = I.rowB = this.r.row(s.pose === 'ride' ? 'ride' : s.pose === 'stand' ? 'scooter' : 'drive', c.time + v.id); I.blend = 0; if (s.pose === 'sit') { I.scale = seatFit(v.spec.kind, v.spec.size[1], s.pos.y - v.pos.y); I.y -= .07; } else I.scale = 1; I.fade = 1; I.top = I.leg = null; this.r.add(I, s.pose === 'sit' || v.pos.distanceTo(cam) > 16 ? 1 : 0); }
    I.scale = 1;
  }
}
