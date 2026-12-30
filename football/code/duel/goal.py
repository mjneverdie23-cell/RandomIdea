"""GOAL: an 11.5 s football scene in the duel's style.  276 frames at 24 fps.  Goal line x = 0, attack along +X, metres.
  python -m duel.goal poses | sheet 0:276:12 | render"""
import os, sys, math, time, subprocess
os.environ.setdefault('NUMBA_NUM_THREADS', '1'); os.environ.setdefault('OMP_NUM_THREADS', '1')
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..')); sys.path.insert(0, ROOT); os.chdir(ROOT)
import numpy as np, cv2
from numba import njit
from jj import W, H, comp, kit
from jj.cam import Camera3D
from jj.ink import Cel
from jj.figure import P, POSES, mix_pose, seq
from jj.fig_pose import sprint, idle
from jj.paint import rgb, f32
from duel import paper as pp, stage as st
from duel.paper import V, unit
from duel.film import gold, burst, shot_move, ease, out
from duel.ronaldo import ronaldo, rival, keeper, ball, KICK
PI = math.pi; E_, W_ = -PI / 2, PI / 2                       # facing +X, facing -X
SHOTS = [('run', 0, 24), ('beat', 24, 54), ('facing', 78, 30), ('strike', 108, 18), ('save', 126, 36), ('siu', 162, 114)]; N = 276
C_ = lambda *h: np.array([rgb(q) for q in h], np.float32)
PAL = C_('#a9c94a', '#86b13d', '#4f7f3c', '#fbf6e4', '#4a74b8', '#2c4678', '#d9b48f', '#6a5a86', '#4a4272', '#f7cf9a')      # grass a, b, surround, line, seat, seat shade, concrete, roof, fascia, haze
SHIRT = C_('#d8333a', '#d8333a', '#f4ece0', '#f4ece0', '#2f8a58', '#33406e', '#e8b04a', '#6b4a5a', '#c9d4e8', '#a8283a'); SKIN = C_('#f3caa4', '#d9a27a', '#a8714e', '#7a4c38'); BOARD = C_('#c62f38', '#1f6b43', '#e6ad3e', '#26305c', '#f2ebdc', '#1f6b43')


@njit(cache=True, fastmath=True)
def _h(a, b, c):
    n = (int(a) * 374761393 + int(b) * 668265263 + int(c) * 2147483647) & 0xffffffff; n = ((n ^ (n >> 13)) * 1274126177) & 0xffffffff; return ((n ^ (n >> 16)) & 0xffffff) / 16777216.


