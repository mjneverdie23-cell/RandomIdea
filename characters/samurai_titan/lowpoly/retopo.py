"""Retopology of the samurai titan. Reads the detailed Sculta scripts, runs lines along each part's surface, cuts them
with flat slices, and writes titan_low.sculta, where Sculta lofts a light, solid, four-sided mesh through the slices."""
import glob, re, numpy as np
from multiprocessing import Pool
from math import pi
unit = lambda v: v / np.linalg.norm(v)
f3 = lambda v: f"{float(v):.3f}".rstrip("0").rstrip(".").replace("-0.000", "0") or "0"
num = lambda v: "0" if f3(v) == "-0" else f3(v)
tup = lambda r: "(" + ", ".join(num(x) for x in r) + ")"
lst = lambda R: "[" + ", ".join(tup(r) for r in R) + "]"
pick = lambda n, k: np.unique(np.linspace(0, n - 1, min(n, k)).round().astype(int))

def slices(P, rows, a, tip):
    """Cut every column of P with planes square to a, one per chosen row. Returns the axes, heights, slices and the misfit."""
    mid = P[len(P) // 2]; x = mid[-1] - mid[0]
    if np.linalg.norm(x) < 1e-6 or abs(unit(x) @ a) > .9: x = mid[len(mid) // 3] - mid[0]
    x = unit(x - a * (x @ a)); M = np.stack([x, np.cross(a, x), a], 1); c0 = P[0].mean(0); Q = (P - c0) @ M
    q = Q.copy()                                          # a column that doubles back is flattened below, and that counts as misfit
    Q[..., 2] = np.maximum.accumulate(Q[..., 2] + np.arange(len(P))[:, None] * 1e-6, axis=0); z = Q[rows, :, 2].mean(1)
    z[0] += tip * (Q[0, :, 2].min() - z[0]); z[-1] += tip * (Q[-1, :, 2].max() - z[-1]); z = np.maximum.accumulate(z + np.arange(len(z)) * 1e-3)
    C = Q.shape[1]; S = np.stack([np.stack([np.interp(z, Q[:, c, 2], Q[:, c, k]) for k in (0, 1)], 1) for c in range(C)], 1); L = np.concatenate([S, np.repeat(z[:, None, None], C, 1)], 2)
    A, B = L[:-1, None], L[1:, None]; D = B - A; t = np.clip(((q[None] - A) * D).sum(-1) / ((D * D).sum(-1) + 1e-12), 0, 1); e = np.linalg.norm(A + D * t[..., None] - q[None], axis=-1).min(0)
    return M, c0, z, S, np.sqrt((e ** 2).mean()) + .3 * e.max()
def loft(name, wrap, P, rows, tol=.022):
    """P[row, column] are points on the detailed surface. Returns the Sculta line and its misfit. Try many slicing directions, keep the closest, add rows if needed."""
    rng = np.random.default_rng(sum(map(ord, name))); base = unit(P[-1].mean(0) - P[0].mean(0)); k = len(rows); best = None
    while True:
        cand = [base] + [unit(base + rng.normal(0, w, 3)) for w in (.1, .2, .35, .5) for _ in range(40)]
        for a in cand + ([best[5]] if best else []):
            for tip in (0, .5):
                r = slices(P, rows, a, tip)
                if (best is None or r[4] < best[4]): best = (*r, a)
        if best[4] < tol or k >= min(len(P), 11): break
        k += 1; rows = pick(len(P), k) if wrap != "flesh" or name.startswith("panel") else np.unique(np.r_[0, 1, 2 + pick(len(P) - 4, k - 4), len(P) - 2, len(P) - 1])
    M, c0, z, S, e, _ = best; area = sum((s[:, 0] * np.roll(s[:, 1], -1) - np.roll(s[:, 0], -1) * s[:, 1]).sum() for s in S)
    if area < 0: S = S[:, ::-1]
    r = np.degrees([np.arctan2(M[2, 1], M[2, 2]), -np.arcsin(np.clip(M[2, 0], -1, 1)), np.arctan2(M[1, 0], M[0, 0])])
    return e, f"{name} = {wrap}(loft([{', '.join(f'({num(v)}, {lst(s)})' for v, s in zip(z, S))}]) | rot{tup(r)} | move{tup(c0)})"

# ---- the detailed macros again, evaluated only where a loop should go
def plate(R, h, d, c=.1, hollow=False):
    """Five columns: two sunk edges, two chamfers and the ridge. Hollow plates get three more behind, so they stay thin."""
    w, e, g = np.array([(0, 0, 1), (c + .02, 1, 0), (.5, 1.22, 0), (.98 - c, 1, 0), (1, 0, 1)] + [(.85, 0, .5), (.5, 0, .5), (.15, 0, .5)] * hollow).T; R = R[:, None]
    return R[..., :3] + (R[..., 3:6] - R[..., :3]) * w[:, None] + R[..., 6:9] * (R[..., 10:11] * h * e[:, None] - d * g[:, None] + R[..., 9:10] * (4 * w * (1 - w))[:, None])
def columns(n):
    """Across a grooved plate: rim, then ridge, groove, ridge ... and rim. Returns the target phase and what each one is."""
    p = [0.0]; t = [0]
    for i in range(n): p += [(i + .5) / n] + ([(i + 1) / n] if i < n - 1 else []); t += [1] + ([2] if i < n - 1 else [])
    return np.array(p + [1.0]), np.array(t + [0])
def bark(R, h, d, n, g, m=48):
    p, t = columns(n); w = np.tile(p, (len(R), 1)); s = R[:, 11:12]
    for _ in range(9): w = np.where(t == 0, p, p - .012 * np.sin(9 * s + 14 * w))
    k = R[:, 10:11]; H = R[:, 9:10] * 4 * w * (1 - w) + k * h * np.minimum(1, 9 * np.minimum(w, 1 - w) + .25) - d * (t == 0) - k * g * (t == 2); R = R[:, None]
    return R[..., :3] + (R[..., 3:6] - R[..., :3]) * w[..., None] + R[..., 6:9] * H[..., None]
def hug(R, h, n, g, m=48):
    p, t = columns(n); w = np.tile(p, (len(R), 1)); s = R[:, 12:13]
    for _ in range(9): w = np.where(t == 0, p, p - .022 * np.sin(5 * s + 13 * w) - .008 * np.sin(11 * s + 29 * w))
    a = R[:, 9:10] + (R[:, 10:11] - R[:, 9:10]) * w; k, e = R[:, 11:12], R[:, 13:14]
    q = 1 + k * h * np.minimum(1, 7 * np.minimum(w, 1 - w) + .35) - .10 * (t == 0) + .02 - e * g * (t == 2) * .9; R = R[:, None]
    return R[..., :3] + (R[..., 3:6] * np.cos(a)[..., None] + R[..., 6:9] * np.sin(a)[..., None]) * q[..., None]
def limb(R, n, tw, a, m=96):
    """Two columns per muscle strand, on its crest and in the crease beside it, so the loops follow the fibres round."""
    s = R[:, 9:10]; j = np.arange(2 * n); th = (j * pi - 2 * tw * s) / n; q = 1 + a * np.minimum(1, 9 * s * (1 - s)) * np.where(j % 2, .55, -.65); R = R[:, None]
    return R[..., :3] + (R[..., 3:6] * np.cos(th)[..., None] + R[..., 6:9] * np.sin(th)[..., None]) * q[..., None]
def panel(R, n, a, m=40):
    j = np.arange(2 * n + 1); w = j / (2 * n); H = R[:, 9:10] * 4 * w * (1 - w) + R[:, 10:11] * a * (j % 2); b = np.array([.85, .5, .15]); Hb = R[:, 9:10] * 4 * b * (1 - b) - .05
    w, H = np.r_[w, b], np.c_[H, Hb]; R = R[:, None]; return R[..., :3] + (R[..., 3:6] - R[..., :3]) * w[:, None] + R[..., 6:9] * H[..., None]
def digit(R, k):
    th = np.arange(k) * 2 * pi / k + pi / k; R = R[:, None]; return R[..., :3] + R[..., 3:6] * np.cos(th)[:, None] + R[..., 6:9] * np.sin(th)[:, None]
def sweep(name, wrap, R, k, n, end):
    r = np.linalg.norm(R[:, 3:6], axis=1).max() * .97 / np.cos(pi / k) ** .5; return 0, f"{name} = {wrap}(sweep(ring({num(r)}, {k}), {lst(R[pick(len(R), n), :3])}, scale_end={end}))"

def part(name, wrap, kind, args):
    R = np.array(args[0], float); rest = args[1:]
    if kind == "plate": return loft(name, wrap, plate(R, *rest, hollow=name.startswith("wrap")), pick(len(R), 5))
    if kind == "hug": return loft(name, wrap, hug(R, *rest), pick(len(R), 6))
    if kind == "bark":
        if name.startswith("hand"): return loft(name, wrap, bark(R, *rest), pick(len(R), 5))
        return loft(name, wrap, plate(R[:, :11], rest[0], rest[1]), pick(len(R), 4))
    if kind == "panel": return loft(name, "flesh", panel(R, *rest), pick(len(R), 8))
    if kind == "digit":
        if name.startswith("finger"): return sweep(name, wrap, R, 6, 6, .75)
        return loft(name, wrap, digit(R, 12 if name.startswith("palm") else 8), pick(len(R), 7))
    if kind == "limb":
        if "hook" in name: return sweep(name, "flesh", R[2:-2], 8, 7, .45)
        n = len(R); return loft(name, "flesh", limb(R, *rest), np.unique(np.r_[0, 1, 2 + pick(n - 4, 7), n - 2, n - 1]))
    if kind == "strap":
        loop = len(args) < 4; P = R[::2] if loop else R[pick(len(R), 8)]; return 0, f"{name} = strap({lst(P)}, {num(args[1])}, {num(args[2])}{'' if loop else ', false'})"
jobs = []
for f in sorted(glob.glob("../[0-9]*.sculta")):
    if "head" in f: continue
    for l in open(f):
        m = re.match(r"([a-z]\w*) = (?:(bone|flesh)\()?(plate|bark|hug|limb|panel|digit|strap|sweep)\((.*)\)$", l.strip())
        if l.startswith("def ") or not m or m[1].endswith("_seam"): continue
        n, w, k, a = m.groups(); a = a[:-1] if w else a
        if k == "sweep": P = np.array(eval(a[a.index(", [") + 2: a.rindex(", scale_end")])); jobs.append(f"{n} = flesh(sweep(ring(0.13, 6), {lst(P[pick(len(P), 6)])}, scale_end=0.6))"); continue
        jobs.append((n, w or "bone", k, eval("(" + a + ",)", {"false": False})))
with Pool(4) as pool: made = iter(pool.starmap(part, [j for j in jobs if type(j) is tuple], 4))
done = [(0, j) if type(j) is str else next(made) for j in jobs]; out = [l for _, l in done]; fits = [(e, l.split(" ")[0]) for e, l in done]

# ---- the head: the same mask script, with fewer columns, rings and rows
head = open(glob.glob("../*_head.sculta")[0]).read(); head = head[head.index("_ax = "):]
def swap(a, b, n=1):
    global head
    assert head.count(a) >= n, a
    head = head.replace(a, b)
swap("(0.04, 0.4, 0), ", ""); swap(", (0.96, 0.4, 0)", ""); swap("sphere(1, segs=40)", "sphere(1, segs=12, rings=8)"); swap("segs=8) | rot(90", "segs=4) | rot(90")
swap("for i in range(48)] for v in [0.10, 0.27, 0.5, 0.75, 1.0, 1.25, 1.5, 1.72]", "for i in range(0, 48, 4)] for v in [0.10, 0.45, 0.85, 1.25, 1.72]")
swap("for i in range(26)]] for v in [0, 0.35, 0.7, 1.0]", "for i in [0, 4, 8, 10, 12.5, 15, 17, 21, 25]]] for v in [0, 0.5, 1.0]")
swap("(b - a) * i / 4", "(b - a) * i / 2", 2); swap("for i in range(5)] for v in [v0, (v0 + v1) / 2, v1]", "for i in range(3)] for v in [v0, v1]")
swap("* i / 60", "* i / 18", 2); swap("for i in range(61)] for v in [v0, (v0 + v1) / 2, v1]", "for i in range(19)] for v in [v0, v1]")
swap("roughness=0.75) | smooth(24)", "roughness=0.75) | smooth(55)")
head = "\n".join(l for l in head.splitlines() if "scratch" not in l and not l.startswith("# cracks"))
L = open("../lib.sculta").read(); keep = "\n".join(l for l in L.splitlines() if re.match(r"def (bone|flesh)\(", l)).replace("smooth(60)", "smooth(24)")
open("titan_low.sculta", "w").write(f"""# Samurai titan, light version. Written by retopo.py. Metres, Z up, he faces -Y.
{keep}
def ring(r, n) = [(r * cos(2 * pi * i / n), r * sin(2 * pi * i / n)) for i in range(n)]
def strap(p, w, h, loop=true) = bone(sweep([(w, h), (0 - w, h), (0 - w, 0 - h), (w, 0 - h)], p, closed=loop))
""" + "\n".join(out) + "\n" + head + "\n"); print(len(out), "body parts written. Loosest fits:", " ".join(f"{n}:{1000 * e:.0f}" for e, n in sorted(fits)[::-1][:8]))
