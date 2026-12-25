"""Colours for every point: paint(v, f, material name) -> linear r, g, b and roughness. The patterns reuse the formulas of the model."""
import numpy as np, scipy.sparse as sp, preview; from scipy.sparse import csgraph
L = preview.load(['lib.sculta', 'skull.sculta'])
ss, gs = L['ss'], L['gs']; lin = lambda *c: (np.array(c) / 255.0) ** 2.2
def tint(v, s):                                                          # one random number for each scale of the net
    x, y, z = v.T; c = L['cells']((.80 * x + .36 * y + .48 * z) / s, (-.60 * x + .48 * y + .64 * z) / s, (-.80 * y + .60 * z) / s, 9.5); w = sum(a for a, b in c); return sum(a * b for a, b in c) / w
def noise(v, s, seed=0):                                                 # smooth random pattern, blobs of size s, about -1..1
    p = v / s; i = np.floor(p); t = p - i; t = t * t * (3 - 2 * t); out = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1): n = (i[:, 0] + a) + 1009 * (i[:, 1] + b) + 1018081 * (i[:, 2] + c); out = out + preview.rand(n, 50 + seed) * np.abs(1 - a - t[:, 0]) * np.abs(1 - b - t[:, 1]) * np.abs(1 - c - t[:, 2])
    return 2 * out - 1
def fbm(v, s, seed=0): return (noise(v, s, seed) + .5 * noise(v, s / 2.1, seed + 1) + .25 * noise(v, s / 4.3, seed + 2)) / 1.4
def mix(a, b, t): return a + (b - a) * np.clip(t, 0, 1)[:, None]
def normals(v, f):
    n = np.zeros_like(v); t = v[f]; c = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
    for k in range(3): np.add.at(n, f[:, k], c)
    return n / np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]
def cavity(v, f, n):                                                     # mm below the average of the surroundings: fine grooves, wide hollows
    e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); N = len(v); A = sp.csr_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (N, N)); A = A + A.T; A.data[:] = 1; A = sp.diags(1 / np.maximum(np.asarray(A.sum(1)).ravel(), 1)) @ A
    out, a = [], v
    for k in (5, 25):
        for _ in range(k): a = A @ a
        out.append(((a - v) * n).sum(1))
    return out
def headspace(v):                                                        # undo seat()
    a, b = np.radians(L['HY']), np.radians(L['HP']); q = v - (-80, -2.4, 47); x, y = np.cos(a) * q[:, 0] + np.sin(a) * q[:, 1], -np.sin(a) * q[:, 0] + np.cos(a) * q[:, 1]; return np.stack([np.cos(b) * x - np.sin(b) * q[:, 2], y, np.sin(b) * x + np.cos(b) * q[:, 2]], 1)
