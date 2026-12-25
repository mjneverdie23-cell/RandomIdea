/**
 * Sound. One-shot names (dashes and underscores are the same): click open close unlock lock error cash pickup message ring camera pass fail door door-chime hurt punch swing thud land jump
 * gun taser empty reload crash-s crash-m crash-l glass explosion thunder splash swim step (picks the surface) tram-bell bell-low bell-high ferry-horn ship-horn train-horn gull crow bird.
 * Loop names: horn siren siren2 petrol sport diesel moto boat ship electric scooter rail tyre wettyre skid rain roof wind waves city crowd air.
 * Automatic, so nobody else needs to play them: engines, tyres, horns, sirens, trams, ferries, crashes, rain, wind, waves, gulls, church bells, city hum.
 */
import * as THREE from 'three';
import type { AudioService, Ctx, Vehicle } from '../../core/types.ts';
import { SURF } from '../../core/world.ts';
import { sound } from './synth.ts';
import { Radio } from './radio.ts';

interface Loop { src: AudioBufferSourceNode; gain: GainNode; lp: BiquadFilterNode; pan: PannerNode | null; name: string; vol: number; used: number; owner: string }
interface Shot { name: string; vol: number; rate: number; pos: THREE.Vector3 | null; at: number }
const ALIAS: Record<string, string> = { bell: 'bell-high', crash: 'crash-m', shoot: 'gun', gunshot: 'gun', pistol: 'gun', hit: 'punch', horn: 'loop-horn', beep: 'unlock', coin: 'cash', footstep: 'step', chime: 'door-chime', whoosh: 'swing' };
const REACH: Record<string, number> = { gun: 14, explosion: 40, thunder: 200, 'ferry-horn': 45, 'ship-horn': 80, 'train-horn': 30, 'bell-low': 40, 'bell-high': 36, 'crash-l': 14, 'crash-m': 10 };
const lerp = (a: number, b: number, k: number) => a + (b - a) * Math.min(1, k), f = new THREE.Vector3(), u = new THREE.Vector3();
const STEP: Record<number, string> = { [SURF.grass]: 'grass', [SURF.garden]: 'grass', [SURF.forest]: 'grass', [SURF.scrub]: 'grass', [SURF.pitch]: 'grass', [SURF.wetland]: 'wet', [SURF.dirt]: 'gravel', [SURF.gravel]: 'gravel', [SURF.ballast]: 'gravel', [SURF.sand]: 'gravel', [SURF.rock]: 'cobble', [SURF.cobble]: 'cobble', [SURF.paved]: 'cobble', [SURF.deck]: 'wood' };

