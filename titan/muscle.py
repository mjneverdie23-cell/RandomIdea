"""Fuses the limbs into one skin and carves muscle strands and fibres that run along each limb."""
import bpy, numpy as np, body as B
def skin(voxel):
    V, F, k = [], [], 0; L = B.limbs()
    for t in L.values():
        th = np.arange(72) * 2 * np.pi / 72; e = np.zeros(t.n); G = t.C[:, None] + t.A[:, None, None] * np.cos(th)[None, :, None] * t.U[:, None] + t.B[:, None, None] * np.sin(th)[None, :, None] * t.V[:, None]
        n = t.n; V += [G.reshape(-1, 3), t.C[[0]] - t.T[0] * t.A[0] * .3, t.C[[-1]] + t.T[-1] * t.A[-1] * .3]
        F += [(k + i * 72 + j, k + i * 72 + (j + 1) % 72, k + (i + 1) * 72 + (j + 1) % 72, k + (i + 1) * 72 + j) for i in range(n - 1) for j in range(72)]
        F += [(k + n * 72, k + (j + 1) % 72, k + j) for j in range(72)] + [(k + n * 72 + 1, k + (n - 1) * 72 + j, k + (n - 1) * 72 + (j + 1) % 72) for j in range(72)]; k += n * 72 + 2
    me = bpy.data.meshes.new("m"); me.from_pydata(np.vstack(V).tolist(), [], F); ob = bpy.data.objects.new("m", me); bpy.context.scene.collection.objects.link(ob)
    m = ob.modifiers.new("r", "REMESH"); m.mode = "VOXEL"; m.voxel_size = voxel; s = ob.modifiers.new("s", "SMOOTH"); s.iterations = int(18 * (.03 / voxel) ** 1.4); s.factor = .5
    e = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); n = len(e.vertices)
    X = np.empty(n * 3); e.vertices.foreach_get("co", X); X = X.reshape(-1, 3); N = np.empty(n * 3); e.vertices.foreach_get("normal", N); N = N.reshape(-1, 3); Q = np.empty(len(e.polygons) * 4, int); e.loops.foreach_get("vertex_index", Q); Q = Q.reshape(-1, 4)
    bpy.data.objects.remove(ob)
    H, W = np.zeros(n), np.full(n, 1e-9)
    for ti, t in enumerate(L.values()):
        k = np.linspace(0, t.n - 1, 170); I = lambda a: np.stack([np.interp(k, np.arange(t.n), a[:, c]) for c in range(a.shape[1])], 1)
        C, U, Vv, A, Bb = I(t.C), I(t.U), I(t.V), I(t.A[:, None])[:, 0], I(t.B[:, None])[:, 0]; pad = A.max() * 1.5
        idx = np.where(((X > C.min(0) - pad) & (X < C.max(0) + pad)).all(1))[0]
        near = np.concatenate([((X[c][:, None] - C) ** 2).sum(-1).argmin(1) for c in np.array_split(idx, len(idx) // 15000 + 1)]) if len(idx) else idx
        d = X[idx] - C[near]; u, v = (d * U[near]).sum(1) / A[near], (d * Vv[near]).sum(1) / Bb[near]; r = np.hypot(u, v); th = np.arctan2(v, u); s = np.clip(near + (d * I(t.T)[near]).sum(1) / np.linalg.norm(np.gradient(C, axis=0), axis=1)[near], 0, 169) / 169
        w = np.exp(-np.abs(r - 1) * 9) * np.clip(np.minimum(s, 1 - s) * 12 + .05, 0, 1); rng = np.random.default_rng(ti); q = np.zeros(len(idx)); cnt = int(max(9, 15 * A.mean() / .5)); L_ = np.linalg.norm(np.diff(C, axis=0), axis=1).sum()
        for c, wd, am, p in zip(rng.uniform(0, 2 * np.pi, cnt * 2), rng.uniform(.7, 1.6, cnt * 2) * np.pi / cnt * 1.3, rng.uniform(.4, 1, cnt * 2), rng.uniform(0, 6, cnt * 2)):   # big strands
            a = (th - c - t.twist * s - .16 * np.sin(4 * s + p) + np.pi) % (2 * np.pi) - np.pi; q = np.maximum(q, am * np.sqrt(np.clip(1 - (a / wd) ** 2, 0, 1)))
        fi = np.zeros(len(idx))                                                                                                  # fine fibres, broken up along the limb
        for f in (23, 41, 67, 97): p, g = rng.uniform(0, 6, 2); fi += np.abs(np.sin((th - t.twist * s) * round(f * A.mean() / .5 + 2) / 2 + p + 1.2 * np.sin(s * L_ * 1.7 + g) + .7 * np.sin(s * L_ * 4 + 3 * th))) ** .6 / 4
        H[idx] += w * (.62 * q + .38 * fi); W[idx] += w
    H = H / W; X = X + N * ((H - .55) * .13)[:, None]
    return X, Q, np.clip(.12 + 1.75 * (H - .18), .14, 1.7)
