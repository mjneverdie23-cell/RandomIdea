"""Sword (tip at 0, blade up), cape (standing position) and the round piece of jetty."""
from lib import *; import sys
from scipy.interpolate import PchipInterpolator as Pc
def blade(p):
    x, y, z = np.abs(p[:, 0]), np.abs(p[:, 1]), p[:, 2] * 44 / (47.5 + SIZE['SWL']); w = Pc([-1, 0, 1.5, 6, 14, 30, 43], [.5, .8, 1.5, 2.2, 2.6, 3.0, 3.35])(np.clip(z, -1, 43)); th = 1.05 + .008 * z; d = (x / w + y / th - 1) * .78; d = np.maximum(d, y - th * .86); d = d + .42 * g(x, .62) * ss(z, 11, 14) * (1 - ss(z, 40.5, 41.5)); return smax(smax(d, x - w + .22, .1), np.maximum(-z, z - 44), .1)
def guard(p):
    q = p.copy(); q[:, 0] = np.abs(q[:, 0]); d = ell(p, (0, 0, 43.4), (3.3, 2.3, 2.2)); d = smin(d, chain(q, [(0, 0, 43.2), (4.2, 0, 43.3), (7.8, 0, 42.0), (10.6, 0, 42.4)], [1.7, 1.25, 1.0, 1.1], .5), .5); a = np.arctan2(q[:, 2] - 42.6, q[:, 0] - 10.3); s = np.hypot(q[:, 0] - 11.4, q[:, 2] - 43.0); d = smin(d, ell(q, (11.5, 0, 43.0), (1.9, 1.5, 1.9)) - .12 * np.abs(np.cos(4.5 * a)), .3)
    for i in range(3): d = np.minimum(d, np.hypot(np.hypot(q[:, 1], q[:, 2] - 43.3 + .1 * i) - 1.25 + .06 * i, q[:, 0] - 4.2 - 1.1 * i) - .34)      # rings on the arms
    r = np.hypot(p[:, 0], p[:, 2] - 41.9); f = np.arctan2(p[:, 0], p[:, 2] - 41.9); sh = smax(ell(p * [1, 1, 1], (0, 0, 43.8), (3.5, 3.05, 3.1)) - .2 * np.abs(np.cos(6 * f)) ** .7 * ss(r, .5, 2), 41.6 - p[:, 2], .3); return np.minimum(np.minimum(d, sh), smax(np.hypot(p[:, 0], p[:, 1]) - 2.55, np.abs(p[:, 2] - 46.6) - .55, .3))    # scallop shell in the middle, collar
def grip(p): z = p[:, 2]; t = np.arctan2(p[:, 1], p[:, 0]); r = np.hypot(p[:, 0], p[:, 1]); return smax(r - 1.98 - .22 * np.abs(np.cos((2 * np.pi * z / 1.5 + t) / 2)) ** .6, np.maximum(46 - z, z - 60.0), .1)
def wire(p): z = p[:, 2]; t = np.arctan2(p[:, 1], p[:, 0]); r = np.hypot(p[:, 0], p[:, 1]); u = (2 * np.pi * z / 1.5 + t) / 2; e = np.arcsin(np.clip(np.cos(u), -1, 1)) / np.pi * 1.5; return np.maximum(np.hypot(r - 1.98, e) - .27, np.maximum(47 - z, z - 59.4))
def pommel(p):
    q = p - np.float32((0, 0, 62.6)); t = np.arctan2(q[:, 1], q[:, 0]); r = np.hypot(q[:, 0], q[:, 1]); d = ell(p, (0, 0, 62.7), (3.05, 3.05, 2.9)) - .24 * np.abs(np.cos(5 * t)) ** .7 * ss(r, .6, 1.8); d = smin(d, smax(r - 2.5, np.abs(p[:, 2] - 60.4) - .5, .3), .15); return np.maximum(smin(d, ball(p, (0, 0, 65.7), .95), .25), 60 - p[:, 2])
# ---- cape
def surface(n=521, m=700):                                                                     # middle surface of the cloth: points and directions outwards
    from torso import core; from frames import FLOOR
    v = np.linspace(0, 1, m); u = np.linspace(-1, 1, n); U, V = np.meshgrid(u, v); zc = 68.6 - 56.5 * V; R = Pc([12, 22, 31, 36, 42, 48, 54, 60, 66, 71], [25.8, 24.8, 23.4, 21.8, 19.4, 16.2, 13.2, 11.4, 10.4, 9.3])(zc)
    ph = U * (1.02 + .06 * V) * (1 - .10 * np.sin(np.pi * V)) + .10 * V ** 2; w = 4.3 * U + .35 * np.sin(3 * U + 1.0) + .3 * np.sin(2.1 * V * 2 + 2 * U) + .4; A_ = .25 + 2.1 * ss(V, .05, 1.0) ** .9; R = np.maximum(R, core(np.pi - np.abs(ph), zc) + 2.75 - 1.5 * ss(zc, 61, 66)); f = A_ * (np.abs(np.sin(w * np.pi / 2 * 1.0)) ** .8 - .35) + .30 * V * np.sin(9.1 * U + 5 * V) + .12 * np.sin(17 * U + 3 * V) * ss(V, 0, .3)
    z = Pc([10, 24, 41, 48.5, 54.5, 64.5, 72], [FLOOR - 1.6, FLOOR + 32, 41, 57.5, 63.5, 64.5 + UP, 72 + UP])(zc) + (1.2 * np.sin(5 * U + 1) + 2.2 * U ** 2 * 1.0 - .8 * f) * ss(V, .8, 1) - 1.6 * U ** 2 * (1 - ss(V, 0, .12)); P = np.stack([(R + f) * np.sin(ph), (R + f) * np.cos(ph), z], -1); n = np.cross(np.gradient(P, axis=1), np.gradient(P, axis=0)); n /= np.linalg.norm(n, axis=-1)[..., None]; return P, n * np.sign((n * np.stack([np.sin(ph), np.cos(ph), 0 * ph], -1)).sum(-1).mean())
