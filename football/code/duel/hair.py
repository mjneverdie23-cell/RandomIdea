"""Hair built from recipes: a shell round the skull, and locks laid over it that fall, flick out or stand up; seen from any side.
Units are head units: x to the viewer's right, y up from the eyes (chin -1, skull 1), z towards the face; t is the angle round the head from the face.
  HAIR3[name] = dict(...) and the figure called `name` wears it.  See duel.munchen for recipes."""
import math, functools
import numpy as np, cv2
from scipy.interpolate import PchipInterpolator, CubicSpline
from jj import kit, fig_head as fh
from jj.fig_body import unit
from jj.paint import rgb
from jj.ink import Cel, spl
PI = math.pi; HAIR3 = {}; N = 20; U = np.linspace(0, 1, N)
C0 = np.array([0, .10, -.05])


class Skull:
    """the surface the hair lies on: radii to the side, front and back by height"""
    def __init__(s, Y0=.30, TOP=1.32, AX=.96, FR=.96, BK=1.06, e=2.15, tuck=.16, low=-1.6, table=None, p=2.15):
        if table: y, a, f, b = np.array(sorted(table), float).T; s.A, s.F, s.B = (PchipInterpolator(y, r) for r in (a, f, b)); s.top, s.low = y[-1], y[0]
        else:
            def g(y): v = np.clip((y - Y0) / (TOP - Y0), 0, 1); return (1 - v ** e) ** .5 * (1 - tuck * np.clip(Y0 + .15 - y, 0, 1))
            s.A, s.F, s.B = (lambda y: AX * g(y)), (lambda y: FR * g(y)), (lambda y: BK * g(y)); s.top, s.low = TOP, low
        s.p = p

    def __call__(s, t, y, k=1.):
        t, y = np.broadcast_arrays(np.asarray(t, float), np.asarray(y, float)); yc = np.clip(y, s.low, s.top); a, f, b = (np.maximum(q(yc), 0) for q in (s.A, s.F, s.B)); sx, cz = np.sin(t), np.cos(t); r = (np.abs(sx) ** s.p + np.abs(cz) ** s.p) ** (-1 / s.p); return np.stack([a * sx * r * k, y, np.where(cz >= 0, f, b) * cz * r * k], -1)


# ---- locks.  Each is a middle line in 3-D, a width along it, and how it is painted
def _w(w, root=.75, belly=.35, tip=1.6): u = U; return w * np.where(u < belly, root + (1 - root) * np.sin(PI / 2 * u / belly), (1 - (np.maximum(u - belly, 0) / (1 - belly)) ** tip))
def lock(M, w, **k): return dict(M=np.asarray(M, float), W=w if np.ndim(w) else _w(w), **k)


def fall(S, t0, y0, t1, y1, w, lift=.035, flick=0., up=0., bow=0., wave=0., nw=1.5, ph=0., e=1.25, **k):
    """hangs from (t0, y0) along the head to (t1, y1); the end may flick outwards and up, or wave"""
    hi = float(np.clip((y0 - S.top + .42) / .30, 0, 1)); t = t0 + (t1 - t0) * U ** e + bow * np.sin(PI * U); y = y0 + (y1 - y0) * U ** (1 + .7 * hi); w = _w(w, .55 - .40 * hi, .35 + .12 * hi) if np.ndim(w) == 0 else w; M = S(t, y, 1 + lift * np.sin(PI * np.minimum(U * .8, 1))); n = np.stack([np.sin(t), 0 * t, np.cos(t)], -1); sd = np.stack([np.cos(t), 0 * t, -np.sin(t)], -1)
    return lock(M + n * (flick * U ** 3)[:, None] + np.array([0, 1., 0]) * (up * U ** 4)[:, None] + (sd + n * .4) * (wave * U * np.sin(2 * PI * nw * U + ph))[:, None], w, **dict(dict(lay=1), **k))


def rise(S, t0, y0, t1, y1, w, lift=.05, flick=.12, up=.05, bow=0., root=.35, **k):
    """combed up along the head from (t0, y0) to (t1, y1), the end standing off"""
    return dict(fall(S, t0, y0, t1, y1, _w(w, root, .5, 1.8), lift, flick, up, bow, e=1., **k), W=_w(w, root, .5, 1.8))


