"""A street in Paris for the upright Shorts: sandstone fronts with balconies, slate roofs, shops with awnings, the Eiffel Tower at one end, the Arc de Triomphe at the other, and a small open car.
x runs along the street (+x = the way the car drives, on the right-hand side), y across (+y = left of the driver), z up, metres.
  s = Street(cam, f, a, b)        a, b = the camera when the shutter opens and when it shuts: the street smears by itself
  python -m duel.paris test       -> qa/duel/paris.jpg"""
import sys
if 'tall' not in sys.argv: sys.argv.append('tall')
from duel.haaland1 import *
from numba import njit
ROAD, WALL = 3.5, 6.3                                          # half width of the road; where the houses start
BAY, HOUSE, TOP, ROOF = 2.9, 14.5, 17.4, 21.6
_C = lambda *h: np.array([rgb(q) for q in h], np.float64)
PC = _C('#f6e3c0', '#e2c69b', '#b9946c', '#2f4273', '#9cc8ea', '#e9eef2', '#7484ac', '#55628a', '#2a2336', '#ffd993', '#8d889f', '#cfc3b6', '#fffaf0', '#f8d6a4', '#c27f5e', '#4b6a8f')
#         0 stone    1 shade    2 line     3 glass    4 glass hi 5 shutter  6 slate    7 slate 2  8 iron     9 shop     10 road    11 slabs   12 paint   13 haze    14 chimney 15 shutter 2
AWN = _C('#c8323c', '#1f6b63', '#26355f', '#d9982e', '#7a2d4c', '#3a7f4c')


@njit(cache=True, fastmath=True)
def _h2(a, b, c): n = (int(a) * 374761393 + int(b) * 668265263 + int(c) * 2147483647) & 0xffffffff; n = ((n ^ (n >> 13)) * 1274126177) & 0xffffffff; return ((n ^ (n >> 16)) & 0xffffff) / 16777216.


@njit(cache=True, fastmath=True)
def _front(x, z, side, px):
    """colour of a house front at (x, z); r < 0 = nothing there.  px = pixels to a metre"""
    hx = math.floor(x / HOUSE); hs = _h2(hx, side, 3); h2 = _h2(hx, side, 7); up = (hs - .5) * 1.6; top = TOP + up; roof = ROOF + up; u = x - hx * HOUSE; b = math.floor(u / BAY); du = abs(u - (b + .5) * BAY); n = int(hx) * 5 + int(b)
    fine = min(1., max(0., (px - 9) / 14.)); C = PC
    if z > roof:
        if z < roof + 1.9 and (u < 1.5 or u > HOUSE - .5): k = 1. if z < roof + 1.3 else (1.15 if (u * 2.2) % 1. < .6 else -9.); return (C[14, 0] * k, C[14, 1] * k, C[14, 2] * k) if k > 0 else (-1., 0., 0.)
        return -1., 0., 0.
    k = 1.06 - .13 * h2; r, g, b_ = C[0, 0] * k, C[0, 1] * k, C[0, 2] * k
    if z > top + .55:                                                                           # slate, with dormer windows
        q = (z - top - .55) / (roof - top - .55); r, g, b_ = [C[6, i] * (1 - q * .25) + C[7, i] * q * .25 for i in range(3)]
        if (z * 3.2) % 1. < .12: r *= 1 - .12 * fine; g *= 1 - .12 * fine; b_ *= 1 - .10 * fine
        if u < .14 or u > HOUSE - .14: return C[7, 0], C[7, 1], C[7, 2]
        if du < .80 and top + .7 < z < top + 3.0 - .55 * (du / .8) ** 2:
            r, g, b_ = C[5, 0], C[5, 1], C[5, 2]
            if du < .50 and z < top + 2.35:
                c = C[3] if z < top + 1.9 - du else C[4]; r, g, b_ = c[0], c[1], c[2]
                if du < .045: r, g, b_ = C[5, 0], C[5, 1], C[5, 2]
        return r, g, b_
    if z > top: q = .80 if z < top + .16 else 1.08; return C[0, 0] * q, C[0, 1] * q, C[0, 2] * q  # the cornice
    if u < .09 or u > HOUSE - .09: return C[2, 0], C[2, 1], C[2, 2]
    g0 = 4.3
    if z < g0:                                                                                  # the shop
        ca = AWN[int(h2 * 5.99)]; sh = _h2(hx, side, 11)
        if z > 3.95: return C[1, 0], C[1, 1], C[1, 2]
        if z > 3.25: return (ca[0] * .62, ca[1] * .62, ca[2] * .62) if sh < .75 else (C[1, 0], C[1, 1], C[1, 2])
        if z > 2.35 and sh < .75:                                                               # an awning with stripes and a scalloped edge
            if z < 2.55 and ((u * 1.9) % 1. - .5) ** 2 * 4 + ((2.55 - z) / .2) ** 2 > 1: pass
            else: q = 1. if (u * .95) % 1. < .5 else -1.; s_ = .84 + .16 * (z - 2.35) / .9; return (ca[0] * s_, ca[1] * s_, ca[2] * s_) if q > 0 else (C[12, 0] * s_, C[12, 1] * s_, C[12, 2] * s_)
        if du < 1.12 and z > .45:
            if du > 1.04 or z < .55 or abs(z - 2.1) < .04 or du < .035: return ca[0] * .55, ca[1] * .55, ca[2] * .55
            q = min(1., max(0., (z - .4) / 2.4)); lit = .35 + .65 * _h2(n, side, 19); w = (x * .55 + z * .9) % 2.6 < .34
            r, g, b_ = [(C[3, i] * (1 - lit * .75) + C[9, i] * lit * .75) * (1.05 - .3 * q) for i in range(3)]
            if w: r, g, b_ = r * .6 + .4 * C[4, 0], g * .6 + .4 * C[4, 1], b_ * .6 + .4 * C[4, 2]
            return r, g, b_
        return (ca[0] * .70, ca[1] * .70, ca[2] * .70) if sh < .75 else (C[1, 0], C[1, 1], C[1, 2])
    fl = (top - g0) / 4.; k = math.floor((z - g0) / fl); v = z - g0 - k * fl; lg = k == 0 or k == 3
    if v < .13 or v > fl - .05: r *= .86; g *= .82; b_ *= .80                                      # a ledge at every floor
    if (z * 2.2) % 1. < .07 and du > 1.1: r *= 1 - .10 * fine; g *= 1 - .12 * fine; b_ *= 1 - .14 * fine
    ho = fl - .62; sh = h2 > .45; win = du < .56 and v < ho
    if du < .74 and v < ho + .20: r, g, b_ = C[0, 0] * 1.06, C[0, 1] * 1.04, C[0, 2] * 1.06
    if .74 <= du < .84 and v < ho + .30 or (du < .84 and ho + .20 <= v < ho + .30): r, g, b_ = C[1, 0], C[1, 1], C[1, 2]
    if sh and .60 < du < 1.08 and v < ho: q = 1. if (v * 9) % 1. < .7 else 1 - .18 * fine; c = C[5] if hs > .4 else C[15]; r, g, b_ = c[0] * q, c[1] * q, c[2] * q
    if win:
        q = _h2(n, int(k) * 2 + side, 23); s_ = (x * .8 + v * 1.1 + q) % 2.2 < .5; r, g, b_ = [C[3, i] * (1 - .42 * v / ho) + C[4, i] * .42 * v / ho for i in range(3)]
        if s_: r, g, b_ = (r + C[4, 0]) * .5, (g + C[4, 1]) * .5, (b_ + C[4, 2]) * .5
        if q > .86: r, g, b_ = C[9, 0], C[9, 1], C[9, 2]
        if du < .045 or abs(v - ho * .70) < .035 or du > .50: r, g, b_ = C[12, 0], C[12, 1], C[12, 2]
    if v < .98 and (lg or du < .86):                                                            # the iron rail
        a = .44
        if v > .90 or v < .10: a = .95
        elif fine > 0:
            bar = ((x + .03 * math.sin(v * 9)) * 6.2) % 1.; on = 1. if bar < .26 or ((bar - .6) ** 2 * 1.0 + (v - .5) ** 2 * 9) ** .5 < .18 else .06; a = a * (1 - fine) + on * fine
        r = r * (1 - a) + C[8, 0] * a; g = g * (1 - a) + C[8, 1] * a; b_ = b_ * (1 - a) + C[8, 2] * a
    return r, g, b_


