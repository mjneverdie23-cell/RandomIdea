"""Head: a dense skin of rings from the jaw to the crown with soft hills and valleys for the features, then the neck. x from the middle, y front negative, z = 0 a little above the chin, eyes at z = 18."""
from lib import *
from lib import man as _m
def solid(ms):
    import manifold3d as mf; x = mf.Manifold.batch_boolean([_m(m) for m in ms], mf.OpType.Add).to_mesh(); return trimesh.Trimesh(x.vert_properties[:, :3], x.tri_verts, process=False)
Z = np.arange(-10, 51, 4.)
def tab(v, T):
    u = np.abs((v[:, None] - Z[None]) / 4); b = (np.clip(2 - u, 0, 2) ** 3 - 4 * np.clip(1 - u, 0, 1) ** 3) / 6; return b @ np.array(T)
W = [5.4, 7.2, 10.0, 12.6, 14.6, 15.9, 16.7, 17.3, 17.7, 17.7, 17.7, 17.7, 17.7, 17.7, 17.7, 17.7]
F = [-15.0, -16.6, -17.6, -18.1, -18.4, -18.4, -18.3, -18.5, -19.2, -19.9, -20.3, -20.5, -20.5, -20.5, -20.5, -20.5]
K = [4, 6, 8, 11, 14.5, 17.5, 19.6, 20.9, 21.4, 21.6, 21.6, 21.6, 21.6, 21.6, 21.6, 21.6]
C = [-5, -4, -3, -1.5, 0, 1, 1.5, 1.5, 1.5, 1.5, 1.5, 1.5, 1.5, 1.5, 1.5, 1.5]
N = [1.86, 1.88, 1.92, 1.96, 2.02, 2.08, 2.14, 2.2, 2.22, 2.24, 2.24, 2.2, 2.15, 2.1, 2, 2]
EX, EY, EZ, ER = 7.9, -11.2, 18.0, 4.9                                                       # eyeball
def features(x, a, z):
    m = 4.7 + .011 * x * x + .03 * x                                                          # line between the lips, a hint of a smile on one side
    t = np.clip((21.5 - z) / 11, 0, 1); d = (1.1 + 4.0 * t ** 1.35 - .55 * g(z - 15.5, 3)) * g(np.clip(z - 21.5, 0, 9), 3.4) / (1 + np.exp(-(z - 9.75 + .05 * a * a) / .42)) * np.exp(-np.abs(a / (1.6 + .6 * t ** 1.5)) ** 2.2)   # bridge to tip
    d += .75 * g(a, 1.75) * g(z - 11.5, 1.5) + 1.75 * g(a - 2.45, .95) * g(z - 10.7, 1.15) - .4 * g(a - 3.45, .45) * g(z - 11.5, 1.2)     # ball of the nose, wings, crease behind them
    d += 1.35 * g(a, 7) * g(z - 4.7, 4.4)                                                      # mouth lies on a soft barrel
    d += (1.3 * g(z - m - 1.05 + .09 * a, np.maximum(1.0 - .07 * a, .3)) - .35 * g(a, .75) * g(z - m - 2.05, .6)) * np.exp(-(a / 4.7) ** 4) + 1.75 * g(z - m + 1.3 - .12 * a, 1.1) * np.exp(-(a / 3.7) ** 4)
    d += -1.05 * g(z - m, .26) * np.exp(-(a / 4.9) ** 6) - .5 * g(a - 5.3, .8) * g(z - m, 1.0) - .34 * g(a, .7) * g(z - 7.7, 1.2) + .2 * g(a - 1.3, .5) * g(z - 7.7, 1.3)
    d += .8 * g(a, 3.0) * g(z + 1.9, 2.0) - .6 * g(a, 4.2) * g(z - .7, 1.0)                 # chin, dent under the lip
    d += 1.15 * g(a - 11.8, 4.2) * g(z - 12.6, 3.3) - .75 * g(a - 11, 3.3) * g(z - 5.0, 3.8) - .22 * g(a - 3.8 - .62 * (10 - z), .8) * np.exp(-((z - 8) / 2.6) ** 4)   # cheekbone, hollow, smile line
    d += .8 * g(z - 23.2 + .02 * (a - 8) ** 2, 1.5) * np.exp(-((a - 7.6) / 6.2) ** 4) - .3 * g(a, 1.6) * g(z - 23.5, 1.8)          # brow
    d += -1.35 * g(a - 8.2, 5.3) * g(z - 18.4, 3.4) - 1.0 * g(a - 4.0, 1.4) * g(z - 18.9, 2.0) - .5 * g(a - 16, 2.5) * g(z - 21, 4) + .3 * g(a - 7, 5) * g(z - 28, 3)     # eye hollow, inner corner, temple, forehead
    return d
