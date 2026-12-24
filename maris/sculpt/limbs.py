"""Left arm, hand, leg and boot, each around its own joint (0, 0, 0); the right ones are mirror images. x+ = outside, y- = front."""
from lib import *; import sys
from scipy.interpolate import PchipInterpolator as Pc
_a, _f, _t, _s = SIZE['UAL'] - 14, SIZE['FAL'] - 14.2, SIZE['THL'] - 18.5, SIZE['SHL'] - 23.5
ARM = Pull([-40, -14, -12, -2.5, 20], [-40 - _a, -14 - _a, -12 - _a, -2.5, 20]); FORE = Pull([-60, -7.8, -1.5, 20], [-60 - _f, -7.8 - _f, -1.5, 20]); THIGH = Pull([-60, -16.5, -2, 20], [-60 - _t, -16.5 - _t, -2, 20]); SHIN = Pull([-60, -15.2, -9.6, -2.0, 20], [-60 - _s, -15.2 - _s, -9.6 - .3 * _s, -2.0, 20])
def tube(p, Z, R, F, k=1.0, cx=None, cy=None, sq=1.0, extra=None):
    z = p[:, 2]; x = p[:, 0] - (np.interp(z, Z, cx) if cx else 0); y = p[:, 1] - (np.interp(z, Z, cy) if cy else 0); t = np.arctan2(x, -y); r = np.hypot(x, y / sq); R = Pc(Z, R)(np.clip(z, Z[0], Z[-1])); R = R + folds(t, z, F) + (extra(t, z) if extra else 0); return (r - R) * k
# ---- upper arm: shoulder axis at 0, elbow at z = -14. Angles: 0 front, pi/2 outside
FA = [(-.9, -6.6, 1.6, 0, 1.1, 1.0, .5, .6), (.3, -9.2, -1.4, 0, 1.0, .8, .45, .6), (2.4, -8.6, 1.3, 0, .9, .9, .5, .5), (-.4, -11.2, 1.0, .4, 1.2, .6, .4, .55), (1.4, -4.4, 1.8, 0, .8, 1.0, .6, .45), (-2.2, -5.0, -1.6, 0, .9, 1.0, .5, .5), (.2, -3.4, 1.2, 0, .8, .9, .5, .4), (1.9, -11.6, -.8, 0, .8, .6, .4, .4)]
def sleeve(p):
    d = tube(p, [-16, -13, -10, -6, -2, 1, 4], [5.0, 5.35, 5.35, 5.7, 6.0, 6.0, 5.4], FA); d = smax(d, p[:, 2] - 2.0, 2.0); d = smin(d, ell(p, (0, 0, .4), (6.0, 6.2, 5.9)), 1.2); d = smax(d, -13.6 - p[:, 2], .6); return smin(d, ball(p, (0, 0, -14), 5.6), .7)
AX = rot([0, 1, 0], 28)                                                                         # the shell points up and out
def pauldron(p):
    q = (p - np.float32((-.4, 0, -.6))) @ np.float32(AX); r = ln(q); h = np.arctan2(q[:, 1], q[:, 0]); al = np.arccos(np.clip(q[:, 2] / np.maximum(r, 1e-3), -1, 1))     # h = 0 outside, al = angle from the top
    d = None
    for i, (a0, a1, R) in enumerate([(-1, .92, 8.15), (.55, 1.27, 7.75), (.95, 1.62, 7.4)]):
        rib = np.abs(np.cos(5.5 * h)) ** .6 if i == 0 else 0; sc = a1 + (.075 * (rib - .6) if i == 0 else .03 * np.cos(2 * h)); u = np.clip(al / a1, 0, 1); Ro = R + (.75 * (rib - .55) * ss(al, .12, .6) if i == 0 else 0) + .32 * g(al - sc + .07, .06) - .12 * g(al - sc + .19, .03)
        e = smax(smax(r - Ro, Ro - .95 - r - (0 if i else 0), .15), (al - sc) * r * .9, .3); e = np.maximum(e, (a0 - al) * r)
        if i:
            for hh in (-1.5, -.75, 0, .75, 1.5): am = a1 - .17; e = smin(e, ball(p, (AX @ (np.array([np.sin(am) * np.cos(hh), np.sin(am) * np.sin(hh), np.cos(am)]) * (R + .05))) + [-.4, 0, -.6], .48), .08)
        d = e if d is None else np.minimum(d, e)
    d = np.minimum(d, ell(p, (AX @ [0, 0, 8.3]) + [-.4, 0, -.6], (1.5, 1.5, 1.1), AX)); return np.maximum(np.maximum(d, -2.9 - p[:, 0] - .3 * p[:, 2] * 0), 5.6 - ln(p - np.float32((-11.4, 0, 0))))
