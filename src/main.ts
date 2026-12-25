import * as THREE from 'three';
import { Bus } from './core/events.ts';
import { Input } from './core/input.ts';
import { World } from './core/world.ts';
import { RoadGraph } from './core/roads.ts';
import { newSettings, newState, setState } from './core/state.ts';
import { AutoQuality, STEPS, isLevel, startStep } from './core/auto.ts';
import { setProgress } from './core/data.ts';
import { FlyCam, stubAudio, stubEnv, stubPeople, stubPlayer, stubTraffic, stubUi, stubVehicles } from './core/stubs.ts';
import type { Ctx, Quality, System } from './core/types.ts';

const savedKey = () => { try { return localStorage.getItem('bergen.googleKey'); } catch { return null; } };
/** Load order matters: later systems may use services registered by earlier ones during init(). */
const SYSTEMS: Record<string, () => Promise<{ create(): System }>> = {
  env: () => import('./env/index.ts'),
  ground: () => import('./ground/index.ts'),
  city: () => import('./city/index.ts'),
  vehicles: () => import('./vehicles/index.ts'),
  traffic: () => import('./traffic/index.ts'),
  net: () => import('./net/index.ts'),
  people: () => import('./people/index.ts'),
  ui: () => import('./ui/index.ts'),
  ...(savedKey() ? { google: () => import('./google/index.ts') } : {}),
};
const params = new URLSearchParams(location.search), $ = (i: string) => document.getElementById(i)!;
const text = (t: string) => { const e = document.getElementById('boot-text'); if (e) e.textContent = t; };

async function boot() {
  const canvas = $('game') as HTMLCanvasElement, renderer = new THREE.WebGLRenderer({ canvas, antialias: params.get('aa') !== '0', powerPreference: 'high-performance', logarithmicDepthBuffer: false });
  let saved: string | null = null, reached: string | null = null; try { saved = localStorage.getItem('bergen.quality'); reached = localStorage.getItem('bergen.autoStep'); } catch { /* sandboxed */ }
  const chosen = params.get('q') ?? saved, auto = isLevel(chosen) ? null : new AutoQuality(startStep(reached, matchMedia('(pointer: coarse)').matches));
  const settings = newSettings(isLevel(chosen) ? chosen : 'high'), state = newState(), scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(settings.fov, 1, .15, 30000);
  if (auto) Object.assign(settings, STEPS[auto.step].set);
  renderer.outputColorSpace = THREE.SRGBColorSpace; renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.shadowMap.enabled = settings.shadows; renderer.info.autoReset = false;
  const world = new World(), roads = new RoadGraph(); let got = 0; setProgress((_f, b) => { got += b; text(`Loading Bergen… ${(got / 1e6).toFixed(1)} MB`); });
  await Promise.all([world.load(), roads.load(world)]);
  const ctx: Ctx = { scene, camera, renderer, world, roads, input: new Input(canvas), bus: new Bus(), state, settings, time: 0, frame: 0, params, env: null as any, vehicles: stubVehicles(), player: stubPlayer(), traffic: stubTraffic(), people: stubPeople(), ui: stubUi(), audio: stubAudio() };
  (window as any).__game = ctx; (window as any).THREE = THREE;
  if (params.has('hour')) state.hour = +params.get('hour')!; if (params.has('weather')) { state.weather = params.get('weather') as any; state.autoWeather = false; }
  const want = params.get('sys')?.split(','), list: System[] = [];
  for (const [k, imp] of Object.entries(SYSTEMS)) {
    if (want && !want.includes(k)) { if (k === 'env') ctx.env = stubEnv(scene); continue; }
    text(`Building ${{ env: 'the weather', ground: 'streets', city: 'houses', vehicles: 'cars', traffic: 'Bybanen', net: 'the line to your friends', people: 'people', ui: 'interface', google: 'Google 3D view' }[k]}…`); await new Promise(r => setTimeout(r));
    const t = performance.now();
    try { const s = (await imp()).create(); await s.init(ctx); list.push(s); console.info(`[boot] ${k} ${(performance.now() - t).toFixed(0)} ms`); } catch (e) { console.error(`system ${k} failed to start`, e); }
    if (!ctx.env) ctx.env = stubEnv(scene);
  }
  const fly = params.get('fly') === '1' || (want && !want.includes('people')) ? new FlyCam(ctx) : null;
  if (!fly && params.has('pos')) { const [x, z] = params.get('pos')!.split(',').map(Number); ctx.player.teleport(x, z, +(params.get('yaw') ?? 0) * Math.PI / 180); }
  const resize = () => { const w = innerWidth, h = innerHeight; renderer.setPixelRatio(Math.min(devicePixelRatio || 1, 2) * Math.min(1, settings.pixelRatio)); renderer.setSize(w, h, false); camera.aspect = w / Math.max(1, h); camera.fov = settings.fov; camera.far = Math.max(12000, settings.drawDistance * 6); camera.updateProjectionMatrix(); ctx.env.resize(w, h, ctx); };
  addEventListener('resize', resize); ctx.bus.on('settings', resize); resize();
  setState(ctx, { mode: params.get('nomenu') === '1' || fly || !list.some(s => s.name === 'ui') ? 'playing' : 'menu' });
  document.getElementById('boot')?.remove(); canvas.focus();
  let last = performance.now(), acc = 0; const H = 1 / 60, bad = new Map<string, number>();
  const guard = (s: System, f: () => void) => { try { f(); } catch (e) { const n = (bad.get(s.name) ?? 0) + 1; bad.set(s.name, n); if (n <= 5) console.error(`system ${s.name}`, e); } };
  const step = (real: number) => {
    const dt = state.paused ? 0 : Math.min(.1, real); ctx.input.poll(); ctx.time += dt; ctx.frame++;
    if (dt) { acc = Math.min(acc + dt, 6 * H); while (acc >= H) { acc -= H; for (const s of list) if (s.fixed) guard(s, () => s.fixed!(H, ctx)); } }
    for (const s of list) if (s.update) guard(s, () => s.update!(dt, ctx)); fly?.update(Math.min(.1, real), ctx); camera.updateMatrixWorld();
    for (const s of list) if (s.late) guard(s, () => s.late!(dt, ctx));
  };
  let picked = false; const tune = (real: number) => {
    if (!auto || picked) return; if (state.mode !== 'playing' || state.paused || document.hidden) return auto.reset(); const s = auto.frame(real); if (!s) return;
    try { if (localStorage.getItem('bergen.quality')) { picked = true; return; } } catch { /* sandboxed */ }      // the player chose a level in Settings
    Object.assign(settings, s); ctx.bus.emit('settings', settings); console.info(`[quality] ${STEPS[auto.step].name}`); try { localStorage.setItem('bergen.autoStep', String(auto.step)); } catch { /* sandboxed */ }
    ctx.ui.toast('Picture quality lowered to keep the game smooth');
  };
  const frame = (now: number) => { requestAnimationFrame(frame); const real = Math.max(0, (now - last) / 1000); last = now; if ((window as any).__hold) return; step(real); tune(real); renderer.info.reset(); ctx.env.render(ctx, real); (window as any).__frames = ctx.frame; };
  /** Tests: advance the simulation n steps of dt seconds without drawing (fast on software GL). */
  (window as any).__sim = (n: number, dt = 1 / 60) => { for (let i = 0; i < n; i++) step(dt); };
  requestAnimationFrame(frame); (window as any).__ready = true;
}
boot().catch(e => { console.error(e); text(`Could not start: ${e?.message ?? e}`); });
