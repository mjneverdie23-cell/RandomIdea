"""The sound of duel/napkin.py: a warm cafe waltz on a guitar; only the pen and a few bells while the ink lives; a drum roll at the auction.    SFX=folder VOICE=voice.wav python -m duel.napkin_sound [mux]      -> out/napkin/sound.wav (48 kHz, -14 LUFS)"""
from duel import looper_sound as ls
from duel import napkin as F
F.SC = F.CUT2; [setattr(F, k, getattr(F.F_, k)) for k in ('DIR', 'WORDS', 'END', 'N')]; hs = ls.setup(F)
from duel.looper_sound import *
s = lambda f: f / 24.; SR, L, T = ls.SR, ls.L, ls.T
def scratch(d, seed=1):
    """a ballpoint on soft paper: short strokes"""
    r = np.random.default_rng(seed); t = ax(d); x = hs.bp(r.standard_normal(len(t)), 1800, 7000); e = np.zeros(len(t)); i = 0
    while i < len(t): n = int(SR * r.uniform(.05, .13)); m = min(n, len(t) - i); e[i:i + m] = np.sin(PI * np.linspace(0, 1, n))[:m] ** .7 * r.uniform(.5, 1.); i += n + int(SR * r.uniform(.005, .04))
    return x * e
def gavel(): t = ax(.45); return sum(np.sin(2 * PI * f * t) * np.exp(-t * q) * a for f, q, a in ((210, 26, 1.), (415, 34, .7), (890, 50, .5), (1730, 80, .3))) + .6 * hs.bp(rng.standard_normal(len(t)), 900, 6000) * np.exp(-t * 120)
def cup(): t = ax(.5); return sum(np.sin(2 * PI * f * t) * np.exp(-t * q) * a for f, q, a in ((2350, 16, 1.), (3910, 24, .6), (5480, 34, .35)))
def cues():
    o = [(s(3), 'whoosh', .16, .2), (s(5), 'pop2', .20, -.2), (s(F.NAP0), 'hit_soft', .20, 0.), (s(F.WHIP - 1), 'whip', .28, 0.), (s(F.WAIT), 'pop', .22, -.2), (s(F.WAIT + 8), '@cup', .05, .5), (s(F.CLUB + 4), 'whoosh', .20, 0.), (s(F.DEC), 'stamp', .22, 0.), (s(F.PAP + 1), 'pop', .14, -.1), (s(F.NAP1 - 7), 'paper', .26, .3), (s(F.NAP1), 'pop', .22, 0.), (s(F.NAP1 + 10), 'paper', .30, 0.),
         (s(F.HE + 6), 'whoosh', .09, -.3), (s(F.TRASH), 'pop', .20, -.2), (s(F.T13), 'pop', .20, 0.), (s(F.BOY - 2), 'sparkle', .16, 0.), (s(F.LIO - 8), 'whoosh_up', .24, 0.), (s(F.LIO), 'hit_soft', .30, 0.), (s(F.LIO), 'pop', .20, 0.), (s(F.G672 - 1), 'pop', .18, 0.), (s(F.FORT + 10), 'cheer', .10, 0.), (s(F.FORT + 12), 'boing', .05, 0.),
         (s(F.CUT1 + 2), 'whoosh_down', .13, 0.), (s(F.CUT1 + 12), 'crowd_murmur', .16, 0.), (s(F.IN24), 'stamp', .22, 0.), (s(F.SOLD - 2), 'drumroll', .15, 0.), (s(F.DOL), '@gavel', .48, 0.), (s(F.DOL), 'hit_soft', .30, 0.), (s(F.DOL - 2), 'coin', .12, .2), (s(F.CUT2 + 12), 'pop2', .12, .3), (s(F.YET + 2), 'whoosh_down', .12, 0.), (s(F.CLEAN), 'swish', .18, .3), (s(F.N - 14), 'whoosh', .16, .2)]
    o += [(s(F.IN24 - 6 + d), 'swish', .12, p) for d, p in ((3, -.5), (8, 0.), (14, .5))] + [(s(a), f'@s_{n}', .26, .1) for n, (a, _b) in F.WHEN.items()]
    for q in F.GOALS_:
        if q <= F.CUT1: o += [(s(q - 5), 'kick', .34, 0.), (s(q), '@net', .17, .25)]
    o += [(s(f), 'step', .10, 0.) for f in range(F.LIO + 2, F.FORT + 4, 7)] + [(s(F.SCO + i * (F.FORT + 8 - F.SCO) / 22.), 'tick', .09 + .003 * i, -.4 + .036 * i) for i in range(22)] + [(s(F.SOLD + i * (F.MIL - F.SOLD) / 12.), 'tick', .12, 0.) for i in range(12)]
    return o