def band(p): z = p[:, 2]; t = np.arctan2(p[:, 0], -p[:, 1]); d = tube(p, [-16, -13, -10, -6], [6.0, 6.0, 5.75, 6.1], FA); return smax(d - .1 - .12 * np.sin(3 * z), np.abs(z + 8.9 - .4 * np.cos(t)) - .8, .3)
# ---- forearm: elbow at 0, wrist at z = -17.5
FF = [(-.3, -3.8, 1.2, 0, 1.0, .7, .4, .6), (.5, -5.8, -1.1, .3, 1.1, .8, .45, .55), (2.6, -5.0, 1.4, 0, .9, .9, .5, .5), (1.6, -7.6, 1.5, 0, .9, .8, .45, .45), (-1.4, -7.0, -1.2, 0, .9, .8, .45, .5), (-2.4, -3.6, 1.0, 0, .8, .7, .4, .4), (.1, -8.4, .8, 0, .8, .6, .4, .4)]
CF = lambda t: -8.6 + .9 * np.cos(t - np.pi / 2)
def cuffR(t, z): return 6.0 + .075 * (-8 - z) + .16 * np.sin(2 * t + .5) + .1 * np.sin(5 * t)
def forearm(p):
    z = p[:, 2]; t = np.arctan2(p[:, 0], -p[:, 1]); r = np.hypot(p[:, 0], p[:, 1]); d = tube(p, [-13, -10, -6, -3, 0, 2], [4.9, 5.1, 5.45, 5.85, 6.35, 6.5], FF); d = smax(d, z - 1.5, 2.5); d = np.maximum(d, -13 - z)
    c = r - cuffR(t, z); c = smax(smax(c, -(c + 1.5), .2), np.maximum(z - CF(t), -15.9 - z + .25 * np.cos(t)), .45); return smin(d, np.maximum(c, -14.6 - z + 99 * 0), .12)
def cuff_trim(p):
    z = p[:, 2]; t = np.arctan2(p[:, 0], -p[:, 1]); r = np.hypot(p[:, 0], p[:, 1]); c = r - cuffR(t, z) - .2; s = smax(c, -(c + 1.2), .2); d = smax(s, np.minimum(np.abs(z - CF(t) + .66) - .62, np.abs(z + 15.3 - .25 * np.cos(t)) - .62), .32)
    for a in (1.05, 1.57, 2.09): R = cuffR(np.array([a]), np.array([-12.0]))[0]; c = np.array([R * np.sin(a), -R * np.cos(a), FORE.up(-12.0)]); n = np.float32([np.sin(a), -np.cos(a), 0]); q = real(p) - np.float32(c); h = q @ n; rr = np.sqrt(np.clip((q * q).sum(1) - h * h, 0, None)); d = np.minimum(d, smax(np.abs(h) - .55 - .35 * np.clip(1 - (rr / .75) ** 2, 0, 1), rr - 1.0, .22))
    return d
