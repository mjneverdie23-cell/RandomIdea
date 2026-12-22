"""Armour the picture does not show: back, seat, legs, feet and hands. Laid out after two photos of an Armored Titan figure:
bricks across the shoulders, two fan plates that narrow into straps round a bare diamond, one long grooved plate per shin
with a bare calf, double ankle bands, crossed foot straps, and grooved plates that run into separate toes."""
import numpy as np, armour as A, body as B
from math import radians, cos, sin, pi
BACK = 270
def add(SC, rows, rng, L, Script, limb_rows, rowtxt):
    f3 = lambda v: f"{float(v):.3f}"
    def strip(limb, st, lift=.02, k_end=0, fine=11):
        """Rows (place along the limb, angle, angle) -> flat plate rows on that limb."""
        st = B.spline(np.array(st, float), fine); T = L[limb]; out = []
        for i, (t, a, b) in enumerate(st):
            g = lambda th: T.point(np.clip(t, 0, 1), radians(th), lift); p, _ = g(a); q, _ = g(b); m, n = g((a + b) / 2); c = (p + q) / 2; out.append([*p, *q, *n, max((m - c) @ n, 0), k_end if i in (0, len(st) - 1) else 1, i / (len(st) - 1)])
        R = np.array(out); c = (R[:, :3] + R[:, 3:6]) / 2
        if np.cross(R[len(R) // 2, 3:6] - R[len(R) // 2, :3], c[-1] - c[0]) @ R[len(R) // 2, 6:9] > 0: R[:, :6] = np.c_[R[:, 3:6], R[:, :3]]
        return R
    def bark(sc, n, limb, st, h=.10, k=9, g=.05, lift=.02, fine=11):
        """Grooved plate that hugs the limb. h and g in metres; lift as well."""
        T = L[limb]; st = B.spline(np.array(st, float), fine); i = np.clip(st[:, 0], 0, 1) * (T.n - 1); I = lambda X: np.stack([np.interp(i, range(T.n), X[:, c]) for c in range(X.shape[1])], 1)
        A_, B_ = I(T.A[:, None]), I(T.B[:, None]); r = (A_ + B_)[:, 0] / 2; lo, hi = np.radians(np.minimum(st[:, 1], st[:, 2])), np.radians(np.maximum(st[:, 1], st[:, 2])); wd = np.maximum(hi - lo, .16 / r); md = (lo + hi) / 2; kk = np.ones(len(st)); kk[[0, -1]] = .1
        rm = r.mean(); U, V = I(T.U) * (A_ + lift), I(T.V) * (B_ + lift); gf = np.clip(wd * r / (k * .105), .05, 1) * np.where(kk < 1, .1, 1); R = np.c_[I(T.C), U, V, md - wd / 2, md + wd / 2, kk, np.linspace(0, 1, len(st)), gf]
        # each plate comes with a dark layer just under it, which shows only down in the grooves
        def pair(R, h, g, m):
            u = R[1:-1].copy(); e = (u[:, 10] - u[:, 9]) * .07; u[:, 9] += e; u[:, 10] -= e
            return f"{nm} = bone(hug({rowtxt(R)}, {f3(h / rm)}, {k}, {f3(g / rm)}, {m}))\n{nm}_seam = dark(hug({rowtxt(u)}, {f3((h - .45 * g) / rm)}, 1, 0, {m}))"
        f = R[np.unique(np.linspace(0, len(R) - 1, 7).round().astype(int))]; nm = SC[sc].name(n)
        SC[sc].tries(nm, [pair(R, h, g, 60), pair(R, h, g, 48), pair(R, h * .9, g * .8, 40), pair(R, h * .8, g * .6, 32), pair(f, h * .8, g * .6, 32), pair(f, h * .7, g * .4, 24), pair(f, h * .5, g * .25, 16)])
    # ---- back
    for s in (-1, 1):
        o = lambda t, a, b: (t, BACK + s * a, BACK + s * b)
        bark("torso", "back_fan", "torso", [o(.15, 26, 46), o(.20, 12, 70), (o(.28, 3, 90)), o(.36, 2.5, 92), o(.45, 2.5, 78), o(.53, 3, 48), o(.60, 4, 27), o(.67, 6, 21), o(.75, 13, 27), o(.83, 22, 36)], .13, 13, .06, fine=15)
        for a, w in ((13, 22), (37, 22), (61, 21)): SC["torso"].plate("back_brick", strip("torso", [o(.04, a - w / 2, a + w / 2), o(.06, a - w / 2, a + w / 2), o(.10, a - w / 2, a + w / 2), o(.145, a - w / 2, a + w / 2), o(.16, a - w / 2 + 2, a + w / 2 - 2)], .11, .4, 6)[:, :11], .13, .12)
        SC["torso"].plate("back_wedge", strip("torso", [o(.165, 2, 11), o(.19, 2, 10), o(.22, 2, 7), o(.25, 2, 4)], .03, .3, 5)[:, :11], .08, .08)
        bark("torso", "back_seat", "torso", [o(.78, 34, 56), o(.83, 18, 76), o(.89, 8, 82), o(.94, 7, 70), o(.985, 10, 44)], .13, 8, .05, lift=.10)
        bark("torso", "back_flank", "torso", [o(.50, 66, 76), o(.58, 54, 78), o(.66, 48, 74), o(.73, 50, 66)], .07, 5, .035)
    # ---- shoulders and arms: long grooved strips wrapping the back
    for n, c in (("shoulderL", 285), ("shoulderR", 340)):
        bark("shoulders", "back_" + n.lower(), n, [(.12, c - 22, c + 22), (.35, c - 58, c + 58), (.6, c - 60, c + 60), (.85, c - 30, c + 30)], .12, 9, .05, lift=.05)
    for n, c in (("trapL", 275), ("trapR", 80)): bark("shoulders", "back_" + n.lower(), n, [(.15, c - 26, c + 26), (.45, c - 46, c + 46), (.75, c - 40, c + 40), (.95, c - 24, c + 24)], .11, 7, .045, lift=.04)
    for n in ("upperL", "upperR"):
        for c, w in ((250, 34), (322, 30)): bark("arms", "back_" + n.lower(), n, [(.22, c - w * .4, c + w * .4), (.42, c - w, c + w), (.68, c - w, c + w), (.92, c - w * .4, c + w * .4)], .09, 6, .045)
    for n in ("foreL", "foreR"):
        for c, w in ((236, 33), (306, 33)): bark("arms", "back_" + n.lower(), n, [(.08, c - w * .5, c + w * .5), (.3, c - w, c + w), (.62, c - w, c + w), (.88, c - w * .8, c + w * .8)], .08, 6, .04)
    # ---- legs. Left leg: outside is 0 degrees; right leg: 180. Front 90, back 270.
    ft = Script("Feet, after the figure photos"); SC["feet"] = ft
    for sd, out in (("L", 1), ("R", -1)):
        th, sh, fo = "thigh" + sd, "shin" + sd, "foot" + sd; o = lambda t, c, w: (t, BACK + out * (c - w), BACK + out * (c + w))
        bark("legs", "back_" + th.lower(), th, [o(.12, 40, 14), o(.26, 34, 40), o(.40, 44, 34), o(.58, 46, 31), (o(.80, 44, 26)), o(.95, 42, 12)], .12, 9, .055, lift=.03, fine=13)     # outer hamstring
        bark("legs", "back_" + th.lower(), th, [o(.30, -22, 8), o(.48, -20, 19), o(.70, -18, 20), o(.90, -16, 9)], .10, 6, .05, lift=.02)
        bark("legs", "knee_" + sd.lower(), th, [(.80, 74, 106), (.86, 48, 132), (.93, 42, 138), (.99, 56, 124)], .14, 7, .045, lift=.05)
        F = lambda t, w: (t, 90 - w, 90 + w)
        bark("legs", "shin_" + sd.lower(), sh, [F(.02, 30), F(.09, 62), F(.22, 72), F(.42, 70), F(.62, 66), F(.78, 68), F(.875, 58)], .15, 13, .06, lift=.03, fine=15)
        T = L[sh]
        for i, t in enumerate((.895, .955)):
            P = [T.point(t, 2 * pi * j / 28, .045)[0] + np.array([0, 0, .02 * sin(j * 1.3 + i)]) for j in range(28)]; ft.add(f"ankle_band_{sd.lower()}_{i + 1} = strap({rowtxt(P)}, 0.06, 0.05)")
        T = L[fo]; pt = lambda t, a, l=.05: T.point(t, radians(a), l)[0]
        # straps: from the ankle band over the instep, down each side to the sole and the heel
        for j, path in enumerate(([(.36, 268), (.40, 300), (.42, 335), (.40, 10), (.36, 40)], [(.36, 272), (.40, 240), (.42, 205), (.40, 170), (.36, 140)], [(.30, 300), (.22, 325), (.14, 350), (.09, 20)], [(.30, 240), (.22, 215), (.14, 190), (.09, 160)])):
            Q = B.spline(np.array([pt(t, a) for t, a in path]), 14); ft.add(f"foot_strap_{sd.lower()}_{j + 1} = strap({rowtxt(Q)}, 0.07, 0.05, false)")
        bark("feet", "instep_" + sd.lower(), fo, [(.40, 246, 294), (.52, 226, 314), (.66, 216, 324), (.80, 212, 328), (.99, 214, 326)], .09, 11, .045)
        h = B.unit(T.T[-1] * (1, 1, 0)); u = np.cross(h, [0, 0, 1.0]); inner = -out; e = T.C[-1]
        for j in range(5):                                    # big toe on the inside
            x = [.44, .185, -.035, -.235, -.415][j] * inner; r = [.175, .125, .118, .110, .100][j]; ln = [.74, .72, .64, .55, .44][j]; back = [0, 0, -.03, -.09, -.17][j]
            b = np.array([e[0], e[1], 0]) + u * x * (1 if u @ B.RIGHT > 0 else -1) + h * back; R = []
            for a, z, w in ((-.55, .27, .75), (-.25, .27, .95), (0, .235, .92), (ln * .30, .215, 1.05), (ln * .52, .17, .92), (ln * .76, .145, 1.02), (ln * .93, .125, .78), (ln, .115, .42), (ln * 1.03, .11, .12)): R.append([*(b + h * a + np.array([0, 0, max(z, r * w * .82 + .01)])), *(u * r * w), *(np.array([0, 0, r * w * .82]))])
            ft.add(f"toe_{sd.lower()}_{j + 1} = bone(digit({rowtxt(R)}))")
            n = b + h * ln * .86 + np.array([0, 0, r * .82 + .12]); ft.bark(f"toe_plate_{sd.lower()}", np.array([[*(b + h * a - u * r * w + np.array([0, 0, z])), *(b + h * a + u * r * w + np.array([0, 0, z])), 0, 0, 1, .03, k, q] for a, z, w, k, q in ((-.46, .36, .8, .4, 0), (-.2, .35, .9, 1, .2), (ln * .15, .31, .9, 1, .5), (ln * .36, .27, .9, 1, .8), (ln * .48, .23, .8, .3, 1))]), .03, .08, 4, .022)
    # ---- fists: bare red fingers, grooved plate on the back of the hand, band at the wrist
    hd = Script("Fists"); SC["hands"] = hd
    for sd, wrist, d, palm in (("l", B.at(1474, 716, 17.08), B.at(1500, 766, 17.05) - B.at(1474, 716, 17.08), B.FWD + B.RIGHT * .6), ("r", L["foreR"].C[-2], L["foreR"].T[-1], B.RIGHT + B.FWD * .4)):
        d = B.unit(d); palm = B.unit(palm - d * (palm @ d)); s = np.cross(d, palm)
        dig = lambda n, pts, c="flesh": hd.add(f"{n} = {c}(digit({rowtxt([[*(wrist + d * a + s * b + palm * p), *(s * r), *(ax * r)] for (a, b, p, r), ax in pts])}))")
        P = [(-.30, 0, 0, .27), (-.05, 0, 0, .28), (.15, 0, .02, .33), (.36, 0, .02, .37), (.52, 0, .03, .33), (.60, 0, .04, .18)]; hd.add(f"palm_{sd} = flesh(digit({rowtxt([[*(wrist + d * a + palm * p), *(s * r), *(palm * r * .62)] for a, b, p, r in P])}, 28))")
        for i in range(4):
            r = .098 - .007 * abs(i - 1); b = .27 - .18 * i; C = B.spline(np.array([(.40, 0), (.62, .04), (.72, .22), (.60, .40), (.40, .42), (.28, .34)], float), 13); Tn = np.gradient(C, axis=0); Tn /= np.linalg.norm(Tn, axis=1)[:, None]
            w = np.interp(np.linspace(0, 1, 13), [0, .2, .3, .45, .6, .75, .92, 1], [.9, 1.0, 1.1, .95, 1.06, .92, .85, .15])
            hd.add(f"finger_{sd}_{i + 1} = flesh(digit({rowtxt([[*(wrist + d * a + s * b + palm * p), *(s * r * q), *((palm * t[0] - d * t[1]) * r * q)] for (a, p), t, q in zip(C, Tn, w)])}, 16))")
            hd.bark(f"knuckle_{sd}", np.array([[*(wrist + d * a + s * (b - .085) + palm * p), *(wrist + d * a + s * (b + .085) + palm * p), *B.unit(d * nd - palm * (1 - nd)), .015, k, q] for a, p, nd, k, q in ((.50, -.075, .1, .3, 0), (.62, -.05, .35, 1, .3), (.76, .05, .7, 1, .6), (.81, .16, 1, .3, 1))]), .04, .03, 3, .015)
        C = B.spline(np.array([(.0, .22, .04), (.20, .40, .16), (.42, .38, .36), (.52, .16, .50)], float), 12); hd.add(f"thumb_{sd} = flesh(sweep(ring(0.125), {rowtxt([wrist + d * a + s * b * (-1 if sd == 'l' else 1) + palm * p for a, b, p in C])}, scale_end=0.6))")
        hd.bark(f"hand_plate_{sd}", np.array([[*(wrist + d * a - s * w - palm * p), *(wrist + d * a + s * w - palm * p), *(-palm), .07, k, q] for a, w, p, k, q in ((-.02, .18, .12, .3, 0), (.10, .26, .13, 1, .25), (.28, .32, .15, 1, .6), (.44, .33, .14, 1, .85), (.52, .28, .12, .3, 1))]), .07, .08, 7, .035)
        hd.add(f"wrist_band_{sd} = strap({rowtxt([wrist + d * -.10 + (s * cos(2 * pi * j / 24) * .36 + palm * sin(2 * pi * j / 24) * .30) for j in range(24)])}, 0.07, 0.06)")
