"""Where the edge loops go. Uses the detailed models' own Sculta formulas (poses, outlines, muscle fields) to place every ring near its final spot."""
import sys, os, re, numpy as np
from cage import Cage, unit
HERE = os.path.dirname(os.path.abspath(__file__)); home = lambda n: os.path.normpath(f"{HERE}/../../{'characters' if n.endswith('dragon') else 'dinosaurs'}/{n}"); N = 32                 # faces round the body
class Animal:
    def __init__(s, name):
        s.name = name; s.dir = home(name); sys.path.insert(0, s.dir); import preview; s.p = preview; s.c = Cage(); s.eyes = []
    def load(s, *names, keep=''):
        """The formulas and numbers of some scripts, without building their parts."""
        t = '\n'.join(open(f'{s.dir}/{n}.sculta').read() for n in names); d, out = 0, []
        for l in t.split('\n'):                                          # join lines that belong together, then drop the parts
            b = re.sub(r'#.*', '', l)
            if d == 0: out.append(b)
            else: out[-1] += ' ' + b.strip()
            d += sum(b.count(c) for c in '([') - sum(b.count(c) for c in ')]')
        t = '\n'.join(l for l in out if not re.match(r'(?!def )\w+ = .*\b(stretch|limbskin|digit|seat|loft|sheet|inst|aim|nail|side|icosphere|mat|knob|lay)\(', l)); g = dict(s.p.E); exec(s.p.translate(t), g); return g
    def script(s, n): return open(f'{s.dir}/{n}.sculta').read()
    def affine(s, *ops):                                                 # what seat() or gape() does, as a function on points
        m = s.p.Mesh(np.array([[0, 0, 0], [1, 0, 0], [0, 1, 0], [0, 0, 1.]]), np.zeros((0, 3), int))
        for o in ops: m = o(m)
        t = m.v[0].copy(); M = (m.v[1:] - t).copy(); return lambda P: np.asarray(P, float) @ M + t

def march(f, C, d, r0, R, n=40, step=.8, inward=False):
    """Walks from C along d until the field f(x, y, z) is 0. inward = start outside at R."""
    r = np.ones(d.shape[:-1]) * (R if inward else r0)
    for _ in range(n): p = C + d * r[..., None]; r = np.clip(r - step * f(p[..., 0], p[..., 1], p[..., 2]), .05, R)
    return r
ANG = lambda K, j=0: -np.pi / 2 + 2 * np.pi * (np.arange(K) + j) / K      # column 0 below, K/4 on the right side (+y), K/2 on top

# ---- body: a tube along the spine. frame(s) = middle, sideways, upwards, distance to the back, the belly and the flank
class Dino:
    def __init__(b, A): b.g = A.load('lib'); b.k = .43
    def frame(b, x):
        g = b.g; T, B, W = (float(g['spl'](g[k], 12, x)) for k in ('TOP', 'BOT', 'WID')); return np.array([x, float(g['swing'](x)), B + b.k * (T - B)]), np.array([0, 1., 0]), np.array([0, 0, 1.]), (1 - b.k) * (T - B), b.k * (T - B), W
class Drake:
    def __init__(b, A):
        b.g = g = A.load('lib', 'spine'); b.s = np.arange(-165, 280, .5); r = np.stack([g['spl'](g[k], 5, b.s) for k in ('RX', 'RY', 'RZ')], 1); q = np.sign((r[1:] * r[:-1]).sum(1)); b.q = np.r_[1, np.cumprod(q)]; b.q *= np.sign(r[np.argmin(abs(b.s)), 1]) * b.q[np.argmin(abs(b.s))]       # sideways stays on the same side, also where the tail turns round
    def frame(b, s):
        g = b.g; S = lambda k, h=5: float(g['spl'](g[k], h, s)); R = np.array([S('RX'), S('RY'), S('RZ')]); R = R * b.q[int(np.argmin(abs(b.s - s)))]; return np.array([S('SX'), S('SY'), S('SZ')]), unit(R), unit(np.array([S('UX'), S('UY'), S('UZ')])), S('ST', 8), S('SB', 8), S('SW', 8)