def shirt_cuff(p):                                                                              # white linen looking out of the sleeve; holds the wrist joint
    z = p[:, 2]; t = np.arctan2(p[:, 0], -p[:, 1]); r = np.hypot(p[:, 0], p[:, 1]); fr = .55 * np.abs(np.sin(5 * t + .6 * np.sin(2 * t))) ** .7 * ss(z, -15, -18.4); d = smax(r - 5.2 - fr - .12 * np.cos(3 * t), np.maximum(z + 12.5, -18.6 - z), .4); return smax(d, -np.maximum(r - 3.95 - fr * .8, z + 16.3), .2)
# ---- hands: palm faces -x (towards the body), thumb in front, fingers down
KN = [((.25, -3.35, -9.9), 1.62), ((.55, -1.15, -10.5), 1.68), ((.35, 1.05, -10.1), 1.6), ((-.15, 3.05, -9.2), 1.42)]
def palm(p, cup=0):
    d = smin(ell(p, (0, 0, -2.2), (2.55, 2.95, 3.8)), bone(p, (0, 0, -1), (0, 0, 4), 2.45, 2.6), 1.2)     # wrist goes up into the cuff
    for i, (k, r) in enumerate(KN): d = smin(d, bone(p, (.1, k[1] * .55, -3.6), k, 1.75, r * .97), .8)
    d = smin(d, bone(p, (-.9, -1.7, -4.4), (-1.5, -3.5, -7.6), 1.85, 1.6), 1.1); d = smin(d, bone(p, (-1.0, 2.2, -4.6), (-1.0, 2.7, -8.2), 1.4, 1.25), 1.0)                      # balls of thumb and little finger
    for k, r in KN: d = smin(d, bone(p, (1.35, k[1] * .5, -4.2), (k[0] + r * .72, k[1], k[2] + .5), .34, .42), .55)    # tendons
    for k, r in KN: d = smin(d, ball(p, (k[0] + .62, k[1], k[2] + .1), r * .72), .5)               # knuckles
    return d
def finger(p, P, R, dors, nail=1.0):
    P = np.array(P); d = chain(p, P, R, .22); t = P[-1] - P[-2]; t /= np.linalg.norm(t); n = dors[-1] - (dors[-1] @ t) * t; n /= np.linalg.norm(n); b = np.cross(t, n)
    for i in range(1, len(P) - 1):                                                              # joints a little thicker, fine creases on the back
        d = smin(d, ball(p, P[i] + dors[i] * .22, R[i] * .92), .3); q = p - np.float32(P[i] + dors[i] * R[i]); ax = (P[i + 1] - P[i - 1]); ax /= np.linalg.norm(ax); s = q @ np.float32(ax); d = d + .085 * (g(s, .13) + g(s - .42, .11) + g(s + .42, .11)) * np.exp(-(ln(q) / 1.0) ** 4)
    c = P[-1] - t * .62 + n * (R[-1] * .66); M = np.stack([b, t, n], 1); q = (p - np.float32(c)) @ np.float32(M); e = np.sqrt((q[:, 0] / (R[-1] * .74)) ** 2 + (np.where(q[:, 1] > 0, q[:, 1] / 1.08, q[:, 1] / 1.0)) ** 2); d = d + .1 * g((e - 1.12) * .8, .11) * (q[:, 2] > -.7)       # groove round the nail
    return smin(d, ell(p, c, (R[-1] * .74, 1.08, .42), M), .06)
def curl(k, L, bend, sp):
    P = [np.array(k)]; D = [np.array([1., 0, 0])]; a = 0
    for l, b in zip(L, bend): a += np.radians(b); v = np.array([-np.sin(a), sp * np.cos(a), -np.cos(a)]); P.append(P[-1] + v * l); D.append(np.array([np.cos(a), 0, -np.sin(a)]))
    return P, D
