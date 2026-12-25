"""PAPER / BELL: the cut.  160 BPM, 24 fps, 9 frames a beat, 36 a bar; 480 frames = 20 s.
  python -m duel.film still 30 120 ...   finished stills -> qa/duel/     python -m duel.film sheet 0:468:12     python -m duel.film render [--jobs 4]"""
import sys, os, math, time, subprocess
os.environ.setdefault('NUMBA_NUM_THREADS', '1'); os.environ.setdefault('OMP_NUM_THREADS', '1')
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..')); sys.path.insert(0, ROOT); os.chdir(ROOT)
import numpy as np, cv2
from jj import W, H, comp, kit
from jj.comp import lerp_keys
from jj.ink import Cel
from jj.cam import Camera3D
from jj.figure import P, POSES, mix_pose, seq
from jj.fx_flash import distort_ring
from jj.fig_pose import idle
from duel import paper as pp, stage as st
from duel.paper import V, unit
from duel.stage import Sc, corin, tamsin, ring3, light, lanterns, halo

L_, R_ = -math.pi / 2, math.pi / 2                                                     # Tamsin looks along +X, Corin along -X
N = 480
SHOTS = [('face_off', 0, 60), ('bell', 60, 18), ('fold', 78, 18), ('flock', 96, 48), ('hush', 144, 36), ('slam', 180, 12), ('fox', 192, 42), ('leap', 234, 18), ('blows', 252, 18), ('skid', 270, 18), ('giant', 288, 54), ('smile', 342, 18), ('charge', 360, 12), ('strike', 372, 12), ('unfold', 384, 48), ('after', 432, 48)]
ease = lambda t: (lambda u: u * u * (3 - 2 * u))(min(max(t, 0.), 1.))
out = lambda t, p=2.5: 1 - (1 - min(max(t, 0.), 1.)) ** p

# ------------------------------------------------------------------ poses of these two
_ = POSES
LOW = P(_['contra'], hR=(.20, .16, -.90), gR='hold', wR=(-10, 0, 0))
RAISE = P(_['stand'], pel=(-2, 2, -6), cst=(-6, -2, -8), nck=(4, 0, 10), hed=(-2, 0, 8), hR=(.22, .52, .52), eR=(1, .1, -.8), gR='hold', hL=(.18, .02, -.95), fL=(.07, .04, .043), fR=(.10, -.05, .043))
WINDB = P(_['punch_wind'], gR='hold', hR=(.30, -.56, .46)); HITB = P(_['punch_hit'], gR='hold')
OVER = P(_['leap'], gR='hold', hR=(.12, -.34, .86), hL=(.42, .52, .30)); DOWN = P(_['dive_punch'], gR='hold')
HOLDS = P(_['stand'], pel=(2, 0, 4), cst=(4, 0, 4), nck=(10, 0, 0), hed=(8, 0, 0), hL=(-.10, .56, -.16), hR=(-.10, .56, -.16), eL=(1, -.2, -.6), eR=(1, -.2, -.6), gL='soft', gR='soft', wL=(60, -20, 0), wR=(60, -20, 0), fL=(.07, .03, .043))
CALL = P(_['stand'], root=(0, .02, -.02), pel=(-8, 0, 0), wst=(-8, 0, 0), cst=(-14, 0, 0), nck=(-8, 0, 0), hed=(-10, 0, 0), hL=(.46, .12, .86), hR=(.46, .12, .86), eL=(1, -.1, 0), eR=(1, -.1, 0), gL='splay', gR='splay', fL=(.12, .05, .043), fR=(.12, -.05, .043))
FLING = P(_['palm'], gR='splay', hR=(.06, .92, .30)); THROW_W = P(_['punch_wind'], gR='flat', gL='flat')


def sheets(s, n, seed, f, box=((-8, 8), (-2, 6), (.5, 5)), size=.24, lw=2., drift=(.5, 0, -.25), k=1.):
    r = np.random.default_rng(seed); M = []; t = f / 24.
    for i in range(n):
        p = np.array([r.uniform(*b) for b in box]); q = r.uniform(0, 6.28); p = p + np.array(drift) * t * r.uniform(.6, 1.4) + V(.3 * math.sin(t * 2 + q), 0, .12 * math.sin(t * 3 + q)); M += pp.move(pp.sheet(size * r.uniform(.7, 1.2), .15), pp.rot(r.normal(0, 1, 3), t * r.uniform(1, 3) * k + q), p)
    return s.mesh(M, 0, 0, lw)


def tower(s, x=-62., y=95., h=17., lean=.10):
    """half-sunk bell tower far out on the flat"""
    c = Cel(W, H); q = lambda a, z: s.cam.project(np.array([[x + a + lean * z, y, z]]))[0][0]; col = '#b06f8e' if s.look == 'sunset' and not s.dark else '#372f68'; sh = '#94587f' if s.look == 'sunset' and not s.dark else '#2b2558'
    c.fill(np.array([q(-2.6, 0), q(-2.2, h * .72), q(2.2, h * .72), q(2.6, 0)]), col); c.fill(np.array([q(.7, 0), q(.6, h * .72), q(2.2, h * .72), q(2.6, 0)]), sh); c.fill(np.array([q(-2.9, h * .72), q(-2.9, h * .76), q(2.9, h * .76), q(2.9, h * .72)]), sh)
    for a in (-2.2, 1.4): c.fill(np.array([q(a, h * .76), q(a, h * .93), q(a + .8, h * .93), q(a + .8, h * .76)]), col)
    c.fill(np.array([q(-2.9, h * .93), q(0, h * 1.18), q(2.9, h * .93)]), sh); c.fill(np.array([q(-.7, h * .80), q(-.45, h * .90), q(.45, h * .90), q(.7, h * .80)]), sh); return s.add(c.layer(), x, y)


def shot_move(im, f, amp=0., zoom=1.02, cx=0., cy=0., seed=0, rot=0.):
    dx, dy = (kit.shake(f, amp, seed) if amp > 0 else (0., 0.))[:2]; z = max(zoom, 1 + 2.2 * abs(dx) / W + .002, 1 + 2.2 * abs(dy) / H + .002) if amp > 0 else zoom; return comp.cam2d(im, W / 2 + dx + cx, H / 2 + dy + cy, z, rot)


