"""Colours for every point: paint(v, f, material name) -> linear r, g, b and roughness. The patterns reuse the formulas of the model."""
import sys, os, numpy as np, scipy.sparse as sp; from scipy.spatial import cKDTree
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.append(HERE + '/../../dinosaurs/spinosaurus'); import preview
E = preview.E; E['b3'] = lambda t: (np.maximum(0, 2 - abs(t)) ** 3 - 4 * np.maximum(0, 1 - abs(t)) ** 3) / 6; E['spl'] = lambda T, h, x: sum(v * E['b3']((np.asarray(x) - k) / h) for k, v in T); E['pick'] = lambda w, a, b: a + (b - a) * np.clip(w, 0, 1)
L = preview.load([f'{HERE}/{f}.sculta' for f in ('lib', 'places', 'plate', 'dragonskin', 'wing')], Q=1); ss, gs = L['ss'], L['gs']; lin = lambda *c: (np.array(c) / 255.0) ** 2.2
BACK, FLANK, WARM, BELLY, FOOT = (33, 42, 37), (66, 80, 58), (104, 74, 40), (186, 150, 96), (30, 31, 28)
SAIL = (150, 34, 14), (222, 96, 24), (30, 16, 14)
WEB, WEBLIT, WEBDARK = (92, 24, 15), (154, 56, 24), (30, 17, 15)
T_ = np.linspace(0, 1, 300); FT = cKDTree(np.concatenate([np.stack([L[f'F{k}{c}'](T_) for c in 'XYZ'], 1) for k in (1, 2, 3, 4)] + [np.stack([L[f'ARM{c}'](T_) for c in 'XYZ'], 1)]))
def tint(v, s): x, y, z = v.T; c = L['dcells']((.80 * x + .36 * y + .48 * z) / s, (-.60 * x + .48 * y + .64 * z) / s, (-.80 * y + .60 * z) / s, 11, 0, 0, 0); return sum(a * b for a, b, _ in c) / sum(a for a, _, _ in c)   # one random number for each scale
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
    for k in range(3): n[:, k] = sum(np.bincount(f[:, i], c[:, k], len(v)) for i in range(3))
    return n / np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]
def cavity(v, f, n):                                                     # mm below the average of the surroundings: fine grooves, wide hollows
    e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); N = len(v); A = sp.csr_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (N, N)); A = A + A.T; A.data[:] = 1; A = sp.diags(1 / np.maximum(np.asarray(A.sum(1)).ravel(), 1)) @ A; out, a = [], v
    for k in (5, 20):
        for _ in range(k): a = A @ a
        out.append(((a - v) * n).sum(1))
    return out
