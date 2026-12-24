"""Lays out the whole set from the traced shape. Levels are plates (8 LDU), 0 = table side. Writes out/model.pkl (list of placed parts)."""
import pickle, hashlib, os, sys, math, numpy as np, shape as h
from multiprocessing import Pool
from shapely import affinity
from shapely.geometry import Polygon, Point, LineString, box
from shapely.ops import unary_union
import solve as S
from solve import R, mask, shape, local, cover, X0, Y0, W, H
BLACK, WHITE, LBG, DBG = 0, 15, 71, 72
PL = '3024 3023b 3623 3710 3666 3460 3022 3021 3020 3795 3034 3031 3032 3035 2420'.split(); PS = '3024 3023b 3623 3710 3666 3022 3021 3020 3795 3034 3031 2420'.split()
WE = '43722 43723 41769 41770 54383 54384 50304 50305 47397 47398 24307 24299 26601 2450 30503 51739'.split()
g = lambda q: Polygon([((x - 630) / h.U, (y - 1430) / h.U) for x, y in q]).buffer(0)
O, CORE, SHAFT, STRAP = g(h.outline), g(h.core), g(h.shaft), g(h.strap)
NOTCH = unary_union([box(-5, y, -3, y + 1) for y in range(-23, -10, 2)])                      # saw teeth down the back of the handle
SHAFT = SHAFT.union(box(-4, -23.9, 0, -5)).union(box(-4, -8, 1, -5)).difference(box(1, -8, 9, -5)).difference(NOTCH).buffer(0); HUB = unary_union([box(-11, -39, -9, -36), box(-9, -34, -7, -31), box(-7, -29, -5, -26)])                         # black blocks the feathers grow out of
O = unary_union([HUB, O.difference(box(-4.5, -23, -3, -4)), SHAFT, STRAP]).difference(NOTCH).buffer(0)
CORE = CORE.difference(unary_union([SHAFT, STRAP, HUB])).buffer(0); STEEL = O.difference(unary_union([CORE, SHAFT, STRAP, HUB]).buffer(.02))
C0 = Point(0, 0); WEDGE = Polygon([(0, 0)] + [(20 * math.cos(math.radians(a)), 20 * math.sin(math.radians(a))) for a in np.linspace(*h.RING['gap'], 10)])
ann = lambda a, b: C0.buffer(b, 32).difference(C0.buffer(a, 32)).difference(WEDGE)
SPIKES = [(4, -5, -51), (6, 0, 0), (4, 5, 27)]
M = []; G = {}                                                                                        # placed parts: dict(p, c, x, y, r, l, g)
def put(p, c, x, y, r, l, g_): M.append(dict(p=p, c=c, x=x, y=y, r=r, l=l, g=g_)); return M[-1]
def cells(q): a, f = shape(q['p'], q['r'])[2]; return [(int(q['x'] - a) + i, int(q['y'] - f) + j) for i, j in local(q['p'], q['r'])[1]]
def studs(q):
    if q['p'] == '6091': return []
    a, f = shape(q['p'], q['r'])[2]; return [(int(q['x'] - a) + i, int(q['y'] - f) + j) for i, j in local(q['p'], q['r'])[3]]
def poly(q):                                                                                  # outline on the page, groups (feathers, spikes) turned and moved into place
    o = affinity.translate(shape(q['p'], q['r'])[0], q['x'], q['y']); t = G.get(q['g'])
    return affinity.translate(affinity.rotate(o, t[0], origin=(0, 0)), t[1], t[2]) if t else o
def hgt(q): return max(1, round(shape(q['p'], q['r'])[3]))
def top_studs(l):                                                                             # studs that stick up into level l
    d = {}
    for i, q in enumerate(M):
        if q['l'] + hgt(q) == l and q['g'] not in G:
            for c in studs(q): d[c] = i
    return d
def _job(a): return cover(*a[0], **a[1])
def islands(l):
    """lumps of parts up to level l (this group of levels only) that hang together by studs; biggest first"""
    ids = [i for i, q in enumerate(M) if q['l'] <= l]; par = {i: i for i in ids}
    def f(a):
        while par[a] != a: a = par[a]
        return a
    for k in range(1, l + 1):
        t = top_studs(k)
        for i in ids:
            if M[i]['l'] == k:
                for c in cells(M[i]):
                    if c in t: par[f(i)] = f(t[c])
    d = {}; [d.setdefault(f(i), set()).add(i) for i in ids]; return sorted(d.values(), key=len, reverse=True)