@njit(cache=True, fastmath=True)
def _stadium(eye, R, fo, cx, cy, W, H, tm, jump, PAL, SHIRT, SKIN, BOARD, sky):
    im = np.empty((H, W, 3), np.float32); far = np.zeros((H, W), np.float32); SH, SW = sky.shape[:2]; D = (38., 38., 8., 113.)
    for j in range(H):
        for i in range(W):
            a, b = (i - cx) / fo, (j - cy) / fo; dx = R[2, 0] + a * R[0, 0] + b * R[1, 0]; dy = R[2, 1] + a * R[0, 1] + b * R[1, 1]; dz = R[2, 2] + a * R[0, 2] + b * R[1, 2]
            best = 1e9; kind = 0; side = 0
            if dz < -1e-6: best = -eye[2] / dz; kind = 1
            for s in range(4):
                if s == 0: o0, od = eye[1] - D[0], dy
                elif s == 1: o0, od = -eye[1] - D[1], -dy
                elif s == 2: o0, od = eye[0] - D[2], dx
                else: o0, od = -eye[0] - D[3], -dx
                if od < 1e-6: continue
                t = -o0 / od; z = eye[2] + t * dz
                if 0 < t < best and 0 <= z <= 1.3: best, kind, side = t, 2, s
                q = dz - .6 * od
                if abs(q) > 1e-9:
                    t = (1.3 + .6 * o0 - eye[2]) / q; o = o0 + t * od
                    if 0 < t < best and 0 <= o <= 22: best, kind, side = t, 3, s
                t = (24 - o0) / od; z = eye[2] + t * dz
                if 0 < t < best and 14.5 <= z <= 19: best, kind, side = t, 4, s
                q = dz - .72 * od
                if abs(q) > 1e-9:
                    t = (19 + .72 * (o0 - 24) - eye[2]) / q; o = o0 + t * od
                    if 0 < t < best and 24 <= o <= 42: best, kind, side = t, 5, s
                t = (20 - o0) / od; z = eye[2] + t * dz
                if 0 < t < best and 37 <= z <= 39.5: best, kind, side = t, 6, s
                if dz > 1e-6:
                    t = (37 - eye[2]) / dz; o = o0 + t * od
                    if 0 < t < best and 20 <= o <= 46: best, kind, side = t, 7, s
            t = best; r0, g0, b0 = 0., 0., 0.
            if kind == 0:
                az = math.atan2(dy, dx) - PI / 2; el = math.atan2(dz, math.hypot(dx, dy)); u = int(SW * .62 + az * 900) % (2 * SW); u = u if u < SW else 2 * SW - 1 - u; v = min(SH - 1, max(0, int(SH - 2 - el * 1300))); im[j, i, 0], im[j, i, 1], im[j, i, 2] = sky[v, u, 0], sky[v, u, 1], sky[v, u, 2]; far[j, i] = 1; continue
            x, y, z = eye[0] + t * dx, eye[1] + t * dy, eye[2] + t * dz
            if kind == 1:
                X = min(-x, 105 + x); ay = abs(y); inside = X >= 0 and ay <= 34; e = 1e9
                c = PAL[2] if not inside else PAL[int(math.floor(x / 5.5)) & 1]
                if X >= -.2 and ay <= 34.2:
                    e = min(abs(ay - 34), abs(X), abs(x + 52.5), abs(math.hypot(x + 52.5, y) - 9.15), math.hypot(X - 11, y))
                    if ay < 20.2: e = min(e, abs(X - 16.5))
                    if X < 16.5: e = min(e, abs(ay - 20.16))
                    if ay < 9.2: e = min(e, abs(X - 5.5))
                    if X < 5.5: e = min(e, abs(ay - 9.16))
                    if X > 16.5: e = min(e, abs(math.hypot(X - 11, y) - 9.15))
                aa = max(.012, t / fo * (1 + .35 / max(-dz, .02))); k = min(1., max(0., (.065 - e) / aa + .5)) * min(1., .16 / aa + .35)
                n = (_h(math.floor(x * 14), math.floor(y * 14), 3) - .5) * .11 * min(1., 7 / t) + (_h(math.floor(x * 2.2), math.floor(y * 2.2), 5) - .5) * .035
                ed = (y - (13 + .22 * (x + 20))) / max(.05, t / fo * 2); sh = min(1., max(0., ed)); sr, sg, sb = 1 - .46 * sh, 1 - .38 * sh, 1 - .10 * sh
                r0, g0, b0 = [(c[q] * (1 + n) * (1 - k) + PAL[3, q] * k) for q in range(3)]; r0 *= sr; g0 *= sg; b0 *= sb
            elif kind in (3, 5):
                l = x if side < 2 else y; o = (y if side == 0 else -y if side == 1 else x if side == 2 else -x) - D[side]; o = o if kind == 3 else o - 24; s = o / .85; r = math.floor(s); fr = s - r; ll = l / .62 + .5 * (int(r) & 1); c = math.floor(ll); fl = ll - c - .5; sd = side * 7 + kind; h1, h2, h3 = _h(r, c, sd), _h(r, c, sd + 50), _h(r, c, sd + 90); px = fo / t * .62
                m = (l + 700) % 15.
                if m < 1.1: k = .82 if fr < .5 else 1.; r0, g0, b0 = PAL[6, 0] * k, PAL[6, 1] * k, PAL[6, 2] * k
                else:
                    S_ = SHIRT[int(h2 * 9.99)]; K_ = SKIN[int(h3 * 3.99)]; v = fr * 1.3 - jump * .34 * max(0., math.sin(tm * 11 + h1 * 6.283)); r0, g0, b0 = PAL[5] if fr < .25 else PAL[4]
                    if h1 < .93:
                        if (fl / .20) ** 2 + ((v - .78) / .21) ** 2 < 1:
                            r0, g0, b0 = K_
                            if v > .84: r0, g0, b0 = .20 + .25 * h2, .13 + .16 * h2, .13 + .08 * h2
                        elif abs(fl) < .37 and v < .60: q = .80 if fl > .12 else 1.; r0, g0, b0 = S_[0] * q, S_[1] * q, S_[2] * q
                        elif jump > .3 and h3 < .7 and .27 < abs(fl) < .39 and v < 1.12: r0, g0, b0 = K_
                    k = min(1., max(0., (px - 2.5) / 5)); w = .62 * h1 + .2; r0 = r0 * k + (1 - k) * (PAL[4, 0] * (1 - w) * .8 + S_[0] * w); g0 = g0 * k + (1 - k) * (PAL[4, 1] * (1 - w) * .8 + S_[1] * w); b0 = b0 * k + (1 - k) * (PAL[4, 2] * (1 - w) * .8 + S_[2] * w)
                lit = 1.0 if kind == 3 else .90
                if side == 2: lit *= .92
                r0 *= lit * 1.04; g0 *= lit * .95; b0 *= lit * 1.02
            elif kind == 2:
                l = x if side < 2 else y; q = (l + 900 + z * .8) / 7.; B_ = BOARD[int(math.floor(q)) % 6]; d = 1. if (q - math.floor(q)) < .8 else .82; r0, g0, b0 = B_[0] * d, B_[1] * d, B_[2] * d
                if z > 1.2 or z < .1: r0, g0, b0 = .16, .13, .20
            else: r0, g0, b0 = PAL[8] if kind == 4 else PAL[7]
            if kind > 1:
                k = 1 - math.exp(-t / 520.); r0 += (PAL[9, 0] - r0) * k; g0 += (PAL[9, 1] - g0) * k; b0 += (PAL[9, 2] - b0) * k; far[j, i] = 1
            im[j, i, 0], im[j, i, 1], im[j, i, 2] = r0, g0, b0
    return im, far