def paint(v, f, mat, part=''):
    v = v.astype(float); N = len(v); x, y, z = v.T; n = normals(v, f); one = np.ones((N, 1)); big = fbm(v, 24); mid = fbm(v, 8, 3); out = lambda c, r: np.c_[np.clip(c, 0, 1), np.clip(np.broadcast_to(r, N), .05, 1)]
    X, Y, Z = L['headx'](x, y, z), L['heady'](x, y), L['headz'](x, y, z)
    if mat == 'mouth': return out(mix(one * lin(150, 54, 50), lin(196, 104, 90), .5 + mid) * (1 + .15 * noise(v, .8))[:, None], .3)
    if mat == 'tooth': return out(mix(one * lin(214, 198, 160), lin(146, 116, 76), .3 + .7 * noise(v, 1.4, 3)), .26)
    if mat == 'claw': return out(mix(one * lin(24, 21, 20), lin(82, 70, 56), .3 + mid + .3 * noise(v, .9)), .32)
    if mat == 'eye':
        d = np.sign(Y.mean()); a, b = X + 10.85, Z - 5; r = np.hypot(a, b) * 2; r[Y * d < 4.7] = 9; c = mix(one * lin(255, 196, 40), lin(226, 78, 10), ss(.7, 2.2, r) + .3 * noise(np.stack([np.arctan2(b, a) * 9, r, r], 1), .8)); c = mix(c, lin(40, 14, 8), ss(2.1, 2.6, r)); return out(mix(c, lin(5, 4, 4), ss(.16, 0, 2 * np.hypot(a / .34, b) - 1.5)), .06)
    fine, wide = cavity(v, f, n); groove = lambda a, b: (1 - a * ss(.008, .13, fine) - .20 * ss(.05, .5, wide) + b * ss(-.01, -.13, fine))[:, None]
    if mat == 'horn': P = np.array(L['THORNS']); i = np.argmin(np.linalg.norm(v.mean(0) - P[:, :3] - P[:, 3:6] * P[:, 6:7] / 2, axis=1)); t = ((v - P[i, :3]) @ P[i, 3:6]) / P[i, 6]; c = mix(one * lin(44, 38, 32), lin(150, 122, 82), ss(.05, .5, t + .1 * mid)); c = mix(c, lin(226, 208, 170), ss(.55, .98, t)); return out(c * (1 + .14 * noise(v, .9))[:, None] * groove(.6, .25), .36)
    if mat == 'plate':
        P = np.array(L['PLATES']); i = np.argmin(np.linalg.norm(v.mean(0) - P[:, :3] - P[:, 6:9] * P[:, 10:11] * .4, axis=1)); t = ((v - P[i, :3]) @ P[i, 6:9]) / P[i, 10]; s = ((v - P[i, :3]) @ P[i, 3:6]) / P[i, 9]; ang = np.arctan2(t - .4, s - .01); r = np.hypot(t - .4, s - .01) / L['rim'](ang)
        c = mix(one * lin(30, 34, 28), lin(*SAIL[0]), ss(.05, .62, t + .12 * mid)); c = mix(c, lin(*SAIL[1]), .85 * ss(.55, .92, r + .10 * mid) * ss(.18, .5, t)); c = mix(c, lin(232, 190, 128), .75 * ss(.93, 1.0, r) * ss(.15, .4, t)); c = mix(c, lin(24, 16, 14), .55 * ss(.35, .8, np.sin(15 * s / (.5 + .5 * np.clip(1 - t, 0, 1)) + mid)) * ss(.95, .6, r) * ss(.0, .25, t)); return out(c * (1 + .12 * noise(v, 1.1, 4))[:, None] * groove(.5, .3), .44)
    if mat == 'web':
        d, i = FT.query(np.c_[x, np.abs(y), z]); q = np.minimum(d / 16, 1); vein = ss(.075, .01, np.abs(noise(v, 11, 14) + .3 * noise(v, 4.5, 15))) * .6 + ss(.09, .02, np.abs(noise(v, 5.5, 16) + .3 * noise(v, 2.4, 17))) * .35
        c = mix(one * lin(*WEB), lin(*WEBLIT), .85 * q + .45 * big); c = mix(c, lin(*WEBDARK), .8 * ss(5.5, .5, d) + .25 * ss(.1, .7, mid)); return out(mix(c, lin(*WEBDARK), .75 * vein) * (1 - .45 * ss(.01, .12, fine) + .25 * ss(-.01, -.12, fine) + .10 * noise(v, .9, 4))[:, None], .56 + .1 * mid)
    # skin
    c0 = L['swing'](x); t, b = L['spl'](L['TOP'], 12, x), L['spl'](L['BOT'], 12, x); t[abs(x) > 158] = 66; b[abs(x) > 158] = 62; ay = np.abs(y - c0); rel = (z - b) / np.maximum(t - b, 3); head = ss(3, -2, X); T = tint(v, 4.6) * (1 - head) + tint(v, 2.5) * head; wing = ss(17, 25, np.abs(y)) * ss(70, 79, z); sail = ss(t + 1, t + 5, z) * ss(6.5, 4.5, ay) * ss(-68, -60, x) * ss(54, 46, x) * (1 - wing)
    trunk = ss(b - 4, b, z) * (1 - wing); up = np.clip(rel, 0, 1) * trunk + (1 - trunk) * ss(0, 62, z) * .6
    c = mix(one * lin(*FLANK), lin(*BACK), ss(.38, .82, up + .16 * big + .10 * mid)); c = mix(c, lin(*WARM), .55 * ss(74, 56, z + 5 * big) * ss(22, 46, z + 5 * mid) * (1 - wing))
    c = mix(c, lin(*BACK), .75 * ss(.1, .7, np.sin(.40 * x + 1.1 * np.sin(.10 * z + 1) + 1.6 * big) + .7 * mid) * ss(.30, .6, up))
    low = ss(44, 4, z); c = mix(c, lin(*FOOT), .8 * low); c = mix(c, mix(one * lin(*BACK), lin(48, 34, 26), .5 + big), wing); c = mix(c, lin(*WEBDARK), .5 * wing * ss(80, 130, np.abs(y)))
    under = ss(-.12, -.62, n[:, 2]) * ss(1.0, .62, ay / np.maximum(1, L['spl'](L['WID'], 12, x))) * ss(b - 4.5, b - 1.5, z) * ss(b + 12, b + 7, z) * ss(-93, -86, x) * ss(150, 125, x); c = mix(c, lin(*BELLY) * (.80 + .3 * L['frac']((x - .035 * (y - c0) ** 2) / 5.2))[:, None], .92 * under)
    h = np.clip((z - t) / 38, 0, 1); p = (x + 10 - .16 * (x + 10) * h) / 4.9; rib = np.abs(np.cos(np.pi * p)) ** 6; s = mix(one * lin(*BACK), lin(*SAIL[0]), ss(.03, .32, h + .10 * big)); s = mix(s, lin(*SAIL[1]), .85 * ss(.35, .85, h + .22 * mid)); s = mix(s, lin(*SAIL[2]), .72 * rib * ss(.0, .15, h) + .55 * ss(.25, .8, big + mid) * ss(.9, .3, h)); T = T + (.5 - T) * .85 * sail; c = mix(c, s, sail)
    # head: dark crown, warm cheeks, pale jaw; lining of the mouth
    nh = np.sin(L['HB']) * (np.cos(L['HA']) * n[:, 0] + np.sin(L['HA']) * n[:, 1]) + np.cos(L['HB']) * n[:, 2]; k = head * ss(6, 2, X); u, w = L['shutx'](X, Z), L['shutz'](X, Z); lo, jt = L['low'](X), L['jtop'](u); jaw = (np.abs(w - .5 * (jt + L['jlow'](u))) < np.abs(Z - .5 * (lo + L['top'](X)))) & (X < 2); r = np.where(jaw, -.2, (Z - lo) / np.maximum(.5, L['top'](X) - lo))
    g = mix(one * lin(*BELLY) * .8, lin(*FLANK), ss(-.15, .30, r + .15 * mid)); g = mix(g, lin(*BACK), ss(.35, .75, r + .2 * mid)); g = mix(g, lin(*SAIL[0]), .38 * ss(-7, -13, X) * ss(-40, -30, X) * ss(.60, .95, r + .15 * big) * ss(-.3, .5, mid + big + .2)); g = mix(g, lin(14, 11, 10), .9 * ss(2.4, 1.1, L['eye'](X, Z)) * ss(1.5, 3, np.abs(Y)) + .9 * ss(1.0, .6, L['nostril'](X, Z)) * ss(.8, 1.6, np.abs(Y)))
    m = L['lining'](X, Z, nh) * ss(3, 0, X); c = mix(c, g, k); c = c * (1 + .50 * (T - .5) + .16 * big + .12 * fbm(v, 3, 9))[:, None] * groove(.66, .42); c = mix(c, mix(one * lin(176, 78, 68), lin(70, 22, 22), ss(-26, -6, X) + .3 * mid), m)
    return out(c, .60 + .14 * (T - .5) + .10 * under - .20 * m + .08 * sail)
