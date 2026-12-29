"""light.py: the light version. The four-sided faces of the clone with its wings are fitted to the thick hide (least squares), plates, spikes and wing
skins get light meshes of their own. Writes lowpoly/spino_dragon_low.sculta and the layout for tools/retopology/bake.py, which stores hide and colours in textures."""
import sys, os, json, trimesh, numpy as np, scipy.sparse as sp; from scipy.spatial import cKDTree; from scipy.sparse.linalg import splu; import make, paint; L = paint.L
TOOLS = paint.HERE + '/../../tools/retopology'; sys.path.insert(0, TOOLS); from small import tube, plate; from cage import volume, normals; from retopo import detailed
NAME = 'spino_dragon'; OUT = paint.HERE + '/lowpoly'
def split(F, N):                                                         # one step of subdivision: matrix that puts new points in the middle of edges and faces, new faces
    a, b = F.ravel(), np.roll(F, -1, 1).ravel(); e, q = np.unique(np.sort(np.stack([a, b], 1), 1), axis=0, return_inverse=True); q = q.reshape(-1, 4) + N; m, n = len(e), len(F); r = np.arange(n) + N + m
    A = sp.vstack([sp.identity(N), sp.csr_matrix((np.full(2 * m, .5), (np.repeat(np.arange(m), 2), e.ravel())), (m, N)), sp.csr_matrix((np.full(4 * n, .25), (np.repeat(np.arange(n), 4), F.ravel())), (n, N))]).tocsr(); G = np.concatenate([np.stack([F[:, j], q[:, j], r, q[:, j - 1]], 1) for j in range(4)])
    f, e4 = A[N + m:], A[N:N + m]; val = np.bincount(F.ravel(), minlength=N); inc = sp.csr_matrix((np.ones(4 * n), (F.ravel(), np.repeat(np.arange(n), 4))), (N, n)); ed = sp.csr_matrix((np.ones(2 * m), (e.ravel(), np.repeat(np.arange(m), 2))), (N, m)); fe = sp.csr_matrix((np.ones(4 * n), (q.ravel() - N, np.repeat(np.arange(n), 4))), (m, n)); D = sp.diags
    B = sp.vstack([D(1. / val) @ (D(1. / val) @ (inc @ f + 2 * ed @ e4) + D(val - 3.)), .5 * (e4 + .5 * fe @ f), f]).tocsr(); return A, B, G      # A: flat, B: smooth (Catmull-Clark, as in Sculta)
def crossings(V, F):                                                     # places where an edge passes through a face it does not belong to
    m = trimesh.Trimesh(V, np.r_[F[:, :3], F[:, [0, 2, 3]]], process=False); e = m.edges_unique; out = []
    for i, j in ((0, 1), (1, 0)):
        o, d = V[e[:, i]], V[e[:, j]] - V[e[:, i]]; l = np.linalg.norm(d, axis=1); d = d / l[:, None]; t = m.ray.intersects_first(o + d * (l * .01)[:, None], d); h = np.where(t >= 0)[0]; T = m.triangles[t[h]]; n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); q = ((T[:, 0] - o[h]) * n).sum(1) / ((d[h] * n).sum(1) + 1e-30); g = m.faces[t[h]]; own = (g[:, :, None] == e[h][:, None]).any((1, 2)); bad = ~own & (q > 0) & (q < l[h]); out.append((o[h] + d[h] * q[:, None])[bad])
    return np.concatenate(out)
def fit(V, F, n, height=None, hold=.02):                                 # points whose flat faces lie closest to the smooth surface plus its relief
    F = np.array(F); N = len(V); A = B = sp.identity(N).tocsr(); G = F; k = N
    for _ in range(n): a, b, G = split(G, k); A, B = a @ A, b @ B; k = A.shape[0]
    P = B @ V; nn = normals(P, G); P = P + nn * height(P, nn)[:, None] if height else P; w = np.zeros(k); np.add.at(w, G.ravel(), np.repeat(np.linalg.norm(np.cross(P[G[:, 2]] - P[G[:, 0]], P[G[:, 3]] - P[G[:, 1]]), axis=1), 4)); W = sp.diags(w / w.mean()); M = (A.T @ W @ A).tocsc(); s = M.diagonal(); R = A.T @ (W @ P); near = np.full(N, hold); goal = P[:N].copy(); O = (B @ V)[:N]
    for turn in range(12):
        H = sp.diags(near * s); S = splu((M + H).tocsc()); r = R + H @ goal; X = np.stack([S.solve(r[:, c]) for c in range(3)], 1); q = crossings(X, F) if height else []
        if not len(q): return X
        hit = np.unique(np.concatenate(cKDTree(X).query_ball_point(q, 4.))).astype(int); near[hit] = np.minimum(near[hit] * 6, 50); goal[hit] = .7 * goal[hit] + .3 * O[hit]; print('  held closer:', len(q), 'crossings,', len(hit), 'points')     # thin places: closer to the surface, a little less relief
    return X