class Pitch:
    """one frame: the ground and stands, then shadows, then things sorted by depth"""
    def __init__(s, cam, f, jump=0., dof=2.6):
        s.cam, s.f = cam, f; im, far = _stadium(cam.eye, cam.R, cam.f, cam.cx, cam.cy, W, H, f / 24., jump, PAL, SHIRT, SKIN, BOARD, st.sky('sunset')); k = cv2.GaussianBlur(far, (0, 0), 1.2)[..., None]; s.im = (im * (1 - k) + cv2.GaussianBlur(im, (0, 0), dof) * k).astype(f32); s.items = []; s.mask = np.zeros((H, W), np.uint8)

    def seg(s, a, b, r):
        g = np.array([.95, .55]); A, B = [np.array([p[0] + g[0] * p[2], p[1] + g[1] * p[2], .0]) for p in (a, b)]; q = s.cam.clip_seg(A, B)
        if q is None or np.abs(q).max() > 9000: return
        w = float(s.cam.scale((A + B) / 2)) * r * 1.1; cv2.line(s.mask, tuple(int(v * 8) for v in q[0]), tuple(int(v * 8) for v in q[1]), 255, max(1, int(w)), cv2.LINE_AA, 3)

    def fighter(s, F, pose, x, y, z=0., h=0., mood='firm', look=(0, 0), smear=None, **ex):
        F.pose(pose).place(x, y, z, h); L = F.draw(s.cam, s.f, light=(-.5, .7, .45), rim=dict(dir=(.5, .5, -.55), col='#ffd890', thr=.55, amt=.8), pal=dict(mul='#fff2e2', shmul='#cdb0cc'), expr=dict(mood=mood, look=look, **ex)); k = F.sk
        for q in 'LR':
            for a, b, r in ((k.hip[q], k.kn[q], .17), (k.kn[q], k.an[q], .11), (k.sh[q], k.el[q], .10), (k.el[q], k.wr[q], .08)): s.seg(a, b, r)
        s.seg(k.pel, k.chest, .34); s.seg(k.neck, k.head, .20)
        if smear is not None: L = L + smear * (1 - L[..., 3:])
        s.items.append((float(s.cam.cam(k.pel)[2]), L)); return F

    def ball(s, p, rot, r=.125, front=0.):
        p = np.asarray(p, float); z = float(s.cam.cam(p)[2])
        if z < .3: return
        c = Cel(W, H); pp.paint(c, pp.move(ball(r, pp.rot((0, 1, 0), rot) @ pp.rot((.4, .2, 1), .6)), None, p), s.cam, sun=(-.35, -.55, .75), lw=float(np.clip(s.cam.scale(p) * .006, .8, 4)), lit=(1., .98, .95), shade=(.74, .62, .74)); s.items.append((z - front, c.layer())); s.seg(p - V(.05, 0, 0), p + V(.05, 0, 0), .2)

    def goal(s, hit=None, amt=0.):
        c = np.zeros((H, W), np.uint8); cam = s.cam
        def B(y, z): return V(1.1 + .9 * (1 - z / 2.44) + (amt * math.exp(-((y - hit[0]) ** 2 + (z - hit[1]) ** 2) / .9) if hit is not None else 0), y, z)
        L = [[B(y, z) for z in np.linspace(0, 2.44, 13)] + [V(0, y, 2.44)] for y in np.linspace(-3.66, 3.66, 42)] + [[B(y, z) for y in np.linspace(-3.66, 3.66, 40)] for z in np.linspace(0, 2.44, 15)] + [[V(x, -3.66, 2.44), V(x, 3.66, 2.44)] for x in np.linspace(0, 1.1, 6)]
        for y in (-3.66, 3.66): L += [[V(0, y, z), B(y, z)] for z in np.linspace(0, 2.44, 15)] + [[V(x, y, 0), V(x * .55, y, 2.44)] for x in np.linspace(0, 2., 10)]
        lw = 1 if cam.scale(V(1, 0, 1)) < 190 else 2
        for l in L:
            q, z = cam.project(np.array(l))
            if z.min() > .3: cv2.polylines(c, [np.round(q * 8).astype(np.int32)], False, 255, lw, cv2.LINE_AA, 3)
        a = (c.astype(f32) / 255 * (.62 if lw > 1 else .42))[..., None]; s.im = s.im * (1 - a) + rgb('#fffaf0') * a; g = Cel(W, H)
        for a, b in ((V(0, -3.66, 0), V(0, -3.66, 2.5)), (V(0, 3.66, 0), V(0, 3.66, 2.5)), (V(0, -3.72, 2.44), V(0, 3.72, 2.44))):
            q = cam.clip_seg(a, b)
            if q is None: continue
            d = unit(q[1] - q[0]); n = np.array([-d[1], d[0]]); w = np.array([cam.scale(a), cam.scale(b)]) * .06; Q = lambda k, e=0.: np.array([q[0] + n * (w[0] * k + e), q[1] + n * (w[1] * k + e), q[1] - n * (w[1] * k + e), q[0] - n * (w[0] * k + e)]); g.fill(Q(1, 2.2), '#3a2634'); g.fill(Q(1), '#fffdf6'); g.fill(np.array([Q(1)[3], Q(1)[2], q[1] - n * w[1] * .2, q[0] - n * w[0] * .2]), '#cdbfd4')
        s.im = comp.over(s.im.astype(f32), g.layer())

    def render(s, under=None):
        if under is not None: s.im = comp.over(s.im, under)
        m = cv2.GaussianBlur(s.mask, (0, 0), 1.6).astype(f32)[..., None] / 255; s.im = s.im * (1 - m * np.array([.52, .44, .20], f32)); im = s.im
        for _z, L in sorted(s.items, key=lambda q: -q[0]): im = comp.over(im.astype(f32), L)
        return im.astype(f32)


