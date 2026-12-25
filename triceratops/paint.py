"""Colours for every point: paint(v, f, material name) -> linear r, g, b and roughness. The patterns reuse the formulas of the model."""
import numpy as np, scipy.sparse as sp, preview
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
    a, b = np.radians(L['HY']), np.radians(L['HP']); q = v - (-78, -3, 58); x, y = np.cos(a) * q[:, 0] + np.sin(a) * q[:, 1], -np.sin(a) * q[:, 0] + np.cos(a) * q[:, 1]; return np.stack([np.cos(b) * x - np.sin(b) * q[:, 2], y, np.sin(b) * x + np.cos(b) * q[:, 2]], 1)
def paint(v, f, mat, part=''):
    v = v.astype(float); N = len(v); x, y, z = v.T; n = normals(v, f); rough = np.full(N, .62); one = np.ones((N, 1))
    if mat == 'fern': c = mix(one * lin(74, 92, 40), lin(118, 128, 62), .5 + fbm(v, 14)) * (.8 + .35 * ss(0, 14, z))[:, None]; return np.c_[mix(c, lin(120, 96, 56), .8 * ss(.45, .8, fbm(v, 18, 5))), np.full(N, .5)]
    if mat == 'stone': c = mix(one * lin(132, 124, 112), lin(92, 84, 76), .5 + fbm(v, 9)); return np.c_[c * (1 + .3 * noise(v, .9))[:, None], np.full(N, .8)]
    if mat == 'mud':
        fine, wide = cavity(v, f, n); c = mix(one * lin(122, 100, 74), lin(158, 136, 104), .5 + .8 * fbm(v, 30) + .35 * wide * -1); c = mix(c, lin(70, 55, 40), ss(.02, .30, fine) * .75 + ss(-.2, -1.2, z) * .6); c = mix(c, lin(60, 47, 35), ss(-.8, -2.5, z)); c = mix(c, lin(86, 92, 48), .55 * ss(.35, .8, fbm(v, 20, 8)) * ss(28, 48, abs(y)) * (z > -1)); return np.c_[c * (1 + .22 * fbm(v, 2.2, 4))[:, None], .9 - .25 * ss(-.2, -1, z)]
    if mat == 'eye':
        h = headspace(v); d = np.sign(h[:, 1].mean()); a, b = h[:, 0] + 18.5, h[:, 2] - 7.75; r = np.hypot(a, b); r[h[:, 1] * d < 7.3] = 9
        c = mix(one * lin(196, 128, 38), lin(120, 60, 18), ss(.7, 1.9, r) + .25 * noise(np.stack([np.arctan2(b, a) * 9, r, r], 1), .8)); c = mix(c, lin(58, 34, 20), ss(1.95, 2.35, r)); c = mix(c, lin(6, 5, 5), ss(.12, 0, np.hypot(a / .6, b) - .95)); return np.c_[c, np.full(N, .06)]
    fine, wide = cavity(v, f, n); T = tint(v, 2.2); big = fbm(v, 26); mid = fbm(v, 9, 3)
    if mat == 'knob': c = mix(one * lin(196, 174, 134), lin(136, 112, 80), .45 + .8 * mid + .5 * noise(v, 1.6, 2)); return np.c_[c * (1 - .5 * ss(0, .04, fine))[:, None], rough]
    if mat in ('horn', 'hoof'):
        if mat == 'hoof': c = mix(one * lin(74, 64, 53), lin(112, 96, 76), .5 + mid - .12 * z); return np.c_[c * (1 - .5 * ss(.0, .05, fine))[:, None], rough * .9]
        h = headspace(v); ax = np.linalg.svd(h - h.mean(0), full_matrices=False)[2][0]; t = (h - h.mean(0)) @ ax; q = np.abs(h - h.mean(0) - t[:, None] * ax).max(1); t = (t - t.min()) / np.ptp(t); t = t if q[t < .2].mean() > q[t > .8].mean() else 1 - t
        c = mix(one * lin(122, 100, 74), lin(188, 164, 122), ss(.05, .45, t)); c = mix(c, lin(70, 55, 42), ss(.55, 1, t + .12 * mid)); s = noise(np.stack([h @ np.cross(ax, (1, 0, 0)) * 3.2, h @ np.cross(ax, (0, 1, 0)) * 3.2, t * 2.5], 1), 1, 7); c = c * (1 + .20 * s + .12 * mid - .45 * ss(0, .05, fine))[:, None]; return np.c_[c, .42 + .1 * s]
    h = headspace(v); isf = 'frill' in part; ish = 'head' in part
    # body: dark back, brown flanks, pale belly, bands that break up into spots
    under = ss(-.05, -.8, n[:, 2]) * ss(62, 36, z); top = ss(48, 84, z + 7 * big)
    c = mix(one * lin(146, 123, 90), lin(88, 76, 57), .85 * top + .25 * mid); c = mix(c, lin(196, 176, 140), under)
    band = ss(.15, .75, np.sin(.40 * x + .9 * np.sin(.09 * z + 1) + 1.7 * big) + .7 * mid) * ss(40, 60, z + 9 * mid); band = band * ss(-62, -48, x) if not (isf or ish) else 0 * x
    c = mix(c, lin(58, 47, 35), .72 * band); c = mix(c, lin(104, 88, 68), .6 * ss(34, 16, z)); c = mix(c, lin(158, 136, 104), .55 * ss(9, 0, z + 5 * mid))
    if not (isf or ish): st = L['studs'](x, y, z, 6.2) * ss(40, 62, z); c = mix(c, lin(158, 134, 98), .42 * ss(.2, .8, st))
    if isf or ish:
        X, Y, Z = h.T; a, b = Y, L['frb'](X, Z) + 2; th = np.degrees(np.arctan2(a, b)); q = L['frv'](a, b - 2); 
        c = mix(one * lin(132, 108, 78), lin(94, 78, 58), .6 * ss(6, 16, Z) + .4 * mid)
        rust = ss(.42, .74, q + .12 * mid) * (Z > 4) * ss(-6, 0, X); c = mix(c, lin(124, 70, 40), .85 * rust); bars = ss(.1, .7, np.sin(np.radians(th * 14.75) + 1.1 * np.sin(np.radians(2 * th)) + .8 * big) + .6 * mid) * ss(.45, .75, q) * ss(1.0, .90, q) * ss(-6, 0, X); c = mix(c, lin(44, 33, 26), .85 * bars)
        c = mix(c, lin(190, 164, 122), .4 * ss(.95, 1.0, q) * ss(-9, 2, b) * isf)
        if ish:
            E = np.hypot((X + 18) / 2.3, (Z - 7.8) / 1.5); c = mix(c, lin(46, 37, 29), .85 * ss(2.3, 1.0, E) * ss(3, 5, np.abs(Y))); c = mix(c, lin(170, 146, 110), .7 * ss(-3, -9, Z) * ss(-40, -34, X)); c = mix(c, lin(140, 88, 56), .45 * ss(.2, .8, big + mid + .5) * ss(-30, -22, X) * ss(4, -3, Z) * ss(-14, -8, Z))
            k = ss(-39.6, -40.4, X + .22 * Z + .8 * np.sin(.5 * Z)); s = noise(np.stack([X * .5, Y * 1.5, Z * 2.2], 1), 1, 5); c = mix(c, lin(84, 70, 55) * 1.0, k); c = c * (1 + k * .25 * s)[:, None]; rough = rough - .22 * k
            c = mix(c, lin(30, 22, 18), ss(1.0, .6, np.sqrt((((X + 38.5) * .82 + (Z - 2.6) * .57) ** 2) / 5.6 + (((Z - 2.6) * .82 - (X + 38.5) * .57) ** 2) / 2.2)) * ss(2, 3.5, np.abs(Y)))
    c = c * (1 + .42 * (T - .5) + .16 * big + .14 * fbm(v, 3, 9))[:, None]
    c = c * (1 - .62 * ss(.01, .16, fine) - .22 * ss(.05, .5, wide) + .22 * ss(-.02, -.16, fine))[:, None]
    return np.c_[np.clip(c, 0, 1), np.clip(rough + .12 * (T - .5), .05, 1)]