def spike(S, t, y, ln, w, up=.5, lean=0., curl=0., **k):
    """stands off the head at (t, y): up -1 hangs, 0 straight out, 1 straight up; lean sideways; curl bends the tip up (or down)"""
    o = S(t, y, .92); n = np.array([math.sin(t), 0, math.cos(t)]); sd = np.array([math.cos(t), 0, -math.sin(t)]); d = unit(n * math.cos(up * PI / 2) + np.array([0, math.sin(up * PI / 2), 0]) + sd * lean); u = U[:, None]
    return lock(o + d * ln * u + (np.array([0, 1., 0]) * curl + sd * lean * .4) * ln * u ** 2, w, ln=ln, **k)


def free(P_, w, **k): P_ = np.array(P_, float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P_, axis=0), axis=1) ** .5)]; return lock(CubicSpline(d / d[-1], P_)(U), w, **k)
def mirror(L): return [dict(q, M=q['M'] * [-1, 1, 1]) for q in L]


class Draw:
    """one head: its place on the screen, its light and its colours"""
    def __init__(s, st, char, hi, roi, D):
        s.st, s.hi, s.roi, s.D = st, hi, roi, D; s.H = hi['H']; s.R = s.H.R; s.s = hi['s']; pal = s.pal = D.pal; s.ink = D.ink
        c = [rgb(q) for q in fh.HAIR[char]]; s.tone = lambda q: (rgb(q[0]) * pal.litmul + pal.add, rgb(q[1]) * pal.mul + pal.add, rgb(q[2]) * pal.shmul + pal.add * .6); s.cols = s.tone(fh.HAIR[char]); s.hk = c[3]
        s.dye = [(y, s.tone(q)) for y, q in sorted(st.get('dye', ()), key=lambda d: d[0])]; s.lw = min(D.wo, max(1., s.s * .10)); s.lo, s.lf = s.lw * .92, s.lw * .52
        ld = np.array([D.lc[0], -D.lc[1]]); s.ld = ld / (np.hypot(*ld) + 1e-6); s.lc = np.asarray(D.lc, float) / (np.linalg.norm(D.lc) + 1e-6); s.lag = s.R.T @ (hi['view'] @ np.asarray(D.fx.get('hair', np.zeros(3)), float))
        s.P = s.H.P3; s.flat = lambda q: rgb(q) * pal.mul + pal.add

    def new(s): x0, y0, x1, y1 = s.roi; return Cel(x1 - x0, y1 - y0, x0, y0, ss=2 if s.s > 10 else 3)

    def at(s, y, own=None):
        """light, base and shadow colour at a height"""
        if own is not None: return s.tone(own)
        if not s.dye: return s.cols
        Y = [d[0] for d in s.dye]; return tuple(np.array([np.interp(y, Y, [d[1][i][j] for d in s.dye]) for j in range(3)]) for i in range(3))

    def shape(s, L):
        M = L['M'] + s.lag * (U ** 2)[:, None] * .5 * L.get('sway', 1.); q = s.P(M); d = np.gradient(q, axis=0); n = np.c_[-d[:, 1], d[:, 0]] / (np.hypot(*d.T)[:, None] + 1e-6); n = n if n[N // 2] @ s.ld > 0 else -n; m = M[N // 3]; nr = unit((m - C0) * [1, .75, 1]); v = s.R @ nr; hw = (L['W'] * .5 * s.s * (.45 + .55 * min(1., abs(v[2]) * 1.25) if L.get('lay') else 1.))[:, None];      # seen from its edge a lock is thin
        tip = s.R @ unit((M[-1] - C0) * [1, .35, 1])
        return dict(L, q=q, a=q + n * hw, b=q - n * hw, P=np.vstack([q + n * hw, (q - n * hw)[::-1]]), y=M[:, 1], fac=float(v[2]), tip=float(tip[2]), lit=float(v @ s.lc), z=float((s.R @ M[N // 2])[2]), run=float(np.hypot(*(q[-1] - q[0])) / s.s))

    def fills(s, t):
        """gradient along a lock, from its root colour through the dye to its tip"""
        n = 7; I = np.linspace(0, N - 1, n).astype(int); own = t.get('col'); cs = [s.at(t['y'][i], own) for i in I]
        if t.get('root'):
            (rc, u1) = t['root']; r = s.tone(rc); u1 = float(U[np.argmax(t['y'] < u1)]) if t.get('rooty') else u1; cs = [r if U[i] < u1 else c for i, c in zip(I, cs)]
            st = lambda j: [(0, r[j], 1), (max(u1 - .04, .01), r[j], 1), (u1 + .04, cs[-1][j], 1), (1, cs[-1][j], 1)]
        else: st = lambda j: [(float(U[i]), c[j], 1) for i, c in zip(I, cs)]
        dk = t.get('dark', 0.) + (.45 if t['lit'] < -.12 else 0.); mix = lambda A, B, k: [(u, np.asarray(x) * (1 - k) + np.asarray(y) * k, a) for (u, x, a), (_, y, _a) in zip(A, B)]; return st(0), mix(st(1), st(2), min(dk, 1.)), st(2)

    def paint(s, c, t):
        a, b, q, P_ = t['a'], t['b'], t['q'], t['P']; li, ba, sh = s.fills(t); i0 = int(N * t.get('open', .22)); edge = np.vstack([a[i0:], b[i0:][::-1]]); c.line(edge, s.lf * 2.1 * s.st.get('fine', 1.), s.hk, taper=(.35, .35), press=.1, seed=int(abs(q[0, 0])) % 97, tmin=.1); c.grad([P_], q[0], q[-1], ba)
        if s.s < 9: return
        c.ctx.save(); c._path([P_]); c.ctx.set_fill_rule(0); c.ctx.clip(); w = t['W'].max(); j = int(N * .18); g = (.58 * np.clip((np.arange(N) - j) / (N * .30), 0, 1))[:, None]; c.grad([np.vstack([b[j:], (b * (1 - g) + q * g)[j:-2][::-1]])], q[0], q[-1], sh)
        if s.s > 13 and w > .10 and t.get('hl', 1) and t['lit'] > -.05:
            e = q + (a - q) * .55; i = int(N * (.30 + .12 * math.sin(q[0, 0] * .7))); c.line(e[i:i + 5 + int(w * 8)], s.lf * (1.3 + 2.2 * w), li[1][1], taper=(.45, .5), alpha=.9)
        if t.get('edge'): c.line(a[int(N * .45):], s.lf * 3.2, s.flat(t['edge']), taper=(.5, .05), press=.1)
        if s.s > 24 and w > .15: e = q + (b - q) * .15; c.line(e[int(N * .5):int(N * .88)], s.lf * .75, s.hk, taper=(.7, .3), tmin=.06, alpha=.8)
        c.ctx.restore()

    def shells(s, front, S, hem, ny=26, nf=88):
        th = np.linspace(-PI, PI, nf); h = hem(th) + s.st.get('teeth', .022) * (np.arange(nf) % 2 * 2 - 1) * (.6 + .4 * np.sin(np.arange(nf) * 1.7)); v = np.linspace(0, 1, ny)[:, None]; Y = S.top * (1 - v ** 1.5) + h[None] * v ** 1.5; P_ = s.P(S(np.repeat(th[None], ny, 0), Y)); q = np.stack([P_[:-1, :-1], P_[:-1, 1:], P_[1:, 1:], P_[1:, :-1]], 2).reshape(-1, 4, 2)
        if front: d0, d1 = q[:, 2] - q[:, 0], q[:, 3] - q[:, 1]; q = q[d0[:, 0] * d1[:, 1] - d0[:, 1] * d1[:, 0] > 0]
        if not len(q): return []
        k = max(.6, min(3., 160. / max(s.s, 8))); lo = q.reshape(-1, 2).min(0) - 4; hi = q.reshape(-1, 2).max(0) + 4; w, h_ = np.ceil((hi - lo) * k).astype(int) + 2; m = np.zeros((h_, w), np.uint8)
        for c in np.round((q - lo) * k * 16).astype(np.int32): cv2.fillConvexPoly(m, c, 255, cv2.LINE_8, 4)
        return [c / k + lo for c in kit.contours(cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8)) / 255., min_len=12)]

    def tall(s, c, polys, j, extra=0.):
        """fill along the head's own axis with the dye"""
        A, B = s.P(np.array([0, 1.7, 0.])), s.P(np.array([0, -1.7, 0.])); ys = [1.7] + [d[0] for d in s.dye[::-1] if -1.7 < d[0] < 1.7] + [-1.7]; mx = lambda y: s.at(y)[j] * (1 - extra) + s.at(y)[2] * extra; c.grad(polys, A, B, [((1.7 - y) / 3.4, mx(y), 1) for y in ys])

    def stroke(s, c, Q, w, col, taper=(.2, .45), thr=.06, alpha=1.):
        """a line drawn on the hair, only where it faces us"""
        Q = np.asarray(Q, float); on = ((Q - C0) / np.linalg.norm(Q - C0, axis=1, keepdims=True)) @ s.R[2] > thr
        for a, b in fh._runs(on, 4): c.line(s.P(Q[a:b]), w, col, taper=taper, tmin=.06, alpha=alpha)


def _hide(s, B, back=True):
    """the body hides hair that hangs behind it; hair that hangs in front of the chest stays in front"""
    D = s.D; Z = D.Z; hit = D.hit & (D.lab != D.hl); x0, y0, x1, y1 = D.box; m = (hit & (Z < s.hi['z'] + .30 * s.hi['u'])).astype(np.float32); m = cv2.resize(m, (x1 - x0, y1 - y0), interpolation=cv2.INTER_LINEAR); X0, Y0, X1, Y1 = s.roi; F = np.zeros((Y1 - Y0, X1 - X0), np.float32); F[y0 - Y0:y1 - Y0, x0 - X0:x1 - X0] = m; r = max(1, int(D.wo * .6)); F = cv2.dilate(F, np.ones((2 * r + 1, 2 * r + 1), np.uint8)); return B * (1 - np.clip(F * 1.6 - .3, 0, 1))[..., None]


def _front(s, A):
    """tell the figure that the chest and shoulders lie behind this hair"""
    D = s.D; x0, y0, x1, y1 = D.box; X0, Y0, *_ = s.roi; a = cv2.resize(A[y0 - Y0:y1 - Y0, x0 - X0:x1 - X0], D.Z.shape[::-1], interpolation=cv2.INTER_AREA) > (.02 if 'reach' in s.st else .3); a = cv2.dilate(a.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0 if 'reach' in s.st else a; ids = [i for i, n in enumerate(D.lname) if n in ('torso', 'collar', 'neck', 'uarmL', 'uarmR', 'sleeveL', 'sleeveR')]; m = a & np.isin(D.lab, ids) & (D.Z > s.hi['z'] - np.where(np.isin(D.lab, [i for i, n in enumerate(D.lname) if n in ('torso', 'collar')]), s.st.get('reach', 1.15), 1.15) * s.hi['u']); D.Z = np.where(m, D.Z + 9., D.Z)


def draw(char, hi, roi, D, L):
    st = HAIR3[char]; s = Draw(st, char, hi, roi, D); S = st['S']; hem = st['hem']; T = [s.shape(q) for q in st['locks']]; T = [t for t in T if t['run'] > .10 and t['run'] > .72 * t.get('ln', 0)]                                 # a tuft that points at us is only a blob: leave it out
    thr = lambda t: t.get('cut', -.03); near = sorted([t for t in T if t['fac'] >= thr(t)], key=lambda t: (t.get('o', 0), t['z'])); far = sorted([t for t in T if t['fac'] < thr(t)], key=lambda t: (t['z'], t.get('o', 0))); full, face_on = s.shells(False, S, hem), s.shells(True, S, hem); X = st.get('extra', lambda *a: None)
    # behind the face
    g = s.new(); X(s, g, 'behind')
    for t in far: g.line(t['P'], s.lo * 1.6, s.ink, closed=True, taper=(0, 0), press=.1)
    for P_ in full: g.line(P_, s.lo * 1.5, s.ink, closed=True, taper=(0, 0), seed=3)
    for P_ in full: s.tall(g, [P_], 2)
    from_back = s.R[2, 2] < -.2
    for t in far: s.paint(g, dict(t, dark=max(t.get('dark', 0), .75 if not from_back else .2), hl=0))
    B = _hide(s, g.rgba())
    # shadow on the skin, then whatever is worn on the face
    if s.s > 7 and near and st.get('cast', 1):
        m = s.new(); off = np.array([-s.ld[0] * .05, .08]) * s.s; [m.fill(t['P'] + off, '#ffffff') for t in near]; a = m.rgba()[..., 3:]; sk = s.pal(D.B.sp['skin']); L = np.concatenate([L[..., :3] * (1 - a * (1 - np.clip(sk[2] / np.maximum(sk[1], .05), 0, 1))), L[..., 3:]], -1)
    f = s.new()
    if 'shaved' in st:                                                                          # cropped to the skin round the sides and back
        (T0, k0), sk = st['shaved'], s.pal(D.B.sp['skin']); H_ = s.H; low = lambda t: float(np.interp(abs(math.atan2(math.sin(t), math.cos(t))), *T0)); dark = s.R[2, 2] < .2
        for q in fh.cap(H_, low, .012, True): f.fill(q, (sk[2] if dark else sk[1]) * (1 - k0) + (s.flat(st['shavecol']) if 'shavecol' in st else s.cols[1]) * k0)
        if s.s > 14 and st.get('strokes', 1):
            for i, t in enumerate(np.linspace(-PI, PI, 60)[:-1]):
                y0 = low(t) + .03; y1 = float(hem(t)); s.stroke(f, H_ and np.array([[math.sin(t + d) * float(np.interp(y, H_.yy, H_.A)) * 1.02, y, math.cos(t + d) * float(np.interp(y, H_.yy, H_.F if math.cos(t) > 0 else H_.B)) * 1.02] for y, d in zip(np.linspace(y1, y0, 6), np.linspace(0, .06, 6))]), s.lf * .8, s.hk, (.2, .5), .12, .55) if y1 - y0 > .08 else None
    X(s, f, 'face'); f = f.rgba(); L = f + L * (1 - f[..., 3:])
    # in front
    c = s.new()
    for t in near: c.line(t['P'], s.lo * 1.7, s.ink, closed=True, taper=(0, 0), press=.12, seed=int(t['z'] * 50) % 90)
    for P_ in face_on: c.line(P_, s.lo * (1.25 if st.get('hard', 1) else .5), s.ink if st.get('hard', 1) else s.hk, closed=True, taper=(0, 0), seed=5)
    X(s, c, 'under')
    for P_ in face_on: s.tall(c, [P_], 1)
    if s.s > 7 and face_on:
        c.ctx.save(); c._path(face_on); c.ctx.set_fill_rule(0); c.ctx.clip()
        for P_ in face_on: s_ = Cel; c.fill([P_, P_ + np.array([s.ld[0], s.ld[1] * .6]) * st.get('rim', .20) * s.s], s.at(.6)[2], st.get('rimk', .7), evenodd=True)
        X(s, c, 'shell'); c.ctx.restore()
    if s.s > 9:
        for Q, w, *o in st.get('lines', ()): s.stroke(c, Q, s.lf * w, s.hk if not o else s.tone(o[0])[1])
        for Q, w in st.get('spots', ()): s.stroke(c, Q, s.lf * w, s.at(float(np.mean(Q[:, 1])))[0], (.45, .45), .15)
    last = None
    for t in near:
        o = t.get('o', 0)
        if last is not None and o != last and s.s > 9 and not st.get('upright'):                                         # an upper layer shades the one below it
            up = [np.vstack([k['a'][N // 3:], k['b'][N // 3:][::-1]]) + np.array([-s.ld[0] * .02, .055]) * s.s for k in near if k.get('o', 0) == o]; c.ctx.save(); c._path(done); c.ctx.set_fill_rule(0); c.ctx.clip(); c.fill(up, s.hk, .32); c.ctx.restore()
        if o != last: done = [k['P'] for k in near if k.get('o', 0) <= o] + face_on; last = o
        s.paint(c, t)
    X(s, c, 'over'); F_ = c.rgba()
    if st.get('long'): _front(s, F_[..., 3])
    out = L + B * (1 - L[..., 3:]); return F_ + out * (1 - F_[..., 3:])


_draw0 = fh.draw
fh.draw = lambda char, hi, roi, D: (lambda L: draw(char, hi, roi, D, L) if char in HAIR3 and hi['s'] >= 6 else L)(_draw0(char, hi, roi, D))