def gold(im, mode=0):
    """impact drawing: the finished picture cut to ink, paper and one gold"""
    l = np.clip(comp.lum(im) if hasattr(comp, 'lum') else im @ np.array([.3, .59, .11], np.float32), 0, 1); l = cv2.GaussianBlur(l, (0, 0), 1.2); a, b, c = (comp.rgb(q) if hasattr(comp, 'rgb') else st.rgb(q) for q in ('#1c0d18', '#fff7e4', '#ffb52e'))
    lo, hi = np.percentile(l, 30), np.percentile(l, 72); m1 = np.clip((l - lo) / .02 + .5, 0, 1)[..., None]; m2 = np.clip((l - hi) / .02 + .5, 0, 1)[..., None]
    o = (a * (1 - m1) + c * m1) * (1 - m2) + b * m2 if not mode else (b * (1 - m1) + c * m1) * (1 - m2) + a * m2; return o.astype(np.float32)


def burst(im, cx, cy, r0=120, n=120, col='#fff6da', seed=0, w=9., alpha=1., ry=.8):
    c = Cel(W, H); kit.focus_lines(c, cx, cy, r0, n=n, w=w, col=col, seed=seed, ry=ry); return comp.over(im, c.layer() * alpha)


# ------------------------------------------------------------------ 1  the flat, two people
def face_off(f):
    cam = Camera3D((0, -16, 1.1), (0, 0, 2.4), 1800); g = f // 2 * 2; s = Sc(cam, g); tower(s); A, B = corin(), tamsin()
    sheets(s, 9, 3, f, box=((-7, 5), (-1, 5), (.8, 4.4)), size=.26)
    s.fighter(B, 'tamsin', g, idle('contra', g, 1., 1), -4.6, 0, 0, L_, wind=(.7, .2, 0)); s.fighter(A, 'corin', g, idle(LOW, g, 1., 4), 4.6, 0, 0, R_, bell=(-.12, 0, -1), wind=(.7, .2, 0))
    s.rings(4.6, 0, (f - 30) / 24., n=3, r=1.7, amt=.8); s.rings(-4.6, 0, (f - 12) / 24., n=3, r=1.5, amt=.7)
    return shot_move(s.render(), f, 0, 1.02 + .10 * ease(f / 70.), cy=lerp_keys(f, [(0, 0.), (60, 34.)]))


# ------------------------------------------------------------------ 2  the bell / the fold
def bell_(f):
    cam = Camera3D((1.9, -2.5, 1.42), (4.35, 0, 1.60), 1900); g = f // 2 * 2; s = Sc(cam, f, ox=-560); A = corin(); A.anim(lambda q: dict(pose=seq(q, [(-2, LOW, 'in'), (6, RAISE, 'out'), (18, P(RAISE, hR=(.20, .54, .58)), 'hold')]), x=4.5, y=0, heading=R_ + .25)); sw = .5 * math.sin(max(0, f - 5) * 1.05) * math.exp(-max(0, f - 5) * .10)
    s.fighter(A, 'corin', f, bell=(-.25 + sw, -.25, .95 if f > 3 else -1 + f * .5), expr=dict(mood='calm' if f < 6 else 'firm'), wind=(.6, .1, 0)); im = s.render(); c = A.info['hands3']['R'] + V(0, 0, .30)
    for i in range(3):
        u = f - 7 - i * 3
        if u >= 0: im = light(im, ring3(cam, c, .10 + .16 * u, cam.eye - c, .022 + .004 * i, seed=i, gaps=.12, ticks=32 if i == 0 else 0, a0=u * .02), amt=max(.0, 1 - u / 12.) * 1.1)
    return shot_move(im, f, 5 * math.exp(-max(0, f - 7) * .3) if f >= 7 else 0, 1.03 + .03 * f / 18, seed=2)


def fold(f):
    cam = Camera3D((-2.35, -2.30, 1.36), (-4.32, 0, 1.38), 2050); s = Sc(cam, f, ox=520); B = tamsin(); B.anim(lambda q: dict(pose=seq(q, [(0, HOLDS, 'io'), (18, P(HOLDS, hL=(.02, .62, .02), hR=(.02, .62, .02)), 'hold')]), x=-4.6, y=0, heading=L_ - .85))
    s.fighter(B, 'tamsin', f, expr=dict(mood='smile' if f < 9 else 'grin'), wind=(.7, .1, 0)); h = B.info['hands3']; c = (np.asarray(h['L']) + np.asarray(h['R'])) / 2 + V(.06, -.06, .10); k = ease((f - 2) / 8.); up = max(0, f - 12) * .045
    M = pp.move(pp.sheet(.27 * (1 - k * .4), .1), pp.rot((.3, .2, 1), f * .9) @ pp.rot((1, 0, 0), .9), c) if f < 5 else pp.move(pp.bird((f - 5) * (.4 if f < 11 else 1.3), fold=ease((f - 4) / 5.)), pp.look(V(.9, -.65, .25)) @ pp.rot((0, 1, 0), (1 - ease((f - 4) / 6.)) * 5), c + V(up * .6, -up * .5, up), .20)
    s.over.append(_cel(cam, M, 3.2, s)); im = s.render()
    if f in (3, 5, 7): q = cam.project(c[None])[0][0]; im = burst(im, q[0], q[1], 90, 26, seed=f, w=5, alpha=.8)
    return shot_move(im, f, 0, 1.03 + .035 * f / 18)


def _cel(cam, M, lw, s, **k): c = Cel(W, H); L = s.L; pp.paint(c, M, cam, sun=L['sun'], lw=lw, lit=L['lit'], shade=L['shade'], fade=L['fade'], **k); return c.layer()


# ------------------------------------------------------------------ 3  the flock / the hush
def _flock(i, t):
    """position of bird i, t seconds after the throw"""
    r = np.random.default_rng(100 + i); q = (t - i * .012 - r.uniform(0, .12)) / r.uniform(1.25, 1.6)
    if q <= 0: return None
    a = r.uniform(0, 6.28) + q * r.uniform(5, 8); R = (.15 + r.uniform(.8, 2.5) * math.sin(math.pi * min(q, 1.) ** .8)); x = -4.0 + q * 10.8; return V(x, R * math.cos(a) * .9 - .1, max(.25, 1.45 + R * math.sin(a) * .75 + 1.1 * math.sin(math.pi * min(q, 1)))), r


