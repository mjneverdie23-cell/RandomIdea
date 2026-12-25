"""Small brick engine: x right, y to the back, levels in plates. Every part is kept as cells, studs and stud holes, so overlaps and joints are exact."""
import sys, os, math, random, collections, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'dravens_blade')); from ldraw import info
P = []; OCC = {}; TOP = {}                                                                    # parts; (x, y, level) -> part; stud (x, y, level) -> part
def rotm(r): c, s = round(math.cos(math.radians(r))), round(math.sin(math.radians(r))); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]], float)
_g = {}
def geom(p, r):
    """size in cells, height in plates, studs and holes as cells from the low corner, offset of the part origin (studs)"""
    if (p, r) not in _g:
        i = info(p); b = i['outline'].bounds; R = rotm(r); q = np.array([R @ [x, 0, z] for x in b[::2] for z in b[1::2]]) / 20; lo, hi = q.min(0), q.max(0); lo, hi = np.floor(lo * 2 + .2) / 2, np.ceil(hi * 2 - .2) / 2
        w, d = int(round(hi[0] - lo[0])), int(round(hi[2] - lo[2])); st = [R @ np.array(s) / 20 for s in i['studs']]; S = sorted({(int(math.floor(s[0] - lo[0] + .01)), int(math.floor(s[2] - lo[2] + .01))) for s in st if abs(s[1] * 20 - i['y0']) < .5})
        H = [(a, c) for a in range(w) for c in range(d)]
        if p in ('2449', '3665a', '3665b', '3665'): o = R @ np.array([0, 0, 0.]); H = [(int(math.floor(-lo[0] + .01 - .0)), int(math.floor(-lo[2] + .01)))]
        _g[p, r] = (w, d, max(1, round((i['y1'] - i['y0']) / 8)), S, H, (-lo[0], -lo[2]))
    return _g[p, r]
def add(p, c, x, y, r, l, sec):
    w, d, h, S, H, o = geom(p, r); k = len(P)
    for a in range(w):
        for b in range(d):
            for z in range(l, l + h):
                if (x + a, y + b, z) in OCC: q = P[OCC[x + a, y + b, z]]; raise SystemExit(f'overlap: {p} at {x + a, y + b, z} ({sec}) with {q["p"]} ({q["sec"]})')
    for a in range(w):
        for b in range(d):
            for z in range(l, l + h): OCC[x + a, y + b, z] = k
    for a, b in S: TOP[x + a, y + b, l + h] = k
    P.append(dict(p=p, c=c, x=x, y=y, r=r, l=l, h=h, w=w, d=d, sec=sec, g=sec, holes=[(x + a, y + b) for a, b in H], studs=[(x + a, y + b) for a, b in S], R=rotm(r), t=np.array([(x + o[0]) * 20, -8 * l - info(p)['y1'], (y + o[1]) * 20], float))); return k
PLATE = {(1, 1): '3024', (1, 2): '3023b', (1, 3): '3623', (1, 4): '3710', (1, 6): '3666', (1, 8): '3460', (1, 10): '4477', (2, 2): '3022', (2, 3): '3021', (2, 4): '3020', (2, 6): '3795', (2, 8): '3034', (2, 10): '3832', (2, 12): '2445', (4, 4): '3031', (4, 6): '3032', (4, 8): '3035', (4, 10): '3030', (4, 12): '3029', (6, 6): '3958', (6, 8): '3036', (6, 12): '3028', (6, 16): '3027', (8, 8): '41539', (8, 16): '92438', (16, 16): '91405'}
TILE = {(1, 1): '3070b', (1, 2): '3069b', (1, 3): '63864', (1, 4): '2431', (1, 6): '6636', (2, 2): '3068b', (2, 3): '26603', (2, 4): '87079'}
BRICK = {(1, 1): '3005', (1, 2): '3004', (1, 3): '3622', (1, 4): '3010', (1, 6): '3009', (1, 8): '3008', (2, 2): '3003', (2, 3): '3002', (2, 4): '3001', (2, 6): '2456', (2, 8): '3007'}
GLASS = {(1, 1): '3005', (1, 2): '3065'}
def fill(cells, l, colour, kind, sec, seed=1, big=1.0, bridge=1.4, only=None, along=None):
    """covers cells with parts, large ones first, rewarding parts that reach across joints of the layer below"""
    rng = random.Random(seed); col = {q: (colour(*q) if callable(colour) else colour) for q in cells}; left = set(col); sizes = [(a, b) for s in kind if not only or s in only for a, b in {s, s[::-1]}]
    own = lambda q: TOP.get((q[0], q[1], l)); alt = (l + seed) % 2; order = sorted(left, key=lambda q: (q[1], q[0]) if alt else (q[0], q[1]))
    for q0 in order:
        if q0 not in left: continue
        best = None
        for a, b in sizes:
            cs = [(q0[0] + i, q0[1] + j) for i in range(a) for j in range(b)]
            if any(c not in left or col[c] != col[q0] for c in cs): continue
            n = {own(c) for c in cs} - {None}
            if not n and any(own(c) is not None for c in left if abs(c[0] - q0[0]) + abs(c[1] - q0[1]) == 1): pen = 3
            else: pen = 0
            s = big * (a * b) ** .62 + bridge * max(0, len(n) - 1) ** .7 - pen + rng.random() * .9 + (.6 if along and (a >= b) == (along == 'x') else 0)
            if best is None or s > best[0]: best = (s, a, b, cs)
        _, a, b, cs = best; name = kind[tuple(sorted((a, b)))]
        if info(name)['outline'].bounds[2] * 2 >= info(name)['outline'].bounds[3] * 2: r = 0 if a >= b else 90
        else: r = 90 if a >= b else 0
        add(name, col[q0], q0[0], q0[1], r, l, sec); left -= set(cs)
def rect(x0, y0, x1, y1): return {(x, y) for x in range(x0, x1) for y in range(y0, y1)}
def ring(x0, y0, x1, y1): return rect(x0, y0, x1, y1) - rect(x0 + 1, y0 + 1, x1 - 1, y1 - 1)
def check():
    holes = {(*c, q['l']): i for i, q in enumerate(P) for c in q['holes']}; par = list(range(len(P))); joints = collections.Counter(); clash = []
    def f(a):
        while par[a] != a: par[a] = par[par[a]]; a = par[a]
        return a
    for s, i in TOP.items():
        j = holes.get(s)
        if j is not None: joints[i, j] += 1; par[f(i)] = f(j)
        elif s in OCC: clash.append((i, OCC[s]))
    comp = collections.defaultdict(list); [comp[f(i)].append(i) for i in range(len(P))]; return sorted(comp.values(), key=len, reverse=True), joints, clash