def hand_open(p):
    d = palm(p)
    for (k, r), L, b, sp in zip(KN, [(3.9, 2.5, 1.75), (4.3, 2.8, 1.85), (4.0, 2.6, 1.8), (3.0, 1.9, 1.5)], [(10, 18, 10), (17, 24, 14), (25, 29, 16), (31, 31, 17)], (-.06, -.02, .03, .09)):
        P, D = curl(k, L, b, sp); f = 1 if r > 1.5 else .86; d = smin(d, finger(p, P, [1.42 * f, 1.2 * f, 1.08 * f, .86 * f], D), .35)
    T = [(-.9, -2.6, -4.8), (-1.7, -4.7, -8.0), (-2.2, -5.7, -10.8), (-2.5, -6.0, -13.0)]; n = np.array([.35, -.93, 0]); return smin(d, finger(p, T, [1.75, 1.42, 1.24, .95], [n] * 4), .55)
HC, HR = (-3.9, -11.3), 2.35                                                                  # sword grip: axis along y through (x, z)
def hand_grip(p):
    d = palm(p)
    for (k, r), f, off in zip(KN, (1, 1, 1, .88), (0, 1, 0, -2)):
        rc = HR + 1.1 * f; A_ = np.radians([24, -48 + off, -122 + off, -178 + off]); P = [np.array(k)] + [np.array([HC[0] + (rc + e) * np.cos(a), k[1] * .92, HC[1] + (rc + e) * np.sin(a)]) for a, e in zip(A_[1:], (.35, .25, 0))]; D = [np.array([np.cos(a), 0, np.sin(a)]) for a in A_]; d = smin(d, finger(p, P, [1.45 * f, 1.25 * f, 1.12 * f, .92 * f], D), .22)
    rc = HR + 1.15; T = [np.array([-.9, -2.4, -5.0]), np.array([-2.0, -4.9, -6.7]), np.array([HC[0] + (rc + .25) * np.cos(2.0), -5.9, HC[1] + (rc + .25) * np.sin(2.0)]), np.array([HC[0] + (rc + .05) * np.cos(2.85), -5.6, HC[1] + (rc + .05) * np.sin(2.85)])]; D = [np.array([0, -.6, .8])] * 2 + [np.array([np.cos(a), -.3, np.sin(a)]) for a in (2.0, 2.85)]
    d = smin(d, finger(p, T, [1.75, 1.45, 1.26, .98], D), .5); return np.maximum(d, HR - .45 - np.hypot(p[:, 0] - HC[0], p[:, 2] - HC[1]))
