"""check.py RIGGED.glb: reads the finished file back (own reader: bones, weights, keys), moves the mesh through every frame and looks for trouble."""
import sys, numpy as np, trimesh; from multiprocessing import Pool; from scipy.spatial.transform import Rotation; import rig
j, B = rig.read(sys.argv[1]); arr = lambda i: rig.array(j, B, i).astype(float); nodes = j['nodes']; joints = j['skins'][0]['joints']; ib = arr(j['skins'][0]['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1); up = {c: p for p, n in enumerate(nodes) for c in n.get('children', [])}
V, F, G, I, W, names = [], [], [], [], [], []
for n in nodes:
    if 'mesh' in n: p = j['meshes'][n['mesh']]['primitives'][0]; A = p['attributes']; o = sum(map(len, V)); V.append(arr(A['POSITION'])); F.append(arr(p['indices']).astype(int).reshape(-1, 3) + o); I.append(arr(A['JOINTS_0']).astype(int)); W.append(arr(A['WEIGHTS_0'])); G.append(np.full(len(V[-1]), len(names))); names.append(n['name'])
V, F, G, I, W = map(np.concatenate, (V, F, G, I, W)); key = np.unique(np.round(np.c_[V * 1e6, G * 1e3]), axis=0, return_index=True, return_inverse=True); first, same = key[1], key[2].ravel(); V, G, I, W, F = V[first], G[first], I[first], W[first], same[F]; F = F[(F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 2] != F[:, 0])]      # points doubled at texture seams are joined again
order = []; todo = [joints[0]]
while todo: k = todo.pop(); order.append(k); todo += nodes[k].get('children', [])
at = {n: k for k, n in enumerate(joints)}
def worlds(anim):
    T = arr(anim['samplers'][0]['input']).ravel(); L = {(c['target']['node'], c['target']['path']): arr(anim['samplers'][c['sampler']]['output']) for c in anim['channels']}; M = np.zeros((len(T), len(joints), 4, 4))
    for k in order: q = L.get((k, 'rotation'), np.tile(nodes[k]['rotation'], (len(T), 1))); t = L.get((k, 'translation'), np.tile(nodes[k]['translation'], (len(T), 1))); m = np.zeros((len(T), 4, 4)); m[:, :3, :3] = Rotation.from_quat(q).as_matrix(); m[:, :3, 3] = t; m[:, 3, 3] = 1; M[:, at[k]] = M[:, at[up[k]]] @ m if k in up else m
    return M @ ib
def moved(M): return np.einsum('vk,vkij,vj->vi', W, M[I], np.c_[V, np.ones(len(V))])[:, :3] @ rig.UP * 1000
def cuts(P):                                                              # pairs of parts whose edges pass through faces
    m = trimesh.Trimesh(P, F, process=False); e = m.edges_unique; out = {}
    for a, b in ((0, 1), (1, 0)):
        o, d = P[e[:, a]], P[e[:, b]] - P[e[:, a]]; l = np.linalg.norm(d, axis=1); ok = l > 1e-6; ee, o, d, l = e[ok], o[ok], d[ok] / l[ok, None], l[ok]; t = m.ray.intersects_first(o + d * (l * .01)[:, None], d); h = np.where(t >= 0)[0]; T = m.triangles[t[h]]; n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); q = ((T[:, 0] - o[h]) * n).sum(1) / ((d[h] * n).sum(1) + 1e-30); bad = ~(F[t[h]][:, :, None] == ee[h][:, None]).any((1, 2)) & (q > 0) & (q < l[h])
        for x, y, p in zip(G[ee[h[bad], 0]], G[F[t[h[bad]], 0]], (o[h] + d[h] * q[:, None])[bad]): out.setdefault(tuple(sorted((names[x], names[y]))), []).append(p)
    return out
def one(M): P = moved(M); return cuts(P), P[:, 2].min(), P
if __name__ == '__main__':
    print(names, '|', len(V), 'points', len(F), 'triangles', len(joints), 'bones; weights sum', W.sum(1).min().round(5), W.sum(1).max().round(5)); rest = moved(np.tile(np.eye(4), (len(joints), 1, 1))); r0 = cuts(rest); print('at rest:', {k: len(v) for k, v in r0.items() }); E = trimesh.Trimesh(V, F, process=False).edges_unique; l0 = np.linalg.norm(rest[E[:, 0]] - rest[E[:, 1]], axis=1)
    for a in j['animations']:
        M = worlds(a)
        with Pool(4) as p: R = p.map(one, list(M), chunksize=4)
        Ps = np.array([r[2] for r in R]); print(f"== {a['name']}: {len(M)} keys, loop gap {abs(Ps[0] - Ps[-1]).max():.5f} mm, lowest point {min(r[1] for r in R):.2f} mm (key {int(np.argmin([r[1] for r in R]))}), biggest step {np.linalg.norm(np.diff(Ps, axis=0), axis=2).max():.1f} mm")
        s = np.array([np.linalg.norm(P[E[:, 0]] - P[E[:, 1]], axis=1) for P in Ps[::3]]) / np.maximum(l0, .3); print('   stretch of the skin, 99.9 % of edges:', np.quantile(s[:, G[E[:, 0]] == names.index('skin')], [.0005, .9995]).round(2)); tot = {}
        for k, r in enumerate(R):
            for q, v in r[0].items(): tot.setdefault(q, []).append((len(v), k, np.mean(v, 0).round(0).tolist()))
        for q, v in sorted(tot.items()):
            b = len(r0.get(q, [])); w = max(v)
            if w[0] > 1.3 * b + 3: print('  ', q, 'crossings: rest', b, 'worst', w, 'in', sum(x[0] > 1.3 * b + 3 for x in v), 'frames')
        sl = np.ptp(Ps[:, (rest[:, 2] < 1.6) & (G == names.index('skin'))], axis=0); print('   soles move at most', np.linalg.norm(sl, axis=1).max().round(2), 'mm')
