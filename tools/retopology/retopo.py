"""retopo.py ANIMAL: lays the cage, pulls it onto the detailed model and writes out/ANIMAL.npz and lowpoly/ANIMAL_low.sculta in the folder of the animal."""
import sys, os, json, struct, numpy as np; from layout import *; from fit import Target, fit, untangle; import cage
def detailed(name):
    """The released detailed model: name -> points (mm, z up), triangles, colours, normals, material, roughness."""
    b = open(f'{home(name)}/release/{name}.glb', 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); B = b[28 + n:]; T = {5120: 'i1', 5123: '<u2', 5125: '<u4', 5126: '<f4', 5122: '<i2', 5121: 'u1'}; W = dict(SCALAR=1, VEC3=3, VEC4=4)
    def acc(i): a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; t = np.dtype(T[a['componentType']]); w = W[a['type']]; st = v.get('byteStride') or t.itemsize * w; o = v.get('byteOffset', 0) + a.get('byteOffset', 0); return np.ndarray((a['count'], w), t, B, o, (st, t.itemsize)).astype(float)
    out = {}
    for m in j['meshes']:
        p = m['primitives'][0]; A = p['attributes']; up = lambda a: np.stack([a[:, 0], -a[:, 2], a[:, 1]], 1); M = j['materials'][p['material']]
        out[m['name']] = dict(v=up(acc(A['POSITION'])) * 1000, n=unit(up(acc(A['NORMAL'])[:, :3])), c=acc(A['COLOR_0'])[:, :3] / 65535, f=acc(p['indices']).astype(int).reshape(-1, 3), mat=M['name'], rough=M['pbrMetallicRoughness']['roughnessFactor'])
    return out
def joined(D, keep):
    v, f, k = [], [], 0
    for n, m in D.items():
        if keep(n, m['mat']): v.append(m['v']); f.append(m['f'] + k); k += len(m['v'])
    return np.concatenate(v), np.concatenate(f)