# ---- thigh: hip at 0, knee at z = -18.5
FT = [(-.7, -9.0, 2.2, 0, .9, 1.0, .5, .5), (.2, -7.6, -1.6, 0, .8, .9, .5, .4), (-1.5, -11.5, 1.6, 0, .9, .9, .5, .5), (.5, -13.2, 1.2, .3, 1.0, .8, .45, .55), (-.4, -15.2, -1.0, 0, 1.1, .7, .4, .55), (2.4, -14.4, 1.2, 0, 1.0, .8, .45, .5), (2.8, -10.5, -1.4, 0, .8, .9, .5, .4), (1.7, -16.0, .8, 0, .9, .7, .4, .4), (3.1, -16.6, -.6, 0, 1.0, .6, .4, .5)]
_side = lambda t, z: -.2 * g(t - np.pi / 2, .03)
def thigh(p): d = tube(p, [-20, -17, -13, -9, -5, 0], [5.0, 5.35, 5.95, 6.6, 6.6, 6.4], FT, extra=_side, cx=[0, 0, 0, .15, .2, .2]); d = smax(d, p[:, 2] - 1.0, 1.2); d = smax(d, -18.0 - p[:, 2], .6); return smin(d, bone(p, (0, 0, -18.5), (0, 0, -25), 5.5, 3.8), .9)
def stripe(p): t = np.arctan2(p[:, 0], -p[:, 1]); d = tube(p, [-20, -17, -13, -9, -5, 0], [5.0, 5.35, 5.95, 6.6, 6.6, 6.4], FT, cx=[0, 0, 0, .15, .2, .2]) - .28; x = (t - np.pi / 2) * 6.4; tw = .12 * np.sin(2.6 * p[:, 2] + 3 * np.sign(x) * np.abs(x)); return np.maximum(np.maximum(smax(smax(d - tw, -(d + 1.3), .1), np.abs(x) - .85, .25), np.abs(p[:, 2] + 9.8) - 6.6), 6.6 - ln(p))
# ---- boot: knee at 0, sole at z = -23.5
FB = [(0, -15.6, 0, .9, 1.4, .7, .45, .55), (.5, -17.0, 1.2, .5, 1.3, .6, .4, .5), (-.5, -14.2, -1.0, .4, 1.2, .8, .5, .4), (3.0, -16.2, .9, 0, 1.1, .7, .45, .5), (2.6, -13.6, -1.2, 0, 1.0, .8, .5, .4), (1.4, -12.0, 1.5, 0, .9, .9, .5, .35), (-1.5, -11.6, 1.6, 0, .9, .9, .5, .35), (.2, -9.8, .8, 0, .9, .8, .5, .3)]
def foot2(x, y, o=0): c = .35 * ss(-y, 2, 11); w = np.interp(y, [-13.6, -12, -9, -5, 0, 3, 5.4], [1.9, 3.3, 4.5, 4.2, 3.6, 3.75, 3.0]); q = np.maximum(np.abs(x - c) - w, 0) ** 1; dy = np.maximum(-13.2 - y, y - 5.4); return smax(np.abs(x - c) - w, dy, 3.4) - o
def upper(p):
    z = p[:, 2]; d = tube(p, [-22, -19, -16, -13, -10, -7, -5], [4.1, 4.2, 4.4, 4.85, 5.3, 5.55, 5.6], FB, cy=[1.0, .9, .5, .2, 0, 0, 0]); d = smax(d, z + 5, .3); f = bone(p, (0, -.5, -17.6), (.3, -8.2, -20.6), 4.1, 3.0); f = smin(f, ell(p, (.35, -8.7, -20.8), (4.3, 5.0, 2.7)), 1.0); f = smin(f, ell(p, (0, 2.0, -19.6), (4.0, 3.7, 4.6)), 1.0)
    f = f + .16 * g(p[:, 1] + 7.6 + .10 * p[:, 0] ** 2 - .5, .14) * (z > -21.6) + .13 * (g(p[:, 1] + 5.0 - .35 * (z + 17), .35) + g(p[:, 1] + 6.4 - .3 * (z + 17), .3)) * (z > -20.6) - .10 * g(p[:, 1] + 5.7 - .35 * (z + 17), .35) * (z > -20.6)
    d = smin(d, f, 1.3); d = d + .18 * g(p[:, 0], .13) * (p[:, 1] > 0) * (z < -7) * (z > -20); return smax(np.maximum(d, -21.7 - z), foot2(p[:, 0], p[:, 1], .15), .5)
def cuffT(p, o=0, th=1.3):                                                                    # wide turned-down top
    z = p[:, 2]; t = np.arctan2(p[:, 0], -p[:, 1]); r = np.hypot(p[:, 0], p[:, 1]); lo = -8.4 - 1.5 * np.cos(t) * (t * 0 + 1) + .3 * np.sin(3 * t); R = 7.6 + .13 * (z + 1) * -1 * .9 + .22 * np.sin(3 * t + 1) + .16 * np.sin(5 * t) - .25 * ss(z, -1.0, 1.2); c = r - R - o; return smax(smax(c, -(c + th + o), .2), np.maximum(z - 1.7 - .6 * np.sin(t) ** 2 + 3.4 * ss(-np.cos(t), .1, 1), lo - z), .5), z - lo