def bodyring(b, s, K=N, j=0):
    C, R, U, t, w, f = b.frame(s); a = ANG(K, j); c, k = np.cos(a), np.sin(a); r = 1 / ((abs(c) / f * (1 + .2 * np.maximum(k, 0))) ** 2.15 + (np.maximum(k, 0) / t + np.maximum(-k, 0) / w) ** 2.15) ** .4651; return C + (r * c)[:, None] * R + (r * k)[:, None] * U
def stations(b, s0, s1, aspect=1.25, n=None, K=N):
    """Places between s0 and s1 (both included): about square faces, or exactly n steps."""
    x = np.linspace(s0, s1, 200); per = np.array([np.linalg.norm(np.diff(bodyring(b, t), axis=0, append=bodyring(b, t)[:1]), axis=1).sum() for t in x]); I = np.r_[0, np.cumsum(np.diff(x) / (.5 * (per[1:] + per[:-1])) * K / aspect)]
    n = n or max(1, round(I[-1])); return np.interp(np.linspace(0, I[-1], n + 1), I, x)

# ---- limbs
def digits(A, script):
    """name -> angle a, slope p, length L, thickness r, joints, bends, ..., root"""
    return {m[1]: [float(v) for v in m[2].split(',')] for m in re.finditer(r'(?m)^((?:toe|finger)_\d) = digit\((.*?)\)', A.script(script))}
class Digit:
    def __init__(q, a, p, L, r, n, bn, cu, l0, l1, h0, h1, ox, oy, oz):
        a, p = np.radians([a, p]); ca, sa, cp, sp = np.cos(a), np.sin(a), np.cos(p), np.sin(p); q.L, q.r, q.bn, q.cu = L, r, bn, cu
        q.o = np.array([ox, oy, oz]); q.d = np.array([-ca * cp, sa * cp, -sp]); q.s = np.array([sa, ca, 0]); q.h = np.array([-ca * sp, sa * sp, cp])      # along, outwards, up
    def at(q, d, s=0, h=0): d, s, h = (np.asarray(v, float)[..., None] for v in (d, s, h)); return q.o + q.d * d + q.s * (s + q.bn * d * d) + q.h * (h - q.cu * d * d)
SQ = [(-1, 1), (0, 1), (1, 1), (1, 0), (1, -1), (0, -1), (-1, -1), (-1, 0)]   # the eight points of a 2 x 2 block: outwards, up
def digit_tube(c, loop, q, field, S, name, at=(.32, .58, .80, .94), room=.9, px=1., ease=.3):
    a = np.arctan2([y for _, y in SQ], [x for x, _ in SQ]); D = np.cos(a)[:, None] * q.s + np.sin(a)[:, None] * q.h; R = []
    for u in at: C = q.at(u * q.L); r = march(field, C, D, .6 * q.r, 1.25 * q.r, 25); R.append(C + D * r[:, None])
    R = np.array(R) * [1, S, 1]; p = c.tube(c.match(loop, R[0]), R, name, px, room=room * q.r / 2.5, ease=ease); e = p.ids[-1, :-1]; t = (q.d - 2 * q.cu * q.L * q.h) * [1, S, 1]; m = c.cap(e, 2, name + ' tip', unit(t) * .3 * q.r, px, room=.4 * room * q.r / 2.5, ease=.2); C = q.at(at[-1] * q.L); i = m.ids[1, 1]; c.V[i] = (C + unit(t * [1, S, 1]) * .75 * march(field, C, unit(t * [1, S, 1]), .05, q.r, 25)) * [1, S, 1]; c.room[i] = 0