def bulge(A, b, s, R, holes):
    """Where a thigh or an upper arm swells out of the trunk, the ring starts on it instead of inside it (only above the middle of the hole; below it the limb leaves the trunk)."""
    C, side, up, *_ = b.frame(s)
    for s0, s1, c0, c1, S, sc in holes.values():
        j = np.arange((c0 + c1) // 2, N // 2); j = j if S > 0 else N - j; D = unit(R[j] - C); r = np.linalg.norm(R[j] - C, axis=1); f = A.lf.setdefault(sc, fields(A, sc)); up_ = f.get('root', None); g = (lambda x, y, z: up_(x, S * y, z)) if up_ else (lambda x, y, z: f['upper'](x, S * y, z, *(float(f[k]) for k in ('KX', 'KY', 'KZ')))); q = march(g, C, D, 1, r + 14, 40, .8, True); R[j] = C + D * np.maximum(r, np.where(q > .1, q, 0))[:, None]
    return R
def body(A, b, start, before, s, holes, tail16=None, tail8=None, room=5.):
    """The trunk from the ring start (points of the cage) backwards: rings before, then rings at the places s. holes = name -> (s0, s1, c0, c1, side, script). Behind tail16 it has 16 columns, behind tail8 it has 8."""
    c = A.c; main = [x for x in s if tail16 is None or x <= tail16]; A.lf = {}; R = np.array(list(before) + [bulge(A, b, x, bodyring(b, x), holes) for x in main]); g = c.tube(start, R, 'trunk', room=room, ease=.5); L = g.ids[-1, :-1]; k = len(before) + 1
    row = lambda x: k + int(np.argmin(abs(np.array(main) - x)))
    for K, lim, end in ((16, tail16, tail8), (8, tail8, None)):
        if lim is None: continue
        q = stations(b, main[-1] if K == 16 else last, end or s[-1], K=K)[1:]; last = q[-1]; L = c.halve(L, bodyring(b, q[0], K, .25 * 0), f'tail {K}', room=2.5, ease=.5); g2 = c.tube(L, np.array([bodyring(b, x, K) for x in q[1:]]), f'tail part {K}', room=2.5 if K == 16 else 1.5, ease=.4); L = g2.ids[-1, :-1]
    return g, L, {n: (row(h[0]), row(h[1]), *((h[2], h[3]) if h[4] > 0 else (N - h[3], N - h[2]))) for n, h in holes.items()}
def pair(A, g, h, scripts, name, **k):
    """The same limb on both sides."""
    for S, sd, sc in ((-1, 'left', scripts[0]), (1, 'right', scripts[1])): limb(A, g, h[name + str(S)], sc, S, f'{name} {sd}', **k)
def trex(A):
    A.eye = (-11.4, 9.6, 10.5, 1.45); b = Dino(A); legs, arms = ('05_leg_left', '06_leg_right'), ('07_arm_left', '08_arm_right')
    start, before = open_head(A, top=[-6.8, -9, -11.4, -14, -17.4, -21.4, -25.4, -29.4, -33, -36.2, -38.8], lip=[-11, -13.3, -16.5, -19.3, -22.1, -25, -28, -31.2, -34.2, -36.8, -38.8], low=[-12.4, -14.6, -17, -19.6, -22.4, -25.4, -28.4, -31.4, -34.1, -36.6, -38.6], jlip=[-11, -13.5, -16.8, -19.6, -22.4, -25.4, -28.4, -31.3, -34, -36.5, -38.6],
        back=[-2.5, .5], hinge=(-5.2, -3.5, (-9.7, 6.0, -6.4)), crease=(-1.5, -6), cheek=(((-11.5, 6.6, -3), (-14.2, 7.4, -1)), ((-10.7, 5.8, -9.9), (-12.8, 6, -11.8))))
    s = np.r_[stations(b, -88, -70)[:-1], stations(b, -70, -56, n=3)[:-1], stations(b, -56, -32)[:-1], stations(b, -32, 14, n=9)[:-1], stations(b, 14, 158)]; q = s[np.argmin(abs(s + 32)):][:10]
    g, L, h = body(A, b, start, before, s, {'leg-1': (q[0], q[6], 4, 8, -1, legs[0]), 'leg1': (q[3], q[9], 4, 8, 1, legs[1]), 'arm-1': (-70, -56, 2, 6, -1, arms[0]), 'arm1': (-70, -56, 2, 6, 1, arms[1])}, 84, 126); A.c.cap(L, 2, 'tail tip', (.8, 0, 0), room=.6, ease=.1)
    pair(A, g, h, legs, 'leg', order=['toe_1', 'toe_2', 'toe_3'], side='toe_4', knee=.3, shin=3); pair(A, g, h, arms, 'arm', order=['finger_1', 'finger_2'], thigh=2, shin=2, room=(3, .8), px=1.3)
    return lambda n, m: m == 'skin' or n.startswith('cheek')
def spinosaurus(A):
    A.eye = (-11, 4.75, 5, 1.35); b = Dino(A); c = A.c; legs, arms = ('05_leg_left', '06_leg_right'), ('07_arm_left', '08_arm_right')
    start, before = open_head(A, top=[-6.6, -8.4, -11, -13.6, -16.4, -19.4, -22.5, -25.6, -28.8, -32, -35.2, -38.4, -41, -42.8], lip=[-9.8, -11.6, -13.6, -15.8, -18.2, -20.8, -23.6, -26.6, -29.6, -32.7, -35.8, -38.7, -41.1, -42.8], low=[-8.6, -10.6, -12.8, -15.2, -17.8, -20.6, -23.5, -26.5, -29.5, -32.6, -35.7, -38.5, -40.8, -42.4], jlip=[-10.2, -12, -14, -16.2, -18.6, -21.2, -23.9, -26.8, -29.7, -32.7, -35.7, -38.5, -40.8, -42.4],
        back=[-2.5, 1], hinge=(-5, -5.5, (-8.3, 5.3, -3.3)), crease=(-4, -3.4), room=2)
    # the sail: two columns wide, its edge loops run up along the bones, which fan out
    g = A.load('lib', '15_sail'); p = np.arange(-10, 12); H = lambda x: g['spl'](g['SAILH'], 12, x); top = lambda x: g['spl'](g['TOP'], 12, x); x0 = -10 + 4.9 * p
    s = np.r_[stations(b, -90, x0[0])[:-1], x0, stations(b, x0[-1], 158)[1:]]; at = lambda q: x0[int(q) + 10]
    t, L, h = body(A, b, start, before, s, {'leg-1': (at(-1), at(5), 4, 8, -1, legs[0]), 'leg1': (at(2), at(8), 4, 8, 1, legs[1]), 'arm-1': (at(-9), at(-5), 3, 9, -1, arms[0]), 'arm1': (at(-9), at(-5), 3, 9, 1, arms[1])}, 72, 116, 4); c.cap(L, 2, 'tail tip', (.8, 0, 0), room=.6, ease=.1)
    r0 = len(before) + 1 + int(np.argmin(abs(s - x0[0]))); r1 = r0 + len(p) - 1; loop = c.hole(t, r0, r1, 15, 17); o = np.array(ridge_order(r0, r1, 15, 17)); q, sd = p[o[:, 0] - r0], 16 - o[:, 1]; R = []; e = sd == 0
    ridge = lambda f: -10 + 4.9 * q - np.sign(q) * f * 3.4          # the two ends of every ring lie on the outline of the sail, which goes on as a ridge of the back
    c.V[loop[e]] = np.stack([ridge(0), 0 * q, top(ridge(0)) + .9 * H(ridge(0))], 1)[e]; c.room[loop[e]] = 0; c.ease[loop[e]] = 0
    for f in (.12, .3, .5, .7, .86, .97):
        x = -10 + 4.9 * q
        for _ in range(20): hh = f * H(x); x = -10 + 4.9 * q / (1 - .16 * hh / 38)
        v = hh / 38; x = np.where(e, ridge(f), x); hh = np.where(e, .97 * H(x), hh); R.append(np.stack([x, sd * (2.2 - 1.1 * v) + 1.6 * v * v * np.sin(.045 * x + .6) * ~e, top(x) + hh], 1))
    u = c.tube(loop, R, 'sail', room=np.where(e, 0, 1.5)[None], ease=np.where(e, 0, .12)[None]); c.cap(u.ids[-1, :-1], 2, 'sail edge', (0, 0, .3), room=1, ease=.1)
    pair(A, t, h, legs, 'leg', order=['toe_2', 'toe_3', 'toe_4'], side='toe_1', knee=.25, shin=3); pair(A, t, h, arms, 'arm', order=['finger_1', 'finger_2', 'finger_3'], knee=.0, thigh=2, shin=3, room=(4, 1.2)); return lambda n, m: m == 'skin'
def dragon(A):
    A.eye = (-14.2, 6.48, 8.7, 1.75); b = Drake(A); c = A.c; hind, fore = ('06_hind_left', '07_hind_right'), ('08_fore_left', '09_fore_right')
    start, before = open_head(A, top=[-5, -7.6, -10.8, -14.2, -17.6, -20.8, -23.8, -26.8, -29.8, -32.6, -34.8, -36.2], lip=[-8, -9.9, -12.4, -15, -17.7, -20.5, -23.3, -26.2, -29.1, -31.9, -34.3, -36.2], low=[-8.6, -10.6, -12.8, -15.3, -18, -20.8, -23.6, -26.5, -29.3, -32, -34.3, -36], jlip=[-8.4, -10.4, -13.4, -15.8, -18.4, -21, -23.8, -26.6, -29.4, -32, -34.3, -36],
        back=[-1, 2], hinge=(-3, -2.5, (-6.7, 6.7, -3.2)), crease=(-.5, -1.5), cheek=(((-8, 7.1, -.1), (-9.9, 7.5, 1.7)), ((-7.4, 6.8, -6.4), (-8.9, 7.1, -8.2))), room=2)
    g = A.load('lib', 'skull'); p = A.affine(g['seat'])([[7, 0, -1]])[0]; q = np.linspace(-159, -120, 400); s0 = q[np.argmin([np.linalg.norm(b.frame(x)[0] - p) for x in q])]
    s = np.r_[stations(b, s0, -44)[:-1], np.arange(-44, 4, 4.), stations(b, 4, 40, n=8)[:-1], stations(b, 40, 271)]; z = s[np.argmin(abs(s - 4)):][:9]
    t, L, h = body(A, b, start, before, s, {'hind-1': (z[0], z[6], 4, 8, -1, hind[0]), 'hind1': (z[2], z[8], 4, 8, 1, hind[1]), 'fore-1': (-44, -20, 4, 8, -1, fore[0]), 'fore1': (-44, -20, 4, 8, 1, fore[1])}, 96, 180, 4); c.cap(L, 2, 'tail tip', (0, 0, 0), room=.6, ease=.1)
    pair(A, t, h, hind, 'hind', order=['toe_1', 'toe_2', 'toe_3'], side='toe_4', knee=.2, shin=3); pair(A, t, h, fore, 'fore', order=['toe_1', 'toe_2', 'toe_3'], side='toe_4', knee=.1, shin=3)
    # wing arms: from the upper flank along the bone to the wrist
    r0 = len(before) + 1 + int(np.argmin(abs(s + 28))); u = np.array([15, 23, 31, 38, 43.5, 49, 55, 64, 75, 86, 96, 102.5])
    for S, sc in ((-1, '10_arm_left'), (1, '10_arm_right')):
        g = fields(A, sc); loop = c.hole(t, r0, r0 + 3, *((11, 14) if S > 0 else (18, 21))); P = np.stack([g['spl'](g[k], 4, u) for k in ('PX', 'PY', 'PZ')], 1); T = unit(np.stack([g['spl'](g[k], 4, u + .5) - g['spl'](g[k], 4, u - .5) for k in ('PX', 'PY', 'PZ')], 1)); a = np.arange(12) * np.pi / 6; R = []
        for p, d, e in zip(P, T, transport(T, np.array([-1., .2, .3]))): D = np.cos(a)[:, None] * e + np.sin(a)[:, None] * np.cross(d, e); R.append(p + D * march(g['arm'], p, D, .5, 8)[:, None])
        R = np.array(R) * [1, S, 1]; w = c.tube(c.match(loop, R[0]), R, f'wing arm {"left" if S < 0 else "right"}', room=np.r_[4, 3, np.full(len(R) - 2, 1.6)][:, None], ease=.4); c.cap(w.ids[-1, :-1], 3, 'wrist', T[-1] * [1, S, 1] * 3, room=1, ease=.2)
    return lambda n, m: m in ('skin', 'cheek') or n.startswith('knuckle')
def triceratops(A):
    A.eye = (-18, 7.35, 7.8, 2.7); b = Dino(A); c = A.c; g = A.hg = A.load('lib', 'skull', '09_head'); ss, spl, tip = g['ss'], g['spl'], g['tip']
    def TBW(x): e = tip(np.maximum(x, -53.9)); return -9.4 + (spl(g['KT'], 4, x) + 9.4) * e, -9.4 + (spl(g['KB'], 4, x) + 9.4) * e - .5 * ss(-50, -53.5, x), spl(g['KW'], 4, x) * (.12 + .88 * e)
    seat = A.affine(g['seat']); f = lambda x, y, z: g['head'](x, y, z, *TBW(x)); shield = lambda a, q, d: np.stack([g['FX0'] + .9135 * q - .4067 * d, a, g['FZ0'] + .4067 * q + .9135 * d], -1); hd = lambda v: (2.4 - ss(.2, .8, v) + .25 * ss(.8, .9, v)) * np.sqrt(np.maximum(.0016, 1 - np.minimum(v, 1) ** 14))
    # frill: k = 0..20 from its right corner over the top to the left one; from the skull (root) out to the edge (rim)
    k = np.arange(21); w = (k - 10) / 10.; root = np.stack([-np.sign(w) * np.interp(abs(w), [0, .3, .6, .8, .9, 1], [0, 6, 11.3, 13.5, 13, 11.6]), np.interp(abs(w), [0, .3, .6, .8, .9, 1], [5, 4, .5, -4, -7.4, -10.9])], 1); th = np.radians(-114 * w); sup = lambda v: np.sign(v) * abs(v) ** .909; rim_ = np.stack([28 * sup(np.sin(th)), 6 + (25.25 + 5.25 * np.sign(np.cos(th))) * sup(np.cos(th))], 1)
    def edge(t): h = np.radians(154.5 - 40.5 * t); r = .915 + .085 * t; return np.array([r * 28 * sup(np.sin(h)), 6 + r * 20 * sup(np.cos(h))])        # the lower edge is curved and runs on into the head
    def leaf(t): q = root + (rim_ - root) * t; o = edge(t) - q[0]; q = q + np.interp(abs(w), [.7, .8, .9, 1], [0, .15, .45, 1])[:, None] * o * np.stack([-np.sign(w), 1 + 0 * w], 1); v = g['frv'](q[:, 0], q[:, 1]); d = g['bend'](q[:, 0], q[:, 1]); return shield(q[:, 0], q[:, 1], d + hd(v)), shield(q[:, 0], q[:, 1], d - hd(v)), shield(q[:, 0], q[:, 1], d)
    fr, bk, md = leaf(0.); rings = []
    def turn(w): j = np.arange(17); b = np.radians(np.interp(j, [0, 6, 16], [-90, 32, 90])); b = (1 - w) * ANG(N)[:17] + w * b; return np.r_[b, np.pi - b[15:0:-1]]      # the columns below the corner of the frill are spread up to it
    for A3, x0, x1 in ((fr, fr[0, 0], -9), (md, md[0, 0] + .6, -5), (bk, bk[0, 0] + 1.2, -1)):    # the three rings round the root of the frill; below it they cross the throat
        a, j = turn(1.), np.minimum(np.arange(N), N - np.arange(N)); x = x0 + (x1 - x0) * (1 - j / 6); C = np.stack([x, 0 * x, 0 * x - 2], 1); D = np.stack([0 * a, np.cos(a), np.sin(a)], 1); R = C + D * march(f, C, D, 2, 24, inward=True)[:, None]; R[6:27] = A3; rings.append(R)
    xs = [-51.8, -49, -45.6, -42, -38, -34, -30, -26.4, -22.4, -18, -13.6]; start, _, _ = closed_head(A, xs, g['head'], TBW, (-53.9, 0, -9.6))
    def neck(x, w, lean): q = turn(w); T, B, _ = TBW(x); j = np.minimum(np.arange(N), N - np.arange(N)); C = np.stack([x - lean * np.exp(-((j - 6) / 1.8) ** 2), 0. * j, 0. * j + .55 * B + .45 * T], 1); D = np.stack([0 * q, np.cos(q), np.sin(q)], 1); return C + D * march(f, C, D, 2, 26, inward=True)[:, None]
    c.V[start] = seat(neck(xs[-1], .3, 1.4)); rings.insert(0, neck(-11.6, .65, 2.6))          # the last ring of the head and one over the bosses of the cheeks
    s = np.r_[stations(b, -69, -60)[:-1], stations(b, -60, -26, n=6)[:-1], stations(b, -26, 4)[:-1], stations(b, 4, 50, n=7)[:-1], stations(b, 50, 158)]; z = s[np.argmin(abs(s - 4)):][:8]; q = [seat(r) for r in rings]; H, F_ = ('05_hind_left', '06_hind_right'), ('07_fore_left', '08_fore_right')
    t, L, h = body(A, b, start, q, s, {'hind-1': (z[1], z[7], 4, 8, -1, H[0]), 'hind1': (z[0], z[6], 4, 8, 1, H[1]), 'fore-1': (-60, -26, 4, 8, -1, F_[0]), 'fore1': (-60, -26, 4, 8, 1, F_[1])}, 88, 128, 6); c.cap(L, 2, 'tail tip', (.8, 0, 0), room=.6, ease=.1); c.ease[t.ids[1:5]] = .15; e = np.r_[t.ids[2:5, 6:8].ravel(), t.ids[2:5, 25:27].ravel()]; c.ease[e] = 0; c.room[e] = 0
    loop = c.hole(t, 2, 4, 6, 26); R = []
    for u in (.22, .45, .68, .87, .965): a, d, m = leaf(u); R.append(np.r_[a[:20], a[20:], (m + .4 * (m - np.roll(m, 1, 0)))[20:], d[:0:-1], d[:1], (m + .4 * (m - np.roll(m, -1, 0)))[:1]])
    R = np.array([seat(r) for r in R]); ends = np.isin(np.arange(R.shape[1]), [0, 1, 19, 20, 21, 22, 23, 41, 42, 43]); v = c.tube(loop, R, 'frill', 1.2, room=np.where(ends, 0, 1.5)[None], ease=np.where(ends, 0, .15)[None]); e = v.ids[-1, :-1]; m = c.cap(e, 20, 'frill edge', px=1.2, room=1, ease=.1); c.V[m.ids[1, 1:-1]] = seat(leaf(1.0)[2])[1:-1]
    for S, sd, a, d in ((-1, 'left', H[0], F_[0]), (1, 'right', H[1], F_[1])): column_leg(A, t, h[f'hind{S}'], a, S, f'hind {sd}', room=(4, 2.)); column_leg(A, t, h[f'fore{S}'], d, S, f'fore {sd}')
    d = np.min([np.linalg.norm(c.V - m, axis=1) for m in ((-82.5, -18.2, 45.8), (-88, 9.2, 45.8))], 0); q = np.interp(d, [7, 11], [0, 1]); c.room, c.ease = np.minimum(c.room, 6 * q), c.ease * q      # the bosses of the cheeks are laid right; the neck behind them must not pull them in
    return lambda n, m: m == 'skin'
def ankylosaurus(A):
    A.eye = (-13.6, 9.35, 3.7, 1.95); b = Dino(A); c = A.c; g = A.hg = A.load('lib', 'skull', '09_head'); spl, tip = g['spl'], g['tip']
    def TBW(x): e = tip(np.maximum(x, -32.1)); return -2.2 + (spl(g['KT'], 3, x) + 2.2) * e, -2.2 + (spl(g['KB'], 3, x) + 2.2) * e, spl(g['KW'], 3, x) * (.10 + .90 * e)
    start, seat, _ = closed_head(A, [-31, -29, -26.6, -23.8, -20.6, -17.2, -13.6, -10, -6.6, -3.2, 0], g['head'], TBW, (-32.1, 0, -2.2)); H, F_ = ('05_hind_left', '06_hind_right'), ('07_fore_left', '08_fore_right')
    s = np.r_[stations(b, -73, -62)[:-1], stations(b, -62, -26, n=7)[:-1], stations(b, -26, 0)[:-1], stations(b, 0, 42, n=7)[:-1], stations(b, 42, 133)]; z, y = s[np.argmin(abs(s)):][:8], s[np.argmin(abs(s + 62)):][:8]
    t, L, h = body(A, b, start, [], s, {'hind-1': (z[1], z[7], 3, 7, -1, H[0]), 'hind1': (z[0], z[6], 3, 7, 1, H[1]), 'fore-1': (y[0], y[6], 3, 7, -1, F_[0]), 'fore1': (y[1], y[7], 3, 7, 1, F_[1])}, 72, None, 6)
    q = A.load('lib', '15_club'); a = ANG(16); cx = np.array([-13.2, -10.5, -7, -2.5, 2, 6.5, 10.5, 13.6, 15.8]); C = np.stack([cx, 0 * cx, 0 * cx], 1); D = np.stack([0 * a, np.cos(a), np.sin(a)], 1); sw = float(b.g['swing'](150)); r = np.array([p + D * march(lambda x, y, z: q['knobs'](x, abs(y), z), p, D, 1, 22, inward=True)[:, None] for p in C]); co, si = np.cos(np.radians(-23)), np.sin(np.radians(-23)); W = np.stack([co * r[..., 0] - si * r[..., 1] + 150, si * r[..., 0] + co * r[..., 1] + sw, r[..., 2] + 30.4], -1)
    u = c.tube(L, W, 'club', room=2, ease=.25); c.cap(np.roll(u.ids[-1, :-1], 2), 4, 'club end', (1.5 * co, 1.5 * si, 0), room=1, ease=.1)
    for S, sd, a, d in ((-1, 'left', H[0], F_[0]), (1, 'right', H[1], F_[1])): column_leg(A, t, h[f'hind{S}'], a, S, f'hind {sd}'); column_leg(A, t, h[f'fore{S}'], d, S, f'fore {sd}')
    return lambda n, m: m in ('skin', 'club')
def pads(V, F, I, names, claws, skin):
    """The last ring of every toe and finger goes to where the claw comes out of the pad, and lies round the claw. Narrows the hidden feet of the claws in place."""
    import trimesh; from cage import unit; V = V.copy(); T = trimesh.Trimesh(*skin[:2], process=False); K = [trimesh.Trimesh(p, [t for q in f for t in ((q[0], q[1], q[2]), (q[0], q[2], q[3]))]).convex_hull for p, f in claws]
    def out(m, C, d, lo, hi):
        L, r, _ = m.ray.intersects_location(np.broadcast_to(C, d.shape) + d * lo[:, None], d, multiple_hits=False); x = np.full(len(d), np.nan); x[r] = np.linalg.norm(L - C, axis=1); x[x > hi] = np.nan; return x
    for i, n in enumerate(names):
        if not n.endswith(' tip') or 'tail' in n: continue
        f = F[I == i]; e = np.sort(np.stack([f, np.roll(f, -1, 1)], -1).reshape(-1, 2), 1); u, k = np.unique(e, axis=0, return_counts=True); ring = np.unique(u[k == 1]); mid = np.setdiff1d(f, ring); c = V[ring].mean(0); w = np.argmin([np.linalg.norm(m.vertices - V[mid].mean(0), axis=1).min() for m in K]); k = K[w]
        P = k.vertices; a = unit(P[np.argmax(np.linalg.norm(P - c, axis=1))] - c); x = (P - c) @ a; b = P[x < x.min() + .12 * np.ptp(x)].mean(0); g = P[(x > x.min() + .25 * np.ptp(x)) & (x < x.min() + .55 * np.ptp(x))].mean(0); a = unit(g - b)      # foot and direction of the claw
        d = V[ring] - b; d = unit(d - (d @ a)[:, None] * a); best = None
        for s in np.linspace(.03, .5, 24) * np.ptp(x):
            C = b + a * s; r = out(k, C, d, np.zeros(len(d)), 99)
            if np.isnan(r).any(): continue
            h = out(T, C, d, .8 * r, 2.2 * r.max()); ok = ~np.isnan(h) & (h > 1.02 * r)
            if best is None or ok.mean() >= .6: best = C, r, h
        C, r, h = best; h = np.where(np.isnan(h), 0, h); V[ring] = C + d * np.maximum(np.minimum(h, 1.5 * r), 1.07 * r + .05)[:, None]; V[mid] = C
        p = claws[w][0]; y = (p - b) @ a; o = p - b - y[:, None] * a; p -= o * (.38 * (y < (C - b) @ a - .02 * np.ptp(x)))[:, None]      # the hidden foot of the claw is narrower, so that it cannot show through the toe
    return V
if __name__ == '__main__':
    name = sys.argv[1]; A = Animal(name); keep = globals()[name](A); c = A.c; F, I, RC = c.done(); V0 = c.V.copy(); os.makedirs(HERE + '/out', exist_ok=True)
    if cage.volume(V0, F) < 0: F, RC = F[:, ::-1], RC[:, ::-1]
    pn = [p.name for p in c.patches]; thin = np.array([any(w in n for w in ('sail', 'frill', 'eye', 'head', 'jaw', 'chin', 'snout', 'webs', 'toe', 'finger')) for n in pn]); big = np.array([n.startswith(('trunk', 'tail', 'club')) for n in pn]); calm = np.zeros(len(V0)); calm[F[big[I]].ravel()] = 1; calm[F[~big[I]].ravel()] = 0
    D = detailed(name); skin = joined(D, keep)
    V = V0 if 'raw' in sys.argv else fit(V0, F, c.room, c.ease, Target(*skin), log=name, calm=calm, mend=~thin[I])
    if 'raw' not in sys.argv: from small import small; L = small(A, D); claws = [(np.array(x[2]), x[3]) for x in L if 'claw' in x[0]]; V = untangle(pads(V, F, I, pn, claws, skin) if claws else V, F, c.room, name); q = iter(claws); L = [(x[0], x[1], next(q)[0], *x[3:]) if 'claw' in x[0] else x for x in L]
    u, q = np.unique(F, return_inverse=True); V, F = V[u], q.reshape(F.shape)                                    # the points inside the openings are no longer used
    print(name, len(V), 'points', len(F), 'faces'); names = [p.name for p in c.patches]; px = [p.px for p in c.patches]
    if 'raw' in sys.argv: np.savez(f'{HERE}/out/{name}_raw.npz', V=V, F=F, I=I, RC=RC, names=names); sys.exit()
    np.savez(f'{HERE}/out/{name}.npz', V=V, F=F, I=I, RC=RC, names=names)
    num = lambda x: ('%.3f' % x).rstrip('0').rstrip('.').replace('-0', '0' if abs(x) < .0005 else '-0'); pts = lambda P: ', '.join('(' + ', '.join(num(v) for v in p) + ')' for p in P); fcs = lambda Q: ', '.join('(' + ', '.join(str(int(k)) for k in q) + ')' for q in Q); lines, rows = [], [dict(name='skin', part='skin', mat='skin')]
    def put(n, P, Q, m, col): lines.append(f'{n} = cage([{pts(P)}],\n  [{fcs(Q)}]) | mat("{m}", color=({", ".join("%.3f" % x for x in col)}), roughness={D_[m]:.2f})')
    D_ = {d['mat']: d['rough'] for d in D.values()}; put('skin', V, F, 'skin', np.mean([d['c'].mean(0) for d in D.values() if d['mat'] == 'skin'], 0)); extra = dict(RC0=RC, I0=I); k = {}
    for part, m, P, Q, R in L: k[part] = k.get(part, 0) + 1; n = f'{part}_{k[part]:02d}'; extra[f'RC{len(rows)}'] = R; rows.append(dict(name=n, part=part, mat=m)); put(n, P, Q, m, D[part]['c'].mean(0))
    os.makedirs(home(name) + '/lowpoly', exist_ok=True); open(f'{home(name)}/lowpoly/{name}_low.sculta', 'w').write(f'# {name}: light version. One closed skin of four-sided faces ({len(F)}) and {len(L)} small parts ({sum(len(x[3]) for x in L)} faces).\n# Written by retopo.py; cage(points, faces) comes from sculta.patch.\n' + '\n'.join(lines) + '\n')
    np.savez(f'{HERE}/out/{name}_layout.npz', keep=json.dumps([n for n, d in D.items() if keep(n, d['mat'])]), rows=json.dumps(rows), patches=json.dumps([[a, b] for a, b in zip(names, px)]), **extra)
