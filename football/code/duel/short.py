"""SHORT: Ronaldo v Number 11, first to two, upright (1080 x 1920) for YouTube Shorts.  24 fps, drawn on twos; the last picture runs back into the first.
  python -m duel.short sheet SHOT[:from:to:step] ... | render [SHOT ...] | join | list"""
import os
os.environ.setdefault('NUMBA_CACHE_DIR', os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'cache', 'numba_short'))
import jj; jj.W, jj.H = getattr(jj, 'SIZE', (1080, 1920))                                                              # before anything else of the engine is loaded: every module takes its picture size from here
from duel.match import *
from duel import match as mt, ace as ac, strike, defend as df_
import sys, math, time, subprocess
assert (W, H) == getattr(jj, 'SIZE', (1080, 1920))
CRIM, INKR, CREAM = '#d3202f', '#160a12', '#fff1c4'
FIRE_T, INK_T = ('#e2461c', '#ffb52e', '#fff6d2'), (INKR, CRIM, CREAM)
PAPER_R = (('#ef4351', '#b81a2a'), ('#fff1c4', '#e6cf96'), ('#ffffff', '#e6cf96'), '#1d0a14')
DEAD = dict(dead=1); DIR, OUT = 'out/short', 'out/ronaldo_vs_11_short.mp4'


def ink(im, mode=0):
    """impact drawing in ink, crimson and paper"""
    q = gold(im, mode); a = rgb('#ffb52e'); m = np.clip(1 - np.abs(q - a).sum(-1, keepdims=True) * 2.5, 0, 1); return (q * (1 - m) + rgb('#dc2436') * m).astype(f32)


def score(im, a, b, t=99, up=None, y=158):
    """the score, top middle, clear of the app's own buttons"""
    c = Cel(W, H); sl = 13; P4 = lambda x0, x1, y0, y1: np.array([(x0 + sl, y0), (x1 + sl, y0), (x1 - sl, y1), (x0 - sl, y1)], float); x, y1 = 150, y + 70
    c.fill(P4(x - 9, x + 789, y - 9, y1 + 9), INK_, .92); c.fill(P4(x, x + 300, y, y1), PEARL); c.fill(P4(x, x + 16, y, y1), GOLD); c.fill(P4(x + 300, x + 480, y, y1), INK_); c.fill(P4(x + 480, x + 780, y, y1), CRIM); c.fill(P4(x + 764, x + 780, y, y1), CREAM); im = comp.over(im, c.layer()); m = y + 35
    j = [1 + .9 * math.exp(-t * .22) * abs(math.cos(t * .45)) if up == q else 1. for q in (0, 1)]
    im = word(im, 'RONALDO', x + 158, m, 46, INK_, PEARL, 0, drop=0); im = word(im, 'NUMBER 11', x + 620, m, 42, PEARL, CRIM, 0, drop=0)
    im = word(im, str(a), x + 344, m, 60, GOLD, INK_, 0, k=j[0], drop=0); im = word(im, '–', x + 390, m, 44, PEARL, INK_, 0, drop=0); return word(im, str(b), x + 436, m, 60, '#ff6a72', INK_, 0, k=j[1], drop=0)


def fire_on(s, pts, w, t, depth, seed=5, a=1.):
    """a tongue of flame along picture points, put at a depth"""
    q = np.asarray(pts, float)
    if len(q) < 3 or np.abs(q).max() > 6000 or np.hypot(*(q[0] - q[-1])) < 30: return
    L = Cel(W, H); flame_stream(L, spl(q, n=6), w, t, seed, smooth=.7); s.items.append((depth, L.layer() * a))


