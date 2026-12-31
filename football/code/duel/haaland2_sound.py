"""The sound of duel/haaland2.py: voice, effects on the moves, a small original tune and the crowd, all laid on a circle so that the end runs into the start.
  SFX=folder VOICE=voice.wav python -m duel.haaland2_sound            -> out/haaland2/sound.wav (48 kHz, -14 LUFS)"""
import sys, os, re, subprocess
if 'tall' not in sys.argv: sys.argv.append('tall')
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, resample_poly
from duel import haaland2 as F
SR = 48000; L = int(round(F.N / 24. * SR)); T = np.arange(L) / SR; rng = np.random.default_rng(3); PI = np.pi
bp = lambda x, lo, hi, n=2: sosfilt(butter(n, [lo, hi], 'band', fs=SR, output='sos'), x); lp = lambda x, f, n=2: sosfilt(butter(n, f, 'low', fs=SR, output='sos'), x); hp = lambda x, f, n=2: sosfilt(butter(n, f, 'high', fs=SR, output='sos'), x)


def put(m, t, x, g=1., pan=0.):
    """adds a sound to a stereo circle at second t; tails run round to the start"""
    i = (int(round(t * SR)) + np.arange(len(x))) % L; a = (pan + 1) * PI / 4; np.add.at(m[:, 0], i, x * g * np.cos(a) * 1.414); np.add.at(m[:, 1], i, x * g * np.sin(a) * 1.414)


def rd(n, most=None):
    x, r = sf.read(os.path.join(os.environ['SFX'], n + '.wav'), dtype='float64'); x = x.mean(1) if x.ndim > 1 else x; x = resample_poly(x, SR, r) if r != SR else x
    if most: x = x[:int(most * SR)].copy(); k = min(len(x), int(.08 * SR)); x[-k:] *= np.linspace(1, 0, k)
    return x


def engine():
    """a small car that comes closer, with two pips of its horn"""
    a, b = F.CAR / 24., F.HIT / 24.; n = int((b - a) * SR); u = np.linspace(0, 1, n); ph = 2 * PI * np.cumsum(62 + 70 * u ** 1.4 + 3 * np.sin(2 * PI * 11 * u)) / SR
    x = sum(np.sin(ph * k + k) / k ** .8 for k in (1, 2, 3, 4, 6)) * (1 + .3 * np.sin(ph * .5)); x = np.tanh(x * .9) + .25 * bp(rng.standard_normal(n), 300, 1400); return x * (.10 + .90 * u ** 2.2) * np.minimum(1, (1 - u) * 60)


def horn(d): t = np.arange(int(d * SR)) / SR; x = sum(np.sign(np.sin(2 * PI * f * t)) for f in (415., 523.)); return lp(x, 2600) * np.minimum(1, np.minimum(t, d - t) * 120) * .5


def cues():
    s = lambda f: f / 24.; o = [(s(6) if F.NAME_ > 12 else 0., 'pop', .30, 0.), (s(F.NAME_ - 5), 'whoosh_up', .20, .2), (s(F.NAME_), 'hit_soft', .18, .2), (s(F.NAME_ + 4), 'pop2', .18, .3), (s(F.GO - 1), 'whoosh', .30, .1), (s(F.GO + 3), 'swish', .18, .1),
        (s(F.GO + 12), 'pop', .22, 0.), (s(F.R_(F.said('22')) - 3), 'swish', .24, 0.), (s(F.R_(F.said('22'))), 'tink', .15, 0.), (s(F.WAY - 4), 'whoosh_down', .20, -.2), (s(F.WAY + 12), 'pop', .24, .3), (s(F.FLAT_), 'stamp', .42, -.1), (s(F.FLAT_ + 6), 'pop2', .24, -.3),
        (s(F.FLAT_ + 12), 'heartbeat', .55, 0.), (s(F.CAR), 'poof', .30, .3), (s(F.CAR - 12), 'whoosh', .22, .3), (s(F.HIT), 'impact', .85, 0.), (s(F.HIT), 'boing', .30, 0.), (s(F.HIT + 1), 'fall', .22, 0.), (s(F.CUT - 3), 'whip', .40, 0.),
        (s(F.CUT + 8), 'pop', .24, -.3), (s(F.TRIP), 'kick', .55, -.1), (s(F.TRIP + 1), 'swish', .22, .1), (s(F.TRIP + 10), 'thud', .24, .3), (s(F.TRIP + 7), 'whistle', .11, .1), (s(F.YC), 'pop2', .30, .2), (s(F.YC - 4), 'paper', .30, -.1), (s(F.KN - 9), 'whoosh', .13, 0.),
        (s(F.KN + 2), 'hit_soft', .22, -.1), (s(F.OP), 'ping', .16, .3), (s(F.SO - 5), 'whip', .42, 0.), (s(F.SO + 4), 'whoosh', .16, 0.)]
    for i in range(9): o.append((s(F.GO + 13) + i / 9. * (F.R_(F.said('36')) + 2 - F.GO - 13) / 24., 'tick', .16 + .02 * i, 0.))          # the needle climbs
    last = None
    for f in range(F.GO + 6, F.HIT):                                                            # his steps: two to a stride
        k = int(np.floor((F.hx(f) - F.X0) / F.STRIDE * 2)); near = 1. if f < F.WAY else .45
        if last is not None and k != last and f < F.CAR: o.append((s(f), 'step', .34 * near, .1 * (-1) ** k))
        last = k
    last = None
    for f in range(F.CUT + 4, F.TRIP):
        k = int(np.floor(F.hx2(f) / F.STRIDE * 2))
        if last is not None and k != last: o += [(s(f), 'step', .30, .3), (s(f) + .11, 'step', .22, -.3)]
        last = k
    return o


