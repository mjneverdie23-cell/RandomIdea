/** UI: HUD, minimap, map, menus, phone, touch controls and sound. Plain DOM inside #ui. */
import type { Ctx, GameState, Marker, System, TransitStop, UiService } from '../core/types.ts';
import { addMoney, setState, stat } from '../core/state.ts';
import { button, Flag, h, initStyle, store } from './dom.ts';
import { BigMap, FARE } from './bigmap.ts';
import { PhotoMode, TitleFlight } from './cinema.ts';
import { Gps } from './gps.ts';
import { defaultLang, setLang, type Lang } from './i18n.ts';
import { Hud } from './hud.ts';
import { loadSettings, Menus } from './menus.ts';
import { MapTiles } from './maptiles.ts';
import { Markers } from './markers.ts';
import { MiniMap } from './minimap.ts';
import { AudioEngine } from './audio/index.ts';
import { Phone } from './phone.ts';
import { Shops } from './shops.ts';
import { Taxi } from './taxi.ts';
import { Touch } from './touch.ts';
import { applySave, newGame, readSave, writeSave } from './save.ts';

type Mode = GameState['mode'];
export function create(): System {
  let ctx: Ctx, hud: Hud, hudOff: Flag, mini: MiniMap, tiles: MapTiles, marks: Markers, gps: Gps, map: BigMap, menus: Menus, flight: TitleFlight, photo: PhotoMode, fadeEl: HTMLElement, hint: HTMLElement, audio: AudioEngine, phone: Phone, touch: Touch, touchOn: Flag; const taxi = new Taxi(), shops = new Shops();
  let last = performance.now(), W = 1, H = 1, title = false, autosave = 60, lostLock = 0, freed = false, freedAt = -1e9, visitT = 0, hintT = 0, routed = '', resetFov = false;
  const root = document.getElementById('ui')!;
  const click = () => ctx.audio.play('click', { vol: .5 });
  const mode = (m: Mode, paused: boolean) => { const was = ctx.state.mode; setState(ctx, { paused, mode: m }); ctx.input.enabled = m === 'playing' || m === 'phone' || m === 'dead' || m === 'busted'; if (m === 'playing') { if (!ctx.settings.touch && was !== 'dead' && was !== 'busted') ctx.input.lock(); } else { if (document.pointerLockElement) { freed = true; freedAt = performance.now(); } ctx.input.unlock(); } };
  const play = () => { title = false; phone.set(false); audio.radio.setMenu(false); menus.closeTitle(); menus.close(); map.show2(false); resetFov = true; mode('playing', false); };
  const pause = () => { if (ctx.state.mode !== 'playing') return; mode('menu', true); menus.show('home', 'pause'); };
  const openMap = () => { menus.close(); phone.set(false); mode('map', true); map.show2(true); };
  const openPhone = () => { if (ctx.state.mode !== 'playing') return; mode('phone', false); phone.set(true); };
  const save = (slot: string) => { const ok = writeSave(ctx, slot); if (ok && slot !== 'auto') hud.toast('Game saved'); return ok; };
  /** Black out, do something, fade back in. */
  const fade = (f: () => void, hold = 350) => { fadeEl.classList.add('on'); setTimeout(() => { try { f(); } catch (e) { console.error('ui', e); } setTimeout(() => fadeEl.classList.remove('on'), hold); }, 320); };
  const toTitle = () => { save('auto'); title = true; menus.close(); map.show2(false); taxi.clear(ctx); mode('menu', false); menus.openTitle(); audio.radio.setMenu(true); };
  const travel = (s: TransitStop) => fade(() => {
    const d = Math.hypot(s.x - ctx.player.pos.x, s.z - ctx.player.pos.z); play(); const n = ctx.roads.nearest(s.x, s.z, 80, e => e.cls >= 5 && e.cls <= 13), x = n ? n.x : s.x, z = n ? n.z : s.z; ctx.player.teleport(x, z, Math.atan2(s.x - x, z - s.z), (n ? n.y : s.y) + .5); addMoney(ctx, -FARE); setState(ctx, { hour: (ctx.state.hour + d / 25000 + .08) % 24 }); stat(ctx, 'travels'); hud.toast(`${s.name}. Mind the gap.`); save('auto');
  }, 900);
  const snap = (): HTMLCanvasElement => { ctx.env.render(ctx, 0); const s = ctx.renderer.domElement, c = document.createElement('canvas'), k = Math.min(1, 960 / s.width); c.width = s.width * k; c.height = s.height * k; c.getContext('2d')!.drawImage(s, 0, 0, c.width, c.height); return c; };
  const photos: string[] = [];
  const shot = () => { const c = snap(); photos.unshift(c.toDataURL('image/jpeg', .85)); photos.length = Math.min(photos.length, 12); ctx.audio.play('camera'); const f = h('div', 'flash', root); setTimeout(() => f.remove(), 400); hud.toast('Photo added to your phone'); };
  const showHint = () => {
    if (store.get('hint') || ctx.params.get('nomenu') === '1') return; store.set('hint', '1'); hint.replaceChildren(); h('b', '', hint, 'Getting around'); const d = h('dl', '', hint), t = ctx.settings.touch;
    for (const [k, v] of t ? [['Left', 'Drag to walk or steer'], ['Right', 'Drag to look']] : [['W A S D', 'Walk or drive'], ['F', 'Get in or out of vehicles'], ['E', 'Use, rent a scooter, board'], ['M', 'Map and routes'], ['P', 'Phone'], ['Esc', 'Pause']]) { h('kbd', '', h('dt', '', d), k); h('dd', '', d, v); }
    if (t) { hint.style.pointerEvents = 'auto'; button('Got it', hint, () => { hintT = .01; }); } else h('p', '', hint, 'Press Enter to hide this.'); hint.classList.add('on'); hintT = 45;
  };
  /** Mark transit stops as visited (unlocks travel) and keep simple statistics. */
  const track = (dt: number) => {
    const p = ctx.player, s = ctx.state.stats, v = p.vehicle, d = Math.hypot(p.vel.x, p.vel.z) || Math.abs(v?.speed ?? 0); s.seconds = (s.seconds ?? 0) + dt; if (ctx.state.weather === 'rain' || ctx.state.weather === 'storm') s.rain = (s.rain ?? 0) + dt; if (d > .3 && d < 90) { const k = !v ? 'walked' : v.spec.kind === 'boat' ? 'sailed' : 'driven'; s[k] = (s[k] ?? 0) + d * dt; }
    if ((visitT -= dt) < 0) { visitT = 1; for (const q of ctx.traffic.stops) if (Math.abs(q.x - p.pos.x) < 32 && Math.abs(q.z - p.pos.z) < 32 && !ctx.state.flags['stop:' + q.id]) { ctx.state.flags['stop:' + q.id] = true; if (q.kind !== 'bus') hud.toast(`${q.name} is now on your travel map`); } }
    if ((autosave -= dt) < 0) { autosave = 60; if (!ctx.state.wanted && p.state === 'foot' && ctx.params.get('nomenu') !== '1') save('auto'); }
  };
  const keys = () => {
    const i = ctx.input, m = ctx.state.mode; if (i.pressed('pause')) { if (performance.now() - lostLock < 350) return; if (m === 'playing') pause(); else if (m === 'map') { map.show2(false); play(); } else if (m === 'photo') endPhoto(); else if (m === 'phone') { phone.back(); } else if (m === 'menu' && !menus.back() && !title) play(); return; }
    if (i.pressed('map')) { if (m === 'playing' || m === 'phone') openMap(); else if (m === 'map') { map.show2(false); play(); } }
    if (i.pressed('phone')) { if (m === 'playing') openPhone(); else if (m === 'phone') play(); } if (i.pressed('radio') && m === 'playing' && ctx.player.vehicle) audio.radio.cycle();
    if (hintT > 0 && i.keys.has('Enter')) hintT = .01;
  };
  const startPhoto = () => { menus.close(); phone.set(false); mode('photo', true); photo.start(ctx); }, endPhoto = () => { photo.stop(ctx); play(); };
  return {
    name: 'ui',
    init(c: Ctx) {
      ctx = c; const L = ctx.params.get('lang') ?? store.get('lang'); setLang(L === 'no' || L === 'en' ? L as Lang : ctx.params.has('nomenu') ? 'en' : defaultLang()); initStyle(); loadSettings(ctx); audio = new AudioEngine(ctx); ctx.audio = audio; tiles = new MapTiles(ctx.world, ctx.roads); tiles.warm(); marks = new Markers(root); gps = new Gps(); hud = new Hud(root, ctx, gps); hudOff = new Flag(hud.root, 'off'); mini = new MiniMap(hud.mapSlot, tiles, gps, marks); hint = h('div', 'hint', root);
      map = new BigMap(root, ctx, tiles, gps, marks); map.onClose = () => { click(); map.show2(false); play(); }; map.onTravel = travel; map.onClick = click; flight = new TitleFlight(); photo = new PhotoMode(root, ctx); photo.onClose = endPhoto; photo.onShot = shot;
      menus = new Menus(root, ctx, { resume: play, newGame: () => fade(() => { newGame(ctx); play(); showHint(); }), load: s => { const q = readSave(s); if (q) fade(() => { applySave(ctx, q); ctx.ui.setWaypoint(null); play(); showHint(); }); }, save, map: openMap, phone: openPhone, photo: startPhoto, quit: toTitle, click }); 
      taxi.fade = f => fade(f, 500); phone = new Phone(root, ctx, audio.radio, taxi, gps, photos, { close: play, map: openMap, camera: startPhoto }); touch = new Touch(root, ctx, { map: openMap, phone: openPhone, pause }); touchOn = new Flag(root, 'tch'); shops.init(ctx);
      hud.onPrompt = k => touch.tap(k === 'F' ? 'enter' : 'interact'); audio.radio.onChange = (s, song) => hud.station(s ? `${s.name} ${s.freq}` : 'Radio off', song || s?.style || ''); audio.radio.onSpeak = (who, line, ms) => { if (ctx.state.mode === 'playing') hud.subtitle(line, ms, who); }; mini.el.addEventListener('click', () => { if (ctx.settings.touch) openMap(); }); fadeEl = h('div', 'fade', root);
      const ui: UiService = {
        toast: (t, ms) => hud.toast(t, ms), subtitle: (t, ms, who) => hud.subtitle(t, ms, who), big: (t, s, k) => hud.big(t, s, k), setObjective: t => hud.objective(t),
        setMarker(m: Marker) { marks.set(m); if (m.route) { gps.set({ x: m.x, z: m.z }); routed = m.id; } }, removeMarker(id) { marks.remove(id); if (routed === id) { routed = ''; gps.set(null); } },
        setWaypoint(p) { routed = p ? 'waypoint' : ''; gps.set(p); if (p) marks.set({ id: 'waypoint', x: p.x, z: p.z, icon: 'pin', color: '#ffd166', world: true, radius: 2 }); else marks.remove('waypoint'); gps.reached = () => { marks.remove('waypoint'); routed = ''; hud.toast('You have arrived'); }; },
      };
      const draw = ctx.env.render; let covered = 0; ctx.env.render = (c2, dt) => { covered = c2.state.mode === 'map' ? covered + 1 : 0; if (covered < 3) draw.call(ctx.env, c2, dt); };      // the map hides the scene, so do not draw it
      ctx.ui = ui; (window as any).__ui = { menus, map, photo, hud, startPhoto, openMap, openPhone, phone, audio, taxi, gps, tiles, pause, play, toTitle, photos };
      const size = () => { W = innerWidth; H = innerHeight; mini.resize(); map.resize(); }; addEventListener('resize', size); size(); requestAnimationFrame(size);
      ctx.bus.on('mode', e => { if (e.mode === 'menu' && !title && !ctx.state.paused) { title = true; menus.openTitle(); ctx.input.enabled = false; audio.radio.setMenu(true); } }); ctx.bus.on('scooter:rent', () => stat(ctx, 'scooters')); ctx.bus.on('player:respawn', () => { autosave = 2; });
      for (const k of ['transit:board', 'transit:alight'] as const) ctx.bus.on(k, e => { ctx.state.flags['stop:' + e.stop.id] = true; });
      document.addEventListener('pointerlockchange', () => {      // Esc pauses; a release we asked for does not, and a late grant is given back
        if (document.pointerLockElement) { if (ctx.state.mode !== 'playing') { freed = true; freedAt = performance.now(); ctx.input.unlock(); } return; } if (freed || performance.now() - freedAt < 700) { freed = false; return; } if (ctx.state.mode === 'playing' && !ctx.settings.touch) { lostLock = performance.now(); pause(); } });
      document.addEventListener('visibilitychange', () => { if (document.hidden && ctx.state.mode === 'playing' && ctx.params.get('nomenu') !== '1') { pause(); if (!ctx.state.wanted) save('auto'); } });
    },
    update(dt) {
      const now = performance.now(), real = Math.min(.1, (now - last) / 1000); last = now; keys(); const m = ctx.state.mode, on = m === 'playing' || m === 'phone' || m === 'dead' || m === 'busted';
      hudOff.set(!on); if (on) gps.update(real, ctx); hud.update(real, ctx, on); if (on) mini.update(real, ctx); tiles.pump(on ? 1.5 : m === 'map' ? 14 : 4); map.update(real); if (m === 'playing' && dt) { track(dt); shops.update(dt, ctx); } if (on) taxi.update(dt, ctx); audio.update(real); phone.update(real); touch.update(); touchOn.set(ctx.settings.touch);
      if (hintT > 0 && (hintT -= real) <= 0) hint.classList.remove('on'); if (title && m === 'menu') flight.update(real, ctx); else if (m === 'photo') photo.update(real, ctx);
      if (resetFov && on) { resetFov = false; ctx.camera.fov = ctx.settings.fov; ctx.camera.updateProjectionMatrix(); }
    },
    late() { const m = ctx.state.mode; marks.update(ctx, m === 'playing' || m === 'phone', W, H); },
  };
}
