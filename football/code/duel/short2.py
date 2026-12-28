"""SHORT 2: Messi v the white-haired Number 11 (black gloves), first to two, upright for YouTube Shorts.  No title card: the ball is moving in the first picture; the card is the thumbnail.
  python -m duel.short2 sheet SHOT[:from:to:step] ... | render [SHOT ...] | join | thumb | list"""
import duel.short as sh                                                                         # sets the upright picture size before anything else of the engine is loaded
from duel.short import *
from duel.short import _aim
from duel import snow, moves as mv_, arena as ar_
from duel.celebrate import LOTUS, SKYPT, KISS, SITTING
from duel.moves import VWIND, VTOUCH, VFOL, GATHER, LAND, READYUP
from duel.strike import look_at
NAVY, TEAL, MIST, WHITE = '#071a2b', '#2fa9bf', '#bfeff6', '#ffffff'
SNOW_T, GOLD_T = (NAVY, TEAL, '#f4feff'), ('#8a5a12', '#f7c23c', '#fff3b8')
PAPER_S = (('#59c4d4', '#1f7f95'), ('#e9fbff', '#9ed4e0'), ('#ffffff', '#b9dbe6'), '#071a2b'); LO, LOG = '#7fdcea', '#ffd35a'
CLOSED = dict(shut=1)
ar_.SPECS['messi'] = {}; ar_.WHO['messi']['ink'] = 'kitink'                                   # his own shirt: sky blue and white stripes, black shorts, black number
FIST = P(LOTUS, nck=(9, 0, 0), hed=(11, 0, 0), cst=(-3, 0, 0), hR=(.07, .10, .965), eR=(1, .15, -.1), gR='fist', wR=(0, 0, 0))
CALM = P(LOTUS, nck=(8, 0, 0), hed=(9, 0, 0))
TUG = P(POSES['contra'], nck=(8, 0, 0), hed=(10, 0, 0), hR=(-.02, .50, -.10), eR=(.7, -.2, -1), gR='relax', wR=(0, 0, 0), hL=(-.42, .44, -.22), eL=(1, -.3, -.5), gL='hold')
SNAP = P(TUG, hL=(-.34, .42, -.38), gR='open'); GRIP = P(TUG, hL=(-.30, .40, -.44), gR='fist', hR=(0, .52, -.02))


# ------------------------------------------------------------------ his world: moonlight and feathers
def moon_ink(im, mode=0):
    """impact drawing in ink, teal and white"""
    q = gold(im, mode); m = np.clip(1 - np.abs(q - rgb('#ffb52e')).sum(-1, keepdims=True) * 2.5, 0, 1); return (q * (1 - m) + rgb('#35bcd2') * m).astype(f32)


def night(s, k, moon=None, r=230):
    """sunset drains to moonlight behind the players; moon = its place in the picture"""
    if k <= 0: return
    g = s.im.mean(-1, keepdims=True); n = g * g * rgb('#7fd6ee') * 1.0 + rgb('#081c38') * (.55 + .25 * g); s.im = (s.im * (1 - k) + n * k).astype(f32)
    if moon is not None:
        x, y = moon; c = Cel(W, H); t = np.linspace(0, 2 * PI, 90); D = lambda q, dx=0, dy=0: np.c_[x + dx + q * np.cos(t), y + dy + q * np.sin(t)]; c.fill(D(r), '#f3fdff'); [c.fill(D(r * a, r * b, r * d), '#d3eef5') for a, b, d in ((.20, -.35, -.25), (.13, .30, .28), (.09, .10, -.45), (.16, -.12, .42), (.07, .5, -.1))]; s.im = comp.over(comp.glow(s.im, x, y, r * 3.4, '#a8ecff', .55 * k), c.layer() * k)


def feather(c, p, a, L, col='#ffffff', sh_='#a9dfea', bend=.25, turn=1.):
    """one feather: quill at p, pointing along a; turn = how much of its face we see"""
    t = np.linspace(0, 1, 13); w = L * .17 * np.sin(PI * np.clip(t, 0, 1) ** .75) * max(.12, abs(turn)); y = bend * L * t * t; d, o = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)]); Q = lambda s_: p + np.outer(t * L, d) + np.outer(y + s_ * w, o); u, v = Q(1.), Q(-1.); m = Q(0.); c.fill(np.vstack([u, v[::-1]]) , NAVY, .85) if L > 46 else None
    k = .86 if L > 46 else 1.; c.fill(np.vstack([m + (u - m) * k, m[::-1]]), col); c.fill(np.vstack([m, (m + (v - m) * k)[::-1]]), sh_)
    if L > 34: c.line(np.vstack([p - d * L * .16, m[:-1]]), max(1.4, L * .022), '#4f9fb2', taper=(.1, .7))


def puff_(x, y, u, n=26, seed=1, R=520, up=.35, L=90):
    """feathers thrown out from a point; u = 24ths of a second since the hit"""
    c = Cel(W, H)
    if u < 0 or u > 46: return c.layer()
    for i in range(n):
        a = 6.283 * h1(seed, i, 1); r = R * (.25 + .85 * h1(seed, i, 2)) * out(min(1, u / 16.), 3); q = np.array([x + r * math.cos(a) + 16 * math.sin(u * .22 + i), y + r * math.sin(a) * .9 - up * R * out(min(1, u / 14.), 2) * .5 + .30 * u * u * (.5 + h1(seed, i, 4)) * .6]); z = L * (.45 + .8 * h1(seed, i, 5)) * min(1, (46 - u) / 14.)
        if z > 5: feather(c, q, a + .9 * math.sin(u * .16 + i * 1.7), z, turn=math.cos(u * .17 + i))
    return c.layer()


def snowfall(f, n=26, seed=3, k=1., rise=0., keep=0.):
    """feathers drifting through the whole picture; keep = clear width about the middle"""
    c = Cel(W, H)
    for i in range(n):
        x = -80 + (W + 160) * h1(seed, i, 1) + 60 * math.sin(f * .055 + i * 2.1); v = 3.2 + 3.4 * h1(seed, i, 2); y = (h1(seed, i, 3) * (H + 200) + (v if rise <= 0 else -v * rise) * f) % (H + 200) - 100; L = (28 + 66 * h1(seed, i, 4) ** 2) * k
        if keep and abs(x - W / 2) < keep and L > 40: L = 32.
        feather(c, np.array([x, y]), .6 * math.sin(f * .08 + i) + 1.2 + 6 * h1(seed, i, 6), L, turn=math.cos(f * .10 + i * 1.3))
    return c.layer()