def flock(f):
    cam = Camera3D((8.4, -2.1, 1.05), (-4.2, .75, 2.05), 1250); s = Sc(cam, f, ox=-900 + f * 1.2); A, B = corin(), tamsin()
    B.anim(lambda q: dict(pose=seq(q, [(0, THROW_W, 'in'), (6, FLING, 'hold'), (30, FLING, 'io'), (48, 'guard', 'hold')]), x=-4.6, y=0, heading=L_)); s.fighter(B, 'tamsin', f, expr=dict(mood='shout'), wind=(1., .2, 0)); M = []; near = []
    for i in range(96):
        e = _flock(i, (f - 5) / 24.); e2 = _flock(i, (f - 4) / 24.)
        if e is None or e2 is None: continue
        p, r = e; d = e2[0] - p
        if p[0] > 8.0: continue
        m = pp.move(pp.bird(f * 1.25 + i, fold=ease((p[0] + 4.0) / 1.6)), pp.look(d, .5 * math.sin(i + f * .3)), p, .34 * r.uniform(.8, 1.35)); (near if p[0] > 5.1 else M).append(m)
    s.mesh(sum(M, []), 0, 0, 2.); s.fighter(A, 'corin', f // 2 * 2, seq(f // 2 * 2, [(0, LOW, 'hold'), (22, LOW, 'io'), (34, P(_['guard'], gR='hold'), 'hold')]), 4.6, 0, 0, R_, bell=(-.2, 0, -1), wind=(-1.4, 0, .1)); s.over.append(_cel(cam, sum(near, []), 4., s)); s.rings(4.6, 0, (f - 24) / 24., r=2.2); im = s.render()
    c = Cel(W, H); q = cam.project(np.array([[-4.4, 0, 1.5]]))[0][0]; kit.focus_lines(c, q[0], q[1], 520, n=46, w=5, col='#fff1d8', seed=f // 2, ry=.7); im = comp.over(im, c.layer() * .55 * ease((f - 6) / 10.)); return shot_move(im, f, 1.5 + 5 * ease((f - 24) / 24.), 1.03 + .05 * ease(f / 48.), seed=3)


def hush(f):
    cam = Camera3D((.2, -1.3, 1.02), (4.6, .05, 1.42), 1560); s = Sc(cam, f, ox=700); A = corin(); hit = 9; A.anim(lambda q: dict(pose=seq(q, [(0, P(_['guard'], gR='hold'), 'in'), (4, P(RAISE, hR=(.30, -.10, .84), pel=(-4, 4, -20)), 'in'), (8, P(RAISE, hR=(.06, .62, .40)), 'hold'), (12, P(RAISE, hR=(.12, .60, .46)), 'io'), (36, P(RAISE, hR=(.16, .56, .50)), 'hold')]), x=4.6, y=0, heading=R_ + .12)); M = []; near = []; t = (f - hit) / 24.
    for i in range(74):
        r = np.random.default_rng(300 + i); d = r.normal(0, 1, 3) * [1.2, 1., .7]; d[2] = abs(d[2]) * .8 - .1; d[0] = -abs(d[0]) if i % 3 else d[0]; d = unit(d); R0 = r.uniform(4., 7.5); stop = r.uniform(1.25, 3.4); R = stop + (R0 - stop) * (1 - min(f, hit) / hit) ** .8; c = V(4.6, 0, 1.35) + d * R * [1, .9, .85]; reach = stop / 17.; u = t - reach
        if u > 0:                                                                                            # the note arrives: bird stops, opens, drifts, falls
            c = c + d * .7 * (1 - math.exp(-5 * u)) + V(.10 * math.sin(3 * u + i), 0, -max(0, u - .45) ** 2 * 1.8); k = min(1., u * 7); sc = .30 * r.uniform(.85, 1.25); m = pp.move(pp.bird(f + i, fold=1 - k), pp.look(-d), c, sc) if k < .6 else pp.move(pp.sheet(1.15, .1), pp.rot(r.normal(0, 1, 3), i + u * r.uniform(.4, 1.4)), c, sc)
        else: m = pp.move(pp.bird(f * 1.3 + i), pp.look(-d + .5 * np.cross(d, pp.UP), .4 * math.sin(i)), c, .30 * r.uniform(.85, 1.25))
        if c[2] < .05 or np.linalg.norm(c - cam.eye) < 1.7: continue
        (near if c[0] < 4.2 else M).append(m)
    s.mesh(sum(M, []), 4.6, 1, 2.4); s.fighter(A, 'corin', f, bell=(-.55, -.30, .75), expr=dict(mood='firm' if f < 14 else 'calm'), wind=(.2 if t > 0 else -1.2, 0, 0)); s.over.append(_cel(cam, sum(near, []), 3.2, s))
    for i in range(3): s.rings(4.6, 0, t - i * .12, n=3, r=3.2 + i)
    im = s.render(); c = A.info['hands3']['R'] + V(-.1, -.05, .2); q = cam.project(c[None])[0][0]
    if f < hit: im = burst(im, q[0], q[1], 420, 60, '#fff1d8', f, 5, .5)
    if t >= 0:
        for i in range(4):
            u = t - i * .10
            if u >= 0: R = .15 + 17. * u * (1 - .25 * min(u, 1)); im = light(im, ring3(cam, V(4.6, 0, 1.35), R, (cam.eye - c) if i % 2 == 0 else (0, 0, 1), .035 + .02 * R * .3, seed=i, gaps=.10, ticks=48 if i == 0 else 0), amt=max(0., 1.15 - u * 1.9))
        im = distort_ring(im, q[0], q[1], 60 + 2300 * t, 190, 16 * max(0, 1 - t * 1.6), seed=1)
    if f in (hit, hit + 1): im = burst(gold(im, f - hit), q[0], q[1], 130, 90, '#fff7e4' if f > hit else '#1c0d18', f, 12)
    return shot_move(im, f, 16 * math.exp(-max(0, f - hit) * .28) if f >= hit else 2, 1.04 + .03 * f / 36, seed=4)


# ------------------------------------------------------------------ 4  the fox
def slam(f):
    cam = Camera3D((-2.0, -3.9, .55), (-4.15, 0, .95), 1500); s = Sc(cam, f, ox=260); B = tamsin(); B.anim(lambda q: dict(pose=seq(q, [(0, 'leap', 'in'), (5, 'land', 'hold')]), x=-4.7 + .10 * min(q, 5) / 5, y=0, z=.40 * (1 - min(max(q, 0), 5) / 5.) ** .7, heading=L_ - .15)); t = (f - 5) / 24.
    s.rings(-3.9, 0, t, n=4, r=3.4); s.splash(-4.0, .1, t, 1.0, 34, 5, .8); s.fighter(B, 'tamsin', f, expr=dict(mood='shout'), wind=(1.1, 0, .2)); s.splash(-3.85, -.35, t, .7, 20, 8, .8); r = np.random.default_rng(5); M = []
    if t >= 0:
        for i in range(26): a = r.uniform(0, 6.28); v = r.uniform(1.5, 5); M += pp.move(pp.sheet(.34, .1), pp.rot(r.normal(0, 1, 3), i + t * 14), V(-3.3 + math.cos(a) * v * t * 1.3 + 2 * t, math.sin(a) * v * t, .3 + r.uniform(4, 9) * t))
        s.mesh(M, -3.3, 0, 2.8)
    im = s.render(); q = cam.project(np.array([[-4.0, 0, .05]]))[0][0]; im = burst(gold(im, 0), q[0], q[1], 160, 90, '#1c0d18', f, 12) if f == 5 else im; return shot_move(im, f, 14 * math.exp(-(f - 5) * .3) if f >= 5 else 0, 1.05, seed=5)


def _foxx(f): return -21.5 + .56 * f


def fox(f):
    x = _foxx(f); cx = x + 1.25 + .5 * ease(f / 42.); cam = Camera3D((cx, -6.3, .72), (cx, 0, 1.42), 1480); s = Sc(cam, f, ox=300 - f * 5.); A = corin(); u = f / 24. * 2.7; rise = 1 - out((f + 1) / 9., 2.2); s.fighter(A, 'corin', f // 2 * 2, P(_['guard'], gR='hold'), 4.4, .2, 0, R_, bell=(-.3, 0, -1), expr=dict(mood='firm'), wind=(-.8, 0, 0)) if cx + 4.6 > 4.0 else None
    s.rings(_foxx(0), 0, f / 24., n=4, r=4.); s.splash(_foxx(0) + .3, .2, f / 24., 2.0, 46, 3, 5.)
    for j in range(2, 48, 5):                                                                                # every stride kicks up its own water
        if j <= f: s.splash(_foxx(j) + (.75 if j % 2 else -.85), .15, (f - j) / 24., .85, 22, j, 7.); s.rings(_foxx(j) + (.75 if j % 2 else -.85), 0, (f - j) / 24., n=2, r=1.6)
    M = pp.move(pp.fox(u, jaw=.3 + .5 * ease((f - 26) / 10.), rise=0), pp.facing(L_) @ pp.rot((1, 0, 0), .55 * rise), (x, 0, -1.7 * rise)); s.mesh(M, x, 0, 3.4); r = np.random.default_rng(9); T = []
    for i in range(30):
        q = f - r.uniform(0, 34)
        if q > 0: a = r.uniform(0, 6.28); T += pp.move(pp.sheet(.22, .1), pp.rot(r.normal(0, 1, 3), q * .5 + i), V(_foxx(f - q) - .8 + math.cos(a) * .5, math.sin(a) * .5 - .3, max(.05, 1.1 + r.uniform(-.3, .9) + .10 * q - .010 * q * q)))
    if T: s.mesh(T, x, 0, 2.)
    im = s.render(); hz = int(max(0, min(H - 1, s.hz))); b = im.copy(); b = cv2.blur(b, (61, 1)); y = np.arange(H, dtype=np.float32)[:, None, None]; k = np.clip((y - hz - 210) / 260., 0, .85); im = im * (1 - k) + b * k; c = Cel(W, H); kit.speed_lines(c, 0, n=30, w=4, L=(300, 1100), col='#fff1d6', seed=f, box=(0, 0, W, hz)); im = comp.over(im, c.layer() * .42 * ease((f - 5) / 8.)); return shot_move(im, f, 2.5, 1.04, seed=6)


def leap(f):
    cam = Camera3D((3.4, -6.2, .85), (3.4, 0, 1.75), 1420); s = Sc(cam, f, ox=-150); A = corin(); hit = 9; t = (f - hit) / 24.; fx = 1.1 + .30 * min(f, hit); z = lambda q: float(np.interp(q, [-2, 0, 3, 6, 9, 13, 18], [0, .1, 1.15, 1.75, .95, .0, .0]))
    A.anim(lambda q: dict(pose=seq(q, [(-2, 'guard', 'out'), (1, 'push_off', 'out'), (5, OVER, 'in'), (9, DOWN, 'hold'), (11, DOWN, 'out'), (14, P(_['land'], gR='hold'), 'hold')]), x=float(np.interp(q, [0, 9, 14], [4.6, 4.75, 5.3])), y=0, z=z(q), heading=R_)); M = pp.move(pp.fox(.12 + min(f, hit) / 24. * 2.2, jaw=1.), pp.facing(L_) @ pp.rot((1, 0, 0), .16 * math.sin(min(f, hit) / 9. * 3.1)), (fx, 0, .32 * math.sin(min(f, hit) / 9. * 3.0))); o = V(4.1, 0, 1.35)
    if t > 0: M = pp.unfold(M, t + .03, o, 30, 2, 4.6)
    s.rings(4.2, 0, t, n=4, r=4.); s.mesh(M, fx, 0, 3.4); s.splash(3.9, .3, t, 1.7, 44, 4); s.splash(fx - 1.2, .1, f / 24., .8, 18, 12, 4.); d = V(-.5, 0, .9) if f < 6 else V(-.55, 0, -.8); sm = A.smear(cam, 6, 9, 'armR', n=20) if f in (8, 9) else None; s.fighter(A, 'corin', f, bell=d, bellk=1.25, expr=dict(mood='shout'), smear=sm, wind=(.4, 0, -.4 if f < 9 else .6)); im = s.render(); q = cam.project(o[None])[0][0]
    if t >= 0:
        for i in range(3):
            u = t - i * .08
            if u >= 0: im = light(im, ring3(cam, o, .2 + 13 * u, (0, -1, .15) if i != 1 else (0, 0, 1), .05 + .10 * u, seed=i, gaps=.12, ticks=40 if i == 0 else 0), amt=max(0., 1.2 - u * 2.6))
        im = distort_ring(im, q[0], q[1], 60 + 2400 * t, 170, 16 * max(0, 1 - t * 2), seed=2)
    if f in (hit, hit + 1): im = burst(gold(im, 1 - (f - hit)), q[0], q[1], 150, 100, '#1c0d18' if f > hit else '#fff7e4', f, 13)
    return shot_move(im, f, 18 * math.exp(-(f - hit) * .28) if f >= hit else 1, 1.05, cy=-14, seed=7)


# ------------------------------------------------------------------ 5  hand to hand
def blows(f):
    cam = Camera3D((4.6, -4.9, 1.1), (4.6, 0, 1.22), 1580 + 6 * f); s = Sc(cam, f, ox=-420); A, B = corin(), tamsin(); r = np.random.default_rng(2)
    B.anim(lambda q: dict(pose=seq(q, [(-3, 'leap', 'io'), (2, 'kick_wind', 'in'), (4, 'kick', 'hold'), (7, 'kick', 'io'), (9, 'punch_wind', 'in'), (11, 'punch_hit', 'hold'), (13, 'punch_hit', 'io'), (16, 'block_back', 'hold')]), x=float(np.interp(q, [-3, 0, 4, 8, 11, 14, 18], [1.6, 2.9, 3.86, 3.80, 3.92, 3.85, 3.35])), y=0, z=float(np.interp(q, [-3, 0, 3], [.5, .25, 0])), heading=L_))
    A.anim(lambda q: dict(pose=seq(q, [(-2, P(_['land'], gR='hold'), 'out'), (3, P(_['guard_high'], gR='hold'), 'hold'), (7, P(_['guard_high'], gR='hold'), 'io'), (10, P(_['duck'], gR='hold'), 'hold'), (12, WINDB, 'in'), (15, HITB, 'hold')]), x=float(np.interp(q, [0, 4, 8, 12, 15], [5.1, 5.0, 5.12, 5.10, 4.78])), y=.05, heading=R_))
    M = []
    for i in range(34): p = V(r.uniform(1.4, 8), r.uniform(-1.4, 3), r.uniform(.6, 3.4)); q = f / 24.; M += pp.move(pp.sheet(.27 * r.uniform(.7, 1.2), .12), pp.rot(r.normal(0, 1, 3), i + q * r.uniform(1, 4)), p + V(.3 * math.sin(3 * q + i), 0, -.8 * q))
    s.mesh(M, 4.6, 2.5, 2.2); sm = lambda F, a, b, l: F.smear(cam, a, b, l, n=20); s.fighter(A, 'corin', f, bell=V(-.4, 0, .8) if f < 13 else V(-.9, 0, .2), expr=dict(mood='firm' if f < 13 else 'shout'), smear=sm(A, 13, 15, 'armR') if f in (14, 15) else None, wind=(.6, 0, .1)); s.fighter(B, 'tamsin', f, expr=dict(mood='grin' if f < 14 else 'shout'), smear=sm(B, 2, 4, 'legR') if f in (3, 4) else sm(B, 9, 11, 'armR') if f in (10, 11) else None, wind=(-.6, 0, .2))
    for a, x in ((4, 4.6), (11, 4.5), (15, 4.3)): s.rings(x, 0, (f - a) / 24., n=3, r=2.4); s.splash(x + (.5 if a < 15 else -.8), .2, (f - a) / 24., .55, 18, a)
    im = s.render()
    for a, c, big in ((4, V(4.72, -.1, 1.42), 1.), (11, V(4.62, -.1, 1.5), .7), (15, V(4.02, -.1, 1.28), 1.6)):
        u = (f - a) / 24.
        if 0 <= u < .5:
            q = cam.project(c[None])[0][0]; im = light(im, ring3(cam, c, .08 + 6 * u * big, (.25, -1, .1), .04 + .05 * big * u, seed=a, gaps=.15, ticks=28 if big > 1 else 0), amt=max(0., 1.2 - u * 3.2))
            if f - a < 2: k = Cel(W, H); kit.focus_lines(k, q[0], q[1], 40, 60 + 330 * big, 26, 16, '#fffbe6', a + f, .5, .9); im = comp.over(im, k.layer()); im = comp.glow(im, q[0], q[1], 260 * big, '#ffcf6a', .7)
            if f == a and big != .7: im = burst(gold(im, int(big > 1)), q[0], q[1], 170, 80, '#1c0d18' if big <= 1 else '#fff7e4', f, 11)
    a = max([q for q in (4, 11, 15) if q <= f] or [-99]); return shot_move(im, f, (13 if a == 15 else 9) * math.exp(-(f - a) * .4), 1.05, seed=8)


def skid(f):
    x = lambda q: 3.0 - 6.6 * out(q / 17., 2.2); cx = x(f) + .9; cam = Camera3D((cx, -4.4, .62), (cx - .1, 0, 1.02), 1500); s = Sc(cam, f, ox=-200 + 9 * f); A, B = corin(), tamsin(); B.anim(lambda q: dict(pose=seq(q, [(-3, 'block_back', 'io'), (3, 'thrown', 'io'), (8, 'land', 'hold'), (13, 'land', 'io'), (18, P(_['land'], nck=(-34, 0, 14), hed=(-30, 0, 14)), 'hold')]), x=x(q), y=0, z=float(np.interp(q, [0, 3, 7], [.05, .30, 0])), heading=L_))
    for j in range(5, 18, 2):
        if j <= f: s.splash(x(j) + .3, .1, (f - j) / 24., .75, 18, j, -4.); s.rings(x(j) + .2, 0, (f - j) / 24., n=2, r=1.4)
    s.fighter(B, 'tamsin', f, expr=dict(mood='rage' if f < 9 else 'grin'), wind=(1.6 * (1 - f / 18.) + .2, 0, .2)); s.splash(x(f) + .5, -.3, .10, .5, 14, f, 3.) if f < 13 else None; sheets(s, 16, 8, f + 20, box=((cx - 4, cx + 5), (-1, 4), (.4, 3.4)), size=.26, drift=(-.8, 0, -.4)); im = s.render(); c = Cel(W, H); kit.speed_lines(c, 0, n=26, w=4, L=(300, 1000), col='#fff1d6', seed=f, box=(0, 0, W, int(s.hz))); im = comp.over(im, c.layer() * .5 * max(0, 1 - f / 11.)); return shot_move(im, f, 6 * math.exp(-f * .2), 1.05 + .04 * ease(f / 18.), seed=9)


# ------------------------------------------------------------------ 6  the giant
SG = 1.75
LIT = [36 + 1.8 * i for i in (0, 5, 2, 7, 4, 9, 1, 6, 3, 8)]


def _stag(x, y, h, on, f, k=SG, **kw):
    F, l = pp.stag(**kw); R = pp.facing(h); F = pp.move(F, R, (x, y, 0), k); l = l * k @ R.T + V(x, y, 0); return F, l


def giant(f):
    cam = Camera3D((9.7, -6.6, .8), (-6 - .6 * ease(f / 54.), 3, lerp_keys(f, [(0, 2.2), (34, 5.3), (54, 5.5)])), 980); dk = ease((f - 3) / 22.); s = Sc(cam, f, 'night', ox=-300, dark=dk); s.dark = dk; A, B = corin(), tamsin(); F, l = _stag(-9.5, 4.5, L_ - .10, None, f, nod=.10 - .10 * ease((f - 34) / 12.)); t = f / 44.; w = lambda a: a * dk + (1 - dk); s.L = dict(s.L, lit=tuple(1 - (1 - q) * dk for q in s.L['lit']), shade=tuple(p * (1 - dk) + q * dk for p, q in zip((.70, .53, .68), s.L['shade'])))
    def amt(c, u):
        d = .02 + .50 * min(c[2] / 13., 1.) + .16 * u; k = (t - d) / .30; return None if k < -.45 else 1 - ease(max(k, 0) * 1.0) if k < 1 else 0
    M = pp.scatter(F, amt, 7, (-9.5, 4.5, 0), 8., 3.5, 3.4); r = np.random.default_rng(3); X = []
    for i in range(90):                                                                                      # loose leaves streaming in to be used
        a = r.uniform(0, 6.28) + f * .07; q = max(0., 1 - f / 24. / r.uniform(1.1, 2.0)); R = 1.8 + 15 * q * r.uniform(.4, 1.); h = r.uniform(.2, 9) * (1 - q * .5)
        if q > .02: X += pp.move(pp.sheet(.5, .1), pp.rot(r.normal(0, 1, 3), f * .22 + i), V(-9.5 + math.cos(a) * R, 4.5 + math.sin(a) * R * .8, h))
    on = [min(1., max(0., (f - q) / 2.)) for q in LIT]; LM, h = lanterns(s, l, on, SG, f); s.mesh(M + X + (LM if f > 34 else []), -9.5, 4.5, 2.6, glow=[(c, (1.0 * o, .52 * o, .20 * o), 4.2) for c, o in h if o > 0]); s.rings(-9.5, 4.5, (f - 6) / 24., n=4, r=7.); s.rings(-9.5, 4.5, (f - 30) / 24., n=4, r=8.)
    warm = sum(on) / 10.; s.fighter(B, 'tamsin', f, seq(f, [(0, 'land', 'io'), (8, CALL, 'hold')]), -3.6, -.6, 0, L_, expr=dict(mood='shout'), wind=(.9, .2, .4)); s.fighter(A, 'corin', f // 2 * 2, idle(P(_['guard'], gR='hold', hR=(.20, .10, -.70)), f // 2 * 2), 5.0, -1.4, 0, R_, bell=(-.2, 0, -1), wind=(1.2, 0, .2), rim=dict(s.L['rim'], amt=.2 + .7 * warm)); im = halo(s.render(), cam, h)
    return shot_move(im, f, 2.5 + 3 * ease((f - 6) / 20.) * (f < 40) + (5 * math.exp(-(f - 36) * .3) if f >= 36 else 0), 1.03, seed=10)


def smile(f):
    cam = Camera3D((3.1, -1.72, 1.50), (4.58, 0, 1.70), 2350); s = Sc(cam, f, 'night', ox=-900, dark=1.); A = corin(); A.anim(lambda q: dict(pose=seq(q, [(0, P(RAISE, hR=(.10, .56, -.02), nck=(-2, 0, 6), hed=(-8, 0, 4)), 'io'), (18, P(RAISE, hR=(.12, .54, .10), nck=(-4, 0, 6), hed=(-10, 0, 4)), 'hold')]), x=4.7, y=0, heading=R_ + .30))
    s.fighter(A, 'corin', f, bell=(-.3, -.35, .9), expr=dict(mood='calm' if f < 8 else 'smile', look=(-.2, .35)), wind=(1.1, 0, .3), rim=dict(dir=(-.75, .45, -.2), col='#ffb050', thr=.50, amt=.9)); im = s.render(); r = np.random.default_rng(6)
    c = Cel(W, H)
    for i in range(26): x, y = r.uniform(0, W), r.uniform(0, H); q = 5 + r.uniform(0, 9); u = np.linspace(0, 6.28, 12); c.fill(np.c_[(x + f * r.uniform(8, 20)) % W + np.cos(u) * q, (y - f * r.uniform(3, 9)) % H + np.sin(u) * q], '#ffc066', .5)
    m = c.layer(); im = im + cv2.GaussianBlur(m, (0, 0), 3)[..., :3] * .8; im = comp.glow(im, -100, 120, 1100, '#ff9d3a', .28 + .04 * math.sin(f * .7)); return shot_move(im, f, 0, 1.03 + .05 * ease(f / 18.))


def charge(f):
    cam = Camera3D((3.6, -5.6, .55), (-4.4 + .8 * f / 12., 2.6, 6.3 - 1.6 * ease(f / 11.)), 900); s = Sc(cam, f, 'night', ox=300, dark=1.); u = out((f + 1) / 11., 1.6); F, l = _stag(-10.5 + 4.6 * u, 4.5 - 1.6 * u, L_ - .42, None, f, nod=1.02 * u, step=1.2 + f * .22, rear=.35 * math.sin(math.pi * min(1, f / 9.))); LM, h = lanterns(s, l, [1.] * 10, SG, f); s.mesh(F + LM, -8, 3.5, 3.4, glow=[(c, (1., .52, .2), 4.2) for c, o in h]); s.splash(-6.2, 2.4, (f - 6) / 24., 3.2, 60, 6); s.rings(-6.2, 2.4, (f - 6) / 24., n=4, r=6.); sheets(s, 24, 4, f, box=((-9, 1), (-1, 5), (.4, 7)), size=.36, drift=(5, -2, 1)); im = halo(s.render(), cam, h); c = Cel(W, H); q = cam.project(l.mean(0)[None])[0][0]; kit.focus_lines(c, q[0], q[1], 560, n=70, w=7, col='#ffe6b0', seed=f // 2, ry=.7); im = comp.over(im, c.layer() * .55); return shot_move(im, f, 4 + f * .9, 1.04 + .04 * u, seed=11)


HITP = V(3.05, 0, 2.95)


def _strike(f):
    cam = Camera3D((1.2, -8.8, .75), (1.2, 0, 3.0), 1240); s = Sc(cam, f, 'night', ox=120, dark=1.); A = corin(); u = min(f, 4) / 4.; F, l = _stag(-6.4 + .8 * u, .9, L_, None, f, k=1.5, nod=.78 + .22 * u, step=1.4, rear=.2); LM, h = lanterns(s, l, [1.] * 10, 1.5, f); s.mesh(F + LM, -5, .9, 3.2, glow=[(c, (1., .52, .2), 3.6) for c, o in h])
    A.anim(lambda q: dict(pose=seq(q, [(-2, P(_['lunge_low'], gR='hold', hR=(.30, -.60, -.40)), 'in'), (4, P(_['uppercut'], gR='hold', hR=(.02, .62, .74)), 'hold')]), x=4.3 - .55 * u, y=0, z=.62 * u, heading=R_)); s.fighter(A, 'corin', min(f, 4), bell=V(-.75, 0, .66), bellk=1.35, expr=dict(mood='shout'), smear=A.smear(cam, 0, 4, 'armR', n=22) if f in (3, 4) else None, wind=(1., 0, -.3)); s.rings(4.2, 0, f / 24., n=3, r=3.); s.splash(4.4, 0, f / 24., 1.2, 30, 2); return s, cam, A, h


def strike(f):
    s, cam, A, h = _strike(f); im = s.render(); im = halo(im, cam, h) if f < 4 else im; c = A.info['hands3']['R'] + V(-.25, 0, .25); q = cam.project(c[None])[0][0]; t = f - 4
    if t < 0: return shot_move(burst(im, q[0], q[1], 380, 60, '#ffe6b0', f, 6, .6), f, 8, 1.05, seed=12)
    if t == 0: return burst(gold(im, 0), q[0], q[1], 70, 130, '#fff7e4', 3, 16)
    if t == 1: return burst(gold(im, 1), q[0], q[1], 90, 130, '#1c0d18', 4, 16)
    im = gold(im, 1); m = np.clip((t - 1) / 6., 0, 1); im = im * (1 - .72 * m) + st.rgb('#fffaf0') * .72 * m; k = Cel(W, H)                                    # held breath: ink on paper, one thin ring
    for i in range(3):
        v = t - 1 - i * 1.6
        if v > 0: [k.fill(p, '#1c0d18' if i else '#e8960c') for p in ring3(cam, c, .25 + .62 * v, cam.eye - c, .05, seed=i, gaps=.1, ticks=60 if i == 0 else 0)]
    return shot_move(comp.over(im.astype(np.float32), k.layer()), f, 0, 1.03)


# ------------------------------------------------------------------ 7  the leaves come down
def unfold(f):
    cam = Camera3D((-.6, -16.5, 1.15), (-.6, 0, 4.0), 1330); dk = 1 - ease((f - 5) / 22.); s = Sc(cam, f, 'night' if dk > 0 else 'sunset', dark=dk); s.dark = dk; N_, S_ = st.LOOK['night'], st.LOOK['sunset']; mixl = lambda k: tuple(a * dk + b * (1 - dk) for a, b in zip(N_[k], S_[k])); s.L = dict(N_ if dk > .5 else S_, lit=mixl('lit'), shade=mixl('shade')); t = (f + 1) / 24.; tower(s); A, B = corin(), tamsin(); F, l = _stag(-6.4, 2.2, L_, None, f, k=1.5, nod=1.0 - .55 * out(t * 1.3), step=1.4); on = [max(0., 1 - max(0., t - .12 - .02 * i) * 6) for i in range(10)]; LM, h = lanterns(s, l, on, 1.5, f); M = pp.unfold(F + LM, t, (3.0, 0, 2.6), 15., 5, 6.5); s.rings(3.6, 0, t, n=5, r=9.); s.rings(-6.4, 2.2, t - .5, n=5, r=6.)
    s.mesh(M, -5, 2.2, 2.0, glow=[(c, (o, .52 * o, .2 * o), 3.6) for c, o in h if o > 0]); A.anim(lambda q: dict(pose=seq(q, [(0, P(_['uppercut'], gR='hold', hR=(.02, .62, .74)), 'io'), (14, RAISE, 'io'), (34, LOW, 'hold')]), x=3.75 + .3 * out(q / 16.), y=0, z=max(0., .62 - .010 * q * q), heading=R_)); s.fighter(A, 'corin', f, bell=V(-.7, 0, .66 - 1.5 * ease((f - 14) / 20.)), wind=(.9, .1, .1)); s.fighter(B, 'tamsin', f, seq(f, [(0, 'guard_high', 'io'), (10, 'stagger', 'io'), (26, 'contra', 'hold')]), -4.4 - .5 * out(f / 14.), -.4, 0, L_, expr=dict(mood='shout' if f < 24 else 'smile'), wind=(-1.5 * math.exp(-f * .08) + .4, 0, .1)); im = halo(s.render(), cam, h); c = V(3.2, 0, 2.6)
    for i in range(4):
        u = t - i * .11
        if u > 0: R = .3 + 15 * u; im = light(im, ring3(cam, c if i % 2 == 0 else V(3.2, 0, .03), R, (0, -1, .08) if i % 2 == 0 else (0, 0, 1), .06 + .05 * R * .3, n=120, seed=i, gaps=.10, ticks=72 if i == 0 else 0), amt=max(0., 1.25 - u * 1.25))
    q = cam.project(c[None])[0][0]; im = distort_ring(im, q[0], q[1], 80 + 1300 * t, 230, 18 * max(0, 1 - t * .9), seed=3); w = max(0., 1 - f / 7.); im = im * (1 - w) + st.rgb('#fffaf0') * w; return shot_move(im.astype(np.float32), f, 14 * math.exp(-f * .13), 1.03 + .04 * ease(f / 48.), seed=13)


def after(f):
    cam = Camera3D((0, -6.6, 1.15), (0, 0, 1.86), 1600); s = Sc(cam, f); tower(s, 60., 120.); A, B = corin(), tamsin(); g = f // 2 * 2; r = np.random.default_rng(12); M = []
    for i in range(46): p = V(r.uniform(-6.5, 6.5), r.uniform(-2.5, 9), .02); M += pp.move(pp.sheet(.40 * r.uniform(.7, 1.1), 0), pp.rz(r.uniform(0, 6)), p + V(.02 * f / 24., 0, 0))                       # leaves lying on the water
    c = Cel(W, H); pp.paint(c, M, cam, sun=s.L['sun'], lw=1.4, lit=s.L['lit'], shade=s.L['shade']); s.over.insert(0, np.zeros((H, W, 4), np.float32)); s.items.append((c.layer(), -1)); sheets(s, 16, 21, f, box=((-5, 5), (-1.2, 4), (.6, 4.6)), size=.28, drift=(.3, 0, -.7)); s.fighter(B, 'tamsin', g, idle(P(_['contra'], cst=(-6, 0, 4), hed=(-6, 0, 6)), g, 1.6, 2), -1.55, 0, 0, L_ - .75, expr=dict(mood='grin'), wind=(.6, .1, 0)); hold = P(LOW, hR=(.10, .52, .02), eR=(1, 0, -.8), nck=(8, 0, 8), hed=(4, 0, 6)); s.fighter(A, 'corin', g, idle(mix_pose(LOW, hold, ease((f - 2) / 10.)), g, 1., 4), 1.55, 0, 0, R_ + .55, bell=V(-.2, -.15, .95) if f > 5 else V(-.1, 0, -1), expr=dict(mood='smile'), wind=(.6, .1, 0)); top = np.asarray(A.info['hands3']['R']) + V(-.06, -.05, .36); u = ease((f + 4) / 20.); p = V(-3.4, -.4, 3.2) * (1 - u) + top * u + V(0, 0, .5 * math.sin(math.pi * u)); fl = 1 - ease((f - 15) / 4.); d = V(1, -.25, -.35 * fl); s.over.append(_cel(cam, pp.move(pp.bird(f * 1.2 * (fl > 0) + .5 * (fl <= 0), fold=1.), pp.look(d), p + V(0, 0, .06), .21), 2.4, s))   # the last bird comes to rest on the bell
    for a in (0, 12): s.rings(-1.55 if a else 1.55, 0, (f - a) / 24., n=3, r=1.6, amt=.7)
    im = s.render()
    if f >= 17: im = light(im, ring3(cam, top, .10 + .05 * (f - 17), cam.eye - top, .012, seed=2, gaps=.1), amt=max(0, 1 - (f - 17) / 14.))
    im = shot_move(im.astype(np.float32), f, 0, 1.03 + .03 * f / 36); return title(im, (f - 12) / 16.) if f > 12 else im



GLYPH = dict(P=(.70, [[(0, 0), (0, 1)], [(0, 1), (.50, 1), (.68, .76), (.50, .50), (0, .50)]]), A=(.80, [[(0, 0), (.40, 1), (.80, 0)], [(.15, .34), (.65, .34)]]), E=(.58, [[(0, 0), (0, 1)], [(0, 1), (.58, 1)], [(0, .52), (.48, .52)], [(0, 0), (.58, 0)]]), R=(.70, [[(0, 0), (0, 1)], [(0, 1), (.50, 1), (.68, .76), (.50, .50), (0, .50)], [(.26, .50), (.70, 0)]]),
             B=(.72, [[(0, 0), (0, 1)], [(0, 1), (.46, 1), (.62, .77), (.46, .54), (0, .54)], [(0, .54), (.52, .54), (.72, .28), (.52, 0), (0, 0)]]), L=(.56, [[(0, 0), (0, 1)], [(0, 0), (.56, 0)]]))


def title(im, k, cx=W / 2, base=262, h=120, w=21):
    """PAPER / BELL out of folded strips; k 0..1 unfolds it letter by letter"""
    x = 0.; seg = []; n = 0
    for word in ('PAPER', '/', 'BELL'):
        for ch in word:
            if ch == '/': seg.append((n, 1, [np.array([(x, -.10), (x + .34, 1.10)])])); x += .34 + .52; n += 1; continue
            a, st_ = GLYPH[ch]; seg.append((n, 0, [np.array(q) + (x, 0) for q in st_])); x += a + .34; n += 1
        x += .26 if word == 'PAPER' else 0
    x -= .34; c = Cel(W, H); d = Cel(W, H); tone = ('#fffaf0', '#f3dfcb', '#fffaf0', '#ecd2c0')
    for ph in (0, 1):
        for i, g, ls in seg:
            u = out(k * 2.2 - i * .11, 3)
            if u <= 0: continue
            for l in ls:
                P_ = np.c_[cx + (l[:, 0] - x / 2) * h, base - l[:, 1] * h + (1 - u) * 26]
                for m in range(len(P_) - 1):
                    a, b = P_[m], P_[m] + (P_[m + 1] - P_[m]) * u; t = unit(b - a) if np.hypot(*(b - a)) > 1e-3 else np.array([1., 0]); o = np.array([-t[1], t[0]]); hw = w / 2 + (3.2 if ph == 0 else 0); a, b = a - t * hw, b + t * hw; c.fill(np.array([a + o * hw, b + o * hw, b - o * hw, a - o * hw]), '#4a1f33' if ph == 0 else ('#f0b440' if g else tone[m % 4]))
                    if ph and not g: c.fill(np.array([a, b, b - o * hw, a - o * hw]), '#e6cbbd' if m % 2 else '#efdccb')
    m = c.layer(); im = comp.over(im, cv2.GaussianBlur(m, (0, 0), 14) * np.array([.55, .55, .55, .55], np.float32)); return comp.over(im, m)


FN = dict(face_off=face_off, bell=bell_, fold=fold, flock=flock, hush=hush, slam=slam, fox=fox, leap=leap, blows=blows, skid=skid, giant=giant, smile=smile, charge=charge, strike=strike, unfold=unfold, after=after)


def frame(F):
    n, a, _l = next(q for q in SHOTS if q[1] <= F < q[1] + q[2]); im = FN[n](F - a); return comp.to8(comp.finish(np.asarray(im, np.float32), F, bloom=.26, vig=.12, grain=.010, soft=.12), F)


def _one(F):
    cv2.setNumThreads(1); t = time.time()
    try: return F, frame(F), time.time() - t
    except Exception:
        import traceback; return F, traceback.format_exc(), 0


if __name__ == '__main__':
    from multiprocessing import Pool
    a = sys.argv[1:]; mode = a.pop(0); jobs = int(a[a.index('--jobs') + 1]) if '--jobs' in a else 4; a = a[:a.index('--jobs')] if '--jobs' in a else a; os.makedirs('qa/duel', exist_ok=True); [st.sky(k) for k in ('sunset', 'night')]
    if mode in ('still', 'sheet'):
        fr = sorted({q for t in a for q in (range(*map(int, t.split(':'))) if ':' in t else [int(t)])}); ims = []
        with Pool(jobs) as p:
            for F, im, t in p.imap(_one, fr, chunksize=1):
                if isinstance(im, str): print(F, im[-700:]); im = np.zeros((H, W, 3), np.uint8)
                if mode == 'still': comp.save(f'qa/duel/{F:04d}.jpg', im, 92)
                q = cv2.resize(im, (640, 360), interpolation=cv2.INTER_AREA); n = next(z for z in SHOTS if z[1] <= F < z[1] + z[2]); cv2.putText(q, f'{F} {n[0]}:{F - n[1]} {t:.1f}s', (8, 350), 0, .5, (255, 255, 0), 1); ims.append(q)
        while len(ims) % 3: ims.append(ims[0] * 0)
        comp.save('qa/duel/sheet.jpg', np.vstack([np.hstack(ims[i:i + 3]) for i in range(0, len(ims), 3)]), 86); print('qa/duel/sheet.jpg', len(fr))
    else:
        A0, B0 = map(int, a[0].split(':')) if a else (0, N); dst = a[1] if len(a) > 1 else 'out/duel.mkv'; t0 = time.time(); pr = subprocess.Popen(['.mm/env/bin/ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '24', '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '8', '-pix_fmt', 'yuv444p', dst], stdin=subprocess.PIPE); bad = []
        with Pool(jobs) as p:
            for F, im, t in p.imap(_one, range(A0, B0), chunksize=2):
                if isinstance(im, str): bad.append(F); print(F, im[-500:], flush=True); im = np.zeros((H, W, 3), np.uint8)
                pr.stdin.write(im.tobytes())
                if F % 36 == 35: print(F + 1, '/', N, '%.0fs' % (time.time() - t0), flush=True)
        pr.stdin.close(); pr.wait(); print('done', '%.0fs' % (time.time() - t0), 'bad frames:', bad or 'none')
