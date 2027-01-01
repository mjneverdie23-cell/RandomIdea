"""The sound of duel/mbappe1.py: voice, effects on the moves, the little car, a light original tune and the noise of the street, all laid on a circle so that the end runs into the start.
  SFX=folder VOICE=voice.wav python -m duel.mbappe1_sound [mux]            -> out/mbappe1/sound.wav (48 kHz, -14 LUFS)"""
import sys, os
if 'tall' not in sys.argv: sys.argv.append('tall')
from duel import mbappe1 as F, haaland2_sound as hs
hs.F = F; hs.L = int(round(F.N / 24. * hs.SR)); hs.T = hs.np.arange(hs.L) / hs.SR
from duel.haaland2_sound import *
L, T = hs.L, hs.T; s_ = lambda f: f / 24.


def motor(a, b, rev, near):
    """the little car from picture a to b: rev = turns (Hz), near = loudness, both as [(picture, value)]"""
    n = int((b - a) / 24. * SR); f = a + np.arange(n) / SR * 24.; c = lambda q: np.interp(f, [x for x, _ in q], [y for _, y in q]); ph = 2 * PI * np.cumsum(c(rev) * (1 + .03 * np.sin(2 * PI * 9 * f / 24.))) / SR
    x = sum(np.sin(ph * k + k) / k ** .8 for k in (1, 2, 3, 4, 6)) * (1 + .3 * np.sin(ph * .5)); x = np.tanh(x * .9) + .22 * bp(rng.standard_normal(n), 300, 1400); return x / np.abs(x).max() * c(near)


def siren(d):
    """a short two-tone police horn, our own"""
    t = np.arange(int(d * SR)) / SR; f = np.where((t / .42).astype(int) % 2 == 0, 435., 580.); ph = 2 * PI * np.cumsum(f) / SR; return lp(np.tanh(1.5 * (np.sin(ph) + .4 * np.sin(2 * ph) + .25 * np.sin(3 * ph))), 2300) * np.minimum(1, np.minimum(t * 5, (d - t) * 30))


def clang(d=1.1):
    """a prison door: steel rings"""
    t = np.arange(int(d * SR)) / SR; x = sum(np.sin(2 * PI * f * t + i) * np.exp(-t * (4.5 + 1.6 * i)) for i, f in enumerate((187., 331., 522., 779., 1123., 1690., 2410.))); return x / np.abs(x).max() + .6 * bp(rng.standard_normal(len(t)), 500, 5000) * np.exp(-t * 45)


def cues():
    s = s_; o = [(s(F.FLASH), 'shutter', .50, 0.), (s(F.FLASH + 1), 'stamp', .22, 0.), (s(F.R_(F.said('foot'))) + .22, 'whoosh', .30, -.1), (s(F.YOU_ + 5), 'pop', .26, -.2), (s(F.LIM), 'stamp', .24, .3), (s(F.LIM + 3), 'pop2', .16, .3), (s(F.NAME_ - 10), 'whoosh', .24, .2),
        (s(F.NAME_ + 3), 'pop', .22, .1), (s(F.NUM + 15), 'ping', .13, 0.), (s(F.FINE - 7), 'paper', .30, .3), (s(F.FINE), 'coin', .26, .3), (s(F.MIR_ - 11), 'whoosh_up', .24, 0.), (s(F.MIR_ + 2), 'pop2', .26, 0.), (s(F.PASS - 7), 'whoosh', .34, .2), (s(F.PASS + 2), 'swish', .30, .5),
        (s(F.GONE + 5), 'pop', .22, .1), (s(F.KICK), 'kick', .85, 0.), (s(F.KICK), 'hit_soft', .26, 0.), (s(F.KICK + 2), 'whoosh', .34, 0.), (s(F.N121 + 17), 'ping', .16, 0.), (s(F.KEEP), 'pop2', .22, 0.), (s(F.GOAL - 9), 'swish', .24, .1), (s(F.GOAL), 'hit_soft', .30, -.2), (s(F.GOAL + 1), 'cheer', .20, 0.),
        (s(F.GOAL + 9), 'thud', .24, .2), (s(F.CUT - 5), 'whip', .34, 0.), (s(F.CUT + 5), 'pop', .26, 0.), (s(F.HIGH_ - 3), 'stamp', .24, 0.), (s(F.DRV_ + 2), 'whoosh_up', .24, 0.), (s(F.JAIL), 'impact', .24, 0.), (s(F.SO - 5), 'whip', .36, 0.), (s(F.R_(F.said('never'))), 'pop', .24, -.3), (s(F.TICK - 8), 'paper', .28, .3), (s(F.TICK), 'pop2', .24, .3), (s(F.N - 8), 'whoosh_down', .10, .2)]
    for i in range(8): o += [(s(F.NUM + i * 14 / 8.), 'tick', .15 + .02 * i, 0.), (s(F.N121 - 2 + i * 18 / 8.), 'tick', .15 + .02 * i, 0.)]          # the needles climb
    for i in range(4): o.append((s(F.KEEP + 1 + i * (F.GOAL - F.KEEP - 1) / 4.), 'tick', .30, 0.))      # the stopwatch
    last = None
    for f in range(F.SO + 2 - F.N, F.KICK - 3):                                                # his steps: two to a stride of 4.4 m
        k = int(np.floor(F.mx(f) / 2.2)); far = F.YOU_ - 4 < f < F.NAME_ - 6 or F.MIR_ - 8 < f < F.PASS - 8
        if last is not None and k != last and not far: o.append((s(f), 'step', .30, .1 * (-1) ** k))
        last = k
    return o