def tune():
    """eight bars that fill the film exactly: a sneaking bass, short plucks, light drums; the second half is darker; it holds its breath at the hit"""
    m = np.zeros((L, 2)); bar = L / SR / 8.; q = bar / 4.; hz = lambda n: 440. * 2 ** ((n - 69) / 12.)
    def pluck(n, d, bright=2400): t = np.arange(int(d * SR)) / SR; f = hz(n); x = sum(np.sin(2 * PI * f * k * t + k) * np.exp(-t * (5 + 3.5 * k)) / k for k in range(1, 7)); return lp(x, bright) * np.minimum(1, t * 400) * np.minimum(1, (d - t) * 60)
    def bass(n, d): t = np.arange(int(d * SR)) / SR; f = hz(n); return np.tanh(1.4 * (np.sin(2 * PI * f * t) + .45 * np.sin(4 * PI * f * t) + .18 * np.sin(6 * PI * f * t))) * np.minimum(1, t * 200) * np.exp(-t * 3.2) * np.minimum(1, (d - t) * 60)
    def kick(): t = np.arange(int(.28 * SR)) / SR; return np.sin(2 * PI * (46 * t + 62 / 28. * (1 - np.exp(-28 * t)))) * np.exp(-t * 13)
    def hat(d=.05): t = np.arange(int(d * SR)) / SR; return hp(rng.standard_normal(len(t)), 7000) * np.exp(-t * 80)
    def clap(): t = np.arange(int(.16 * SR)) / SR; return bp(rng.standard_normal(len(t)), 900, 3200) * np.exp(-t * 26)
    roots = [45, 45, 41, 43, 45, 41, 38, 40]; third = [3, 3, 4, 4, 3, 4, 3, 4]; stop = (F.HIT / 24., F.CUT / 24. + .25)
    for b in range(8):
        r = roots[b]; ch = [r + 24, r + 24 + third[b], r + 31]; dark = b * bar >= F.CUT / 24. - .3
        for i, (at, n) in enumerate(((0, r), (1.5, r), (2, r + 7), (3, r + 12), (3.5, r + 7))): put(m, b * bar + at * q, bass(n, q * .9), .30, 0)
        for i in range(8): n = ch[(0, 2, 1, 2, 0, 1, 2, 1)[i]] + (12 if i in (3, 7) and not dark else 0); put(m, b * bar + i * q / 2, pluck(n, .5, 1500 if dark else 2600), .105 if i % 2 == 0 else .075, (-.45, .45)[i % 2])
        for i in range(4): put(m, b * bar + i * q, kick(), .52 if i % 2 == 0 else .30)
        for i in (1, 3): put(m, b * bar + i * q, clap(), .16, .1)
        for i in range(8): put(m, b * bar + (i + .5) * q / 2 if False else b * bar + i * q / 2, hat(), .085 if i % 2 else .045, .25)
    e = np.interp(T, [0, stop[0] - .02, stop[0] + .03, stop[1], stop[1] + .15, L / SR], [1, 1, .0, .0, 1, 1]); return m * e[:, None]


