// PAPER / BELL: original music and sound for the duel.  160 BPM, 9 frames a beat, D minor -> D major.   node duel/score.mjs [seconds]
import { SR, st, mk, add, addS, pan, gainS, filtS, bqc, modal, mtof, rng, hall, plate, comp, limiter, lufs, truePeak, writeWav24, db, fade, satS } from '../audio/inst_core.mjs';
import { section } from '../audio/inst_bow.mjs';
import { taiko, granCassa, timp, crotale, cymSwell, layer } from '../audio/inst_drums.mjs';
import { kotoDI, shamiDI, pizzDI } from '../audio/inst_pluck.mjs';
import { sub, boom, riser, shimmer } from '../audio/inst_synth.mjs';
import { choir } from '../audio/inst_keys.mjs';
import { render } from '../audio/sfx_lib.mjs';
import { fileURLToPath } from 'url'; import path from 'path';
const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const SECS = +(process.argv[2] || 20), n = Math.round(SECS * SR), B = b => b * .375, F = f => f / 24, S = t => Math.round(t * SR);
const put = (o, x, t, g = 1, p = 0) => x.L ? addS(o, x, g, S(t)) : pan(o, x, p, g, S(t));
const level = (b, L) => { const k = lufs(b); return gainS(b, db(L - (Number.isFinite(k) ? k : L))); };
const N_ = Object.fromEntries('C C# D D# E F F# G G# A A# B'.split(' ').flatMap((k, i) => [1, 2, 3, 4, 5, 6].map(o => [k + o, 12 * (o + 1) + i]))); const nn = s => N_[s.replace('Bb', 'A#')];

// ---- the bell: hum, prime, minor third, fifth, nominal and the bright upper ring, each partial a slightly split pair
function bell(f0, v, len = 6, bright = 1) {
  const R = rng('bell' + f0 + v), o = st(S(len)); const M = [[.5, .55, 1.0], [1, 1, .9], [1.189, .62, .72], [1.5, .34, .6], [2, .85, .55], [2.52, .28 * bright, .4], [3.01, .42 * bright, .34], [4.1, .30 * bright, .24], [5.43, .20 * bright, .16], [6.8, .14 * bright, .11], [8.2, .10 * bright, .08]];
  for (const c of [0, 1]) { const x = mk(S(len)); modal(x, M.flatMap(([r, a, t]) => [-1, 1].map(s => ({ f: f0 * r * (1 + s * (.0007 + .0005 * R.u()) * (c ? 1 : -1)), a: a * .5 * v, t60: len * .95 * t * Math.pow(300 / f0, .25), ph: R.r(0, 1) })))); const m = mk(S(.05)); for (let i = 0; i < m.length; i++) m[i] = (R.u() * 2 - 1) * Math.exp(-i / (SR * .003)) * .5 * v * bright; add(x, m); fade(x, .0004, .3); (c ? o.R : o.L).set(x); }
  return o;
}

const drums = st(n), pl = mk(n), bells = st(n), fx = st(n), tone = st(n);
// ---- drums
const hit = (b, v, k = 'oo', p = 0) => put(drums, taiko(layer(v), Math.round(b * 7) % 5, k), B(b), v, p);
hit(0, .45); hit(4, .45); hit(5.5, .3); hit(6, .45);
for (let b = 11; b < 16; b += 1) { hit(b, .8); hit(b + .5, .45, 'hira', -.3); hit(b + .75, .6, 'naga', .3); for (const q of [0, .25, .5, .75]) hit(b + q, q ? .3 : .45, 'shime', .45); }
hit(15.5, .8, 'naga', .2); hit(15.75, .8, 'naga', -.2);
put(drums, granCassa(1, 1), F(185), 1.1); hit(F(185) / .375, 1);
for (let b = 21; b < 26.5; b += .5) { const s = b % 1 === 0; hit(b, s ? .8 : .6, s ? 'oo' : 'hira', s ? 0 : -.3); hit(b + .25, .45, 'naga', .35); hit(b + .375, .45, 'naga', .1); for (const q of [0, .25]) hit(b + q, .45, 'shime', .45); }
for (const [f, v] of [[256, 1], [263, .8], [267, 1]]) { put(drums, granCassa(v, 2), F(f), v); hit(F(f) / .375, v, 'naga', .1); }
for (let i = 0; i < 8; i++) hit(30 + i * .25, .3 + .07 * i, i % 2 ? 'hira' : 'naga', i % 2 ? .3 : -.3);
for (const b of [32, 33.5, 34, 35.5, 36, 36.75, 37.5]) { put(drums, granCassa(b % 2 ? .6 : 1, 1), B(b), b % 2 ? .6 : 1); hit(b, .8); }
hit(38, .3); hit(38.25, .15); hit(39, .3); hit(39.25, .15);
for (let i = 0; i < 11; i++) hit(40 + i / 6, .3 + .055 * i, i % 2 ? 'oo' : 'naga', i % 2 ? .25 : -.25);
put(drums, granCassa(1, 3), F(376), 1.4); hit(F(376) / .375, 1); hit(48, .45); put(drums, granCassa(.45, 1), B(48), .5);
for (const [t, d, v] of [[F(153), 1.0, .5], [F(243), .9, .5], [B(32), 1.1, .6], [F(376), 1.2, .9]]) put(drums, cymSwell(d, 1), t - d, v * .8);

