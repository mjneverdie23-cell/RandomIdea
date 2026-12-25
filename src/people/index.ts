/** People: player, camera, crowd, police, combat. */
import type { Ctx, System } from '../core/types.ts';
import { CameraRig } from './camera.ts';
import { Player } from './player.ts';
import { CrowdRenderer, Library } from './avatars.ts';
import { Crowd } from './peds.ts';
import { rigged, standIn } from './figure.ts';

export function create(): System {
  let player: Player, rig: CameraRig, lib: Library | null = null, crowd: Crowd | null = null;
  return {
    name: 'people',
    async init(ctx: Ctx) {
      player = new Player(ctx); rig = new CameraRig(); ctx.player = player; player.onTeleport = () => rig.snap(); player.onHurt = a => rig.kick(Math.min(.6, a / 60)); player.teleport(30, 60, 0);
      try { lib = await Library.load(); player.setFigure(rigged(lib, lib.avatars[0], ctx)); crowd = new Crowd(ctx, lib, new CrowdRenderer(lib, ctx), player); } catch (e) { console.warn('[people] avatars not loaded, using stand-ins', e); }
      ctx.people = { ...ctx.people, createFigure: (v = 1) => { const f = lib ? rigged(lib, lib.avatars[v % lib.avatars.length], ctx) : standIn(); f.object.userData.figure = f; return f.object; } };
      if (crowd) { const c = crowd; Object.assign(ctx.people, { all: c.all, within: c.within.bind(c), hit: c.hit.bind(c) }); player.hooks.jack = (v, x, z) => { c.ejected(v, x, z); }; ctx.bus.on('vehicle:crash', e => { if (e.impulse > 7) c.panic(e.x, e.z, 14); }); ctx.bus.on('vehicle:destroyed', e => c.panic(e.vehicle.pos.x, e.vehicle.pos.z, 60)); ctx.bus.on('player:respawn', () => c.clear()); (window as any).__crowd = c; }
      ctx.bus.on('vehicle:crash', e => { if (e.vehicle !== player.vehicle) return; rig.kick(Math.min(.7, e.impulse / 25)); const open = ['motorcycle', 'escooter', 'bicycle'].includes(e.vehicle.spec.kind); if (open && e.impulse > 5) { const v = player.vehicle!, s = Math.min(14, e.impulse); player.exit(); if (player.state === 'foot') { player.vel.set(Math.sin(v.heading) * s * .6, 2.6, -Math.cos(v.heading) * s * .6); player.damage((e.impulse - 4) * 2.4, 'crash'); player.tumble(); } } else if (e.impulse > 9) player.damage((e.impulse - 8) * 1.6, 'crash'); });
      ctx.bus.on('vehicle:destroyed', e => { if (e.vehicle !== player.vehicle) return; player.exit(); player.vel.set(2, 5, 2); player.damage(75, 'explosion'); player.tumble(2); });
      const el = ctx.renderer.domElement; el.addEventListener('click', () => { if (ctx.state.mode === 'playing' && !ctx.settings.touch && !document.pointerLockElement) ctx.input.lock(); });
    },
    update(dt, ctx) { player.update(dt); rig.update(ctx.state.paused ? 0 : dt, ctx, player); ctx.camera.updateMatrixWorld(); crowd?.update(dt); },
  };
}