def crowd():
    x = rd('crowd_murmur'); o = np.zeros(L); lap = SR; e = np.minimum(1, np.minimum(np.arange(len(x)), len(x) - 1 - np.arange(len(x))) / lap); n = max(1, round(L / (len(x) - lap))); st = L / n
    for i in range(n): np.add.at(o, (int(i * st) + np.arange(len(x))) % L, x * e)
    k = np.interp(T, [0, F.GO / 24., F.GO / 24. + 1, F.HIT / 24. - .1, F.HIT / 24. + .3, F.CUT / 24. + 1, F.TRIP / 24., F.TRIP / 24. + .5, F.YC / 24., L / SR], [.8, .9, 1.3, 1.5, .6, 1.2, 1.3, 1.7, .9, .8]); return np.stack([o * k, np.roll(o, SR // 3) * k], 1)


def loud(p): e = subprocess.run([F.FF, '-hide_banner', '-nostats', '-i', p, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr; e = e[e.rindex('Summary'):]; return float(re.search(r'I:\s+(-?[\d.]+) LUFS', e)[1]), float(re.search(r'Peak:\s+(-?[\d.]+) dBFS', e)[1])


def main():
    d = F.DIR + '/'; v, r = sf.read(os.environ['VOICE'], dtype='float64'); assert r == SR; v = hp(v, 75); v = v[:L]; v = np.r_[v, np.zeros(L - len(v))]
    lev = np.sqrt(np.maximum(1e-9, np.convolve(np.r_[v, v, v] ** 2, np.ones(SR // 20) / (SR // 20), 'same'))); c = np.minimum(1.6, (.11 / np.maximum(lev, .02)) ** .35)[L:2 * L]; v = v * c          # evens the voice out a little
    fx = np.zeros((L, 2)); [put(fx, t, rd(n, 1.3 if n in ('impact', 'hit_soft') else None), g, p) for t, n, g, p in cues()]
    eng = engine(); put(fx, F.CAR / 24., eng / np.abs(eng).max(), .11, .25); [put(fx, F.HIT / 24. - a, horn(b), .07, .25) for a, b in ((1.02, .10), (.86, .16))]
    talk = np.convolve(np.r_[v, v, v] ** 2, np.ones(SR // 8) / (SR // 8), 'same')[L:2 * L] ** .5; duck = 1 / (1 + (talk / .045) ** 1.5 * .9); duck = np.maximum(.42, duck); mu, cr = tune(), crowd()
    st = dict(voice=np.stack([v, v], 1) * 1.15, fx=fx * (.62 + .38 * duck)[:, None], music=mu * .34 * duck[:, None], crowd=cr * .035 * (.5 + .5 * duck)[:, None]); m = sum(st.values())
    for _ in range(4):                                                                          # three rounds through the limiter, keep the middle one: no edge at the seam
        sf.write(d + '_3.wav', np.r_[m, m, m], SR, subtype='FLOAT'); subprocess.run([F.FF, '-y', '-v', 'error', '-i', d + '_3.wav', '-af', f'aresample={SR * 4},alimiter=limit=.80:attack=2:release=60:level=0:latency=1,aresample={SR}', '-c:a', 'pcm_f32le', d + '_4.wav'], check=True)
        y = sf.read(d + '_4.wav')[0][L:2 * L]; sf.write(d + 'sound.wav', y, SR, subtype='PCM_24'); i, p = loud(d + 'sound.wav'); print(f'{i} LUFS, peak {p} dB')
        if abs(i + 14) < .15: break
        m = m * 10 ** ((-14 - i) / 20)
    db = lambda x: 10 * np.log10((x ** 2).mean() + 1e-12); print('loop seam', np.abs(y[0] - y[-1]).max(), 'step inside the film', np.abs(np.diff(y, axis=0)).max())
    out = []
    for a, b, w, _k in F.WORDS: i, j = int(a * SR), max(int(b * SR), int(a * SR) + 2400); band = lambda x: bp(x[i:j].mean(1), 200, 4000); out.append((db(band(st['voice'])) - db(band(st['fx']) + band(st['music']) + band(st['crowd'])), w + f' {a:.1f}s [fx %.0f mus %.0f crowd %.0f]' % tuple(db(band(st['voice'])) - db(band(st[q])) for q in ('fx', 'music', 'crowd'))))
    print('voice over the rest, weakest words:', *[f'{q:5.1f} dB {w}' for q, w in sorted(out)[:10]], sep='\n  '); [os.remove(d + q) for q in ('_3.wav', '_4.wav')]
    subprocess.run([F.FF, '-y', '-v', 'error', '-i', d + 'picture.mkv', '-i', d + 'sound.wav', '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', d + 'film.mp4'], check=True) if 'mux' in sys.argv else None


if __name__ == '__main__': main()
