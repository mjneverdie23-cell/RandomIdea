"""ONE BALL: every career goal is a ball, and you stand on top of the pile: a looping upright Short in one take.  The voice decides the timing (out/oneball/voice.json).
  python -m duel.oneball words | look [FROM TO STEP] | big SEC SEC ... | still SEC | render | patch FROM TO          -> out/oneball
One football is 22 cm high.  Haaland 387 balls = 85 m, Mbappé 459 = 101 m, Messi 937 = 206 m, Ronaldo 992 = 218 m (1 January 2027).  The tower grows from below and lifts you past the four of them; then it falls, down to one ball."""
from duel.looper import *
from duel.faces import feel
from duel.celebrate import LOTUS, PROUD, SKYPT
from duel.goal import SIU
from duel.match import SAT
from duel import paris as pa
from numba import njit
SCRIPT = [(0.05, "*One *ball."), (1.0, "That's *one *goal."), (2.2, "*Stand on it."), (3.4, "Now, let's *stack them *up."), (5.2, "*Over *380 *goals."), (7.2, "That's *Haaland."), (8.3, "You're *85 *meters high."), (10.2, "*Over *450."), (11.6, "*Mbappé."), (12.5, "Now you're higher than *Big *Ben."), (14.6, "Don't look *down."), (15.8, "*Messi."), (16.8, "*937 *goals."), (18.6, "That's *206 *meters."), (20.6, "And you're still *not at the *top."), (22.4, "*Ronaldo."), (23.4, "*992 *goals."), (25.2, "*218 *meters."), (26.9, "He only needs *8 *more to reach *one *thousand."), (29.6, "But the tower starts to *shake."), (31.4, "You *fall."), (32.3, "All the way *down."), (33.5, "And what's left *under your *feet?")]
F_ = Film('oneball', SCRIPT, 35.2); said, at, N = F_.said, F_.at, F_.N
t_ = lambda f: f / 24.
D = .22; n_of = dict(haaland=387, mbappe=459, messi=937, ronaldo=992); H_ = {k: v * D for k, v in n_of.items()}; O = V(-22., 0, 0)
SPOT = dict(haaland=(-.15, 1.35), mbappe=(-.15, -1.35), messi=(-1.15, 1.25), ronaldo=(-1.25, -1.05)); TOP_ = {k: O + V(*SPOT[k], H_[k]) for k in SPOT}

# ------------------------------------------------------------------ when
GOAL1 = at('goal'); HOP_ = at('stand'); STK = at('stack') - 3; O380 = at('over'); HAA = at('haaland'); M85 = at('85'); O450 = at('over', 1); MBA = at('mbappé'); BEN = at('big'); DONT = at("don't"); DWN = at('down'); MES = at('messi'); G937 = at('937'); M206 = at('206'); STILL = at('and'); NOTT = at('not'); RON = at('ronaldo'); G992 = at('992'); M218 = at('218'); ONLY = at('he'); EIGHT = at('8'); THOU = at('one', 2); BUT = at('but'); SHK = at('shake') - 8; FALL = at('fall') - 3; LAND = at('down', 1) + 9; WHAT = at('and', 1); UNDER = at('under')
STEP = [STK + 2 + 4 * i for i in range(5)]                                                      # the first balls come in one by one
_kn = [STEP[-1] + 3, O380 - 2, HAA - 5, O450 - 3, MBA - 6, DONT + 2, DWN + 6, MES - 6, STILL + 4, RON - 5, FALL]; _kn = [_kn[0]] + [max(b, a + 6) for a, b in zip(_kn, _kn[1:])]
_nz = Pchip(np.array(_kn, float), np.array([6, 205, 387, 387.5, 459, 459.5, 540, 937, 937.5, 992, 992.], float))
def balls(g):
    """how many balls are under you"""
    if g <= STEP[0]: return 1.
    if g < _kn[0]: return 1 + sum(out(min(1, max(0, g - q) / 4.), 2.) for q in STEP)
    return float(_nz(min(g, FALL)))
FT = float(LAND - FALL)
def height(g):
    """of your feet"""
    if g < FALL: return balls(g) * D
    if g < LAND: u = (g - FALL) / FT; return H_['ronaldo'] * (1 - (.30 * u + .70 * u * u))
    return 0.
def sway(g, z): k = sm(SHK - 4, SHK + 12, g) * (1 - sm(FALL + 2, FALL + 14, g)); return .34 * k * (z / 218.) ** 2 * np.array([math.sin(g * .62), math.sin(g * .47 + 1.3)])


# ------------------------------------------------------------------ the ground from high up
@njit(cache=True, fastmath=True)
def _hgt(x, y):
    """height of what stands there, and what it is: 0 grass, 1 stand, 2 roof, 3 square, 4 street, 5 house, 6 trees, 7 water, 8 park"""
    ax, ay = abs(x + 22.) - 28.5, abs(y) - 20.5; o = max(ax, ay); o = math.hypot(ax, ay) if ax > 0 and ay > 0 else o
    if o < 0: return 0., 0
    if o < 17: return 1.1 + .6 * o, 1
    if o < 35: return 27., 2
    if o < 62:
        i, j = math.floor(x / 7.), math.floor(y / 7.); r = h1_(i, j, 3)
        if r < .22 and math.hypot(x / 7. - i - .5, y / 7. - j - .5) < .36: return 7., 6
        return 0., 3
    w = y - 230 - 46 * math.sin(x / 150.)
    if abs(w) < 32: return 0., 7
    a, b = .94 * x + .34 * y, -.34 * x + .94 * y; i, j = math.floor(a / 54.), math.floor(b / 54.); u, v = a - i * 54., b - j * 54.
    if u < 11 or v < 11: return 0., 4
    if h1_(i, j, 9) < .17:
        p, q = math.floor(a / 8.), math.floor(b / 8.)
        if h1_(p, q, 4) < .5 and math.hypot(a / 8. - p - .5, b / 8. - q - .5) < .42: return 8., 6
        return 0., 8
    p, q = int((u - 11) / 14.4), int((v - 11) / 14.4); e = min((u - 11) % 14.4, (v - 11) % 14.4)
    if e < 1.1: return 0., 3
    return 7. + 23. * h1_(i * 3 + p, j * 3 + q, 11) ** 2, 5


@njit(cache=True, fastmath=True)
def h1_(a, b, c): n = (int(a) * 374761393 + int(b) * 668265263 + int(c) * 2147483647) & 0xffffffff; n = ((n ^ (n >> 13)) * 1274126177) & 0xffffffff; return ((n ^ (n >> 16)) & 0xffffff) / 16777216.