def leaves(q, limb, most):
    """How far along (0..1) a toe comes out of the foot or the leg."""
    u = np.linspace(.08, most, 60); f = limb(*(q.at(u * q.L).T)); return u[np.argmax(f > -.25 * q.r)] if (f > -.25 * q.r).any() else most
def curve(L, K, R, H, C, n):
    """n rings from the opening L (middle H) round the joint K to the ring R (middle C)."""
    f = ((np.arange(n) + 1) / (n + 1))[:, None, None]; return (1 - f) ** 2 * L + 2 * f * (1 - f) * (K + .5 * (L - H + R - C)) + f * f * R
def foot_loop(Q, D):
    """The front of a foot as a grid of 2 rows of faces: two faces per toe and one for the web between two toes. Returns the points grid[3, 3 per toe]."""
    G = [[q.at(d * q.L, s * .92 * q.r, h * .85 * q.r) for q, d in zip(Q, D) for s in (-1, 0, 1)] for h in (1, 0, -1)]; return np.array(G)
def rim(G): return np.concatenate([G[0, :-1], G[:-1, -1], G[-1, :0:-1], G[:0:-1, 0]])
def transport(T, e):                                                     # carries the direction e along the tangents T without twisting it
    out = []
    for t in T: e = unit(e - t * (e @ t)); out.append(e)
    return np.array(out)
def fields(A, script):
    """The formulas of one limb script and all it uses."""
    w = A.script(script).split('\n')[0].replace('# with:', '').split(); early = [f for f in ('fore', 'hind', 'wing', 'trunk', 'spine', 'body', 'beam', 'skull', 'digits', 'leg', 'foot') if f in w and f != 'digits']; return A.load('lib', *early, script)
def even(r, most=1.3):
    """Radii of a ring round a limb: no ray may run on along a toe or into the next joint; then slightly smoothed."""
    r = np.minimum(r, most * np.median(r)); return .5 * r + .25 * (np.roll(r, 1) + np.roll(r, -1))