# ---- poses
SP = dict(gL='splay', gR='splay')
SIU = P(POSES['contra'], pel=(-6, 0, 0), wst=(-6, 0, 0), cst=(-10, 0, 0), nck=(4, 0, 0), hed=(8, 0, 0), hL=(.56, -.26, -.72), hR=(.56, -.26, -.72), eL=(.6, -1, 0), eR=(.6, -1, 0), gL='flat', gR='flat', fL=(.24, .02, .043), fR=(.24, -.02, .043))
JUMP = P(SIU, cst=(-8, 0, 0), hL=(.50, .10, .62), hR=(.16, .20, .95), gL='splay', gR='fist', fL=(.12, -.10, .10), fR=(.12, .04, .16)); LANDS = P(SIU, root=(0, 0, -.07), cst=(4, 0, 0), hed=(4, 0, 0), hL=(.40, .30, -.40), hR=(.40, .30, -.40))
READY = P(POSES['contra'], root=(0, 0, -.09), pel=(18, 0, 0), wst=(8, 0, 0), cst=(6, 0, 0), nck=(-14, 0, 0), hed=(-12, 0, 0), hL=(.52, .42, -.28), hR=(.52, .42, -.28), eL=(1, -.3, -.4), eR=(1, -.3, -.4), fL=(.20, .02, .043), fR=(.20, -.02, .043), **SP)
CROUCH = P(READY, root=(.05, 0, -.15), pel=(20, 24, 0), hL=(.20, .40, .10), hR=(.60, .30, .30))
DIVE = P(lead='root', root=(.06, 0, -.02), pel=(4, 66, 0), wst=(-4, 8, 0), cst=(-4, 8, 0), nck=(-4, -10, 0), hed=(-4, -8, 0), hL=(-.06, .22, .95), hR=(.16, .18, .96), eL=(1, 0, .2), eR=(1, 0, .2), fL=(.46, -.04, .46), fR=(-.40, .16, .24), **SP)


def poses():
    from duel.ronaldo import shot
    A, B, K = ronaldo(shorts='kitgreen'), rival(), keeper(); g = [shot(A, SIU, PI, w=700, expr=dict(mood='shout')), shot(A, JUMP, 0., w=560), shot(A, sprint(.1), -PI * .5 - .4, w=700), shot(B, 'slide', W_ + .5, w=760), shot(K, READY, PI, w=640), shot(K, CROUCH, PI, w=640), shot(K, DIVE, PI, w=1300)]
    comp.save('qa/duel/poses.jpg', cv2.resize(comp.to8(np.hstack(g), 0), None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA), 90)


