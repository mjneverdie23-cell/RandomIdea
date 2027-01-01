"""The sound of duel/messi1.py: somebody whistles while everybody else sprints.    SFX=folder VOICE=voice.wav python -m duel.messi1_sound [mux]      -> out/messi1/sound.wav (48 kHz, -14 LUFS)"""
from duel import looper_sound as ls
from duel import messi1 as F
F.SC = F.SCO if hasattr(F, 'SCO') else F.NETF; [setattr(F, k, getattr(F.F_, k)) for k in ('DIR', 'WORDS', 'END', 'N')]; hs = ls.setup(F)
from duel.looper_sound import *
s = lambda f: f / 24.; SR, L, T = ls.SR, ls.L, ls.T
def cues():
    o = [(s(4), 'pop2', .16, 0.), (s(10), 'pop', .24, -.2), (s(F.MARK + 4), 'whoosh', .26, .1), (s(F.MARK + 9), 'pop', .22, -.3), (s(F.YEAR), 'stamp', .22, .1), (s(F.EVER + 1), 'whoosh', .24, .2), (s(F.PCT + 1), 'whoosh_up', .20, 0.), (s(F.PCT + 17), 'ping', .15, 0.), (s(F.WLK), 'pop2', .20, -.2), (s(F.MORE + 7), 'pop2', .16, .1),
         (s(F.TIR - 6), 'whoosh', .13, 0.), (s(F.TIR), 'pop', .22, -.2), (s(F.L1 - 13), 'whoosh', .30, -.2), (s(F.L1), 'swish', .24, -.6), (s(F.R1), 'swish', .24, .6), (s(F.L2), 'swish', .24, -.6), (s(F.L2 + 12), 'whoosh_up', .28, 0.), (s(F.ARE - 1), '@b0', .15, .2), (s(F.FREE - 5), '@b1', .13, -.2), (s(F.FREE - 1), '@b2', .13, -.1), (s(F.FREE + 3), '@b3', .13, 0.),
         (s(F.AWAY - 14), 'whoosh_down', .26, 0.), (s(F.AWAY + 2), 'sparkle', .13, .3), (s(F.VAN), 'poof', .30, -.3), (s(F.GONE - 1), 'pop', .22, -.3), (s(F.SHOT - 8), 'whoosh', .44, 0.), (s(F.SHOT), 'kick', .85, -.1), (s(F.NETF), '@net', .36, .2), (s(F.NETF), 'hit_soft', .30, .2), (s(F.NETF + 1), 'cheer', .26, 0.), (s(F.NETF + 8), 'thud', .20, .2),
         (s(F.EIGHT), 'stamp', .22, 0.), (s(F.AGE), 'stamp', .28, 0.), (s(F.AGE + 4), 'pop2', .18, 0.), (s(F.SO - 5), 'whip', .34, 0.), (s(F.UP + 5), 'boing', .12, 0.), (s(F.UP + 12), 'hit_soft', .14, 0.), (s(F.FIND + 3), 'whoosh', .24, 0.), (s(F.THINK - 5), 'pop2', .24, 0.)]
    o += [(s(F.EIGHT + 3 + i * 2), 'tick', .14, -.5 + i * .14) for i in range(8)] + [(s(F.PCT + i * 2), 'tick', .15 + .012 * i, 0.) for i in range(8)] + [(s(F.ONE - 2 + i * (F.VAN - F.ONE) / 2.), 'tick', .22, .3) for i in range(4)]
    last = None                                                                                 # his steps, slow; he is near the camera only now and then
    for f in range(F.SO - F.N, F.VAN):
        k = int(np.floor(F.xm(f) / .71)); g = float(np.interp(f, [0, F.MARK, F.EVER, F.PCT, F.TIR, F.L1, F.MAP - 10, F.MAP, F.AWAY - 5, F.AWAY + 6], [.34, .20, .14, .26, .34, .28, .2, .0, .0, .24]))
        if last is not None and k != last and g > .02: o.append((s(f), 'step', g, .12 * (-1) ** k))
        last = k
    for i in range(len(F.RUN_)):                                                                # the others: a gust and quick feet when one comes past the camera
        zs = {}
        for f in range(F.SO - F.N, F.AWAY - 6):
            c = F.TR.cam(f)[0]; _n, x, y, _w = F.runner(i, f); q = float(np.hypot(c.eye[0] - x, c.eye[1] - y)); zs[f] = q if not F.blocked(i, f) and abs(float(c.cam(F.V(x, y, 1))[0])) < 6 else 99.
        fs = sorted(zs); near_ = [f for f in fs[1:-1] if zs[f] < 5.2 and zs[f] <= zs[f - 1] and zs[f] < zs[f + 1]]
        for f in near_: a = min(1., 2.2 / max(1.2, zs[f])); o.append((s(f) - .25, '@gust', .28 * a, .2 * (-1) ** i)); o += [(s(f + d * 4.6), 'step', .22 * a * (1 - abs(d) * .24), .2 * (-1) ** i) for d in (-2, -1, 0, 1, 2)]
    return o