def limb(A, body, hole, script, S, name, order=None, side=None, thigh=3, shin=4, room=(5, 1.6), px=1., knee=.0):
    """hole = (r0, r1, c0, c1) in the body patch. order = toes in the front row, from the inside out; side = a toe that starts from the flank of the foot."""
    c = A.c; g = fields(A, script); field = lambda x, y, z: g['smin'](g['limb'](x, y, z), g['toes'](x, y, z), g['WEB'])
    k = {n: float(g[n]) for n in 'KX KY KZ AX AY AZ FX FY FZ'.split()}; Kn, An, Fo = (np.array([k[n + a] for a in 'XYZ']) for n in 'KAF'); flip = np.array([1, S, 1.]); Q = {n: Digit(*v) for n, v in digits(A, script).items()}; T = [Q[n] for n in order]
    U0 = {n: leaves(q, g['limb'], .42) for n, q in Q.items()}; G = foot_loop(T, [U0[n] for n in order]); loopF = rim(G); K = len(loopF); fwd = unit(sum(q.d for q in T)); up = unit(sum(q.h for q in T)); mid = G.mean((0, 1)); floor = min(.35, G[..., 2].min()) if Fo[2] < 9 else -99
    loop = c.hole(body, *hole); assert len(loop) == K, (name, len(loop), K); H = c.V[loop].mean(0) * flip
    # path: hip - knee - ankle - foot; more rings where the leg bends
    P = np.array([Kn + (An - Kn) * t for t in knee + (1 - knee) * np.arange(shin + 1) / (shin + .55)] + [An + (Fo - An) * t for t in (.28, .7)]); far = np.vstack([Kn, P, Fo]); T_ = unit(far[2:] - far[:-2]); down = unit(Fo - An)
    P = np.vstack([P, Fo + .1 * (mid - Fo), Fo + .55 * (mid - Fo)]); T_ = np.vstack([T_, unit(down + .9 * fwd), unit(.35 * down + fwd)])          # the last two rings turn from the leg to the toes: over the instep and under the heel
    # columns: counted back from the toes, whose places are fixed
    e = [up]
    for t in np.vstack([fwd, T_[::-1]]): e.append(unit(e[-1] - t * (e[-1] @ t)))
    X = loopF - mid; x, y = X @ e[1], X @ np.cross(fwd, e[1]); th = np.arctan2(y, x); turn = 1 if np.sum(x * np.roll(y, -1) - y * np.roll(x, -1)) > 0 else -1; ph = np.angle(np.exp(1j * (th - turn * 2 * np.pi * np.arange(K) / K)).sum())
    R = []
    for i, (p, t, u) in enumerate(zip(P, T_, e[2:][::-1])): a = ph + turn * 2 * np.pi * np.arange(K) / K; D = np.cos(a)[:, None] * u + np.sin(a)[:, None] * np.cross(t, u); r = even(march(g['limb'], p, D, .5, 4.2 * float(g['RC']))); q = np.where(D[:, 2] < 0, (p[2] - floor) / np.maximum(-D[:, 2], 1e-3), 99); R.append(p + D * np.minimum(r, q)[:, None])
    R = np.array(R); top = c.match(loop, R[0] * flip); Lp = c.V[top] * flip; out = np.concatenate([curve(Lp, Kn, R[0], H, P[0], thigh), R]) * flip
    rm = np.r_[np.full(thigh, room[0]), np.full(len(R) - 4, room[1]), np.full(4, .8 * room[1])]; tube = c.tube(top, out, name, px, room=rm[:, None], ease=np.r_[np.full(thigh, .4), np.full(len(R) - 2, .15), .15, .15][:, None])
    end = c.add(loopF * flip, room=.5 * room[1], ease=.2); ft = c.grid(np.vstack([tube.ids[-1, :-1], end]), name + ' foot', True, px); n = G.shape[1] - 1; cp = c.cap(end, n, name + ' webs', px=px, room=.6 * room[1], ease=.2); inner = cp.ids[1, 1:-1]; c.V[inner] = G[1, 1:-1] * flip
    for i, nm in enumerate(order): digit_tube(c, c.hole(cp, 0, 2, 3 * i, 3 * i + 2), Q[nm], field, S, f'{name} {nm}', at=tuple(U0[nm] + (.94 - U0[nm]) * np.array([.25, .55, .8, 1])), px=1.3 * px)
    if side:                                                             # nearest block of the leg tube to this toe's root
        q = Q[side]; u0 = leaves(q, g['limb'], .6); root = q.at(u0 * q.L) * flip; J = tube.ids[thigh + 1:, :-1]; d = np.linalg.norm(c.V[J] - root, axis=-1); r, j = np.unravel_index(np.argmin(d[1:-1]), d[1:-1].shape); r += thigh + 2
        lp = c.hole(tube, r - 1, r + 1, j - 1, j + 1); a = np.arctan2([y for _, y in SQ], [x for x, _ in SQ]); D = np.cos(a)[:, None] * q.s + np.sin(a)[:, None] * q.h; w = q.at(u0 * q.L) + D * 1.75 * q.r; lp = c.match(lp, w * flip); c.V[lp] = .25 * c.V[lp] + .75 * w * flip; c.ease[lp] = 0; c.room[lp] = 1.2
        digit_tube(c, lp, q, field, S, f'{name} {side}', at=tuple(u0 + (.95 - u0) * np.array([.3, .65, 1])), px=1.3 * px, room=.5, ease=0)
    return tube