def tune():
    """sixteen bars that fill the film: walking bass, a swinging off-beat guitar, brushes; it stops for the kick and for the bars"""
    m = np.zeros((L, 2)); n_ = 16; bar = L / SR / n_; q = bar / 4.; hz = lambda n: 440. * 2 ** ((n - 69) / 12.)
    def pluck(n, d, bright=2400): t = np.arange(int(d * SR)) / SR; f = hz(n); x = sum(np.sin(2 * PI * f * k * t + k) * np.exp(-t * (6 + 3.5 * k)) / k for k in range(1, 7)); return lp(x, bright) * np.minimum(1, t * 400) * np.minimum(1, (d - t) * 60)
    def reed(n, d): t = np.arange(int(d * SR)) / SR; f = hz(n) * (1 + .003 * np.sin(2 * PI * 5.5 * t)); ph = 2 * PI * np.cumsum(f) / SR; x = sum(np.sin(ph * k) / k for k in (1, 2, 3, 4, 5)) + sum(np.sin(ph * k * 1.006) / k for k in (1, 2, 3)); return lp(x, 2200) * np.minimum(1, t * 30) * np.minimum(1, (d - t) * 18) * .5
    def bass(n, d): t = np.arange(int(d * SR)) / SR; f = hz(n); return np.tanh(1.3 * (np.sin(2 * PI * f * t) + .4 * np.sin(4 * PI * f * t))) * np.minimum(1, t * 200) * np.exp(-t * 3.4) * np.minimum(1, (d - t) * 60)
    def kick(): t = np.arange(int(.24 * SR)) / SR; return np.sin(2 * PI * (48 * t + 58 / 28. * (1 - np.exp(-28 * t)))) * np.exp(-t * 15)
    def brush(d=.07): t = np.arange(int(d * SR)) / SR; return bp(rng.standard_normal(len(t)), 2500, 9000) * np.exp(-t * 42)
    roots = [45, 45, 50, 45, 40, 40, 45, 40, 45, 45, 50, 50, 40, 40, 45, 40]; minor = [3, 3, 3, 3, 4, 4, 3, 4, 3, 3, 3, 3, 4, 4, 3, 4]; lead = [(0, 12, 1.), (1, 15, .5), (1.5, 14, .5), (2, 12, 1.), (3, 7, .9)]
    for b in range(n_):
        r = roots[b]; ch = (r + 24, r + 24 + minor[b], r + 31); t0 = b * bar
        for i, n in enumerate((r, r + 7, r + 12, r + 7)): put(m, t0 + i * q, bass(n, q * .9), .30, 0)
        for i in range(4): [put(m, t0 + (i + .58) * q, pluck(n, .22, 2600), .060, (-.5, 0., .5)[j]) for j, n in enumerate(ch)]
        for i in range(4): put(m, t0 + i * q, kick(), .40 if i % 2 == 0 else .18); put(m, t0 + (i + .58) * q, brush(), .07, .25); i % 2 and put(m, t0 + i * q, brush(.14), .12, .1)
        if b % 4 in (0, 2): [put(m, t0 + a * q, reed((r if minor[b] == 3 else r + 1) + n + 12, d * q), .045, -.2) for a, n, d in lead]
    e = np.ones(L)
    for a, b in ((F.KICK - 7, F.KICK + 4), (F.JAIL - 1, F.SO)): e *= np.interp(T * 24, [a - 1, a, b, b + 3], [1, 0, 0, 1])
    return m * e[:, None]


def crowd():
    """Paris: a soft street noise; the crowd is only there for the goal"""
    x = lp(rng.standard_normal(L * 2), 420, 2) + .25 * bp(rng.standard_normal(L * 2), 500, 1800); k = SR; y = x[:L].copy(); w = np.linspace(0, 1, k); y[:k] = x[:k] * w ** .5 + x[L:L + k] * (1 - w) ** .5; y *= 1 / np.abs(y).max() * 1.2; g = np.interp(T * 24, [0, F.KICK, F.KICK + 10, F.GOAL, F.GOAL + 6, F.N], [1, 1, 2.6, 2.6, 1, 1]); return np.stack([y * g, np.roll(y, SR // 3) * g], 1)


Y, M, P, N_, G, C, D, J, S = F.YOU_, F.MIR_, F.PASS, F.NAME_, F.GONE, F.CUT, F.DRV_, F.JAIL, F.SO
OWN = {'@drive': lambda: motor(C - 2, J + 3, [(C, 62), (D, 64), (D + 15, 150), (J, 168), (J + 3, 60)], [(C - 2, .1), (C + 5, .75), (D, .6), (D + 15, .75), (J - 14, .6), (J, .5), (J + 3, 0.)]), '@siren': lambda: siren((S - J + 17) / 24.), '@clang': clang}      # sounds made here, not read from files
read = hs.rd; hs.rd = lambda n, most=None: OWN[n]() if n in OWN else read(n, most)
hs.cues = lambda: cues() + [(s_(C - 2), '@drive', .09, 0.), (s_(J - 17), '@siren', .022, .3), (s_(J), '@clang', .12, 0.)]; hs.tune, hs.crowd = tune, crowd
F.CAR, F.HIT = Y - 6, F.KICK; hs.horn = lambda d: np.zeros(480)                                # the shared mixer lays the engine at CAR; this car does not hoot
hs.engine = lambda: motor(Y - 6, G + 12, [(Y, 62), (P, 66), (G + 12, 56)], [(Y - 6, .05), (Y + 8, .9), (N_ - 8, .9), (N_ + 4, .25), (M - 20, .30), (M - 6, .6), (P + 6, .55), (G + 12, 0.)])


if __name__ == '__main__': hs.main()