// ---- plucked: koto (space) and shamisen (chase)
const K = (b, s, v = .7, d = 2.4, o = {}) => ({ t: B(b), n: nn(s), v, dur: d, ...o });
const koto = [K(0, 'D4', .7), K(1.5, 'A4', .55), K(2, 'Bb4', .7, 2.4, { yuri: 14 }), K(3.5, 'E4', .5), K(4, 'F4', .7), K(5, 'D5', .6), K(5.5, 'A4', .5), K(6, 'E5', .8, 2.4, { yuri: 18 }),
  ...['A3', 'D4', 'E4', 'F4', 'A4', 'Bb4', 'D5', 'E5'].map((s, i) => K(8.7 + i * .25, s, .4 + .05 * i, .8)), K(17.75, 'Bb4', .5), K(18.25, 'A4', .5), K(18.75, 'F4', .5), K(19.25, 'E4', .55, 2, { yuri: 14 }),
  K(38, 'A4', .55), K(38.75, 'Bb4', .55), K(39.5, 'E5', .6, 1.4, { yuri: 20 }),
  ...['D4', 'A4', 'D5', 'E5', 'F#5', 'A5', 'F#5', 'E5', 'D5', 'A4', 'B4', 'D5', 'E5', 'F#5', 'A5', 'B5'].map((s, i) => K(43 + i * .25, s, .42 + (i % 4 ? 0 : .15), 1.8)), K(47, 'A5', .5), K(47.5, 'F#5', .5), K(48, 'D4', .7, 3), K(48.02, 'A4', .6, 3), K(48.75, 'E5', .55), K(49.25, 'F#5', .6), K(50, 'A5', .65, 3), K(50.75, 'D5', .6, 3), K(50.8, 'D4', .6, 3)];
add(pl, kotoDI(koto, 'duel', { n }), 1);
const sh = [], riff = ['D4', 'D4', 'A4', 'D4', 'Bb4', 'A4', 'E4', 'F4'], riff2 = ['D4', 'F4', 'E4', 'A4', 'D4', 'Bb4', 'A4', 'E4', 'D5', 'D4', 'Bb4', 'A4', 'F4', 'E4', 'D4', 'E4'];
for (let i = 0; i < 20; i++) sh.push({ t: B(11 + i * .25), n: nn(riff[i % 8]) - (i % 4 === 3 ? 12 : 0), v: i % 4 ? .6 : .9, dur: .3, tight: 1 });
for (let i = 0; i < 22; i++) sh.push({ t: B(21.25 + i * .25), n: nn(riff2[i % 16]), v: i % 4 ? .65 : .95, dur: .3, tight: 1 });
for (let i = 0; i < 7; i++) sh.push({ t: B(30 + i * .25), n: nn(['D5', 'Bb4', 'A4', 'F4', 'E4', 'D4', 'A3'][i]), v: .7, dur: .3, tight: 1 });
add(pl, shamiDI(sh, 'duel', { n }), .8);
const pluck = st(n); pan(pluck, pl, -.12); const pz = pizzDI([...[8.7, 9.2, 9.7, 10.2].map((b, i) => ({ t: B(b), n: nn(['D4', 'E4', 'F4', 'A4'][i]), v: .6 }))], 'duel', { n }); addS(pluck, pz, .7);