def pentagon(p):                                                         # rows: middle, ring, rim, ring, middle; ten columns, five of them corners
    c = np.array(make.CORNERS) - make.MID; o = np.stack([.5 * (c + np.roll(c, 1, 0)), c], 1).reshape(-1, 2); t = np.arctan2(o[:, 1], o[:, 0]); pt = lambda t, r, f: np.stack(np.broadcast_arrays(*L['ppt'](t, r, f, *p)), -1); V = [pt(np.zeros(1), 1e-4, 1), pt(t, .80, 1), pt(t, 1., 1), pt(t, .80, -1), pt(np.zeros(1), 1e-4, -1)]
    i = lambda r, j: 0 if r == 0 else 31 if r == 4 else 1 + 10 * (r - 1) + j % 10; q = [[(r, j + 1), (r, j), (r + 1, j), (r + 1, j + 1)] for r in (1, 2) for j in range(10)] + [[(0, j + 1), (j_ := 1, j), (1, j + 1), (1, j + 2)] for j in range(0, 10, 2)] + [[(4, j + 1), (3, j + 2), (3, j + 1), (3, j)] for j in range(0, 10, 2)]
    return np.concatenate(V), np.array([[i(*c) for c in f] for f in q]), np.array(q, float)
def outward(V, F, RC): return (V, F, RC) if volume(V, F) > 0 else (V, np.roll(F[:, ::-1], 1, 1), np.roll(RC[:, ::-1], 1, 1))
def height(P, n):
    from multiprocessing import Pool; k = np.array_split(np.arange(len(P)), 16)
    with Pool(4) as p: return np.concatenate(p.map(_h, [(P[i], n[i]) for i in k]))
def _h(a): return L['hide'](*a[0].T, *a[1].T)
def grid(f, u, v): return np.stack(np.broadcast_arrays(*f(u[:, None], v[None])), -1)
if __name__ == '__main__':
    Z = np.load(TOOLS + '/out/spinosaurus_layout.npz'); D = detailed(NAME); C = make.cages(make.SRC); V, F, ids, charts = make.winged(C); F = np.array(F); ids = np.array(ids); n0 = len(C['skin'][1]); patches = json.loads(str(Z['patches'])); I0 = np.full(len(F), -1); RC = np.zeros((len(F), 4, 2)); old = ids < n0; I0[old] = Z['I0'][ids[old]]; RC[old] = Z['RC0'][ids[old]]
    for k, c in enumerate(charts):
        hit = np.array([i for i, f in enumerate(ids) if f in c]); I0[hit] = len(patches); RC[hit] = [c[ids[i]] for i in hit]; patches.append([f'wing {k}', 1.0])
    assert (I0 >= 0).all(); W = fit(V, F, 3, height); rows, parts = [dict(name='skin', part='skin', mat='skin')], [(W, F, RC)]; add = lambda n, part, m, V, F, RC: (rows.append(dict(name=n, part=part, mat=m)), parts.append(outward(V, F, RC)))
    for i, r in enumerate(json.loads(str(Z['rows']))):
        if i: v, f, _ = C[r['name']]; part = next(k for k in (r['part'], r['part'] + '_01') if k in D); add(r['name'], part, r['mat'], fit(v, f, 2), np.array(f), Z[f'RC{i}'])
    for i, p in enumerate(L['PLATES']): add(f'plate_{i + 1:02d}', 'plates', 'plate', *pentagon(p))
    g = paint.preview.load([f'{paint.HERE}/{f}.sculta' for f in ('lib', 'places', 'plate', 'dragonskin', '04_spikes')], Q=1); u = -.10 + 1.0995 * (np.arange(110) / 109) ** .9
    for k, m in g.items():
        if k.startswith(('spike_', 'wing_claw')): v = m.v.reshape(110, 54, 3); c = 'claw' in k; add(k, 'claws' if c else 'tail_spikes', 'claw' if c else 'horn', *tube(v, 8, 7 if c else 9))
    for s, side in ((-1, 'left'), (1, 'right')):
        L['S'] = s
        for k, (a, b, n, m) in enumerate(((.045, .95, 130, 90), (.045, .95, 130, 84), (.045, .95, 130, 80), (None,) * 4, (.05, .93, 100, 40)), 1): U, w = (a + b * np.arange(n) / (n - 1), np.arange(m) / (m - 1)) if a else (.01 + .985 * np.arange(130) / 129, .99 * np.arange(120) / 119); add(f'web_{k}_{side}', f'web_{k}_{side}', 'web', *plate(grid(L[f'p{k}'], U, w), .55, cell=8.))
    rough = {d['mat']: (d['rough'], d['c'].mean(0)) for d in D.values()}; os.makedirs(OUT, exist_ok=True); out = [f'# Spinosaurus dragon: light version. One closed skin of four-sided faces ({len(F)}) and {len(rows) - 1} small parts ({sum(len(p[1]) for p in parts[1:])} faces).\n# Written by light.py; cage(points, faces) comes from tools/retopology/sculta.patch.']
    for r, (v, f, _) in zip(rows, parts): c = rough[r['mat']]; out.append(f"{r['name']} = cage([{', '.join('(%.3f, %.3f, %.3f)' % tuple(p) for p in v)}], [{', '.join(str(tuple(int(i) for i in q)) for q in f)}]) | mat(\"{r['mat']}\", color=({c[1][0]:.3f}, {c[1][1]:.3f}, {c[1][2]:.3f}), roughness={c[0]:.2f})")
    open(f'{OUT}/{NAME}_low.sculta', 'w').write('\n'.join(out) + '\n'); np.savez(f'{TOOLS}/out/{NAME}_layout.npz', rows=json.dumps(rows), patches=json.dumps(patches), I0=I0, keep=json.dumps(['skin']), **{f'RC{i}': p[2] for i, p in enumerate(parts)}); print(len(rows), 'parts,', 2 * sum(len(p[1]) for p in parts), 'triangles, skin', 2 * len(F))
