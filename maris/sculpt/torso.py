"""Torso in standing position (floor = 0): shirt, open coat with lapels and a pleated skirt, breeches, sash, neckerchief, buckle."""
from lib import *; import sys
UP = SIZE['SHZ'] - 66; LONG = Pull([-40, 24, 41, 48.5, 54.5, 64.5, 72, 100], [-160, -.6, 41, 57.5, 63.5, 64.5 + UP, 72 + UP, 100 + UP]); LOW = Pull([-40, 41, 48.5, 100], [-40, 41, 57.5, 109])      # skirt, waist and chest; breeches
Zb = [36, 39, 42, 45, 48, 50.5, 53, 56, 59, 62, 65, 67.5, 70, 72, 74]
P = {'w': [11.2, 13.0, 13.6, 13.2, 11.8, 10.4, 9.7, 10.0, 11.0, 12.1, 12.7, 12.2, 10.6, 9.0, 8.2], 'f': [6.0, 7.2, 7.8, 7.9, 7.4, 7.0, 6.9, 7.6, 8.8, 9.3, 8.7, 7.9, 7.2, 6.9, 6.8], 'b': [6.6, 8.0, 8.8, 8.8, 7.8, 6.9, 6.6, 6.8, 7.3, 7.7, 7.9, 7.7, 7.2, 6.8, 6.6]}
from scipy.interpolate import CubicSpline, PchipInterpolator
Cs = {k: PchipInterpolator(Zb, v) for k, v in P.items()}
def pol(p): return np.arctan2(p[:, 0], -p[:, 1]), np.hypot(p[:, 0], p[:, 1])                    # angle: 0 = front, + = her left
def sup(t, w, f, b, n): c, s = np.cos(t), np.abs(np.sin(t)); d = np.where(c > 0, f, b); return ((np.abs(c) / d) ** n + (s / w) ** n) ** (-1 / n)
def core(t, z): z = np.clip(z, 36, 74); return sup(t, Cs['w'](z), Cs['f'](z), Cs['b'](z), 2.25)
def poly(x, z, V):                                                                             # signed distance to a polygon, negative inside
    V = np.float32(V); d = np.full(x.shape, 1e9, np.float32); s = np.ones_like(d); n = len(V)
    for i in range(n):
        a, b = V[i], V[i - 1]; e = b - a; wx, wz = x - a[0], z - a[1]; h = np.clip((wx * e[0] + wz * e[1]) / (e @ e), 0, 1); d = np.minimum(d, (wx - e[0] * h) ** 2 + (wz - e[1] * h) ** 2); c = np.stack([z >= a[1], z < b[1], e[0] * wz > e[1] * wx]); s = np.where(c.all(0) | (~c).all(0), -s, s)
    return s * np.sqrt(d)
FS = [(0.0, 57.5, .55, 0, .5, .5, .35, .32), (0.1, 55.6, -.6, 0, .6, .45, .35, .3), (-.25, 60, 1.4, 0, .35, .5, .35, .25), (.3, 61.6, -1.5, 0, .35, .5, .35, .22), (0, 65.5, .8, 0, .3, .45, .3, .2)]
def shirt(p):
    t, r = pol(p); z = p[:, 2]; d = r - core(t, z) - folds(t, z, FS) - .28 * ss(.75 - np.abs(p[:, 0]), 0, .12) * (p[:, 1] < 0); return np.maximum(d, np.maximum(z - 71.5, 47 - z))
# --- coat
FC = [(1.05, 62.5, -5.5, 0, .5, .9, .55, .55), (1.0, 59.6, -4.6, 0, .55, .8, .5, .5), (1.2, 56.6, -2.8, 0, .6, .7, .45, .45), (1.75, 58.4, 3.4, 0, .5, .8, .5, .5), (1.9, 61.2, 4.4, 0, .45, .8, .5, .5), (2.5, 57, 1.8, 0, .7, .7, .5, .45), (2.75, 60.2, 3, 0, .6, .8, .5, .4), (2.2, 55, -1.2, 0, .7, .6, .4, .4)]
FC += [(-a, z + .7, -s, 0, l, u, d, k) for a, z, s, c, l, u, d, k in FC]
def V(z): return np.interp(z, [50, 53, 60, 66, 70, 74], [.5, .9, 3.0, 4.9, 6.0, 6.6])                # opening of the coat
_seam = lambda t, z: -.22 * (g(np.abs(t) - np.interp(z, [50, 60, 70], [1.02, .98, 1.12]), .018) + g(np.abs(t) - 2.45, .018) + g(np.abs(t) - np.pi, .02))
def body(p):
    t, r = pol(p); z = p[:, 2]; d = r - core(t, z) - .95 - folds(t, z, FC) - _seam(t, z); k = np.minimum(ball(real(p), (9.6, 0, SIZE['SHZ']), 6.0), ball(real(p), (-9.6, 0, SIZE['SHZ']), 6.0)); d = smin(d, k, 1.6)
    return np.maximum(np.maximum(d, z - 72.4 + .12 * np.abs(p[:, 0])), 47.5 - z)
