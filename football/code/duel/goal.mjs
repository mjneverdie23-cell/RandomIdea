// GOAL: original music, crowd and pitch sounds.  276 frames, 24 fps, 160 BPM (9 frames a beat).   node duel/goal.mjs [plain]
//   plain: no taiko and no shamisen, and every football sound is also written on its own to out/sounds/
import { SR, st, mk, addS, pan, gainS, filtS, bqc, mtof, rng, hall, comp, limiter, lufs, writeWav24, db } from '../audio/inst_core.mjs';
import { section } from '../audio/inst_bow.mjs';
import { taiko, granCassa, cymSwell, clap, layer } from '../audio/inst_drums.mjs';
import { shamiDI } from '../audio/inst_pluck.mjs';
import { sub, boom, riser } from '../audio/inst_synth.mjs';
import { render } from '../audio/sfx_lib.mjs';
import * as D from '../audio/sfx_dsp.mjs';
import { fileURLToPath } from 'url'; import path from 'path'; import fs from 'fs';
const PLAIN = process.argv[2] === 'plain';
const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..'), SECS = 11.5, n = SECS * SR, F = f => f / 24, B = b => b * .375, S = t => Math.round(t * SR);
const put = (o, x, t, g = 1, p = 0) => x.L ? addS(o, x, g, S(t)) : pan(o, x, p, g, S(t)), level = (b, L) => gainS(b, db(L - lufs(b)));
const drums = st(n), mel = st(n), fx = st(n), low = st(n), crowd = st(n);
const hit = (b, v, k = 'oo', p = 0) => PLAIN || put(drums, taiko(layer(v), Math.round(b * 7) % 5, k), B(b), v, p);
// drive to the shot (contact = frame 116), hush while the ball flies, then the net (frame 146) and the landing (frame 216)
for (let b = 0; b < 12; b += .5) { const s = b % 1 === 0; hit(b, s ? .8 : .6, s ? 'oo' : 'hira', s ? 0 : -.3); hit(b + .25, .45, 'naga', .35); for (const q of [0, .25]) hit(b + q, .45, 'shime', .4); }
for (let b = 16.5; b < 23.5; b += .5) { const s = b % 1 !== 0; hit(b, s ? .8 : .45, s ? 'oo' : 'naga', s ? 0 : .3); put(drums, clap(.8, b * 2 % 4), B(b + .5), .35); }
for (let b = 25; b < 30; b += 1) { hit(b, .8); hit(b + .75, .6, 'hira', -.2); put(drums, clap(.8, b % 4), B(b + .5), .4); }
for (const [f, v] of [[116, 1], [146, 1], [216, 1]]) { put(drums, granCassa(1, 2), F(f), 1.2 * v); hit(f / 9, 1); } put(drums, cymSwell(1.2, 1), F(116) - 1.2, .5); put(drums, cymSwell(.8, 2), F(146) - .8, .6); put(drums, cymSwell(.8, 1), F(216) - .8, .6);
const riff = [62, 62, 69, 62, 67, 65, 62, 72, 62, 65, 67, 69, 72, 69, 67, 65], sh = []; for (let i = 0; i < 48; i++) sh.push({ t: B(i * .25), n: riff[i % 16], v: i % 4 ? .6 : .9, dur: .3, tight: 1 });
[[16.5, 74], [17, 74], [17.5, 77], [18.5, 79], [19, 77], [19.5, 74], [20.5, 72], [21, 74], [21.5, 79], [22.5, 81]].forEach(([b, m]) => sh.push({ t: B(b), n: m, v: .85, dur: .5, tight: 1 })); PLAIN || pan(mel, shamiDI(sh, 'goal', { n }), -.1, .9);
const lo = [], hi = []; for (let b = 0; b < 12; b += .25) lo.push({ t: B(b), dur: .08, n: [38, 38, 50, 38, 41, 38, 43, 45][(b * 4) % 8], v: .8, art: 'spic' }); for (let b = 6; b < 12; b += .25) hi.push({ t: B(b), dur: .08, n: [74, 69, 77, 69, 79, 69, 77, 76][(b * 4) % 8], v: .5 + b / 26, art: 'spic' });
const ch = (b, d, L, H) => { L.forEach(m => lo.push({ t: B(b), dur: B(d), n: m, v: .85, art: 'sus' })); H.forEach(m => hi.push({ t: B(b), dur: B(d), n: m, v: .8, art: 'sus' })); }; hi.push({ t: F(118), dur: 1.1, n: 81, v: .35, art: 'trem' });
ch(16.3, 2.1, [38, 45], [69, 74, 78]); ch(18.4, 2, [43, 50], [71, 74, 79]); ch(20.4, 2.6, [45, 52], [69, 73, 76]); ch(24, 3, [38, 45, 50], [74, 78, 81]); ch(27, 1.8, [43, 50], [74, 79, 83]); ch(28.8, 1.9, [38, 45], [74, 78, 81]);
const str = section(lo, { seed: 'gl', n, players: 6, body: 'cello', width: .4, center: .2 }); level(str, -20); const hs = section(hi, { seed: 'gh', n, players: 8, body: 'violin', width: .7, center: -.15 }); level(hs, -21); addS(str, hs);
pan(low, sub([[0, 12, 38], [16.3, 2.1, 38], [18.4, 2, 43 - 12], [20.4, 2.6, 33], [24, 3, 38], [27, 1.8, 31], [28.8, 1.8, 38]].map(([b, d, m]) => ({ t: B(b), dur: B(d), n: m, v: .6 })), { n })); pan(low, boom([{ t: F(116), v: 1 }, { t: F(146), v: .9 }, { t: F(216), v: 1.3, dur: 2.2, dec: .7 }], { n })); addS(mel, riser([{ t: F(78), dur: F(37), from: 50, to: 74, v: .5 }], { n }), .5);
// ---- the crowd: a bed of many voices whose level follows the play, a gasp at the shot, the roar, and everybody shouting on the landing
const E = [[0, .22], [44, .30], [50, .42], [70, .34], [105, .5], [116, .55], [120, .22], [142, .18], [147, 1], [175, .85], [205, .55], [214, .5], [219, 1], [262, .8], [276, .6]], ev = t => { const f = t * 24; let k = 0; while (k < E.length - 2 && f >= E[k + 1][0]) k++; const [a, x] = E[k], [b, y] = E[k + 1]; return x + (y - x) * Math.min(1, Math.max(0, (f - a) / (b - a))); };
for (const c of [0, 1]) { const R = D.rng(31 + c), o = c ? crowd.R : crowd.L; for (const [f, q, g] of [[480, 1.1, 1], [820, 1.6, .8], [1250, 1.8, .5], [2600, 1.4, .22]]) { const x = D.svf(D.pink(R, n), t => f * (1 + .22 * ev(t)), q, 'bp'), w = D.wander(R, n, 5); for (let i = 0; i < n; i++) o[i] += x[i] * g * ev(i / SR) * (1 + .25 * (w[i] || 0)) * 3; } }
function voices(t0, dur, cnt, f0, F1, F2, g, seed) { const R = D.rng(seed); for (let v = 0; v < cnt; v++) { const p = f0 * Math.pow(2, (R() - .5) * 1.1), d = R() * .10, L = dur * (.8 + .35 * R()), x = D.glottis(R, L, t => p * (1 + .10 * Math.sin(Math.min(1, t / L) * Math.PI)) * (1 + .012 * Math.sin(t * 34 + v)), { breath: .25, jit: .02, tilt: 3600 }); const a = Float64Array.from(x), b = Float64Array.from(x); D.svf(a, F1, 5, 'bp'); D.svf(b, F2, 7, 'bp'); const y = new Float32Array(x.length); for (let i = 0; i < y.length; i++) { const t = i / SR; y[i] = (a[i] + b[i] * .8) * Math.min(1, t / .05) * Math.min(1, (L - t) / .18); } pan(crowd, y, R() * 1.8 - .9, g * (.6 + .6 * R()), S(t0 + d)); } }
voices(F(146), 1.5, 26, 210, t => 640, t => 1080, .5, 5);                                                                     // "goool"-like open roar
{ const R = D.rng(77), x = D.hp(D.noise(R, S(.20)), 3800); for (let i = 0; i < x.length; i++) x[i] *= Math.sin(Math.PI * i / x.length) * .5; pan(crowd, Float32Array.from(x), 0, .9, S(F(216) - .10)); }
voices(F(217), 2.0, 34, 200, t => t < .14 ? 330 : 360, t => 2300 - 1500 * Math.min(1, Math.max(0, (t - .08) / .22)), .8, 9);         // siii - uuuu
// ---- pitch sounds
const X = [[24, 'gust', -8], [40, 'cloth_whip', -5], [43, 'skid', -2], [46, 'gust', -4], [76, 'gust', -8], [111, 'windup', -8], [115, 'cloth_whip', -2], [116, 'blow', 4], [117, 'gust', -2], [134, 'cloth_whip', -4], [143, 'gust', -4], [146, 'rope_creak', -2], [146, 'cloth_whip', 2], [152, 'blow', -8], [196, 'leap', -4], [202, 'cloth_whip', -5], [216, 'blow', 3], [216, 'shock_ring', -4], [222, 'petals', -8]];
for (let f = 2; f < 108; f += 6.1) X.push([f, 'run_step', -6]); for (let f = 4; f < 106; f += 10) X.push([f, 'fist_shake', -14]); for (let f = 164; f < 194; f += 5.7) X.push([f, 'run_step', -6]);
X.forEach(([f, name, g], i) => { try { const s = render(name, { seed: 90 + i }); addS(fx, { L: Float32Array.from(s.l), R: Float32Array.from(s.r) }, db(g), S(Math.max(0, F(f) - (s.sync || 0)))); } catch (e) { console.log('missing', name, e.message); } });
for (const [k, b] of Object.entries({ drums, mel, str, low, fx, crowd })) if (b.L.some(v => !Number.isFinite(v)) || b.R.some(v => !Number.isFinite(v))) console.log('BAD', k);
if (PLAIN) {                                                                                     // single sounds, faded at both ends, peak -1.5 dBFS
  const dir = path.join(ROOT, 'out/sounds'); fs.mkdirSync(dir, { recursive: true });
  const save = (name, b, a, z, fin = .004, fout = .05) => { const N = Math.min(S(z), b.L.length) - S(a), o = st(N); let pk = 1e-9; for (const c of ['L', 'R']) for (let i = 0; i < N; i++) { const g = Math.min(1, i / (fin * SR), (N - 1 - i) / (fout * SR)); o[c][i] = b[c][S(a) + i] * g; pk = Math.max(pk, Math.abs(o[c][i])); } gainS(o, db(-1.5) / pk); writeWav24(path.join(dir, name + '.wav'), o); console.log(name, (N / SR).toFixed(2) + 's'); };
  const one = (file, parts) => { const o = st(S(4)); let end = 0; parts.forEach(([name, at, g], i) => { const s = render(name, { seed: 90 + i }); addS(o, { L: Float32Array.from(s.l), R: Float32Array.from(s.r) }, db(g), S(at)); end = Math.max(end, at + s.l.length / SR); }); save(file, o, 0, Math.min(4, end)); };
  save('crowd_murmur', crowd, 0, F(100), .4, .4); save('crowd_goal_roar', crowd, F(145), F(205), .03, .7); save('crowd_siuuu', crowd, F(213), SECS, .03, .6);
  one('kick', [['blow', 0, 0]]); one('kick_windup', [['windup', 0, 0]]); one('ball_flying', [['gust', 0, 0]]); one('ball_in_net', [['rope_creak', 0, -4], ['cloth_whip', 0, 2]]); one('jump', [['leap', 0, 0]]); one('grass_skid', [['skid', 0, 0]]); one('running', [0, 1, 2, 3, 4, 5].map(i => ['run_step', i * .254, 0]));
}
level(drums, -18); if (!PLAIN) level(mel, -21); level(str, -19.5); level(low, -21); level(fx, -18.5); level(crowd, -17.5);
const m = st(n), send = st(n); for (const [b, g] of [[drums, .2], [mel, .4], [str, .4], [fx, .2], [crowd, .35]]) addS(send, b, g); for (const b of [drums, mel, str, low]) addS(m, b);
for (let i = 0; i < n; i++) { const f = i / SR * 24, g = f > 118 && f < 144 ? .45 : 1; m.L[i] *= g; m.R[i] *= g; } addS(m, fx); addS(m, crowd); addS(m, hall(send, { t60: 2.2 }), .8);
filtS(m, bqc.hp(28, .7), bqc.hs(5200, 4)); comp(m, { thr: -16, ratio: 2.2, att: .015, rel: .16, makeup: 1 }); level(m, -13.8); limiter(m, { ceil: -1.4 });
for (const x of [m.L, m.R]) { const a = S(SECS - .5); for (let i = a; i < n; i++) x[i] *= .5 + .5 * Math.cos(Math.PI * (i - a) / (n - a)); for (let i = 0; i < 480; i++) x[i] *= i / 480; }
writeWav24(path.join(ROOT, PLAIN ? 'out/goal_plain.wav' : 'out/goal.wav'), m); console.log('LUFS', lufs(m).toFixed(2));