@njit(cache=True, fastmath=True)
def _street(E, R, fo, cx, cy, W, H, XE0, XE1, sky, seed):
    """E, R: eye and axes at every sub-moment of the exposure; the picture is their mean.  -> image, distance"""
    K = len(E); im = np.zeros((H, W, 3), np.float32); far = np.empty((H, W), np.float32); SH, SW = sky.shape[:2]; C = PC; jx = (-.25, .25, .0, .375, -.375, .125); jy = (-.125, .25, -.375, .0, .125, .375)
    for j in range(H):
        for i in range(W):
            m0 = m1 = m2 = 0.
            for k in range(K):
                a, b = (i + jx[k] - cx) / fo, (j + jy[k] - cy) / fo; Q = R[k]; ex, ey, ez = E[k, 0], E[k, 1], E[k, 2]; dx = Q[2, 0] + a * Q[0, 0] + b * Q[1, 0]; dy = Q[2, 1] + a * Q[0, 1] + b * Q[1, 1]; dz = Q[2, 2] + a * Q[0, 2] + b * Q[1, 2]
                tg = -ez / dz if dz < -1e-6 else 1e9; r0 = -1.; g0 = b0 = 0.; t = 1e9
                side = 1 if dy > 0 else 0; tw = ((WALL if side else -WALL) - ey) / dy if abs(dy) > 1e-7 else 1e9
                if 0 < tw < tg:
                    x = ex + tw * dx; z = ez + tw * dz
                    if XE0 < x < XE1:
                        r0, g0, b0 = _front(x, z, side, fo / tw)
                        if r0 >= 0:
                            t = tw; ao = 1 - .30 * max(0., 1 - z / 2.2)
                            if side: r0 *= 1.03 * ao; g0 *= 1.0 * ao; b0 *= .96 * ao
                            else: r0 *= .70 * ao; g0 *= .64 * ao; b0 *= .84 * ao
                if r0 < 0 and tg < 1e8:                                                         # the ground
                    t = tg; x = ex + t * dx; y = ey + t * dy; ay = abs(y); pm = fo / t; aa = max(.012, t / fo * (1 + .25 / max(-dz, .02)))
                    if ay < ROAD or x > XE1:
                        n = (_h2(math.floor(x * 30), math.floor(y * 30), 3) - .5) * .05 * min(1., 5 / t) + .012 * math.sin(x * .9 + 2. * math.sin(y * 1.1)) + .010 * math.sin(y * 2.3 + math.sin(x * .37) * 2); r0, g0, b0 = C[10, 0] + n, C[10, 1] + n, C[10, 2] + n
                        e = abs(y) - .07 if (x % 5.) < 2.6 and x < XE1 else 9.
                        if x < XE1: e = min(e, abs(ay - ROAD + .30) - .05)
                        q = min(1., max(0., -e / aa + .5)) * min(1., .15 / aa + .3); r0 += (C[12, 0] - r0) * q; g0 += (C[12, 1] - g0) * q; b0 += (C[12, 2] - b0) * q
                    else:
                        r0, g0, b0 = C[11, 0], C[11, 1], C[11, 2]; e = min(abs((x % 1.1) - .55), abs((ay - ROAD) % .9 - .45)); q = (1 if e > .525 or e > .43 and abs((ay - ROAD) % .9 - .45) > .43 else 0) * min(1., pm / 90.); r0 *= 1 - .12 * q; g0 *= 1 - .12 * q; b0 *= 1 - .10 * q
                        if ay < ROAD + .20: r0, g0, b0 = .93, .88, .82
                        if ay < ROAD + .03: r0, g0, b0 = .45, .41, .50
                        if ay > WALL - .5: q = (ay - WALL + .5) * .5; r0 *= 1 - q; g0 *= 1 - q; b0 *= 1 - q
                    if x < XE1:                                                                  # the houses on the right throw their shadow on the road
                        hx = math.floor(x / HOUSE); se = -1.05 + (_h2(hx, 0, 3) - .5) * .9; u = x - hx * HOUSE; se += .55 if u < 1.5 else 0.
                        q = min(1., max(0., (se - y) / max(.05, aa * 2) + .5)); r0 *= 1 - .44 * q; g0 *= 1 - .44 * q; b0 *= 1 - .20 * q
                if r0 < 0:
                    az = math.atan2(dy, dx) if dx > 0 else math.atan2(dy, -dx) * -1. + 2.35; el = math.atan2(dz, math.hypot(dx, dy)); u = int(SW * .62 + az * 900) % (2 * SW); u = u if u < SW else 2 * SW - 1 - u; v = min(SH - 1, max(0, int(SH - 2 - el * 1300))); r0, g0, b0 = sky[v, u, 0], sky[v, u, 1], sky[v, u, 2]; t = 1e9
                else: q = 1 - math.exp(-max(0., t - 12) / 210.); r0 += (C[13, 0] - r0) * q; g0 += (C[13, 1] - g0) * q; b0 += (C[13, 2] - b0) * q
                m0 += r0; m1 += g0; m2 += b0
                if k == K // 2: far[j, i] = t
            im[j, i, 0] = m0 / K; im[j, i, 1] = m1 / K; im[j, i, 2] = m2 / K
    return im, far


