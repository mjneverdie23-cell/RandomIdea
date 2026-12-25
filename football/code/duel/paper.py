"""Folded-paper creatures: small faceted 3-D models, painted as flat inked facets.  World axes: x right, y forward, z up, metres.
A mesh is a list of faces (verts (k, 3), front colour, back colour).  Model space: +Y is the way the creature faces."""
import numpy as np, math, cairo
from jj.paint import rgb

CREAM, RUST, INDIGO, GOLD, INK = '#fbf3e2', '#e2603a', '#34508c', '#f0b440', '#3a1d24'
UP = np.array([0., 0., 1.])


def V(*a): return np.array(a, float)


def unit(v): return v / (np.linalg.norm(v) + 1e-9)


def rot(axis, a):
    x, y, z = unit(np.asarray(axis, float)); c, s = math.cos(a), math.sin(a); C = 1 - c
    return np.array([[c + x * x * C, x * y * C - z * s, x * z * C + y * s], [y * x * C + z * s, c + y * y * C, y * z * C - x * s], [z * x * C - y * s, z * y * C + x * s, c + z * z * C]])


def rz(a): return rot(UP, a)


def move(mesh, M=None, t=(0, 0, 0), k=1.):
    M = np.eye(3) if M is None else M; t = np.asarray(t, float); return [((v * k) @ M.T + t, *c) for v, *c in mesh]


def facing(h):
    """heading: 0 looks along +Y, -pi/2 looks along +X (same convention as jj.figure)"""
    return rz(h)


def loft(C, R, cols, n=4, up=UP, caps=True, back=None):
    """tube of flat panels through centres C with half sizes R = (side, up) per ring; cols = colour per panel (cycled)"""
    C = np.asarray(C, float); R = np.asarray(R, float); R = np.stack([R, R], 1) if R.ndim == 1 else R; k = len(C); rings = []
    for i in range(k):
        t = unit(C[min(i + 1, k - 1)] - C[max(i - 1, 0)]); u = up if abs(t @ up) < .93 else V(0, 1, 0); s = unit(np.cross(t, u)); w = np.cross(s, t)
        a = np.arange(n) * 2 * math.pi / n + math.pi / 2; rings.append(C[i] + np.outer(np.cos(a) * R[i, 0], s) + np.outer(np.sin(a) * R[i, 1], w))
    F = []
    for i in range(k - 1):
        for j in range(n):
            q = (j + 1) % n; c = cols[(i * n + j) % len(cols)] if len(cols) > n else cols[j % len(cols)]
            F.append((np.array([rings[i][j], rings[i + 1][j], rings[i + 1][q], rings[i][q]]), c, back or c))
    if caps:
        for r in (rings[0], rings[-1]): F.append((r.copy(), cols[0], cols[0]))
    return F


def tri(*p, c=CREAM, b=None): return (np.array(p, float), c, b or c)


# ------------------------------------------------------------------ models
def sheet(size=.3, bend=.0, c=CREAM, b=RUST):
    s = size / 2; return [(np.array([(-s, -s, 0), (0, -s, bend * s), (0, s, bend * s), (-s, s, 0)]), c, b), (np.array([(0, -s, bend * s), (s, -s, 0), (s, s, 0), (0, s, bend * s)]), c, b)]


def bird(p=0., c=CREAM, b=RUST, fold=1.):
    """p = wing phase (radians); fold 0..1 = how far it has been folded out of its sheet"""
    a, h2 = .52 * math.sin(p), 1.05 * math.sin(p - .55); F = []
    N, T, B, K, Hd, Bk = V(0, .46, 0), V(0, -.62, .10), V(0, -.04, -.22), V(0, 0, .09), V(0, .92, .34), V(0, 1.20, .20)
    for s in (-1, 1):
        w = lambda x, y, z: V(s * x, y, z)
        F += [tri(N, B, T, K, c=c, b=b), tri(w(.05, .34, .05), w(.64, .24, a), w(.60, -.30, a), w(.05, -.36, .05), c=c, b=b), tri(w(.64, .24, a), w(1.38, -.34, h2), w(.60, -.30, a), c=b, b=c), tri(T, w(.26, -1.02, .20), w(0, -.86, .14), c=b, b=c)]
    F += [tri(N + V(.05, 0, 0), K, Hd, c=c, b=c), tri(N - V(.05, 0, 0), K, Hd, c=c, b=c), tri(Hd, Bk, Hd - V(0, .06, .16), c=b, b=b)]
    if fold < 1: F = [(v * [1, 1, fold] * (.55 + .45 * fold), x, y) for v, x, y in F]
    return F


