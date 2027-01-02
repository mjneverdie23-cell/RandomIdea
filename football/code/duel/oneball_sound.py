"""The sound of duel/oneball.py: one note for one ball; the tune climbs with the tower and everything stops when it breaks.    SFX=folder VOICE=voice.wav python -m duel.oneball_sound [mux]      -> out/oneball/sound.wav (48 kHz, -14 LUFS)"""
from duel import looper_sound as ls
from duel import oneball as F
F.SC = F.FALL; [setattr(F, k, getattr(F.F_, k)) for k in ('DIR', 'WORDS', 'END', 'N')]; hs = ls.setup(F)
from duel.looper_sound import *
s = lambda f: f / 24.; SR, L, T = ls.SR, ls.L, ls.T
def wind(d, up=1): t = ax(d); x = hs.bp(rng.standard_normal(len(t)), 250, 1500); return x * np.clip(t / d, 0, 1) ** 1.5 * np.minimum(1, (d - t) * 9)
def creak(d=.5): t = ax(d); f = 92 + 26 * np.sin(2 * PI * 3.1 * t); ph = 2 * PI * np.cumsum(f) / SR; return hs.lp(np.tanh(2 * np.sin(ph) + np.sin(ph * 2.02)), 1400) * np.sin(PI * t / d) ** .6 * (.6 + .4 * np.sin(2 * PI * 17 * t))
def rattle(d=1., n=20, seed=3):
    """leather balls knocking against each other"""
    r = np.random.default_rng(seed); x = np.zeros(int(d * SR)); k = ax(.12)
    for i in range(n): a = int(r.random() * (len(x) - len(k))); f = r.uniform(130, 250); x[a:a + len(k)] += np.sin(2 * PI * f * k) * np.exp(-k * 38) * r.uniform(.4, 1.)
    return x
def cues():
    o = [(s(F.GOAL1 - 1), 'pop', .20, 0.), (s(F.HOP_ - 2), 'whoosh', .10, 0.), (s(F.HOP_ + 7), 'boing', .04, 0.), (s(F.HOP_ + 8), 'hit_soft', .11, 0.), (s(F.STK), 'whoosh_up', .12, 0.), (s(F.STEP[-1] + 6), '@wind', .22, 0.)]
    o += [(s(f), 'pop2', .12 + .01 * i, (-.2, .2)[i % 2]) for i, f in enumerate(F.STEP)] + [(s(F.STEP[-1] + 4 + i * 1.5), 'tick', .10, (-.5, .5)[i % 2]) for i in range(12)]
    for a, n_, m in ((F.O380, F.HAA, F.M85), (F.O450, F.MBA, F.BEN), (F.G937, F.MES, F.M206), (F.G992, F.RON, F.M218)): o += [(s(a), 'stamp', .18, 0.), (s(n_), 'pop', .22, .3), (s(m), 'pop2', .14, -.4)]
    o += [(s(F.O450 - 8), '@wind1', .20, 0.), (s(F.BEN + 3), '@clock', .06, .2), (s(F.DONT), 'hit_soft', .16, 0.), (s(F.DWN + 2), '@wind1', .22, 0.), (s(F.STILL - 4), '@wind1', .14, 0.), (s(F.NOTT + 1), 'whoosh_up', .20, 0.), (s(F.RON + 1), 'cheer', .12, 0.),
          (s(F.THOU), 'ping', .12, 0.), (s(F.BUT + 2), '@creak', .09, -.2), (s(F.SHK), '@creak', .09, .2), (s(F.SHK + 3), '@rattle', .09, 0.), (s(F.FALL), 'record_scratch', .05, 0.), (s(F.FALL + 5), '@rattle', .24, 0.), (s(F.FALL + 2), '@fall', .42, 0.), (s(F.LAND), 'impact', .20, 0.), (s(F.LAND), 'thud', .40, 0.), (s(F.LAND + 2), 'poof', .12, 0.), (s(F.LAND + 9), '@rattle2', .05, 0.), (s(F.UNDER), 'pop2', .16, 0.)]
    return o + [(s(F.EIGHT + 2 + i * 2), f'@b{i}', .045, -.35 + .1 * i) for i in range(8)]


def tune():
    """a plucked pattern that goes up a step at every player"""
    m = np.zeros((L, 2)); n_ = 16; bar = L / SR / n_; q = bar / 4.; K = [(0, 0), (F.STK, 0), (F.O450 - 8, 2), (F.DONT, 4), (F.STILL, 5), (F.RON, 7), (F.LAND, 0)]; up = lambda t: [v for a, v in K if s(a) <= t + .02][-1]; R_ = [(45, 3), (41, 4), (48, 4), (43, 4)]; A = [0, 2, 1, 2, 3, 2, 1, 2]
    for b in range(n_):
        r, k = R_[b % 4]; t0 = b * bar
        for i in range(4): u = up(t0 + i * q); hs.put(m, t0 + i * q, drum(), .32 if i % 2 == 0 else .16); hs.put(m, t0 + (i + .5) * q, brush(), .08, .2); i % 2 and hs.put(m, t0 + i * q, snap(), .10, -.2); hs.put(m, t0 + i * q, bass(r - 12 + u, q * .8), .30)
        for i in range(8): u = up(t0 + i * q / 2); c = (r + 12, r + 12 + k, r + 19, r + 24); hs.put(m, t0 + i * q / 2, pluck(c[A[i]] + 12 + u, .36, 3000), .085, (-.35, .35)[i % 2])
    e = np.interp(T * 24, [0, F.STK - 4, F.STK, F.BUT - 2, F.BUT + 8, F.FALL - 1, F.FALL, F.LAND + 14, F.LAND + 24, F.N], [.55, .55, 1, 1, .5, .4, 0, 0, .55, .55]); return m * e[:, None]


def air():
    """a full stadium below, wind above"""
    a, b, w = noise(180, 900, 2), noise(700, 2600, 5), noise(120, 620, 8); h = np.array([F.height(f) for f in range(int(F.N) + 1)], float); z = np.interp(T * 24, np.arange(len(h)), h); k = np.exp(-z / 30.); g = .25 + .9 * k; g2 = .9 * (1 - k) * (1 + .35 * np.sin(2 * PI * T * 3 / (L / SR) * 2)); g[(T * 24 > F.LAND) & (T * 24 < F.LAND + 30)] *= 1.5
    return np.stack([(a + .5 * b) * g + w * g2, (np.roll(a, SR // 2) + .5 * np.roll(b, SR // 3)) * g + np.roll(w, SR // 4) * g2], 1) * .8


OWN = {'@wind': lambda: wind(1.1), '@wind1': lambda: wind(.8), '@creak': creak, '@rattle': rattle, '@rattle2': lambda: rattle(.9, 9, 5), '@fall': lambda: wind(s(F.LAND - F.FALL)), '@clock': lambda: bell(52, 1.6) + np.r_[bell(64, .9), np.zeros(int(1.6 * SR) - int(.9 * SR))] * .5}; OWN.update({f'@b{i}': (lambda n=n: bell(n)) for i, n in enumerate((69, 72, 74, 76, 79, 81, 84, 88))})
if __name__ == '__main__': mix(cues, tune, air, OWN)
