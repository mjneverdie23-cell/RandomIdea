"""Sculpting helpers: dense surfaces from formulas, written as STL. Sculta loads them, cuts the joints and joins the parts."""
import numpy as np, trimesh, os, re
from skimage.measure import marching_cubes
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out'); os.makedirs(OUT, exist_ok=True)
A = lambda *a: np.array(a, float)
def man(m, tol=0):
    import manifold3d as mf; r = mf.Manifold(mf.Mesh(m.vertices.astype(np.float32), m.faces.astype(np.uint32))); r = mf.Manifold(mf.Mesh(m.vertices.astype(np.float32), m.faces[:, ::-1].astype(np.uint32))) if r.volume() < 0 else r; return r.simplify(tol) if tol else r
def save(name, m, tol=.012, tiny=.05):
    """checks that the solid is closed, drops crumbs, thins out flat areas, writes the STL"""
    r = man(m, tol); P = [q for q in r.decompose() if q.volume() > tiny]; import manifold3d as mf; r = mf.Manifold.batch_boolean(P, mf.OpType.Add) if len(P) > 1 else P[0]; x = r.to_mesh(); o = trimesh.Trimesh(x.vert_properties[:, :3], x.tri_verts, process=False); o.export(f'{OUT}/s_{name}.stl'); print(f'{name}: {len(o.faces)} triangles, {len(P)} piece(s), size {np.round(o.extents, 1)}'); return o
def join(ms): return trimesh.util.concatenate(ms)
def spline(P, n, closed=False):
    """uniform cubic B-spline through the ends (soft), P = control points (k, d)"""
    from scipy.interpolate import splev, make_interp_spline
    P = np.asarray(P, float); k = min(3, len(P) - 1); u = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P[:, :3], axis=0), axis=1) ** .5)]; return make_interp_spline(u / u[-1], P, k=k)(np.linspace(0, 1, n))
def grid(G):
    """rows of closed rings (r, n, 3) -> solid with flat fans at both ends"""
    r, n = G.shape[:2]; V = G.reshape(-1, 3); i = np.arange(r - 1)[:, None] * n; j = np.arange(n)[None]; k = (j + 1) % n; a, b, c, d = i + j, i + k, i + n + k, i + n + j
    F = np.concatenate([np.stack([a, b, c], -1).reshape(-1, 3), np.stack([a, c, d], -1).reshape(-1, 3)]); V = np.r_[V, [G[0].mean(0)], [G[-1].mean(0)]]; q = np.arange(n); z = (q + 1) % n; e = (r - 1) * n
    F = np.r_[F, np.c_[z, q, np.full(n, r * n)], np.c_[e + q, e + z, np.full(n, r * n + 1)]]; return trimesh.Trimesh(V, F, process=False)