def bone2(a, t, pole, l1, l2):
    d = t - a; L = min(np.linalg.norm(d), (l1 + l2) * .999); u = unit(d); x = (l1 * l1 - l2 * l2 + L * L) / (2 * L); h = math.sqrt(max(l1 * l1 - x * x, 0)); q = unit(pole - u * (pole @ u)); return a + u * x + q * h, a + u * L


def fox(u=0., jaw=.4, look=0., rise=0.):
    """galloping fox, u = stride phase in cycles.  shoulder about 1.35 m"""
    w = 2 * math.pi * u; g = math.sin(w); F = []; body = [RUST, CREAM, '#f3e3cc', '#cf4e30']
    hip, mid, ch = V(0, -.95 + .10 * g, 1.18 + .10 * math.cos(w)), V(0, -.05, 1.36 + .10 * g), V(0, .82 - .10 * g, 1.24 - .10 * math.cos(w)); nk, hd = ch + V(0, .36, .26), ch + V(0, .72, .50 + .05 * g)
    F += loft([hip + V(0, -.26, 0), hip, mid, ch, ch + V(0, .22, .02)], [(.12, .14), (.27, .32), (.22, .27), (.31, .39), (.20, .26)], body); F += loft([ch + V(0, .02, .10), nk, hd], [(.25, .30), (.20, .24), (.13, .15)], body)
    for s in (-1, 1):
        for (root, ph, pole, l1, l2, y0, r0) in ((ch + V(s * .20, .02, -.12), .0 + .10 * (s > 0), V(0, -1, .1), .60, .66, .82, .15), (hip + V(s * .18, .0, -.06), .46 + .10 * (s > 0), V(0, 1, .1), .64, .70, -.95, .19)):
            q = 2 * math.pi * (u + ph); ft = V(s * .17, y0 + .98 * math.cos(q), .10 + .62 * max(0., math.sin(q)) + rise * .2); kn, ft = bone2(root, ft, pole, l1, l2)
            F += loft([root, kn, ft, ft + V(0, .16, -.05)], [(r0 * .7, r0), (.075, .09), (.05, .06), (.06, .05)], [RUST, '#cf4e30', '#cf4e30', RUST, RUST, '#7a2c22', '#7a2c22', RUST, '#5a2020', '#5a2020', '#5a2020', '#5a2020'])
    tl = [hip + V(0, -.24, .06)]
    for i in range(1, 6): tl.append(tl[-1] + V(.10 * math.sin(w - i * .8), -.38, .17 * math.sin(w * 1. - i * .75) + .09))
    F += loft(tl, [(.06, .07), (.19, .20), (.30, .30), (.30, .29), (.19, .18), (.01, .01)], [RUST, '#b8432a', '#b8432a', '#cf4e30'] * 3 + [CREAM, '#f0e0c6', '#f0e0c6', CREAM] * 2)
    P = dict(n=(0, .66, -.06), br=(0, .14, .22), ck=(.31, -.02, -.02), bk=(0, -.30, .12), jw=(0, .04, -.20), et=(.27, -.12, .56), ei=(.02, .04, .20), eo=(.33, -.10, .06)); H = []
    for s in (-1, 1):
        q = lambda k: V(P[k][0] * s, *P[k][1:]); e = lambda a, b, c: q('n') * a + q('br') * b + q('ck') * c + V(s * .012, .012, .012)
        H += [tri(q('n'), q('br'), q('ck'), c=RUST), tri(q('n'), q('ck'), q('jw'), c=CREAM), tri(q('br'), q('bk'), q('ck'), c='#cf4e30'), tri(q('ei'), q('et'), q('eo'), c=RUST, b='#5a2020'), tri(e(.30, .52, .18), e(.20, .36, .44), e(.36, .24, .40), c='#ffd45e')]
    H += [tri((.13, .06, -.13), (0, .50, -.14 - .34 * jaw), (-.13, .06, -.13), c='#7a2c22')]; F += move(H, rz(look) @ rot((1, 0, 0), -.10 + .12 * g), hd + V(0, .10, .02), 1.12)
    return F


BEAM = [V(.15, 2.30, 4.92), V(.72, 2.00, 5.30), V(1.36, 1.90, 5.90), V(1.58, 2.12, 6.70), V(1.20, 2.40, 7.50)]
TINES = [(1, V(.30, .95, .62)), (2, V(1.02, .10, .42)), (2, V(-.22, .75, .75)), (3, V(.92, .05, .72)), (3, V(-.42, .30, .86))]