def coat_top(p): x, z = np.abs(p[:, 0]), p[:, 2]; return smax(body(p), np.where(p[:, 1] < 0, V(z) - x, -9), .25)
LAP = [(.7, 52.4), (3.0, 59.6), (4.95, 65.6), (6.1, 70), (6.9, 73.5), (10.4, 71.6), (10.5, 67.3), (8.5, 66.5), (10.6, 65.3), (8.6, 60.2), (4.6, 55.2)]
def lapel(p, off=0, grow=0):
    t, r = pol(p); x, z = np.abs(p[:, 0]), p[:, 2]; q = poly(x, z, LAP) - grow; d = r - core(t, z) - 1.75 - off - .35 * g(q + .1, .6) - .3 * ss(-q, 0, 3); k = np.minimum(ball(real(p), (9.6, 0, SIZE['SHZ']), 6.55 + off), ball(real(p), (-9.6, 0, SIZE['SHZ']), 6.55 + off)); d = smin(d, k, 1.4)
    return np.maximum(np.maximum(smax(smax(d, q, .3), -(d + 1.6), .1), p[:, 1] + 1), z - 69.6), q
def piping(p): d, q = lapel(p, .3, .16); return smax(d, -(q + .62), .25)
# skirt of the coat
def skR(t, z, o=0):
    u = np.clip((53 - z) / 22, 0, 1.1); w, f, b = 10.3 + 11.7 * u ** .85, 7.7 + 10.9 * u ** .9, 7.2 + 12.0 * u ** .85; a = (.15 + 1.55 * u ** 1.3) * ss(z, 50.5, 45.5)
    s = np.abs(np.sin(4.5 * t + .5 * np.sin(2 * t + .6) + .35 * np.sin(3.1 * t + 1.7 + 1.2 * u))) ** .72; return sup(t, w, f, b, 2.1) + a * (s - .62) + .35 * u * np.sin(11 * t + 2 * u + 1.5 * np.sin(3 * t)) * .5 + o + .3 * g((z - hem(t)) * 2 - .3, .5)
def hem(t): return 31.6 + 1.3 * np.cos(t) + .5 * np.sin(4 * t + 1)
def wedge(p): z = p[:, 2]; x = np.abs(p[:, 0] - .25); return np.where(p[:, 1] < 0, 1.0 + np.clip(51.2 - z, 0, 40) ** 1.12 * .37 - x, np.where(z < 44, .25 + (44 - z) * .13 - x, -5))
def skirt(p, o=0, th=1.5):
    t, r = pol(p); z = p[:, 2]; R = skR(t, z, o); d = (r - R) * .85; return smax(smax(smax(d, -(d + th), .3), np.maximum(hem(t) - z, z - 51.8), .3), wedge(p), .35)
def skirt_trim(p): t, r = pol(p); z = p[:, 2]; e = np.minimum((z - hem(t)) * NOW['k'] - .15, np.where(z < 52, -wedge(p) - .15, 9)); d = skirt(p, .36, 2.1); d = smin(d, 9 + 0 * d, .1); return smax(d, np.minimum(np.abs(e - .72) - .6, np.abs(e - 2.15) - .27), .22)
def flap(p, o=0, gr=0):
    t, r = pol(p); z = p[:, 2]; R = skR(t, z); q = poly((np.abs(t) - 1.12) * 15, real(p)[:, 2] - LONG.up(43.6) + 43.6, [(-3.6, 45.6), (3.6, 45.6), (3.7, 42.4), (1.9, 41.6), (0, 42.3), (-1.9, 41.6), (-3.7, 42.4)]) - gr; d = (r - R - .75 - o) * .85; return smax(smax(d, -(d + 1.6), .1), q, .3), q
def coat_low(p): return np.minimum(skirt(p), flap(p)[0])
def flap_trim(p): d, q = flap(p, .3, .14); return smax(d, -(q + .6), .25)
def silver(p):
    d = np.minimum(np.minimum(piping(p), skirt_trim(p)), flap_trim(p))
    for x, y, z, br in BUT: q = real(p) - np.float32((x, y, z)); n = np.float32((x * .55, y, 0)); n /= np.linalg.norm(n); h = q @ n; rr = np.sqrt(np.clip((q * q).sum(1) - h * h, 0, None)); d = np.minimum(d, smax(np.minimum(np.abs(h) - .55 - .35 * np.clip(1 - (rr / br / .72) ** 2, 0, 1), 9), rr - br, .22))
    return d