def lid(a, z):                                                                                 # skin over the eyeball, crease of the upper lid, tear bag
    s = EY + 2.3 - np.sqrt(np.clip(7.95 ** 2 - .9 * (a - EX + .9) ** 2 - 1.1 * (z - EZ) ** 2, .5, None))
    return s - .2 * g(z - 20.95 + .10 * (a - 7.6) ** 2, .45) + .5 * g(z - 21.75 + .085 * (a - 7.8) ** 2, .32) * np.exp(-((a - 8.1) / 4.6) ** 6) + .16 * g(z - 14.6 - .04 * (a - 8.2) ** 2, .4) * np.exp(-((a - 7.6) / 3.8) ** 4)
def eyew(a, z): return np.exp(-1.05 * (((a - EX) / 5.6) ** 2 + ((z - EZ) / 3.7) ** 2) ** 2)
def skin():
    s = np.linspace(-1, 1, 260, endpoint=False); t = np.r_[np.pi / 2 * (.6 * s + .4 * s ** 3), np.pi / 2 + np.pi * np.arange(70) / 70]; S, Co = np.sin(t), np.cos(t)
    v = np.r_[-5.2 + 3 * (1 - np.cos(np.pi / 2 * np.arange(16) / 16)), np.arange(-2.2, 26.4, .16), 26.4 + 17 * np.sin(np.pi / 2 * np.arange(44) / 44)]
    q = (.02 + .98 * np.sqrt(np.clip(1 - np.clip((-2.2 - v) / 3, 0, 1) ** 2, 0, 1)) * np.sqrt(np.clip(1 - np.clip((v - 25) / 18.4, 0, 1) ** 2.35, 0, 1)))[:, None]
    w, f, k, c, n = [tab(v, T)[:, None] for T in (W, F, K, C, N)]; m = (np.abs(S) ** n + np.abs(Co) ** n) ** (-1 / n); x = q * w * S * m; y = c + q * (-Co * (k - f) / 2 + np.abs(Co) * (f + k - 2 * c) / 2) * m; z = np.repeat(v[:, None], len(t), 1); a = np.abs(x)
    on = np.clip((-y - 2) / 6, 0, 1); e = eyew(a, z); y = y + on * (-features(x, a, z) * (1 - e) + e * (lid(a, z) - y))
    return np.stack([x, y, z + .34 * np.clip((16 - z) / 14, 0, 1) * np.clip(y + 13, 0, None) * (.35 + .65 * q)], -1)     # jaw rises towards the ear

_G = None
def depth(x, z):                                                                              # y of the front of the face at (x, z)
    global _G
    if _G is None:
        from scipy.interpolate import LinearNDInterpolator as L
        G = skin().reshape(-1, 3); G = G[(G[:, 1] < 0) & (np.abs(G[:, 0]) < 17)]; _G = L(G[:, [0, 2]], G[:, 1])
    return _G(x, z)