def tune():
    """twelve slow bars: a whistled tune, a lazy bass, snapped fingers; only bells while he draws his map, nothing when he is gone"""
    m = np.zeros((L, 2)); n_ = 12; bar = L / SR / n_; q = bar / 4.; roots = [43, 40, 45, 38, 43, 40, 45, 38, 43, 40, 45, 38]; mi = [4, 3, 3, 4] * 3; sw = .64
    A = [(0, 74, .9), (1, 71, .5), (1 + sw, 74, .36), (2, 76, .9), (3, 74, .9)]; B = [(0, 71, .9), (1, 67, .5), (1 + sw, 71, .36), (2, 69, 1.7)]; C = [(0, 72, .9), (1, 69, .5), (1 + sw, 72, .36), (2, 74, .9), (3, 72, .9)]; D = [(0, 69, .6), (sw, 71, .36), (1, 69, .9), (2, 66, 1.4)]
    for b in range(n_):
        r = roots[b]; t0 = b * bar; ch = (r + 12, r + 12 + mi[b], r + 19)
        for i, n in enumerate((r - 12 + 12, r + 7, r + 12, r + 7)): hs.put(m, t0 + i * q, bass(n - 12, q * .9), .34, 0)
        for i in (1, 3): hs.put(m, t0 + i * q, snap(), .15, .25)
        for i in range(4): hs.put(m, t0 + i * q, drum(), .32 if i % 2 == 0 else .12); hs.put(m, t0 + (i + sw) * q, brush(), .07, -.2)
        for i in (0, 1, 2, 3): [hs.put(m, t0 + (i + sw) * q, pluck(n + 12, .2, 2300), .055, (-.5, 0., .5)[j]) for j, n in enumerate(ch)]
        hs.put(m, t0, whistle((A, B, C, D)[b % 4], q), .085, -.1)
    bells = np.zeros((L, 2)); [hs.put(bells, s(F.L2 + 14) + i * q / 2, bell(n), .13, (-.4, .4)[i % 2]) for i, n in enumerate((79, 83, 86, 88, 86, 83, 79, 83, 86, 91, 88, 86)) if s(F.L2 + 14) + i * q / 2 < s(F.AWAY - 8)]
    e = np.interp(T * 24, [0, F.L2 + 8, F.L2 + 16, F.AWAY - 10, F.AWAY - 2, F.VAN - 2, F.VAN, F.EIGHT - 14, F.EIGHT - 6, F.N], [1, 1, .22, .22, .9, .9, 0, 0, 1, 1]); return m * e[:, None] + bells


def air():
    """the crowd"""
    a, b = noise(180, 900, 2), noise(700, 2600, 5); g = np.interp(T * 24, [0, F.VAN - 2, F.VAN + 2, F.NETF - 2, F.NETF + 6, F.NETF + 50, F.SO, F.N], [1, 1, .25, .35, 3.0, 1.8, 1, 1]); return np.stack([(a + .5 * b) * g, (np.roll(a, SR // 2) + .5 * np.roll(b, SR // 3)) * g], 1) * .8


OWN = {'@net': net, '@gust': lambda: rush(.5), '@b0': lambda: bell(74), '@b1': lambda: bell(79), '@b2': lambda: bell(83), '@b3': lambda: bell(86)}
if __name__ == '__main__': mix(cues, tune, air, OWN)
