"""Covers a target shape with real LEGO parts (CP-SAT). Grid unit: 1 stud; x right, y down the page (LDraw x and minus z)."""
import numpy as np, math, functools
from shapely import affinity, contains_xy
from shapely.geometry import Polygon, Point
from ortools.sat.python import cp_model
from ldraw import info
VER = 6; R = 6; X0, X1, Y0, Y1 = -20, 20, -56, 10; W, H = (X1 - X0) * R, (Y1 - Y0) * R
gx, gy = np.meshgrid(X0 + (np.arange(W) + .5) / R, Y0 + (np.arange(H) + .5) / R)
def mask(poly, buf=0): return contains_xy(poly.buffer(buf) if buf else poly, gx, gy)
@functools.lru_cache(None)
def shape(part, rot):
    """outline and studs in studs, turned; 'fix' = offset that puts stud centres on half numbers"""
    i = info(part); o = affinity.scale(i['outline'], .05, -.05, origin=(0, 0)); o = affinity.rotate(o, rot, origin=(0, 0)); a = math.radians(rot); c, s = round(math.cos(a)), round(math.sin(a))
    st = [((c * x + s * z) / 20, (s * x - c * z) / 20) for x, _, z in i['studs']]
    if st and part != '15573': fx, fy = (.5 - st[0][0]) % 1, (.5 - st[0][1]) % 1
    else: b = o.bounds; fx, fy = (-math.floor(b[0] + .3)) % 1 if 0 else (round(2 * b[0]) / 2) % 1, (round(2 * b[1]) / 2) % 1
    return o, st, (round(fx * 2) / 2 % 1, round(fy * 2) / 2 % 1), (i['y1'] - i['y0']) / 8
dk = [(dx, dy) for dx in range(R) for dy in range(R) if math.hypot((dx + .5) / R - .5, (dy + .5) / R - .5) < .29]
@functools.lru_cache(None)
def local(part, rot):
    """pixel offsets covered, cells whose stud area is fully covered, cells only partly covered; relative to integer anchor"""
    o, st, f, _ = shape(part, rot); o = affinity.translate(o, *f)
    if part in ('3680', '3679', '2412b', '4589'): o = Polygon(o.convex_hull.exterior) if part == '2412b' else o.envelope      # ribs and holes do not matter for gripping studs
    b = o.bounds; x0, y0, x1, y1 = [math.floor(b[0] - .01), math.floor(b[1] - .01), math.ceil(b[2] + .01), math.ceil(b[3] + .01)]
    xs, ys = np.arange(x0 * R, x1 * R), np.arange(y0 * R, y1 * R); X, Y = np.meshgrid((xs + .5) / R, (ys + .5) / R); m = contains_xy(o.buffer(-.012), X, Y)
    px = np.argwhere(m); px = np.c_[xs[px[:, 1]], ys[px[:, 0]]]; S = set(map(tuple, px)); full, part_ = [], []
    for cx in range(x0, x1):
        for cy in range(y0, y1):
            n = sum((cx * R + dx, cy * R + dy) in S for dx, dy in dk)
            if n >= len(dk) - 1: full.append((cx, cy))
            elif o.distance(Point(cx + .5, cy + .5)) < .27: part_.append((cx, cy))
    return px, full, part_, [(math.floor(a + f[0]), math.floor(b_ + f[1])) for a, b_ in st]
def rots(part):
    o, st, f, _ = shape(part, 0); out = []
    for r in (0, 90, 180, 270):
        s = shape(part, r)[0]
        if not any(s.symmetric_difference(shape(part, q)[0]).area < .02 for q in out): out.append(r)
    return out