UP = SIZE['SHZ'] - 66
def cape():
    """a real distance to the cloth, so that tight folds never run through themselves: h = height above the cloth, e = distance past its edge, b = millimetres up from the hem"""
    from scipy.spatial import cKDTree
    P, N = surface(); m, n = P.shape[:2]; T = cKDTree(P.reshape(-1, 3)); up = np.linalg.norm(np.diff(P, axis=0), axis=2)[::-1].cumsum(0)[::-1]; up = np.r_[up, 0 * up[:1]]; Q, M, B = P.reshape(-1, 3), N.reshape(-1, 3), up.reshape(-1)
    def field(p):
        r, i = T.query(p, workers=2); q = p - Q[i]; s = (q * M[i]).sum(1); a, c = np.divmod(i, n); rim = (a == 0) | (a == m - 1) | (c == 0) | (c == n - 1); e = np.sqrt(np.clip(r * r - s * s, 0, None)); return np.where(rim, s, np.sign(s) * r), np.where(rim, e, -1.), B[i] + np.where(a == m - 1, -e, 0)
    def slab(lo, hi, b0=-9, b1=999, o=0):
        def f(p): h, e, b = field(p); return np.maximum(np.maximum(np.abs(h - (lo + hi) / 2) - (hi - lo) / 2, e - o), np.maximum(b0 - b, b - b1)).astype(np.float32)
        return f
    lo, hi = P.reshape(-1, 3).min(0) - 2, P.reshape(-1, 3).max(0) + 2; mid = (lo[0], lo[1], lo[2]), (hi[0], hi[1], lo[2] + 16)
    return dict(cape=(slab(-.05, 1), lo, hi, .2), lining=(slab(-1, 0), lo, hi, .2), hem=(slab(.3, 1.3, -9, 2.6, .25), *mid, .15), hem2=(slab(.4, 1.28, 3.5, 4.4, .2), *mid, .15))
# ---- jetty
HOLES = [tuple(map(float, l.split())) for l in open(OUT + '/holes.txt')] if os.path.exists(OUT + '/holes.txt') else []       # x y kind(0 = foot, 1 = sword) angle
def nz(x, y, s): return np.sin(1.7 * x + s) * np.sin(.23 * y + 2.1 * s) + .6 * np.sin(4.1 * x + .31 * y + s * 3) + .5 * np.sin(7.3 * x - .17 * y + s) * np.sin(.11 * y + s)
def planks(p):
    x, y, z = p.T; a = .12; X = x * np.cos(a) + y * np.sin(a); Y = y * np.cos(a) - x * np.sin(a); k = np.floor(X / 9.4 + .5); u = X - 9.4 * k; h = -.45 + .18 * np.sin(k * 12.9 + 1) + .02 * u * np.sin(k * 7.7); kn = np.zeros_like(x)
    for kx, ky in ((-19, 9), (10, 17), (19.5, -12), (-9.5, -21), (1, 22)): r = np.hypot((X - kx) * 1.5, (Y - ky) * .8); kn += .22 * np.sin(5.5 * r) * g(r, 2.2)
    gr = .11 * nz(u * 1.3 + .5 * np.sin(.16 * Y + k), Y, k * 1.9) * 1.0 + kn; top = h - gr * .9 - .35 * np.abs(u / 4.7) ** 8; d = np.maximum(z - top, -4.2 - z); d = smax(d, np.abs(u) - 4.5, .4); under = np.maximum(np.maximum(z + 1.1, -4.2 - z), -99); d = np.minimum(d, under); d = np.maximum(d, np.hypot(x, y) - 34.2)
    for nx in np.unique(k): 
        for ny in (-1, 1): d = np.minimum(d, 9.) if abs(nx) > 3 else np.minimum(d, np.maximum(np.hypot(X - 9.4 * nx, Y - ny * np.sqrt(max(29.5 ** 2 - (9.4 * nx) ** 2, 1))) - .95, np.abs(z + .3) - .62 - .1 * nx * 0))
    return d
def rope(p):
    t = np.arctan2(p[:, 1], p[:, 0]); r = np.hypot(p[:, 0], p[:, 1]); d = None
    for i in range(3): a = 46 * t + i * 2 * np.pi / 3; e = np.hypot(r - 34.7 - .95 * np.cos(a), p[:, 2] + 1.9 - .95 * np.sin(a)) - 1.12 - .05 * np.sin(5 * np.arctan2(p[:, 2] + 1.9 - .95 * np.sin(a), r - 34.7 - .95 * np.cos(a)) + 150 * t); d = e if d is None else np.minimum(d, e)
    return np.maximum(d, -4.2 - p[:, 2])
JOBS = dict(blade=(blade, (-4, -2, -1), (4, 2, 48.5 + SIZE['SWL']), .12), guard=(guard, (-14, -4, 40), (14, 4, 48.5), .12), swordgrip=(grip, (-3, -3, 45), (3, 3, 61), .1), wire=(wire, (-3, -3, 46), (3, 3, 61), .09), pommel=(pommel, (-4, -4, 59), (4, 4, 68), .11), planks=(planks, (-36, -36, -5), (36, 36, 1.5), .24), rope=(rope, (-38, -38, -5), (38, 38, 1.2), .24))
if __name__ == '__main__':
    for n in sys.argv[1:]:
        save(n, march(*(JOBS[n] if n in JOBS else cape()[n])), .03 if n in ('cape', 'lining') else .012)