def outline(name, P): open(f'{OUT}/{name}.pts', 'w').write('[' + ', '.join(f'({x:.4f}, {z:.4f})' for x, z in P) + ']')
def curve(P, n=22): return spline(P, n)
up = [(3.4, 17.0), (4.5, 18.45), (6.3, 19.65), (8.5, 19.9), (10.7, 19.35), (12.4, 18.35)]; low = [(12.35, 18.25), (11.0, 16.55), (8.9, 15.75), (6.6, 15.75), (4.7, 16.35), (3.5, 16.95)]
lash = [(3.35, 16.95), (4.45, 18.65), (6.2, 20.0), (8.6, 20.45), (11.1, 20.05), (13.7, 19.5)]
def neck():                                                                                     # throat with the two cords that run from the ears to the collarbone
    z = np.linspace(-14.6, 7, 90)[:, None]; t = np.linspace(-np.pi, np.pi, 160, endpoint=False)[None]; w = np.interp(z, [-14.6, -10, -4, 1, 7], [7.0, 6.9, 6.75, 6.9, 6.6]); f = np.interp(z, [-14.6, -10, -4, 1, 7], [7.0, 7.0, 7.2, 7.8, 7.6]); cy = np.interp(z, [-14.6, -4, 7], [3.2, 2.7, 1.8]); a = np.abs(t)
    q = np.interp(z, [-14.6, -5, 4, 7], [.35, .8, 1.5, 1.7]); d = .45 * g(a - q, .20) + .28 * g(a, .30) * g(z + 6, 3.5) - .25 * g(a, .22) * g(z + 13.5, 2.5); return grid(np.stack([(w + d) * np.sin(t), cy - (f + d) * np.cos(t), z + 0 * t], -1))
if __name__ == '__main__':
    save('face', solid([grid(skin()), neck()]), .004); U, D = curve(up), curve(low); outline('eye', np.r_[U, D[1:-1]]); top = curve(lash); outline('lash', np.r_[top, curve([(13.7, 19.45), (12.8, 18.4), (12.3, 17.8)], 6)[1:], U[::-1][1:] * [1, 1] - [0, .25]])
    outline('lashlow', np.r_[curve([(12.5, 18.1), (11.1, 16.25), (8.9, 15.45), (7.4, 15.4)], 14), curve([(7.4, 15.8), (8.9, 15.9), (11.0, 16.75), (12.4, 18.4)], 14)])
    m = lambda x: 4.7 + .011 * x * x + .03 * x
    X = np.linspace(-5.0, 5.0, 41); a = np.abs(X); t = np.clip(1 - (a / 5.05) ** 2.6, 0, 1); outline('lip', np.r_[np.c_[X, m(X) + t * (2.15 - .1 * a) - .42 * g(a, .8) + .03], np.c_[X[::-1], m(X[::-1]) - .06 - 2.35 * np.clip(1 - (a / 4.85) ** 2.2, 0, 1) ** .8]])
    B = []                                                                                     # eyebrows: small combed strokes
    for i in range(26):
        u = i / 25; x = 3.4 + 10.6 * u; z = 23.6 + 2.5 * np.sin(u * 2.15) ** 1.2 - 1.35 * u * u; sl = np.array([.72, .42 - .47 * u + (-.35 if u > .6 else 0)]); L = 1.7 - .4 * u; h = (.62 - .3 * u) * (.45 + .55 * min(i / 4, 1))
        for k in (-1, 1):
            c = np.array([x, z + k * h * .45]); q = c + np.linspace(-.5, .5, 9)[:, None] * sl * L + np.array([0, -k * .15]) * np.linspace(0, 1, 9)[:, None]; w = .30 * np.sin(np.linspace(.12, .97, 9) * np.pi) ** .6; y = depth(q[:, 0], q[:, 1]); th = np.linspace(0, 2 * np.pi, 10, endpoint=False)
            nrm = np.array([-sl[1], sl[0]]) / np.linalg.norm(sl); R = [np.c_[q[j, 0] + nrm[0] * w[j] * np.cos(th), y[j] - .06 - .30 * np.sin(th) * w[j] / .3, q[j, 1] + nrm[1] * w[j] * np.cos(th)] for j in range(9)]
            for s in (1, -1): B.append(grid(np.array(R) * [s, 1, 1]))
    for b in B:
        if b.volume < 0: b.invert()
    save('brow', join(B))