// ---- strings
const lo = [], hi = []; const ost = (o, a, b, set, v0, v1, step = .25) => { let i = 0; for (let q = a; q < b - .01; q += step, i++) o.push({ t: B(q), dur: B(step) * .8, n: nn(set[i % set.length]), v: (v0 + (v1 - v0) * (q - a) / (b - a)) * (i % 4 ? .8 : 1), art: 'spic' }); };
lo.push({ t: 0, dur: B(7), n: nn('D2'), v: .3, art: 'sus', sw: [-14, -3, -8] }, { t: 0, dur: B(7), n: nn('A2'), v: .22, art: 'sus', sw: [-16, -4, -9] });
ost(lo, 11, 16, ['D2', 'D2', 'D3', 'D2', 'Bb2', 'D2', 'A2', 'F2'], .7, .9); ost(hi, 12, 16, ['D4', 'A4', 'D5', 'A4', 'E5', 'A4', 'F5', 'E5'], .45, .9);
ost(lo, 21.25, 27, ['D2', 'D3', 'D2', 'A2', 'Bb2', 'D2', 'C3', 'A2'], .8, 1); ost(hi, 21.5, 27, ['D5', 'A4', 'F5', 'A4', 'G5', 'A4', 'E5', 'F5'], .6, 1);
const chord = (b, d, L, H, v, art = 'sus') => { L.forEach(s => lo.push({ t: B(b), dur: B(d), n: nn(s), v, art })); H.forEach(s => hi.push({ t: B(b), dur: B(d), n: nn(s), v: v * .9, art })); };
chord(28.44, .5, ['D2', 'D3'], ['D5', 'A5'], .95, 'mar'); chord(29.22, .4, ['Bb2'], ['F5', 'Bb4'], .8, 'mar'); chord(29.67, .5, ['A2', 'E3'], ['E5', 'C#5'], 1, 'mar');
chord(32, 2, ['D2', 'A2'], ['F4', 'D5'], .8); chord(34, 2, ['A#1', 'F2'], ['F4', 'D5', 'Bb4'], .85); chord(36, 1.9, ['G1', 'D2'], ['G4', 'Bb4', 'E5'], .95);
hi.push({ t: B(38), dur: B(2), n: nn('A5'), v: .18, art: 'sul' }); chord(40, 1.75, ['A1', 'E2'], ['A4', 'E5', 'G5'], .9, 'trem');
chord(42.67, 2.7, ['D2', 'A2', 'D3'], ['A4', 'D5', 'F#5'], .75); chord(45.33, 2.67, ['G2', 'D3'], ['B4', 'D5', 'G5'], .65); chord(48, 4.2, ['D2', 'A2'], ['A4', 'D5', 'F#5'], .5);
const str = section(lo, { seed: 'lo', n, players: 6, body: 'cello', width: .4, center: .2 }); level(str, -20); const hs = section(hi, { seed: 'hi', n, players: 9, body: 'violin', width: .7, center: -.15 }); level(hs, -21); addS(str, hs);