def cover(target, parts, labels=None, below=None, owner=None, out_w=1.3, cost=.25, bridge=.12, max_out=.5, secs=25, blocked=None, need_full=False, costs={}, seed=1, min_studs=1, log='', must=()):
    """target: bool image to cover. labels: int image, 0 = free; one part may not touch two labels. below: set of cells with a stud underneath.
    owner: cell -> part index of the layer below (reward for bridging). blocked: image that must stay free. Returns [(part, x, y, rot, cells)]"""
    T = target; m = cp_model.CpModel(); C, ob = [], []; tint = np.zeros((H + 1, W + 1)); near = T
    tc = []; cand = []; ij = np.argwhere(T); lo, hi = ij.min(0) // R, ij.max(0) // R + 1
    for p in parts:
        for r in rots(p):
            px, full, pt, st = local(p, r); n = len(px); wedge = n < R * R * len(full) * .985 or bool(pt)
            for ax in range(X0 + lo[1] - 6, X0 + hi[1] + 7):
                for ay in range(Y0 + lo[0] - 6, Y0 + hi[0] + 7):
                    u, v = px[:, 0] + (ax - X0) * R, px[:, 1] + (ay - Y0) * R
                    if u.min() < 0 or v.min() < 0 or u.max() >= W or v.max() >= H: continue
                    inn = int(T[v, u].sum()); o = n - inn
                    if o > max_out * R * R * (1 if wedge else .7) or inn < .5 * n or (need_full and o): continue
                    if blocked is not None and blocked[v, u].any(): continue
                    if labels is not None:
                        l = labels[v, u]; l = l[l > 0]
                        if len(l) and (l != l[0]).any(): continue
                    fc = [(ax + a, ay + b) for a, b in full]; br = 0
                    if below is not None:
                        if any((ax + a, ay + b) in below for a, b in pt): continue
                        k = [c for c in fc if c in below]
                        if len(k) < min(min_studs, len(fc)): continue
                        if owner: br = len({owner[c] for c in k}) - 1
                    if wedge and inn == n and o == 0:
                        x_, y_ = np.meshgrid(range(u.min(), u.max() + 1), range(v.min(), v.max() + 1))
                        if T[y_, x_].all(): continue
                    cand.append((p, r, ax, ay, u, v, inn, o, br, fc))
    val = [int(round(100 * (inn / R / R - out_w * o / R / R - costs.get(p, cost) + bridge * br))) for p, r, ax, ay, u, v, inn, o, br, fc in cand]
    keep = [k for k in range(len(cand)) if val[k] > (-60 if must else 0)]; cand = [cand[k] for k in keep]; val = [val[k] for k in keep]; cell = {}
    for k, c in enumerate(cand):
        for q in (c[5] * W + c[4]).tolist(): cell.setdefault((q // W // R, q % W // R), {}).setdefault(q, []).append(k)
    x = [m.NewBoolVar(str(k)) for k in range(len(cand))]; rules = set()
    for px_ in cell.values():                                            # per stud cell keep only the largest conflict sets
        ss = sorted({frozenset(v) for v in px_.values()}, key=len, reverse=True); mx = []
        for f in ss:
            if len(f) > 1 and not any(f <= g for g in mx): mx.append(f)
        rules |= set(mx)
    for f in rules: m.AddAtMostOne([x[k] for k in f])
    for isl in must:                                                     # every loose island must be tied to something outside it
        ks = [k for k, c in enumerate(cand) if len({owner[q] in isl for q in c[9] if q in below}) == 2]
        if ks: m.AddBoolOr([x[k] for k in ks])
        else: print('   cannot tie an island', len(isl))
    seen = rules; used = np.zeros(W * H, bool)                           # greedy start
    for k in sorted(range(len(cand)), key=lambda k: -val[k] / len(cand[k][4]) - .002 * len(cand[k][4]) ** .5):
        q = cand[k][5] * W + cand[k][4]; ok = not used[q].any(); m.AddHint(x[k], ok)
        if ok: used[q] = True
    m.Maximize(sum(a * b for a, b in zip(val, x))); s = cp_model.CpSolver(); s.parameters.max_time_in_seconds = secs; s.parameters.num_workers = 4; s.parameters.random_seed = seed; s.parameters.relative_gap_limit = .004
    st = s.Solve(m); out = []
    if st not in (cp_model.OPTIMAL, cp_model.FEASIBLE): raise SystemExit(log + ': no layout found')
    for k, c in enumerate(cand):
        if s.Value(x[k]): f = shape(c[0], c[1])[2]; out.append((c[0], c[2] + f[0], c[3] + f[1], c[1], c[9]))
    cov = sum(cand[k][6] for k in range(len(cand)) if s.Value(x[k])) / T.sum(); print(f'{log}: {len(cand)} options, {len(seen)} rules, {s.StatusName(st)}, {len(out)} parts, covers {cov * 100:.1f}%, value {s.ObjectiveValue():.0f}/{s.BestObjectiveBound():.0f}, {s.WallTime():.0f}s', flush=True)
    return out
