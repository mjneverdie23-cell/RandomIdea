"""The parts that are not skin: teeth, claws, horns, spikes, plates, hooves, eyes, tongues, wing bones and wing skins. Their own formulas give the
grid of every piece; it is thinned along its own rows and columns, so the edges run round and along each piece. Four-sided faces only."""
import os, re, sys, glob, numpy as np; from cage import unit, volume
def grids(A):
    """name -> (material, [grid[rows, columns, 3], closed ring?, thickness]) of every piece in the scripts that hold small parts."""
    p = A.p; G0, I0 = p._grid, p.E['inst']
    def _grid(px, py, pz, cap, wrap=True): m = G0(px, py, pz, cap, wrap); n = np.broadcast_shapes(np.shape(px), np.shape(py), np.shape(pz)); m.gr = [(0, *n, wrap)]; return m
    def inst(m, at, *a, **k): o = I0(m, at, *a, **k); o.gr = [(q + i * len(m.v), r, c, w) for i in range(len(at)) for q, r, c, w in m.gr] if hasattr(m, 'gr') else []; return o
    p._grid = _grid; p.E['inst'] = inst; out = {}
    for f in sorted(glob.glob(A.dir + '/1[0-9]_*.sculta')):
        n = os.path.basename(f)[:-7]; t = open(f).read()
        if re.search(r'mat\("(mud|stone|fern|water|paving|steel|red)|limbskin', t): continue
        w = re.search(r'^# with: (.*)', t, re.M); w = w[1].split() if w else []; first = [x for x in w if x in 'fore hind wing trunk spine body beam skull digits leg foot plates'.split()]; g = p.load([f'{A.dir}/{x}.sculta' for x in ['lib', *first, n, *[x for x in w if x not in first]]], Q=1.0)
        for k, m in g.items():
            if isinstance(m, p.Mesh) and not k.startswith('_') and getattr(m, 'gr', None): out[n + '|' + k] = m
    return out
def even(x, lo, hi): return int(np.clip(2 * round(x / 2), lo, hi))
def pick(d, n): c = np.r_[0, np.cumsum(d)]; k = np.unique(np.round(np.interp(np.linspace(0, c[-1], n), c, np.arange(len(c)))).astype(int)); return k
def tube(G, K=None, R=None, fine=1.):
    """Closed ring grid -> points, faces, row and column of every corner. Both ends close with four-sided faces round one point."""
    n, m = G.shape[:2]; g = np.linalg.norm(np.diff(G, axis=1, append=G[:, :1]), axis=2).sum(1); pole = [np.ptp(G[k], 0).max() < .25 * g.max() / np.pi for k in (0, -1)]
    a, b = 0, n - 1; tip = [G[0].mean(0), G[-1].mean(0)]
    while pole[0] and g[a] < .16 * g.max() and a < n - 3: a += 1
    while pole[1] and g[b] < .16 * g.max() and b > a + 2: b -= 1
    H = G[a:b + 1]; g = g[a:b + 1]; along = np.linalg.norm(np.diff(H, axis=0), axis=2).mean(1); K = K or even(2.1 * np.sqrt(g.max()) * fine, 6, 14); R = R or int(np.clip(round(along.sum() / (1.6 * g.mean() / K) * fine) + 1, 3, 16))
    r = pick(along + .02 * g.max() / len(g), R); c = (np.arange(K) * m / K).astype(int); C = H[r].mean(1, keepdims=True); t = 2 * np.pi / K; P = C + (H[r][:, c] - C) * np.sqrt(t / np.sin(t)); R = len(r)
    V = np.r_[P.reshape(-1, 3), tip]; ids = np.arange(R * K).reshape(R, K); F, RC = [], []; q = np.arange(K)
    for i in range(R - 1): F.append(np.stack([ids[i], ids[i, (q + 1) % K], ids[i + 1, (q + 1) % K], ids[i + 1]], 1)); RC.append(np.stack([np.stack([0 * q + i, q], 1), np.stack([0 * q + i, q + 1], 1), np.stack([0 * q + i + 1, q + 1], 1), np.stack([0 * q + i + 1, q], 1)], 1))
    q = np.arange(0, K, 2)
    for i, o, z in ((0, -1, R * K), (R - 1, R, R * K + 1)): f = [np.full(K // 2, z), ids[i, (q + 2) % K], ids[i, q + 1], ids[i, q]]; rc = [np.stack([0 * q + o, q + 1], 1), np.stack([0 * q + i, q + 2], 1), np.stack([0 * q + i, q + 1], 1), np.stack([0 * q + i, q], 1)]; k = [0, 1, 2, 3] if i == 0 else [0, 3, 2, 1]; F.append(np.stack([f[j] for j in k], 1)); RC.append(np.stack([rc[j] for j in k], 1))
    return V, np.concatenate(F), np.concatenate(RC).astype(float)
def plate(G, t, cell=5.):
    """Open grid with a thickness -> one closed skin: two sides and a rim."""
    n, m = G.shape[:2]; la, lb = np.linalg.norm(np.diff(G, axis=0), axis=2).mean(1), np.linalg.norm(np.diff(G, axis=1), axis=2).mean(0); r, c = pick(la, int(np.clip(round(la.sum() / cell) + 1, 5, 22))), pick(lb, int(np.clip(round(lb.sum() / cell) + 1, 4, 18)))
    N = unit(np.cross(np.gradient(G, axis=0), np.gradient(G, axis=1))); P, N = G[np.ix_(r, c)], N[np.ix_(r, c)]; R, K = len(r), len(c); a = np.arange(R * K).reshape(R, K); b = a + R * K; V = np.r_[(P + N * t / 2).reshape(-1, 3), (P - N * t / 2).reshape(-1, 3)]; F, RC = [], []
    i, j = (x.ravel() for x in np.mgrid[:R - 1, :K - 1])
    for ids, off, w in ((a, 0, 1), (b, R + .6, -1)): f = np.stack([ids[i, j], ids[i + 1, j], ids[i + 1, j + 1], ids[i, j + 1]], 1); rc = np.stack([np.stack([x + off, y], 1) for x, y in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))], 1).astype(float); F.append(f[:, ::w]); RC.append(rc[:, ::w])
    rim = [(x, 0) for x in range(R - 1)] + [(R - 1, y) for y in range(K - 1)] + [(x, K - 1) for x in range(R - 1, 0, -1)] + [(0, y) for y in range(K - 1, 0, -1)]; L = len(rim); s = (K - 1) / L
    for k in range(L): p, q = rim[k], rim[(k + 1) % L]; F.append([[a[q], a[p], b[p], b[q]]]); RC.append([[[R - .7, (k + 1) * s], [R - .7, k * s], [R - .4, k * s], [R - .4, (k + 1) * s]]])
    return V, np.concatenate(F), np.concatenate(RC)