# ---- head
def eye_block(A, p, r, j, E, face, local, name, rad, S, px=2.):
    """Lids: three rings round the eye in place of the 2 x 2 faces round point (r, j); the last ring lies inside the eyeball. E(x, z) = 1 on the rim of the socket."""
    c = A.c; loop = c.hole(p, r - 1, r + 1, j - 1, j + 1); a = np.arange(8) * np.pi / 4; dx, dz = np.cos(a), np.sin(a); ex, ey, ez = A.eye[:3]; k = 1 / E(ex + dx * 1e-3, ez + dz * 1e-3) * 1e-3; R = []
    for q in (1.85, 1.22): x, z = ex + q * k * dx, ez + q * k * dz; R.append(np.stack([x, S * face(x, z), z], 1))
    x, z = ex + .86 * k * dx, ez + .86 * k * dz; R.append(np.stack([x, np.full(8, S * (ey - .05 * rad)), z], 1)); R = np.array(R); R = local(R.reshape(-1, 3)).reshape(R.shape); m = c.match(loop, R[0]); t = c.tube(m, R, name, px, room=np.array([.8, .5, 0])[:, None], ease=np.array([.1, 0, 0])[:, None]); c.cap(t.ids[-1, :-1], 2, name + ' back', px=.5, room=0, ease=0)
def nudge(a, target, wide=4, gap=0.):                                    # shifts the angles a a little so that one of them is the target, with at least gap to its neighbours
    j = int(np.argmin(abs(a - target))); k = np.arange(len(a)) - j; a = a + (target - a[j]) * np.maximum(0, 1 - abs(k) / wide); step = .5 * (a[min(j + 1, len(a) - 1)] - a[max(j - 1, 0)]); return a + np.sign(k) * max(0, gap - step) * np.clip(1 - (abs(k) - 1) / wide, 0, 1), j
def bridge(R, C, corner=()):
    """The skin of the cheek: points of a ring that fell into the gap between the jaws (towards its middle C) are brought out to the line between their neighbours."""
    n = len(R); r = np.linalg.norm(R - C, axis=1); ok = r > 5; ok[list(corner)] = True
    for _ in range(4):
        for k in np.where(~ok)[0]:
            p, q = next(i for i in range(1, n) if ok[(k - i) % n]), next(i for i in range(1, n) if ok[(k + i) % n]); R[k] = R[(k - p) % n] + (R[(k + q) % n] - R[(k - p) % n]) * p / (p + q)
        r = np.linalg.norm(R - C, axis=1)
        for k in range(n):
            a, b = R[k - 1], R[(k + 1) % n]; ok[k] = k in corner or not N // 8 < min(k, n - k) < 3 * N // 8 or r[k] > .8 * np.linalg.norm(.5 * (a + b) - C)