def stag(nod=0., step=0., rear=0.):
    """the lantern stag.  shoulder 3.4 units, antlers to 8.3.  -> faces, lantern anchors (k, 3)"""
    pale, dusk = '#f7f1e6', '#d9d6e6'; body = [pale, dusk, INDIGO, pale]; F = []; hip, ch = V(0, -1.55, 2.72), V(0, 1.10, 2.86)
    F += loft([hip + V(0, -.50, -.10), hip, V(0, -.7, 2.66), V(0, .1, 2.62), V(0, .7, 2.72), ch, ch + V(0, .48, .14)], [(.28, .38), (.70, .84), (.66, .74), (.70, .82), (.78, 1.00), (.74, 1.04), (.42, .66)], [INDIGO, pale, dusk, INDIGO, pale, dusk, pale, pale], n=4)
    A = np.eye(3) if not nod else rot((1, 0, 0), -nod); pv = ch + V(0, .2, .2); bend = lambda F_: [((v - pv) @ A.T + pv, a, b) for v, a, b in F_]; top = []
    top += loft([ch + V(0, .10, .05), V(0, 1.68, 3.50), V(0, 1.98, 4.10), V(0, 2.18, 4.58)], [(.66, .92), (.50, .66), (.34, .44), (.24, .28)], [INDIGO, pale, dusk, INDIGO])
    for i in range(7):                                                                                 # mane: loose folded leaves down the throat and nape
        t = i / 6.; c = V(0, 1.62 + .50 * t, 3.10 + 1.25 * t)
        for s in (-1, 1): top.append(tri(c + V(s * .10, .22, .14), c + V(s * (.86 - .34 * t), .10 - .3 * t, -.20), c + V(s * .16, .12, -.42), c=[CREAM, RUST][i % 3 == 1], b=INDIGO)); top.append(tri(c + V(0, -.34, .24), c + V(s * .24, -.80, .16), c + V(0, -.42, -.20), c=INDIGO if i % 2 else pale, b=RUST))
    P = dict(n=(0, 1.06, -.34), nb=(.13, .98, -.40), br=(0, .16, .20), ck=(.27, .0, -.10), bk=(0, -.26, .14), jw=(0, .10, -.36), et=(.78, -.18, .22), ei=(.20, -.02, .10), eo=(.24, -.14, -.08)); H = []
    for s in (-1, 1):
        q = lambda k: V(P[k][0] * s, *P[k][1:]); e = lambda a, b, c: q('n') * a + q('br') * b + q('ck') * c + V(s * .02, .0, .015)
        H += [tri(q('n'), q('br'), q('ck'), q('nb'), c=pale), tri(q('nb'), q('ck'), q('jw'), c=dusk), tri(q('br'), q('bk'), q('ck'), c=dusk), tri(q('ei'), q('et'), q('eo'), c=pale, b=RUST), tri(e(.16, .50, .34), e(.10, .30, .60), e(.30, .22, .48), c='#ffcf5a')]
    H += [tri((0, .52, .0), (.07, .20, .20), (0, .06, .24), (-.07, .20, .20), c=RUST)]; top += move(H, None, V(0, 2.26, 4.70), 1.18); lan = []
    for s in (-1, 1):
        m = V(s, 1, 1); B = [b * m for b in BEAM]; top += loft(B, [.12, .11, .10, .08, .015], [CREAM, GOLD, GOLD, CREAM], caps=False)
        for i, d in TINES: p = B[i]; d = d * m; top += loft([p, p + d * .55 + V(0, 0, -.06), p + d], [.08, .06, .012], [CREAM, GOLD, GOLD, CREAM], caps=False); lan.append(p + d * .92)
    F += bend(top); lan = np.array([(l - pv) @ A.T + pv for l in lan])
    for s in (-1, 1):
        k = math.sin(step + (0 if s > 0 else math.pi)); f1, f2 = max(0, k) * .9 + rear * 1.5, max(0, -k) * .25
        F += loft([V(s * .52, 1.05, 2.60), V(s * .58, 1.12 + f1 * .55, 1.45 + f1 * .35), V(s * .55, 1.00 + f1 * .35, .32 + f1 * .85), V(s * .55, 1.12 + f1 * .4, .0 + f1 * .75)], [(.36, .52), (.20, .24), (.13, .14), (.22, .20)], [pale, dusk, dusk, pale, pale, dusk, dusk, pale, INDIGO, INDIGO, INDIGO, INDIGO])
        F += loft([V(s * .50, -1.45, 2.64), V(s * .62, -1.34, 1.74 + f2), V(s * .60, -1.94, .98 + f2), V(s * .56, -1.68, .22 + f2), V(s * .56, -1.54, .0 + f2)], [(.42, .62), (.30, .38), (.16, .18), (.13, .13), (.22, .19)], [pale, dusk, dusk, pale] * 3 + [INDIGO] * 4)
    F += [tri(hip + V(0, -.42, .16), hip + V(s * .20, -.86, -.10), hip + V(0, -.62, -.42), c=RUST, b=CREAM) for s in (-1, 1)]
    return F, lan


