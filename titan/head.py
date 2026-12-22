"""Samurai helmet and bone face, built in the head's own frame (x to image right, y up, z out of the face)."""
import numpy as np
from math import sin, cos, pi, radians
import body as B, armour as A
def Rx(a): return np.array([[1, 0, 0], [0, cos(a), -sin(a)], [0, sin(a), cos(a)]])
def Ry(a): return np.array([[cos(a), 0, sin(a)], [0, 1, 0], [-sin(a), 0, cos(a)]])
def Rz(a): return np.array([[cos(a), -sin(a), 0], [sin(a), cos(a), 0], [0, 0, 1]])
M = np.stack([B.RIGHT, B.UP, -B.FWD], 1) @ Rz(radians(16)) @ Ry(radians(-28)) @ Rx(radians(18)); C0 = B.at(700, 105, 18.6)
w = lambda p: C0 + np.asarray(p, float) @ M.T
def surf(fn, u, v, t, seed=0, amp=.004):
    """Closed slab between fn(u,v) and the same surface pushed back along its normal by t."""
    U, Vv = np.meshgrid(u, v, indexing="ij"); G = fn(U, Vv); e = 1e-3; N = np.cross(fn(U + e, Vv) - G, fn(U, Vv + e) - G); N /= np.linalg.norm(N, axis=-1)[..., None] + 1e-12
    if (N * G).sum() < 0: N = -N
    n, m = U.shape; top = (G + N * (amp * A.noise(G.reshape(-1, 3) * 4, seed).reshape(n, m))[..., None]).reshape(-1, 3); bot = (G - N * t).reshape(-1, 3); k = n * m
    Q = [(i * m + j, (i + 1) * m + j, (i + 1) * m + j + 1, i * m + j + 1) for i in range(n - 1) for j in range(m - 1)]
    F = Q + [tuple(x + k for x in q[::-1]) for q in Q]
    ring = [i * m for i in range(n)] + [(n - 1) * m + j for j in range(1, m)] + [i * m + m - 1 for i in range(n - 2, -1, -1)] + [j for j in range(m - 2, 0, -1)]
    F += [(ring[(i + 1) % len(ring)], ring[i], ring[i] + k, ring[(i + 1) % len(ring)] + k) for i in range(len(ring))]
    a, b, c = (np.array(top[q]) for q in Q[len(Q) // 2][:3])
    if np.cross(b - a, c - a) @ N.reshape(-1, 3)[Q[len(Q) // 2][0]] < 0: F = [f[::-1] for f in F]
    return np.vstack([top, bot]), F
BROWN = (.21, .135, .095); DARK = (.05, .02, .02); PLUM = (.16, .035, .04)
def parts(res=.02):
    out = []; add = lambda n, VF, c, s=None: out.append((n, w(VF[0]), VF[1], c, s))
    k = lambda a: max(3, int(a / res))
    # dome with raised ribs
    def dome(u, v):
        r = 1 + .022 * np.abs(np.cos(u * 6)) ** 18; return np.stack([.40 * r * np.sin(u) * np.sin(v), .43 * r * np.cos(v), .455 * r * np.cos(u) * np.sin(v)], -1)
    V, F = surf(dome, np.linspace(0, 2 * pi, k(2.6) + 1), np.linspace(.03, 1.75, k(.75)), .05); add("helm_dome", (V, F), BROWN)
    # neck guard: three flaring tiers of blocks
    for i, (y0, r0, y1, r1, f0) in enumerate(((.03, .43, -.16, .62, 42), (-.10, .50, -.33, .71, 46), (-.27, .57, -.52, .80, 50))):
        nb = 14 + 2 * i; A0, A1 = radians(f0), radians(360 - f0); st = (A1 - A0) / nb
        def tier(u, v, d=0): r = r0 + (r1 - r0) * v + .03 * v * v + d; y = y0 + (y1 - y0) * v; return np.stack([r * np.sin(u), y - .0 * u, r * 1.04 * np.cos(u)], -1)
        add(f"guard_back_{i}", surf(lambda u, v: tier(u, v, -.03), np.linspace(A0, A1, 70), np.linspace(-.12, .95, 8), .03), BROWN, .6)
        for j in range(nb):
            for b, (v0, v1) in enumerate(((.0, .46), (.48, .88))):
                red = (i > 0) and b == 0 and j % 2 == (i % 2)
                add(f"guard_{i}", surf(lambda u, v: tier(u, v, -.012 * red), np.linspace(A0 + st * (j + .02), A0 + st * (j + .98), 7), np.linspace(v0, v1, 6), .035, j), (BROWN if j % 4 < 2 else PLUM) if red else A.BONE, .92 + .16 * ((j * 7 + b * 3) % 5) / 5)
        add(f"guard_rim_{i}", surf(lambda u, v: tier(u, v, .02), np.linspace(A0 - .02, A1 + .02, 70), np.linspace(.86, 1.02, 5), .06), A.BONE, 1.12)
    # turned-back wings at the temples
    for s in (-1, 1):
        P = np.array([(-.06, .10), (.06, .15), (.20, .14), (.17, .02), (.08, -.10), (-.04, -.10)]); base = np.array([s * .40, -.02, .22]); ex = np.array([s * .92, .05, -.10]); ey = np.array([-s * .1, 1, .05]); nn = np.cross(ex, ey) * s
        out.append(("helm_wing", *A.plate(P, lambda Q: (w(base + Q[:, :1] * ex + Q[:, 1:] * ey), np.tile(M @ nn, (len(Q), 1))), 1, .02, .05, res, 40 + s, back=.02)[:2], A.BONE, None))
    # brow: thick visor that dips to a point in the middle
    def brow(u, v):
        d = np.exp(-(u / .22) ** 2); top = .10 + .02 * np.cos(u) - .05 * np.abs(u); low = -.06 - .13 * d + .03 * np.abs(u); y = top * (1 - v) + low * v; r = .465 + .075 * v + .035 * d * v
        return np.stack([.93 * r * np.sin(u), y, 1.04 * r * np.cos(u)], -1)
    add("helm_brow", surf(brow, np.linspace(-1.25, 1.25, k(1.3)), np.linspace(0, 1, k(.24)), .05), A.BONE)
    # horns and crest, traced on the picture in a plane that leans back
    def plane(p0, n):
        p0, n = w(p0), M @ A.B.unit(np.array(n, float))
        def f(Q):
            r = (Q[:, :1] - B.W / 2) / B.F * B.RIGHT + (B.H / 2 - Q[:, 1:]) / B.F * B.UP + B.FWD; t = ((p0 - B.EYE) @ n) / (r @ n); return B.EYE + r * t[:, None], np.tile(n, (len(Q), 1))
        return f
    mm = 18.4 / B.F; tr = lambda s: A.trace("H", s)
    for nme, s in (("horn_right", "95,255 240,290 285,285 265,335 310,420 400,520 480,570 520,580 560,640 610,735 530,700 450,690 385,660 300,575 230,440 150,320"),
                   ("horn_left", "685,115 745,65 795,0 815,-90 870,-190 866,-60 855,40 852,110 858,250 838,440 795,530 700,620 640,720 600,735 600,660 645,580 700,490 735,350 745,200 720,140")):
        V, F, sh = A.plate(tr(s), plane((0, .02, .54), (0, .36, 1)), mm, .02, .07, res, 60, back=.04, crest=.45, skirt=.75); out.append((nme, V, F, A.BONE, sh))
    V, F, sh = A.plate(tr("528,440 600,480 625,525 600,610 570,640 510,590 500,530"), plane((0, .10, .57), (0, .3, 1)), mm, .02, .07, res, 61, back=.08, crest=.6, skirt=.75); out.append(("helm_crest", V, F, (.30, .17, .13), sh))
    # flesh of the skull, then the bone mask as a carved height field
    sk = lambda u, v: np.stack([.30 * np.sin(u) * np.sin(v), -.24 + .42 * np.cos(v), .02 + .33 * np.cos(u) * np.sin(v)], -1); add("skull", surf(sk, np.linspace(0, 2 * pi, 60), np.linspace(.02, pi - .02, 40), .02), DARK)
    n, m = 151, 191; t = np.linspace(0, 1, m); s = np.linspace(-1, 1, n); S_, T = np.meshgrid(s, t, indexing="ij")
    half = np.interp(T, [0, .25, .45, .62, .8, .92, 1], [.285, .285, .262, .205, .150, .108, .045]); X = S_ * half; Y = -.06 - .67 * T; ax = np.abs(X); gs = lambda a, c, b: np.exp(-((a - c) / b) ** 2)
    tn = lambda a, c, b: np.clip(1 - np.abs(a - c) / b, 0, 1); st = lambda a: np.clip(a, 0, 1) ** 2 * (3 - 2 * np.clip(a, 0, 1))
    Z = .40 - .75 * ax ** 2 / .30 - .28 * np.clip(ax - .15, 0, 1) - .03 * T
    Z += np.interp(T, [.06, .20, .40, .50, .555, .60], [.02, .05, .105, .125, .06, 0]) * tn(ax, 0, .036 + .055 * T) ** .8                 # sharp nose
    eye = Y + .262 - .42 * ax                                                                                                 # sockets slant down to the nose
    sock = st(tn(ax, .115, .098) * 1.5) * st(tn(eye, 0, .034 + .20 * np.clip(ax - .03, 0, .12)) * 1.5); Z -= .13 * sock
    Z += .045 * tn(eye, .075, .035) * tn(ax, .12, .16)                                                                         # brow ridge
    ch = tn(ax, .175, .085) * tn(Y + .355 - .35 * ax, 0, .075); Z += .085 * ch                                                 # cheekbones
    hol = st(tn(ax, .165 - .10 * (T - .6), .050) * 1.5) * st(tn(T, .66, .20) * 1.6); Z -= .10 * hol                                                       # hollow cheeks
    Z += .045 * st(tn(ax, 0, .15) * 1.6) * st(tn(T, .66, .13) * 1.5) + .075 * st(tn(ax, 0, .10) * 1.8) * st(tn(T, .93, .16) * 1.6)   # muzzle, chin
    mouth = -.482 - .55 * np.clip(ax - .02, 0, 1) + .10 * np.clip(ax - .085, 0, 1); gash = st(tn(Y, mouth, .019 * np.clip((.15 - ax) / .06, .05, 1)) * 1.8) * (ax < .15); Z -= .06 * gash
    seam = [np.abs(ax - (.055 + .16 * (T - .30))) + 9 * ((T < .36) | (T > .56)), np.abs(Y + .60 - .3 * ax) + 9 * (ax > .10)]
    line = np.min(seam, 0); Z -= .020 * gs(line, 0, .0065)                                                                      # joints between bone pieces
    Z += .004 * A.noise(np.stack([X, Y, Z], -1).reshape(-1, 3) * 6, 3).reshape(n, m)
    top = np.stack([X, Y, Z], -1).reshape(-1, 3); bot = np.stack([X * .9, Y * .97 - .01, np.minimum(Z - .06, .30 - ax * .5)], -1).reshape(-1, 3); K = n * m
    Q = [(i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j) for i in range(n - 1) for j in range(m - 1)]; F = Q + [tuple(x + K for x in q[::-1]) for q in Q]
    ring = [i * m for i in range(n)] + [(n - 1) * m + j for j in range(1, m)] + [i * m + m - 1 for i in range(n - 2, -1, -1)] + [j for j in range(m - 2, 0, -1)]; F += [(ring[i], ring[(i + 1) % len(ring)], ring[(i + 1) % len(ring)] + K, ring[i] + K) for i in range(len(ring))]
    shade = np.clip(1 - .93 * sock - .85 * gash - .45 * gs(line, 0, .006) - .80 * hol, .05, 1).ravel(); add("face", (np.vstack([top, bot]), F), A.BONE, np.r_[shade, shade])
    return out