@njit(cache=True, fastmath=True)
def _aerial(eye, R, fo, cx, cy, W, H, sky, PAL, SH_):
    im = np.empty((H, W, 3), np.float32); SH, SW = sky.shape[:2]
    for j in range(H):
        for i in range(W):
            a, b = (i - cx) / fo, (j - cy) / fo; dx = R[2, 0] + a * R[0, 0] + b * R[1, 0]; dy = R[2, 1] + a * R[0, 1] + b * R[1, 1]; dz = R[2, 2] + a * R[0, 2] + b * R[1, 2]; az = math.atan2(dy, dx) - math.pi / 2; el = max(0., math.atan2(dz, math.hypot(dx, dy))); u = int(SW * .62 + az * 900) % (2 * SW); u = u if u < SW else 2 * SW - 1 - u; v = min(SH - 1, max(0, int(SH - 2 - el * 1300)))
            if dz > -.004: im[j, i, 0], im[j, i, 1], im[j, i, 2] = sky[v, u, 0], sky[v, u, 1], sky[v, u, 2]; continue
            z = min(31., eye[2] - .01); L = math.sqrt(dx * dx + dy * dy + dz * dz); t = (z - eye[2]) / dz; st = max(.8, min(4., .0035 * t)); k = 0; h = 0.
            while True:
                x, y = eye[0] + t * dx, eye[1] + t * dy; h, k = _hgt(x, y)
                if h >= z or z <= 0: break
                z = max(0., z - st); t = (z - eye[2]) / dz
            top = h - z < st * 1.2; r = h1_(math.floor(x / 14), math.floor(y / 14), 21)
            if k == 0:
                X = min(-x, 44. + x); ay = abs(y); e = 1e9; q = int(math.floor(x / 4.4)) & 1 if X >= 0 and ay <= 15 else 2
                if X >= -.2 and ay <= 15.2:
                    e = min(abs(ay - 15), abs(X), abs(x + 22), abs(math.hypot(x + 22, y) - 4.5))
                    if ay < 8.9: e = min(e, abs(X - 8.6))
                    if X < 8.6: e = min(e, abs(ay - 8.8))
                    if ay < 5.3: e = min(e, abs(X - 3.1))
                    if X < 3.1: e = min(e, abs(ay - 5.2))
                aa = max(.02, t / fo * 1.3); w = min(1., max(0., (.09 - e) / aa + .5)) * min(1., .22 / aa + .45); c0, c1, c2 = [PAL[q, m] * (1 - w) + PAL[3, m] * w for m in range(3)]
            elif k == 1: r = h1_(math.floor(x / .9), math.floor(y / .9), 5); m = int(r * 4.99); q = .62 if r * 50 % 1 < .3 else .9; c0, c1, c2 = SH_[m, 0] * q, SH_[m, 1] * q, SH_[m, 2] * q
            elif k == 2: q = 1. if (math.floor((x + y) / 5.) % 2) < 1 else .955; c0, c1, c2 = .97 * q, .93 * q, .95 * q
            elif k == 3: c0, c1, c2 = .86, .76, .70
            elif k == 4: c0, c1, c2 = .54, .50, .60
            elif k == 5:
                m = int(r * 4.99); c0, c1, c2 = SH_[5 + m, 0], SH_[5 + m, 1], SH_[5 + m, 2]
                if not top: q = .58 if (z % 3.4) > 1.4 and ((x + y) % 3.) > 1.2 else .74; c0 *= q; c1 *= q * .96; c2 *= q * 1.12
            elif k == 6: q = .9 + .2 * r if top else .62; c0, c1, c2 = .36 * q, .58 * q, .36 * q
            elif k == 7: q = 1 + .05 * math.sin(y * .5 + 3 * math.sin(x * .07)); c0, c1, c2 = .44 * q, .66 * q, .84 * q
            else: c0, c1, c2 = .50, .70, .40
            if k != 2 and k != 5 and k != 6 and z <= 0:                                        # the long shadow of what stands towards the sun
                for s in (5., 11., 19.):
                    hh, kk = _hgt(x - .87 * s, y + .5 * s)
                    if hh > s * 1.05 and kk != 1: c0 *= .66; c1 *= .68; c2 *= .86; break
            f = 1 - math.exp(-(t * L / 950.) ** 1.35); v0 = min(SH - 1, SH - 8); c0 += (sky[v0, u, 0] - c0) * f; c1 += (sky[v0, u, 1] - c1) * f; c2 += (sky[v0, u, 2] - c2) * f; im[j, i, 0], im[j, i, 1], im[j, i, 2] = c0, c1, c2
    return im


from duel import arena as ar
_COL = ar.C_('#fff3e0', '#e9596a', '#6b4fc0', '#f4c04a', '#2f3b78', '#e98a63', '#f0d6b4', '#d8705c', '#b9a4c4', '#f6e7d2')
_ov = comp.over
def _over(base, layer, op=1.0):
    """the same sum, but only where the layer has something"""
    if base.shape[:2] != layer.shape[:2] or layer.shape[0] < 400: return _ov(base, layer, op)
    a = layer[..., 3]; ys, xs = np.flatnonzero(a.any(1)), np.flatnonzero(a.any(0)); o = base.astype(f32)
    if not len(ys): return o
    w = slice(ys[0], ys[-1] + 1), slice(xs[0], xs[-1] + 1); o[w] = _ov(base[w], layer[w], op); return o.astype(f32)
comp.over = _over


class Sky(Arena):
    """the stadium when you are low, the city when you are high"""
    def __init__(s, cam, p, jump, blur):
        z = float(cam.eye[2]); k = sm(11., 24., z); s.high = k
        if k < 1: Arena.__init__(s, cam, p, jump, 2.6)
        else: s.cam, s.f, s.items, s.mask, s.sd = cam, p, [], np.zeros((H, W), np.uint8), np.array([.95, .55])
        if k > 0:
            q = 1.5; w, h = int(W / q), int(H / q); a = _aerial(np.asarray(cam.eye, float), np.ascontiguousarray(np.asarray(cam.R, float)), cam.f / q, cam.cx / q, cam.cy / q, w, h, h2.st.sky('sunset').astype(f32), ar.PAL.astype(f32), _COL.astype(f32)); a = cv2.resize(cv2.GaussianBlur(a, (0, 0), .55 + blur), (W, H), interpolation=cv2.INTER_CUBIC); s.im = a if k >= 1 else (s.im * (1 - k) + a * k).astype(f32)
    def seg(s, a, b, r): a[2] < 6 and Arena.seg(s, a, b, r)
    def focus(s, zf, ap): s.items = [(z_, h1.soft(L, min(30., ap * s.cam.f * abs(1 / max(z_, .3) - 1 / zf)))) for z_, L in s.items if z_ > .25]