def lathe(o, d, prof, col, n=10):
    """turned solid along direction d from o; prof = [(distance, radius)...]"""
    d = unit(np.asarray(d, float)); return loft([np.asarray(o) + d * a for a, _ in prof], [(r, r) for _, r in prof], col, n=n, up=V(.13, .99, .05) if abs(d[2]) > .9 else UP)


def bell(o, d, k=1.):
    """hand bell: wooden grip through the fist at o, mouth toward d"""
    d = unit(np.asarray(d, float)); br = ['#ffe08a', '#f0b440', '#c98526', '#93571c', '#7a4418', '#93571c', '#c98526', '#f0b440', '#ffe08a', '#fff3c4']
    return lathe(o - d * .10 * k, d, [(0, .022 * k), (.15 * k, .020 * k)], ['#6a3a26', '#4a2418']) + lathe(o + d * .05 * k, d, [(0, .03 * k), (.03 * k, .075 * k), (.13 * k, .092 * k), (.22 * k, .115 * k), (.27 * k, .155 * k), (.285 * k, .15 * k)], br)


# ------------------------------------------------------------------ scatter / gather
def scatter(mesh, amt, seed=0, centre=None, spread=9., lift=6., swirl=2.2, flat=True, white=0.):
    """amt(centroid, u) -> 0 (in place) .. 1 (loose sheet in the air); u = per-face random"""
    r = np.random.default_rng(seed); out = []; cen = np.zeros(3) if centre is None else np.asarray(centre, float)
    for v, a, b in mesh:
        c = v.mean(0); u = r.random(); ax = unit(r.normal(0, 1, 3)); sp = r.uniform(3, 9); dz = r.uniform(.2, 1.); dr = r.uniform(.5, 1.3); k = amt(c, u)
        if k is None: continue
        if k <= 0: out.append((v, a, b)); continue
        d = c - cen; ang = swirl * k * (.6 + u); d2 = np.array([d[0], d[1], 0.]); L = np.linalg.norm(d2) + .4; d2 = rz(ang) @ (d2 / L if L > .5 else V(math.cos(u * 6.3), math.sin(u * 6.3), 0)) * (L + spread * dr * k)
        p = V(cen[0] + d2[0], cen[1] + d2[1], c[2] + lift * dz * k); w = (v - c)
        if flat and len(v) >= 3:                                                               # each facet relaxes into a plain square leaf
            s = min(.42 * math.sqrt(max(np.linalg.norm(np.cross(v[1] - v[0], v[2] - v[0])), .05)), .8); e1 = unit(v[1] - v[0]); e2 = unit(np.cross(np.cross(e1, v[2] - v[0]), e1)); Q = np.array([(-s, -s), (s, -s), (s, s), (-s, s)]); sq = Q[:, :1] * e1 + Q[:, 1:] * e2; m = min(1., k * 1.6)
            w = np.array([w[i % len(v)] for i in range(4)]) * (1 - m) + sq * m
        w = w @ rot(ax, k * sp).T; cc = CREAM if white and k > .25 else a; out.append((w + p, cc, b if u < .5 else CREAM))
    return out


def look(d, bank=0.):
    """rotation whose +Y column points along d"""
    d = unit(np.asarray(d, float)); r = np.cross(d, UP); r = unit(r) if np.linalg.norm(r) > 1e-3 else V(1, 0, 0); u = np.cross(r, d); c, s = math.cos(bank), math.sin(bank); return np.stack([r * c + u * s, d, u * c - r * s], 1)


