/** Weather looks, blending between them, auto weather, slow wetness and snow build-up. */
import type { Ctx, Weather } from '../core/types.ts';
import { setState } from '../core/state.ts';

export interface Look {
  /** cloud cover 0..1, how grey the sky is, sky brightness when grey, direct sun share, moving cloud shadow strength */
  cover: number; grey: number; bright: number; sun: number; shadow: number;
  /** haze distance (m) and its scale height; shallow ground fog density and height */
  vis: number; hazeH: number; fogD: number; fogH: number;
  /** low cloud on the hills: base, softness, density per metre, raggedness */
  base: number; soft: number; dens: number; rag: number;
  rain: number; snow: number; wind: number; /** strength of drifting cloud sprites round the summits */ wisps: number;
}
export const LOOKS: Record<Weather, Look> = {
  clear:    { cover: .3,  grey: 0,   bright: 1,   sun: 1,   shadow: .25, vis: 42000, hazeH: 1400, fogD: 0,     fogH: 60, base: 1500, soft: 200, dens: 0,     rag: 90,  rain: 0,  snow: 0, wind: 3,  wisps: .35 },
  cloudy:   { cover: .56, grey: .18, bright: 1,   sun: .95, shadow: .8,  vis: 24000, hazeH: 1200, fogD: 0,     fogH: 60, base: 640,  soft: 160, dens: .0011, rag: 120, rain: 0,  snow: 0, wind: 5,  wisps: 1 },
  overcast: { cover: .97, grey: .92, bright: .92, sun: .12, shadow: .4,  vis: 9000,  hazeH: 1000, fogD: 0,     fogH: 60, base: 430,  soft: 130, dens: .0035, rag: 110, rain: 0,  snow: 0, wind: 5,  wisps: 1 },
  rain:     { cover: 1,   grey: 1,   bright: .66, sun: .05, shadow: 0,   vis: 4200,  hazeH: 900,  fogD: 0,     fogH: 60, base: 300,  soft: 120, dens: .005,  rag: 100, rain: .6, snow: 0, wind: 8,  wisps: .9 },
  storm:    { cover: 1,   grey: 1,   bright: .27,  sun: .02, shadow: 0,   vis: 2600,  hazeH: 800,  fogD: 0,     fogH: 60, base: 220,  soft: 110, dens: .006,  rag: 90,  rain: 1,  snow: 0, wind: 17, wisps: .5 },
  fog:      { cover: .8,  grey: .85, bright: .95, sun: .22, shadow: 0,   vis: 5000,  hazeH: 700,  fogD: .0062, fogH: 95, base: 900,  soft: 200, dens: .001,  rag: 80,  rain: 0,  snow: 0, wind: 1.2, wisps: .4 },
  snow:     { cover: 1,   grey: .97, bright: .9,  sun: .1,  shadow: 0,   vis: 1700,  hazeH: 700,  fogD: 0,     fogH: 60, base: 300,  soft: 140, dens: .004,  rag: 90,  rain: 0,  snow: 1, wind: 3.5, wisps: .4 },
};
const KEYS = Object.keys(LOOKS.clear) as (keyof Look)[], LOG = new Set<keyof Look>(['vis']);

/** What usually follows what. Bergen is wet, but after every shower the sun gets a chance. */
const NEXT: Record<Weather, [Weather, number][]> = {
  clear: [['cloudy', 7], ['clear', 1], ['fog', .8]], cloudy: [['clear', 4], ['overcast', 3], ['rain', 2.5]], overcast: [['rain', 5], ['cloudy', 3.5], ['snow', .15]],
  rain: [['cloudy', 4], ['overcast', 2.5], ['clear', 2], ['storm', 1]], storm: [['rain', 3], ['cloudy', 2]], fog: [['clear', 3], ['cloudy', 2], ['overcast', 1]], snow: [['cloudy', 2], ['clear', 2]],
};
const STAY: Record<Weather, number> = { clear: 330, cloudy: 260, overcast: 150, rain: 210, storm: 120, fog: 130, snow: 160 };

