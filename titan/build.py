"""All parts of the titan as (name, vertices, faces, colour, shade)."""
import numpy as np, body as B, armour as A, head
from math import pi, radians
from mathutils.bvhtree import BVHTree
def seen(P, occl):
    """Share of points that the reference camera sees."""
    k = 0
    for p in P:
        x, y, d = B.pix(p); v = p - B.EYE; L = np.linalg.norm(v); h = occl.ray_cast(B.EYE, v / L)
        k += 0 < x < B.W and 0 < y < B.H and (h[0] is None or h[3] > L - .12)
    return k / len(P)
def grow(P, d):
    """Push an outline out by d pixels, to make up for corner rounding."""
    a, c = np.roll(P, 1, 0), np.roll(P, -1, 0); t = c - a; n = np.stack([t[:, 1], -t[:, 0]], 1) / (np.linalg.norm(t, axis=1)[:, None] + 1e-9)
    x, y = P.T; return P + n * d * np.sign((x * np.roll(y, -1) - np.roll(x, -1) * y).sum())
def hand(name, wrist, d, palm):
    """Clenched fist: d points away from the arm, palm is the side the fingers curl to."""
    d = B.unit(d); palm = B.unit(palm - d * (palm @ d)); s = np.cross(d, palm); out = []
    T = lambda n, R, **k: out.append((n, *B.Tube(n, R, s, ridge=.05, strands=9, seed=len(out), n=26, m=40, **k).mesh(), A.FLESH, None))
    T("hand", [[*(wrist + d * a), x, y] for a, x, y in ((-.15, .26, .24), (.08, .30, .22), (.32, .36, .21), (.50, .34, .17))])
    for i in range(4):
        b = wrist + d * .46 + s * (.27 - .18 * i); r = .098 - .008 * abs(i - 1)
        T("finger", [[*(b + d * a + palm * c), r * q, r * q] for a, c, q in ((-.08, 0, 1), (.10, .04, 1.05), (.17, .20, 1), (.08, .34, .95), (-.08, .36, .85), (-.18, .30, .5))])
        for a, c, q in ((.10, -.03, .11), (.255, .20, .09)): P = A.leaf(.24, .2, 0, "slab"); n = B.unit(-palm if a == .10 else d); u = B.unit(np.cross(s, n)); o = b + d * a + palm * c + n * .035; out.append(("knuckle", *A.plate(P, lambda Q, o=o, u=u, n=n: (o + Q[:, :1] * s * .85 + Q[:, 1:] * u, np.tile(n, (len(Q), 1))), 1, .02, .06, .03, i, back=.05)[:2], A.BONE, None))
    T("thumb", [[*(wrist + s * x + d * a + palm * c), r, r] for x, a, c, r in ((.26, .10, .05, .12), (.36, .25, .20, .11), (.27, .33, .37, .10), (.10, .33, .44, .06))])
    return out
def armour(res):
    out = []
    for i, (n, c, lift, th, s) in enumerate(A.TRACED + A.HOOKS):
        P = A.trace(c, s); P = grow(P, 4.5 if n.startswith("torso") else 3.0); f, m = A.image_map(n, P); hook = i >= len(A.TRACED); V, F, sh = A.plate(P, f, m, lift + .045 * n.startswith("torso"), th * .85, res, i, cracks=0 if hook else 1); out.append(("hook" if hook else "plate_" + n.split()[0], V, F, A.FLESH if hook else A.BONE, sh))
    # spikes at the elbows: solid blades standing up behind the shields
    for P, d, k in (([(1209, 37), (1240, 75), (1275, 115), (1303, 150), (1290, 215), (1255, 215), (1228, 160), (1210, 90), (1200, 52)], 17.25, 1), ([(454, 324), (466, 337), (463, 415), (456, 470), (430, 500), (400, 490), (392, 452), (430, 380)], 19.45, 2)):
        n = -B.FWD; f = lambda Q, d=d: (np.array([B.at(x, y, d) for x, y in Q]), np.tile(n, (len(Q), 1))); V, F, sh = A.plate(np.array(P, float), f, d / B.F, .0, .16, res, 90 + k, back=.16, crest=.6, skirt=.8); out.append(("elbow_spike", V, F, A.BONE, sh))
    V, F, k = [], [], 0
    for t in B.limbs().values(): v, q = t.mesh(); V.append(v); F += [[i + k for i in f] for f in q]; k += len(v)
    occl = BVHTree.FromPolygons(np.vstack(V).tolist(), F); cut = 0
    for i, (n, t, th, L, W, ln, kd, lift, tk) in enumerate(A.hidden()):
        P = A.leaf(L, W, ln, kd) * (1 + .12 * np.random.default_rng(i).normal(size=2)); f = A.tube_map(n, t, th); p, nn = f(P * .8)
        if seen(p + nn * .1, occl) > .12: cut += 1; continue
        V, F, sh = A.plate(P, f, 1, lift, tk, res, 200 + i); out.append(("fill_" + n, V, F, A.BONE, sh))
    for sd, k in (("L", 0), ("R", 1)):       # sabatons: overlapping bands over the foot, heel cap, toe claws
        for j, t in enumerate((.30, .44, .58, .72)): V, F, sh = A.plate(A.leaf(.56, 1.95 - .12 * j, 0, "slab"), A.tube_map("foot" + sd, t, 270), 1, .10 - .015 * j, .12, res, 300 + j + 9 * k); out.append(("fill_foot", V, F, A.BONE, sh))
        T = A.LIMBS["foot" + sd]; V, F, sh = A.plate(A.leaf(.7, 1.6, 0, "slab"), A.tube_map("foot" + sd, .12, 270), 1, .05, .12, res, 320 + k); out.append(("fill_foot", V, F, A.BONE, sh))
        h = T.T[0]; out.append(("heel", *B.Tube("heel", [[*(T.C[0] + h * a + np.array([0, 0, .02])), T.A[2] * q, T.B[2] * q] for a, q in ((-.12, .45), (-.10, .82), (-.02, 1.0), (.14, 1.10), (.30, 1.12))], T.U[0], ridge=.02, strands=5, n=24, m=60).mesh(), A.BONE, 1.0))
        for j in range(4):
            u = (j - 1.5) / 1.5; h = T.T[-3]; h = B.unit(h * (1, 1, 0)); o = T.C[-4] + T.U[-4] * u * .40; o[2] = .17
            out.append(("toe", *B.Tube("toe", [[*(o + h * a), r * 1.1, r] for a, r in ((-.3, .15), (0, .16), (.25, .13), (.42, .05))], T.U[-4], ridge=.0, strands=2, n=20, m=28).mesh(), A.BONE, 1.0))
    print("plates", len(out), "hidden ones dropped because the picture shows that spot:", cut)
    return out
def extras(res):
    L = A.LIMBS; out = []
    out += hand("L", B.at(1484, 730, 17.25), B.at(1520, 792, 17.2) - B.at(1484, 730, 17.25), B.FWD + B.RIGHT); out += hand("R", L["foreR"].C[-2], L["foreR"].T[-1], B.RIGHT + B.FWD * .4)
    return out + head.parts(res)
