"""The sound of duel/ronaldo1.py: a lever, lamps that hum, and then the dark, where you only hear things.    SFX=folder VOICE=voice.wav python -m duel.ronaldo1_sound [mux]      -> out/ronaldo1/sound.wav (48 kHz, -14 LUFS)"""
from duel import looper_sound as ls
from duel import ronaldo1 as F
[setattr(F, k, getattr(F.F_, k)) for k in ('DIR', 'WORDS', 'END', 'N')]; hs = ls.setup(F)
from duel.looper_sound import *
s = lambda f: f / 24.; SR, L, T = ls.SR, ls.L, ls.T; HIT2 = F.KICK + F.T; M2 = (F.OFF0 + F.ALL0) // 2 + 2
def cues():
    o = [(s(F.OFF0), '@clunk', .46, .1), (s(F.OFF0 + 3), '@small', .30, -.4), (s(M2), '@small', .30, .4), (s(F.ALL0 + 2), '@down', .28, 0.), (s(F.ALL0 + 12), 'sparkle', .10, 0.), (s(F.ON0), '@clunk', .36, .1), (s(F.ON0 + 3), '@small', .24, -.4), (s(F.ON0 + 7), '@small', .24, .4), (s(F.ON0 + 8), 'whoosh', .22, 0.), (s(F.YEAR), 'stamp', .24, 0.), (s(F.YOU_ + 9), 'pop', .22, -.2),
         (s(F.CRO - 2), 'whoosh', .26, .2), (s(F.at('crosses') + 3), 'pop', .22, .1), (s(F.KICK), 'kick', .70, 0.), (s(F.DK + 2), '@down', .40, 0.), (s(HIT2 - 11), '@rush', .30, -.3), (s(HIT2), 'hit_soft', .46, -.1), (s(HIT2 + 2), '@rush', .26, .1), (s(HIT2 + 11), '@net', .30, .3),
         (s(F.at('ball', 1)), 'pop2', .20, -.3), (s(F.GOAL_), 'pop2', .20, .0), (s(F.HAND), 'pop2', .20, -.2), (s(F.BEHIND), 'tink', .26, -.5), (s(F.BEHIND + 6), 'boing', .08, -.5), (s(F.ON + 1), '@clunk', .44, 0.), (s(F.ON + 5), '@small', .34, .4), (s(F.at('in', 1) - 1), 'pop', .18, -.3), (s(F.LND - 20), 'whoosh_up', .26, 0.), (s(F.LND), 'impact', .30, 0.), (s(F.LND), '@clunk', .22, 0.), (s(F.LND - 1) - .14, '@siuuu', .62, 0.), (s(F.LND + 8), 'cheer', .22, 0.),
         (s(F.CUT - 5), 'whip', .32, 0.), (s(F.CUT + 1), 'glitch', .12, 0.), (s(F.SHO), 'hit_soft', .36, -.2), (s(F.SHO), 'impact', .20, 0.), (s(F.SHO + 4), 'pop', .18, -.3), (s(F.SAW), 'rewind', .16, 0.), (s(F.SAW + 15), 'shutter', .24, 0.), (s(F.SAW + 17), 'pop', .18, -.2), (s(F.ENO + 3), 'kick', .55, 0.), (s(F.ENO + 5), 'whoosh_up', .22, 0.),
         (s(F.BRA + 4), 'ping', .12, .2), (s(F.BRA + 7), 'pop2', .20, .3), (s(F.SO - 5), 'whip', .34, 0.), (s(F.SO + 3), '@small', .16, 0.), (s(F.N - 9), '@creak', .10, .1)]
    o += [(s(F.DK + 9 + i * 6.2), 'step', .30 + .03 * i, -.5 + i * .12) for i in range(4)]                # somebody runs past you in the dark
    o += [(s(HIT2 + 16 + i * 5.5), 'step', .26 - .012 * i, .1 - i * .1) for i in range(7)]
    o += [(s(F.ON + 15 + i * 4.6), 'step', .30 - .02 * i, -.6 + i * .16) for i in range(5)]                  # his run-up
    t = s(HIT2 + 20)
    while t < s(F.ON) - .3: o.append((t, '@heart', .50, 0.)); t += .86
    return o + [(s(F.GOAL_ + 22), '@breath', .10, 0.), (s(F.HAND + 20), '@breath', .12, 0.)] + [(s(F.ENO + 5 + i * 2.2), '@d%d' % (i % 8), .07, -.4 + i * .08) for i in range(10)]


def tune():
    """sixteen bars on tiptoe: low plucks, a ticking brush; it dies with the lamps and comes back with them"""
    m = np.zeros((L, 2)); n_ = 16; bar = L / SR / n_; q = bar / 4.; roots = [38, 38, 43, 45] * 4; fig_ = [(0, 0), (1, 12), (1.5, 10), (2, 7), (3, 6), (3.5, 5)]; top = [(0, 74, .5), (.5, 77, .5), (1, 76, .5), (2, 73, .5), (2.5, 74, .5)]
    for b in range(n_):
        r = roots[b]; t0 = b * bar
        for a, n in fig_: hs.put(m, t0 + a * q, pluck(r + n + 12, .30, 1500), .30, -.1); hs.put(m, t0 + a * q, bass(r + n, .22), .16, 0)
        for i in range(8): hs.put(m, t0 + i * q / 2, brush(.04, 4000), .07 if i % 2 else .035, .3)
        for i in range(4): hs.put(m, t0 + i * q, drum(), .34 if i % 2 == 0 else 0.); i % 2 and hs.put(m, t0 + i * q, snap(), .12, .2)
        if b % 2: [hs.put(m, t0 + a * q, pluck(n + (3 if r == 43 else 0), d * q, 3200), .11, .35) for a, n, d in top]
    e = np.interp(T * 24, [0, F.OFF0 + 2, F.ALL0, F.ON0 + 2, F.ON0 + 8, F.DK - 1, F.DK + 1, F.ON + 1, F.ON + 8, F.CUT - 2, F.CUT, F.N], [1, 1, 0, 0, 1, 1, 0, 0, 1, 1, .8, 1]); return m * e[:, None]


def air():
    """the lamps hum, far seats rustle; in the dark there is nothing"""
    lv = np.array([F.lit(f)[2] if f < F.CUT else 1. for f in range(F.N + 1)]); lv = np.interp(T * 24, np.arange(F.N + 1), lv); ph = 2 * PI * np.round(100 * L / SR) / (L / SR) * T; hum = (np.sin(ph) + .6 * np.sin(2 * ph) + .35 * np.sin(4 * ph) + .2 * np.sin(6 * ph)) * .32; x = noise(150, 800, 4) * .55; g = .10 + .90 * lv; g *= np.interp(T * 24, [0, F.NET_, F.NET_ + 8, F.CUT, F.N], [1, 1, 1.8, 1, 1]); return np.stack([(hum + x) * g, (hum + np.roll(x, SR // 2)) * g], 1)


OWN = {'@siuuu': siuuu, '@clunk': clunk, '@small': lambda: clunk(.2)[:SR // 3] * .8, '@down': power_down, '@heart': heart, '@breath': breath, '@rush': lambda: rush(.6, 400, 2600), '@net': net, '@creak': lambda: hs.bp(rng.standard_normal(SR // 3), 300, 900) * np.sin(PI * np.linspace(0, 1, SR // 3)) ** 2, **{'@d%d' % i: (lambda i=i: bell((74, 77, 81, 86, 89, 93, 98, 101)[i], .4)) for i in range(8)}}
if __name__ == '__main__': mix(cues, tune, air, OWN)