// ---- voices, sub, colour
const ch = []; const vox = (b, d, a, v) => a.forEach(s => ch.push({ t: B(b), dur: B(d), n: nn(s), v })); vox(32, 1.95, ['D3', 'A3', 'D4'], .7); vox(34, 1.95, ['Bb3', 'F3', 'D4'], .8); vox(36, 1.9, ['G3', 'Bb3', 'E4'], .95); vox(40, 1.7, ['A3', 'E4', 'G4'], .9); vox(42.67, 2.6, ['D3', 'A3', 'F#4', 'D4'], .8); vox(45.33, 2.6, ['G3', 'B3', 'D4'], .6); vox(48, 3.6, ['D3', 'A3', 'F#4'], .4);
const cho = choir(ch, { seed: 'duel', n });
const bass = mk(n); add(bass, sub([[0, 7, 'D2', .3], [11, 5, 'D2', .55], [21.3, 5.6, 'D2', .6], [32, 2, 'D2', .8], [34, 2, 'A#1', .8], [36, 1.9, 'G1', .9], [40, 1.7, 'A1', .8], [42.67, 2.6, 'D2', .7], [45.33, 2.6, 'G1', .6], [48, 4, 'D2', .5]].map(([b, d, s, v]) => ({ t: B(b), dur: B(d), n: nn(s), v })), { n }));
add(bass, boom([{ t: F(153), v: .6 }, { t: F(185), v: .9 }, { t: F(243), v: .9 }, { t: F(256), v: .5 }, { t: F(267), v: .8 }, { t: B(32), v: .8, dur: 2.2 }, { t: F(366), v: .8 }, { t: F(376), v: 1.3, dur: 2.6, dec: .8 }], { n })); const low = st(n); pan(low, bass);
addS(tone, riser([{ t: B(14), dur: B(3), from: 50, to: 74, v: .5 }, { t: B(25), dur: B(2), from: 50, to: 74, v: .5 }, { t: B(38.6), dur: F(376) - B(38.6), from: 45, to: 81, v: .8 }], { n }), .6);
addS(tone, shimmer([{ t: F(154), dur: 1.0, n: 74, v: .8 }, { t: F(386), dur: 2.6, n: 74, v: 1, k: 34, set: [0, 4, 7, 12, 16, 19] }, { t: F(450), dur: .8, n: 74, v: .7, set: [0, 4, 7, 12] }], { n }), 1.6);
['D5', 'F5', 'A5', 'Bb5', 'D6', 'E6', 'F6', 'A5', 'D6', 'A6'].forEach((s, i) => { const x = crotale(.6, mtof(nn(s))); put(bells, x, F(288 + 36 + 1.8 * i), .16, (i % 2 ? .5 : -.5)); });   // the ten lanterns
const D5 = mtof(nn('D5')); put(bells, bell(D5, .55, 4), F(67), .55, 0); put(bells, bell(D5, .8, 5), F(153), 1.0); put(bells, bell(D5 / 2, .5, 4), F(153), .5); put(bells, bell(D5, .9, 3), F(243), .8); put(bells, bell(D5 / 2, .7, 3, .7), F(243), .7);
put(bells, bell(D5, .5, 1.5), F(256), .5); put(bells, bell(D5, .7, 2), F(267), .8); put(bells, bell(D5 / 4, 1, 8, .7), F(376), 1.3); put(bells, bell(D5 / 2, 1, 7), F(376), 1.1); put(bells, bell(D5, .8, 6), F(376), .8); put(bells, bell(D5 * 2, .3, 3), F(449), .22);

// ---- sound effects: [frame, name, gain dB, size, pan, take]
const E = [[0, 'sea', -13], [0, 'wind_high', -16], [20, 'gust', -15], [60, 'coat_flap', -10], [62, 'cloth_whip', -13], [79, 'page_turn', -5], [82, 'paper_strain', -8], [86, 'cloth_move', -14], [91, 'petals', -13], [101, 'cloth_whip', -5], [102, 'page_turn', -4], [105, 'gust', -4], [112, 'petals', -8], [124, 'gust', -3], [132, 'petals', -5], [146, 'coat_flap', -9], [153, 'shock_ring', -5], [156, 'petals', -6], [165, 'petals', -9], [180, 'cloth_whip', -8], [185, 'water_wash', -3], [185, 'blow', -1], [186, 'paper_rip', -4], [190, 'gust', -5], [234, 'leap', -4], [241, 'windup', -8], [243, 'shock_ring', -2], [243, 'blow', 0], [244, 'paper_rip', -1], [246, 'petals', -5], [255, 'cloth_whip', -5], [256, 'blow', 0], [261, 'cloth_whip', -7], [263, 'blow', -3], [266, 'cloth_whip', -4], [267, 'blow', 2], [267, 'shock_ring', -5], [272, 'skid', -4], [275, 'water_wash', -7], [288, 'gust', -2], [290, 'paper_strain', -3], [296, 'petals', -4], [304, 'paper_strain', -2], [310, 'gust', -4], [316, 'page_turn', -4], [321, 'paper_strain', -1], [342, 'wind_high', -12], [345, 'coat_flap', -12], [360, 'gust', 0], [362, 'paper_strain', 0], [366, 'water_wash', 0], [366, 'blow', -2], [374, 'cloth_whip', -4], [376, 'light_burst', -2], [376, 'blow', 3], [385, 'shock_ring', -4], [388, 'petals', -4], [392, 'gust', -4], [398, 'petals', -4], [406, 'page_turn', -9], [412, 'petals', -7], [424, 'sea', -13], [426, 'petals', -10], [449, 'petal_land', -4], [446, 'page_turn', -10], [450, 'page_turn', -11], [454, 'page_turn', -12]];
for (let j = 2; j < 42; j += 5) { E.push([192 + j, 'run_step', -5 + j / 14], [192 + j, 'ripple', -9]); } for (let j = 275; j < 288; j += 2) E.push([j, 'ripple', -10]);
const miss = new Set(); E.forEach(([f, name, g], i) => { let s; try { s = render(name, { seed: 40 + i }); } catch (e) { miss.add(name + ': ' + e.message); return; } const t = F(f) - (s.sync || 0), o = { L: Float32Array.from(s.l), R: Float32Array.from(s.r) }; addS(fx, o, db(g), S(Math.max(0, t))); }); if (miss.size) console.log('missing', [...miss]);