def open_head(A, top, lip, low, jlip, back, hinge, crease, cheek=((), ()), pw=10, hu=4, room=2.5):
    """Head with an open mouth. Every ring leans: x on top and x at the lips differ (top, lip for the upper head; low, jlip for the jaw, measured with the
    jaw shut), from the joint to the tip. back = rings behind the joint. hinge = x on top, x below, and the corner of the mouth (x, y, z); crease = where
    palate and mouth floor meet (x, z). cheek = for the first rings of either half: the
    edge of the soft skin in the corner of the mouth, from the joint to the lips. Returns the joint's ring, whose columns continue into the neck, and the rings behind it."""
    c = A.c; g = A.load('lib', 'skull'); seat, gape = A.affine(g['seat']), A.affine(g['gape']); hl = N // 2 - pw - hu; nu, nl = pw + 2 * hu, pw + 2 * hl; XL = float(g['XL'])
    f_up = lambda x, y, z: g['head'](x, y, z, g['top'](x), g['low'](x), g['wide'](x)); f_low = lambda x, y, z: g['blob'](y, z, g['jtop'](x), g['jlow'](x), g['jwide'](x), .05, .3)
    o = gape(np.zeros((1, 3)))[0]; M = gape(np.eye(3)) - o; shut = lambda P: (P - o) @ M.T                                             # opened jaw -> shut jaw
    def both(x, y, z): q = shut(np.stack([x, y, z], -1)); return np.minimum(f_up(np.minimum(x, 5), y, z), f_low(np.clip(q[..., 0], XL + 1, 6), q[..., 1], q[..., 2]) + 4 * np.maximum(0, q[..., 0] - 6))
    E = A.eye; u = np.linspace(-1, 1, pw + 1)[1:-1]; hollow = np.clip(1.6 - 2 * abs(u), 0, 1)
    def half(x0, x1, keys, f, n, sg, depth, eye=0):
        """One ring of the upper head (sg = 1) or the jaw (-1): outside from the left lip round to the right one, then the inside points from left to right."""
        T, B, W = (float(g[k](x1)) for k in keys); e = np.arctan2(.8 * W, -.5 * (T - B)); a = np.linspace(-e, e, n + 1)
        if eye: h = n // 2; t = float(g['top'](E[0])) + float(g['low'](E[0])); r, _ = nudge(a[h:], np.arctan2(E[1], E[2] - .5 * t), 3); a = a + eye * (np.r_[-r[:0:-1], r] - a)
        x = x0 + (x1 - x0) * (a / e) ** 2; T, B = g[keys[0]](x), g[keys[1]](x); C = np.stack([x, 0 * x, .5 * (T + B)], 1); D = np.stack([0 * a, np.sin(a), sg * np.cos(a)], 1); O = C + D * march(f, C, D, 1, 24)[:, None]
        return O, np.stack([0 * u + x1, u * O[-1, 1], O[-1, 2] + sg * .75 * depth * hollow], 1)
    a = ANG(N); D = np.stack([0 * a, np.cos(a), np.sin(a)], 1); xt, xb, (xc, yc, zc) = hinge; cr, cl = nl // 2, N - nl // 2; j = np.minimum(np.arange(N), N - np.arange(N))
    x = np.where(j >= cr, xc + (xt - xc) * np.sin(np.pi / 2 * (j - cr) / (N / 2 - cr)), xc + (xb - xc) * np.sin(np.pi / 2 * (cr - j) / cr)); C = np.stack([x, 0 * x, 0 * x + zc], 1); t = float(g['top'](E[0])) + float(g['low'](E[0])); e = np.linspace(-.5, .5, N // 2 + 1) * np.pi; r, _ = nudge(e[N // 4:], np.arctan2(E[1], E[2] - .5 * t), 3); d = .6 * (r - e[N // 4:]); da = 0 * a; da[N // 4:N // 2 + 1] -= d[::-1]; da[N // 2:3 * N // 4 + 1] += d; DJ = np.stack([0 * a, np.cos(a + da), np.sin(a + da)], 1)
    J = C + DJ * march(both, C, DJ, 1, 26, inward=True)[:, None]
    J[cr], J[cl] = [xc, yc, zc], [xc, -yc, zc]; bridge(J, C, (cr, cl)); rm = np.full(N, room); rm[[cr, cl]] = .5; es = np.full(N, .1); es[[cr, cl]] = 0; outer = c.add(seat(J), room=rm, ease=es)
    w = 1 - u ** 2; crs = c.add(seat(np.stack([xc + (crease[0] - xc) * w, .95 * u * yc, zc + (crease[1] - zc) * w], 1)), room=0, ease=0)       # left to right
    def full(x): C = np.array([x, 0, .4 * float(g['top'](min(x, 3))) + .6 * float(gape([[min(x, 3), 0, float(g['jlow'](min(x, 3)))]])[0, 2])]); return C + D * march(both, C, D, 1, 26, inward=True)[:, None]
    def back_ring(x): R = full(x); bridge(R, R.mean(0) * [1, 0, 1]); return R
    put = lambda R: seat(R.reshape(-1, 3)).reshape(R.shape); ei = int(np.argmin(abs(np.array(top) - E[0]))); up = [half(p, q, ('top', 'low', 'wide'), f_up, nu, 1, float(g['PD']), max(0, min(1, 1.6 - .3 * abs(i - ei)))) for i, (p, q) in enumerate(zip(top, lip))]
    RU = np.array([np.r_[O[::-1], I] for O, I in up]); RL = np.array([np.r_[O, I[::-1]] for O, I in (half(p, q, ('jtop', 'jlow', 'jwide'), f_low, nl, -1, float(g['PJ'])) for p, q in zip(low, jlip))])
    RL = gape(RL.reshape(-1, 3)).reshape(RL.shape)
    for R, n, ch, sg in ((RU, nu, cheek[0], 1), (RL, nl, cheek[1], -1)):
        for r, (x, y, z) in zip(R, ch):                                  # these rings run on over the cheek to its edge; inside they bend back into the mouth
            e = [r[k].copy() for k in (0, n)]; a, b = (1, n - 1), (2, n - 2); m = np.array([1, -1. if sg < 0 else 1, 1])
            for k, k2, k3, p in ((0, 1, 2, e[0]), (n, n - 1, n - 2, e[1])): r[k3] = .5 * (r[k2] + r[k3]); r[k2] = p; r[k] = [x, np.sign(p[1]) * y, z]
            i = r[n + 1:]; w = 1 - abs(u) ** 3; i[:, 1] = np.linspace(r[n, 1], r[0, 1], pw + 1)[1:-1]; i[:, 0] = x + w * .55 * (crease[0] - x); i[:, 2] = z + w * (i[:, 2] - z)
    opts = lambda n, R: dict(room=np.broadcast_to(np.r_[np.full(n + 1, room), np.full(pw - 1, .7)], R.shape[:2]), ease=.1)
    tu = c.tube(np.r_[outer[cr:cl + 1], crs], put(RU), 'upper head', 1.7, **opts(nu, RU)); tl = c.tube(np.r_[outer[cl:], outer[:cr + 1], crs[::-1]], put(RL), 'jaw', 1.7, **opts(nl, RL))
    for t, h, nm, tip in ((tu, hu, 'snout', seat([[XL, 0, float(g['C0'])]])), (tl, hl, 'chin', seat(gape([[XL + .8, 0, float(g['C1'])]])))): e = np.roll(t.ids[-1, :-1], -h); c.cap(e, pw, nm, (tip[0] - c.V[e].mean(0)) * .9, 1.7, room=2, ease=.1)
    h = nu // 2; k = int(np.argmin(np.linalg.norm(up[ei][0][h:, 1:] - [E[1], E[2]], axis=1))); face = lambda x, z: march(f_up, np.stack([x, 0 * x, z], -1), np.broadcast_to([0, 1., 0], (*np.shape(x), 3)), 1, 24, inward=True)
    for S, col in ((1, h - k), (-1, h + k)): eye_block(A, tu, ei + 1, col, g['eye'], face, seat, f'eye {"left" if S < 0 else "right"}', E[3], S)
    return outer, [seat(back_ring(x)) for x in back]

def closed_head(A, xs, head, TBW, front, room=2.5, back=()):
    """Head with a shut mouth: one tube from the beak backwards. TBW(x) = top, bottom, half width; head = the field; front = tip of the beak. Returns the tube and the ring behind which the neck starts."""
    c = A.c; g = A.hg; seat = A.affine(g['seat']); E = A.eye; f = lambda x, y, z: head(x, y, z, *TBW(x)); a = ANG(N); ei = int(np.argmin(abs(np.array(xs) - E[0]))); dz = .5 / g['eye'](E[0], E[2] + .5); R = []
    for i, x in enumerate(xs):
        T, B, W = (float(v) for v in TBW(x)); zc = .55 * B + .45 * T; w = max(0, min(1, 1.6 - .3 * abs(i - ei))); q = a[N // 4 - 5:N // 2 + 1]; th = np.arctan2(E[2] - zc, E[1]); r, _ = nudge(q, th, 4, 2.0 * dz / np.hypot(E[1], E[2] - zc)); d = w * (r - q); da = 0 * a; da[N // 4 - 5:N // 2 + 1] = d; da[N // 2:3 * N // 4 + 6] -= d[::-1]; D = np.stack([0 * a, np.cos(a + da), np.sin(a + da)], 1); C = np.array([x, 0, zc]); R.append(C + D * march(f, C, D, 2, 26, inward=True)[:, None])
    R = np.array(R); start = c.add(seat(R[-1]), room=room, ease=.2); t = c.tube(start, np.array([seat(r) for r in R[-2::-1]]), 'head', 1.7, room=room, ease=.12); L = np.roll(t.ids[-1, :-1], -(N // 2 - 5)); c.cap(L, 10, 'beak', (seat([front])[0] - c.V[L].mean(0)) * .9, 1.7, room=1.5, ease=.1)
    face = lambda x, z: march(f, np.stack([x, 0 * x, z], -1), np.broadcast_to([0, 1., 0], (*np.shape(x), 3)), 1, 26, inward=True); k = int(np.argmin(np.linalg.norm(R[ei][:N // 2, 1:] - [E[1], E[2]], axis=1)))
    for S, col in ((1, k), (-1, N - k)): eye_block(A, t, len(xs) - 1 - ei, col, g['eye'], face, seat, f'eye {"left" if S < 0 else "right"}', E[3], S)
    return start, seat, R
def column_leg(A, body, hole, script, S, name, thigh=3, shin=3, room=(6, 2.), knee=.25, px=1.):
    """A pillar of a leg: rings from the hole in the trunk down to the ground, and a flat sole."""
    c = A.c; g = fields(A, script); f = g['limb']; Kn, An = (np.array([float(g[n + a]) for a in 'XYZ']) for n in 'KA'); Fo = np.array([float(g['FX']), float(g['FY']), 0]); flip = np.array([1, S, 1.]); loop = c.hole(body, *hole); K = len(loop); H = c.V[loop].mean(0) * flip
    P = [Kn + (An - Kn) * t for t in knee + (1 - knee) * np.arange(shin + 1) / (shin + .3)] + [np.array([*(An + (Fo - An) * (1 - z / An[2]))[:2], z]) for z in (.62 * An[2], .34 * An[2], .12 * An[2], .5)]; P = np.array(P); far = np.vstack([.5 * (H + Kn), P, P[-1] - [0, 0, 3]]); T = unit(far[2:] - far[:-2]); T[-4:] = [0, 0, -1]
    e = transport(T[::-1], np.array([-1., 0, 0]))[::-1]; R = []
    for p, t, u in zip(P, T, e): a = (np.arange(K) - 3) * 2 * np.pi / K; D = np.cos(a)[:, None] * u + np.sin(a)[:, None] * np.cross(t, u); r = even(march(f, p, D, 1, 20), 1.35 if p[2] > .5 * An[2] else 1.2); R.append(p + D * r[:, None])
    R = np.array(R); R[-1] = [p + D * even(march(f, p, D, 1, 20), 1.35)[:, None] for p in [P[-1]]][0]; R[-1, :, 2] = .3; top = c.match(loop, R[0] * flip); out = np.concatenate([curve(c.V[top] * flip, Kn, R[0], H, P[0], thigh), R]) * flip
    t = c.tube(top, out, name, px, room=np.r_[np.full(thigh, room[0]), np.full(len(R) - 2, room[1]), .5, 0][:, None], ease=np.r_[np.full(thigh + len(R) - 3, .5), .3, .15, 0][:, None]); c.cap(t.ids[-1, :-1], 6, name + ' sole', px=.7 * px, room=0, ease=.3); return t
def ridge_order(r0, r1, c0, c1): return [(r0, c) for c in range(c0, c1)] + [(r, c1) for r in range(r0, r1)] + [(r1, c) for c in range(c1, c0, -1)] + [(r, c0) for r in range(r1, r0, -1)]