def ball(c, r, n=3):
    """A sphere from the six sides of a cube, n x n faces each."""
    s = np.tan(np.linspace(-1, 1, n + 1) * np.pi / 4); V, F, RC, seen = [], [], [], {}
    for k, (u, v, w) in enumerate(np.array([[[0, 1, 0], [0, 0, 1], [1, 0, 0]], [[0, 0, 1], [0, 1, 0], [-1, 0, 0]], [[0, 0, 1], [1, 0, 0], [0, 1, 0]], [[1, 0, 0], [0, 0, 1], [0, -1, 0]], [[1, 0, 0], [0, 1, 0], [0, 0, 1]], [[0, 1, 0], [1, 0, 0], [0, 0, -1]]], float)):
        I = np.zeros((n + 1, n + 1), int)
        for i in range(n + 1):
            for j in range(n + 1):
                p = unit(w + s[i] * u + s[j] * v); q = tuple(np.round(p, 6) + 0.); I[i, j] = seen.setdefault(q, len(seen)); V += [p] if I[i, j] == len(V) else []
        for i in range(n):
            for j in range(n): F.append([I[i, j], I[i + 1, j], I[i + 1, j + 1], I[i, j + 1]]); RC.append([[i, j + k * (n + .2)], [i + 1, j + k * (n + .2)], [i + 1, j + 1 + k * (n + .2)], [i, j + 1 + k * (n + .2)]])
    e = np.pi / 2 / n; return np.array(c) + np.array(V) * r * (1 + e * e / 12), np.array(F), np.array(RC, float)
def small(A, D):
    """All light small parts of an animal: (part of the detailed model, material, points, faces, rows and columns)."""
    out = []; group = lambda s, k: s if s in D else k if k in D else {'hooves': 'hooves'}.get(k)
    for key, m in grids(A).items():
        s, k = key.split('|'); mt = m.mat[0] if m.mat else ''; stem = s[3:]
        if mt in ('skin', 'cheek', 'club') or k.startswith('knuckle') or (k.startswith('cheek') and mt == 'mouth'): continue
        cand = [n for n in (stem, k, f'{stem}_{k}', *(d for d in D if d.startswith(k + '_') or stem in d)) if n in D]; v = m.v[m.gr[0][0]:][:m.gr[0][1] * m.gr[0][2]]
        best = min(cand or D, key=lambda n: near(D, n, v[::max(1, len(v) // 60)])); d = near(D, best, v[::max(1, len(v) // 60)])
        if d > .45: best = min((n for n in D if D[n]['mat'] not in ('mud', 'stone', 'fern', 'water')), key=lambda n: near(D, n, v[::max(1, len(v) // 60)])); d = near(D, best, v[::max(1, len(v) // 60)])
        assert d < .45, (key, best, d)
        for o, r, c, w in m.gr:
            G = m.v[o:o + r * c].reshape(r, c, 3); V, F, RC = tube(G, fine=1.35 if D[best]['mat'] == 'mouth' else 1.) if w else plate(G, .45 if D[best]['mat'] == 'web' else .6)
            if (vol := volume(V, F)) < 0: F, RC = F[:, ::-1], RC[:, ::-1]
            if F.shape[1] == 4 and vol < 0: F, RC = np.roll(F, 1, 1), np.roll(RC, 1, 1)
            out.append((best, D[best]['mat'], V, F, RC))
    for n, d in D.items():
        if d['mat'] == 'eye': c = .5 * (d['v'].max(0) + d['v'].min(0)); V, F, RC = ball(c, np.ptp(d['v'], 0).mean() / 2, 4); out.append((n, 'eye', V, *((F, RC) if volume(V, F) > 0 else (np.roll(F[:, ::-1], 1, 1), np.roll(RC[:, ::-1], 1, 1)))))
    return out
T_ = {}
def near(D, n, p):
    from scipy.spatial import cKDTree
    if n not in T_: T_[n] = cKDTree(D[n]['v'])
    return float(np.quantile(T_[n].query(p)[0], .8))
if __name__ == '__main__':
    from layout import Animal; from retopo import detailed; from collections import Counter; A = Animal(sys.argv[1]); D = detailed(sys.argv[1]); L = small(A, D); n, f = Counter(x[0] for x in L), Counter()
    for x in L: f[x[0]] += len(x[3])
    print(sys.argv[1], sum(f.values()), 'faces;', ', '.join(f'{k} {n[k]}x: {f[k]}' for k in n)); print('  without a light version:', [k for k in D if k not in n and D[k]['mat'] not in ('skin', 'mud', 'stone', 'fern', 'water', 'club')])