// ---- mix
for (const [k, b] of Object.entries({ drums, pluck, str, cho, low, tone, bells, fx })) { let i = 0; while (i < n && Number.isFinite(b.L[i]) && Number.isFinite(b.R[i])) i++; if (i < n) console.log('BAD', k, 'from', (i / SR).toFixed(3), 's, frame', (i / SR * 24).toFixed(1)); }
level(drums, -18); level(pluck, -19.5); level(str, -18.5); level(cho, -22); level(low, -21); level(tone, -26); level(bells, -19); level(fx, -19.5);
const send = st(n); addS(send, drums, .25); addS(send, pluck, .5); addS(send, str, .5); addS(send, cho, .9); addS(send, tone, .8); addS(send, bells, .75); addS(send, fx, .22);
const wet = hall(send, { t60: 2.6 }), m = st(n), music = st(n); for (const b of [drums, pluck, str, cho, low, tone]) addS(music, b);
const DUCK = [[F(153), .45, .7, .25], [F(243), .2, .3, .4], [F(377.5), F(5.5), .10, .02]];                 // the bell takes the air out of everything else
const duck = t => { let g = 1; for (const [a, d, r, k] of DUCK) if (t >= a && t < a + d + r) g = Math.min(g, t < a + d ? k : k + (1 - k) * (t - a - d) / r); return g; };
for (let i = 0; i < n; i++) { const g = duck(i / SR); music.L[i] *= g; music.R[i] *= g; const h = Math.max(g, .5); wet.L[i] *= h; wet.R[i] *= h; const e = i / SR > F(377.5) && i / SR < F(383.5) ? .12 : 1; fx.L[i] *= e; fx.R[i] *= e; }
addS(m, music); addS(m, bells); addS(m, fx); addS(m, wet, .8); filtS(m, bqc.hp(28, .7), bqc.hs(5200, 6.5), bqc.pk(420, -1.5, .8)); comp(m, { thr: -16, ratio: 2.2, att: .015, rel: .16, makeup: 1 }); 
const ARC = [[0, -5], [50, -4], [67, -2.5], [96, -2.5], [102, 0], [150, 0], [153, 1], [172, -4], [184, -2], [185, 1], [270, 0], [288, 1.5], [340, 1.5], [342, -6], [359, -6], [362, 1], [376, 3], [383, 0], [384, 1.5], [420, 0], [440, -2.5], [480, -3]];      // the shape of the whole film, dB by frame
{ let k = 0; for (let i = 0; i < n; i++) { const f = i / SR * 24; while (k < ARC.length - 2 && f >= ARC[k + 1][0]) k++; const [a, x] = ARC[k], [b, y] = ARC[k + 1], g = db(x + (y - x) * Math.min(1, (f - a) / (b - a))); m.L[i] *= g; m.R[i] *= g; } }
level(m, -13.6); limiter(m, { ceil: -1.4 });
for (const x of [m.L, m.R]) { const a = S(SECS - .75); for (let i = a; i < n; i++) x[i] *= .5 + .5 * Math.cos(Math.PI * (i - a) / (n - a)); for (let i = 0; i < 480; i++) x[i] *= i / 480; }
writeWav24(path.join(ROOT, 'out/duel.wav'), m); console.log('LUFS', lufs(m).toFixed(2), 'true peak', (20 * Math.log10(truePeak(m))).toFixed(2), 'dBTP', (n / SR).toFixed(2) + ' s');
for (let b = 0; b < SECS / 1.5; b++) { const a = S(b * 1.5), z = Math.min(n, a + S(1.5)); let q = 0, p = 0; for (let i = a; i < z; i++) { q += m.L[i] ** 2 + m.R[i] ** 2; p = Math.max(p, Math.abs(m.L[i])); } console.log('bar', b, 'rms', (10 * Math.log10(q / 2 / (z - a) + 1e-12)).toFixed(1), 'peak', p.toFixed(2)); }
