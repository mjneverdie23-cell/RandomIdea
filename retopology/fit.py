"""Pulls a cage onto the detailed skin. Points first slide along the skin until the faces are even, then every point moves along its normal so
that the faces, taken together, lie as close as possible to the detailed skin (least squares over nine rays per face)."""
import numpy as np, trimesh, scipy.sparse as sp; from scipy.sparse.linalg import spsolve; from trimesh.ray.ray_pyembree import RayMeshIntersector
from cage import normals, edges, unit
class Target:
    def __init__(s, v, f, n=None): s.v, s.f = v, f; s.m = trimesh.Trimesh(v, f, process=False); s.r = RayMeshIntersector(s.m); s.fn = unit(np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]))
    def hit(s, o, d):
        """First triangle along each ray and the distance to it (inf = none)."""
        t = s.r.intersects_first(o, d); ok = t >= 0; h = np.full(len(o), np.inf); k = t[ok]; n = s.fn[k]; h[ok] = ((s.v[s.f[k, 0]] - o[ok]) * n).sum(1) / np.where(abs(q := (d[ok] * n).sum(1)) < 1e-9, 1e-9, q); return t, h
S = np.array([(u, v) for u in (1 / 6, .5, 5 / 6) for v in (1 / 6, .5, 5 / 6)]); B = np.stack([(1 - S[:, 0]) * (1 - S[:, 1]), S[:, 0] * (1 - S[:, 1]), S[:, 0] * S[:, 1], (1 - S[:, 0]) * S[:, 1]], 1)
def links(n, F): E = edges(F); A = sp.coo_matrix((np.ones(2 * len(E)), (np.r_[E[:, 0], E[:, 1]], np.r_[E[:, 1], E[:, 0]])), (n, n)).tocsr(); A.data[:] = 1; return sp.diags(1 / np.maximum(A.sum(1).A1 if hasattr(A.sum(1), 'A1') else np.asarray(A.sum(1)).ravel(), 1)) @ A
def rays(V, F, room, N): P = np.einsum('sk,fkd->fsd', B, V[F]).reshape(-1, 3); n = unit(np.einsum('sk,fkd->fsd', B, N[F]).reshape(-1, 3)); r = np.einsum('sk,fk->fs', B, room[F]).ravel(); return P, n, r
def bad(V, F):
    """Faces that are folded in themselves or turned back on a neighbour."""
    P = V[F]; m = unit(np.cross(P[:, 2] - P[:, 0], P[:, 3] - P[:, 1])); c = np.min([(unit(np.cross(P[:, (k + 1) % 4] - P[:, k], P[:, k - 1] - P[:, k])) * m).sum(1) for k in range(4)], 0)
    E = np.sort(edges(F), 1); o = np.lexsort((E[:, 1], E[:, 0])); q = o // 4; a, b = q[::2], q[1::2]; d = (m[a] * m[b]).sum(1); t = np.ones(len(F)); np.minimum.at(t, a, d); np.minimum.at(t, b, d); return (c < .12) | (t < -.45)
