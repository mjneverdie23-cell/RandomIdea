"""Colours for every point: paint(v, f, material name) -> linear r, g, b and roughness. The patterns reuse the formulas of the model."""
import numpy as np, scipy.sparse as sp, preview, make; from scipy.spatial import cKDTree
BACK, FLANK, WARM, BELLY, FOOT = (37, 25, 24), (98, 36, 30), (118, 62, 44), (166, 134, 94), (43, 30, 28)
WEB, WEBLIT, WEBDARK, HORN, HORNTIP = (92, 36, 28), (122, 64, 48), (42, 22, 22), (58, 47, 39), (176, 156, 122)
L = globals().get('L') or preview.load(['lib.sculta', 'skull.sculta'])
OVER = [preview.load(['lib.sculta', *[f'{h}.sculta' for h in hs], 'trunk.sculta', 'spine.sculta', 'body.sculta', f'{p}.sculta'], Q=.03)['over'] for hs, p in ((('fore', 'wing'), '02_chest'), (('hind',), '03_hips'))]
TREE = cKDTree(make.P); FING = np.concatenate([np.stack([sum(c * b[k] for k, c in enumerate(((1 - t) ** 3, 3 * t * (1 - t) ** 2, 3 * t * t * (1 - t), t ** 3))) for t in np.linspace(0, 1, 300)]) for b in make.FB]); FT = cKDTree(FING)
ss, gs = L['ss'], L['gs']; lin = lambda *c: (np.array(c) / 255.0) ** 2.2
def along(v):                                                            # place along the spine, vector from the spine, sideways, upwards
    d, i = TREE.query(v); r = v - make.P[i]; return make.s[i], r, (r * make.R[i]).sum(1), (r * make.U[i]).sum(1)
def tint(v, s):                                                          # one random number for each scale of the net
    x, y, z = v.T; c = L['cells']((.80 * x + .36 * y + .48 * z) / s, (-.60 * x + .48 * y + .64 * z) / s, (-.80 * y + .60 * z) / s, 11, 0, 0, 0); return sum(a * b for a, b, _ in c) / sum(a for a, _, _ in c)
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
    e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); N = len(v); A = sp.csr_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (N, N)); A = A + A.T; A.data[:] = 1; A = sp.diags(1 / np.maximum(np.asarray(A.sum(1)).ravel(), 1)) @ A
    out, a = [], v
    for k in (5, 25):
        for _ in range(k): a = A @ a
        out.append(((a - v) * n).sum(1))
    return out
def headspace(v):                                                        # undo seat()
    a, b = np.radians(L['HY']), np.radians(L['HP']); q = v - np.array([L['JX'], L['JY'], L['JZ']]); x, y = np.cos(a) * q[:, 0] + np.sin(a) * q[:, 1], -np.sin(a) * q[:, 0] + np.cos(a) * q[:, 1]; return np.stack([np.cos(b) * x - np.sin(b) * q[:, 2], y, np.sin(b) * x + np.cos(b) * q[:, 2]], 1)
def shut(h):                                                             # undo gape()
    g = np.radians(L['G']); c = np.array([L['GX'], 0, L['GZ']]); q = h - c; return np.stack([np.cos(g) * q[:, 0] + np.sin(g) * q[:, 2], q[:, 1], -np.sin(g) * q[:, 0] + np.cos(g) * q[:, 2]], 1) + c