def boot(p):
    z = p[:, 2]; d = np.minimum(upper(p), cuffT(p)[0]); r = np.hypot(p[:, 0], p[:, 1]); d = np.minimum(d, smax(smax(r - 6.6, np.abs(z + 6.2) - 1.1, .4), -9 + 0 * r, .1)); s = foot2(p[:, 0], p[:, 1], .4); sole = smax(s, np.abs(z + 22.35) - .72, .25) + .09 * g(z + 22.1, .1); heel = smax(np.maximum(s + .15, -.6 - p[:, 1]), np.abs(z + 22.8) - .75, .2); front = smax(np.maximum(s + .1, p[:, 1] + 3.4), np.abs(z + 22.8) - .75, .2)
    return np.maximum(np.minimum(np.minimum(d, sole), np.minimum(heel, front)), z * 0 - 9)
def strap(p, o=0): z = p[:, 2]; c = -16.2 + .28 * (p[:, 1] + 1) ; d = upper(p) - .55 - o; return smax(smax(d, -(d + 1.2), .1), np.abs(z - c) - 1.0 - o * .2, .25)
def trimT(p): d, e = cuffT(p, .2, 1.4); return smax(d, np.abs(e * NOW['k'] - .7) - .6, .3)
def buckle(p):                                                                                  # on the outside of the ankle strap
    c = np.float32((4.95, -1.4, -16.3)); q = p - c; f = np.maximum(np.abs(q[:, 1]) - 1.75, np.abs(q[:, 2]) - 1.6); f = smax(f, -(f + .55), .15); d = smax(f, np.abs(q[:, 0] - .15) - .75, .2); return np.minimum(d, np.maximum(np.hypot(q[:, 2], q[:, 0] - .45) - .32, np.abs(q[:, 1]) - 1.5))
def whole(s):                                                                                  # upper arm and forearm as one piece of cloth, around the shoulder
    from frames import arm; A, E, _ = arm(s); M = np.linalg.inv(np.linalg.inv(A) @ E)
    return lambda p: smin(ARM(sleeve)(p), FORE(forearm)((p @ M[:3, :3].T + M[:3, 3]).astype(np.float32)), 1.3)
both_L, both_R = (lambda p: whole('L')(p)), (lambda p: whole('R')(p))
JOBS = dict(pauldron=(pauldron, (-5, -10, -9), (10, 10, 10), .13), band=(band, (-7, -7.5, -11.5), (7.5, 7.5, -6.5), .13), cufftrim=(cuff_trim, (-9, -9, -17), (9, 9, -6), .12, 5), linen=(shirt_cuff, (-7, -7, -19.5), (7, 7, -12), .13),
    open=(hand_open, (-9, -9.5, -21.5), (4, 6, 7), .115), grip=(hand_grip, (-10, -9, -18), (4, 6, 7), .115), sleeve_L=(both_L, (-9, -20, -52), (9, 9, 7.5), .16), sleeve_R=(both_R, (-9, -44, -40), (9, 9, 7.5), .16), stripe=(stripe, (3, -4, -17), (10, 4, -2), .12), boot=(boot, (-10.4, -16, -24.5), (10.4, 10.4, 2.5), .16), strap=(strap, (-7, -8, -20.5), (7, 8, -12), .12), boottrim=(trimT, (-10, -10, -12), (10, 10, -4), .13, 5), bootbuckle=(buckle, (3.5, -4, -18.8), (7, 1.4, -14), .08, 3))
LONG = dict(band=ARM, cufftrim=FORE, linen=FORE, stripe=THIGH, boot=SHIN, strap=SHIN, boottrim=SHIN, bootbuckle=SHIN)
if __name__ == '__main__':
    for n in sys.argv[1:]:
        f, lo, hi, *q = JOBS[n]; W = LONG.get(n); save(n, march(W(f), (*lo[:2], W.up(lo[2])), (*hi[:2], W.up(hi[2])), *q) if W else march(*JOBS[n]))