export class AudioEngine implements AudioService {
  ac: AudioContext | null = null; sfx!: GainNode; amb!: GainNode; out!: GainNode; radio: Radio; private loops = new Map<string, Loop>(); private queue: Shot[] = []; private frame = 0; private ctx: Ctx; private scanT = 0; private cars: Vehicle[] = []; private list: Vehicle[] = []; private env = { rain: 0, wind: 0, wave: 0, city: 0, in: 0 }; private birdT = 5; private bells: { n: number; t: number; pos: THREE.Vector3 }[] = []; private hour = -1; private moving = new Map<number, { on: boolean; t: number }>(); private last = new Map<string, number>(); private rpm = 900; private noise = 0; private outerLp!: BiquadFilterNode; private duck = 1;
  constructor(ctx: Ctx) {
    this.ctx = ctx; this.radio = new Radio(this); const go = () => this.start(); for (const e of ['pointerdown', 'keydown', 'touchend'] as const) addEventListener(e, go, { passive: true });
    ctx.bus.on('vehicle:crash', e => { const q = e.impulse; if (q < 1.2) return; this.play(q > 13 ? 'crash-l' : q > 5 ? 'crash-m' : 'crash-s', { pos: e.vehicle.pos, vol: Math.min(1, .25 + q / 16), rate: .9 + Math.random() * .2 }); });
    ctx.bus.on('scooter:rent', () => this.play('unlock', { vol: .7 })); ctx.bus.on('scooter:return', () => this.play('lock', { vol: .7 })); ctx.bus.on('player:dead', () => this.play('fail', { vol: .8 })); ctx.bus.on('player:busted', () => this.play('fail', { vol: .8 })); ctx.bus.on('player:enter', () => this.radio.entered()); ctx.bus.on('player:exit', () => this.radio.left());
    ctx.bus.on('transit:alight', () => this.play('door-chime', { vol: .5 }));
  }
  /** Browsers only allow sound after a click or key press. */
  start() {
    if (this.ac) { if (this.ac.state === 'suspended') void this.ac.resume().catch(() => {}); return; } const AC = window.AudioContext ?? (window as any).webkitAudioContext; if (!AC) return;
    try { this.ac = new AC({ latencyHint: 'interactive' }) as AudioContext; } catch { return; } const a = this.ac, c = a.createDynamicsCompressor(); c.threshold.value = -14; c.ratio.value = 5; c.attack.value = .004; c.release.value = .22; c.connect(a.destination); this.out = a.createGain(); this.out.connect(c); this.outerLp = a.createBiquadFilter(); this.outerLp.type = 'lowpass'; this.outerLp.frequency.value = 18000; this.outerLp.connect(this.out);
    this.sfx = a.createGain(); this.sfx.connect(this.out); this.amb = a.createGain(); this.amb.connect(this.outerLp); this.radio.init(a, this.out);
  }
  private key(n: string) { n = n.replace(/_/g, '-'); return ALIAS[n] ?? n; }
  play(name: string, o: { pos?: THREE.Vector3; vol?: number; rate?: number } = {}) {
    if (!this.ac || this.ac.state !== 'running') return; let n = this.key(name); const p = o.pos; if (n === 'step') n = 'step-' + this.surface(p ?? this.ctx.player.pos); if (n === 'gull') n = 'gull-' + (1 + (Math.random() * 3 | 0));
    if (p) { const d = p.distanceTo(this.ctx.camera.position); if (d > (REACH[n] ?? 7) * 22) return; } const now = this.ac.currentTime, l = this.last.get(n) ?? -1; if (now - l < .03) return; this.last.set(n, now); if (this.queue.length < 24) this.queue.push({ name: n, vol: o.vol ?? 1, rate: o.rate ?? 1, pos: p ? p.clone() : null, at: now });
  }
  private surface(p: THREE.Vector3) { const w = this.ctx.world, e = this.ctx.env.uniforms, g = w.groundAt(p.x, p.z, p.y + .5); if (g.deck) return 'asphalt'; const s = STEP[g.surface] ?? 'asphalt'; if (e.uSnow.value > .35 && s !== 'wood') return 'snow'; return e.uWet.value > .55 && (s === 'asphalt' || s === 'cobble') && Math.random() < .5 ? 'wet' : s; }
  private panner(ref: number) { const p = this.ac!.createPanner(); p.panningModel = 'equalpower'; p.distanceModel = 'inverse'; p.refDistance = ref; p.rolloffFactor = 1.3; p.maxDistance = 4000; return p; }
  private fire(s: Shot) {
    const a = this.ac!, b = sound(a, s.name); if (!b) return; const src = a.createBufferSource(), g = a.createGain(); src.buffer = b; src.playbackRate.value = s.rate; g.gain.value = s.vol * .7; src.connect(g); if (s.pos) { const p = this.panner(REACH[s.name] ?? 7); p.positionX.value = s.pos.x; p.positionY.value = s.pos.y; p.positionZ.value = s.pos.z; g.connect(p).connect(this.sfx); } else g.connect(this.sfx); src.start(); src.onended = () => { src.disconnect(); g.disconnect(); };
  }
  loop(name: string, id: string, o: { pos?: THREE.Vector3; vol: number; rate?: number }) { this.hold(name, id, o.pos ?? null, o.vol, o.rate ?? 1, 20000, 8, 'ext'); }
  private hold(name: string, id: string, pos: THREE.Vector3 | null, vol: number, rate: number, cut = 20000, ref = 8, owner = 'auto', bus = this.sfx) {
    if (!this.ac) return; let l = this.loops.get(id); const n = this.key(name), t = this.ac.currentTime; if (l && l.name !== n) { this.stop(id); l = undefined; }
    if (!l) { if (vol < .004) return; const b = sound(this.ac, 'loop-' + n) ?? sound(this.ac, n); if (!b) return; const src = this.ac.createBufferSource(), gain = this.ac.createGain(), lp = this.ac.createBiquadFilter(); src.buffer = b; src.loop = true; gain.gain.value = 0; lp.type = 'lowpass'; lp.frequency.value = cut; src.connect(lp).connect(gain); const pan = pos ? this.panner(ref) : null; if (pan) gain.connect(pan).connect(bus); else gain.connect(bus); src.start(0, Math.random() * b.duration); l = { src, gain, lp, pan, name: n, vol: -1, used: this.frame, owner }; this.loops.set(id, l); }
    l.used = this.frame; if (Math.abs(l.vol - vol) > .003) { l.vol = vol; l.gain.gain.setTargetAtTime(vol, t, .05); } l.src.playbackRate.setTargetAtTime(Math.max(.05, Math.min(6, rate)), t, .04); l.lp.frequency.setTargetAtTime(cut, t, .06); if (l.pan && pos) { l.pan.positionX.value = pos.x; l.pan.positionY.value = pos.y; l.pan.positionZ.value = pos.z; }
  }
  stop(id: string) { const l = this.loops.get(id); if (!l || !this.ac) return; this.loops.delete(id); l.gain.gain.setTargetAtTime(0, this.ac.currentTime, .06); setTimeout(() => { try { l.src.stop(); } catch { /* ended */ } l.src.disconnect(); l.gain.disconnect(); l.lp.disconnect(); l.pan?.disconnect(); }, 400); }

