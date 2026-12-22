"""Writes the numbered Sculta scripts. Python only finds WHERE things go: it turns outlines traced on the reference
picture into left/right edge points on the posed body. All surfaces are built by the Sculta macros in lib.sculta."""
import bpy, numpy as np, sys, subprocess
from concurrent.futures import ThreadPoolExecutor
from math import pi, radians
from mathutils.bvhtree import BVHTree
import body as B, armour as A
f3 = lambda v: f"{float(v):.3f}".rstrip("0").rstrip(".").replace("-0.000", "0") or "0"
tup = lambda r: "(" + ", ".join(f3(x) for x in r) + ")"
rowtxt = lambda R: "[" + ", ".join(tup(r) for r in R) + "]"
LIB = open("lib.sculta").read()

def grow(P, d):
    """Push an outline out by d pixels, since corner rounding pulls it in."""
    a, c = np.roll(P, 1, 0), np.roll(P, -1, 0); t = c - a; n = np.stack([t[:, 1], -t[:, 0]], 1) / (np.linalg.norm(t, axis=1)[:, None] + 1e-9); x, y = P.T
    return P + n * d * np.sign((x * np.roll(y, -1) - np.roll(x, -1) * y).sum())
def cracks(R, h, c, seed):
    """Thin crack lines that run along a plate, as points on its surface."""
    rng = np.random.default_rng(seed); out = []; mid = (R[:, :3] + R[:, 3:6]) / 2; ln = np.linalg.norm(np.diff(mid, axis=0), axis=1).sum(); wd = np.linalg.norm(R[:, 3:6] - R[:, :3], axis=1); x = np.arange(len(R)) / (len(R) - 1)
    for _ in range(int(np.clip(ln * wd.mean() * 7, 1, 11))):
        L = rng.uniform(.07, .5) * (1 if rng.random() < .5 else .5) / ln; t0 = rng.uniform(.1, max(.12, .88 - L)); w0 = rng.uniform(.18, .82); lean = rng.normal(0, .12); p = []
        for q in np.linspace(0, 1, 6):
            t = min(t0 + L * q, .93); r = np.array([np.interp(t, x, R[:, k]) for k in range(11)]); w = np.clip(w0 + lean * q + rng.normal(0, .006) / max(np.interp(t, x, wd), .05), .15, .85); e = np.interp(w, [c, .5, 1 - c], [1, 1.22, 1]); p.append(r[:3] * (1 - w) + r[3:6] * w + r[6:9] * (r[9] * 4 * w * (1 - w) + r[10] * h * e))
        p = [q for i, q in enumerate(p) if i % 2 == 0] if min(np.linalg.norm(np.diff(p, axis=0), axis=1)) < .035 else p
        if min(np.linalg.norm(np.diff(p, axis=0), axis=1)) > .03: out.append(p)
    return out
def chain(P, n):
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; t = np.linspace(0, s[-1], n); return np.stack([np.interp(t, s, P[:, k]) for k in (0, 1)], 1)
def edges(P, step):
    """Split an outline at its two farthest tips and walk down both sides together."""
    P = np.asarray(P, float); best = None
    for i in range(len(P)):
        for j in range(i + 2, len(P)):
            if len(P) - j + i < 2: continue
            L, R = chain(P[i:j + 1], 41), chain(np.vstack([P[j:], P[:i + 1]])[::-1], 41); ln = lambda C: np.linalg.norm(np.diff(C, axis=0), axis=1).sum()
            M = (L + R) / 2; T = np.gradient(M, axis=0); W = R - L; lean = np.abs((T * W).sum(1)) / (np.linalg.norm(T, axis=1) * np.linalg.norm(W, axis=1) + 1e-9)     # rungs should cross the plate squarely
            sc = ln(M) / (np.linalg.norm(W, axis=1).mean() + 1e-9) * (1 - .8 * lean[4:-4].mean())
            if best is None or sc > best[0]: best = (sc, L, R, ln(M))
    _, L, R, size = best; n = int(np.clip(size / step, 5, 13))
    t = np.r_[.03, np.linspace(0, 1, n)[1:-1], .97]; g = lambda C: np.stack([np.interp(t * 40, range(41), C[:, k]) for k in (0, 1)], 1); return g(L), g(R)