SIZE = {k: float(v) for k, v in re.findall(r"^([A-Z]{3}) = ([\d.]+)", open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../dims.sculta')).read(), re.M)}
NOW = {}
class Pull:
    """makes a drawn part longer: heights `old` move to `new`, smoothly in between. Whatever must keep its shape (balls, buttons) asks for real(p)."""
    def __init__(s, old, new):
        from scipy.interpolate import PchipInterpolator as Pc
        o, n = np.array(old, float), np.array(new, float); k = np.unique(np.concatenate([[a, a + min(1.2, (b - a) / 3), b - min(1.2, (b - a) / 3), b] for a, b in zip(o[:-1], o[1:])])); new, old = np.interp(k, o, n), k      # straight inside every stretch, only the joints between them are soft
        s.inv = Pc(new, old); s.d = s.inv.derivative(); s.t = np.linspace(new[0], new[-1], 40001); s.o = s.inv(s.t)
    def up(s, z): return np.interp(z, s.o, s.t)
    def mesh(s, m): m.vertices[:, 2] = s.up(m.vertices[:, 2]); return m
    def __call__(s, f):
        def h(p):
            q = p.copy(); q[:, 2] = s.inv(p[:, 2]); NOW.update(p=p, k=(1 / s.d(p[:, 2])).astype(np.float32))
            try: return f(q)
            finally: NOW.clear()
        return h
def real(p): return NOW.get('p', p)
def g(x, w=1.0): return np.exp(-(x / w) ** 2)
def ss(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
# --- distance fields; p = (N, 3) float32
def ln(p): return np.sqrt((p * p).sum(-1))
def ball(p, c, r): return ln(p - np.float32(c)) - r
def ell(p, c, r, R=None):
    q = p - np.float32(c); q = q @ np.float32(R) if R is not None else q; r = np.float32(r); k0 = ln(q / r); k1 = ln(q / (r * r)); return k0 * (k0 - 1) / np.maximum(k1, 1e-6)
def bone(p, a, b, ra, rb):
    a, b = np.float32(a), np.float32(b); ab = b - a; t = np.clip(((p - a) @ ab) / (ab @ ab), 0, 1); return ln(p - a - t[:, None] * ab) - (ra + (rb - ra) * t)
def chain(p, P, R, k=.4):
    d = None
    for i in range(len(P) - 1): e = bone(p, P[i], P[i + 1], R[i], R[i + 1]); d = e if d is None else smin(d, e, k)
    return d
def box(p, c, h, r=0, R=None):
    q = p - np.float32(c); q = q @ np.float32(R) if R is not None else q; q = np.abs(q) - np.float32(h) + r; return ln(np.maximum(q, 0)) + np.minimum(q.max(-1), 0) - r
def smin(a, b, k): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b + (a - b) * h - k * h * (1 - h)
def smax(a, b, k): return -smin(-a, -b, k)
def rot(ax, deg): return trimesh.transformations.rotation_matrix(np.radians(deg), ax)[:3, :3]
def folds(t, z, L, wrap=True):
    """cloth folds on a tube: (angle, height, slope, curve, length, width above, width below, depth): round ridge, sharper valley"""
    s = np.zeros_like(z)
    for a, h, sl, cu, l, wu, wd, dp in L:
        q = t - a; q = (q + np.pi) % (2 * np.pi) - np.pi if wrap else q; c = (z - (h + sl * q + cu * q * q)) * NOW.get('k', 1); w = np.where(c > 0, wu, wd); s += dp * (np.exp(-(c / w) ** 2) - .35 * np.exp(-((c + wd * 1.5) / (wd * .7)) ** 2)) * np.exp(-np.abs(q / l) ** 3)
    return s
def march(f, lo, hi, h, sm=0, block=8):
    """surface of f = 0; the fine grid is only computed near the surface"""
    lo = np.float32(lo); n = np.ceil((np.float32(hi) - lo) / h / block).astype(int); B = block; C = np.stack(np.meshgrid(*[np.arange(k) for k in n], indexing='ij'), -1).reshape(-1, 3); c = lo + (C * B + B / 2) * np.float32(h); d = f(c.astype(np.float32)); near = np.abs(d) < h * B * 1.35 + .8
    vol = np.ones(n * B + 1, np.float32); 
    for q in C[~near & (d < 0)]: x = q * B; vol[x[0]:x[0] + B + 1, x[1]:x[1] + B + 1, x[2]:x[2] + B + 1] = -1
    o = np.stack(np.meshgrid(*[np.arange(B + 1)] * 3, indexing='ij'), -1).reshape(-1, 3); K = C[near]
    for s in range(0, len(K), 1500):
        k = K[s:s + 1500]; I = (k[:, None] * B + o[None]).reshape(-1, 3); vol[I[:, 0], I[:, 1], I[:, 2]] = f((lo + I * np.float32(h)).astype(np.float32))
    vol[[0, -1]] = np.maximum(vol[[0, -1]], .1); vol[:, [0, -1]] = np.maximum(vol[:, [0, -1]], .1); vol[:, :, [0, -1]] = np.maximum(vol[:, :, [0, -1]], .1)
    for iso in (0, .004, -.004, .009, -.009, .015, -.015):                                     # where two surfaces just touch the mesh is not a solid: move it by a hair
        v, F, _, _ = marching_cubes(vol, iso, spacing=(h,) * 3, method='lewiner'); m = trimesh.Trimesh(v + lo, F, process=False); m = soft(m, sm) if sm else m
        try: man(m); return m
        except Exception: pass
    raise SystemExit('no closed solid')
def soft(m, n=6, lam=.5): return trimesh.smoothing.filter_taubin(m, lamb=lam, nu=lam + .03, iterations=n)