def layer(l, target, parts, colour, grp, cuts=(), labels=None, secs=14, tie=False, **kw):
    """solve one level, cut into bands that run at the same time; answers are remembered in out/cache"""
    own = top_studs(l) if l else None; T = mask(target); blk = np.zeros_like(T)
    for q in M:
        if q['l'] <= l < q['l'] + hgt(q): blk |= mask(poly(q), .01)
    T &= ~blk; ys = [Y0] + list(cuts) + [10]; must = [set() for _ in ys]; n0 = len(M); os.makedirs('out/cache', exist_ok=True)
    for rnd in range(6 if tie else 1):
        jobs = []
        for n, (a, b) in enumerate(zip(ys[:-1], ys[1:])):
            t = np.zeros_like(T); i, j = int((a - Y0) * R), int((b - Y0) * R); t[i:j] = T[i:j]
            if t.sum() < 8: continue
            o = blk.copy(); o[:i] = True; o[j:] = True; ms = sorted(sorted(s) for s in must[n])
            jobs.append(((t, parts), dict(labels=labels, below=set(own) if own is not None else None, owner=own, blocked=o, secs=secs, must=ms, log=f'level {l} {grp} rows {a}..{b}' + (f' ties {len(ms)}' if ms else ''), **kw)))
        res = []; todo = []
        for j in jobs:
            k = hashlib.md5(pickle.dumps((j[0][0].tobytes(), parts, None if labels is None else labels.tobytes(), sorted(own.items()) if own else 0, j[1]['blocked'].tobytes(), j[1]['must'], secs, sorted(kw.items()), S.VER))).hexdigest(); f = f'out/cache/{k}'; res.append(f)
            if not os.path.exists(f): todo.append((j, f))
        if todo:
            with Pool(4) as p:
                for (j, f), r in zip(todo, p.imap(_job, [j for j, f in todo])): pickle.dump(r, open(f, 'wb'))
        del M[n0:]
        for f in res:
            for p, x, y, r, fc in pickle.load(open(f, 'rb')): put(p, colour(dict(p=p, x=x, y=y, r=r, g=grp)) if callable(colour) else colour, x, y, r, l, grp)
        if not tie: return
        new = 0
        for isl in islands(l)[1:]:
            low = frozenset(i for i in isl if i < n0 and M[i]['g'] == grp and any(own.get(c) == i for c in studs(M[i])))
            if not low: continue
            cy = [c[1] for i in low for c in studs(M[i])]
            for n, (a, b) in enumerate(zip(ys[:-1], ys[1:])):
                if a <= np.median(cy) < b and low not in must[n]: must[n].add(low); new += 1
        if not new: return
def share(q, a): return poly(q).intersection(a).area
TILE = {(1, 1): '3070b', (1, 2): '3069b', (1, 3): '63864', (1, 4): '2431', (1, 6): '6636', (2, 2): '3068b', (2, 3): '26603', (2, 4): '87079'}
def tiles(col, l, grp, sizes=((1, 1), (1, 2), (1, 3), (1, 4), (2, 2)), seed=1, table=TILE, flat_cost=1.0, h1=1):
    """cover coloured cells with tiles, as few as possible with the sizes allowed"""
    from ortools.sat.python import cp_model
    m = cp_model.CpModel(); at = {}; cand = []; rng = np.random.default_rng(seed)
    for (x, y), c in col.items():
        for a, b in {s for s in sizes} | {(b, a) for a, b in sizes}:
            cs = [(x + i, y + j) for i in range(a) for j in range(b)]
            if all(col.get(q) == c for q in cs): v = m.NewBoolVar(''); cand.append((v, a, b, x, y, c)); [at.setdefault(q, []).append(v) for q in cs]
    for q in col: m.AddExactlyOne(at[q])
    m.Minimize(sum(int(100 + rng.integers(0, 9)) * v for v, *_ in cand)); s = cp_model.CpSolver(); s.parameters.max_time_in_seconds = 6; s.parameters.num_workers = 4; s.parameters.random_seed = 1; s.Solve(m)
    for v, a, b, x, y, c in cand:
        if s.Value(v): r = 0 if a >= b else 90; put(table[tuple(sorted((a, b)))], c, x + a / 2, y + b / 2, r, l, grp)