def tail(s, P_, cam, f, seed=1, dz=.15, a=1., w=.20, L=62):
    """the wake of his ball: a white-teal streak that sheds feathers; P_ newest first"""
    if len(P_) < 3: return
    lay = trail(cam, P_, w, SNOW_T, .95); c = Cel(W, H)
    for i, p in enumerate(P_[2::2]): q = px(cam, p); np.abs(q).max() < 4000 and feather(c, q + [(h1(seed, i, f // 4) - .5) * 60, (h1(seed, i, 3) - .5) * 60 + 5 * i], 6 * h1(seed, i, 8) + f * .1, L * (1 - i / len(P_)), turn=math.cos(f * .3 + i))
    v = c.layer(); s.items.append((float(cam.cam(P_[0])[2]) + dz, (v + lay * (1 - v[..., 3:])) * a))


def gild(s, P_, cam, f, w=.15, dz=.12, a=1.):
    """the wake of Messi's ball: a gold ribbon with stars"""
    L = ribbon(cam, [p + V(0, .05 * math.sin(i * .5), .05 * math.cos(i * .5)) for i, p in enumerate(P_)], w, f * .45); s.items.append((float(cam.cam(P_[0])[2]) + dz, L * a))


def score(im, a, b, t=99, up=None, y=158):
    c = Cel(W, H); sl = 13; P4 = lambda x0, x1, y0, y1: np.array([(x0 + sl, y0), (x1 + sl, y0), (x1 - sl, y1), (x0 - sl, y1)], float); x, y1 = 150, y + 70
    c.fill(P4(x - 9, x + 789, y - 9, y1 + 9), INK_, .92); c.fill(P4(x, x + 300, y, y1), PEARL); c.fill(P4(x, x + 16, y, y1), GOLD); c.fill(P4(x + 300, x + 480, y, y1), INK_); c.fill(P4(x + 480, x + 780, y, y1), '#1c86a0'); c.fill(P4(x + 764, x + 780, y, y1), WHITE); im = comp.over(im, c.layer()); m = y + 35
    j = [1 + .9 * math.exp(-t * .22) * abs(math.cos(t * .45)) if up == q else 1. for q in (0, 1)]
    im = word(im, 'MESSI', x + 158, m, 50, INK_, PEARL, 0, drop=0); im = word(im, 'NUMBER 11', x + 620, m, 42, WHITE, '#1c86a0', 0, drop=0)
    im = word(im, str(a), x + 344, m, 60, GOLD, INK_, 0, k=j[0], drop=0); im = word(im, '–', x + 390, m, 44, PEARL, INK_, 0, drop=0); return word(im, str(b), x + 436, m, 60, '#7fe6f6', INK_, 0, k=j[1], drop=0)


def pop(im, txt, x, y, size, t, low=LO, rot=5, k0=1.9, n=5):
    a, o = slam(t, k0, n); return word(im, txt, x, y, size, '#ffffff', k=a, a=o, rot=rot, low=low)


KY = .05
def keep(s, f, t, ball, y0, side, x=None, **k): return kid(s, f, t, ball, y0, side, **k)


# ------------------------------------------------------------------ 1  already running
X0 = -20.
MX = lambda f: X0 + lerp(f, (0, -4.9), (12, -2.9), (18, -2.15), (28, -1.25), (35, .1), (50, 2.7)); MY = lambda f: lerp(f, (0, .15), (9, -.30), (14, -.42), (20, .52), (26, .56), (33, -.70), (50, -.85))
def s_zig(f):
    """left, right, gone: two touches and the defender has bitten twice"""
    ex = X0 + lerp(f, (0, .75), (14, 1.9), (30, 3.0), (50, 3.9)); cam = Camera3D((ex, lerp(f, (0, 1.95), (30, 1.1), (50, -.1)), .50), (ex - 5., lerp(f, (0, -.35), (20, -.30), (30, -.75), (50, .0)), 1.02), 1700, roll=.03 * math.sin(f * .12)); s = Arena(cam, f + 40, .6, 4.2); x, y = MX(f), MY(f); run = sprint((x - X0) / 2.3); v = MY(f + 1) - MY(f - 1)
    LEAN = P(run, pel=(12, 60 * v, 10 * np.sign(v)), cst=(8, 24 * v, 0), hL=(.66, .22, -.06), hR=(.66, .22, -.06), gL='open', gR='open'); pose = LEAN if abs(v) > .05 else run
    xa = X0 + lerp(f, (0, -2.7), (10, -1.35), (16, -.95), (24, -.20), (29, -.05), (36, .0), (42, .4), (50, 1.7)); ya = lerp(f, (0, .05), (10, -.12), (15, -.22), (22, .30), (28, .36), (36, .30), (50, -.35)); PK = P(df_.POKE, hed=(10, 0, 0)); JK = df_.jockey(f * .18)
    pa = JK if f < 9 else seq(f, [(9, JK, 'in'), (13, PK, 'hold'), (16, PK, 'io'), (20, df_.STANCE, 'in'), (25, mirror(PK), 'hold'), (28, mirror(PK), 'io'), (33, df_.PLANT, 'io'), (40, sprint(4.2), 'hold')]) if f < 40 else sprint(f * .105); ha = lerp(f, (0, W_ + .10), (13, W_ + .10), (20, W_ - .12), (29, W_ - .1), (33, W_ - .35), (41, W_ - PI + .1), (50, W_ - PI + .25))
    s.player('m11', pa, xa, ya, 0, ha, 'firm' if f < 26 else 'rage'); [dust(s, xa, ya, (f - q) / 24., 16, q, 1., .9) for q in (13, 25, 34)]
    if x < cam.eye[0] - .95: s.player('messi', pose, x, y, 0, E_ - 1.6 * v, 'firm' if f < 14 else 'grin')
    B_ = lambda q: V(MX(q) + .52 + .10 * abs(math.sin(q * .5)), lerp(q, (0, .15), (8, -.34), (10, -.46), (15, .50), (23, .66), (28, -.55), (33, -.84), (50, -.95)), .125); b = B_(f)
    if b[0] < cam.eye[0] - .5: s.ball(b, f * .6, front=.2)
    if f > 2: gild(s, [B_(q) + V(-.1, 0, 0) for q in np.linspace(min(f, 44), max(0, f - 9), 30)], cam, f, .13)
    im = s.render(); q = px(cam, b)
    for t, w_, xx in ((11, 'OLÉ!', 330), (24, 'OLÉ!!', 740)):
        if t <= f < t + 13: im = pop(im, w_, xx, 420, 190, f - t, LOG, 7 if t == 11 else -7)
        if t <= f < t + 6: im = burst(im, q[0], q[1], 190, 44, '#fff0b8', f, 8, .8 * (1 - (f - t) / 6.))
    return shot_move(speed(im, f, .35, 20), f, 2.4 + 6 * math.exp(-min(abs(f - 11), abs(f - 24)) * .5), 1.04, seed=1)


# ------------------------------------------------------------------ 2  the chip
CHIP2 = move('chip', (-9.2, -.6), goal=(.9, 1.35), T=30, run=.30)
def s_chip(f):
    df = f - 15; m = CHIP2; c = m.touch(who('messi').body); k = ease(f / 24.); xc = lerp(f, (0, -12.3), (15, -8.75), (26, -7.6), (40, -7.4)); cam = Camera3D((xc - .55, -5.5, .52), (xc, 0, 1.45 + .75 * ease((f - 14) / 14.)), 1560, roll=-.03); s = Arena(cam, f + 95, .5, 3.6); s.goal(0); play(s, m, 'messi', df, 'firm' if df < -2 else 'grin', smear=True)
    xk = lerp(f, (0, -3.4), (15, -6.2), (22, -6.75), (40, -6.8)); kr = sprint(f * .12 + .3); UP = P(df_.STRETCH, hL=(.42, .30, .72), hR=(.42, .30, .72), nck=(-14, 0, 0), hed=(-18, 0, 0)); s.player('kid', P(kr, hL=(.70, .30, .10), hR=(.70, .30, .10), gL='splay', gR='splay') if f < 13 else seq(f, [(13, kr, 'io'), (18, UP, 'io'), (27, P(UP, hed=(-26, 0, 0), nck=(-22, 0, 0)), 'hold')]), xk, .30, 0, W_, 'firm' if f < 18 else 'shout', **(dict(wide=1, look=(0, .8)) if f >= 19 else {}))
    xs = lerp(f, (0, -14.2), (9, -11.4), (16, -9.8), (24, -8.9), (40, -8.5)); s.player('m11', sprint(f * .12) if f < 9 else seq(f, [(9, sprint(1.08), 'io'), (14, df_.SLIDE, 'hold')]), xs, .55, 0, E_ - .05, 'rage' if f < 22 else 'shout'); [dust(s, lerp(j, (9, -11.4), (16, -9.8), (24, -8.9)) + .4, .5, (f - j) / 24., 14, j, 1.4, .8) for j in range(11, 26, 3)]
    B_ = lambda d: c + V(.17 * d, .012 * d, .205 * d - .0036 * d * d) if d > 0 else c + V(-math.sin(m.h) * .15 * d, math.cos(m.h) * .15 * d, 0); s.ball(B_(df), f * .4, front=.4); dust(s, c[0], c[1], df / 24., 16, 3, .6, .8)
    if df > 0: gild(s, [B_(q) for q in np.linspace(df, max(0, df - 15), 40)], cam, f, .17, -.3)
    im = s.render(); q = px(cam, c)
    if df >= 0: e = math.exp(-df * .20); im = burst(comp.glow(im, q[0], q[1], 420, '#ffe08a', .6 * e), q[0], q[1], 230, 50, '#fff6cf', f, 9, .7 * e); L = Cel(W, H); stars(L, [px(cam, B_(max(0, df - j * 1.6))) + [26 * math.sin(j * 3), 30 * math.cos(j * 2)] for j in range(8)], 58, f); im = comp.over(im, L.layer())
    if df >= 5: im = pop(im, 'CHIP?!', 330, 480, 175, df - 5, LOG, 7)
    return shot_move(im, f, 6 * math.exp(-df * .3) if df >= 0 else 1.8, 1.04, seed=2)


# ------------------------------------------------------------------ 3  over everybody
LB = 24
def lob2(t):
    A, B, N_ = V(-7.4, -.5, 2.2), V(.35, .55, 1.25), V(1.52, .60, .95); u = t / LB
    if u <= 1: return A * (1 - u) + B * u + V(0, 0, 2.7 * 4 * u * (1 - u) * (1 - .10 * u))
    w = min(1, (t - LB) / 3.); return B * (1 - w) + N_ * w if w < 1 else V(1.48, .60, max(.125, .95 - .010 * (t - LB - 3) ** 2))


def s_lob(f):
    """the keeper runs back under it, jumps, and gets a finger's width too little"""
    k = ease((f - 14) / 14.); cam = Camera3D((-8.6, -1.5, .62), (-1.0, .18 + .15 * k, lerp(f, (0, 2.3), (8, 2.75), (16, 2.6), (26, 1.45))), 1500 + 420 * k, roll=.03); s = Arena(cam, f + 140, .5 + .5 * ease((f - 26) / 4.), 2.9); hz = f - LB - 3; s.goal(0, (.6, .95), .7 * math.sin(min(1, hz / 3.) * PI / 2) * math.exp(-max(0, hz - 3) * .08) if hz > 0 else 0)
    UPR = P(LAND, root=(0, 0, .02), pel=(-10, 0, 0), cst=(-16, 0, 0), nck=(-16, 0, 0), hed=(-20, 0, 0), hL=(.42, .16, .40), hR=(.10, .02, .985), gL='splay', gR='splay', fL=(.12, -.14, .16), fR=(.12, .06, .10), kL=(.3, 1, 0), kR=(.3, 1, 0), tL=(8, -44, 0), tR=(8, -40, 0)); bk = df_.jockey(f * .22); xk = lerp(f, (0, -4.6), (10, -2.7), (22, -1.35), (30, -1.0)); u = min(1, max(0, (f - 10) / 13.)); z = .74 * 4 * u * (1 - u); SATK = mt.SAT
    s.player('kid', bk if f < 7 else seq(f, [(7, bk, 'io'), (10, P(GATHER), 'out'), (14, UPR, 'hold'), (19, UPR, 'io'), (25, SATK, 'io'), (32, P(SATK, hed=(6, 0, 40), nck=(8, 0, 22)), 'hold')]), xk, .42, z, W_, 'shout', wide=1, look=(0, .8) if f < 24 else (.5, 0)); dust(s, xk, .4, (f - 23) / 24., 22, 6, 0, .9)
    s.ball(lob2(f), f * .35, front=.2 if f < 14 else 0.); n = min(f, LB + 2); f > 1 and gild(s, [lob2(q) for q in np.linspace(n, max(0, f - 14), 46)], cam, f, .20, -.1, 1 if f < LB + 4 else max(0, 1 - (f - LB - 4) / 7.)); im = s.render(); c = Cel(W, H); stars(c, [px(cam, lob2(max(0, n - j * 1.7))) + [24 * math.sin(j * 3), 26 * math.cos(j * 2)] for j in range(8)], 56, f); im = comp.over(im, c.layer() * (1 if f < LB + 4 else max(0, 1 - (f - LB - 4) / 7.)))
    if hz >= 0: q = px(cam, V(1.5, .6, .95)); e = math.exp(-hz * .16); im = burst(comp.glow(im, q[0], q[1], 520, '#ffe08a', .7 * e), q[0], q[1], 210, 70, '#fff6cf', f, 11, .9 * e)
    if f >= LB + 4: im = comp.over(im, paper('GOAL!', f - LB - 4, 270, 56, 470, W / 2, 212, SUN))
    return shot_move(im, f, 11 * math.exp(-hz * .2) if hz >= 0 else 1.5, 1.04, seed=3)


# ------------------------------------------------------------------ 4  Messi says thank you to the sky; behind him somebody looks at his gloves
def s_sky(f):
    x0 = -20.; k = ease(f / 34.); cam = Camera3D((x0 + .55 - .35 * k, -4.3 + .25 * k, .72), (x0 + .16, 0, 1.30 + .10 * k), 1980 + 120 * k); s = Arena(cam, f + 190, 1., 3.4); b = math.sin(f * .17); pose = seq(f, [(0, KISS, 'io'), (4, KISS, 'io'), (13, SKYPT, 'hold')]) if f < 13 else P(SKYPT, cst=(-5 - 1.2 * b, 0, 0), hL=(.24, .20, .90 + .015 * b), hR=(.24, .20, .90 + .015 * b)); c = Cel(W, H); xa = x0 - .20
    q = px(cam, V(xa, 1.5, 3.0))
    for i, a in enumerate(np.linspace(-.62, .62, 9)): a += .02 * math.sin(f * .1 + i); d = lambda z: np.array([math.sin(a + z), math.cos(a + z)]); o = np.array([q[0], q[1] - 520]); c.fill(np.array([o + d(-.024) * 60, o + d(.024) * 60, o + d(.024) * 2200, o + d(-.024) * 2200]), '#fff0c0')
    u = cv2.GaussianBlur(c.layer(), (0, 0), 7) * .30 * min(1, f / 14.); s.player('m11', P(TUG, gR='open', hed=(14, 0, 0)), x0 + 1.02, 2.5, 0, PI + .25, 'calm', **CLOSED); s.player('messi', pose, xa, 0, 0, PI + .05, 'grin' if f < 12 else 'smile', **(CLOSED if 22 <= f < 36 else {})); im = s.render(u); c = Cel(W, H); f >= 11 and stars(c, [px(cam, V(xa - .28, 0, 2.02)), px(cam, V(xa + .28, 0, 2.02))], 80, f); im = comp.over(im, c.layer())
    return shot_move(ce.bits(im, f, 90, 9, (GOLD, '#fff6e6', '#ffd05a', '#ffffff')), f, 1.4, 1.03, seed=4)


# ------------------------------------------------------------------ 5  the gloves
def s_glove(f):
    """close on the hands: a tug, a snap; the light goes out, and he looks up"""
    on = 22; k = ease((f - 15) / 9.); e = math.exp(-max(0, f - on) * .15); cam = Camera3D((X0 - .16 + .16 * k, -2.5, 1.18 + .34 * k), (X0 - .06 + .06 * k, 0, lerp(f, (0, 1.27), (15, 1.29), (24, 1.53))), 5000 + 12 * f - 1700 * k, roll=-.05 * (1 - k)); s = Arena(cam, f + 230, .15, 7.); s.im = s.im * (1 - .35 * (f < on)); night(s, ease((f - on + 2) / 3.), (820, 500), 200)
    p = seq(f, [(0, TUG, 'io'), (4, P(TUG, gR='open'), 'in'), (8, SNAP, 'hold'), (10, SNAP, 'io'), (14, GRIP, 'hold')]); p = P(p, hed=(12 - 16 * ease((f - on + 1) / 4.), 0, 4 * k), nck=(8 - 6 * k, 0, 0)); s.player('m11', p, X0, 0, 0, PI - .10, 'calm' if f < on else 'firm', wind=(.5, 0, .1) if f >= on else None, **(CLOSED if f < on else {})); im = s.render((lambda A, B: A + B * (1 - A[..., 3:]))(puff_(W / 2, 1000, f - on, 30, 7, 1000, .2, 140), snowfall(f, 22, 5)) if f >= on else None)
    if 7 <= f < 15: sk_ = Skel(who('m11').body, p, X0, 0, 0, PI - .10); q = px(cam, sk_.wr['R']); im = burst(im, q[0], q[1], 180, 60, WHITE, f, 10, .9 * (1 - (f - 7) / 8.))
    if 7 <= f < 17: im = pop(im, 'SNAP!', 730, 1420, 165, f - 7, LO, -8)
    if f >= on:
        q = px(cam, (X0, -.1, 1.55)); c = Cel(W, H); g = f // 2
        if f < on + 14: zap(c, q + [-120, 6], q + [-560, -150 + 20 * math.sin(g)], 10, 31 + g, .7, '#1c86a0', '#8ff0ff'); zap(c, q + [130, 6], q + [560, -190 - 20 * math.sin(g)], 10, 57 + g, .7, '#1c86a0', '#8ff0ff'); im = comp.over(im, c.layer())
        im = comp.glow(im, q[0], q[1], 420, '#7fe6ff', .30 + .4 * e)
    if f in (on, on + 1): im = moon_ink(im, 1)
    if f >= on + 5: im = pop(im, 'WARM-UP', W / 2, 1380, 170, f - on - 5); im = pop(im, 'IS OVER.', W / 2, 1550, 180, f - on - 9) if f >= on + 9 else im
    return shot_move(im, f, 12 * math.exp(-(f - on) * .2) if f >= on else 4 * math.exp(-max(0, f - 7) * .4) if f >= 7 else 1., 1.04, seed=5)


# ------------------------------------------------------------------ 6  which one?
def s_ghost(f):
    """seen over Messi's shoulder: three of him, one ball each; Messi picks the wrong one"""
    xd = -15.; d = 26; cam = Camera3D((xd + 3.3, .02, 1.12), (xd - 3., 0, 1.00), 1400, roll=.02 * math.sin(f * .15)); s = Arena(cam, f + 280, .3, 4.2); night(s, 1., (540, 560), 210); xm = lambda q: xd + lerp(q, (0, -8.4), (14, -4.0), (d, -1.05), (36, .35), (46, 2.4)); sp = ease((f + 3) / 14.)
    for g, side, real in ((0, 0., 0), (1, 1., 0), (2, -1., 1)):
        q = f - (0, 2, 0)[g]; x = xm(q); y = side * (lerp(f, (0, 1.75), (14, 1.55), (d, 1.12), (46, .95)) * sp) + .16 * math.sin(q * .33 + g) * (1 - ease((q - 18) / 8.)); live = real or f < d - 1 + g * 3
        if x > cam.eye[0] - 1.0 or not live: continue
        n0 = len(s.items); s.player('m11', sprint((x - xd) / 2.7 + g * .16), x, y, 0, E_ + .3 * math.cos(q * .33 + g) * (1 - ease((q - 18) / 8.)), 'calm' if f < 24 else 'firm')
        if not real: s.ghost('#a9eef8', .74)
        s.ball((x + .56 + .1 * abs(math.sin(f * .5)), y * .96, .125), f * .5, front=.1)
        if not real: z_, L = s.items[-1]; s.items[-1] = (z_, L * .55)
    xr = xd + lerp(f, (0, -.1), (20, 0), (d, -.35), (50, -.4)); yr = lerp(f, (0, .10), (8, -.12), (16, .12), (22, .02), (d, .10)); JK = df_.jockey(f * .18); FALL = P(mt.CATCH, root=(0, .06, -.16), pel=(40, 0, 0), hL=(.40, .62, -.30), hR=(.40, .62, -.30)); LOOK = P(df_.KNEEL, hed=(-8, 0, 50), nck=(0, 0, 24), hL=(.40, .30, -.50), hR=(.40, .30, -.50), gL='open', gR='open')
    s.player('messi', JK if f < 19 else seq(f, [(19, JK, 'in'), (24, df_.POKE, 'hold'), (27, df_.POKE, 'io'), (33, FALL, 'io'), (41, LOOK, 'hold')]), xr, yr, 0, W_ + .10 * math.sin(f * .4) * (f < 20), 'firm' if f < d else 'shout', **(dict(wide=1) if f >= d else {})); dust(s, xr, yr, (f - 24) / 24., 14, 9, 0, .8)
    for t, yy in ((d - 1, 0.), (d + 2, 1.0)):
        if f >= t: q = px(cam, V(xd - .9, yy, 1.0)); s.items.append((float(cam.cam(V(xd - .9, yy, 1.))[2]), puff_(q[0], q[1], f - t, 24, 11 + int(yy * 3), 330, .3, 84)))
    im = s.render(snowfall(f, 16, 6, .7))
    if d <= f < d + 8: q = px(cam, V(xd - .9, 0, 1.0)); im = burst(im, q[0], q[1], 260, 54, WHITE, f, 9, .8 * (1 - (f - d) / 8.))
    if 8 <= f < d: [im := pop(im, '?', xx, 520 - 30 * i, 170, f - 8 - 3 * i, LOG, -8 + 8 * i) for i, xx in enumerate((300, 540, 790)) if f >= 8 + 3 * i]
    if f >= d + 5: im = pop(im, 'WRONG ONE', W / 2, 460, 138, f - d - 5, LO, 6)
    return shot_move(speed(im, f, .3, 18), f, 7 * math.exp(-(f - d) * .25) if f >= d else 2., 1.04, seed=6)


# ------------------------------------------------------------------ 7  the strike, straight at us
SHOT2 = move('long_shot', (-12., 0.), left=True, h=E_ - .06, goal=(-2.4, 2.0))
SHOT2.keys = [(d, P(p, hR=(.74, .16, -.02), eR=(1, -.4, -.4), hL=(.66, -.30, -.20), eL=(1, -.4, -.3)) if p and d > 0 else p, e) for d, p, e in SHOT2.keys]
def s_hit(f):
    hit = 16; df = f - hit if f <= hit else 0 if f <= hit + 4 else min(7., (f - hit - 4) * .6); m = SHOT2; c = m.touch(who('m11').body); k = ease(f / 20.); cam = Camera3D((-12 + 3.5 - .3 * k, -.62, .36), (-12 - .3, -.10, 1.10), 1700 + 180 * k, roll=-.06); s = Arena(cam, f + 330, .4, 4.2); night(s, 1., (700, 520), 250); play(s, m, 'm11', df, 'firm' if f < hit else 'shout', smear=True, wind=(.6, 0, .1))
    xs = -12 + lerp(f, (0, -5.2), (10, -2.1), (17, -.95), (24, -.35), (42, -.1)); s.player('messi', sprint(f * .12) if f < 10 else seq(f, [(10, sprint(1.2), 'io'), (15, df_.SLIDE, 'hold')]), xs, .86, 0, E_ + .06, 'rage' if f < 20 else 'shout'); [dust(s, -12 + lerp(j, (10, -2.1), (17, -.95), (24, -.35)) + .4, .8, (f - j) / 24., 14, j, 1.4, .9) for j in range(12, 27, 3)]
    u = max(0, f - hit - 4); B_ = lambda v: c + unit(V(3.0, -.42, .55)) * (.030 * v + .0060 * v * v); b = B_(u); s.ball(b, f * .4, front=.5); dust(s, c[0], c[1], (f - hit) / 40., 26, 3, 1.2, 1.)
    if u > 2: tail(s, [B_(v) for v in np.linspace(u, 0, 12)], cam, f, 5, .25, 1., .24, 90)
    im = s.render(snowfall(f, 14, 8, .8)); q = px(cam, c); qb = px(cam, b)
    if f < hit: im = comp.glow(im, q[0], q[1], 420, '#8ff0ff', .7 * ease(f / 13.)); L = Cel(W, H); [feather(L, q + (lambda a, r: np.array([math.cos(a), math.sin(a)]) * r)(i * .7 + f * .16, 60 + 420 * (1 - f / 16.) * (.4 + .6 * h1(3, i, 1))), i * .7 + f * .16 + 1.7, 74, turn=math.cos(f * .3 + i)) for i in range(16)]; im = comp.over(im, L.layer())
    if hit <= f < hit + 4: im = burst(moon_ink(im, (f - hit) // 2), q[0], q[1], 200, 110, WHITE if f > hit + 1 else NAVY, f, 14)
    elif f >= hit + 4: g = Cel(W, H); kit.focus_lines(g, qb[0], qb[1], 620, n=44, w=8, col=MIST, seed=f // 2, ry=1.1); im = comp.over(comp.over(im, g.layer() * .55), puff_(q[0], q[1], f - hit - 4, 30, 13, 800, .3, 110))
    if hit + 1 <= f < hit + 18: im = pop(im, 'THOOM!', W / 2, 400, 178, f - hit - 1, LO, 8)
    return shot_move(im, f, 18 * math.exp(-(f - hit) * .18) if f >= hit else 2, 1.05, seed=7)


# ------------------------------------------------------------------ 8  a ball that cannot make up its mind
def knuck(t):
    A, B, N_ = V(-10., .4, .7), V(0, -2.62, 2.0), V(1.42, -2.85, 1.85); u = t / 15.
    return A * (1 - u) + B * u + V(0, .85 * math.sin(2 * PI * u) + 1.0 * math.sin(PI * u), .8 * math.sin(PI * u)) if u < 1 else B * (1 - (t - 15) / 3.) + N_ * (t - 15) / 3. if t < 18 else V(1.40, -2.85, max(.125, 1.85 - .0095 * (t - 21) ** 2 * (t > 21)))


def s_net(f):
    cam = Camera3D((5.0, -2.9, .82), (0, -1.75, 1.62), 1560 + 5 * f, roll=.03); s = Arena(cam, f + 370, .5 + .5 * ease((f - 17) / 4.), 2.8); night(s, 1.); hz = f - 18; kid(s, f, 0, knuck, -.05, -1, head=(0, 0, 30)); s.player('m11', idle(P(ac.COOL, hed=(6, 0, 0)), f * 2) if f > 8 else SHOT2.at(9 + f)[0], -11.6, .1, 0, E_, 'calm'); s.player('messi', seq(f, [(0, df_.SLIDE, 'hold'), (9, df_.SLIDE, 'io'), (19, df_.KNEEL, 'hold')]), -11.2, 1.2, 0, E_, 'shout', wide=1); b = knuck(f); s.ball(b, f * .6); n = min(f, 18)
    if 1 < f < 26: tail(s, [knuck(q) for q in np.linspace(n, max(0, n - 9), 16)], cam, f, 9, .1, 1 - ease((f - 19) / 6.), .24, 70)
    im = s.render(); s.im = im; s.goal(0, (-2.85, 1.85), .95 * math.sin(min(1, hz / 3.) * PI / 2) * math.exp(-max(0, hz - 3) * .06) if hz > 0 else 0); im = s.im; q = px(cam, V(1.42, -2.85, 1.85))
    if hz >= 0: e = math.exp(-hz * .15); im = comp.over(burst(comp.glow(im, q[0], q[1], 600, '#8ff0ff', .7 * e), q[0], q[1], 230, 80, WHITE, f, 12, .9 * e), puff_(q[0], q[1], hz, 34, 17, 760, .3, 120))
    if f >= 21: im = comp.over(im, paper('GOAL!', f - 21, 270, 56, 470, W / 2, 212, PAPER_S))
    return shot_move(im, f, 15 * math.exp(-hz * .2) if hz >= 0 else 2, 1.05, seed=8)


# ------------------------------------------------------------------ 9  the same ball, at the same moment
XC = -22.
GA = move('ground_shot', (XC, 0.), left=True, h=E_, goal=(0., 2.4), run=.14); GB = move('ground_shot', (XC, 0.), left=True, h=W_, goal=(0., 2.4), run=.14); GT = V(XC, 0, .16)
for _m, _n in ((GA, 'messi'), (GB, 'm11')): _q = _m.touch(who(_n).body); _m.at0 = _m.at0 + (GT - _q)[:2] + np.array([-.02 if _n == 'messi' else .02, 0.])
def up_(u): return GT + V(0, 0, .30 * u + .010 * u * u)
def s_clash(f):
    hit = 15; hold = 9; df = f - hit if f <= hit else 0 if f <= hit + hold else min(4., (f - hit - hold) * .6); u = max(0, f - hit - hold); k = ease(f / 15.); cam = Camera3D((XC + .25 - .25 * k, -5.0 + .5 * k, .40), (XC, 0, 1.10 + .84 * ease(u / 10.) * max(0., up_(u)[2] - 1.0)), 1150 + 640 * k - 330 * ease(u / 10.)); s = Arena(cam, f + 410, .8, 3.6)
    day = s.im * rgb('#ffcf86') * 1.05; mn = px(cam, (XC + 6., 60., 70.)); night(s, 1., (mn[0], mn[1]) if u > 5 else None, 210); m_ = np.clip((np.arange(W) - W / 2) / 160. + .5, 0, 1)[None, :, None].astype(f32); s.im = (s.im * m_ + day * (1 - m_)).astype(f32)
    for m, n, md in ((GA, 'messi', 'firm'), (GB, 'm11', 'firm')):
        pose, x, y, z, h = m.at(df); x += (-1 if n == 'messi' else 1) * .42 * out(min(1., u / 9.), 2); pose = look_at(pose, (0, 1, -.12 if u < 3 else .9), 1.); sm = None
        if -3 <= df <= 1: G_ = who(n); G_.anim(lambda q: dict(zip(('pose', 'x', 'y', 'z', 'heading'), m.at(q)))); sm = G_.smear(cam, max(-5, df - 3), df, 'legL')
        s.fighter(who(n), pose, x, y, z, h, md if f < hit else 'rage' if u < 4 else 'shout', smear=sm)
    b = GT if f <= hit + hold else up_(u); j = 5 * math.sin(f * 2.4) if hit < f <= hit + hold else 0; s.ball(b + V(j * .003, 0, 0), f * (.3 if f < hit else .05), front=.5); [dust(s, XC + o, 0, (f - hit) / 24., 22, 2 + i, o * 3, 1.) for i, o in enumerate((-.4, .4))]
    im = s.render(); q = px(cam, GT); c = Cel(W, H); g = f // 2
    if hit <= f:
        a = 1. if u == 0 else max(0, 1 - u / 10.); r = 150 + 760 * out((f - hit) / 16., 2)
        if a > 0:
            for sg, col, hi in ((-1, '#c87a10', '#ffd86a'), (1, '#1c86a0', '#a5f4ff')):
                th = np.linspace(-PI / 2, PI / 2, 40); c.line(np.c_[q[0] + sg * r * np.cos(th), q[1] + r * .95 * np.sin(th)], 26 * a, col, taper=(.2, .2)); c.line(np.c_[q[0] + sg * r * np.cos(th), q[1] + r * .95 * np.sin(th)], 10 * a, hi, taper=(.2, .2))
                for i in range(3): zap(c, q + [sg * 20, -10], q + np.array([sg * (300 + 130 * i), -520 + 360 * i + 40 * math.sin(g + i)]), 12 * a, 21 + g + i * 7, .7, col, hi)
            im = comp.over(comp.glow(im, q[0], q[1], 640, '#ffffff', .55 * a), c.layer() * a)
    if hit <= f < hit + 4: im = burst(moon_ink(im, (f - hit) // 2), q[0], q[1], 200, 120, WHITE if f > hit + 1 else NAVY, f, 14)
    if u > 0: qb = px(cam, b); im = comp.over(im, trail(cam, [up_(v) for v in np.linspace(u, max(0, u - 9), 10)], .26, ('#c87a10', TEAL, '#ffffff'), 1 - ease((u - 12) / 8.))); im = burst(im, q[0], q[1], 260, 70, WHITE, f, 10, .8 * math.exp(-u * .2))
    if f < 14: im = pop(im, 'NEXT GOAL', W / 2, 400, 158, f - 1, LOG, 5); im = pop(im, 'WINS!', W / 2, 560, 180, f - 5, LO, 5) if f >= 5 else im
    if hit + 1 <= f < hit + 15: im = pop(im, 'CLANG!', W / 2, 470, 225, f - hit - 1, LO, 7)
    return shot_move(speed(im, f, .35, 20) if f < hit else im, f, (16 if u == 0 else 18 * math.exp(-u * .2)) if f >= hit else 2.2, 1.05, seed=9)


# ------------------------------------------------------------------ 10  one jump, and then another one, off nothing
FLY2 = move('air_shot', (-6.4, 0.), left=False, h=E_, goal=(.7, 1.2)); STEP_ = P(LAND, root=(0, 0, -.02), pel=(8, 0, 0), cst=(6, 0, 0), nck=(-16, 0, 0), hed=(-18, 0, 0), hL=(.60, .10, -.10), hR=(.60, .30, .10), gL='open', gR='fist', fL=(.09, -.10, .10), fR=(.10, .20, .34), kL=(.3, 1, 0), kR=(.3, 1, 0), tL=(6, -40, 0), tR=(4, -20, 0))
FLY2.keys = [(-16, READYUP, 'io'), (-12, GATHER, 'out'), (-8, STEP_, 'io'), (-6, P(STEP_, root=(0, 0, -.12), pel=(18, 0, 0)), 'out'), (-3, VWIND, 'in'), (0, VTOUCH, 'out'), (7, VFOL, 'io'), (14, LAND, 'hold')]
FLY2.path = [(-12, -.75, 0), (-9.5, -.55, .55), (-7.5, -.42, .62), (-6, -.36, .52), (-3, -.15, 1.25), (-1, 0, 1.55), (0, 0, 1.55), (3, .1, 1.48), (12, .5, 0)]; FLY2.run = 0.
def s_rise(f):
    hit = 52; df = lerp(f, (0, -14), (6, -12), (14, -9), (22, -6), (32, -3.2), (46, -1.3), (hit, 0), (hit + 5, 0), (hit + 13, 4), (hit + 20, 8)); m = FLY2; body = who('m11').body; c = m.touch(body); k = ease((f - 8) / 36.); an = -.34 + .50 * k; R_ = 5.2 - .5 * k; mx = -6.7
    cam = Camera3D((mx + R_ * math.sin(an), -R_ * math.cos(an), .34), (mx + .12 + .42 * ease(f / 14.), 0, lerp(f, (0, 1.05), (12, 1.45), (22, 1.65), (34, 2.15), (hit + 6, 2.35), (hit + 20, 2.0))), 1830 + 300 * k, roll=.05 * k); s = Arena(cam, f + 456, .7 if f < hit else 1., 3.4); s.goal(0); mo = (W / 2 + 40 - 90 * k, 640 - 120 * k); night(s, 1., mo, 250 + 70 * k)
    ps_ = mt.MOVES['header'].at(min(lerp(f, (0, -13), (6, -9), (16, -4), (40, -1), (50, 1), (hit + 20, 9)), 9))[0]; t7 = lerp(f, (0, 0), (6, 0), (16, .60), (30, .66), (46, .42), (hit + 6, .10), (hit + 12, 0)); s.player('messi', P(ps_, nck=(-16, 0, 0), hed=(-14, 0, 0)), c[0] + .02, .66, t7, W_ + .25, 'firm' if f < 24 else 'shout', look=(0, .6), **(dict(wide=1) if f >= 26 else {}))
    play(s, m, 'm11', df, 'calm' if f < 40 else 'firm', smear=hit - 2 <= f < hit + 8, wind=(.4, 0, -.3)); g = V(0, .75, 1.35) - c; b = c + V(-.02 * -df, 0, -.30 * df - .010 * df * df) if df <= 0 else c + g * df / 9.; s.ball(b, f * .25, front=.5 if df >= -.5 else 0.)
    ps, x, y, z, h = m.at(-6); fs = V(x, y, z + .04)
    if f >= 21: q = px(cam, fs); s.items.append((float(cam.cam(fs)[2]) + .1, puff_(q[0], q[1], (f - 21) * .8, 30, 23, 420, -.1, 96)))
    im = s.render(snowfall(f, 16, 9, .8)); q = px(cam, c)
    if 21 <= f < 32:                                                                              # a step on nothing at all
        o = px(cam, fs); a = 1 - (f - 21) / 11.; e = Cel(W, H); t = np.linspace(0, 2 * PI, 60)
        for w_ in (1., .6): r = (120 + 260 * out((f - 21) / 9., 3)) * w_; e.line(np.c_[o[0] + r * np.cos(t), o[1] + r * .24 * np.sin(t)], 14 * a, WHITE, taper=(0, 0), closed=True)
        im = comp.over(comp.glow(im, o[0], o[1], 320, '#8ff0ff', .7 * a), e.layer())
        im = pop(im, 'TAP!', 260, 1130, 150, f - 21, LO, -8)
    if df < 0 and f > 6: im = comp.over(im, trail(cam, [c + V(-.02 * -(df - v), 0, -.30 * (df - v) - .010 * (df - v) ** 2) for v in np.linspace(0, 4, 8)], .15, (TEAL, WHITE), .8))
    if df > 0: im = comp.over(comp.glow(im, q[0], q[1], 560, '#8ff0ff', .6 * math.exp(-(f - hit - 5) * .14)), trail(cam, [c + g * v / 9. for v in np.linspace(df, max(0, df - 5), 9)], .30, SNOW_T, 1.)); im = comp.over(im, puff_(q[0], q[1], f - hit - 5, 30, 29, 800, .2, 120))
    if hit <= f < hit + 5: im = burst(moon_ink(im, (f - hit) // 2 % 2), q[0], q[1], 180, 120, WHITE if f > hit + 1 else NAVY, f, 14)
    elif f >= hit + 5: im = burst(im, q[0], q[1], 260, 70, MIST, f, 10, .8 * math.exp(-(f - hit - 5) * .16))
    return shot_move(im, f, 20 * math.exp(-(f - hit) * .16) if f >= hit else 1.2 + 2.2 * k, 1.05, seed=10)


# ------------------------------------------------------------------ 11  and through the net
def s_net3(f):
    hit = 6; cam = Camera3D((-6.4, .95, .50), (0, .60, 1.55 - .08 * ease((f - 20) / 10.)), 1720 + 140 * ease((f - 18) / 14.), roll=-.04); s = Arena(cam, f + 530, .4 + .6 * ease((f - 10) / 4.), 2.8); night(s, 1., (330, 470), 150); hz = f - hit - 2; s.goal(0, (1.28, 1.62), 1.15 * math.sin(min(1, hz / 3.) * PI / 2) * math.exp(-max(0, hz - 3) * .05) if hz > 0 else 0); b = smash(f)
    kid(s, f, -5, smash, -.45, 1, .82, high=False, short=.07, head=(0, 0, -30)); s.ball(b, f * .6); im = s.render(snowfall(f, 14, 10, .8))
    if f < 16: im = comp.over(im, trail(cam, [smash(v) if v < 8 else sh.SM_B for v in np.linspace(min(f, 8), max(0, min(f, 8) - 6), 10)], .30, SNOW_T, 1 - ease((f - 8) / 7.)))
    q = px(cam, V(1.5, 1.28, 1.62))
    if hz >= 0: e = math.exp(-hz * .14); im = comp.over(burst(comp.glow(im, q[0], q[1], 660, '#8ff0ff', .8 * e), q[0], q[1], 250, 90, WHITE, f, 13, .9 * e), puff_(q[0], q[1], hz, 46, 31, 1000, .3, 140))
    if f in (8, 9): im = moon_ink(im, 1)
    if f >= 14: im = comp.over(im, paper('GOAL!!', f - 14, 270, 54, 470, W / 2, 194, PAPER_S))
    return shot_move(im, f, 18 * math.exp(-hz * .16) if hz >= 0 else 2, 1.05, seed=11)


# ------------------------------------------------------------------ 12  he sits down, shuts his eyes, and one fist goes up
XF = -9.; UPF = 46
def s_fist(f):
    y = lerp(f, (0, 2.5), (14, .25), (20, 0)); k = ease((f - 18) / 22.); u = f - UPF; r = out(min(1, max(0, u + 3) / 5.), 2); cam = Camera3D((XF + .30 - .30 * k, -4.7 + .35 * k + .004 * max(0, u), .95 - .42 * k), (XF, 0, lerp(f, (0, 1.10), (18, 1.0), (36, .72), (UPF - 2, .72), (UPF + 6, .98), (96, 1.0))), 1750 + 780 * k - 110 * ease((u + 3) / 8.) + .8 * max(0, u)); s = Arena(cam, f + 580, 1. - .85 * ease((f - 20) / 14.) + .85 * ease(u / 3.), 3.6); night(s, 1., (W / 2 - 20, 760), 330); run = sprint((2.5 - y) / 2.5)
    BRK = P(CALM, hed=(12, 0, 0), hR=(.16, .52, -.30), gR='fist', eR=(1, -.3, -.6), wR=(0, 0, 0))
    p = run if f < 12 else seq(f, [(12, run, 'io'), (18, SITTING, 'in'), (24, P(LOTUS, root=(0, 0, -.462), pel=(6, 0, 0), hed=(8, 0, 0)), 'out'), (30, CALM, 'hold'), (UPF - 10, CALM, 'io'), (UPF - 4, BRK, 'in'), (UPF, P(FIST, hR=(.07, .08, .985)), 'out'), (UPF + 5, FIST, 'hold')])
    if u > 5: b = math.sin((u - 5) * .15); p = P(FIST, cst=(-3 - 1.2 * b, 0, 0), hed=(11 + 1.0 * b, 0, 0))
    t = f - 26; L = snowfall(f, 26, 12, 1., keep=0) if f < UPF else snowfall(f, 40, 12, 1.1, rise=1.6)
    if t > 0 and u < 0: L = L + ce.aura(s, XF, 0, .02, 1.35, t, '#bff6ff') * min(1, t / 8.) * (1 - L[..., 3:])
    if u >= 0:                                                                                     # moonlight comes down the arm
        c = Cel(W, H); q0 = px(cam, (XF - .24, 0, 1.70)); w0 = 60 + 330 * out(min(1, u / 6.), 3); c.fill(np.array([(q0[0] - w0 * .55, -20), (q0[0] + w0 * .55, -20), (q0[0] + w0 * 1.25, H + 20), (q0[0] - w0 * 1.25, H + 20)]), '#d8fbff'); v = cv2.GaussianBlur(c.layer(), (0, 0), 18) * .34; L = L + v * (1 - L[..., 3:]); g, zz = cam.project(np.array([(XF, 0, 0)], float)); sc = cam.f / zz[0]; c = Cel(W, H); th = np.linspace(0, 2 * PI, 80)
        for o in (0, 5, 10):
            if 0 <= u - o < 22: e = 1 - (u - o) / 22.; r_ = sc * (.5 + 1.7 * out((u - o) / 18., 2)); c.line(np.c_[g[0, 0] + r_ * np.cos(th), g[0, 1] + r_ * .17 * np.sin(th)], 20 * e, WHITE, taper=(0, 0), closed=True)
        s.items.append((float(zz[0]) + .6, c.layer()))
    s.player('m11', p, XF, y, 0, PI - .22 * ease((f - 14) / 10.), 'firm' if f < 14 else 'calm', wind=(0, 0, -.9 * math.exp(-u * .1)) if u >= 0 else None, **(CLOSED if f >= 24 else {})); dust(s, XF, y - .1, (f - 22) / 24., 18, 4, 0, .7); im = s.render(L); fst = px(cam, Skel(who('m11').body, p, XF, y, 0, PI - .22).wr['R'] + V(0, 0, .06))
    if u >= 0:
        e = math.exp(-u * .12); im = burst(comp.glow(im, fst[0], fst[1], 520, '#c9fbff', .04 + .6 * e), fst[0], fst[1], 150, 64, WHITE, f // 2, 8, .22 + .7 * e); im = comp.over(im, puff_(W / 2, 1330, u, 36, 37, 1000, .9, 130) * .95) if u < 44 else im; n0 = snowfall(f, 9, 14, 1.7, rise=2.0); im = comp.over(im, n0 * .9)
    if u in (0, 1, 2, 3): im = burst(moon_ink(im, u // 2), fst[0], fst[1], 170, 110, WHITE if u > 1 else NAVY, f, 14)
    if u >= 12: im = pop(im, 'NUMBER 11', W / 2, 190, 170, u - 12, LO, 4); im = pop(im, 'WINS', W / 2, 355, 185, u - 18, LOG, 4) if u >= 18 else im
    return shot_move(im, f, 20 * math.exp(-u * .16) if u >= 0 else 1.2, 1.04, seed=12)


# ------------------------------------------------------------------ 13  it looks easy; and the ball comes back down
def s_again(f):
    L_ = 56; k = ease(f / 40.); cam = Camera3D((XF + .2 - .3 * k, -4.6 + .2 * k, .62), (XF + .06, 0, .86), 1860 + 90 * k); s = Arena(cam, f + 680, .8, 4.); night(s, 1. - .55 * ease((f - 20) / 20.), (W / 2 + 160, 560), 200); b = math.sin(f * .15); xa, xb = XF + .56, XF - .60; pk = 30 <= f
    s.player('m11', P(FIST, cst=(-3 - 1.2 * b, 0, 0), hed=(11 + b, 0, 10 * ease((f - 29) / 4.))), xa, 0, 0, PI - .05, 'calm', **(dict(peek=-1, look=(-1, .1)) if pk else CLOSED))
    WOB = P(LOTUS, pel=(-2, 5 * math.sin(f * .55), 0), hR=(.10, .10, .95), eR=(1, .15, -.1), gR='fist', wR=(0, 0, 0), hed=(4, 0, -14 * (1 - ease((f - 8) / 6.)))); p = seq(f, [(0, P(LOTUS, hed=(0, 0, -30)), 'io'), (10, P(LOTUS, hed=(0, 0, -30)), 'io'), (16, WOB, 'hold')]) if f < 16 else WOB; s.player('messi', p, xb, .04, 0, PI + .10, 'smile' if f < 16 else 'grin', look=(.8, .1) if f < 16 else (0, 0), **(CLOSED if 20 <= f < 40 else {}))
    g = f - 34; D_ = V(XF - .02, -4.35 + .2, .60)
    def B_(q): return V(XF - .02, -.75, .125 + max(0., 3.4 - .034 * (q + 0) ** 2 * 1.) if q < 10 else 0.125) if q < 10 else V(XF - .02, -.75, .125) * (1 - (q - 10) / 11.) + D_ * (q - 10) / 11. + V(0, 0, .55 * math.sin(PI * (q - 10) / 11.))
    if g >= 0: qz = min(g, 20.); s.ball(B_(qz), f * .3, front=1.); dust(s, XF, -.75, (g - 10) / 24., 18, 5, 0, .9)
    im = s.render(snowfall(f + 96, 22, 12, .9)); 
    if f >= 17: im = pop(im, 'LIKE THIS?', 400, 420, 135, f - 17, LOG, 6) if f < 42 else im
    if f >= 32: im = pop(im, 'HM.', 830, 560, 150, f - 32, LO, -6) if f < 46 else im
    if g >= 10: q = px(cam, (XF, -.75, .1)); im = burst(im, q[0], q[1], 240, 50, WHITE, f, 9, .8 * max(0, 1 - (g - 10) / 7.))
    if g >= 17: im = speed(im, f, .8, 40)
    return shot_move(im, f, 9 * math.exp(-(g - 10) * .3) if g >= 10 else 1.4, 1.03, seed=13)


# ------------------------------------------------------------------ the thumbnail: the card that used to open the film
def thumb(dst='out/messi_vs_11_thumbnail'):
    f = 26; a, b = MID(); im = np.zeros((H, W, 3), f32); T_, B2 = np.array([(0, 0), (W, 0), b, a]), np.array([a, b, (W, H), (0, H)]); c = Cel(W, H); c.fill(T_, GOLD); c.clip(T_)
    for i in range(-6, 22): x = i * 150; c.fill(np.array([(x, 0), (x + 66, 0), (x - 300, H), (x - 366, H)], float), '#f8cb58')
    c.unclip(); c.fill(B2, '#0f4a68'); c.clip(B2)
    for i in range(-6, 22): x = i * 150 + 40; c.fill(np.array([(x, 0), (x + 66, 0), (x - 300, H), (x - 366, H)], float), '#145a7a')
    t = np.linspace(0, 2 * PI, 90); c.fill(np.c_[470 + 400 * np.cos(t), 1330 + 400 * np.sin(t)], '#e9fbff'); c.unclip(); im = comp.over(im, c.layer()); im = burst(comp.glow(im, 640, 420, 700, '#fff3c4', .5), 640, 420, 420, 64, '#fff3c4', 3, 8, .6); m = Cel(W, H); m.fill(T_, '#ffffff'); m = m.layer()[..., 3:]; mb = Cel(W, H); mb.fill(B2, '#ffffff'); mb = mb.layer()[..., 3:]; im = comp.over(im, snowfall(7, 34, 21, 1.6) * mb)
    def fig(n, pose, h, mood, z0, foc, cx, cy, **ex): cam = Camera3D((0, -3.2, z0), (0, 0, z0), foc, cx=cx, cy=cy); F = who(n); F.pose(pose).place(0, 0, 0, h); return F.draw(cam, 0, light=(-.5, .7, .45), rim=dict(dir=(.5, .5, -.55), col='#fff0c0' if n == 'messi' else '#c9fbff', thr=.55, amt=0.), pal=dict(mul='#fff6ea', shmul='#cdb0cc'), expr=dict(mood=mood, **ex))
    im = comp.over(im, fig('messi', P(SKYPT, hL=(.34, .10, -.47), eL=(1, -.55, 0), gL='fist', nck=(0, 0, 0), hed=(2, 0, 8), hR=(.34, .10, -.47), gR='fist', eR=(1, -.55, 0)), PI + .30, 'grin', 1.42, 3700, 720, 560) * m); a, b = a - [40, -6], b + [40, -6]; c = Cel(W, H); c.line(np.array([a, b]), 44, INK_, taper=(0, 0)); c.line(np.array([a, b]), 20, '#fffdf4', taper=(0, 0)); im = comp.over(im, c.layer())
    im = word(im, 'MESSI', 44, 735, 215, PEARL, at='l', rot=8, low='#ffd35a'); im = comp.over(im, fig('m11', P(ac.COOL, nck=(6, 0, 0), hed=(6, 0, -4), hR=(.16, .12, .93), eR=(1, .15, -.1), gR='fist', wR=(0, 0, 0)), PI - .16, 'firm', 1.45, 3400, 560, 1520))
    im = word(im, 'NUMBER 11', 40, 1760, 182, PEARL, at='l', rot=8, low='#8ff0ff'); im = word(im, 'VS', 850, 965, 300, '#ffffff', rot=8, low='#ffd35a'); im = word(im, 'WHO WINS?', W / 2, 128, 146, '#ffffff', low='#ffd35a')
    q = comp.to8(comp.finish(im, 0, bloom=.16, vig=.08, grain=0., soft=.0), 0); comp.save(dst + '.png', q); Image.fromarray(q).save(dst + '.jpg', quality=93, subsampling=0); st_ = Image.fromarray(q); s_ = Image.new('RGB', (900, 960), '#181818'); s_.paste(st_.resize((540, 960), Image.LANCZOS), (0, 0)); s_.paste(st_.resize((203, 360), Image.LANCZOS), (570, 30)); s_.paste(st_.resize((90, 160), Image.LANCZOS), (570, 430)); s_.save('qa/duel/thumb2.png')


SHOTS = [('zig', 50, (0, 0)), ('chip', 34, (0, 0)), ('lob', 44, (0, 0)), ('sky', 40, (1, 0)), ('glove', 46, (1, 0)), ('ghost', 46, (1, 0)), ('hit', 36, (1, 0)), ('net', 42, (1, 0)), ('clash', 42, (1, 1)), ('rise', 68, (1, 1)), ('net3', 42, (1, 1)), ('fist', 102, None), ('again', 56, None)]
GOALS = dict(lob=(27, (1, 0), 0), net=(20, (1, 1), 1), net3=(10, (1, 2), 1)); START = {}; N = 0
for _s in SHOTS: START[_s[0]] = N; N += _s[1]
sh.__dict__.update({k: v for k, v in list(globals().items()) if k.startswith('s_')}); sh.__dict__.update(SHOTS=SHOTS, GOALS=GOALS, START=START, N=N, score=score, thumb=thumb, DIR='out/short2', OUT='out/messi_vs_11_short.mp4')
if __name__ == '__main__': sh.main()