export class WeatherSim {
  now: Look; wet = 0; snow = 0; flash = 0; gust = 1; windX = 0; windZ = 0; /** set when lightning strikes, seconds until the thunder */ thunder = -1;
  private from: Look; private to: Weather; private t = 1; private dur = 1; private left: number; private strike = 6;
  constructor(ctx: Ctx) {
    this.to = LOOKS[ctx.state.weather] ? ctx.state.weather : 'cloudy'; this.now = { ...LOOKS[this.to] }; this.from = { ...this.now }; this.left = STAY[this.to] * .7;
    this.wet = this.now.rain > 0 ? 1 : 0; this.snow = this.now.snow > 0 ? .85 : 0;
  }
  settle(w: Weather) { this.to = w; this.blend(1); this.wet = this.now.rain > 0 ? 1 : 0; this.snow = this.now.snow > 0 ? .85 : 0; }
  get target() { return this.to; }
  set(w: Weather, seconds: number) { if (!LOOKS[w]) return; this.from = { ...this.now }; this.to = w; this.t = 0; this.dur = Math.max(.01, seconds); this.left = STAY[w] * (.7 + Math.random() * .7); if (seconds <= 0) this.blend(1); }
  private blend(t: number) { this.t = t; const k = t * t * (3 - 2 * t), a = this.from, b = LOOKS[this.to], n = this.now; for (const key of KEYS) n[key] = LOG.has(key) ? Math.exp(Math.log(a[key]) * (1 - k) + Math.log(b[key]) * k) : a[key] + (b[key] - a[key]) * k; }
  update(dt: number, ctx: Ctx) {
    if (ctx.state.weather !== this.to) { this.set(ctx.state.weather, 15); ctx.bus.emit('weather', { weather: this.to }); }
    if (!dt) return;
    if (this.t < 1) this.blend(Math.min(1, this.t + dt / this.dur));
    if (ctx.state.autoWeather && !ctx.net?.following && (this.left -= dt) < 0) { const L = NEXT[this.to]; let r = Math.random() * L.reduce((s, l) => s + l[1], 0), w = L[0][0]; for (const l of L) { r -= l[1]; if (r <= 0) { w = l[0]; break; } } this.set(w, 35); setState(ctx, { weather: w }); ctx.bus.emit('weather', { weather: w }); this.left = STAY[w] * (.7 + Math.random() * .7); }
    const n = this.now, dry = (.0045 + n.sun * .009) * (1 + n.wind * .04);
    this.wet = n.rain > .05 ? Math.min(1, this.wet + dt * n.rain * .05) : Math.max(n.snow > .3 ? .3 : 0, this.wet - dt * dry);
    this.snow = n.snow > .05 ? Math.min(1, this.snow + dt * n.snow * .012) : Math.max(0, this.snow - dt * (.006 + n.rain * .02 + n.sun * .006));
    const a = .5 + ctx.time * .004; this.gust = .75 + .35 * Math.sin(ctx.time * .37) * Math.sin(ctx.time * .13 + 1) + .15 * Math.sin(ctx.time * 1.1); this.windX = Math.cos(a) * n.wind * this.gust; this.windZ = -Math.sin(a) * n.wind * this.gust;
    this.flash = Math.max(0, this.flash - dt * 5); if (this.thunder >= 0) { this.thunder -= dt; if (this.thunder < 0) ctx.audio.play('thunder', { vol: .5 + Math.random() * .5 }); }
    if (n.wind > 13) { this.strike -= dt; if (this.strike < 0) { const again = Math.random() < .45; this.flash = .6 + Math.random() * .4; this.strike = again ? .12 + Math.random() * .2 : 7 + Math.random() * 16; if (this.thunder < 0) this.thunder = .8 + Math.random() * 4; } }
  }
}
