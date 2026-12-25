/**
 * Optional: stream Google Photorealistic 3D Tiles over the playable map, with the player's own Google Maps Platform key.
 * Off unless a key is saved under localStorage 'bergen.googleKey'. Nothing is stored or baked: Google's terms only allow live display,
 * and accounts billed in the EEA (Norway included) may get HTTP 403 from the Map Tiles API. Physics keeps using the open-data map.
 */
import * as THREE from 'three';
import { TilesRenderer } from '3d-tiles-renderer/three';
import { GoogleCloudAuthPlugin } from '3d-tiles-renderer/core/plugins';
import { ReorientationPlugin, TilesFadePlugin } from '3d-tiles-renderer/three/plugins';
import type { Ctx, System } from '../core/types.ts';

const RAD = Math.PI / 180, GEOID = 44;      // metres between the WGS84 ellipsoid and sea level around Bergen; refined by calibrate()
export const googleKey = () => { try { return localStorage.getItem('bergen.googleKey')?.trim() || null; } catch { return null; } };
/** Our scene roots that the photogrammetry replaces. */
const REPLACES = new Set(['ground', 'city', 'trees', 'far']);
/** tiles.group sits in a holder turned half a circle: the library puts +x west and +z north, this game has +x east and +z south. */
export function place(tiles: TilesRenderer, lat = 60.3930, lon = 5.3240) {
  const re = new ReorientationPlugin({ lat: lat * RAD, lon: lon * RAD, height: GEOID }); tiles.registerPlugin(re);
  const holder = new THREE.Group(); holder.name = 'google'; holder.rotation.y = Math.PI; holder.add(tiles.group); return holder;
}
export function create(): System {
  let tiles: TilesRenderer, holder: THREE.Group, credit: HTMLElement, live = false, failed = false, nextFit = 3, fits = 0;
  const show = (ctx: Ctx, on: boolean) => { for (const c of ctx.scene.children) if (REPLACES.has(c.name)) c.visible = !on; live = on; };
  const calibrate = (ctx: Ctx) => {      // line the scan up with our terrain using open squares near the player
    const ray = new THREE.Raycaster(), d: number[] = []; (ray as any).firstHitOnly = true;
    for (let i = 0; i < 60 && d.length < 14; i++) { const x = ctx.player.pos.x + (Math.random() - .5) * 240, z = ctx.player.pos.z + (Math.random() - .5) * 240, s = ctx.world.surfaceAt(x, z); if (s < 1 || s > 3 || ctx.world.buildingAt(x, z) >= 0) continue; ray.set(new THREE.Vector3(x, 900, z), new THREE.Vector3(0, -1, 0)); const h = ray.intersectObject(tiles.group, true)[0]; if (h) d.push(ctx.world.heightAt(x, z) - h.point.y); }
    if (d.length < 6) return false; d.sort((a, b) => a - b); holder.position.y += Math.max(-60, Math.min(60, d[d.length >> 1])); return true;
  };
  return {
    name: 'google',
    init(ctx) {
      const key = googleKey(); if (!key) return;
      tiles = new TilesRenderer(); tiles.registerPlugin(new GoogleCloudAuthPlugin({ apiToken: key, autoRefreshToken: true })); tiles.registerPlugin(new TilesFadePlugin());
      holder = place(tiles); tiles.errorTarget = { low: 40, medium: 26, high: 16, ultra: 10 }[ctx.settings.quality]; tiles.setCamera(ctx.camera); ctx.scene.add(holder);
      credit = document.createElement('div'); credit.style.cssText = 'position:fixed;right:8px;bottom:4px;font:11px system-ui;color:#fff;text-shadow:0 0 3px #000;pointer-events:none;z-index:5'; document.body.append(credit);
      tiles.addEventListener('load-model', () => { if (!live) { show(ctx, true); ctx.ui.toast('Google 3D view on'); } });
      tiles.addEventListener('load-error', (e: any) => { if (failed || live) return; failed = true; show(ctx, false); ctx.ui.toast(/403/.test(String(e.error)) ? 'Google refused this key for 3D Tiles. Accounts billed in Norway or the EEA may not have access. Using the open map.' : 'Google 3D view could not load. Using the open map.', 9000); });
    },
    late(dt, ctx) {
      if (!tiles || failed) return; tiles.setResolutionFromRenderer(ctx.camera, ctx.renderer); tiles.update();
      if (live) { credit.textContent = 'Google · ' + tiles.getAttributions().map((a: any) => a.type === 'string' ? a.value : '').filter(Boolean).join('; '); nextFit -= dt; if (nextFit < 0 && fits < 4) { nextFit = 4; if (calibrate(ctx)) fits++; } }
    },
  };
}