  // ---- vehicles
  private engineLoop(v: Vehicle) { const s = v.spec.sound, k = v.spec.kind; if (k === 'bicycle' || k === 'gondola') return ''; if (k === 'escooter') return 'scooter'; if (s === 'electric') return 'electric'; if (s === 'rail') return 'rail'; if (s === 'boat') return 'boat'; if (s === 'ship') return 'ship'; if (k === 'motorcycle') return 'moto'; return s === 'diesel' ? 'diesel' : v.spec.topSpeed > 60 ? 'sport' : 'petrol'; }
  private vehicle(v: Vehicle, mine: boolean, dt: number) {
    const L = this.engineLoop(v), id = 'v' + v.id, sp = Math.abs(v.speed), thr = Math.abs(v.controls.throttle), pos = mine ? null : v.pos, frac = Math.min(1.1, sp / v.spec.topSpeed); if (v.driver === 'none' && sp < .4 && v.mode !== 'kinematic') return;
    const big = v.spec.mass > 5000 ? 1.4 : 1; let vol = 0, rate = 1, cut = 9000;
    if (L === 'electric' || L === 'scooter') { vol = (L === 'scooter' ? .13 : .16) * Math.min(1, sp / 3) * (.55 + .45 * (mine ? thr : .5)); rate = .35 + (L === 'scooter' ? sp / 5.5 : frac * 1.9); }
    else if (L === 'rail') { vol = .5 * Math.min(1, sp / 6); rate = .55 + sp / 26; cut = 1500 + sp * 260; } else if (L === 'boat') { vol = .16 + .3 * Math.max(thr, frac * .7); rate = .75 + frac * 1.5 + thr * .15; cut = 700 + thr * 2500 + frac * 1500; } else if (L === 'ship') { vol = .5; rate = .8 + frac * .5; cut = 500; }
    else if (L) {
      let want: number; if (mine) { const G = [0, .13, .26, .42, .6, .8, 1.2]; let g = 1; while (g < 6 && frac > G[g]) g++; const lo = G[g - 1], span = (frac - lo * .55) / (G[g] - lo * .55); want = 850 + span * (v.spec.topSpeed > 60 ? 6200 : L === 'diesel' ? 3300 : 4700) + thr * 380; if (!v.controls.handbrake && sp < 1) want = 850 + thr * 1500; } else want = 950 + ((frac * 5.2) % 1) * 1900 * Math.min(1, sp / 3) + frac * 900;
      if (mine) { this.rpm = lerp(this.rpm, want, dt * (want > this.rpm ? 7 : 5)); want = this.rpm; } rate = want / (L === 'diesel' ? 1200 : 1500); vol = (mine ? .16 + .3 * thr + .1 * frac : .3) * big; cut = mine ? 700 + thr * 3600 + want * .35 : 2600; if (L === 'sport' || L === 'moto') cut *= 1.4;
    }
    if (L) this.hold(L, id, pos, vol, rate, cut, L === 'ship' ? 26 : L === 'rail' ? 11 : 6);
    const wheels = !['boat', 'ferry', 'tram', 'train', 'funicular', 'gondola'].includes(v.spec.kind);
    if (wheels) { const wet = this.ctx.env.uniforms.uWet.value, n = Math.min(1, sp / 24) * (mine ? .3 : .42) * (v.spec.mass < 60 ? .35 : 1); this.hold('tyre', id + 't', pos, n * (1 - wet * .5), .6 + sp / 38, 700 + sp * 120, 6); if (wet > .25) this.hold('wettyre', id + 'w', pos, n * wet * .8, .7 + sp / 40, 9000, 6); }
    if (mine && wheels) { const h = v.heading, side = Math.abs(v.vel.x * Math.cos(h) + v.vel.z * Math.sin(h)), slip = Math.max(0, side - 2.2) / 6 + (sp > 4 && (v.controls.handbrake || v.controls.brake > .85 && sp > 9) ? .5 : 0); this.hold('skid', 'skid', null, Math.min(.42, slip * .5) * (1 - this.ctx.env.uniforms.uWet.value * .5), .8 + Math.min(.5, sp / 50), 8000); this.hold('air', 'air', null, Math.pow(Math.min(1, sp / 45), 2) * .3, .7 + sp / 60, 900 + sp * 60); }
    if (v.controls.horn) { if (v.spec.kind === 'escooter' || v.spec.kind === 'bicycle') this.play('tram-bell', { pos: v.pos, vol: .25, rate: 2.1 }); else if (v.spec.kind === 'boat' || v.spec.kind === 'ferry') this.hold('horn', id + 'h', pos, .4, .55, 1200, 14); else this.hold('horn', id + 'h', pos, .4, big > 1 ? .72 : 1, 5000, 9); }
    if (v.siren) this.hold(mine && this.ctx.input.held('horn') ? 'siren2' : 'siren', id + 's', pos, mine ? .22 : .5, 1, 4200, 20);
    // trams ring and ferries sound off as they leave
    const k = v.spec.kind; if (!mine && (k === 'tram' || k === 'ferry')) { let m = this.moving.get(v.id); if (!m) this.moving.set(v.id, m = { on: sp > .5, t: 0 }); const now = performance.now() / 1000; if (sp > .7 && !m.on) { m.on = true; if (now - m.t > 20) { m.t = now; if (k === 'tram') { if (v.spec.id.includes('front')) this.play('tram-bell', { pos: v.pos, vol: .6 }); } else this.play(L === 'ship' ? 'ship-horn' : 'ferry-horn', { pos: v.pos, vol: .7 }); } } else if (sp < .2) m.on = false; }
  }
  private place(x: number, z: number, h = 30) { return new THREE.Vector3(x, this.ctx.world.heightAt(x, z) + h, z); }
  private nature(dt: number) {
    const c = this.ctx, p = c.camera.position, w = c.state.weather, E = this.env, un = c.env.uniforms, alt = Math.max(0, p.y - 60), title = c.state.mode === 'menu'; const g = c.world.groundAt(p.x, p.z, p.y), shelter = g.deck === 'tunnel' ? 1 : 0, car = c.player.vehicle && !['escooter', 'bicycle', 'motorcycle', 'boat'].includes(c.player.vehicle.spec.kind) && c.player.view !== 'cinematic' ? 1 : 0;
    E.in = lerp(E.in, Math.max(shelter, car * .75), dt * 3); E.rain = lerp(E.rain, w === 'rain' ? .62 : w === 'storm' ? 1 : 0, dt * .3); const ws = Math.hypot(un.uWind.value.x, un.uWind.value.y); E.wind = lerp(E.wind, Math.min(1, (w === 'storm' ? .7 : .08 + Math.min(.3, ws * .025)) + alt / 700), dt * .5);
    const sh = c.world.shore(p.x, p.z), near = Math.max(0, 1 - Math.max(0, sh) / 30) * Math.max(0, 1 - Math.max(0, p.y - 4) / 90), dc = Math.hypot(p.x - 100, p.z - 150); E.wave = lerp(E.wave, near * (.45 + E.wind * .7), dt * 1.5); E.city = lerp(E.city, Math.max(.08, 1 - dc / 3600) * Math.max(.1, 1 - alt / 420) * (un.uNight.value > .5 ? .6 : 1), dt);
    const o = 1 - E.in * .72, A = this.amb; this.outerLp.frequency.value = 18000 * Math.pow(.05, E.in); this.hold('rain', 'a:rain', null, E.rain * .55 * (1 - shelter * .9), 1, 14000, 1, 'auto', A); if (E.in > .1 && E.rain > .03) this.hold('roof', 'a:roof', null, E.rain * car * .5 * E.in, .95, 6000); this.hold('wind', 'a:wind', null, E.wind * .5 * o, .8 + E.wind * .5, 6000, 1, 'auto', A); this.hold('waves', 'a:waves', null, E.wave * .55, 1, 9000, 1, 'auto', A); this.hold('city', 'a:city', null, E.city * .3, 1, 3000, 1, 'auto', A);
    let n = 0; if (!title) for (const q of c.people.all) { const dx = q.pos.x - p.x, dz = q.pos.z - p.z; if (dx * dx + dz * dz < 900) n++; } this.noise = lerp(this.noise, Math.min(1, n / 22), dt * .6); this.hold('crowd', 'a:crowd', null, this.noise * .2 * o, 1, 2600, 1, 'auto', A);
    if ((this.birdT -= dt) < 0) { const day = un.uNight.value < .4; this.birdT = 3 + Math.random() * 9; const a = Math.random() * 6.3, d = 14 + Math.random() * 40, at = this.place(p.x + Math.cos(a) * d, p.z + Math.sin(a) * d, 9 + Math.random() * 14); if (E.rain < .7) { const s = c.world.surfaceAt(p.x, p.z); if (sh < 30 && p.y < 120) { this.birdT *= day ? .55 : 2; this.play('gull', { pos: at, vol: day ? .75 : .35, rate: .85 + Math.random() * .3 }); } else if (day && (s === SURF.forest || s === SURF.garden || s === SURF.grass)) this.play(Math.random() < .25 ? 'crow' : 'bird', { pos: at, vol: .4, rate: .8 + Math.random() * .5 }); else if (day && Math.random() < .3) this.play('gull', { pos: at, vol: .3 }); } }
    // church bells: count the hour, one stroke at the half
    const H = Math.floor(c.state.hour * 2) / 2; if (H !== this.hour) { if (this.hour >= 0 && Math.abs(H - this.hour) <= .5) { const n12 = H % 1 ? 1 : ((H + 11) % 12) + 1; this.bells = [{ n: n12, t: .2, pos: this.place(368, -95, 45) }, { n: n12, t: 1.5, pos: this.place(-254, 492, 55) }, { n: n12, t: 2.4, pos: this.place(-33, -658, 40) }]; } this.hour = H; }
    for (const b of this.bells) if (b.n > 0 && (b.t -= dt) < 0) { b.t = 2.6; b.n--; if (b.pos.distanceTo(p) < 900) this.play(b.pos.x === 368 ? 'bell-low' : 'bell-high', { pos: b.pos, vol: .9, rate: b.pos.x < -100 ? .84 : 1 }); }
  }
  update(real: number) {
    const a = this.ac; if (!a || a.state !== 'running') { this.queue.length = 0; return; } const c = this.ctx, S = c.settings, st = c.state, t = a.currentTime, cam = c.camera, l = a.listener as any; this.frame++; const quiet = st.paused ? 0 : 1; this.duck = lerp(this.duck, quiet, real * 6);
    this.sfx.gain.setTargetAtTime(S.sfx * (st.mode === 'map' || st.mode === 'menu' ? .6 : 1), t, .05); this.amb.gain.setTargetAtTime(S.sfx * (st.mode === 'menu' || st.mode === 'map' ? .5 : 1), t, .1);
    cam.getWorldDirection(f); u.set(0, 1, 0).applyQuaternion(cam.quaternion); if (l.positionX) { l.positionX.value = cam.position.x; l.positionY.value = cam.position.y; l.positionZ.value = cam.position.z; l.forwardX.value = f.x; l.forwardY.value = f.y; l.forwardZ.value = f.z; l.upX.value = u.x; l.upY.value = u.y; l.upZ.value = u.z; } else { l.setPosition(cam.position.x, cam.position.y, cam.position.z); l.setOrientation(f.x, f.y, f.z, u.x, u.y, u.z); }
    for (const s of this.queue) if (t - s.at < .25) this.fire(s); this.queue.length = 0; this.nature(real);
    if (!st.paused) {
      const me = c.player.vehicle; if ((this.scanT -= real) < 0) { this.scanT = .25; this.list.length = 0; const L = c.vehicles.within(cam.position.x, cam.position.z, 130, this.list) ?? this.list; const loud = (v: Vehicle) => v.siren || v.spec.kind === 'ferry' ? -80 : v.spec.kind === 'tram' || v.spec.kind === 'train' ? -25 : 0, d = (v: Vehicle) => v.pos.distanceTo(cam.position) + loud(v); this.cars = L.filter(v => v !== me && (v.driver !== 'none' || v.mode === 'kinematic' || Math.abs(v.speed) > .5 || v.siren)).sort((x, y) => d(x) - d(y)).slice(0, 7); for (const v of c.vehicles.all) if ((v.siren || v.spec.kind === 'ferry') && v !== me && !this.cars.includes(v) && v.pos.distanceTo(cam.position) < 700 && this.cars.length < 10) this.cars.push(v); }
      if (me) this.vehicle(me, true, real); for (const v of this.cars) if (v !== me && c.vehicles.all.has(v)) this.vehicle(v, false, real);
    }
    for (const [id, q] of this.loops) if (q.used !== this.frame && (q.owner === 'auto' || st.paused || this.frame - q.used > 30)) { if (q.vol > .001) { q.vol = 0; q.gain.gain.setTargetAtTime(0, t, .06); } if (this.frame - q.used > 90) this.stop(id); }
    this.radio.update(real);
  }
}