def paint(v, f, mat, part=''):
    v = v.astype(float); N = len(v); x, y, z = v.T; n = normals(v, f); one = np.ones((N, 1)); big = fbm(v, 24); mid = fbm(v, 8, 3); out = lambda c, r: np.c_[np.clip(c, 0, 1), np.clip(np.broadcast_to(r, N), .05, 1)]
    if mat == 'fern': c = mix(one * lin(74, 92, 40), lin(118, 128, 62), .5 + fbm(v, 14)) * (.8 + .35 * ss(0, 14, z))[:, None]; return out(mix(c, lin(120, 96, 56), .8 * ss(.45, .8, fbm(v, 18, 5))), .5)
    if mat in ('stone', 'paving'):
        fine, wide = cavity(v, f, n); c = mix(one * lin(128, 121, 110), lin(92, 87, 82), .5 + .9 * fbm(v, 13, 2)); c = mix(c, lin(148, 132, 108), .5 * ss(.1, .7, fbm(v, 19, 7))); m = ss(.0, .6, fbm(v, 16, 9) + .35 * noise(v, 1.6, 5)) * ss(-.2, .7, n[:, 2]) if mat == 'stone' else ss(.1, .7, fbm(v, 22, 9) + .25 * noise(v, 1.6, 5))
        if mat == 'paving': c = c * (1 + .22 * (tint(np.stack([x / 27, y / 16, 0 * x], 1), 1.0) - .5) - .55 * ss(-.7, -1.9, z) * (z > -4))[:, None]; m = np.maximum(m * .7, ss(-.8, -1.8, z) * ss(-.4, .3, fbm(v, 15, 12)))
        c = mix(c, mix(one * lin(74, 82, 40), lin(98, 100, 58), .5 + noise(v, .8, 3)), .62 * m); return out(c * (1 + .16 * noise(v, .8, 4) + .10 * noise(v, .4, 6) - .5 * ss(.02, .3, fine) + .25 * ss(-.02, -.25, fine))[:, None], .86)
    if mat == 'steel': r = fbm(v, 5, 3); return out(mix(one * lin(168, 170, 174), lin(120, 78, 48), .75 * ss(.35, .75, r + .3 * noise(v, .7))), .30 + .4 * ss(.2, .7, r))
    if mat == 'brass': return out(mix(one * lin(196, 156, 86), lin(98, 72, 38), .5 + fbm(v, 2.5)), .36)
    if mat == 'leather': return out(mix(one * lin(74, 44, 28), lin(40, 26, 18), .5 + fbm(v, 2)), .6)
    if mat in ('cream', 'red'): r = fbm(v, 6, 4); c = one * (lin(214, 204, 178) if mat == 'cream' else lin(150, 24, 20)); c = mix(c, lin(88, 72, 54), .55 * ss(.15, .8, r)); return out(mix(c, lin(70, 56, 42), .9 * ss(.62, .70, noise(v, 1.3, 8) + .25 * r)), .5)
    if mat == 'mouth': return out(mix(one * lin(150, 66, 62), lin(192, 112, 98), .5 + mid) * (1 + .15 * noise(v, .8))[:, None], .3)
    if mat == 'cheek': return out(mix(one * lin(84, 34, 30), lin(140, 62, 56), .4 + mid) * (1 + .15 * noise(v, .8))[:, None], .42)
    if mat == 'eye':
        ex, ey, ez, er = L['EYE']; h = headspace(v); d = np.sign(h[:, 1].mean()); a, b = h[:, 0] - ex + .45, h[:, 2] - ez; r = np.hypot(a, b) * 2.7 / er; r[h[:, 1] * d < ey - .05] = 9
        c = mix(one * lin(255, 206, 60), lin(214, 92, 14), ss(.5, 2.2, r) + .3 * noise(np.stack([np.arctan2(b, a) * 9, r, r], 1), .8)); c = mix(c, lin(40, 20, 12), ss(2.0, 2.45, r)); return out(mix(c, lin(5, 4, 4), ss(.14, 0, np.hypot(a / .20, b / 1.15) * 1.0 - 1)), .06)
    if mat == 'web':
        d, i = FT.query(np.c_[x, np.abs(y), z]); fine, wide = cavity(v, f, n); q = np.minimum(d / 16, 1); vein = ss(.075, .01, np.abs(noise(v, 11, 14) + .3 * noise(v, 4.5, 15))) * .6 + ss(.09, .02, np.abs(noise(v, 5.5, 16) + .3 * noise(v, 2.4, 17))) * .35
        c = mix(one * lin(*WEB), lin(*WEBLIT), .75 * q + .45 * big); c = mix(c, lin(*WEBDARK), .75 * ss(4.5, .5, d) + .25 * ss(.1, .7, mid)); c = mix(c, lin(*WEBDARK), .8 * vein); return out(c * (1 - .5 * ss(.01, .12, fine) + .25 * ss(-.01, -.12, fine) + .10 * noise(v, .9, 4))[:, None], .60 + .1 * mid)
    fine, wide = cavity(v, f, n)
    if mat == 'tooth': return out(mix(one * lin(212, 196, 158), lin(146, 116, 76), .3 + .7 * noise(v, 1.4, 3)), .26)
    if mat == 'claw': return out(mix(one * lin(38, 32, 28), lin(98, 84, 66), .35 + mid + .3 * noise(v, .9)), .34)
    if mat == 'horn':
        t = ss(9, 44, np.linalg.norm(headspace(v) - [-6, 0, 9], axis=1)) if 'horns' in part else ss(.55, 1.25, 0 * x + .4 + .5 * big); c = mix(one * lin(*HORN), lin(*HORNTIP), t + .35 * mid - .15); return out(c * (1 - .7 * ss(.004, .07, fine) + .3 * ss(-.004, -.06, fine) + .14 * noise(v, .9))[:, None], .38)
    ish, isj = 'head' in part, 'jaw' in part; q = headspace(v); X, Y, Z = q.T; rough = np.full(N, .50); s, r, a, b = along(v); h = b / np.where(b > 0, make.gr[0](s), make.gr[1](s))
    if any(k in part for k in ('neck', 'chest', 'hips', 'tail')): e = ss(1.2, 3, np.minimum(s - s.min(), s.max() - s)); fine, wide = fine * e, wide * e   # no line where one part sinks under the next
    if ish or isj:
        if isj: q = shut(q)
        T_, B_ = (L['top'](X), L['low'](X)) if ish else (L['jtop'](q[:, 0]), L['jlow'](q[:, 0])); h = (q[:, 2] - B_) / (T_ - B_ + 1e-6); h = 1.5 * h - .5 if ish else .6 * h - .75; under = ss(-.1, -.8, n[:, 2]) * isj * ss(-25, -12, q[:, 0]) * .7
    else:
        k = np.minimum(OVER[0](x, y, z) + 99 * ss(-5, 5, x), OVER[1](x, y, z) + 99 * ss(5, -5, x)); under = ss(.68, .78, -b / np.maximum(np.linalg.norm(r, axis=1), .1)) * ss(.2, .5, k / 3) * (np.linalg.norm(r, axis=1) < 1.15 * make.gr[1](s) + 1.5)
        if any(k in part for k in ('left', 'right', 'bone')): h = np.where(z < 60, .15 - .4 * ss(50, 5, z), h); under = 0 * x
    t = .5 * tint(v, 1.9) + .5 * tint(v, 3.1); c = mix(one * lin(*FLANK), lin(*WARM), .8 * ss(.35, -.5, h + .3 * big) + .35 * mid); c = mix(c, lin(*BACK), ss(.25, .9, h + .30 * big + .18 * mid)); c = mix(c, lin(*BACK), .55 * ss(.2, .75, fbm(v, 12, 21) + .3 * mid)); c = mix(c, lin(*BELLY), .95 * under)
    if 'tail_b' in part: c = mix(c, lin(*HORN), .85 * ss(s.max() - 16, s.max() - 3, s))
    if any(k in part for k in ('hind', 'fore')): c = mix(c, lin(*FOOT), .85 * ss(30, 9, z - 10 * ('fore_left' in part) + 3 * mid))
    if 'arm_' in part or 'bone' in part: c = mix(one * lin(*FLANK), lin(*BACK), .40 + .30 * ss(66, 120, z) + .5 * mid)
    c = c * (1 + .85 * (t - .5) * (1 - .6 * under) + .12 * big + .12 * noise(v, .9, 4))[:, None]
    if ish or isj:
        W = L['wide'](q[:, 0]) if ish else L['jwide'](q[:, 0]); lip = q[:, 2] - B_ if ish else T_ - q[:, 2]; inner = ss(.76, .66, np.abs(Y) / W) * ss(3.0, 1.9, lip) * ss(L['XL'] + .8, L['XL'] + 1.8, q[:, 0]) * ss(8, 4, q[:, 0]); c = mix(c, lin(*BACK), .85 * ss(-24, -34, q[:, 0]))
        c = mix(c, mix(one * lin(168, 92, 82), lin(74, 26, 26), ss(-24, -7, q[:, 0]) + .3 * mid), inner); rough = rough - .22 * inner; c = mix(c, lin(52, 32, 28), .6 * ss(2.2, .8, lip) * (1 - inner) * ss(-3, -9, q[:, 0]))
        if ish: E = L['eye'](X, Z); o = ss(1.5, 3, np.abs(Y)); c = mix(c, lin(22, 14, 13), .9 * ss(2.3, 1.0, E) * o); k = ss(1.0, .6, L['nostril'](X, Z)) * ss(.8, 1.6, np.abs(Y)); c = mix(c, lin(10, 6, 6), k); rough = rough + .3 * k
    if any(k in part for k in ('left', 'right')): fine, wide = np.clip(fine, -.05, .10), np.clip(wide, 0, .25)
    c = c * (1 - .66 * ss(.01, .16, fine) - .25 * ss(.05, .5, wide) + .34 * ss(-.02, -.16, fine))[:, None]; return out(c, rough + .14 * (t - .5))