def unfold(mesh, t, origin, speed=26., seed=0, push=5., floor=.02, keep=1.):
    """a wave leaves origin at t = 0 (seconds): every facet it reaches opens into a blank leaf, is blown outward, then flutters down onto the water"""
    r = np.random.default_rng(seed); out = []; o = np.asarray(origin, float)
    for v, a, b in mesh:
        c = v.mean(0); u = r.random(4); ax = unit(r.normal(0, 1, 3)); q = t - np.linalg.norm(c - o) / speed - .05 * u[0]
        if q <= 0: out.append((v, a, b)); continue
        if u[3] > keep and q > .25: continue
        d = unit(c - o + V(0, 0, 1.2)); g = push * (.45 + u[1]); m = min(1., q * 5); p = c + d * g * (1 - math.exp(-2.2 * q)) + V(0, 0, 1.4 * (1 - math.exp(-3 * q))); fall = (1.5 + 1.6 * u[2]) * max(0., q - .25) ** 1.35; z = p[2] - fall; sw = math.sin(q * (2.4 + 2 * u[0]) + 6 * u[1]); p = p + V(.55 * sw, .25 * math.cos(q * 2 + 5 * u[2]), 0)
        s = .20 + .16 * u[2]; ang = q * (5 - 3 * u[1]) + 6 * u[0]; M = rot(ax, ang)
        if z < floor + .35: k = min(1., (floor + .35 - z) / .35); M = rot(ax, ang * 0 + 6 * u[0]) if k < 1 else rz(6 * u[0]); z = max(z, floor)
        p[2] = z; sq = np.array([(-s, -s, 0), (s, -s, 0), (s, s, 0), (-s, s, 0)]) @ M.T; w = np.array([(v - c)[i % len(v)] for i in range(4)]) * (1 - m) + sq * m; out.append((w + p, CREAM if m > .5 else a, '#f2dcc4' if u[0] < .75 else RUST))
    return out


# ------------------------------------------------------------------ painter
_c = {}


def _col(c):
    if c not in _c: _c[c] = rgb(c).astype(float)
    return _c[c]


def paint(cel, mesh, cam, sun=(-.4, -.3, .85), lw=3., lit=(1., 1., 1.), shade=(.62, .50, .66), glow=(), ink=INK, fade=None, near=.25, alpha=1.):
    """flat facets, far to near.  sun = world direction to the light; glow = [(pos, rgb, reach)] warm local lamps; fade = (rgb, d0, d1) aerial tone"""
    sun = unit(np.asarray(sun, float)); L = []; lit, shade = np.asarray(lit, float), np.asarray(shade, float)
    for i, (v, a, b) in enumerate(mesh):
        q, z = cam.project(v)
        if z.min() < near or not np.isfinite(q).all() or q[:, 0].max() < cel.ox - 60 or q[:, 0].min() > cel.ox + cel.w + 60 or q[:, 1].max() < cel.oy - 60 or q[:, 1].min() > cel.oy + cel.h + 60: continue
        c = v.mean(0); n = np.cross(v[1] - v[0], v[2] - v[0]); n = n / (np.linalg.norm(n) + 1e-9); front = n @ (cam.eye - c) > 0; n = n if front else -n; d = n @ sun
        t = 1. if d > .42 else (.62 if d > .02 else .22); base = _col(a if front else b); base = base * (.985 + .03 * ((i * 7919) % 11) / 10.); col = base * (shade * (1 - t) + lit * t)
        for p, g, R in glow:
            w = p - c; r = np.linalg.norm(w); k = max(0., n @ (w / (r + 1e-6)) * .7 + .3) / (1 + (r / R) ** 2)
            if k > .02: col = col + base * np.asarray(g) * (round(k * 5) / 5. * .8 + .2 * k)
        dist = float(z.mean())
        if fade is not None: k = min(max((dist - fade[1]) / (fade[2] - fade[1]), 0), 1); col = col * (1 - k) + np.asarray(fade[0]) * k
        L.append((dist, q, np.clip(col, 0, 1.)))
    L.sort(key=lambda e: -e[0]); c = cel.ctx; c.set_line_join(cairo.LINE_JOIN_ROUND); c.set_line_cap(cairo.LINE_CAP_ROUND); k = _col(ink)

    def path(q):
        c.new_path(); c.move_to(*q[0])
        for p in q[1:]: c.line_to(*p)
        c.close_path()
    if lw > .3:
        c.set_source_rgba(*k, alpha); c.set_line_width(lw * 2.)
        for _, q, _c2 in L: path(q); c.stroke()
    for _, q, col in L:
        path(q); c.set_source_rgba(*col, alpha); c.fill_preserve()
        if lw > .3: m = col * .5 + k * .5; c.set_source_rgba(*m, alpha); c.set_line_width(max(.7, lw * .42)); c.stroke()
        else: c.new_path()
    return cel
