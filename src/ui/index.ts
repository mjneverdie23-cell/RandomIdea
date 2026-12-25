/** UI: HUD, minimap, map, menus, phone, touch controls and sound. Plain DOM inside #ui. */
import type { Ctx, GameState, Marker, System, UiService } from '../core/types.ts';
import { setState } from '../core/state.ts';
import { initStyle } from './dom.ts';
import { Gps } from './gps.ts';
import { Hud } from './hud.ts';
import { MapTiles } from './maptiles.ts';
import { Markers } from './markers.ts';
import { MiniMap } from './minimap.ts';

export function create(): System {
  let hud: Hud, mini: MiniMap, tiles: MapTiles, marks: Markers, gps: Gps, last = performance.now(), W = 1, H = 1;
  const root = document.getElementById('ui')!;
  return {
    name: 'ui',
    init(ctx: Ctx) {
      initStyle(); tiles = new MapTiles(ctx.world, ctx.roads); tiles.warm(); marks = new Markers(root); gps = new Gps(); hud = new Hud(root, ctx, gps); mini = new MiniMap(hud.mapSlot, tiles, gps, marks);
      const ui: UiService = {
        toast: (t, ms) => hud.toast(t, ms), subtitle: (t, ms, who) => hud.subtitle(t, ms, who), big: (t, s, k) => hud.big(t, s, k), setObjective: t => hud.objective(t),
        setMarker(m: Marker) { marks.set(m); if (m.route) { gps.set({ x: m.x, z: m.z }); routed = m.id; } }, removeMarker(id) { marks.remove(id); if (routed === id) { routed = ''; gps.set(null); } },
        setWaypoint(p) { routed = p ? 'waypoint' : ''; gps.set(p); if (p) marks.set({ id: 'waypoint', x: p.x, z: p.z, icon: 'pin', color: '#ffd166', world: true, radius: 2 }); else marks.remove('waypoint'); gps.reached = () => { marks.remove('waypoint'); routed = ''; hud.toast('You have arrived'); }; },
      };
      let routed = ''; ctx.ui = ui;
      const size = () => { W = innerWidth; H = innerHeight; mini.resize(); }; addEventListener('resize', size); size(); requestAnimationFrame(size);
    },
    update(_dt, ctx) {
      const now = performance.now(), real = Math.min(.1, (now - last) / 1000), mode: GameState['mode'] = ctx.state.mode; last = now; const play = mode === 'playing' || mode === 'phone' || mode === 'dead' || mode === 'busted';
      hud.root.classList.toggle('off', !play); gps.update(real, ctx); hud.update(real, ctx, play); if (play) mini.update(real, ctx); tiles.pump(play ? 2 : 8);
    },
    late(_dt, ctx) { marks.update(ctx, ctx.state.mode === 'playing' || ctx.state.mode === 'phone', W, H); },
  };
}
void setState;