# ------------------------------------------------------------------ balls by the hundred
_BS = []
def _sprites():
    if not _BS:
        R = 120; w = 2 * R + 24
        for i in range(7):
            cam = Camera3D((0, -12., 1.6), (0, 0, 0), R * 12.1 / .11, w, w); c = Cel(w, w); r = np.random.default_rng(i + 3); gl_.pp.paint(c, gl_.pp.move(gl_.ball(.11, gl_.pp.rot((0, 1, 0), r.random() * 6) @ gl_.pp.rot(r.random(3) + .1, r.random() * 6)), None, V(0, 0, 0)), cam, sun=(-.35, -.55, .75), lw=5., lit=(1., .98, .95), shade=(.72, .62, .78)); L = c.rgba().astype(f32)
            _BS.append([L] + [cv2.resize(L, (w // k, w // k), interpolation=cv2.INTER_AREA) for k in (2, 4, 8, 16, 32)])
    return _BS
from duel import goal as gl_


def stamp(B, i, x, y, r, a=1.):
    """one ball into a layer"""
    if r < .8 or not (-r - 4 < x < W + r + 4 and -r - 4 < y < H + r + 4): return
    k = int(np.clip(math.log2(120 / max(r, .5)), 0, 5)); S = _sprites()[i % 7][k]; q = S.shape[0]; e = r / (120 / 2 ** k); m = int(q * e / 2 + 3); x0, y0 = int(x) - m, int(y) - m; M = np.float32([[e, 0, x - x0 - (q - 1) / 2 * e], [0, e, y - y0 - (q - 1) / 2 * e]]); P_ = cv2.warpAffine(S, M, (2 * m, 2 * m), flags=cv2.INTER_LINEAR); u0, v0, u1, v1 = max(0, x0), max(0, y0), min(W, x0 + 2 * m), min(H, y0 + 2 * m)
    if u1 > u0 and v1 > v0: p = P_[v0 - y0:v1 - y0, u0 - x0:u1 - x0] * a; d = B[v0:v1, u0:u1]; d *= 1 - p[..., 3:]; d += p


def column(s, x, y, top, bot, v, seed, g=0, dz=0.):
    """a pile of footballs from bot to top; v = metres a picture at which it rushes past the lens"""
    cam = s.cam; n = int(round((top - bot) / D))
    if n < 1: return
    lo, hi = cam.eye[2] - 400, cam.eye[2] + 60; k = np.arange(n); z = top - D / 2 - k * D; w = np.array([sway(g, q) for q in z[::40]]) if g >= SHK - 4 and g < FALL + 14 else None; X = np.full(n, float(x)); Y = np.full(n, float(y))
    if w is not None: j = np.arange(len(w)) * 40; X += np.interp(k, j, w[:, 0]); Y += np.interp(k, j, w[:, 1])
    P_ = np.c_[X, Y, z]; q, d = cam.project(P_); r = .11 * cam.f / np.maximum(d, .05); ok = (d > .30) & (q[:, 1] > -r - 200) & (q[:, 1] < H + r + 200) & (q[:, 0] > -r - 60) & (q[:, 0] < W + r + 60)
    if not ok.any(): return
    q2, _ = cam.project(P_ + [0, 0, max(.001, abs(v) * .5)]); mv = np.hypot(*(q2 - q).T) / np.maximum(r, .5); fast = np.clip((mv - .30) / .9, 0, 1) if abs(v) > .004 else np.zeros(n); B = np.zeros((H, W, 4), f32); I = np.nonzero(ok)[0]; near_ = float(d[I].min())
    st = [i for i in I if fast[i] > .02 or r[i] < 1.6]
    if len(st) > 1:                                                                            # smeared or far away: a shaded stripe
        st = np.array(st); runs = np.split(st, np.nonzero(np.diff(st) > 1)[0] + 1); c = Cel(W, H, ss=1)
        for u in runs:
            if len(u) < 2: continue
            u = u[::max(1, len(u) // 120)]; a, b = q[u], r[u][:, None]; t = np.gradient(a, axis=0); t = t / (np.linalg.norm(t, axis=1, keepdims=True) + 1e-6); m = np.c_[-t[:, 1], t[:, 0]]; m = m * np.sign(m[:, :1] + 1e-6); E = lambda f0, f1: np.vstack([a + m * b * f0, (a + m * b * f1)[::-1]]); c.fill(E(-1.05, 1.05), '#4b3d55', .85); c.fill(E(-.90, .90), '#f6f0ea'); c.fill(E(.30, .90), '#c3b2cc'); c.fill(E(-.35, -.22), '#a79bb0', .55); c.fill(E(.02, .20), '#8d8098', .5)
        L = c.layer(); mk = np.zeros(H, f32); F = np.where(r < 1.6, 1., fast); o = np.argsort(q[I, 1]); mk = np.interp(np.arange(H), q[I, 1][o], F[I][o]).astype(f32); B = L * mk[:, None, None]; B = B.astype(f32)
    for i in I[np.argsort(-d[I])]:
        if fast[i] < .98 and r[i] >= 1.2: stamp(B, seed + int(i) * 5, q[i, 0], q[i, 1], float(r[i]) * 1.02, 1 - float(fast[i]))
    zz = float(np.clip(cam.cam(V(x, y, np.clip(cam.eye[2] - .6, bot, top)))[2], near_, 400)); s.items.append((zz + .06 - dz, B)); return


def few(s, L, dz=0.):
    """single balls: (point, number, size)"""
    cam = s.cam; B = np.zeros((H, W, 4), f32); D_ = [(float(cam.cam(p)[2]), p, i) for p, i in L]; D_ = [q for q in D_ if q[0] > .32]
    if not D_: return
    for d, p, i in sorted(D_, key=lambda q: -q[0]): o = px(cam, p); stamp(B, i, o[0], o[1], .11 * cam.f / d * 1.02); p[2] < 5 and s.seg(p - V(.05, 0, 0), p + V(.05, 0, 0), .2)
    s.items.append((min(q[0] for q in D_) - dz, B))


# ------------------------------------------------------------------ clouds
_CL = {}
def _cloud(k):
    if k not in _CL:
        r = np.random.default_rng(40 + k); w, h = 900, 520; c = Cel(w, h); a = np.linspace(0, 2 * PI, 60); L = [(x, 372 - 170 * math.exp(-((x - 450 + 60 * (k - 1.5)) / 190.) ** 2) * r.uniform(.65, 1.1), r.uniform(66, 118) * (1 - .35 * abs(x - 450) / 330)) for x in np.linspace(150, 750, 10)]
        def q(col, dx, dy, e):
            for x, y, b in L: c.fill(np.c_[x + dx + (b + e) * np.cos(a), np.minimum(y + dy + (b + e) * .88 * np.sin(a), 440 + dy * .6)], col)
            c.fill(np.c_[450 + dx + (395 + e) * np.cos(a), 404 + dy * .7 + (36 + e * .3) * np.sin(a)], col)
        q('#d3b0d2', 0, 0, 0); q('#ffe9dc', -10, -18, -8); q('#fffdf8', -22, -44, -30); _CL[k] = cv2.GaussianBlur(c.rgba().astype(f32), (0, 0), 5)
    return _CL[k]
_r = np.random.default_rng(6); CL = [(O + V(R * math.cos(a), R * math.sin(a), z), w, int(k)) for R, a, z, w, k in [(_r.uniform(16, 60), _r.uniform(0, 2 * PI), _r.uniform(122, 196), _r.uniform(13, 26), _r.integers(4)) for _ in range(34)] + [(_r.uniform(70, 260), _r.uniform(0, 2 * PI), _r.uniform(110, 215), _r.uniform(40, 80), _r.integers(4)) for _ in range(40)]]
def clouds(s):
    cam = s.cam
    if cam.eye[2] < 60: return
    for p, w, k in CL:
        d = float(cam.cam(p)[2])
        if d < 5: continue
        o = px(cam, p); m = w * cam.f / d; 
        if not (-m < o[0] < W + m and -m < o[1] < H + m): continue
        a = min(1., (d - 5) / 9.) * .94 * sm(60, 90, cam.eye[2]); e = m / 900.; S = _cloud(k); M = np.float32([[e, 0, o[0] - 450 * e], [0, e, o[1] - 330 * e]]); L = cv2.warpAffine(S, M, (W, H), flags=cv2.INTER_AREA if e < .6 else cv2.INTER_LINEAR) * a; s.items.append((d, L))


# ------------------------------------------------------------------ the clock tower, 96 m
BX = O + V(-43., .8, 0)
def _ben():
    M = []; S_, S2, DK, RF, GD = '#ecc98c', '#d3a765', '#8a6238', '#566b86', '#f2b632'
    def box(a0, a1, z0, z1, col, nz=1, cap=None):
        for i in range(4):
            c, s_ = [(1, 0), (0, 1), (-1, 0), (0, -1)][i]; u = lambda a, t: V(c * a - s_ * t * a, s_ * a + c * t * a, 0); pa._grid(M, u(a0, -1) + [0, 0, z0], u(a0, 1) + [0, 0, z0], u(a1, 1) + [0, 0, z1], u(a1, -1) + [0, 0, z1], col, 1, nz)
        if cap: M.append((np.array([V(x * a1, y * a1, z1) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]), cap, cap))
    box(6, 6, 20, 60, S_, 5)
    for i in range(4):                                                                         # the tall windows
        c, s_ = [(1, 0), (0, 1), (-1, 0), (0, -1)][i]
        for t in np.linspace(-.72, .72, 5):
            for z0 in (24, 36, 48): u = lambda q, z: V(c * 6.05 - s_ * q * 6, s_ * 6.05 + c * q * 6, z); M.append((np.array([u(t - .085, z0), u(t + .085, z0), u(t + .085, z0 + 9), u(t, z0 + 10.2), u(t - .085, z0 + 9)]), S2, S2))
    box(6.5, 6.5, 60, 61.4, S2, 1, S2); box(6.3, 6.3, 61.4, 73, S_, 1, S_)
    for i in range(4):
        c, s_ = [(1, 0), (0, 1), (-1, 0), (0, -1)][i]; A = np.linspace(0, 2 * PI, 33)[:-1]; f = lambda r, e: np.array([V(c * (6.3 + e) - s_ * r * math.cos(a), s_ * (6.3 + e) + c * r * math.cos(a), 67.2 + r * math.sin(a)) for a in A]); M += [(f(4.9, .05), GD, GD), (f(4.3, .10), '#fffaf0', '#fffaf0')]
        for a, l, w in ((1.1, 3.6, .22), (2.5, 2.5, .32)): dv = np.array([math.cos(a), math.sin(a)]); nv = np.array([-dv[1], dv[0]]) * w; M.append((np.array([V(c * 6.45 - s_ * q[0], s_ * 6.45 + c * q[0], 67.2 + q[1]) for q in (-dv * .6 + nv, -dv * .6 - nv, dv * l - nv * .4, dv * l + nv * .4)]), '#2a2340', '#2a2340'))
    box(6.7, 6.7, 73, 74.3, S2, 1, S2); box(5.6, 5.6, 74.3, 78, S_, 1, S_); box(6.0, 3.0, 78, 84, RF, 1, RF); box(2.7, 2.7, 84, 86.6, GD, 1, GD); box(3.0, .16, 86.6, 96, RF, 2, GD)
    for x in (-1, 1):
        for y in (-1, 1): M += [(np.array([V(x * 6.1 + a * .7, y * 6.1 + b * .7, 78), V(x * 6.1 + c * .7, y * 6.1 + d * .7, 78), V(x * 6.1, y * 6.1, 82.5)]), GD, GD) for a, b, c, d in ((-1, -1, 1, -1), (1, -1, 1, 1), (1, 1, -1, 1), (-1, 1, -1, -1))]
    return M
_BN = []
def ben(s, g):
    k = sm(HAA + 4, MBA - 12, g)
    if k <= 0 or g >= LAND - 8: return
    if not _BN: _BN.append(_ben())
    o = BX + V(0, 0, -96 * (1 - k)); d = float(s.cam.cam(o + [0, 0, min(90, s.cam.eye[2])])[2])
    if d < 3: return
    c = Cel(W, H); pa._ink(c, _BN[0], o, s.cam, float(np.clip(s.cam.f / max(d, 1) * .05, 1., 4)), lit=(1., .97, .92), shade=(.74, .62, .80)); s.items.append((d, c.layer()))


# ------------------------------------------------------------------ who
FM = {}
def fig(n):
    if n not in FM: FM[n] = person() if n == 'you' else who(n)
    return FM[n]
def breathe(p, g, a=1.): b = math.sin(g * .16) * a; return P(p, cst=(p['cst'][0] - 1.6 * b, p['cst'][1], p['cst'][2]), hed=(p['hed'][0] + 1.2 * b, *p['hed'][1:]))
SIUP = P(SIU, hL=(.50, -.24, -.76), hR=(.50, -.24, -.76), fL=(.20, .02, .043), fR=(.20, -.02, .043))
STAR = dict(haaland=P(LOTUS, root=(0, 0, -.452)), mbappe=P(PROUD, fL=(.055, .02, .043), fR=(.055, -.02, .043)), messi=P(SKYPT, fL=(.045, .03, .043), fR=(.045, -.03, .043)), ronaldo=P(SIUP, fL=(.060, .02, .043), fR=(.060, -.02, .043)))
SEEN = dict(haaland=(HAA - 30, DONT), mbappe=(MBA - 40, MES), messi=(MES - 40, RON), ronaldo=(RON - 90, LAND))
def star_face(n, g):
    if n == 'haaland': return feel(g, (0, 'proud'), (M85 + 4, 'calm'), (M85 + 12, 'confident'))
    if n == 'mbappe': return feel(g, (0, 'confident'), (MBA + 8, 'grin'), (BEN + 4, 'smug'))
    if n == 'messi': return feel(g, (0, 'proud'), (MES + 10, 'happy'), (M206, 'smile'))
    return feel(g, (0, 'grin'), (G992, 'laugh'), (ONLY + 2, 'cocky'), (BUT + 4, 'surprised'), (FALL + 1, 'shocked'))


BAL = P(POSES['contra'], root=(0, 0, -.045), pel=(6, 0, 0), wst=(2, 0, 0), cst=(0, 0, 0), nck=(-2, 0, 0), hed=(-4, 0, 0), hL=(.86, .10, .10), hR=(.86, .10, .10), eL=(.3, -.6, -.6), eR=(.3, -.6, -.6), gL='splay', gR='splay', fL=(.030, .010, .043), fR=(.030, -.010, .043), tL=(14, 0, 0), tR=(14, 0, 0), kL=(.35, 1, 0), kR=(.35, 1, 0))
LOW = P(BAL, root=(0, 0, -.13), pel=(20, 0, 0), wst=(8, 0, 0), cst=(6, 0, 0), nck=(-12, 0, 0), hed=(-14, 0, 0), hL=(.80, .30, -.18), hR=(.80, .30, -.18), kL=(.6, 1, 0), kR=(.6, 1, 0))
STD = P(POSES['contra'], fL=(.050, .0, .043), fR=(.050, .0, .043), hed=(10, 0, 0), nck=(6, 0, 0))
DROP = P(lead='root', root=(0, 0, 0), pel=(-64, 0, 0), wst=(8, 0, 0), cst=(6, 0, 0), nck=(8, 0, 0), hed=(6, 0, 0), hL=(.62, .66, .34), hR=(.62, .66, .34), eL=(1, 0, -.3), eR=(1, 0, -.3), gL='splay', gR='splay', fL=(.22, .46, .62), fR=(.16, .52, .44), kL=(.4, .3, 1), kR=(.4, .3, 1), tL=(10, -10, 0), tR=(10, -10, 0))
RISE = [(0, SAT, 'io'), (9, P(SAT, root=(0, .02, -.30), pel=(26, 0, 0), wst=(18, 0, 0), cst=(12, 0, 0), nck=(0, 0, 0), hed=(-4, 0, 0), hL=(.46, .24, -.84), hR=(.46, .24, -.84), gL='flat', gR='flat', fL=(.16, .20, .043), fR=(.16, .12, .043), tL=(0, 0, 0), tR=(0, 0, 0)), 'io'), (18, STD, 'hold')]
BACK = -.34; UPP = min(LAND + 16, N - 24)
def wob(g, k=1.): return P(BAL, root=(.012 * k * math.sin(g * .23), 0, -.045 - .012 * k * abs(math.sin(g * .19))), pel=(6 + 3 * k * math.sin(g * .21), 4 * k * math.sin(g * .23), 0), cst=(-2 * k * math.sin(g * .21), -7 * k * math.sin(g * .23), 0), hL=(.86, .10 + .10 * k * math.sin(g * .31), .10 + .26 * k * math.sin(g * .23)), hR=(.86, .10 - .10 * k * math.sin(g * .31), .10 - .26 * k * math.sin(g * .23)))
def you(g):
    """pose, x, y, z, heading"""
    z = height(g); x = 0.
    if g < HOP_: p = P(STD, hed=(16 + 2 * math.sin(g * .3), 0, 6 * math.sin(g * .11))); return p, O[0] + BACK, 0., 0., E_
    if g < HOP_ + 12:                                                                          # up onto the ball
        u = (g - HOP_) / 12.; e = ease(np.clip((u - .25) / .6, 0, 1)); p = seq(g - HOP_, [(0, STD, 'io'), (4, P(LOW, hL=(.5, -.4, -.5), hR=(.5, -.4, -.5)), 'io'), (8, P(BAL, root=(0, 0, 0), fL=(.03, .05, .12), fR=(.03, .05, .12), hL=(.7, .3, .5), hR=(.7, .3, .5)), 'io'), (12, LOW, 'io')]); return p, O[0] + BACK * (1 - e), 0., D * e + .30 * math.sin(PI * e), E_
    if g < FALL:
        v = height(g + 1) - height(g - 1); low = sm(.05, 1.2, v); p = mix_pose(wob(g, 1 + .5 * sm(SHK, SHK + 8, g)), P(LOW, hed=(-14 + 6 * math.sin(g * .5), 0, 14 * math.sin(g * .17))), low); w = sway(g, z)
        turn = {1: (HAA - 2, O450, 42), 2: (MBA - 2, BEN + 2, -42), 3: (MES - 2, STILL, 34), 4: (RON - 2, SHK, -32)}; yw = sum(a * sm(t0, t0 + 7, g) * (1 - sm(t1 - 6, t1, g)) for t0, t1, a in turn.values()); dn = sm(DONT + 1, DONT + 8, g) * (1 - sm(MES - 14, MES - 6, g)); up = sm(STILL + 2, STILL + 9, g) * (1 - sm(RON - 8, RON - 2, g))
        p = P(p, hed=(p['hed'][0] + 34 * dn - 26 * up, p['hed'][1], p['hed'][2] + yw * .62), nck=(p['nck'][0] + 14 * dn - 12 * up, p['nck'][1], p['nck'][2] + yw * .30)); return p, O[0] + w[0], w[1], z, E_
    if g < LAND:
        k = g - FALL; w = sway(FALL, H_['ronaldo']); q = P(DROP, pel=(-64 + 5 * math.sin(g * .5), 8 * math.sin(g * .37), 0), hL=(.62, .66 + .2 * math.sin(g * .9), .34), hR=(.62, .66 - .2 * math.sin(g * .9), .34), fL=(.22, .46 + .09 * math.sin(g * .8), .62), fR=(.16, .52 - .09 * math.sin(g * .8), .44)); return mix_pose(wob(FALL, 1.5), q, ease(min(1, k / 7.))), O[0] + w[0] + .55 * ease(min(1, k / 10.)) * (1 - .0), w[1], z, E_
    k = g - LAND
    if g < UPP: b = math.exp(-k * .3) * math.cos(k * .9); return P(SAT, hed=(8 * b, 9 * math.sin(k * .45), 0)), O[0] + BACK - .05, 0., 0., E_
    return seq(g - UPP, RISE), O[0] + BACK, 0., 0., E_


def you_face(g):
    return feel(g, (0, 'confused'), (HOP_ + 3, 'determined'), (HOP_ + 14, 'proud'), (STK + 4, 'surprised'), (STEP[3], 'shocked'), (HAA - 2, 'surprised'), (M85 + 3, 'nervous'), (O450 + 2, 'straining'), (MBA, 'nervous'), (BEN, 'excited'), (DONT + 7, 'scared'), (MES - 2, 'surprised'), (M206, 'relieved'), (NOTT, 'confused'), (RON - 2, 'surprised'), (G992 + 6, 'excited'), (SHK - 3, 'nervous'), (SHK + 6, 'panic'), (LAND, 'dizzy' if 'dizzy' in EM_ else 'hurt'), (UPP + 8, 'confused'))
from duel.faces import EMOTIONS as EM_

# ------------------------------------------------------------------ the camera: one take.  Compass 0 = in front of you
YP = lambda g: V(O[0], 0, height(g)); GP = lambda g: V(O[0], 0, 0); RP = lambda g: TOP_['ronaldo']
K = [(0., 'G', (.0, .0, .20), 14, 4, 1.45, 1620, .00, 'G', .006),                               # the ball, your shoes behind it
     (t_(GOAL1), 'G', (.0, .0, .22), 8, 3, 1.40, 1620, .00, 'G', .006),
     (t_(HOP_) + .10, 'G', (-.1, .0, .62), 6, 1, 2.6, 1600, .00, 'G', .004),
     (t_(HOP_) + .65, 'Y', (.0, .0, .80), 2, -2, 3.3, 1600, .00, 'Y', .003),                     # you on the ball
     (t_(STK) + .10, 'Y', (.0, .0, .66), 14, 0, 3.6, 1600, .00, 'Y', .003),
     (t_(STEP[-1]) + .1, 'Y', (.0, .0, .55), 30, 8, 4.4, 1560, .00, 'Y', .002),                  # up it goes
     (t_(O380) + .2, 'Y', (.0, .0, .60), 44, 27, 4.9, 1400, .05, 'Y', .002),
     (t_(HAA) - .05, 'Y', (.0, .58, .62), 16, 15, 5.3, 1620, .00, 'Y', .002),                    # Haaland
     (t_(O450) - .15, 'Y', (.0, .60, .60), 4, 13, 4.9, 1640, .00, 'Y', .002),
     (t_(MBA) - .05, 'Y', (.0, -.84, .78), -16, 14, 5.5, 1620, .00, 'Y', .002),                  # Mbappé
     (t_(BEN) - .15, 'Y', (.0, -.55, .62), -6, 17, 6.0, 1560, .00, 'Y', .001),                   # the clock tower behind him
     (t_(DONT) - .05, 'Y', (.0, -.50, .62), 2, 18, 5.9, 1560, .00, 'Y', .001),
     (t_(DWN) + .22, 'Y', (.10, .0, .80), 24, 66, 3.9, 1060, .06, 'Y', .001),                    # down
     (t_(MES) - .55, 'Y', (.0, .10, .80), 36, 40, 4.6, 1250, .03, 'Y', .001),
     (t_(MES) + .05, 'Y', (-.4, .50, .84), 18, 8, 5.6, 1620, .00, 'Y', .002),                    # Messi
     (t_(M206) + .1, 'Y', (-.4, .52, .86), 6, 6, 5.1, 1640, .00, 'Y', .002),
     (t_(STILL) + .1, 'Y', (-.3, .30, 1.1), -4, 1, 4.9, 1560, .00, 'Y', .002),
     (t_(NOTT) + .35, 'Y', (-.5, -.55, 4.6), -12, -27, 7.0, 1180, -.03, 'Y', .001),              # who stands up there?
     (t_(RON) + .0, 'Y', (-.5, -.66, .84), -16, 2, 5.6, 1620, .00, 'Y', .002),                   # Ronaldo
     (t_(M218) + .1, 'Y', (-.8, -.72, .90), -6, 0, 5.0, 1660, .00, 'R', .002),
     (t_(EIGHT) + .35, 'Y', (-.8, -.66, 1.50), -2, -3, 6.9, 1560, .00, 'R', .001),               # eight more above him
     (t_(BUT) - .1, 'Y', (-.7, -.60, 1.45), 4, -2, 6.6, 1560, .00, 'R', .001),
     (t_(SHK) + .25, 'Y', (-.2, -.30, .90), 12, 12, 5.0, 1500, .05, 'Y', .001),
     (t_(FALL) + .05, 'Y', (.1, .0, .80), 18, 34, 4.0, 1300, .03, 'Y', .001),
     (t_(FALL) + .55, 'Y', (.5, .0, .30), 26, 62, 3.5, 1050, -.08, 'Y', .001),                   # down you go
     (t_(LAND) - .12, 'Y', (.4, .0, .30), 40, 52, 4.2, 1150, .05, 'Y', .001),
     (t_(LAND) + .22, 'G', (-.1, .0, .46), 30, 11, 3.3, 1560, .00, 'G', .003),
     (max(t_(UNDER), t_(LAND) + .5), 'G', (-.05, .0, .40), 20, 6, 2.6, 1600, .00, 'G', .004),
     (N / 24., 'G', (.0, .0, .20), 14, 4, 1.45, 1620, .00, 'G', .006)]
TR = Track(K, dict(Y=YP, G=GP), dict(R=RP), seed=4); F_.takes((-999, TR, 0)); look = F_.look


# ------------------------------------------------------------------ signs
def ruler(im, g):
    """how high you are"""
    a = sm(STEP[0], STEP[0] + 8, g) * (1 - sm(LAND + 2, LAND + 10, g))
    if a <= .01: return im
    z = height(g); c = Cel(W, H); x0, x1, ym, S = 22., 92., 1010., 30.; y0, y1 = 620., 1230.; c.fill(np.array([(x0 - 6, y0 - 6), (x1 + 6, y0 - 6), (x1 + 6, y1 + 6), (x0 - 6, y1 + 6)]), INK_, .90); c.fill(np.array([(x0, y0), (x1, y0), (x1, y1), (x0, y1)]), '#22305e', .92); v = abs(height(g + .5) - height(g - .5)); T = []
    for m in range(int(z - 16), int(z + 17)):
        y = ym - (m - z) * S
        if y0 + 4 < y < y1 - 4 and m >= 0: big = m % 5 == 0; c.fill(np.array([(x1 - (52 if big else 26), y - (3 if big else 2)), (x1, y - (3 if big else 2)), (x1, y + (3 if big else 2)), (x1 - (52 if big else 26), y + (3 if big else 2))]), '#ffffff', (.95 if big else .6) * max(.25, 1 - v * .5))
    w = 176.; c.fill(np.array([(x0 - 14, ym - 46), (x0 + w, ym - 46), (x0 + w + 34, ym), (x0 + w, ym + 46), (x0 - 14, ym + 46)]), INK_); c.fill(np.array([(x0 - 5, ym - 37), (x0 + w - 4, ym - 37), (x0 + w + 22, ym), (x0 + w - 4, ym + 37), (x0 - 5, ym + 37)]), YEL); im = comp.over(im, c.layer() * a); return word(im, f'{z:.0f} m', x0 + w / 2 - 2, ym + 2, 64, '#ffffff', INK_, 7, a=a)


def tag(im, g, t0, t1, name, n, col=YEL, x=W / 2 + 60):
    """a name and his goals"""
    t = g - t0
    if t < 0 or g >= t1: return im
    return pop(im, n, x, 235, 142, t, col, -3, fade=t1 - 6 - t0)


def dashed(s, p, t):
    """eight empty places for eight balls"""
    cam = s.cam; c = Cel(W, H); z0 = TOP_['ronaldo'] + [0, 0, 2.02]
    for i in range(8):
        k = out(min(1., max(0., (t - i * 1.6) / 4.)), 2.)
        if k <= 0: continue
        q = z0 + V(0, 0, D * (i + .5)); o = px(cam, q); r = .108 * float(cam.scale(q)) * k; a = np.linspace(0, 2 * PI, 41); c.fill(np.c_[o[0] + r * np.cos(a), o[1] + r * np.sin(a)], YEL, .30)
        for j in range(0, 40, 5): u = a[j:j + 4] + p * .04; L = np.c_[o[0] + r * np.cos(u), o[1] + r * np.sin(u)]; c.line(L, 11, INK_, taper=(0, 0), press=0); c.line(L, 6, '#ffffff', taper=(0, 0), press=0)
    s.items.append((float(cam.cam(z0)[2]) - .2, c.layer()))


def rush(im, g, v):
    """lines of speed at the edge of the picture"""
    a = min(1., abs(v) / 2.2)
    if a < .12: return im
    r = np.random.default_rng(int(g)); c = Cel(W, H)
    for i in range(26): x = r.choice([-1, 1]) * r.uniform(330, 560) + W / 2; y = r.uniform(-200, H); l = r.uniform(260, 700); c.line(np.array([(x, y), (x + (x - W / 2) * .10, y + l)]), r.uniform(3, 9), '#ffffff', taper=(.5, .5), press=0, alpha=.50 * a)
    return comp.over(im, c.layer())


def smoke(im, t):
    """the cloud when you hit the ground: it fills the picture and clears"""
    if not 0 <= t < 26: return im
    r = np.random.default_rng(9); a = np.linspace(0, 2 * PI, 40); k = out(min(1., (t + 1) / 5.), 2.); al = 1 - sm(6, 24, t); c = Cel(W, H); P_ = [(i * 2.4, r.random(), r.random()) for i in range(34)]
    for col, e, o in (('#cdb5a0', 22, 14), ('#ecdcc4', 0, 0), ('#fff6e8', -40, -30)):           # rim, body and light side of all puffs together: one cloud
        for b, q0, q1 in P_: R = (90 + 620 * q0) * k * (1 + t * .025); rad = max(4, (150 + 130 * q1) * k * (1 - .012 * t) + e); c.fill(np.c_[W / 2 + R * math.cos(b) + o + rad * np.cos(a), 1130 + R * .95 * math.sin(b) + o - t * 9 + rad * np.sin(a)], col)
    return comp.over(im, h1.soft(c.layer(), 2. + t * .5) * al)


# ------------------------------------------------------------------ one picture
def picture(f):
    i, g = F_.where(f); p = int(math.floor(g / 2.) * 2); cam, zf, ap = look(f); NIGHT[0] = False; z = height(g); v = height(g + .5) - height(g - .5) if not FALL - 1 < g < FALL else 0.; s = Sky(cam, p, .25 + .6 * hit_(g, STK, 1., .01), .7 if g < DONT or g > MES else .35); low = z < 3 or g >= LAND - 1
    w = you(g if abs(v) > .1 or g < STK else p); w = (w[0], *you(g)[1:]); off = V(w[1] - O[0], w[2], 0)
    # the piles
    if g < LAND - 2 and g >= STEP[1]:
        for j, n in enumerate(SPOT):
            top = min(H_[n], 1.2 + 2.3 * max(0, g - STEP[1])) if g < O380 else H_[n]; q = TOP_[n]; column(s, q[0], q[1], top, 0, v, j * 3, g)
            if top > cam.eye[2] - 30 and top == H_[n] and cam.eye[2] > top - 22 and float(cam.cam(q + [0, 0, 1])[2]) > .8 and abs(px(cam, q + [0, 0, 1])[0] - W / 2) < 900: o = sway(p, H_[n]); s.fighter(fig(n), breathe(STAR[n], p + j * 9), q[0] + o[0], q[1] + o[1], H_[n], E_ + dict(haaland=-.30, mbappe=.34, messi=-.22, ronaldo=.20)[n] * (0 if g > ONLY and n == 'ronaldo' else 1), **star_face(n, p))
    if g < FALL:
        nb = balls(g)
        if g < STEP[0]: few(s, [(O + V(0, 0, .11), 0)], .0 if g >= HOP_ + 6 else .3)
        else: column(s, O[0], 0, z, max(0, z - int(nb + .01) * D) if nb < 8 else 0, 0., 0, g)
        L = []                                                                                 # the balls that roll in
        for j, q in enumerate(STEP):
            u = (g - q + 9) / 9.
            if 0 <= u < 1: a = j * 2.4 + .7; L.append((O + V(math.cos(a), math.sin(a), 0) * 3.4 * (1 - u) ** 1.2 + V(0, 0, .11 + .25 * abs(math.sin(u * 7)) * (1 - u)), int(g * 1.3) + j))
        if STEP[-1] - 8 < g < O380 - 6:
            for j in range(34): u = ((g * .085 + j * .381) % 1.); a = j * 2.399; L.append((O + V(math.cos(a), math.sin(a), 0) * 6. * (1 - u) + V(0, 0, .11 + .5 * abs(math.sin(u * 9 + j)) * (1 - u)), int(g) + j))
        L and few(s, L)
    elif g < LAND - 1:                                                                          # the pile comes down with you
        r = np.random.default_rng(3); k = g - FALL; L = []
        for j in range(70): a, b, c_ = r.uniform(0, 6.28), r.uniform(.5, 2.6), r.uniform(-9, 2.5); e = ease(min(1, k / 16.)); L.append((V(O[0] + .2 + math.cos(a) * b * e, math.sin(a) * b * e, max(.11, z + c_ * (.35 + .65 * e) + .4 * math.sin(k * .2 + j))), j + int(k / 2)))
        few(s, L, -.1)
    else:
        r = np.random.default_rng(8); k = g - LAND; few(s, [(O + V(0, 0, .11), 0)], .3); L = []
        for j in range(9): a = r.uniform(0, 6.28); q = 1.2 + k * r.uniform(.10, .26); L.append((O + V(math.cos(a) * q, math.sin(a) * q, .11 + 1.1 * abs(math.sin(k * .22 + j)) * math.exp(-k * .09)), j + int(k / 2)))
        few(s, [e for e in L if e[0][0] < O[0] - .5])
    if g < UPP + 20 and g >= LAND: dust(s, O[0], 0, (g - LAND) / 24., 60, 4, 0, 1.6)
    s.fighter(fig('you'), w[0], *w[1:], **you_face(p))
    if 0 <= g - STEP[0] < 90 and z < 4: dust(s, O[0], 0, ((g - STEP[0]) % 12) / 24., 14, int(g // 12), 0, .7)
    ben(s, g); clouds(s); t = g - EIGHT
    if t >= 0 and g < SHK + 6: dashed(s, p, t)
    s.focus(zf, ap); im = s.render(); zz = float(cam.eye[2])
    k = math.exp(-((zz - 150) / 9.) ** 2) * .8 * (MES - 40 < g < MES or g > FALL); im = im * (1 - k) + rgb('#fff3ea') * k                 # through the clouds
    im = rush(im, g, v)
    if 0 <= g - HOP_ - 10 < 8: im = comp.over(im, burst(im * 0, 0, 0)) if 0 else im
    # signs
    o = px(cam, O + V(0, 0, .16))
    if 3 <= g < HOP_ - 1: im = arrow(im, np.array([320., 560.]), o + [-92, -60], g - 3, None, RED, -.22)
    if 2 <= g < GOAL1 - 2: im = pop(im, '1 BALL', W / 2, 270, 170, g - 2, '#ffffff', -3, fade=GOAL1 - 8)
    if GOAL1 - 2 <= g < HOP_ + 4: im = pop(im, '= 1 GOAL', W / 2, 270, 170, g - GOAL1 + 2, YEL, -3, fade=HOP_ - 2 - GOAL1)
    im = ruler(im, g); R_ = lambda n, h: px(cam, TOP_[n] + [0, 0, h])
    for n, t0, t1, lab, d, h in (('haaland', HAA, O450 - 2, 'HAALAND', 1, 1.02), ('mbappe', MBA, BEN - 3, 'MBAPPÉ', -1, 1.84), ('messi', MES, STILL, 'MESSI', 1, 2.02), ('ronaldo', RON, ONLY, 'RONALDO', -1, 1.95)):
        if t0 <= g < t1: o = R_(n, h); im = arrow(im, np.array([o[0] + 70 * d, max(470., o[1] - 210)]), o + [0, -18], g - t0, lab, RED, .18 * d, 100, dy=-50)
    im = tag(im, g, O380, O450 - 2, 0, '380+ GOALS'); im = tag(im, g, O450, BEN - 2, 0, '450+ GOALS'); im = tag(im, g, G937, STILL, 0, '937 GOALS'); im = tag(im, g, G992, ONLY, 0, '992 GOALS')
    t = g - BEN
    if t >= 0 and g < DONT + 2: o = px(cam, BX + V(0, 0, 93)); im = arrow(im, np.array([800., 330.]), o + [0, -20], t, 'BIG BEN', BLUE, .16, 120, dy=-58); im = pop(im, '96 m', 800, 420, 92, t - 3, '#ffffff', 0) if t > 3 and 0 else im
    t = g - DONT - 2
    if t >= 0 and g < DWN + 16: im = pop(im, "DON'T LOOK DOWN", W / 2, 270, 104, t, RED, -3, fade=DWN + 10 - DONT)
    if NOTT <= g < RON - 3: o = R_('ronaldo', 1.0); im = arrow(im, np.array([820., 520.]), o + [70, 10], g - NOTT, '?', RED, .2, 190, dy=-70)
    t = g - EIGHT
    if t >= 0 and g < BUT: im = pop(im, '+ 8', W / 2 + 240, 560, 200, t, YEL, -4)
    t = g - THOU
    if t >= 0 and g < BUT: im = pop(im, '= 1000', W / 2 + 60, 240, 190, t, '#ffffff', -4)
    im = smoke(im, g - LAND + 1)
    im = shot_move(im, f, .5 + 9 * sm(SHK - 4, SHK + 8, g) * (1 - sm(FALL, FALL + 8, g)) + 1.6 * min(1, abs(v)) + hit_(g, LAND, 26, .12), 1.03, seed=6); return F_.smear(captions(im, f), f, cam)


if __name__ == '__main__':
    from duel import oneball as me
    me.F_.run(me.picture, [(k, getattr(me, k)) for k in 'GOAL1 HOP_ STK O380 HAA M85 O450 MBA BEN DONT DWN MES G937 M206 STILL NOTT RON G992 M218 ONLY EIGHT THOU BUT SHK FALL LAND UNDER UPP N'.split()])