def strokes(c, p, d, n, L, f, seed=0, w=20):
    """loose brush strokes of black, crimson and cream streaming along d"""
    d = unit(np.asarray(d, float)); o = np.array([-d[1], d[0]])
    for i in range(n):
        g = h1(seed, i, f // 2); a = p + o * (g - .5) * w * 7 + d * L * (h1(seed, i, 3) - .5); c.line(np.array([a, a + d * L * .5 + o * 14 * math.sin(i + f), a + d * L * (.7 + .6 * h1(seed, i, 7))]), w * (.4 + h1(seed, i, 9)), (INKR, CRIM, INKR, CREAM)[i % 4], taper=(.1, .8), seed=i)


KX = -.9                                                                                        # the keeper's line
def kid(s, f, t, ball, y0, side, k=1., high=True, short=.09, drift=0., head=None, **ex):
    """the keeper: small steps on the ball's line until the shot is struck (f = t), then the save"""
    a, f0, _e = _aim(ball, y0, side, t, k, high, short); g = (f - t) / k
    if g < -5: pose, y, z = df_.shuffle((f - t) * .16, 1 if drift > 0 else -1), y0 - drift * min(1., (-5 - g) / 14.), 0.; z = .015 * abs(math.sin((f - t) * .5))
    else: pose, y, z = df_.save(g, side, a['dist'], a['up'], high); y += y0
    if head is not None and g > 26: pose = P(pose, hed=tuple(np.asarray(pose['hed']) + np.array(head) * ease((g - 26) / 8.)))
    n = lambda q: float(np.interp(q, [20.5, 23], [0, 1])); s.player('kid', pose, KX, y, z, W_, 'firm' if g < 3 else 'shout', look=(0, .3), **dict(dict(wide=1) if 3 <= g < 30 else {}, **ex))
    dust(s, KX, y0 + side * .1, (g - 7) / 24., 12, 5, 0, .8); dust(s, KX, y + side * .5, (g - 20.5) / 24., 22, 6, 0, .9); return a


@functools.lru_cache(None)
def _aim(ball, y0, side, t, k, high, short): return df_.reach(who('kid').body, KX, y0, ball, t, side, k, high, short)


# ------------------------------------------------------------------ 1  who against whom
MID = lambda off=0.: np.array([(0, 1010 + off), (W, 850 + off)], float)
def panel(which, f, slide=0., zoom=1., down=0, pop=False):
    """one half of the card, as a layer over the whole picture; slide moves it sideways"""
    a, b = MID(); P_ = np.array([(0, 0), (W, 0), b, a]) if which == 0 else np.array([a, b, (W, H), (0, H)]); c = Cel(W, H); c.fill(P_, GOLD if which == 0 else '#8d1423'); c.clip(P_); sg = 1 if which == 0 else -1
    for i in range(-6, 22): x = i * 150 + (f * 10 * sg) % 150; c.fill(np.array([(x, 0), (x + 66, 0), (x - 300, H), (x - 366, H)], float), '#f8cb58' if which == 0 else '#a91c2e')
    if which == 0: flames(c, np.array([(-60, 1080), (300, 1030), (700, 960), (W + 60, 930)]), 640, f / 24., 3, hot=True, lw=2.2)
    else:
        for i in range(5): strokes(c, np.array([540., 1050 + 190 * i]), (1, -.16), 5, 1100, f, 11 + i, 26)
    c.unclip(); L = c.layer(); m = Cel(W, H); m.fill(P_, '#ffffff'); m = m.layer()[..., 3:]
    if which == 0: n, pose, h, mood, ex = 'ronaldo', P(PROUD, hed=(2, 0, 10)), PI + .34, 'grin', {}
    else: n, pose, h, mood, ex = 'ace', P(ac.COOL, hed=(3, 0, -8)), PI - .34, 'calm', DEAD
    F = who(n); H_ = F.body.get('H', 1.87) if isinstance(F.body, dict) else getattr(F.body, 'H', 1.87); z0 = H_ * .925; k = 1 + .0016 * f; cam = Camera3D((0, -3.2, z0 - .10), (0, 0, z0 - .12), 3150 * k * zoom, cx=700 if which == 0 else 390, cy=(545 if which == 0 else 1290) + down); F.pose(idle(pose, f * 2)).place(0, 0, 0, h); G_ = F.draw(cam, 0, light=(-.5, .7, .45), rim=dict(dir=(.5, .5, -.55), col='#fff0c0', thr=.55, amt=.9), pal=dict(mul='#fff6ea', shmul='#cdb0cc'), expr=dict(mood=mood, **ex))
    if pop: return L, G_
    G_ = G_ * m
    L = G_ + L * (1 - G_[..., 3:])
    if slide: L = cv2.warpAffine(L, np.float32([[1, 0, 0], [0, 1, slide]]), (W, H))
    return L


def card(im, f, s0, s1):
    for w_, sl in ((0, s0), (1, s1)): im = comp.over(im, panel(w_, f, sl))
    im = word(im, 'RONALDO', 50, 830 + s0, 150, PEARL, at='l', rot=8, low='#ffe08a'); im = word(im, 'NUMBER 11', 48, 1500 + s1, 158, PEARL, at='l', rot=8, low='#ffb0a8')
    if max(abs(s0), abs(s1)) < 90: a, b = MID(); c = Cel(W, H); c.line(np.array([a - [40, -6], b + [40, -6]]), 30, INK_, taper=(0, 0)); c.line(np.array([a - [40, -6], b + [40, -6]]), 13, '#fffdf4', taper=(0, 0)); im = comp.over(im, c.layer() * (1 - max(abs(s0), abs(s1)) / 90.))
    return im


def thumb(dst='out/ronaldo_vs_11_thumbnail'):
    """the first scene as a still that reads at the size of a stamp"""
    f = 26; im = np.zeros((H, W, 3), f32) + rgb(INK_)
    A, B = panel(0, f, 0, 1.26, 95, True), panel(1, f, 0, 1.40, 95, True); a, b = MID(); m = Cel(W, H); m.fill(np.array([(0, 0), (W, 0), b, a]), '#ffffff'); m = m.layer()[..., 3:]
    im = burst(comp.over(im, A[0]), 640, 420, 420, 60, '#fff3c4', 3, 7, .55); im = comp.over(im, A[1] * m); im = comp.over(im, B[0]); a, b = a - [40, -6], b + [40, -6]; c = Cel(W, H); c.line(np.array([a, b]), 44, INK_, taper=(0, 0)); c.line(np.array([a, b]), 20, '#fffdf4', taper=(0, 0)); im = comp.over(comp.over(im, c.layer()), B[1])      # number eleven breaks out of the frame
    im = word(im, 'RONALDO', 44, 815, 190, PEARL, at='l', rot=8, low='#ffd35a'); im = word(im, 'NUMBER 11', 40, 1735, 182, PEARL, at='l', rot=8, low='#ff9a94'); im = word(im, 'VS', 835, 985, 320, '#ffffff', rot=8, low='#ffd35a'); im = word(im, 'WHO WINS?', W / 2, 128, 146, '#ffffff', low='#ffd35a')
    q = comp.to8(comp.finish(im, 0, bloom=.16, vig=.08, grain=0., soft=.0), 0); comp.save(dst + '.png', q); Image.fromarray(q).save(dst + '.jpg', quality=93, subsampling=0)
    st_ = Image.fromarray(q); sh = Image.new('RGB', (900, 960), '#181818'); sh.paste(st_.resize((540, 960), Image.LANCZOS), (0, 0)); sh.paste(st_.resize((203, 360), Image.LANCZOS), (570, 30)); sh.paste(st_.resize((90, 160), Image.LANCZOS), (570, 430)); sh.save('qa/duel/thumb.png')


def s_hook(f):
    im = card(np.zeros((H, W, 3), f32) + rgb(INK_), f, 0, 0); e = math.exp(-f * .3)
    q, a = slam(f - 4, 2.4, 5); im = burst(im, 850, 905, 200, 60, '#fffdf4', f // 2, 7, .8 * math.exp(-max(0, f - 6) * .12)) if f >= 4 else im; im = word(im, 'VS', 850, 915, 230, '#ffffff', k=q, a=a, rot=8, low='#ffd35a')
    q, a = slam(f - 16, 1.8, 5); im = word(im, 'FIRST TO 2 GOALS', W / 2, 196, 96, '#ffffff', k=q, a=a, low='#ffd35a')
    return shot_move(im, f, 14 * math.exp(-max(0, f - 6) * .2) if f >= 6 else 2, 1.03, seed=1)


# ------------------------------------------------------------------ 2  nose to nose
X1 = -20.
def s_face(f):
    k = ease(f / 34.); cam = Camera3D((X1 + .16 - .32 * k, -3.6 + .5 * k, .34 + .5 * k), (X1, 0, 1.02 + .46 * k), 1560 + 1150 * k, roll=.05 - .03 * k); s = Arena(cam, f, .5, 4.); b = .006 * math.sin(f * .9)
    s.player('ronaldo', idle(FACE, f * 2), X1 - .50 + b, 0, 0, E_, 'firm' if f < 22 else 'grin'); s.player('ace', idle(P(FACE, hed=(-14, 0, 0)), f * 2 + 9), X1 + .50 - b, 0, 0, W_, 'firm'); s.ball((X1, -.40, .125), .4); im = s.render(); a, b_ = px(cam, (X1 - .22, 0, 1.70)), px(cam, (X1 + .22, 0, 1.62)); m = (a + b_) / 2
    if f >= 8:
        c = Cel(W, H); g = f // 2; zap(c, a, m + [0, 9 * math.sin(g)], 11, 31 + g, .7, '#c33d10', '#ffc23a'); zap(c, b_, m + [0, 9 * math.sin(g)], 11, 57 + g, .7, INKR, CRIM, CREAM); stars(c, [m, m + [22, -40], m + [-30, 26]], 60, f); im = comp.over(comp.glow(im, m[0], m[1], 300, '#ffdca0', .5), c.layer())
    q, a = slam(f - 26, 1.7, 5); im = word(im, 'FWEEEET!', W / 2, 420, 170, '#ffffff', k=q, a=a, rot=7, low='#ffe08a'); return shot_move(im, f, 9 * math.exp(-(f - 26) * .3) if f >= 26 else 1.8, 1.04, seed=2)


# ------------------------------------------------------------------ 3  the step-over
def s_beat(f):
    """Ronaldo straight at us; the shoulder goes one way, the ball the other"""
    x0 = -20.; cam = Camera3D((x0 + 3.7, .85, .50), (x0 - 2., -.10, 1.02), 1480); s = Arena(cam, f + 40, .5, 4.2); x = x0 + lerp(f, (0, -8.6), (22, -2.3), (30, -1.35), (40, .7), (52, 2.6)); y = lerp(f, (0, .15), (14, -.10), (24, -.62), (29, -.60), (37, .80), (52, .95)); run = sprint((x - x0) / 3.1)
    FEINT = P(run, pel=(10, 16, 14), cst=(8, 10, -8), hed=(-8, -8, 0), hL=(.62, .30, -.10), hR=(.80, .10, .02), gL='open', gR='open'); pose = run if f < 20 else seq(f, [(20, run, 'io'), (25, FEINT, 'hold'), (29, FEINT, 'out'), (34, run, 'hold')]) if f < 34 else run; h = E_ + lerp(f, (0, .05), (22, .20), (28, .1), (31, -.65), (38, -.10), (52, 0))
    sp_ = sprint(f * .105); ax = x0 + lerp(f, (0, -1.75), (20, -.35), (27, -.42), (34, -.10), (38, .10), (52, 2.35)); ya = lerp(f, (0, .02), (10, -.12), (20, -.16), (27, -.40), (34, -.42), (52, .02)); ha = lerp(f, (0, W_ + .45), (20, W_ + .45), (27, W_ + .05), (31, W_ + .25), (39, E_ + 2 * PI + .22), (52, E_ + 2 * PI + .10))
    pa = df_.jockey(f * .16) if f < 20 else seq(f, [(20, df_.jockey(3.2), 'in'), (25, df_.POKE, 'hold'), (28, df_.POKE, 'io'), (33, df_.PLANT, 'io'), (38, sprint(38 * .105), 'hold')]) if f < 38 else P(sp_, hR=(.34, .82, -.16), eR=(.8, -.5, -.6), gR='splay') if f > 43 else sp_       # steer him back, poke at the ball, flip the hips, chase
    s.player('ace', pa, ax, ya, 0, ha, 'firm' if f < 24 else 'rage'); dust(s, ax, ya, (f - 33) / 24., 20, 4, 1.2, 1.); t = f / 24.
    if x < cam.eye[0] - 1.0: s.player('ronaldo', pose, x, y, 0, h, 'firm' if f < 26 else 'grin')
    bx = x + .55 + .12 * abs(math.sin(f * .5)); by = y + (.12 if f < 24 else lerp(f, (24, .12), (30, .62), (36, .10))); bx < cam.eye[0] - .5 and s.ball((bx, by, .125), f * .6, front=.2)
    for j in range(max(0, f - 14), f, 2):                                                       # his footprints burn
        X = x0 + lerp(j, (0, -8.6), (22, -2.3), (30, -1.35), (40, .7), (52, 2.6)); Y = lerp(j, (0, .15), (14, -.10), (24, -.62), (29, -.60), (37, .80), (52, .95)) + .10 * (-1) ** (j // 2); q, z = cam.project(np.array([(X, Y, 0), (X, Y, .5 * (1 - (f - j) / 15.))])); sc = q[0, 1] - q[1, 1]
        if z.min() > .9 and sc > 12: L = Cel(W, H); flames(L, np.array([q[0] - [sc * .4, 0], q[0] + [0, sc * .06], q[0] + [sc * .4, 0]]), sc, t, j, hot=True, lw=1.6); s.items.append((float(z[0]) + .1, L.layer()))
    im = s.render()
    if 29 <= f < 40: q = px(cam, (x0 - .4, .3, .6)); im = burst(im, q[0], q[1], 330, 50, '#ffe9b0', f, 8, .75 * (1 - (f - 29) / 11.))
    return shot_move(speed(im, f, .35, 20), f, 7 * math.exp(-(f - 30) * .2) if f >= 30 else 2.4, 1.04, seed=3)


# ------------------------------------------------------------------ 4  the fire shot, seen over his shoulder
SHOT7 = move('long_shot', (-13.5, 0.), goal=(-2.6, 2.0))
def s_fire(f):
    hit = 16; df = f - hit if f <= hit else 0 if f <= hit + 2 else (f - hit - 2); m = SHOT7; c = m.touch(who('ronaldo').body); k = ease(f / 30.); cam = Camera3D((-13.5 - 3.3 + .3 * k, -1.05, .46), (-13.5 + 1.2, -.42, 1.14), 1500 + 160 * k, roll=-.04); s = Arena(cam, f + 100, .6, 2.6); s.goal(0); kid(s, f, hit + 2, _fire7, .05, -1, 2.2, drift=.5); play(s, m, 'ronaldo', df, 'firm' if f < 13 else 'shout', smear=True)
    xs, ys = -13.5 + lerp(f, (0, -.7), (7, .55), (14, 1.55), (20, 2.25), (30, 2.62)), lerp(f, (0, -3.0), (7, -1.85), (14, -.95), (20, -.42), (30, -.18)); s.player('ace', sprint(f * .11) if f < 7 else seq(f, [(7, sprint(.77), 'io'), (11, df_.SLIDE, 'hold'), (30, df_.SLIDE, 'hold')]), xs, ys, 0, E_ + .72, 'rage' if f < 24 else 'shout')
    for j in range(10, 26, 3): dust(s, -13.5 + lerp(j, (7, .55), (14, 1.55), (20, 2.25), (30, 2.62)) + .3, lerp(j, (7, -1.85), (14, -.95), (20, -.42), (30, -.18)) + .2, (f - j) / 24., 14, j, 1.4, .8)
    g = V(0, -2.6, 2.0) - c; B_ = lambda q: c + g * max(0, q) / 24. + V(0, 0, .7 * math.sin(PI * min(1, max(0, q) / 24.))); b = B_(df); s.ball(b, f * .5, front=.4 if df < 1 else 0); t = f / 24.; dust(s, c[0], c[1], (f - hit) / 24., 26, 3, 1.4, 1.1)
    if df > 0: fire_on(s, [px(cam, B_(q)) for q in np.linspace(df, max(0, df - 6), 9)], float(cam.scale(b)) * .24 + 5, t, float(cam.cam(b)[2]) + .1, 9)
    k_ = Skel(who('ronaldo').body, *m.at(df)); ft = px(cam, k_.an['R']); im = s.render(); im = comp.glow(im, ft[0], ft[1], 420, '#ff9a3c', .6 * ease(f / 12.)); q = px(cam, c); im = put(im, embers(f, 50, 3, gain=.8))
    if hit <= f < hit + 4: im = burst(gold(im, (f - hit) // 2), q[0], q[1], 200, 100, '#fff7e4' if f > hit else '#1c0d18', f, 14)
    elif f >= hit + 4: im = burst(im, q[0], q[1], 300, 60, '#ffe9b0', f, 10, .7 * math.exp(-(f - hit - 4) * .2))
    if f >= hit: a, o = slam(f - hit, 1.9, 4); im = word(im, 'BOOM!', 560, 400, 230, '#ffffff', k=a, a=o * (1 - ease((f - hit - 16) / 6.)), rot=8, low='#ffb52e')
    return shot_move(im, f, 18 * math.exp(-(f - hit) * .18) if f >= hit else 2, 1.05, seed=4)


def _fire7(f): return mt.fireball((f - 49.7) / 2.2 + 11.4)


# ------------------------------------------------------------------ 5  one - nil
def s_net1(f):
    cam = Camera3D((-8.2, .2, .85), (0, -1.55, 1.72 + .2 * ease((f - 14) / 10.)), 1950 + 160 * ease(f / 20.)); s = Arena(cam, f + 160, .5 + .5 * ease((f - 15) / 4.), 2.8); hz = f - 16; s.goal(0, (-2.95, 1.86), .95 * math.sin(min(1, hz / 3.) * PI / 2) * math.exp(-max(0, hz - 3) * .06) if hz > 0 else 0)
    kid(s, f, -3, mt.fireball, .05, -1, head=(0, 0, 34)); b = mt.fireball(f); s.ball(b, f * .6, front=.3 if f < 12 else 0); t = f / 24.; n = min(f, 16)
    if 1 < f < 22: fire_on(s, [px(cam, mt.fireball(q)) for q in np.linspace(n, max(0, n - 7.5), 12)], float(cam.scale(mt.fireball(n))) * .21 * (1 - ease((f - 17) / 5.)) + 1, t, float(cam.cam(b)[2]) + (.05 if f < 14 else -.2))
    im = s.render(); q = px(cam, V(1.42, -2.95, 1.86))
    if hz >= 0:
        e = math.exp(-hz * .15); im = burst(comp.glow(im, q[0], q[1], 620, '#ffb14a', .7 * e), q[0], q[1], 220, 80, '#ffe9b0', f, 12, .9 * e); L = Cel(W, H); a = max(0, 1 - hz / 26.); r = 120 + 90 * out(hz / 8., 3)
        if a > .05: [flame_stream(L, np.c_[q[0] + r * np.cos(v), q[1] + r * .92 * np.sin(v)], 46 * a, t, 21 + i, smooth=.5) for i, v in enumerate((np.linspace(-1.9, 1.5, 26), np.linspace(1.2, 4.7, 26)))]; im = comp.over(im, L.layer())
    if f >= 19: im = comp.over(im, paper('GOAL!', f - 19, 270, 56, 470, W / 2, 212, SUN))
    return shot_move(im, f, 15 * math.exp(-hz * .2) if hz >= 0 else 2, 1.05, seed=5)


# ------------------------------------------------------------------ 6  you know the word
def s_siu7(f):
    land = 26; x0 = -8.; u = f - land; near = 1 - ease(f / 9.); cam = Camera3D((x0 - .30, -5.0 - .9 * near + .5 * ease(u / 30.), .55 + .25 * near), (x0, 0, 1.36 - .20 * near - .16 * ease((u + 2) / 6.) + .42 * math.sin(min(1, max(0, (f - 6) / 20.)) * PI)), 2250 + 420 * ease((u + 2) / 6.)); s = Arena(cam, f + 210, 1., 3.4); pose, x, y, z, h = mt.siu_move(f, land, ((.75, -1.75), (0, -1.1))); t = f / 24.
    if 0 <= u < 20: q, zz = cam.project(np.array([(x0, 0, 0)], float)); sc = cam.f / zz[0]; e = max(0, 1 - u / 20.); L = Cel(W, H); flame_ring(L, q[0, 0], q[0, 1], sc * (.6 + 1.0 * out(u / 12., 3)), sc * (.10 + .20 * out(u / 12., 3)), sc * .62 * e, t, 5, n=34); s.items.append((float(zz[0]) + .8, L.layer()))
    s.player('ronaldo', pose, x0 + x, y, z, h, 'grin' if f < 8 else 'shout'); [dust(s, x0 + o, y, u / 24., 26, 2 + i, 0, 1.) for i, o in enumerate((-.4, .4))]; im = s.render(paper('SIUUU!', u - 1, 330, 58, 480, W / 2, 192, SUN, step=1.4) if u >= 1 else None)
    if u >= 0: im = burst(im, W / 2, H * .55, 800, 60, '#fff6dc', f // 2, 7, .75 * math.exp(-u * .03)); im = ce.bits(im, u, 90, 8, (GOLD, '#fff6e6', '#f0584a', '#ffd05a'))
    if u in (0, 2): im = burst(gold(im, u // 2), W / 2, H * .6, 330, 90, '#fff7e4' if u else '#1c0d18', f, 12)
    return shot_move(im, f, mt.shake_in(u), 1.04, seed=6)


# ------------------------------------------------------------------ 7  number eleven is not impressed
def s_eyes(f):
    k = ease(f / 36.); on = f >= 14; F = who('ace'); H_ = 1.62; cam = Camera3D((X1 + .02, -3.0, H_ - .06), (X1, 0, H_ - .08), 4700 + 700 * k + (2300 if on else 0)); s = Arena(cam, f + 262, .2, 7.); d = .45 if not on else .85; s.im = (s.im * (1 - d) + s.im * rgb('#d0283a') * d * .55).astype(f32); c = Cel(W, H)
    if on:
        for i in range(8): strokes(c, np.array([60. + 140 * i, 1250 - 120 * (i % 3)]), (.10 * (i - 4), -1), 5, 1200, f, 31 + i, 24)
    s.player('ace', P(ac.COOL, hed=(12 - 14 * ease((f - 10) / 5.), 0, 4)), X1, 0, 0, PI - .20, 'calm', wind=(.5, 0, .1) if on else None, **DEAD); im = s.render(c.layer() * .9 if on else None)
    if on: q = px(cam, (X1, -.1, H_ + .02)); e = math.exp(-(f - 14) * .16); im = burst(comp.glow(im, q[0], q[1], 520, '#ff5a5a', .35), q[0], q[1], 420, 60, CREAM, f // 2, 9, .3 + .6 * e)
    if f in (14, 15): im = ink(im, 1)
    a, o = slam(f - 18, 1.9, 4); im = word(im, 'MY TURN.', W / 2 - 20, 1470, 190, '#ffffff', k=a, a=o, rot=6, low='#ff8a88'); return shot_move(im, f, 11 * math.exp(-(f - 14) * .2) if on else 1., 1.04, seed=7)


# ------------------------------------------------------------------ 8  through the legs
def s_nut(f):
    xd = -15.; k = ease((f - 26) / 10.); cam = Camera3D((xd + 2.85, .10, .50 + .10 * k), (xd - 3., -.02, .92 - .10 * k), 1560); s = Arena(cam, f + 300, .4, 4.2); d = 26; xm = xd + lerp(f, (0, -7.4), (20, -1.75), (26, -1.45), (34, .2), (42, 2.9)); ym = lerp(f, (0, .25), (12, -.22), (20, .06), (26, .10), (34, .98), (44, 1.10)); hh = E_ + (.5 * math.sin(f * .55) if f < 18 else .45 if 27 <= f < 33 else 0); run = sprint((xm - xd) / 2.7)
    TK = P(TOUCH, fR=(.02, .30, .075), tR=(8, -10, 0)); pose = run if f < 16 else seq(f, [(16, run, 'io'), (19, P(WIND, fR=(.10, -.24, .16)), 'in'), (22, TK, 'hold'), (25, TK, 'io'), (29, run, 'hold')]) if f < 29 else run
    if xm < cam.eye[0] - .9: s.player('ace', pose, xm, ym, 0, hh, 'calm' if f < 27 else 'firm', **(DEAD if f < 27 else {}))
    keep = MATS['inside']; MATS['inside'] = ('#ffffff', '#fffaf0', '#fff2e6', '#4a3a48'); xr = xd + lerp(f, (0, -1.35), (19, -.05), (24, 0), (99, 0)); yr = lerp(f, (0, .15), (6, .10), (13, -.16), (19, .02), (24, 0), (99, 0)); hr = W_ + (.34 * math.sin(f * .33) * (1 - ease((f - 16) / 5.)) if f < 21 else 0)
    JK = df_.jockey(f * .16); TURN = P(df_.PLANT, pel=(26, -10, -30)); pr = JK if f < 18 else seq(f, [(18, JK, 'in'), (23, df_.STRETCH, 'hold'), (27, df_.STRETCH, 'io'), (34, UPSIDE, 'hold'), (40, P(UPSIDE, hed=(26, 0, 0)), 'io'), (45, TURN, 'hold')]); hr += PI * .8 * ease((f - 40) / 7.); s.player('ronaldo', pr, xr, yr, 0, hr, 'firm' if f < d else 'shout', **(dict(wide=1) if f >= d else {})); dust(s, xr, yr + .4, (f - 22) / 24., 14, 9, 0, .8); MATS['inside'] = keep
    path = lambda q: V(xd + lerp(q, (22, -1.10), (26, -.35), (30, .55), (36, 1.95), (40, 3.2)), .02 + .012 * (q - 22), .125); B_ = V(xm + .62 + .12 * abs(math.sin(f * .5)), ym * .9, .125) if f < 20 else path(22) * ((f - 20) / 2.) + V(xm + .62, ym * .9, .125) * (1 - (f - 20) / 2.) if f < 22 else path(f)
    if f < 38: s.ball(B_, f * .5, front=0 if f < 26 else .1)
    if 23 <= f < 44: L = trail(cam, [path(q) for q in np.linspace(min(f, 37), max(22, f - 9), 6)], .16, INK_T, .95); s.items.append((float(cam.cam(B_)[2]) + .14 if f < 38 else .5, L * max(0, 1 - max(0, f - 38) / 5.)))
    im = s.render()
    if d <= f < d + 9: q = px(cam, (xd, 0, .35)); im = burst(im, q[0], q[1], 260, 54, CREAM, f, 8, .8 * (1 - (f - d) / 9.))
    if f >= d + 5: a, o = slam(f - d - 5, 2., 4); im = word(im, '?!', 800, 520, 300, '#ffffff', k=a, a=o, rot=-8, low='#ff8a88')
    return shot_move(im, f, 6 * math.exp(-(f - d) * .3) if f >= d else 1.8, 1.04, seed=8)


# ------------------------------------------------------------------ 9  the strike of the picture
SHOT11 = move('long_shot', (-12., 0.), goal=(2.6, 2.1))
def s_hit11(f):
    hit = 16; df = f - hit if f <= hit else 0 if f <= hit + 4 else min(5., (f - hit - 4) * .5); m = SHOT11; body = who('ace').body; c = m.touch(body); k = ease((f - hit) / 24.); tt = f if f <= hit else hit if f <= hit + 4 else hit + (f - hit - 4) * .55; cam = Camera3D((-12 + .97, -4.7, .50), (-12 + .30 + .12 * k, 0, 1.05 + .04 * k), 2380 + 160 * k, roll=.05); s = Arena(cam, f + 360, .5, 4.2); s.goal(0); play(s, m, 'ace', df, 'firm' if f < hit else 'shout', smear=True, wind=None)
    xs = lambda q: -12 + lerp(q, (0, -4.6), (9, -1.95), (16, -.62), (22, .12), (30, .52)); s.player('ronaldo', sprint(tt * .11) if tt < 9 else seq(tt, [(9, sprint(.99), 'io'), (13, df_.SLIDE, 'hold'), (40, df_.SLIDE, 'hold')]), xs(tt), .78 - .16 * ease((tt - 8) / 12.), 0, E_ - .10, 'rage' if tt < 20 else 'shout')
    for j in range(12, 30, 3): dust(s, xs(j) + .4, .6, (tt - j) / 24., 16, j, 1.6, .9)
    d = unit(V(1, .12, .34)); u = max(0, f - hit - 4); b = c + d * (.055 * u + .0024 * u * u); s.ball(b, f * .35, front=.5); dust(s, c[0], c[1], (f - hit) / 40., 28, 3, 1.2, 1.); 
    if u > 1: P_ = [c + d * (.055 * v + .0024 * v * v) for v in np.linspace(u, 0, 8)]; s.items.append((float(cam.cam(b)[2]) + .2, trail(cam, P_, .26, INK_T, 1.)))
    im = s.render(); q = px(cam, c); a = ease(f / 14.)
    if f < hit: im = im * (1 - .30 * a) + im * rgb('#ff6a6a') * .30 * a; im = comp.glow(im, q[0], q[1], 260, '#ff5a5a', .5 * a)
    if hit <= f < hit + 4: im = burst(ink(im, (f - hit) // 2), q[0], q[1], 190, 110, CREAM if f > hit + 1 else INKR, f, 14)
    elif f >= hit + 4: g = Cel(W, H); kit.focus_lines(g, q[0], q[1], 760, n=44, w=7, col=CREAM, seed=f // 2, ry=1.1); im = comp.over(im, g.layer() * .5)
    return shot_move(im, f, 18 * math.exp(-(f - hit) * .18) if f >= hit else 2, 1.05, seed=9)


# ------------------------------------------------------------------ 10  all square, seen from behind the net
def curl(t): A, B, N_ = V(-11., .3, .5), V(0, 2.62, 2.05), V(1.42, 2.86, 1.88); return A * (1 - t / 15.) + B * t / 15. + V(0, 1.5 * math.sin(PI * t / 15.), .9 * math.sin(PI * t / 15.)) if t < 15 else B * (1 - (t - 15) / 3.) + N_ * (t - 15) / 3. if t < 18 else V(1.40, 2.86, max(.125, 1.88 - .0095 * (t - 21) ** 2 * (t > 21)))
def s_net2(f):
    cam = Camera3D((5.2, 3.0, 1.0), (0, 1.95, 1.66), 1520 + 5 * f); s = Arena(cam, f + 410, .5 + .5 * ease((f - 17) / 4.), 2.8); hz = f - 18
    kid(s, f, 0, curl, .05, 1, head=(0, 0, -30)); s.player('ace', idle(ac.COOL, f * 2) if f > 8 else m_fol(f), -11.6, .2, 0, E_, 'calm'); s.player('ronaldo', seq(f, [(0, df_.SLIDE, 'hold'), (8, df_.SLIDE, 'io'), (18, df_.KNEEL, 'io'), (30, P(FACE, hL=(.12, .22, .42), hR=(.12, .22, .42), eL=(1, 0, .4), eR=(1, 0, .4), gL='open', gR='open', hed=(14, 0, 0)), 'hold')]), -11.2, 1.5, 0, E_, 'shout', wide=1)
    b = curl(f); s.ball(b, f * .6); n = min(f, 18)
    if 1 < f < 26: s.items.append((float(cam.cam(b)[2]) + .1, trail(cam, [curl(q) for q in np.linspace(n, max(0, n - 7), 12)], .24, INK_T, 1 - ease((f - 19) / 6.))))
    im = s.render(); s.im = im; s.goal(0, (2.86, 1.88), .95 * math.sin(min(1, hz / 3.) * PI / 2) * math.exp(-max(0, hz - 3) * .06) if hz > 0 else 0); im = s.im; q = px(cam, V(1.42, 2.86, 1.88))
    if hz >= 0: e = math.exp(-hz * .15); L = Cel(W, H); shards(L, q[0], q[1], hz / 24., 6, 34, 1500, 4, 40, black=INKR, red=CRIM, r0=60); im = comp.over(burst(comp.glow(im, q[0], q[1], 560, '#ff6a6a', .6 * e), q[0], q[1], 230, 80, CREAM, f, 12, .9 * e), L.layer())
    if f >= 21: im = comp.over(im, paper('GOAL!', f - 21, 270, 56, 470, W / 2, 212, PAPER_R))
    return shot_move(im, f, 15 * math.exp(-hz * .2) if hz >= 0 else 2, 1.05, seed=10)


def m_fol(f): return SHOT11.at(9 + f)[0]


# ------------------------------------------------------------------ 11  shoulder to shoulder
def s_race(f):
    x = -16. + .20 * f; cam = Camera3D((x + 3.5 - .012 * f, 0, .42), (x, 0, 1.50), 1500 + 6 * f, roll=.03 * math.sin(f * .2)); s = Arena(cam, f + 460, .8, 4.2); j = .035 * math.sin(f * .55); up = dict(nck=(-12, 0, 0), hed=(-12, 0, 0))
    s.player('ronaldo', P(sprint(f * .105), **up), x + .10 * math.sin(f * .2), -.36 + j, 0, E_, 'rage' if f > 20 else 'firm', look=(0, .4)); s.player('ace', P(sprint(f * .105 + .46), **up), x - .10 * math.sin(f * .2), .38 + j, 0, E_, 'rage' if f > 20 else 'firm', look=(0, .4)); t = f / 24.
    c = Cel(W, H); pr, pa = px(cam, (x - .6, -.36, 1.0)), px(cam, (x - .6, .38, 1.0)); flame_stream(c, spl(np.array([pr + [-20, 260], pr + [-190, 40], pr + [-300, -260], pr + [-330, -620]]), n=6), 130, t, 4, smooth=.6); L = c.layer(); c = Cel(W, H); [strokes(c, pa + [60 + 50 * i, 100 - 150 * i], (.35, -1), 6, 620, f, 71 + i, 24) for i in range(4)]; s.items.append((99., L + c.layer() * (1 - L[..., 3:])))
    for q in range(max(0, f - 16), f, 3): dust(s, -16. + .20 * q - .1, .37 * (-1) ** (q // 3), (f - q) / 24., 12, q, -1.4, .9)
    im = speed(s.render(), f, .35, 22); a, o = slam(f - 6, 1.9, 5); im = word(im, 'NEXT GOAL', W / 2, 360, 158, '#ffffff', k=a, a=o, rot=5, low='#ffd35a'); a, o = slam(f - 12, 1.9, 5); im = word(im, 'WINS!', W / 2, 520, 180, '#ffffff', k=a, a=o, rot=5, low='#ff8a88'); return shot_move(im, f, 3 + 6 * math.exp(-max(0, f - 12) * .3) * (f >= 12), 1.05, seed=11)


# ------------------------------------------------------------------ 12  one ball, two leaps
OVER11 = move('bicycle_kick', (-6.4, 0.), jump=(-9, 11, 1.05), goal=(.7, 1.2), h=W_)
OVER11.keys = [(d, P(p, hL=(.46, .16, -.66), eL=(1, -.3, .2)) if -7 < d < 10 else p, e) for d, p, e in OVER11.keys]
def s_leap(f):
    hit = 56; df = lerp(f, (0, -14), (10, -9), (20, -5.2), (48, -1.5), (hit, 0), (hit + 5, 0), (hit + 13, 4), (hit + 24, 9)); m = OVER11; body = who('ace').body; c = m.touch(body); k = ease((f - 8) / 38.); an = -.30 + .42 * k; R_ = 5.3 - .5 * k; mx = -6.75
    cam = Camera3D((mx + R_ * math.sin(an), -R_ * math.cos(an), .32), (mx + .06, 0, lerp(f, (0, 1.05), (12, 1.42), (30, 2.18), (hit + 6, 2.36), (hit + 24, 1.95))), 1900 + 330 * k, roll=-.05 * k); s = Arena(cam, f + 500, .7 if f < hit else 1., 3.4); s.goal(0); dk = ease((f - 12) / 14.) * (1 - .6 * ease((f - hit - 6) / 12.)); s.im = (s.im * (1 - .55 * dk) + s.im * rgb('#ff5a5a') * .34 * dk).astype(f32); kid(s, f, 68, _drop, -.45, 1, .82, high=False, short=.07, drift=.6)
    mv = mt.MOVES['header']; hd = [q for q in mv.keys]; dr_ = min(df, 6) if df < 0 else df * .9; ps = mv.at(dr_)[0]; t7 = lerp(f, (0, 0), (9, 0), (22, .55), (50, .93), (hit + 5, .95), (hit + 24, .25)); xr = c[0] - .78 + lerp(f, (0, -1.6), (10, -.34), (22, -.06), (99, 0)); s.player('ronaldo', P(ps, nck=(-16, 0, 0), hed=(-14, 0, 0)) if f < hit else ps, xr, .42, t7, E_, 'firm' if f < 26 else 'shout', look=(0, .3), **(dict(wide=1) if f >= hit else {}))
    play(s, m, 'ace', df, 'firm', smear=hit - 2 <= f < hit + 8); foot = lambda q: (lambda S: S.an['R'] + S.Rfoot['R'] @ np.array([0, .12, 0]))(Skel(body, *m.at(q))); g = V(0, .75, 1.35) - c; b = c + V(-.05 * -df, 0, -.36 * df - .004 * df * df) if df <= 0 else c + g * df / 9.; s.ball(b, f * .25, front=.5 if df >= -.5 else 0.); t = f / 24.; a = ease((f - 14) / 20.) * (1 - ease((f - hit - 8) / 10.)); q0, zz = cam.project(np.array([(xr, .42, 0)], float)); sc = cam.f / zz[0]
    if a > .02: fire_on(s, [px(cam, (xr - .05, .5, z)) for z in np.linspace(max(.3, t7 + .5), .02, 9)], sc * .26 * a, t, float(zz[0]) + .4, 7)
    fp_ = [px(cam, foot(q)) for q in np.linspace(df, max(-9, df - (3.6 if df < 1 else 4.5)), 12)]
    if a > .05: L = Cel(W, H); [L.line(np.array(fp_) + [0, o], sc * w_ * a, col, taper=(.05, .9), seed=i) for i, (w_, col, o) in enumerate(((.26, INKR, 0), (.17, CRIM, 4), (.06, CREAM, -6)))]; s.items.append((float(cam.cam(foot(df))[2]) + .06, L.layer()))
    im = s.render(); q = px(cam, c)
    if df < 0: im = comp.over(im, trail(cam, [c + V(-.05 * -(df - v), 0, -.36 * (df - v) - .004 * (df - v) ** 2) for v in np.linspace(0, 4, 8)], .15, ('#c9b48a', '#fff6e2'), .7))
    if df > 0: im = comp.over(comp.glow(im, q[0], q[1], 560, '#ff6a6a', .6 * math.exp(-(f - hit - 5) * .14)), trail(cam, [c + g * v / 9. for v in np.linspace(df, max(0, df - 5), 9)], .28, INK_T, 1.))
    if hit <= f < hit + 5: im = burst(ink(im, (f - hit) // 2 % 2), q[0], q[1], 180, 120, CREAM if f > hit + 1 else INKR, f, 14)
    elif f >= hit + 5: im = burst(im, q[0], q[1], 260, 70, CREAM, f, 10, .8 * math.exp(-(f - hit - 5) * .16))
    return shot_move(im, f, 20 * math.exp(-(f - hit) * .16) if f >= hit else 1.2 + 2.5 * k, 1.05, seed=12)


def _drop(f): return smash(f - 73)


# ------------------------------------------------------------------ 13  full stretch, and still not enough
SM_A, SM_B = V(-9., .1, 3.1), V(1.55, 1.28, 1.62)
def smash(f): return SM_A * (1 - f / 8.) + SM_B * f / 8. if f < 8 else V(1.45, 1.28, max(.125, 1.62 - .0095 * max(0, f - 12) ** 2))
def s_net3(f):
    hit = 6; cam = Camera3D((-6.6, -.25, .72), (0, .62, 1.50 - .10 * ease((f - 20) / 10.)), 1760 + 120 * ease((f - 18) / 14.)); s = Arena(cam, f + 580, .4 + .6 * ease((f - 10) / 4.), 2.8); hz = f - hit - 2; s.goal(0, (1.28, 1.62), 1.05 * math.sin(min(1, hz / 3.) * PI / 2) * math.exp(-max(0, hz - 3) * .05) if hz > 0 else 0); A, B = SM_A, SM_B; b = smash(f)
    kid(s, f, -5, smash, -.45, 1, .82, high=False, short=.07, head=(0, 0, -30)); s.ball(b, f * .6, front=0); im = s.render()
    if f < 16: im = comp.over(im, trail(cam, [A * (1 - v / 8.) + B * v / 8. for v in np.linspace(min(f, 8), max(0, min(f, 8) - 6), 10)], .30, INK_T, 1 - ease((f - 8) / 7.)))
    q = px(cam, V(1.5, 1.28, 1.62))
    if hz >= 0: e = math.exp(-hz * .14); L = Cel(W, H); shards(L, q[0], q[1], hz / 24., 16, 44, 1700, 4, 46, black=INKR, red=CRIM, r0=50); im = comp.over(burst(comp.glow(im, q[0], q[1], 620, '#ff6a6a', .7 * e), q[0], q[1], 250, 90, CREAM, f, 13, .9 * e), L.layer())
    if f in (8, 9): im = ink(im, 1)
    if f >= 14: im = comp.over(im, paper('GOAL!!', f - 14, 270, 54, 470, W / 2, 194, PAPER_R))
    return shot_move(im, f, 18 * math.exp(-hz * .16) if hz >= 0 else 2, 1.05, seed=13)


# ------------------------------------------------------------------ 14  no slide, no scream
def s_cool(f):
    x0 = -9.; k = ease(f / 56.); cam = Camera3D((x0 + .5 - .9 * k, -4.7 + .5 * k, .55), (x0, 0, 1.34 + .06 * k), 2300 + 200 * k); s = Arena(cam, f + 630, 1., 3.6); tn = ease((f - 20) / 12.); pose = seq(f, [(0, P(ac.COOL, hed=(4, 0, 0)), 'io'), (20, P(ac.COOL, hed=(4, 0, 0)), 'io'), (32, P(ac.COOL, hed=(2, 0, 6)), 'hold')]); c = Cel(W, H)
    for i in range(7): strokes(c, np.array([80. + 155 * i, 1000 - 110 * (i % 3)]), (.08 * (i - 3), -1), 5, 1300, f, 91 + i, 24)
    s.player('ace', idle(pose, f * 2), x0, 0, 0, -.18 + (PI + .02) * tn, 'calm', wind=(.5, 0, .25), **DEAD); im = s.render(c.layer() * .85); im = ce.bits(im, f + 8, 100, 9, (CRIM, INKR, CREAM, '#fff6e6'))
    if 30 <= f < 40: im = burst(im, W / 2, H * .5, 700, 60, CREAM, f // 2, 8, .8 * (1 - (f - 30) / 10.))
    a, o = slam(f - 30, 2., 5); im = word(im, 'NUMBER 11', W / 2, 350, 165, '#ffffff', k=a, a=o, rot=5, low='#ff8a88'); a, o = slam(f - 36, 2., 5); im = word(im, 'WINS', W / 2, 510, 180, '#ffffff', k=a, a=o, rot=5, low='#ffd35a'); return shot_move(im, f, 8 * math.exp(-(f - 30) * .25) if f >= 30 else 1.4, 1.04, seed=14)


# ------------------------------------------------------------------ 15  ... again?  and round it goes
AGAIN = P(PROUD, hL=(.34, .10, -.47), eL=(1, -.55, 0), gL='fist', hR=(.10, .78, .06), eR=(1, -.3, -.5), gR='point', wR=(0, 0, 0), fR=(.10, .30, .175), kR=(.2, 1, .2), tR=(6, -14, 0), cst=(-4, 0, 0), hed=(-2, 0, 0))
def s_again(f):
    L_ = 56; k = ease(f / 40.); cam = Camera3D((X1 + .3 - .4 * k, -4.2 + .3 * k, .62), (X1 - .02, 0, 1.08 + .04 * k), 1660 + 180 * k); s = Arena(cam, f + 700, .8, 4.); s.player('ronaldo', idle(AGAIN, f * 2), X1 - .62, 0, 0, E_ - .25, 'grin'); nod = -14 * math.sin(min(1, max(0, (f - 30) / 10.)) * PI)
    s.player('ace', idle(P(ac.COOL, hed=(3 - nod, 0, 0)), f * 2 + 9), X1 + .62, .05, 0, W_ + .35, 'calm' if f < 30 else 'smile', **(DEAD if f < 30 else {})); s.ball((X1 - .62 + .56, -.16, .125), .3 + .05 * math.sin(f * .3), front=.1); im = ce.bits(s.render(), f + 66, 60, 9, (CRIM, INKR, CREAM, GOLD)); a, o = slam(f - 6, 1.8, 5); im = word(im, 'AGAIN?', 400, 430, 170, '#ffffff', k=a, a=o, rot=6, low='#ffd35a'); a, o = slam(f - 32, 1.8, 5); im = word(im, 'ANYTIME.', 650, 610, 140, '#ffffff', k=a, a=o, rot=6, low='#ff8a88'); im = shot_move(im, f, 1.4, 1.03, seed=15)
    g = f - (L_ - 10)
    if g >= 0: e = (1 - g / 10.) ** 2; im = card(im, f - L_, -1120 * e, 1120 * e)                     # the two halves slam shut on the first picture of the film
    return im


SHOTS = [('hook', 46, None), ('face', 40, (0, 0)), ('beat', 50, (0, 0)), ('fire', 38, (0, 0)), ('net1', 42, (0, 0)), ('siu7', 52, (1, 0)), ('eyes', 38, (1, 0)), ('nut', 48, (1, 0)), ('hit11', 42, (1, 0)), ('net2', 42, (1, 0)), ('race', 38, (1, 1)), ('leap', 74, (1, 1)), ('net3', 42, (1, 1)), ('cool', 60, (1, 2)), ('again', 56, None)]
GOALS = dict(net1=(18, (1, 0), 0), net2=(20, (1, 1), 1), net3=(10, (1, 2), 1)); START = {}; N = 0
for _s in SHOTS: START[_s[0]] = N; N += _s[1]


def picture(name, f):
    sc = next(q for q in SHOTS if q[0] == name)[2]; im = np.asarray(globals()['s_' + name](f), f32); g = GOALS.get(name); hit = g and f >= g[0]
    if sc: im = score(im, *(g[1] if hit else sc), t=f - g[0] if hit else 99, up=g[2] if hit else None)
    return comp.to8(comp.finish(im, START[name] + f, bloom=.20, vig=.11, grain=.005, soft=.07), f)


def job(a):
    cv2.setNumThreads(1); t = time.time()
    try: return a, picture(*a), time.time() - t
    except Exception:
        import traceback; return a, traceback.format_exc(), 0


def main():
    from multiprocessing import Pool
    st.sky('sunset'); mode, a = sys.argv[1], sys.argv[2:]; os.makedirs(DIR, exist_ok=True); FF = '.mm/env/bin/ffmpeg'; LEN = {q[0]: q[1] for q in SHOTS}; t0 = time.time()
    if mode == 'thumb': return thumb()
    if mode == 'list': print(N, '%.1f s' % (N / 24.)); [print('%4d %5.2f  %-9s %d' % (START[q[0]], START[q[0]] / 24., q[0], q[1])) for q in SHOTS]; return
    if mode == 'sheet':
        J = []; ims = []
        for q in a: n, *r = q.split(':'); r = list(map(int, r)); J += [(n, f) for f in ([r[0]] if len(r) == 1 else range(*(r if r else (0, LEN[n], 10))))]
        with Pool(4) as p:
            for (n, f), im, t in p.imap(job, J, chunksize=1):
                if isinstance(im, str): print(n, f, im[-900:]); im = np.zeros((H, W, 3), np.uint8)
                q = cv2.resize(im, (324, 576), interpolation=cv2.INTER_AREA); cv2.putText(q, f'{n} {f}', (6, 568), 0, .5, (255, 255, 0), 1); ims.append(q)
        while len(ims) % 6: ims.append(ims[0] * 0)
        comp.save('qa/duel/%s_%s.jpg' % (os.path.basename(DIR), a[0].split(':')[0]), np.vstack([np.hstack(ims[i:i + 6]) for i in range(0, len(ims), 6)]), 86); print(len(J), 'pictures %.0fs' % (time.time() - t0)); return
    if mode == 'render':
        bad = 0
        with Pool(4) as p:
            for n in a or [q[0] for q in SHOTS]:
                pr = subprocess.Popen([FF, '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '12', '-i', '-', '-r', '24', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '10', '-pix_fmt', 'yuv444p', f'{DIR}/{n}.mkv'], stdin=subprocess.PIPE)
                for _q, im, _t in p.imap(job, [(n, f) for f in range(0, LEN[n], 2)], chunksize=1):
                    if isinstance(im, str): bad += 1; print(n, _q, im[-500:], flush=True); im = np.zeros((H, W, 3), np.uint8)
                    pr.stdin.write(im.tobytes())
                pr.stdin.close(); pr.wait(); print(n, '%.0fs' % (time.time() - t0), flush=True)
        print('failed pictures:', bad, flush=True)
    if mode == 'join':
        out = a[0] if a else OUT; snd = DIR + '/short.wav'; open(DIR + '/list.txt', 'w').write(''.join(f"file '{q[0]}.mkv'\n" for q in SHOTS)); has = os.path.exists(snd)
        subprocess.run([FF, '-y', '-v', 'error', '-f', 'concat', '-i', DIR + '/list.txt'] + (['-i', snd, '-c:a', 'aac', '-b:a', '256k', '-ar', '48000'] if has else []) + ['-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-movflags', '+faststart', '-t', '%.3f' % (N / 24.), out], check=True); print(out, '%.1f MB' % (os.path.getsize(out) / 1e6), 'with sound' if has else 'silent')


if __name__ == '__main__':
    from duel import short as me
    me.main()
