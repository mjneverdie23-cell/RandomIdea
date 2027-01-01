"""LOOPER SOUND: instruments and small home-made noises for the looping Shorts; the mixing is done by haaland2_sound (voice first, everything on a circle).   A film's sound file calls setup(F) and then mix(cues, tune, air)."""
import sys
if 'tall' not in sys.argv: sys.argv.append('tall')
import numpy as np
hs = None
def setup(F):
    """the mixer measures the film when it is loaded: give it this film first"""
    global hs, SR, L, T
    from duel import haaland2_sound as h; hs = h; hs.F = F; hs.L = int(round(F.N / 24. * hs.SR)); hs.T = np.arange(hs.L) / hs.SR; SR, L, T = hs.SR, hs.L, hs.T; F.CAR, F.HIT = 0, 24; return hs


PI = np.pi; hz = lambda n: 440. * 2 ** ((n - 69) / 12.); rng = np.random.default_rng(11); ax = lambda d: np.arange(int(d * SR)) / SR
def pluck(n, d, bright=2400): t = ax(d); f = hz(n); x = sum(np.sin(2 * PI * f * k * t + k) * np.exp(-t * (6 + 3.5 * k)) / k for k in range(1, 7)); return hs.lp(x, bright) * np.minimum(1, t * 400) * np.minimum(1, (d - t) * 60)
def bass(n, d): t = ax(d); f = hz(n); return np.tanh(1.3 * (np.sin(2 * PI * f * t) + .4 * np.sin(4 * PI * f * t))) * np.minimum(1, t * 200) * np.exp(-t * 3.2) * np.minimum(1, (d - t) * 60)
def drum(): t = ax(.24); return np.sin(2 * PI * (48 * t + 58 / 28. * (1 - np.exp(-28 * t)))) * np.exp(-t * 15)
def brush(d=.07, lo=2500): t = ax(d); return hs.bp(rng.standard_normal(len(t)), lo, 9000) * np.exp(-t * 42)
def snap(): t = ax(.12); return (hs.bp(rng.standard_normal(len(t)), 1400, 3800) * np.exp(-t * 60) * 1.4 + np.sin(2 * PI * 1900 * t) * np.exp(-t * 70) * .5)
def bell(n, d=.9): t = ax(d); f = hz(n); return (np.sin(2 * PI * f * t) * np.exp(-t * 5) + .4 * np.sin(2 * PI * f * 3.98 * t) * np.exp(-t * 14)) * np.minimum(1, t * 600) * np.minimum(1, (d - t) * 40)
def whistle(notes, q):
    """somebody whistles a phrase: [(beat, note, beats)], one breath, sliding from note to note"""
    e = max(a + d for a, _n, d in notes); t = ax(e * q + .1); f = np.zeros(len(t)); g = np.zeros(len(t)); last = None
    for a, n, d in notes:
        i, j = int(a * q * SR), int((a + d) * q * SR); u = np.linspace(0, 1, j - i); s0 = hz(last) if last else hz(n) * .96; f[i:j] = hz(n) + (s0 - hz(n)) * np.exp(-u * (j - i) / SR * 38); g[i:j] = np.minimum(1, np.minimum(u * 14, (1 - u) * 7)); last = n
    f[f == 0] = hz(last); f = f * (1 + .006 * np.sin(2 * PI * 5.4 * t)); ph = 2 * PI * np.cumsum(f) / SR; return (np.sin(ph) + .06 * np.sin(2 * ph)) * g + hs.bp(rng.standard_normal(len(t)), 1500, 4200) * g * .05


def clunk(big=1.):
    """a heavy lever or a relay"""
    t = ax(.5); x = sum(np.sin(2 * PI * f * t + i) * np.exp(-t * (16 + 9 * i)) / (1 + .4 * i) for i, f in enumerate((74., 148., 311., 642., 1180.))); return x / np.abs(x).max() * (.6 + .4 * big) + .5 * hs.bp(rng.standard_normal(len(t)), 600, 5200) * np.exp(-t * 120)