def widen(R, w=.05):
    """Tips must stay wider than the plate is thick, or its two walls would cross."""
    for r in R:
        v = r[3:6] - r[:3]; l = np.linalg.norm(v)
        if l < w: m = (r[:3] + r[3:6]) / 2; v = v / (l + 1e-9); r[:3], r[3:6] = m - v * w / 2, m + v * w / 2
    return R
def rows(P, fmap, lift, step, rng, chip=0.0):
    L, R = edges(P, step); M = (L + R) / 2; W = np.linalg.norm(R - L, axis=1)[:, None]; u = (R - L) / (W + 1e-9)
    L, R = L + u * rng.normal(0, chip, len(L))[:, None] * np.minimum(W, step), R + u * rng.normal(0, chip, len(L))[:, None] * np.minimum(W, step)
    p, _ = fmap(L); q, _ = fmap(R); m, N = fmap(M); mid = (p + q) / 2; b = ((m - mid) * N).sum(1); b = np.clip(b, -.05, .45 * np.linalg.norm(q - p, axis=1)); k = np.ones(len(L)); k[[0, -1]] = 0
    if np.cross(q[len(q) // 2] - p[len(p) // 2], m[-1] - m[0]) @ N[len(N) // 2] > 0: p, q = q, p
    return widen(np.c_[p + N * lift, q + N * lift, N, b, k])
def builds(line):
    """Does Sculta accept this one part in strict mode?"""
    r = subprocess.run(["sculta", "eval", "--strict", "-"], input=LIB + "\n" + line, capture_output=True, text=True); return r.stdout.startswith("OK")
def straight(R, w):
    """Ease a plate: blend each row's direction, bulge and spacing towards its neighbours."""
    R = R.copy()
    for _ in range(w):
        Q = R.copy(); Q[1:-1, :10] = (R[:-2, :10] + 2 * R[1:-1, :10] + R[2:, :10]) / 4; Q[[0, -1], 6:10] = (R[[0, -1], 6:10] + R[[1, -2], 6:10]) / 2; R = Q; R[:, 6:9] /= np.linalg.norm(R[:, 6:9], axis=1)[:, None]
    return widen(R)
def fit(job):
    kind, name, args = job
    if kind == "plate":
        R, h, d, c, wrap, alt = args; txt = lambda R, h, d: f"{name} = {wrap}(plate({rowtxt(R)}, {f3(h)}, {f3(d)}, {f3(c)}))"
        flat = R.copy(); flat[:, 9] = 0; flat[:, 6:9] = B.unit(R[:, 6:9].mean(0)); few = R[np.unique(np.linspace(0, len(R) - 1, max(4, len(R) * 2 // 3)).round().astype(int))]
        tries = [(R, h, d), (straight(R, 1), h, d), (straight(R, 1), h, d * .6), (straight(R, 2), h * .9, d * .4), (straight(R, 4), h * .85, d * .4), (few, h * .85, d * .4), (straight(few, 2), h * .8, d * .3), (straight(few, 5), h * .7, d * .2), (straight(flat, 1), h * .8, d * .3), (straight(flat, 4), h * .7, d * .1), (straight(flat[[0, len(R) // 4, len(R) // 2, 3 * len(R) // 4, -1]], 2), h * .6, .02)]
        if alt is not None: tries = tries[:4] + [(alt, h, d), (straight(alt, 2), h, d * .5), (straight(alt, 5), h * .8, .03)] + tries[4:]
    elif kind == "bark":
        R, h, d, n, g = args; txt = lambda R, h, d, g: f"{name} = bone(bark({rowtxt(R)}, {f3(h)}, {f3(d)}, {n}, {f3(g)}))"
        tries = [(R, h, d, g), (straight(R, 1), h, d, g * .8), (straight(R, 2), h, d * .6, g * .7), (straight(R, 4), h, d * .3, g * .6), (straight(R, 6), h, .02, g * .4), (R[::2] if len(R) % 2 else R, h, .02, g * .4)]
    else: tries = args; txt = lambda l: l
    for i, t in enumerate(tries):
        l = txt(*t) if kind != "text" else t
        if builds(l): return l, i, name, (cracks(t[0], t[1], args[3], sum(map(ord, name))) if kind == "plate" and args[4] == "bone" else [])
    return None, len(tries), name, []
class Script:
    def __init__(s, title): s.t, s.J, s.n = title, [], {}
    def name(s, n): s.n[n] = s.n.get(n, 0) + 1; return f"{n}_{s.n[n]}"
    def plate(s, n, R, h, d=.10, c=.1, wrap="bone", alt=None): s.J.append(("plate", s.name(n), (np.asarray(R, float), h, d, c, wrap, alt)))
    def bark(s, n, R, h, d, k, g): s.J.append(("bark", s.name(n), (np.asarray(R, float), h, d, k, g)))
    def tries(s, n, L): s.J.append(("text", n, L))
    def add(s, *l): s.J += [("raw", "", x) for x in l]
    def save(s, fn):
        todo = [j for j in s.J if j[0] != "raw"]
        with ThreadPoolExecutor(4) as ex: done = iter(list(ex.map(fit, todo)))
        out = []; eased = []; lost = []; ck = []
        for j in s.J:
            if j[0] == "raw": out.append(j[2]); continue
            l, i, n, k = next(done); ck += k
            if l: out.append(l); eased += [f"{n}:{i}"] if i > 1 else []
            else: lost.append(n)
        for g in range(0, len(ck), 60): out.append(f"cracks_{g // 60 + 1} = dark(union([tube(p, r=0.0075) for p in [{', '.join(rowtxt(p) for p in ck[g:g + 60])}]]))")
        open(fn, "w").write(f"# {s.t}\n# Written by trace.py. Metres, Z up, he faces -Y.\n{LIB}\n" + "\n".join(out) + "\n"); print(fn, len(todo), "parts, eased:", " ".join(eased) or "-", "| LOST:", " ".join(lost) or "none")

# ------------------------------------------------------------------ the forearm shields
FW = B.FWD
def kite(rows_, bulge):
    """Shield face as picture points: left edge, right edge, depth of each, bulge towards the viewer."""
    out = []
    for (x0, y0, d0, x1, y1, d1), b in zip(rows_, bulge):
        p, q = B.at(x0, y0, d0), B.at(x1, y1, d1); n = np.cross(q - p, FW); n = np.cross(n, q - p); n = -B.unit(n) if n @ FW > 0 else B.unit(n); out.append([*p, *q, *n, b, 1])
    return np.array(out)
KL = kite([(1322, 146, 17.05, 1346, 140, 17.08), (1250, 205, 17.0, 1395, 180, 17.15), (1190, 282, 16.95, 1455, 252, 17.2), (1222, 355, 16.9, 1508, 330, 17.2), (1260, 442, 16.85, 1552, 425, 17.15), (1303, 528, 16.8, 1580, 512, 17.05),
           (1368, 598, 16.75, 1592, 612, 16.95), (1442, 684, 16.65, 1597, 702, 16.8), (1512, 770, 16.55, 1598, 782, 16.65), (1562, 832, 16.45, 1594, 832, 16.5), (1580, 857, 16.4, 1588, 858, 16.42)], [.02, .22, .42, .5, .52, .5, .42, .3, .16, .05, .01])
KR = kite([(436, 441, 19.35, 447, 441, 19.35), (386, 465, 19.45, 478, 492, 19.25), (344, 542, 19.5, 498, 550, 19.2), (316, 632, 19.45, 480, 622, 19.15), (296, 732, 19.4, 452, 712, 19.1), (292, 822, 19.3, 402, 768, 19.05),
           (295, 885, 19.2, 368, 850, 19.0), (303, 948, 19.1, 356, 935, 18.95), (316, 1012, 19.0, 350, 1005, 18.9), (334, 1080, 18.9, 341, 1082, 18.88)], [.01, .16, .3, .36, .36, .28, .2, .13, .07, .01])
def panel_tree(K):
    G = np.array([[r[:3] * (1 - w) + r[3:6] * w + r[6:9] * r[9] * 4 * w * (1 - w) for w in np.linspace(0, 1, 25)] for r in B.spline(K, 60)]); V = G.reshape(-1, 3)
    return BVHTree.FromPolygons(V.tolist(), [(i * 25 + j, i * 25 + j + 1, (i + 1) * 25 + j + 1, (i + 1) * 25 + j) for i in range(59) for j in range(24)])
A.TREES["shieldL"], A.TREES["shieldR"] = panel_tree(KL), panel_tree(KR)
def lames(sc, n, K, side, back, inward, cuts, h=.09, wrap="bone"):
    """Overlapping side plates that run from the shield's edge back round the arm."""
    R = B.spline(K, 61); o = 3 * side; sgn = 1 if side else -1
    for a, b in cuts:
        t = np.linspace(a, b, 6); q = []
        for k, x in enumerate(t):
            r = R[int(round(x * 60))]; e = r[o:o + 3]; out = B.unit(r[3:6] - r[:3]) * sgn; dp = back * np.sin(pi * np.clip(.12 + .80 * x, 0, 1)) ** .6 * (1 - .35 * (k == 5)); far = e + FW * dp - out * inward * dp; nn = B.unit(out + FW * inward)
            p0, p1 = e - FW * .03, far; q.append([*(p0 + nn * .02), *(p1 + nn * .02), *nn, .10 * dp, 0 if k in (0, 5) else 1])
        sc.plate(n, np.array(q), h, .06, .07, wrap)

# ------------------------------------------------------------------ muscles
def limb_rows(T, n):
    i = np.linspace(0, T.n - 1, n); g = lambda X: np.stack([np.interp(i, range(T.n), X[:, k]) for k in range(X.shape[1])], 1); C, U, V, a, b = g(T.C), g(T.U), g(T.V), g(T.A[:, None])[:, 0], g(T.B[:, None])[:, 0]; s = np.linspace(0, 1, n)
    R = np.c_[C, U * a[:, None], V * b[:, None], s]; out = []                     # rounded ends
    for sg, r, t, w in ((-1, R[0], T.T[0], a[0]), (1, R[-1], T.T[-1], a[-1])):
        caps = [[*(r[:3] + sg * t * w * .55 * np.sin(x)), *(r[3:9] * max(np.cos(x), .16)), r[9]] for x in (.55, 1.05, 1.45)]; out.append(caps)
    return np.vstack([out[0][::-1], R, out[1]])

# ------------------------------------------------------------------ write the scripts
def main():
    rng = np.random.default_rng(4); L = B.limbs(); SC = {}
    # muscles
    names = [n for n in L if not n.startswith("shield")]; strands = dict(torso=20, neck=11, thighL=13, thighR=13)
    for g in range(0, len(names), 3):
        s = Script("Muscles: " + ", ".join(names[g:g + 3])); SC[f"muscle_{g // 3 + 1}"] = s
        for n in names[g:g + 3]: T = L[n]; s.tries(n, [f"muscle_{n} = limb({rowtxt(limb_rows(T, k))}, {strands.get(n, 10)}, {f3(3 * T.twist)}, {a})" for k, a in (((20, .06), (14, .05)) if n == "torso" else ((11, .085), (9, .075), (7, .06), (6, .05), (5, .04)))]); e = limb_rows(T, 7); s.add(f"plug_{n} = flesh(union([sphere(1, segs=16) | scale({f3(max(np.linalg.norm(e[0, 3:6]), np.linalg.norm(e[0, 6:9])) * 1.15)}) | move{tup(e[0, :3] + (e[1, :3] - e[0, :3]) * 1.2)}, sphere(1, segs=16) | scale({f3(max(np.linalg.norm(e[-1, 3:6]), np.linalg.norm(e[-1, 6:9])) * 1.15)}) | move{tup(e[-1, :3] + (e[-2, :3] - e[-1, :3]) * 1.2)}]))")
    # traced armour
    grp = {"torso": "torso", "trapL": "shoulders", "shoulderL": "shoulders", "shoulderR": "shoulders", "upperL": "arms", "upperR": "arms", "foreL": "arms", "foreR": "arms", "shieldL": "shields", "shieldR": "shields", "thighL": "legs", "thighR": "legs"}
    for g, t in (("torso", "Chest, belly and back armour"), ("shoulders", "Shoulder armour"), ("arms", "Arm armour"), ("shields", "Kite shields fused to the forearms"), ("legs", "Leg and foot armour")): SC[g] = Script(t)
    sh = SC["shields"]
    for n, K, c in (("panel_left", KL, 9), ("panel_right", KR, 7)): sh.tries(n, [f"{n} = panel({rowtxt(B.spline(K[u:len(K) - u], r))}, {c}, {a}, {m})" for K in [np.c_[K[:, :10], np.clip(np.linalg.norm(K[:, 3:6] - K[:, :3], axis=1) / 1.2, .1, 1)]] for u in (0, 1) for r, a, m in ((14, .07, 40), (11, .06, 40), (11, .06, 28), (9, .05, 28), (7, .04, 20))])
    for i, (n, c, lift, th, o) in enumerate(A.TRACED):
        k = n.split()[0]; P = grow(A.trace(c, o), 5 if k == "torso" else 2 if k.startswith("shield") else 3.5); hook = i >= len(A.TRACED)
        f, m = A.image_map(n, A.chaikin(P)); st = .22 / m if k != "torso" else .19 / m
        if k.startswith("shield"): R = rows(P, f, .03, .30 / m, rng, .02); sh.plate("frame_" + k[-1].lower(), R, .13, .06, .13)
        else: R = rows(P, f, lift + .02, st, rng, .05); g = lambda Q, M=f(P.mean(0)[None])[0][0]: (np.array([B.at(*q, B.pix(M)[2]) for q in Q]), np.tile(-B.FWD, (len(Q), 1))); SC[grp[k]].plate("plate_" + k.lower(), R, th * .62, .12 + lift * .7, .10, "bone", rows(P, g, lift + .06, st, rng))
    # side plates: the shields wrap round the forearms like a gauntlet
    lames(sh, "wrap_l_out", KL, 1, 1.25, .22, ((.10, .42),)); lames(sh, "wrap_l_out", KL, 1, 1.25, .08, ((.36, .70),)); lames(sh, "wrap_l_out", KL, 1, 1.25, -.10, ((.64, .98),)); lames(sh, "wrap_l_in", KL, 0, .62, -.25, ((.50, .74),)); lames(sh, "wrap_l_in", KL, 0, .30, -.30, ((.70, .96),))
    lames(sh, "wrap_r_out", KR, 0, 1.15, .22, ((.08, .40),)); lames(sh, "wrap_r_out", KR, 0, 1.15, .10, ((.34, .68),)); lames(sh, "wrap_r_out", KR, 0, 1.15, -.08, ((.62, .97),))
    for P, d, n in (([(1209, 37), (1240, 75), (1275, 115), (1303, 150), (1300, 235), (1255, 235), (1228, 160), (1210, 90), (1200, 52)], 17.05, "spike_l"), ([(454, 324), (466, 337), (463, 415), (456, 490), (430, 530), (400, 510), (392, 452), (430, 380)], 19.5, "spike_r")):
        f = lambda Q, d=d: (np.array([B.at(x, y, d) for x, y in Q]), np.tile(-FW, (len(Q), 1))); sh.plate(n, rows(np.array(P, float), f, 0, 40, rng), .12, .16, .3)
    # places the picture does not show
    import hidden
    hidden.add(SC, rows, rng, L, Script, limb_rows, rowtxt)
    # head
    import head as H
    M = H.M; ay = -np.arcsin(M[2, 0]); ax = np.arctan2(M[2, 1], M[2, 2]); az = np.arctan2(M[1, 0], M[0, 0]); h = Script("Samurai helmet and mask"); SC["head"] = h
    h.add(f"_ax = {np.degrees(ax):.3f}\n_ay = {np.degrees(ay):.3f}\n_az = {np.degrees(az):.3f}\n_hx = {H.C0[0]:.4f}\n_hy = {H.C0[1]:.4f}\n_hz = {H.C0[2]:.4f}")
    for n, o in (("_horn_a", "95,255 240,290 285,285 265,335 310,420 400,520 480,570 520,580 560,640 610,735 530,700 450,690 385,660 300,575 230,440 150,320"), ("_horn_b", "685,115 745,65 795,0 815,-90 870,-190 866,-60 855,40 852,110 858,250 838,440 795,530 700,620 640,720 600,735 600,660 645,580 700,490 735,350 745,200 720,140")):
        Lp, Rp = edges(A.trace("H", o), 14); loc = lambda Q: (H.plane_points(Q, (0, .02, .54), (0, .36, 1)) - H.C0) @ M; p, q = loc(Lp), loc(Rp); nn = B.unit(np.array([0, .36, 1.0])); k = np.ones(len(p)); k[0] = 0
        h.add(f"{n} = {rowtxt(np.c_[p, q, np.tile(nn, (len(p), 1)), k])}")
    h.add(open("mask.sculta").read())
    order = [f"muscle_{i}" for i in range(1, 10)] + ["torso", "shoulders", "arms", "shields", "legs", "feet", "hands", "head"]
    import glob, os
    for f in glob.glob("[0-9][0-9]_*.sculta"): os.remove(f)
    for i, n in enumerate([o for o in order if o in SC]): SC[n].save(f"{i + 1:02d}_{n}.sculta")
main()
