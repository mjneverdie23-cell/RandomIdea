"""Colours for every point: paint(v, f, material name) -> linear r, g, b and roughness. The patterns reuse the formulas of the model."""
import numpy as np, scipy.sparse as sp, preview; from scipy.sparse import csgraph
# palette of the T. rex
BACK, FLANK, BELLY, STRIPE, FOOT, LIP = (54, 46, 39), (100, 85, 69), (164, 147, 122), (42, 36, 31), (58, 50, 43), (74, 60, 50)
BLUSH, BLX, IRIS, PUPIL, EYE = (142, 120, 88), (-10, -18), ((226, 126, 40), (150, 58, 18)), .92, (-11.4, 10.5, 1.45, 9.6)
BAND, LEGZ = .52, 62
ARMV, LEGV = 52, 50
MOTTLE, KNOB, THROAT = ((138, 119, 93), (50, 42, 35)), (50, 42, 35), -98.2
L = globals().get('L') or preview.load(['lib.sculta', 'skull.sculta'])
ARM, THIGH = [preview.load(['lib.sculta', f'{h}.sculta', 'trunk.sculta', f'{p}.sculta'], Q=.03)['over'] for h, p in (('fore', '02_shoulder'), ('hind', '03_hip'))]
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
def headspace(v, J=None):                                                # undo seat(); directions: J = 0
    a, b = np.radians(L['HY']), np.radians(L['HP']); q = v - (np.array([L['JX'], L['JY'], L['JZ']]) if J is None else J); x, y = np.cos(a) * q[:, 0] + np.sin(a) * q[:, 1], -np.sin(a) * q[:, 0] + np.cos(a) * q[:, 1]; return np.stack([np.cos(b) * x - np.sin(b) * q[:, 2], y, np.sin(b) * x + np.cos(b) * q[:, 2]], 1)
def shut(h, o=True):                                                     # undo gape()
    g = np.radians(L['G']); c = np.array([L['GX'], 0, L['GZ']]) * o; q = h - c; return np.stack([np.cos(g) * q[:, 0] + np.sin(g) * q[:, 2], q[:, 1], -np.sin(g) * q[:, 0] + np.cos(g) * q[:, 2]], 1) + c