def fit(V, F, room, ease, target, rounds=(1, .8, .6, .5, .5), slide=6, stiff=.5, log='', calm=None, mend=None):
    """ease 0 = the point does not slide; room 0 = it does not move at all. calm (0..1 per point) = keep the scales out of the shape there; mend = faces that may be repaired when they fold."""
    n = len(V); A = links(n, F); L = sp.identity(n) - A; V = V.copy(); free = (room > 0).astype(float); calm = np.zeros(n) if calm is None else calm; st = sp.diags(stiff + 6 * calm)
    def step(V, big):
        N = normals(V, F); P, q, r = rays(V, F, room * big, N); t, h = target.hit(P + q * r[:, None], -q); h = r - h; ok = (t >= 0) & (h > -1.6 * r) & (r > 0); ok[ok] &= (target.fn[t[ok]] * q[ok]).sum(1) > .25
        W = np.einsum('sk,fkd->fskd', B, N[F]); c = (W * q.reshape(len(F), 9, 1, 3)).sum(-1).reshape(-1, 4)[ok]; i = np.repeat(np.arange(ok.sum()), 4); j = np.repeat(F, 9, 0)[ok].ravel()
        M = sp.coo_matrix((c.ravel(), (i, j)), (ok.sum(), n)).tocsr(); f = sp.diags(free); K = f @ (M.T @ M) @ f + L.T @ st @ L + sp.diags(.01 + 1e3 * (1 - free)); x = spsolve(K.tocsc(), f @ (M.T @ h[ok])); return V + N * x[:, None], h[ok], ok.mean()
    def flat(V): N = normals(V, F); l = (N * (A @ V - V)).sum(1); return V + N * (.5 * calm * (l - A @ l))[:, None]
    for k, big in enumerate(rounds):
        for _ in range(slide):
            N = normals(V, F); d = A @ V - V; d -= N * (d * N).sum(1, keepdims=True); V += ease[:, None] * d
        for _ in range(3): V = flat(V)
        V, h, ok = step(V, big)
    for k in range(12 if mend is not None else 0):
        b = bad(V, F) & mend
        if not b.any(): break
        w = np.zeros(n); w[F[b].ravel()] = 1
        for _ in range(2 + k // 4): w = np.maximum(w, .7 * (A @ (w > 0) > 0))
        w *= free
        for _ in range(6): V += .5 * w[:, None] * (A @ V - V)
        V, h, ok = step(V, .35)
    e = abs(h); left = '' if mend is None else f'; folded faces left: {(bad(V, F) & mend).sum()}'; print(f'{log}: {len(F)} faces, {ok:.0%} of the rays meet the detailed skin; before the last step they were {np.median(e):.3f} mm away, 95% within {np.quantile(e, .95):.2f} mm{left}', flush=True); return V
def tris(F): return np.concatenate([F[:, [0, 1, 2]], F[:, [0, 2, 3]]])
def crossing(V, F):
    """Faces that pass through another face of the same skin (faces with a common point are compared by the edges they do not share)."""
    T = tris(F); P = V[T]; lo, hi = P.min(1) - 1e-6, P.max(1) + 1e-6; c = .5 * (lo + hi); o = np.argsort(lo[:, 0]); n = len(T); I, J = [], []; end = np.searchsorted(lo[o, 0], hi[o, 0]); W = int((end - np.arange(n)).max())
    for k in range(1, W):
        a = np.arange(n - k); a = a[end[a] > a + k]
        if not len(a): break
        i, j = o[a], o[a + k]; m = (lo[i] <= hi[j]).all(1) & (lo[j] <= hi[i]).all(1); I.append(i[m]); J.append(j[m])
    I, J = np.concatenate(I), np.concatenate(J); bad = np.zeros(len(F), bool)
    for A, B_ in ((I, J), (J, I)):
        for e in range(3):
            p, q = T[A, e], T[A, (e + 1) % 3]; free = ~((T[B_] == p[:, None]) | (T[B_] == q[:, None])).any(1); a, b = A[free], B_[free]; p, q = V[p[free]], V[q[free]]; t = V[T[b]]; d = q - p; e1, e2 = t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]; h = np.cross(d, e2); det = (e1 * h).sum(1); ok = abs(det) > 1e-12; f = 1 / np.where(ok, det, 1); s = p - t[:, 0]; u = f * (s * h).sum(1); g = np.cross(s, e1); v = f * (d * g).sum(1); w = f * (e2 * g).sum(1); x = ok & (u > -1e-7) & (v > -1e-7) & (u + v < 1 + 1e-7) & (w > -1e-7) & (w < 1 + 1e-7)
            bad[a[x] % len(F)] = bad[b[x] % len(F)] = True
    return bad
def untangle(V, F, room, log='', most=150):
    """Relaxes the skin only where it passes through itself, until it no longer does."""
    A = links(len(V), F); V = V.copy(); V0 = V.copy(); n = 0; seen = np.zeros(len(V)); first = None
    for k in range(most):
        b = crossing(V, F); first = b.sum() if first is None else first
        if not b.any(): break
        w = np.zeros(len(V)); w[F[b].ravel()] = 1; w = np.maximum(w, .5 * (A @ w > 0)); w = np.maximum(w, .25 * (A @ (w > .4) > 0)) if k > 40 else w; seen = np.maximum(seen, w)
        V += .35 * w[:, None] * (A @ V - V)
    m = np.linalg.norm(V - V0, axis=1); print(f'{log}: {first} faces passed through others, {crossing(V, F).sum()} left after {k} rounds; {int((m > .01).sum())} points moved, at most {m.max():.2f} mm', flush=True); return V