def power_down(d=.9): t = ax(d); f = 150 * np.exp(-t * 3.2) + 26; ph = 2 * PI * np.cumsum(f) / SR; return np.tanh(1.5 * (np.sin(ph) + .5 * np.sin(2 * ph) + .3 * np.sin(3 * ph))) * np.exp(-t * 3) * np.minimum(1, t * 300)
def heart():
    t = ax(.55); b = lambda o, g: np.where(t > o, np.sin(2 * PI * 52 * (t - o)) * np.exp(-np.maximum(0, t - o) * 22) * g, 0); return b(0., 1.) + b(.17, .7)
def breath(d=.8): t = ax(d); return hs.bp(rng.standard_normal(len(t)), 500, 2400) * np.sin(PI * t / d) ** 2
def rush(d=.5, lo=300, hi=1600): t = ax(d); return hs.bp(rng.standard_normal(len(t)), lo, hi) * np.exp(-((t - d * .55) / (d * .20)) ** 2)
def net(): t = ax(.6); return hs.bp(rng.standard_normal(len(t)), 900, 6500) * (np.exp(-t * 9) * np.minimum(1, t * 90)) * (1 + .5 * np.sin(2 * PI * 31 * t))
def siuuu(d=1.55, n=34, seed=5):
    """a whole stand shouting SIUUU: a hiss, then many voices that slide from 'ee' to 'oo'"""
    r = np.random.default_rng(seed); t = ax(d + .15); x = np.zeros(len(t)); w = np.zeros(len(t))
    for i in range(n):
        a = .14 + abs(r.normal(0, .035)) * (i > 0); q = np.clip(t - a, 0, None); f0 = (150 if i % 3 else 245) * 2 ** r.normal(0, .16) * (1 + .10 * np.exp(-q * 5) - .07 * q / d + .006 * np.sin(2 * PI * (5 + r.random()) * q)); ph = 2 * PI * np.cumsum(f0) / SR; m = np.clip((q - .08) / .24, 0, 1); F2 = 2250 - 1480 * m; v = np.zeros(len(t))
        for k in range(1, 19):
            f = f0 * k
            if f.min() > 3600: break
            v += np.sin(ph * k + r.random() * 6) * (1 / (1 + ((f - 345) / 95.) ** 2) + .75 / (1 + ((f - F2) / 150.) ** 2) + .22 / (1 + ((f - 2750) / 260.) ** 2) * (1 - .6 * m))
        e = np.minimum(1, q / .05) * np.clip((a + d * r.uniform(.80, .97) - t) / .35, 0, 1) ** .8; x += v * e * (2.6 if i == 0 else r.uniform(.5, 1.1))
    h = hs.bp(r.standard_normal(len(t)), 4200, 10500) * np.clip(np.sin(PI * np.clip(t / .20, 0, 1)), 0, 1); b = hs.bp(r.standard_normal(len(t)), 300, 1200) * np.clip(np.sin(PI * np.clip((t - .12) / d, 0, 1)), 0, 1); x = x / np.abs(x).max() + .22 * h / np.abs(h).max() + .12 * b / np.abs(b).max(); return x / np.abs(x).max()


def noise(lo, hi, seed=1):
    """a steady noise whose end runs into its start"""
    r = np.random.default_rng(seed); x = hs.bp(r.standard_normal(L + SR), lo, hi); w = np.linspace(0, 1, SR); y = x[:L].copy(); y[:SR] = x[:SR] * w ** .5 + x[L:L + SR] * (1 - w) ** .5; return y / (np.abs(y).max() + 1e-9)


def mix(cues, tune, air, own=None):
    own = own or {}; read = hs.rd; hs.rd = lambda n, most=None: own[n]() if n in own else read(n, most); hs.cues, hs.tune, hs.crowd = cues, tune, air; hs.horn = lambda d: np.zeros(480); hs.engine = lambda: np.ones(SR) * 1e-9 + 0 * np.ones(SR); _put = hs.put
    def put(m, t, x, g=1., pan=0.):
        if len(x) == SR and np.ptp(x) == 0: return                                              # the mixer of the Haaland film lays a car here: none in these films
        _put(m, t, x, g, pan)
    hs.put = put; hs.main()