def paint(v, f, mat, part=''):
    v = v.astype(float); N = len(v); x, y, z = v.T; n = normals(v, f); rough = np.full(N, .8 if MOTTLE else .62); one = np.ones((N, 1)); big = fbm(v, 24); mid = fbm(v, 8, 3)
    if mat == 'fern': c = mix(one * lin(74, 92, 40), lin(118, 128, 62), .5 + fbm(v, 14)) * (.8 + .35 * ss(0, 14, z))[:, None]; return np.c_[mix(c, lin(120, 96, 56), .8 * ss(.45, .8, fbm(v, 18, 5))), np.full(N, .5)]
    if mat == 'stone': c = mix(one * lin(132, 124, 112), lin(92, 84, 76), .5 + fbm(v, 9)); return np.c_[c * (1 + .3 * noise(v, .9))[:, None], np.full(N, .8)]
    if mat == 'mud':
        fine, wide = cavity(v, f, n); c = mix(one * lin(122, 100, 74), lin(158, 136, 104), .5 + .8 * fbm(v, 30) + .35 * wide * -1); c = mix(c, lin(70, 55, 40), ss(.02, .30, fine) * .75 + ss(-.2, -1.2, z) * .6); c = mix(c, lin(60, 47, 35), ss(-.8, -2.5, z)); c = mix(c, lin(86, 92, 48), .55 * ss(.35, .8, fbm(v, 20, 8)) * ss(28, 48, abs(y)) * (z > -1)); return np.c_[c * (1 + .22 * fbm(v, 2.2, 4))[:, None], .9 - .25 * ss(-.2, -1, z)]
    if mat == 'water': c = mix(one * lin(34, 46, 40), lin(58, 66, 50), .5 + fbm(v, 30)); return np.c_[c, np.full(N, .06)]
    if mat == 'mouth': return np.c_[mix(one * lin(156, 84, 76), lin(196, 128, 112), .5 + mid) * (1 + .15 * noise(v, .8))[:, None], np.full(N, .3)]
    if mat == 'eye':
        h = headspace(v); d = np.sign(h[:, 1].mean()); a, b = h[:, 0] - EYE[0] + .15, h[:, 2] - EYE[1]; r = np.hypot(a, b) * 2.7 / EYE[2]; r[h[:, 1] * d < EYE[3] - .05] = 9
        c = mix(one * lin(*IRIS[0]), lin(*IRIS[1]), ss(.7, 1.9, r) + .25 * noise(np.stack([np.arctan2(b, a) * 9, r, r], 1), .8)); c = mix(c, lin(50, 32, 20), ss(1.95, 2.35, r)); c = mix(c, lin(6, 5, 5), ss(.12, 0, 2.7 / EYE[2] * np.hypot(a / PUPIL, b) - .95)); return np.c_[c, np.full(N, .06)]
    fine, wide = cavity(v, f, n)
    if part.split('_')[0] in ('neck', 'shoulder', 'hip', 'tail'): e = ss(1.2, 3, np.minimum(x - x.min(), x.max() - x)); fine, wide = fine * e, wide * e   # no line where one part sinks under the next
    if mat == 'tooth': c = mix(one * lin(206, 188, 150), lin(150, 122, 82), .35 + .7 * noise(v, 1.4, 3)); return np.c_[c, np.full(N, .28)]
    if mat == 'claw': c = mix(one * (lin(66, 55, 44) if MOTTLE else lin(52, 45, 38)), lin(124, 107, 82) if MOTTLE else lin(104, 90, 72), .4 + mid + .3 * noise(v, .9)); return np.c_[c, np.full(N, .38)]
    T = .5 + .4 * (tint(v, 1.45) - .5) if MOTTLE else tint(v, 2.0); ish, isj = 'head' in part, 'jaw' in part; X, Y, Z = headspace(v).T; fin = 'sail' in part
    if ish: t, b = L['top'](X), L['low'](X); rel = (Z - b) / (t - b + 1e-6) * .75 + .22
    elif isj: q = shut(headspace(v)); t, b = L['jtop'](q[:, 0]), L['jlow'](q[:, 0]); rel = (q[:, 2] - b) / (t - b + 1e-6) * .35 - .08
    else: t, b = L['spl'](L['TOP'], 12, x), L['spl'](L['BOT'], 12, x); rel = (z - b) / (t - b)
    under = ss(.05, -.75, n[:, 2]) * ss(.48, .10, rel)
    if not (ish or isj):                                                 # limbs have no pale underside; the same rule for body and limb where they join
        s = np.clip(.5 + 9 * y, 0, 1); k = np.maximum(ss(2.6, .8, ARM(x, np.abs(y), z, s)) * (x < -20), ss(2.6, .8, THIGH(x, np.abs(y), z, s)) * (x > -34)); a = 'arm' in part
        if a or 'leg' in part or 'toe' in part: k = np.maximum(k, ss(ARMV if a else LEGV, (ARMV if a else LEGV) - 6, z))
        under = under * (1 - k); rel = np.where(k > 0, rel + k * (np.clip(rel, .30, .62) - rel), rel)
    c = mix(one * lin(*FLANK), lin(*BACK), ss(.42, .92, rel + .16 * big) + .2 * mid); c = mix(c, lin(*BELLY), np.maximum(under, .75 * ss(.22, .02, rel + .1 * mid) * (rel > -.6) * (ish | isj | ('neck' in part))))
    low = ss(LEGZ, 0, z) if not (ish or isj) else 0 * x; c = mix(c, lin(*FOOT), .7 * low); c = mix(c, lin(150, 128, 98), .45 * ss(5, 0, z + 3 * mid) * (not (ish or isj)))
    if not (ish or isj or MOTTLE): c = mix(c, lin(*STRIPE), .75 * ss(.1, .7, np.sin(BAND * x + 1.1 * np.sin(.10 * z + 1) + 1.6 * big) + .7 * mid) * ss(.38, .66, rel + .1 * big))
    if MOTTLE:                                                               # patches of tan and dark brown, small dark spots on hips and legs
        n1, n2, n3 = fbm(v, 17, 21), fbm(v, 6, 31), noise(v, 1.7, 41); tan, dark = lin(*MOTTLE[0]), lin(*MOTTLE[1])
        if ish or isj:
            r2 = rel if ish else .3 + 0 * x; c = mix(one * lin(*FLANK), tan, .55 + .6 * n1 + .5 * n2); c = mix(c, lin(*BACK), ss(.66, .9, r2 + .1 * n2)); c = mix(c, lin(*BELLY), .5 * ss(-.2, -.8, n[:, 2]) * isj)
            k = L['knobs'](X, np.abs(Y), Z, t, b) if ish else 0 * x; c = mix(c, lin(*KNOB), np.maximum(.85 * ss(.3, .8, k + .3 * n2), .65 * ss(.32, .62, n3 + .3 * n2) * ss(.5, .2, np.abs(r2 - .32))))
        else:
            c = mix(c, tan, .85 * ss(-.15, .5, n1 + .5 * n2) * ss(.12, .34, rel) * ss(1.0, .74, rel) * (1 - .75 * low)); c = mix(c, dark, .55 * ss(.05, .6, .6 * n2 - n1) * ss(.3, .6, rel)); c = mix(c, dark, .55 * ss(.36, .72, n3 + .25 * n2) * ss(-46, -28, x) * ss(80, 40, x) * ss(.2, .4, rel))
        if 'neck' in part: c = mix(c, lin(74, 28, 27), 1. * (x < THROAT))
    if fin:
        h = np.clip((z - t + 2) / np.maximum(4, (L['SAILT'](x)) - t + 2), 0, 1); c = mix(one * lin(*BACK), lin(*SAIL[0]), ss(.10, .5, h + .15 * big)); c = mix(c, lin(*SAIL[1]), .8 * ss(.45, .8, h + .2 * mid)); c = mix(c, mix(one * lin(*FLANK), lin(*BELLY), np.full(N, .6)), ss(0, -4, z - t)); c = mix(c, lin(*STRIPE), .85 * ss(.0, .6, np.sin(.62 * x + .05 * z + 1.2 * big) + .5 * mid) * ss(.12, .3, h) * ss(1.02, .8, h)); c = mix(c, lin(*STRIPE), .8 * ss(.90, .99, h))
    if ish or isj:
        c = mix(c, lin(*BLUSH), .42 * ss(-.2, .6, big + mid + .45) * (ss(BLX[0], BLX[1], X) * ss(.45, .75, rel) if ish else 0))
        q = np.stack([X, Y, Z], 1) if ish else shut(headspace(v)); W = L['wide'](q[:, 0]) if ish else L['jwide'](q[:, 0]); e = ss(3.0, 1.9, q[:, 2] - b) if ish else ss(3.0, 1.9, t - q[:, 2]); inner = ss(.76, .66, np.abs(Y) / W) * e * ss(L['XL'] + .8, L['XL'] + 1.8, q[:, 0])
        c = c * (1 + .42 * (T - .5) + .16 * big)[:, None]; m = mix(one * lin(178, 104, 92), lin(86, 34, 32), ss(-26, -8, q[:, 0]) + .3 * mid); c = mix(c, m, inner); rough = rough - .32 * inner
        lipz = q[:, 2] - b if ish else t - q[:, 2]; c = mix(c, lin(*LIP), .6 * ss(1.7, .6, lipz) * (1 - inner) * ss(-3, -9, q[:, 0]))
        if ish: E = L['eye'](X, Z); c = mix(c, lin(34, 27, 22), .85 * ss(2.1, 1.0, E) * ss(1.5, 3, np.abs(Y))); h = ss(1.0, .6, L['nostril'](X, Z)) * ss(.8, 1.6, np.abs(Y)); c = mix(c, lin(14, 10, 9), h); rough = rough + .33 * h
    else: c = c * (1 + .42 * (T - .5) + .16 * big + .14 * fbm(v, 3, 9))[:, None]
    if 'leg' in part or 'arm' in part: fine, wide = np.clip(fine, -.04, .085), np.clip(wide, 0, .25)   # no lines where the patches of a foot or hand meet
    if MOTTLE: fine, wide = np.clip(fine, -.10, .10), np.clip(wide, 0, .4)
    c = c * (1 - .62 * ss(.01, .15, fine) - .22 * ss(.05, .5, wide) + .22 * ss(-.02, -.15, fine))[:, None]
    return np.c_[np.clip(c, 0, 1), np.clip(rough + .12 * (T - .5), .05, 1)]