def paint(v, f, mat, part=''):
    v = v.astype(float); N = len(v); x, y, z = v.T; n = normals(v, f); rough = np.full(N, .62); one = np.ones((N, 1))
    if mat == 'fern': c = mix(one * lin(74, 92, 40), lin(118, 128, 62), .5 + fbm(v, 14)) * (.8 + .35 * ss(0, 14, z))[:, None]; return np.c_[mix(c, lin(120, 96, 56), .8 * ss(.45, .8, fbm(v, 18, 5))), np.full(N, .5)]
    if mat == 'stone': c = mix(one * lin(132, 124, 112), lin(92, 84, 76), .5 + fbm(v, 9)); return np.c_[c * (1 + .3 * noise(v, .9))[:, None], np.full(N, .8)]
    if mat == 'mud':
        fine, wide = cavity(v, f, n); c = mix(one * lin(122, 100, 74), lin(158, 136, 104), .5 + .8 * fbm(v, 30) + .35 * wide * -1); c = mix(c, lin(70, 55, 40), ss(.02, .30, fine) * .75 + ss(-.2, -1.2, z) * .6); c = mix(c, lin(60, 47, 35), ss(-.8, -2.5, z)); c = mix(c, lin(86, 92, 48), .55 * ss(.35, .8, fbm(v, 20, 8)) * ss(28, 48, abs(y)) * (z > -1)); return np.c_[c * (1 + .22 * fbm(v, 2.2, 4))[:, None], .9 - .25 * ss(-.2, -1, z)]
    if mat == 'eye':
        h = headspace(v); d = np.sign(h[:, 1].mean()); a, b = h[:, 0] + 14, h[:, 2] - 3.7; r = np.hypot(a, b) * 1.38; r[h[:, 1] * d < 9.3] = 9
        c = mix(one * lin(190, 132, 44), lin(112, 62, 22), ss(.7, 1.9, r) + .25 * noise(np.stack([np.arctan2(b, a) * 9, r, r], 1), .8)); c = mix(c, lin(58, 34, 20), ss(1.95, 2.35, r)); c = mix(c, lin(6, 5, 5), ss(.12, 0, 1.38 * np.hypot(a / .6, b) - .95)); return np.c_[c, np.full(N, .06)]
    fine, wide = cavity(v, f, n); T = tint(v, 2.2); big = fbm(v, 26); mid = fbm(v, 9, 3)
    if mat in ('scute', 'club'):                                             # horn-covered bone: dark at the foot, pale worn crest, fine streaks up the slopes
        if mat == 'club': u, one2 = ss(-.02, -.5, wide) * .5 + .2, np.zeros(N)
        else:
            n1, k = csgraph.connected_components(sp.csr_matrix((np.ones(len(f)), (f[:, 0], f[:, 1])), (N, N)) + sp.csr_matrix((np.ones(len(f)), (f[:, 1], f[:, 2])), (N, N)), directed=False)
            q = headspace(v) + (12, 0, 0) if 'horn' in part else v - np.stack([np.bincount(k, x)[k] / np.bincount(k)[k], L['swing'](x), 0 * x + 38], 1); d = np.linalg.norm(q, axis=1); lo, hi = np.full(n1, 1e9), np.zeros(n1); np.minimum.at(lo, k, d); np.maximum.at(hi, k, d); u = (d - lo[k]) / (hi - lo)[k]; one2 = preview.rand(k.astype(float), 77) - .5
        c = mix(one * lin(74, 62, 47), lin(122, 102, 74), ss(.12, .6, u + .10 * mid)); c = mix(c, lin(172, 148, 110), .8 * ss(.62, 1, u + .12 * noise(v, 1.5, 4))); c = mix(c, lin(66, 56, 45), .5 * ss(.1, .7, fbm(v, 5, 11)))
        return np.c_[c * (1 + .28 * one2 + .18 * noise(v, .8, 3) - .6 * ss(0, .06, fine) - .25 * ss(.05, .4, wide) + .25 * ss(-.01, -.07, fine))[:, None], np.clip(.55 + .15 * noise(v, 1.1, 6), .3, .8)]
    if mat == 'hoof': c = mix(one * lin(74, 64, 53), lin(112, 96, 76), .5 + mid - .12 * z); return np.c_[c * (1 - .5 * ss(.0, .05, fine))[:, None], rough * .9]
    # body: slate and olive back, ochre flanks, pale belly, warm patches between the plates
    T = tint(v, 1.9); lift = z + .16 * np.maximum(0, x - 40); under = ss(-.05, -.8, n[:, 2]) * ss(46, 26, z); top = ss(38, 62, lift + 6 * big); ish = 'head' in part
    c = mix(one * lin(150, 118, 80), lin(74, 70, 58), .9 * top + .25 * mid); c = mix(c, lin(198, 176, 138), under); c = mix(c, lin(148, 84, 48), .55 * ss(.15, .7, big + .8 * mid) * ss(30, 40, lift) * ss(62, 50, lift)); c = mix(c, lin(100, 84, 64), .55 * ss(26, 12, z)); c = mix(c, lin(158, 136, 104), .55 * ss(8, 0, z + 5 * mid))
    if not ish: st = L['studs'](x, y, z, 4.3) * ss(32, 46, lift); c = mix(c, lin(166, 142, 104), .5 * ss(.15, .75, st))
    else:
        X, Y, Z = h = headspace(v).T; E = L['eye'](X, Z); tp = ss(-1, 3, Z + .15 * (X + 14)); t2 = tint(headspace(v), 5.2)
        c = mix(one * lin(150, 120, 84), lin(92, 84, 68), .85 * tp + .3 * mid); c = c * (1 + .55 * tp * (t2 - .5))[:, None]; c = mix(c, lin(184, 158, 120), .6 * ss(-4, -8, Z)); c = mix(c, lin(152, 84, 48), .5 * ss(.1, .7, big + mid + .4) * ss(-24, -16, X) * ss(2, -3, Z) * ss(-9, -5, Z))
        c = mix(c, lin(44, 36, 29), .8 * ss(2.2, 1.0, E) * ss(5, 7, np.abs(Y))); k = L['beakm'](X, Z); c = mix(c, lin(82, 70, 56), k); c = c * (1 + k * .25 * noise(np.stack([X * .5, Y * 1.5, Z * 2.2], 1), 1, 5))[:, None]; rough = rough - .2 * k; c = mix(c, lin(28, 21, 17), ss(1.0, .6, L['nostril'](X, Z)) * ss(2, 3.5, np.abs(Y)))
    c = c * (1 + .42 * (T - .5) + .16 * big + .14 * fbm(v, 3, 9))[:, None]
    c = c * (1 - .62 * ss(.01, .16, fine) - .22 * ss(.05, .5, wide) + .22 * ss(-.02, -.16, fine))[:, None]
    return np.c_[np.clip(c, 0, 1), np.clip(rough + .12 * (T - .5), .05, 1)]