def onto(f, x, z, y0=-20):                                                                     # y of the front of f at (x, z)
    y = np.arange(y0, 0, .02, np.float32); d = LONG(f)(np.c_[np.full(len(y), x), y, np.full(len(y), z)].astype(np.float32)); return y[np.argmax(d < 0)]
BUT = []
def buttons():
    for s in (1, -1):
        for x, z in ((8.6, 63.0), (7.95, 61.5), (7.15, 60.0), (6.2, 58.4), (5.05, 56.8)): z = LONG.up(z); BUT.append((s * x, onto(lambda p: lapel(p)[0], s * x, z), z, 1.05))
        for a in (0,): t = s * (1.12 + a / 15); R = skR(np.array([t]), np.array([43.4]))[0] + .8; BUT.append((R * np.sin(t), -R * np.cos(t), LONG.up(43.6) - .2, .85))
def breeches(p):
    t, r = pol(p); z = p[:, 2]; F = [(.55, 42.2, 3.2, 0, .4, .7, .45, .35), (-.6, 41.6, -3.0, 0, .4, .7, .45, .35), (.7, 45, 1.5, 0, .4, .6, .4, .25), (-.65, 44.6, -1.2, 0, .4, .6, .4, .25), (.85, 39.6, 4.5, 0, .3, .6, .4, .3), (-.9, 39.2, -4.5, 0, .3, .6, .4, .3)]
    d = r - core(t, z) - .1 - folds(t, z, F); k = np.minimum(ball(p, (7.6, 0, 42), 6.3), ball(p, (-7.6, 0, 42), 6.3)); d = smin(d, k, 1.2); d = np.maximum(smax(d, 37.6 - z, 3.0), z - 50)
    return d
def trousers(p):                                                                              # both legs grow out of the hips, down into the boots
    from limbs import THIGH, thigh; from frames import leg
    d = LOW(breeches)(p)
    for s in 'LR': q = p * np.float32((1 if s == 'L' else -1, 1, 1)); M = np.linalg.inv(leg(s)[0]); d = smin(d, THIGH(thigh)((q @ M[:3, :3].T + M[:3, 3]).astype(np.float32)), 3.5)
    return d
def sash(p):
    t, r = pol(p); z = p[:, 2]; c = 51.6 + .7 * np.sin(t + .4); u = (z - c) / 2.9; R = core(t, z) * .55 + (core(t, np.full_like(z, 51.6))) * .45 + 2.1; k = np.abs(np.sin(np.pi * (1.35 * u + .32 * np.sin(2 * t + .5) + .22 * np.sin(5 * t + 1)))) ** .7
    d = r - (R + .55 * (k - .4) + .3 * np.sqrt(np.clip(1 - u * u, 0, 1))) ; return np.maximum(smax(d, np.abs(z - c) - 2.9, .9), -(r - core(t, z) + 1))