def tune():
    """a waltz in G, sixteen bars"""
    m = np.zeros((L, 2)); n_ = 16; bar = L / SR / n_; q = bar / 3.; ch = [(43, 4), (43, 4), (40, 3), (40, 3), (45, 3), (45, 3), (38, 4), (38, 4)] * 2; M = [(83, 1, 1), (81, 2, 1), (79, 0, 2), (78, 2, 1), (76, 0, 2), (79, 2, 1), (81, 0, 3)]; ME = {0: [(0, 74), (1, 79), (2, 83)], 1: [(0, 81), (2, 79)], 2: [(0, 76), (1, 79), (2, 83)], 3: [(0, 79)], 4: [(0, 76), (1, 81), (2, 84)], 5: [(0, 83), (2, 81)], 6: [(0, 78), (1, 81), (2, 86)], 7: [(0, 81), (2, 78)]}
    for b in range(n_):
        r, k = ch[b]; t0 = b * bar; c = (r + 12, r + 12 + k, r + 19, r + 24); hs.put(m, t0, bass(r - 12 if b % 2 == 0 else r - 5, q * 1.8), .34, 0); hs.put(m, t0, drum(), .16)
        for i in (1, 2): [hs.put(m, t0 + i * q + j * .012, pluck(n + 12, .34, 2200), .062, (-.5, -.1, .3, .5)[j]) for j, n in enumerate(c[:3])]; hs.put(m, t0 + i * q, brush(), .07, .2)
        for i, n in ME[b % 8]: hs.put(m, t0 + i * q, pluck(n, .8, 3600), .120, -.15); hs.put(m, t0 + i * q + q * .5, pluck(n, .5, 1800), .030, .5)
    bells = np.zeros((L, 2)); [hs.put(bells, s(F.BOY) + i * q / 2, bell(n), .085, (-.4, .4)[i % 2]) for i, n in enumerate((79, 83, 86, 91, 86, 83) * 5) if s(F.BOY) + i * q / 2 < s(F.CUT1 - 4)]
    e = np.interp(T * 24, [0, F.LOOKS, F.BUT, F.BOY + 4, F.LIO, F.CUT1 - 4, F.CUT1 + 10, F.DOL - 3, F.DOL - 1, F.CUT2, F.CUT2 + 10, F.N], [1, 1, .22, .22, .75, .75, .5, .5, 0, 0, 1, 1]); return m * e[:, None] + bells


def air():
    """a room with people in it"""
    a, b = noise(200, 800, 2), noise(900, 2400, 5); g = np.interp(T * 24, [0, F.LOOKS, F.BUT, F.CUT1, F.CUT1 + 10, F.DOL, F.DOL + 5, F.CUT2 - 2, F.CUT2 + 6, F.N], [.8, .8, .2, .2, 1.2, 1.2, 2.4, 1.6, .8, .8]); return np.stack([(a + .4 * b) * g, (np.roll(a, SR // 2) + .4 * np.roll(b, SR // 3)) * g], 1) * .6


OWN = {'@net': net, '@gavel': gavel, '@cup': cup}; OWN.update({f'@s_{n}': (lambda d=(b - a) / 24., i=i: scratch(d, i)) for i, (n, (a, b)) in enumerate(F.WHEN.items())})
if __name__ == '__main__': mix(cues, tune, air, OWN)