# ---- shots
RED = dict(shorts='kitgreen')
rx = lambda F: -34 + .27 * F                                                       # Ronaldo's run, by film frame
ry = lambda F: -.55 + 1.75 * ease((F - 40) / 13.) - .9 * ease((F - 62) / 22.)
def rh(F): return E_ + math.atan2(ry(F + 1) - ry(F - 1), .54)
def dribble(F): b = abs(math.sin(F * PI / 10.)); return V(rx(F) + .62 + .42 * b, ry(F + 3) + .02, .125)
def runner(s, A, F, mood='firm'): s.fighter(A, sprint(rx(F) / 3.3), rx(F), ry(F), 0, rh(F), mood); s.ball(dribble(F), rx(F) / .125)


def dust(s, x, y, t, n=16, seed=0, dirx=0., k=1.):
    """turf kicked up"""
    if not 0 <= t < .7: return
    r = np.random.default_rng(seed); c = Cel(W, H)
    for i in range(n):
        a = r.uniform(0, 6.28); v = r.uniform(1.2, 3.8) * k; p = V(x + (math.cos(a) * .8 + dirx) * t * r.uniform(.4, 1.2), y + math.sin(a) * t, max(.01, v * t - 6 * t * t)); q, z = s.cam.project(p[None]); w = float(s.cam.f / max(z[0], .3)) * r.uniform(.012, .035)
        if z[0] > .3: b = np.sort(r.uniform(0, 6.28, 4)) + t * 9; c.fill(np.c_[q[0, 0] + np.cos(b) * w, q[0, 1] + np.sin(b) * w], '#6f9a38' if i % 3 else '#5a4030')
    s.items.append((float(s.cam.cam(V(x, y, 0))[2]) - .4, c.layer()))


def speed(im, f, amt=.4, n=26, box=None):
    c = Cel(W, H); kit.speed_lines(c, 0, n=n, w=4, L=(300, 1100), col='#fff6dc', seed=f, box=box or (0, 0, W, H)); return comp.over(im, c.layer() * amt)