def day():
    """a bright afternoon made from the painted evening sky: blue above, cream at the horizon"""
    if day.im is None:
        im = st.sky('sunset').astype(f32); h = np.linspace(1, 0, im.shape[0])[:, None, None] ** 1.0; lum = im.mean(2, keepdims=True); d = lum - cv2.GaussianBlur(lum, (0, 0), 60)[..., None]; base = rgb('#ffe9c6') * np.clip(1 - h * 3.2, 0, 1) + rgb('#a9dcf5') * (1 - np.clip(1 - h * 3.2, 0, 1)) * np.clip(1.5 - h * 1.5, 0, 1) + rgb('#4aa3df') * (1 - np.clip(1 - h * 3.2, 0, 1)) * (1 - np.clip(1.5 - h * 1.5, 0, 1)); day.im = np.clip(base + np.clip(d * 1.5, -.05, .5) * np.array([1., .97, .92], f32), 0, 1.05).astype(f32)
    return day.im
day.im = None


class Street(ar.Arena):
    """one picture of the street; people, cars and posts are added like on the pitch"""
    XE0, XE1 = -900., 9999.
    def __init__(s, cam, f, a=None, b=None, n=4):
        a, b = a or cam, b or cam; mv = float(np.hypot(*(px(b, cam.eye + cam.R[2] * 12 + cam.R[0] * 2) - px(a, cam.eye + cam.R[2] * 12 + cam.R[0] * 2)))); K = n if mv < 30 else min(6, n + 2); E, R = [], []
        for k in range(K):
            u = (k + .5) / K; q = a.R * (1 - u) + b.R * u; q = np.stack([v / np.linalg.norm(v) for v in q]); E.append(a.eye * (1 - u) + b.eye * u); R.append(q)
        s.cam, s.f, s.a, s.b = cam, f, a, b; s.sd = np.array([.18, .62]); im, s.far = _street(np.array(E), np.array(R), cam.f, cam.cx, cam.cy, W, H, s.XE0, s.XE1, day(), 0); s.im = im; s.items = []; s.mask = np.zeros((H, W), np.uint8)

    def fighter(s, F, pose, x, y, z=0., h=0., mood='firm', look=(0, 0), **ex):
        """like on the pitch, in daylight"""
        F.pose(pose).place(x, y, z, h); L = F.draw(s.cam, s.f, light=(-.35, -.6, .72), rim=dict(dir=(-.5, .5, -.55), col='#fff0c8', thr=.58, amt=.7), pal=dict(mul='#fffaf0', shmul='#c9bce0'), expr=dict(mood=mood, look=look, **ex)); k = F.sk
        for q in 'LR':
            for a, b, r in ((k.hip[q], k.kn[q], .17), (k.kn[q], k.an[q], .11), (k.sh[q], k.el[q], .10), (k.el[q], k.wr[q], .08)): s.seg(a, b, r)
        s.seg(k.pel, k.chest, .34); s.seg(k.neck, k.head, .20); s.items.append((float(s.cam.cam(k.pel)[2]), L)); return F

    def still(s, L, at, dz=0.):
        """a thing that stands in the street: it smears with the houses"""
        z = float(s.cam.cam(np.asarray(at, float))[2]); v = (px(s.b, at) - px(s.a, at)) if min(s.a.cam(np.asarray(at, float))[2], s.b.cam(np.asarray(at, float))[2]) > .4 else np.zeros(2); n = float(np.hypot(*v))
        if n > 5: q = 1 if n < 24 else 2 if n < 70 else 4; m = min(61, int(min(n, 260) / q)) | 1; K = np.zeros((m, m), f32); d = v / n * m / 2; cv2.line(K, tuple(int(round(k)) for k in m / 2 - .5 - d), tuple(int(round(k)) for k in m / 2 - .5 + d), 1., 1, cv2.LINE_AA); lo = cv2.resize(L, (W // q, H // q), interpolation=cv2.INTER_AREA) if q > 1 else L; lo = cv2.filter2D(lo, -1, K / K.sum(), borderType=cv2.BORDER_CONSTANT); L = cv2.resize(lo, (W, H), interpolation=cv2.INTER_LINEAR) if q > 1 else lo
        s.items.append((z - dz, L))

    def render(s, under=None): flush(s); return super().render(under)

    def lens(s, zf, ap):
        """blur by distance from the plane in focus"""
        flush(s); cam = s.cam; z = np.clip(s.far[::8, ::8], .3, 400.); r = np.minimum(15., ap * cam.f * np.abs(1 / z - 1 / zf)).astype(f32); r = cv2.resize(r, (W, H), interpolation=cv2.INTER_LINEAR)
        if r.max() > .7:
            lv = [0., 2., 5., 10., 15.]; o = s.im * np.clip(1 - r / lv[1], 0, 1)[..., None]
            for a, b, c in zip(lv, lv[1:], lv[2:] + [99.]):
                w = np.minimum(np.clip((r - a) / (b - a), 0, 1), np.clip((c - r) / (c - b), 0, 1) if c < 99 else 1.)
                if w.max() > 0: o += h1.soft(s.im, b) * w[..., None]
            s.im = o.astype(f32)
        s.items = [(z_, h1.soft(L, min(60., ap * cam.f * abs(1 / max(z_, .3) - 1 / zf)))) for z_, L in s.items if z_ > .25]


from duel import haaland1 as h1


# ------------------------------------------------------------------ the two landmarks
def eiffel(s, x=-760., y=0., k=1.):
    """a silhouette with its lattice, far behind the houses"""
    cam = s.cam
    if cam.cam(V(x, y, 100))[2] < 50: return
    Pt = lambda q: cam.project(np.c_[np.full(len(q), x), y + np.asarray(q, float)[:, 0] * k, np.asarray(q, float)[:, 1] * k])[0]; w = lambda z: 62. * math.exp(-z / 74.) + 3.2 * (1 - z / 330.) + .6
    zs = np.r_[np.linspace(0, 57, 8), np.linspace(62, 115, 8), np.linspace(121, 300, 22)]; c = Cel(W, H); dk, md = '#a98a86', '#c3a396'; L = [(-w(z), z) for z in zs]; c.fill(Pt(L + [(1.5, 312), (.6, 330), (-.6, 330), (-1.5, 312)][::1][:0] + [(-1.6, 306), (-.5, 330), (.5, 330), (1.6, 306)] + [(-a, z) for a, z in L[::-1]]), dk)
    t = np.linspace(0, PI, 20); hole = Pt([(-37 * math.cos(q), 39 * math.sin(q)) for q in t] + [(37, -2), (-37, -2)]); c2 = Cel(W, H); c2.fill(hole, '#ffffff'); hole2 = Pt([(-14, 64), (14, 64), (8.6, 108), (-8.6, 108)]); c2.fill(hole2, '#ffffff'); hole3 = Pt([(-4.6, 126), (4.6, 126), (1.2, 205), (-1.2, 205)]); c2.fill(hole3, '#ffffff')
    A = c.layer() * (1 - c2.layer()[..., 3:] * .94); d = Cel(W, H); u = float(cam.scale(V(x, y, 100))) * k
    for z0, z1 in zip(zs, zs[1:]):
        for sg in (-1, 1): d.line(Pt([(sg * w(z0), z0), (sg * w(z1) * .55, z1)]), 2.0 * u, md, taper=(0, 0), press=0); d.line(Pt([(sg * w(z0) * .55, z0), (sg * w(z1), z1)]), 2.0 * u, md, taper=(0, 0), press=0)
    A = A * (1 - d.layer()[..., 3:] * (A[..., 3:] > .5)) + d.layer() * (A[..., 3:] > .5); e = Cel(W, H)
    for z, h in ((57, 5), (115, 4.5), (276, 4)): q = w(z) + 2.2; e.fill(Pt([(-q, z), (q, z), (q, z + h), (-q, z + h)]), '#94777a')
    A = comp.over4(A, e.layer()) if hasattr(comp, 'over4') else e.layer() + A * (1 - e.layer()[..., 3:]); hz = .30; A[..., :3] = A[..., :3] * (1 - hz) + rgb('#ffe9c6') * hz * A[..., 3:]; m = (s.far > 1e8)[..., None] * 1.; m = cv2.GaussianBlur(m.astype(f32), (0, 0), .7)[..., None]; A = A * m; s.im = comp.over(s.im, A)


def _arc():
    """the Arc de Triomphe as boxes: 45 wide, 22 deep, 50 high, one arch 14.6 by 29"""
    M = []; a, b_, c = '#f4e2c4', '#e3cba6', '#c6a67f'; q = lambda p, col: M.append((np.array(p, float), col, col)); D = 11.
    t = np.linspace(0, PI, 15); A = [(-7.3, 0.)] + [(-7.3 * math.cos(u), 21.7 + 7.3 * math.sin(u)) for u in t] + [(7.3, 0.)]
    for x in (-D, D):
        for s in (-1, 1): q([(x, s * 7.3, 0), (x, s * 22.4, 0), (x, s * 22.4, 21.7), (x, s * 7.3, 21.7)], a)
        for (y0, z0), (y1, z1) in zip(A[1:-1], A[2:-1]): q([(x, y0, z0), (x, y1, z1), (x, y1, 32.), (x, y0, 32.)], a)
        for s in (-1, 1): q([(x, s * 7.3, 21.7), (x, s * 22.4, 21.7), (x, s * 22.4, 32.), (x, s * 7.3, 32.)], a)
        q([(x, -22.4, 32), (x, 22.4, 32), (x, 22.4, 44), (x, -22.4, 44)], a); e = 1 if x > 0 else -1
        for s in (-1, 1):                                                                      # the carved groups and panels
            q([(x + e * .8, s * 10.2, 4), (x + e * .8, s * 19.4, 4), (x + e * .8, s * 18.6, 16), (x + e * .8, s * 11., 16)], b_); q([(x + e * .9, s * 11.6, 5), (x + e * .9, s * 18., 5), (x + e * .9, s * 15.6, 14.6), (x + e * .9, s * 13.4, 14.6)], c); q([(x + e * .5, s * 10.4, 23.4), (x + e * .5, s * 19.4, 23.4), (x + e * .5, s * 19.4, 30), (x + e * .5, s * 10.4, 30)], b_)
        for i in range(10): y = -19.8 + i * 4.4; q([(x + e * .4, y - 1.1, 40), (x + e * .4, y + 1.1, 40), (x + e * .4, y + 1.1, 43), (x + e * .4, y - 1.1, 43)], c)
    for s in (-1, 1): q([(-D, s * 22.4, 0), (D, s * 22.4, 0), (D, s * 22.4, 44), (-D, s * 22.4, 44)], b_); q([(-D, s * 7.3, 0), (D, s * 7.3, 0), (D, s * 7.3, 21.7), (-D, s * 7.3, 21.7)], c)
    for (y0, z0), (y1, z1) in zip(A[1:-1], A[2:-1]): q([(-D, y0, z0), (D, y0, z0), (D, y1, z1), (-D, y1, z1)], c)
    for z0, z1, g in ((20.6, 21.9, .7), (32., 33.6, 1.5), (37.6, 39., 1.6), (44., 50., .2)):
        x, y = D + g, 22.4 + g
        for sg in (-1, 1):
            if z0 < 22: [q([(sg * x, s * 7.3, z0), (sg * x, s * y, z0), (sg * x, s * y, z1), (sg * x, s * 7.3, z1)], b_) for s in (-1, 1)]
            else: q([(sg * x, -y, z0), (sg * x, y, z0), (sg * x, y, z1), (sg * x, -y, z1)], a if z0 > 40 else b_)
            q([(-x, sg * y, z0), (x, sg * y, z0), (x, sg * y, z1), (-x, sg * y, z1)], b_)
    return M


ARC = None
def arc(s, x):
    """stands across the end of the street"""
    global ARC
    ARC = ARC or _arc(); d = float(s.cam.cam(V(x, 0, 15))[2])
    if d < -20: return
    c = Cel(W, H); pp.paint(c, pp.move(ARC, None, (x, 0, 0)), s.cam, sun=(-.60, -.35, .70), lw=float(np.clip(s.cam.scale(V(x, 0, 15)) * .07, .5, 4)) if d > 5 else 4, lit=(1., .98, .95), shade=(.74, .68, .84), fade=(rgb('#f8d6a4').astype(float), 60, 900)); L = c.layer(); m = cv2.GaussianBlur((s.far > max(d - 30, 1)).astype(f32), (0, 0), .7)[..., None] if d > 12 else 1.; s.im = comp.over(s.im, L * m)


# ------------------------------------------------------------------ street furniture
def _post(s, at, draw):
    """draw(c, Pt) paints on a board that faces along the street at (x, y)"""
    x, y = at; cam = s.cam
    if not .9 < cam.cam(V(x, y, 1.5))[2] < 130: return
    s.__dict__.setdefault('posts', []).append((float(cam.cam(V(x, y, 1.5))[2]), x, y, draw)); s.__dict__.get('noshade') or s.seg(V(x, y, 0), V(x, y, 2.2), .09)


def flush(s):
    """draws the posts: near ones one by one, far ones together"""
    P_ = sorted(s.__dict__.pop('posts', []), key=lambda q: -q[0]); G = {}
    for q in P_: G.setdefault(('n', q[1], q[2]) if q[0] < 9 else ('f', int(q[0] < 14) + int(q[0] < 24) + int(q[0] < 45)), []).append(q)
    for L in G.values():
        c = Cel(W, H)
        for _z, x, y, draw in L: draw(c, lambda q: s.cam.project(np.c_[np.full(len(q), x), y + np.asarray(q, float)[:, 0], np.asarray(q, float)[:, 1]])[0])
        _z, x, y, _d = L[len(L) // 2]; lay = c.layer(); lay[..., 3].any() and s.still(lay, V(x, y, 1.6))


def _circ(x, z, r, n=36): a = np.linspace(0, 2 * PI, n + 1)[:-1]; return np.c_[x + r * np.cos(a), z + r * np.sin(a)]
def _box(x0, x1, z0, z1): return np.array([(x0, z0), (x1, z0), (x1, z1), (x0, z1)], float)


def sign30(s, x, y, back=False, no='30'):
    """the round sign; its face looks at +x (at a camera in front of the runner) or at -x (back=True: at the driver)"""
    face = (s.cam.eye[0] > x) != back; m = 1 if s.cam.eye[0] > x else -1
    def d(c, Pt):
        c.fill(Pt(_box(-.055, .055, 0, 2.3)), INK_); c.fill(Pt(_box(-.035, .035, 0, 2.3)), '#c9c4d4'); c.fill(Pt(_circ(0, 2.5, .47)), INK_); c.fill(Pt(_circ(0, 2.5, .44)), '#e0202c' if face else '#8f8aa0')
        if face: c.fill(Pt(_circ(0, 2.5, .325)), '#ffffff'); c.fill([Pt(np.c_[q[:, 0] * m, 2.5 - q[:, 1]]) for q in nn._mask(no, -.215 * 200, .215 * 200, -.17 * 200, .17 * 200, 0) for q in [q / 200.]], INK_)
    _post(s, (x, y), d)


def lamp(s, x, y):
    """a Paris street lamp"""
    k = -1 if y > 0 else 1
    def d(c, Pt):
        for g, col in ((.035, INK_), (0, '#3d5a58')):
            c.fill(Pt(_box(-.06 - g, .06 + g, 0, 3.9)), col); c.fill(Pt(np.array([(-.17 - g, 0), (.17 + g, 0), (.13 + g, .8 + g), (-.13 - g, .8 + g)])), col); c.fill(Pt(_box(-.11 - g, .11 + g, 1.5 - g, 1.62 + g)), col); c.fill(Pt(np.array([(-.15 - g, 3.9), (.15 + g, 3.9), (.24 + g, 4.5), (-.24 - g, 4.5)])), col if g else '#fff3c4'); c.fill(Pt(np.array([(-.30 - g, 4.5 - g), (.30 + g, 4.5 - g), (.10 + g, 4.78 + g), (-.10 - g, 4.78 + g)])), col)
        c.fill(Pt(_box(-.02, .02, 3.9, 4.5)), '#3d5a58')
    _post(s, (x, y), d)


def bollard(s, x, y):
    def d(c, Pt): c.fill(Pt(_box(-.055, .055, 0, 1.0)), INK_); c.fill(Pt(_box(-.035, .035, 0, .97)), '#6b6478'); c.fill(Pt(_circ(0, 1.0, .085, 14)), INK_); c.fill(Pt(_circ(0, 1.0, .060, 14)), '#fff6e6')
    _post(s, (x, y), d)


def radar(s, x, y, f=-99):
    """the speed camera: a grey box on a leg with two eyes"""
    def d(c, Pt):
        c.fill(Pt(_box(-.12, .12, 0, 1.3)), INK_); c.fill(Pt(_box(-.09, .09, 0, 1.3)), '#8f8aa0'); c.fill(Pt(_box(-.38, .38, 1.2, 2.35)), INK_); c.fill(Pt(_box(-.345, .345, 1.235, 2.315)), '#e8e4ee'); c.fill(Pt(_box(-.345, .345, 1.235, 1.36)), '#ffd60a'); [c.fill(Pt(_box(q, q + .1, 1.235, 1.36)), INK_) for q in np.arange(-.345, .3, .2)]
        c.fill(Pt(_circ(0, 2.02, .20)), INK_); c.fill(Pt(_circ(0, 2.02, .165)), '#2f4273'); c.fill(Pt(_circ(-.05, 2.08, .05)), '#cfe9ff'); c.fill(Pt(_box(-.24, .24, 1.48, 1.70)), INK_); c.fill(Pt(_box(-.21, .21, 1.51, 1.67)), '#fff6c4')
    _post(s, (x, y), d)


def furnish(s, x0, x1, signs=()):
    """lamps and bollards on both kerbs, between x0 and x1"""
    for i in range(int(x0 // 13), int(x1 // 13) + 1): lamp(s, i * 13. + 3., ROAD + .55); lamp(s, i * 13. + 9.5, -ROAD - .55)
    for i in range(int(x0 // 2.6), int(x1 // 2.6) + 1): i % 5 and bollard(s, i * 2.6, ROAD + .36); i % 5 and bollard(s, i * 2.6 + 1., -ROAD - .36)


# ------------------------------------------------------------------ the open car.  Here X = forward, Y = left, Z = up; its middle on the ground is (0, 0, 0)
DRV = (-.30, .36)                                                                               # where the driver's pelvis is
TEAL, TEAL2, CREAMY, SEAT_, DASH_ = '#35c1b0', '#1f8f8b', '#fff3dc', '#e9a15c', '#33405f'
def _ink(c, mesh, o, cam, lw, sun=(-.35, -.55, .75), lit=(1., .99, .96), shade=(.72, .64, .82), near=.12):
    """like paper.paint, but a sheet cut into pieces shows only its outer edge"""
    sun = pp.unit(np.array(sun)); L = []; lit, shade = np.array(lit), np.array(shade); ink = pp._col(INK_)
    for m in mesh:
        v = m[0] + o; q, z = cam.project(v)
        if z.min() < near or q[:, 0].max() < -60 or q[:, 0].min() > W + 60 or q[:, 1].max() < -60 or q[:, 1].min() > H + 60: continue
        n = np.cross(v[1] - v[0], v[2] - v[0]); n = n / (np.linalg.norm(n) + 1e-9); fr = n @ (cam.eye - v.mean(0)) > 0; n = n if fr else -n; d = n @ sun; t = 1. if d > .42 else .66 if d > .02 else .25; L.append((float(z.mean()), q, np.clip(pp._col(m[1] if fr else m[2]) * (shade * (1 - t) + lit * t), 0, 1), m[3] if len(m) > 3 else range(len(v))))
    L.sort(key=lambda e: -e[0]); x = c.ctx; x.set_line_join(1); x.set_line_cap(1)
    def path(q): x.new_path(); x.move_to(*q[0]); [x.line_to(*p) for p in q[1:]]; x.close_path()
    x.set_source_rgba(*ink, 1); x.set_line_width(lw * 2)
    for _z, q, _c, _e in L: path(q); x.stroke()
    for _z, q, col, ed in L:
        path(q); x.set_source_rgba(*col, 1); x.fill_preserve(); x.set_line_width(1.2); x.stroke(); x.set_source_rgba(*(col * .35 + ink * .65), 1); x.set_line_width(max(.8, lw * .55))
        for i in ed: x.new_path(); x.move_to(*q[i]); x.line_to(*q[(i + 1) % len(q)]); x.stroke()


def _grid(M, A, B, C_, D_, col, nx=2, ny=2, back=None, edge=1):
    """a four-cornered sheet cut into small pieces, so that none is lost close to the lens"""
    A, B, C_, D_ = [np.array(q, float) for q in (A, B, C_, D_)]; g = lambda u, v: (A * (1 - u) + B * u) * (1 - v) + (D_ * (1 - u) + C_ * u) * v
    for i in range(nx):
        for j in range(ny): u0, u1, v0, v1 = i / nx, (i + 1) / nx, j / ny, (j + 1) / ny; M.append((np.array([g(u0, v0), g(u1, v0), g(u1, v1), g(u0, v1)]), col, back or col, [k for k, ok in enumerate((j == 0, i == nx - 1, j == ny - 1, i == 0)) if ok and edge]))


def _cab():
    """parts: name -> (mesh, reference point for the drawing order)"""
    O = {}; S = [(-1.72, .62, .40, .76), (-1.45, .74, .29, .85), (-.95, .79, .26, .88), (-.2, .80, .26, .83), (.58, .80, .26, .86), (1.25, .76, .28, .80), (1.66, .62, .36, .66)]; M = []
    for s in (-1, 1):
        side = []
        for (x0, w0, a0, b0), (x1, w1, a1, b1) in zip(S, S[1:]): m0, m1 = a0 + (b0 - a0) * .42, a1 + (b1 - a1) * .42; _grid(side, (x0, s * w0, a0), (x1, s * w1, a1), (x1, s * w1 * 1.03, m1), (x0, s * w0 * 1.03, m0), TEAL2, 2, 1, TEAL2, edge=0); _grid(side, (x0, s * w0 * 1.03, m0), (x1, s * w1 * 1.03, m1), (x1, s * w1 * .97, b1), (x0, s * w0 * .97, b0), TEAL, 2, 1, edge=0)
        for zl in (1,): side.append((np.array([(-.72, s * .822, .40), (.42, s * .822, .40), (.42, s * .795, .80), (-.72, s * .80, .80)]), TEAL, TEAL)); side.append((np.array([(-.52, s * .815, .66), (-.36, s * .815, .66), (-.36, s * .815, .69), (-.52, s * .815, .69)]), '#e9e6f0', '#e9e6f0'))
        for x0, x1 in ((-.95, -.2), (-.2, .58)): _grid(side, (x0, s * .70, .36), (x1, s * .70, .36), (x1, s * .71, .85), (x0, s * .71, .86), CREAMY, 2, 1); _grid(side, (x0, s * .70, .855), (x1, s * .70, .85), (x1, s * .79, .85), (x0, s * .79, .86), TEAL, 2, 1)
        for x in (-1.10, 1.08):
            A = np.linspace(0, 2 * PI, 17)[:-1]; c = np.c_[np.cos(A) * .30 + x, np.sin(A) * .30 + .30]; h_ = np.linspace(-.12 * PI, 1.12 * PI, 18); side.append((np.c_[np.cos(h_) * .355 + x, np.full(18, s * .812), np.sin(h_) * .345 + .31], '#1a1828', '#1a1828')); side.append((np.c_[c[:, 0], np.full(16, s * .825), c[:, 1]], '#23232e', '#23232e')); side.append((np.c_[np.cos(A) * .18 + x, np.full(16, s * .840), np.sin(A) * .18 + .30], '#fff3dc', '#fff3dc')); side.append((np.c_[np.cos(A) * .06 + x, np.full(16, s * .850), np.sin(A) * .06 + .30], '#b9b4c8', '#b9b4c8'))
            for i in range(8, 16): p, r = c[i], c[(i + 1) % 16]; side.append((np.array([(p[0], s * .60, p[1]), (p[0], s * .82, p[1]), (r[0], s * .82, r[1]), (r[0], s * .60, r[1])]), '#23232e', '#23232e'))
        O['left' if s > 0 else 'right'] = (side, V(-.2, s * .80, .6))
    front, tail = [], []
    for (x0, w0, a0, b0), (x1, w1, a1, b1) in zip(S, S[1:]):
        if x0 >= .55:
            for s in (-1, 1): _grid(front, (x0, 0, b0 + .05), (x1, 0, b1 + .05), (x1, s * w1 * .97, b1), (x0, s * w0 * .97, b0), TEAL, 2, 2, edge=0)
        if x1 <= -.9:
            for s in (-1, 1): _grid(tail, (x0, 0, b0 + .05), (x1, 0, b1 + .05), (x1, s * w1 * .97, b1), (x0, s * w0 * .97, b0), TEAL, 2, 2, edge=0)
    _grid(front, (1.66, -.62, .36), (1.66, .62, .36), (1.66, .60, .66), (1.66, -.60, .66), TEAL, 2, 1); [front.append((np.array([(1.66, s * .60, .66), (1.66, 0, .66), (1.66, 0, .71)]), TEAL, TEAL)) for s in (-1, 1)]
    for s in (-1, 1):
        for r, col, x in ((.135, '#23232e', 1.675), (.112, '#fff6c4', 1.685), (.05, '#ffffff', 1.692)): front.append((np.c_[np.full(20, x), s * .42 + r * _circ(0, 0, 1, 20)[:, 0], .53 + r * _circ(0, 0, 1, 20)[:, 1]], col, col))
        _grid(tail, (-1.735, s * .40, .55), (-1.735, s * .58, .55), (-1.735, s * .58, .68), (-1.735, s * .40, .68), '#e0202c', 1, 1)
    _grid(front, (1.685, -.24, .40), (1.685, .24, .40), (1.685, .24, .47), (1.685, -.24, .47), '#23232e', 1, 1); _grid(front, (1.70, -.66, .29), (1.70, .66, .29), (1.70, .66, .36), (1.70, -.66, .36), '#e9e6f0', 2, 1)
    _grid(tail, (-1.72, -.62, .40), (-1.72, .62, .40), (-1.72, .60, .76), (-1.72, -.60, .76), TEAL, 2, 1); _grid(tail, (-1.76, -.66, .31), (-1.76, .66, .31), (-1.76, .66, .38), (-1.76, -.66, .38), '#e9e6f0', 2, 1); _grid(tail, (-.95, -.70, .36), (-.95, .70, .36), (-.95, .70, .90), (-.95, -.70, .90), SEAT_, 3, 1)
    O['front'] = (front, V(1.05, 0, .6)); O['tail'] = (tail, V(-1.35, 0, .6)); fl = []; _grid(fl, (-.95, -.70, .33), (.58, -.70, .33), (.58, .70, .33), (-.95, .70, .33), '#3a3550', 3, 2); O['floor'] = (fl, None)
    for s, n in ((1, 'seatL'), (-1, 'seatR')):
        y = s * .36; m = []; _grid(m, (-.52, y - .22, .50), (-.02, y - .22, .54), (-.02, y + .22, .54), (-.52, y + .22, .50), SEAT_, 2, 1); _grid(m, (-.02, y - .22, .36), (-.02, y + .22, .36), (-.02, y + .22, .54), (-.02, y - .22, .54), SEAT_, 1, 1); b = []
        for dx in (0., -.09): _grid(b, (-.50 + dx, y - .22, .48), (-.50 + dx, y + .22, .48), (-.64 + dx, y + .20, 1.06), (-.64 + dx, y - .20, 1.06), SEAT_, 1, 3)
        for q in (-1, 1): _grid(b, (-.50, y + q * .22, .48), (-.59, y + q * .22, .48), (-.73, y + q * .20, 1.06), (-.64, y + q * .20, 1.06), '#c9814a', 1, 3)
        _grid(b, (-.64, y - .20, 1.06), (-.73, y - .20, 1.06), (-.73, y + .20, 1.06), (-.64, y + .20, 1.06), SEAT_, 1, 1)
        for dx in (0., -.07): _grid(b, (-.65 + dx, y - .12, 1.09), (-.65 + dx, y + .12, 1.09), (-.68 + dx, y + .11, 1.26), (-.68 + dx, y - .11, 1.26), SEAT_, 1, 1)
        for q in (-1, 1): _grid(b, (-.65, y + q * .12, 1.09), (-.72, y + q * .12, 1.09), (-.75, y + q * .11, 1.26), (-.68, y + q * .11, 1.26), '#c9814a', 1, 1)
        O[n] = (m, None); O[n + 'b'] = (b, V(-.60, y, .8))
    d = []; _grid(d, (.42, -.70, .62), (.42, .70, .62), (.40, .70, .86), (.40, -.70, .86), DASH_, 4, 1); _grid(d, (.40, -.70, .86), (.40, .70, .86), (.60, .70, .90), (.60, -.70, .90), TEAL2, 4, 1); _grid(d, (.42, -.70, .36), (.42, .70, .36), (.42, .70, .62), (.42, -.70, .62), '#26304c', 4, 1)
    for r, col, dx in ((.108, '#e9e6f0', .0), (.094, '#1d2446', -.004)): d.append((np.c_[np.full(22, .395 + dx), .36 + r * _circ(0, 0, 1, 22)[:, 0], .775 + r * _circ(0, 0, 1, 22)[:, 1]], col, col))
    O['dash'] = (d, V(.50, 0, .7)); w = []; c0 = V(.24, .36, .86); ax = pp.unit(V(-.86, 0, .50)); e1 = V(0, 1., 0); e2 = np.cross(ax, e1); A = np.linspace(0, 2 * PI, 25)
    for i in range(24): p = lambda a, r, o=0: c0 + (math.cos(a) * e1 + math.sin(a) * e2) * r + ax * o; w.append((np.array([p(A[i], .165), p(A[i + 1], .165), p(A[i + 1], .198), p(A[i], .198)]), '#2b2740', '#2b2740'))
    for a in (0., PI, -PI / 2 if e2[2] > 0 else PI / 2): d_ = (math.cos(a) * e1 + math.sin(a) * e2); n_ = np.cross(ax, d_) * .020; w.append((np.array([c0 + n_, c0 - n_, c0 - n_ + d_ * .17, c0 + n_ + d_ * .17]), '#4a4468', '#4a4468'))
    w.append((np.array([c0 + (math.cos(a) * e1 + math.sin(a) * e2) * .055 + ax * .004 for a in A[:-1]]), '#e9e6f0', '#e9e6f0')); O['wheel'] = (w, V(.20, .36, .9)); f_ = []
    a0, a1, b0, b1 = V(.60, -.72, .87), V(.60, .72, .87), V(.28, -.64, 1.56), V(.28, .64, 1.56)
    for p, q in ((a0, b0), (b0, b1), (b1, a1)):
        u = pp.unit(q - p); n_ = pp.unit(np.cross(u, V(.86, 0, .5) if abs(u[1]) < .5 else V(1, 0, 0))) * .016; m_ = V(.03, 0, .012)
        for i in range(4): k0, k1 = i / 4., (i + 1) / 4.; P0, P1 = p + (q - p) * k0, p + (q - p) * k1; f_ += [(np.array([P0 - n_, P1 - n_, P1 + n_, P0 + n_]), '#e9e6f0', '#e9e6f0'), (np.array([P0 - n_ + m_, P1 - n_ + m_, P1 + n_ + m_, P0 + n_ + m_]), '#b9b4c8', '#b9b4c8')]
    O['frame'] = (f_, V(.44, 0, 1.15)); return O


CAB = None
MIR = (V(.245, .0, 1.455), .155, .050)                                                          # the mirror: middle, half width, half height; its face looks back, turned a little to the driver
def mirror_quad(o):
    c, w, h = MIR; n = pp.unit(V(-1, .16, -.05)); r = pp.unit(np.cross(n, V(0, 0, 1))); u = np.cross(r, n); return [o + c + r * a * w + u * b * h for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], n


def cab(s, x, y, f, driver=None, glass=None):
    """the car at (x, y); driver(s) draws whoever sits in it; glass = the picture in the mirror (RGB, W x H): its middle band is shown, turned round as a mirror does"""
    global CAB
    CAB = CAB or _cab(); cam = s.cam; bob = .012 * math.sin(f * .9) + .006 * math.sin(f * 2.3); o = V(x, y, bob); ref_ = V(x + DRV[0] + .04, y + DRV[1], 1.0); zd = float(cam.cam(ref_)[2]); dist = float(cam.cam(o + [0, 0, .7])[2])
    if dist < -2.4: return
    
    def layer(names, lwk=1.):
        c = Cel(W, H)
        for n in names: m, rf = CAB[n]; zz = max(.45, float(cam.cam(o + (rf if rf is not None else V(0, 0, .5)))[2])); _ink(c, m, o, cam, float(np.clip(cam.f / zz * .007, 1., 6)) * lwk)
        return c.layer()
    ex, ey = float(cam.eye[0] - x), float(cam.eye[1] - y); nr = dict(left=ey > .8, right=ey < -.8, front=ex > .6, tail=ex < -1., dash=ex > .45, wheel=ex > .3, frame=ex > .5, seatLb=ex < -.62, seatRb=ex < -.62)
    back_ = [n for n in (('tail', 'left', 'right', 'floor', 'seatL', 'seatR', 'seatLb', 'seatRb', 'wheel', 'dash', 'front', 'frame') if ex > 0 else ('front', 'left', 'right', 'floor', 'dash', 'frame', 'wheel', 'seatL', 'seatR', 'seatLb', 'seatRb', 'tail')) if not nr.get(n, False)]
    near_ = [n for n in ('seatRb', 'seatLb', 'wheel', 'dash', 'tail', 'front', 'left', 'right', 'frame') if nr[n]]; s.items.append((zd + .30, layer(back_))); q0, nrm = mirror_quad(o)
    if driver: driver(s)
    mi = None
    if (cam.eye - q0[0]) @ nrm > 0 and min(cam.cam(np.array(q0))[:, 2]) > .2:                     # we look into the mirror
        Q = cam.project(np.array(q0))[0].astype(f32); c = Cel(W, H); m = Q.mean(0); big = m + (Q - m) * [1.07, 1.20]; sz = float(np.hypot(*(Q[1] - Q[0]))); rr = lambda q, k: spl(np.array([p for i in range(4) for p in (q[i] + (q[i - 1] - q[i]) * k * (1 if i % 2 == 0 else 1), q[i] + (q[(i + 1) % 4] - q[i]) * k)]), True, n=4)
        R_ = lambda q: np.vstack([q[i] * (1 - .0) + 0 for i in range(4)]); c.line(np.array([cam.project(o + MIR[0] + V(.03, 0, .04))[0], cam.project(o + V(.29, 0, 1.56))[0]]), max(3, sz * .05), INK_, taper=(0, 0)); c.fill(big + (big - m) * [.03, .09], INK_); c.fill(big, '#3b3a52'); mi = c.layer()
        if glass is not None: h_ = int(W * MIR[2] / MIR[1]); y0 = H // 2 - h_ // 2; src = np.float32([(0, y0 + h_), (W, y0 + h_), (W, y0), (0, y0)]); M_ = cv2.getPerspectiveTransform(src, Q); G = cv2.warpPerspective(glass.astype(f32), M_, (W, H), flags=cv2.INTER_AREA); c2 = Cel(W, H); c2.fill(Q, '#ffffff'); a = c2.layer()[..., 3:]; mi = mi * (1 - a) + np.concatenate([G * a, a], -1)
        s.items.append((zd + .28 if ex < 0 else zd - .37, mi))
    else:
        c = Cel(W, H); q = [p + V(.03, 0, 0) for p in q0]
        if min(cam.cam(np.array(q))[:, 2]) > .2: Q = cam.project(np.array(q))[0]; m = Q.mean(0); c.fill(m + (Q - m) * 1.12, INK_); c.fill(Q, '#4a4468'); s.items.append((zd - .37 if nr['frame'] else zd + .28, c.layer()))
    near_ and s.items.append((zd - .35, layer(near_)))
    for a, b in ((-1.5, -.5), (-.5, .5), (.5, 1.5)): [s.seg(V(x + a, y + q, .35), V(x + b, y + q, .35), .42) for q in (-.5, 0, .5)]


DRIVE = P(lead='root', root=(0, 0, 0), pel=(-10, 0, 0), wst=(4, 0, 0), cst=(6, 0, 0), nck=(2, 0, 0), hed=(0, 0, 0), hL=(.10, .74, .30), hR=(.10, .74, .30), eL=(1, -.2, -.8), eR=(1, -.2, -.8), gL='fist', gR='fist', fL=(.07, .44, .16), fR=(.07, .44, .16), kL=(.25, .6, 1), kR=(.25, .6, 1), tL=(4, 24, 0), tR=(4, 24, 0))
def seat(F, **kw):
    """the driver's pose with the pelvis on the seat and both hands on the wheel"""
    p = P(DRIVE, **{k: v for k, v in kw.items()}); b = F.body; k = Skel(b, p, 0, 0, 0, 0.); p = P(p, root=(0, 0, (.60 - float(k.pel[2])) / 1.75))
    for _ in range(5):
        k = Skel(b, p, 0, 0, 0, 0.); q = {}
        for s_, sg in (('L', -1), ('R', 1)):
            L = np.linalg.norm(k.el[s_] - k.sh[s_]) + np.linalg.norm(k.wr[s_] - k.el[s_]); t = k.pel * [1, 1, 0] + V(sg * .165, .50, .92); d = (t - k.sh[s_]) / L; q['h' + s_] = (d[0] * sg, d[1], d[2])
        p = P(p, **q)
    return p


def _t(i):
    cv2.setNumThreads(1); t0 = time.time(); Street.XE1 = 150.; F = person(); M = national.__dict__.get('who', ar.who)('mbappe')
    C_ = [Camera3D((4.2, 1.2, .75), (0, 1.0, 1.05), 1650), Camera3D((9.5, .6, 1.5), (0, -.5, 1.3), 1600), Camera3D((4.1, -3.4, 1.5), (-.3, -1.5, .9), 1900), Camera3D((-1.15, -1.5, 1.50), (4, -1.5, 1.10), 1500), Camera3D((-.55, -1.35, 1.36), (.245, -1.6, 1.33), 3000), Camera3D((60, .4, 2.), (150, 0, 12.), 1500)][i]
    s = Street(C_, 0); eiffel(s); arc(s, 185.); furnish(s, C_.eye[0] - 60, C_.eye[0] + 70); sign30(s, -6., ROAD + .5); sign30(s, 12., -ROAD - .5, True); radar(s, -3.2, -ROAD + .0)
    cab(s, 0. if i else -60., -1.6, 0, lambda q: q.fighter(F, seat(F), DRV[0], -1.6 + DRV[1], 0, E_, 'calm'), np.ones((H, W, 3), f32) * .6); s.fighter(M, mirror(sprint(.1)), 0. if i == 0 else -5., 1.0, 0, E_, 'grin'); im = s.render(); print(i, '%.1f s' % (time.time() - t0), flush=True); return comp.to8(comp.finish(np.asarray(im, f32), 0, bloom=.20, vig=.11, grain=.004, soft=.07), 0)


if __name__ == '__main__':
    from duel import paris as me
    from duel.kimmich import person
    me.person = person; day(); me.day.im = day.im; os.makedirs('qa/duel', exist_ok=True); me._street; I = [int(q) for q in sys.argv[2:] if q.isdigit()] or list(range(6))
    with multiprocessing.get_context('fork').Pool(4) as p: R = p.map(me._t, I, chunksize=1)
    comp.save('qa/duel/paris.jpg', np.hstack([cv2.resize(q, (540, 960), interpolation=cv2.INTER_AREA) for q in R]), 90)