def ribbon(Q, w, h, k=2.2, n=70, seed=0):                                                      # cloth end with long folds; Q = centre line
    t = np.linspace(0, 1, n); q = spline(Q, n); c = np.c_[0 * t, 0 * t, q[:, 2]]; T = np.gradient(q, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; N = q - c; N -= (N * T).sum(1)[:, None] * T; N /= np.linalg.norm(N, axis=1)[:, None]; B = np.cross(T, N); W = w * (.4 + .6 * ss(t, 0, .75)); u = np.linspace(-1, 1, 41)
    e = 1.0 - .25 * np.abs(np.linspace(-1, 1, 41) - .4); q = q[:, None] + (T * 1.0)[:, None] * ((t[:, None] ** 6) * (e[None] - 1) * 6)[..., None]; f = h * (.55 * np.sin(np.pi * k * u[None] + 1.3 * np.sin(3 * t[:, None] + seed) + seed) * (.5 + .5 * t[:, None])); ed = np.clip(1 - np.abs(u) ** 8, 0, 1)[None] ** .5
    top = q + B[:, None] * (W[:, None] * u[None])[..., None] + N[:, None] * (f + .62 * ed + .06)[..., None]; bot = q + B[:, None] * (W[:, None] * u[None])[..., None] + N[:, None] * (f - .62 * ed - .06)[..., None]; return grid(np.concatenate([top, bot[:, ::-1]], 1))
def solid(ms):
    import manifold3d as mf; r = mf.Manifold.batch_boolean([mf.Manifold(mf.Mesh((m if m.volume > 0 else (m.invert(), m)[1]).vertices.astype(np.float32), m.faces.astype(np.uint32))) for m in ms], mf.OpType.Add); x = r.to_mesh(); return trimesh.Trimesh(x.vert_properties[:, :3], x.tri_verts, process=False)
def knot(c, R, s=1): return lambda p: ell(p, c, (2.5 * s, 1.9 * s, 2.1 * s), R) - .32 * np.abs(np.sin(2.6 * ((p - np.float32(c)) @ np.float32(R))[:, 2] + 1.1 * ((p - np.float32(c)) @ np.float32(R))[:, 0])) ** .7
def scarf(p):                                                                                 # neckerchief rolled round the neck
    q = p - np.float32((0, .5, 0)); t = np.arctan2(q[:, 0], -q[:, 1]); r = np.hypot(q[:, 0], q[:, 1]); z = q[:, 2] - (71.4 - 1.5 * np.cos(t) + .5 * np.sin(t)); a = np.arctan2(z, r - 9.9); rr = np.hypot((r - 9.9) / 1.05, z / 1.15); tw = np.abs(np.sin(1.5 * a + 2 * t + .8 * np.sin(3 * t))) ** .65; tw2 = np.abs(np.sin(2.5 * a - t + 1)) ** .7
    return np.maximum(rr - (2.35 + .62 * (tw - .5) + .28 * (tw2 - .5)), 8.0 - r)
def buckle(p):
    q = p - np.float32((0, BK, 51.7)); r = np.hypot(q[:, 0], q[:, 2]); a = np.arctan2(q[:, 2], q[:, 0]); d = smax(r - 3.7, np.maximum(-q[:, 1] - .8, q[:, 1] - 2.0), .3); rope = np.hypot(r - 3.5, q[:, 1] + .7) - .62 - .14 * np.sin(14 * a + 5 * (r - 3.5)); wave = np.abs(q[:, 2] + .7 - .95 * np.abs(np.sin(1.05 * q[:, 0] + .3)) ** .6) - .28; w2 = np.abs(q[:, 2] + 1.7 - .8 * np.abs(np.sin(1.05 * q[:, 0] + 1.7)) ** .6) - .24
    rel = np.maximum(smin(smin(wave, w2, .1), np.hypot(q[:, 0] - .1, q[:, 2] - 1.75) - .75, .1), np.maximum(r - 2.9, np.abs(q[:, 1] + .9) - .42)); return np.minimum(np.minimum(d, rope), rel)
BK = onto(sash, 0, LONG.up(51.7)) - .15; B0 = LONG.up(51.7) - 51.7
if __name__ == '__main__':
    j = sys.argv[1]
    if j == 'shirt': save(j, march(LONG(shirt), (-14, -11, 46.5), (14, 10, 72 + UP), .17))
    if j == 'coat': save(j, march(LONG(lambda p: np.minimum(np.minimum(coat_top(p), lapel(p)[0]), np.where(p[:, 2] < 55, coat_low(p), 9))), (-25, -22, 11), (25, 22, 74.5 + UP), .2))
    if j == 'trim': buttons(); save(j, march(LONG(silver), (-25, -22, 11), (25, 22, 74.5 + UP), .16, 6))
    if j == 'breeches': save(j, march(trousers, (-24, -11, 42 - SIZE['THL'] - 12), (24, 11, 61), .19))
    if j == 'sash':
        a = march(LONG(sash), (-15, -13, 52), (15, 12, 66), .16); Rk = rot([0, 0, 1], -52); c = (8.8, -7.2, 51.2); k = march(knot(c, Rk), (4, -12, 46), (14, -2, 56), .13); k.apply_translation([0, 0, B0]); save(j, solid([a, k] + [LONG.mesh(m) for m in (ribbon([(8.8, -7.6, 51.5), (10.2, -9.2, 48.5), (11.4, -12.0, 43), (12.0, -14.6, 37), (12.6, -16.2, 31)], 2.7, .8, seed=1), ribbon([(9.4, -7.0, 51), (11.8, -8.0, 48), (14.2, -9.8, 42.5), (15.8, -11.6, 36.5)], 2.3, .7, 1.8, seed=2.4))]))
    if j == 'scarf':
        a = march(scarf, (-13.5, -13, 65.5), (13.5, 14, 77), .15); c = (1.2, -12.0, 68.2); k = march(knot(c, rot([0, 0, 1], -6), .92), (-3, -15.5, 64), (5.5, -8, 72.5), .12); m = solid([a, k] + [ribbon([(1.2, -12.2, 68), (2.6, -12.4, 65), (3.6, -11.9, 61), (3.9, -11.0, 56.5)], 2.3, .7, 1.8, seed=.7), ribbon([(.8, -12.2, 68), (-.8, -12.5, 65.4), (-2.0, -12.2, 62.2), (-2.3, -11.6, 59.5)], 2.0, .65, 1.6, seed=3)]); m.apply_translation([0, 0, UP]); save(j, m)
    if j == 'buckle': m = march(buckle, (-4.8, BK - 2.2, 46.8), (4.8, BK + 2.4, 56.6), .1); m.apply_translation([0, 0, B0]); save(j, m)