def run(f):
    x, y = rx(f), ry(f); cam = Camera3D((x + 4.3 - .02 * f, y - 1.9, .55), (x + .3, y + .1, 1.02), 1500); s = Pitch(cam, f, .25); runner(s, ronaldo(**RED), f); im = s.render(); q = cam.project(V(x, y, 1.1)[None])[0][0]; im = burst(im, q[0], q[1], 700, 46, '#fff6dc', f // 2, 5, .5); return shot_move(im, f, 2., 1.03, seed=1)


def beat(f):
    F = f + 24; x = rx(F); cam = Camera3D((x + 1.5 - .02 * f, -7.4, 1.0), (x + 1.15 - .02 * f, 0, 1.08), 1880); s = Pitch(cam, F, .25); B = rival(); dx = float(np.interp(F, [24, 40, 46, 62, 80], [-16.2, -19.6, -20.9, -22.9, -23.3])); slide = F >= 41
    s.fighter(B, seq(F, [(24, sprint(-dx / 3.1), 'hold'), (38, sprint(-dx / 3.1), 'in'), (43, 'slide', 'hold')]) if F >= 38 else sprint(-dx / 3.1), dx, -.75, 0, W_ + .12, 'shout' if F < 58 else 'sad'); runner(s, ronaldo(**RED), F, 'firm' if F < 60 else 'grin')
    for j in range(43, 60, 3): dust(s, float(np.interp(j, [40, 46, 62], [-19.6, -20.9, -22.9])) - .5, -.9, (F - j) / 24., 14, j, -1.6)
    im = s.render(); im = speed(im, F, .38, 24, (0, 0, W, int(s.cam.cy)))
    if 45 <= F < 49: q = cam.project(dribble(F)[None])[0][0]; im = burst(im, q[0], q[1], 260, 40, '#fff6dc', F, 7, .7)
    return shot_move(im, f, 2.5, 1.03, seed=2)


def facing(f):
    F = f + 78; x, y = rx(F) + .06 * f * 0, ry(F); cam = Camera3D((x - 3.9, y - 1.55 + .012 * f, 1.62), (0, .25, 1.0), 1420 + 7 * f); s = Pitch(cam, F, .3); s.goal(); K = keeper(); s.fighter(K, idle(READY, f * 3, 1.5), -.5 - .055 * f, .12 * math.sin(f * .5), 0, W_, 'firm'); runner(s, ronaldo(**RED), F); im = s.render(); q = cam.project(V(-1, 0, 1.)[None])[0][0]; return shot_move(burst(im, q[0], q[1], 640, 40, '#fff6dc', f // 2, 5, .45 * ease(f / 20.)), f, 2.5, 1.03, seed=3)


HIT = 8; SX = -11.6; SWING = P(POSES['kick_wind']); THRU = P(KICK)
def strike(f):
    cam = Camera3D((SX + 1.5, -3.5, .42), (SX + .55, 0, .98), 1420); s = Pitch(cam, f + 108, .3, 3.4); A = ronaldo(**RED); A.anim(lambda q: dict(pose=seq(q, [(-2, SWING, 'hold'), (5, SWING, 'in'), (8, THRU, 'hold'), (13, THRU, 'io'), (19, 'contra', 'hold')]), x=SX - .25 + .03 * min(q, 8), y=0, heading=E_ - .28)); A.at(f); k = A.state(f) if hasattr(A, 'state') else None
    pose = seq(f, [(-2, SWING, 'hold'), (5, SWING, 'in'), (8, THRU, 'hold'), (13, THRU, 'io'), (19, 'contra', 'hold')]); sm = A.smear(cam, 5, 8, 'legR') if f in (7, 8, 9) else None; A.fn = None; s.fighter(A, pose, SX - .25 + .03 * min(f, 8), 0, 0, E_ - .28, 'firm' if f < 6 else 'shout', smear=sm); b0 = V(SX + .62, -.12, .13); u = max(0, f - HIT); b = b0 + V(.62, .02, .16) * u; s.ball(b, f * .5, front=.5); dust(s, b0[0], b0[1], (f - HIT) / 24., 26, 3, 2.5, 1.2); q0, q1 = cam.project(np.array([b0, b]))[0]; im = s.render()
    if u: im = burst(comp.glow(im, q0[0], q0[1], 420, '#ffcf6a', .55 * math.exp(-u * .4)), q0[0], q0[1], 260, 60, '#fff6dc', f, 9, .8 * math.exp(-u * .15))
    if f in (HIT, HIT + 1): im = burst(gold(im, f - HIT), q0[0], q0[1], 130, 90, '#fff7e4' if f > HIT else '#1c0d18', f, 12)
    return shot_move(im, f, 14 * math.exp(-u * .3) if u else 1, 1.05, seed=4)


NET = V(1.75, 2.95, 1.86)
def shotpath(f): return V(-9.2, .1, .55) * (1 - f / 17.) + V(0, 2.82, 2.02) * f / 17. + V(0, 0, .55 * math.sin(PI * f / 17.)) if f < 17 else V(0, 2.82, 2.02) * (1 - (f - 17) / 4.) + NET * (f - 17) / 4. if f < 21 else NET + V(-.25 * out((f - 21) / 10.), 0, max(-1.72, -.0052 * (f - 21) ** 2 * 1.6))
def save(f):
    cam = Camera3D((-9.8 + .02 * f, 2.3, 1.15), (0, .9 + .75 * ease(f / 18.), 1.38), 1760 + 5 * f); s = Pitch(cam, f + 126, .3 + .7 * ease((f - 20) / 4.)); s.goal((NET[1], NET[2]), .75 * (math.sin(min(1, (f - 19) / 3.) * PI / 2) * math.exp(-max(0, f - 22) * .10) if f > 19 else 0)); K = keeper(); g = min(1., max(0, f - 8) / 13.)
    ky = float(np.interp(f, [0, 8, 12, 18, 24, 30, 36], [0, .03, .18, .72, 1.25, 1.5, 1.55])); kz = float(np.interp(f, [0, 12, 17, 21, 30], [0, 0, .30, .34, -.42])); s.fighter(K, seq(f, [(0, READY, 'hold'), (7, READY, 'io'), (12, CROUCH, 'in'), (19, DIVE, 'hold')]), -1.0, ky, kz, W_, 'firm' if f < 9 else 'shout', look=(0, .3)); b = shotpath(f); s.ball(b, f * .6); im = s.render()
    if f < 24:
        pt = [cam.project(shotpath(max(0, f - i * .8))[None])[0][0] for i in range(9)]; c = Cel(W, H); w = float(cam.scale(b)) * .11
        if f > 1: c.line(np.array(pt), w * 1.7, '#ffc552', taper=(.05, .95)); c.line(np.array(pt), w * .9, '#fffbe6', taper=(.05, .95))
        im0 = im; im = comp.over(im, c.layer() * .75); bl = [l for _z, l in s.items][-1]; im = comp.over(im, bl)
    if f in (17, 18): q = cam.project(b[None])[0][0]; im = burst(im, q[0], q[1], 120, 50, '#fff6dc', f, 9, .8)
    if 20 <= f < 26: q = cam.project(NET[None])[0][0]; im = burst(comp.glow(im, q[0], q[1], 520, '#ffd67a', .6 * (1 - (f - 20) / 6.)), q[0], q[1], 210, 60, '#fff6dc', f, 10, .8)
    return shot_move(im, f, 9 * math.exp(-(f - 20) * .25) if f >= 20 else 1.5, 1.04, seed=5)


GL = dict(S=(.66, [[(.64, .84), (.50, 1), (.16, 1), (0, .84), (0, .66), (.14, .54), (.50, .46), (.64, .34), (.64, .16), (.48, 0), (.14, 0), (0, .16)]]), I=(.0, [[(0, 0), (0, 1)]]), U=(.66, [[(0, 1), (0, .2), (.18, 0), (.48, 0), (.66, .2), (.66, 1)]])); GL['!'] = (.0, [[(0, 1), (0, .36)], [(0, .07), (0, 0)]])


def shout(t, h=520, w=92, base=690, cx=W / 2, hx=378):
    """SIUUU! in folded paper strips, letters landing one after another"""
    tx = 'SIUUU!'; gap = .36; x = 0; pos = []
    for ch in tx: pos.append(x); x += GL[ch][0] + gap
    x -= gap; c = Cel(W, H)
    for ph in (0, 1):
        for i, ch in enumerate(tx):
            u = out((t - i * 1.6) / 5., 3)
            if t < i * 1.6: continue
            k = 1 + .5 * (1 - u); wob = 5 * math.sin(t * 1.9 + i * 2) if t > 12 else 0
            for l in GL[ch][1]:
                p = np.array(l, float); p = np.c_[cx + (p[:, 0] + pos[i] - x / 2) * hx, base - (p[:, 1] - .5) * h * k - .5 * h + wob]
                for m in range(len(p) - 1):
                    a, b = p[m], p[m + 1]; d = unit(b - a); o = np.array([-d[1], d[0]]); hw = w / 2 + (11 if ph == 0 else 0); a, b = a - d * hw * .62, b + d * hw * .62; c.fill(np.array([a + o * hw, b + o * hw, b - o * hw, a - o * hw]), '#4a1428' if ph == 0 else ('#ffd05a' if m % 2 else '#ffdf7e') if ch != '!' else '#f0584a')
                    if ph: c.fill(np.array([a, b, b - o * hw, a - o * hw]), ('#f2b23e' if m % 2 else '#f7c052') if ch != '!' else '#cf2b32')
    return c.layer()


def siu_move(f, land, way=((1.9, -3.9), (0., -1.7)), side=1):
    """the Siuuu, measured from the spot where he lands (x to the right, y away from the camera).  He runs away from us, takes off 20 frames
    before `land`, turns HALF way round (180 degrees, never a full turn) with the arms up, and lands facing us with the arms thrown down.
    way: where the run starts and where it straightens out; None = from standing, back to us.  side = -1 mirrors the run  ->  pose, x, y, height, heading"""
    a = land - 20; t = max(0., min(1., (f - a) / 20.)); x, y, h, run_ = 0., 0., 0., P(LANDS)
    if way:
        u = np.linspace(0, 1, 80)[:, None]; A, B, C_ = (np.array(q, float) * [side, 1] for q in (*way, (0., -.55))); K = (1 - u) ** 2 * A + 2 * u * (1 - u) * B + u ** 2 * C_
        d = np.diff(K, axis=0); L = np.r_[0, np.cumsum(np.hypot(*d.T))]; q = L[-1] * max(0., min(1., f / a)); x, y = (float(np.interp(q, L, K[:, i])) for i in (0, 1)); k = min(78, int(np.searchsorted(L, q))); h = math.atan2(-d[k, 0], d[k, 1]) if f < a else 0.; run_ = P(sprint(q / 3.1)); y *= 1 - t
    if f >= a: h = -PI * ease((f - a) / 16.)
    if f < a - 4: return run_, x, y, 0., h
    pose = idle(SIU, f * 2, 1.6) if f > land + 5 else seq(f, [(a - 4, run_, 'io'), (a, P(LANDS, hL=(.3, -.3, -.5), hR=(.3, -.3, -.5)), 'out'), (a + 6, JUMP, 'hold'), (a + 14, JUMP, 'in'), (land, LANDS, 'out'), (land + 5, SIU, 'hold')])
    return pose, x, y, 4. * t * (1 - t), h


LAND = 54
def siu(f):
    cxx = -7.; near = 1 - ease(f / 32.); cam = Camera3D((cxx - .35 + .004 * f, -5.3 - 2.6 * near + .5 * ease((f - LAND) / 50.), .80 + .35 * near), (cxx, 0, 1.32 - .26 * near - .14 * ease((f - LAND + 2) / 6.) + .40 * (math.sin(min(1, max(0, (f - 32) / 22.)) * PI))), 1560 + 420 * ease((f - LAND + 2) / 6.)); s = Pitch(cam, f + 162, 1.); A = ronaldo(**RED)
    pose, x, y, z, h = siu_move(f, LAND, ((2.1, -4.6), (0, -2.0)))
    s.fighter(A, pose, cxx + x, y, z, h, 'grin' if f < 34 else 'shout'); dust(s, cxx - .4, y, (f - LAND) / 24., 26, 2, 0, 1.); dust(s, cxx + .4, y, (f - LAND) / 24., 26, 5, 0, 1.); u = f - LAND; under = shout(u - 1) if u >= 1 else None; im = s.render(under)
    if u >= 0:
        q = cam.project(V(cxx, 0, .05)[None])[0][0]; im = burst(im, W / 2, H * .55, 760, 60, '#fff6dc', f // 2, 7, .75 * math.exp(-u * .02)); c = Cel(W, H); r = np.random.default_rng(8)
        for i in range(120):                                                      # paper confetti
            x0, sp_, a = r.uniform(-60, W + 60), r.uniform(5, 13), r.uniform(0, 6.28); yy = -r.uniform(20, 900) + sp_ * u * 1.6
            if -20 < yy < H + 20: w = r.uniform(7, 17); b = a + u * r.uniform(.1, .35); e = np.array([math.cos(b), math.sin(b)]) * w; g = np.array([-e[1], e[0]]) * .7 * math.cos(u * .3 + a); p = np.array([x0 + 26 * math.sin(u * .12 + a), yy]); c.fill(np.array([p - e - g, p + e - g, p + e + g, p - e + g]), ('#f0584a', '#fff6e6', '#2f8a58', '#ffd05a')[i % 4])
        im = comp.over(im, c.layer())
    if u in (0, 1): im = burst(gold(im, u), W / 2, H * .6, 330, 90, '#fff7e4' if u else '#1c0d18', f, 12)
    return shot_move(im, f, 15 * math.exp(-u * .16) if u >= 0 else 2, 1.04, seed=6)


FN = dict(run=run, beat=beat, facing=facing, strike=strike, save=save, siu=siu)


def frame(F):
    n, a, _l = next(q for q in SHOTS if q[1] <= F < q[1] + q[2]); return comp.to8(comp.finish(np.asarray(FN[n](F - a), np.float32), F, bloom=.20, vig=.12, grain=.010, soft=.08), F)


def _one(F):
    cv2.setNumThreads(1); t = time.time()
    try: return F, frame(F), time.time() - t
    except Exception:
        import traceback; return F, traceback.format_exc(), 0


if __name__ == '__main__':
    from multiprocessing import Pool
    from duel import likeness
    mode, a = sys.argv[1], sys.argv[2:]; os.makedirs('qa/duel', exist_ok=True); st.sky('sunset')
    if mode == 'poses': poses()
    elif mode == 'sheet':
        fr = sorted({q for t in a for q in (range(*map(int, t.split(':'))) if ':' in t else [int(t)])}); ims = []; Pitch(Camera3D((0, -5, 1), (0, 0, 1), 1500), 0)
        with Pool(4) as p:
            for F, im, t in p.imap(_one, fr, chunksize=1):
                if isinstance(im, str): print(F, im[-600:]); im = np.zeros((H, W, 3), np.uint8)
                q = cv2.resize(im, (640, 360), interpolation=cv2.INTER_AREA); cv2.putText(q, f'{F} {t:.1f}s', (8, 350), 0, .5, (255, 255, 0), 1); ims.append(q)
        while len(ims) % 3: ims.append(ims[0] * 0)
        comp.save('qa/duel/sheet.jpg', np.vstack([np.hstack(ims[i:i + 3]) for i in range(0, len(ims), 3)]), 88)
    else:
        A0, B0 = map(int, a[0].split(':')) if a else (0, N); dst = a[1] if len(a) > 1 else 'out/goal.mkv'; Pitch(Camera3D((0, -5, 1), (0, 0, 1), 1500), 0); t0 = time.time(); bad = []
        pr = subprocess.Popen(['.mm/env/bin/ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '24', '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '8', '-pix_fmt', 'yuv444p', dst], stdin=subprocess.PIPE)
        with Pool(4) as p:
            for F, im, t in p.imap(_one, range(A0, B0), chunksize=2):
                if isinstance(im, str): bad.append(F); print(F, im[-500:], flush=True); im = np.zeros((H, W, 3), np.uint8)
                pr.stdin.write(im.tobytes())
                if F % 48 == 47: print(F + 1, '%.0fs' % (time.time() - t0), flush=True)
        pr.stdin.close(); pr.wait(); print('done', '%.0fs' % (time.time() - t0), 'bad frames:', bad or 'none')
