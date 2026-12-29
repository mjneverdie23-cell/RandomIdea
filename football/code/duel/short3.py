"""SHORT 3: Old Gen (Ronaldo, Messi) v New Gen (Haaland, Mbappe), two a side with keepers, first to two, upright for YouTube Shorts.  Starts in full flight; the last picture runs back into the first.
  python -m duel.short3 sheet SHOT[:from:to:step] ... | render [SHOT ...] | join | list          thumbnails: python -m duel.thumb3"""
import duel.short as sh                                                                         # sets the upright picture size before anything else of the engine is loaded
from duel.short import *
from duel import arena as ar_, national
from duel.celebrate import LOTUS, SKYPT, KISS, SITTING, KNEES, KFOLD, PROUD
from duel.moves import VWIND, VTOUCH, VFOL, GATHER, LAND, READYUP
from duel.strike import look_at
LOO, LON, LOI = '#ffd35a', '#c6f63f', '#8fe4ff'                                                  # lettering: old gen gold, new gen lime, ice
NIGHT = '#1d1048'; ICE_T, FIRE3, VOLT = ('#2a86c8', '#8fe4ff', '#ffffff'), ('#e2461c', '#ffb52e', '#fff6d2'), (VIO, LIME, '#ffffff')
national.wear()                                                                                # Portugal, Argentina, Norway, France
CLOSED = dict(shut=1)


def score(im, a, b, t=99, up=None, y=158):
    c = Cel(W, H); sl = 13; P4 = lambda x0, x1, y0, y1: np.array([(x0 + sl, y0), (x1 + sl, y0), (x1 - sl, y1), (x0 - sl, y1)], float); x, y1 = 150, y + 70
    c.fill(P4(x - 9, x + 789, y - 9, y1 + 9), INK_, .92); c.fill(P4(x, x + 300, y, y1), PEARL); c.fill(P4(x, x + 16, y, y1), GOLD); c.fill(P4(x + 300, x + 480, y, y1), INK_); c.fill(P4(x + 480, x + 780, y, y1), VIO); c.fill(P4(x + 764, x + 780, y, y1), LIME); im = comp.over(im, c.layer()); m = y + 35
    j = [1 + .9 * math.exp(-t * .22) * abs(math.cos(t * .45)) if up == q else 1. for q in (0, 1)]
    im = word(im, 'OLD GEN', x + 158, m, 48, INK_, PEARL, 0, drop=0); im = word(im, 'NEW GEN', x + 620, m, 48, PEARL, VIO, 0, drop=0)
    im = word(im, str(a), x + 344, m, 60, GOLD, INK_, 0, k=j[0], drop=0); im = word(im, '–', x + 390, m, 44, PEARL, INK_, 0, drop=0); return word(im, str(b), x + 436, m, 60, LIME, INK_, 0, k=j[1], drop=0)


def pop(im, txt, x, y, size, t, low=LOO, rot=5, k0=1.9, n=5, fade=None):
    a, o = slam(t, k0, n); o = o * (1 - ease((t - fade) / 5.)) if fade else o; return word(im, txt, x, y, size, '#ffffff', k=a, a=o, rot=rot, low=low)


def watch(pose, x, y, z, h, b, w=.85):
    """turn a head to something in the world"""
    d = np.asarray(b, float) - V(x, y, z + 1.55); c, s = math.cos(h), math.sin(h); return look_at(pose, (d[0] * c + d[1] * s, -d[0] * s + d[1] * c, d[2]), w)


def tint(s, k, dark='#120a38', lite='#8f7bff', a=.95):
    """drain the sunset behind the players into one colour"""
    if k <= 0: return
    g = s.im.mean(-1, keepdims=True); n = g * g * rgb(lite) * a + rgb(dark) * (.55 + .25 * g); s.im = (s.im * (1 - k) + n * k).astype(f32)


@functools.lru_cache(None)
def _aim3(who_, ball, y0, side, t, k, high, short): return df_.reach(who(who_).body, KX, y0, ball, t, side, k, high, short)


def gk(s, who_, f, t, ball, y0, side, k=1., high=True, short=.09, drift=0., head=None, stop=None, **ex):
    """either keeper: small steps on the ball's line, set, push off, full stretch, down on the side, up again.  stop = the ball he looks at once the save is over"""
    a, f0, _e = _aim3(who_, ball, y0, side, t, k, high, short); g = (f - t) / k
    if g < -5: pose, y, z = df_.shuffle((f - t) * .16, 1 if drift > 0 else -1), y0 - drift * min(1., (-5 - g) / 14.), .015 * abs(math.sin((f - t) * .5))
    else: pose, y, z = df_.save(g, side, a['dist'], a['up'], high); y += y0
    if head is not None and g > 24: pose = P(pose, hed=tuple(np.asarray(pose['hed']) + np.array(head) * ease((g - 24) / 8.)))
    s.player(who_, pose, KX, y, z, W_, 'firm' if g < 3 else 'shout', look=(0, .3), **dict(dict(wide=1) if 3 <= g < 30 else {}, **ex))
    dust(s, KX, y0 + side * .1, (g - 7) / 24., 12, 5, 0, .8); dust(s, KX, y + side * .5, (g - 20.5) / 24., 22, 6, 0, .9); return a


def bolt(s, cam, P_, w, seed, f, dz=.2, a=1.):
    """a lightning trail along points of the pitch"""
    q = [px(cam, p) for p in P_ if (np.asarray(p) - cam.eye) @ cam.R[2] > .7]
    if len(q) < 2 or a <= .05: return
    L = Cel(W, H)
    for i in range(len(q) - 1):
        if np.hypot(*(q[i] - q[i + 1])) > 14 and max(np.abs(q[i]).max(), np.abs(q[i + 1]).max()) < 5000: zap(L, q[i], q[i + 1], w, seed + i + 5 * (f // 2), .45)
    s.items.append((float(cam.cam(np.asarray(P_[0], float))[2]) + dz, L.layer() * min(1., a)))


def frost(im, q, u, n=44, seed=6, R=1500):
    """ice flying off a point; u in frames since the hit"""
    if u < 0 or u > 40: return im
    L = Cel(W, H); shards(L, q[0], q[1], u / 24., seed, n, R, 4, 46, black='#e4fbff', red='#2f8ecb', r0=60); return comp.over(comp.glow(im, q[0], q[1], 560, '#a8f0ff', .75 * math.exp(-u * .16)), L.layer())


def gild(s, P_, cam, f, w=.15, dz=.12, a=1.):
    L = ribbon(cam, [p + V(0, .05 * math.sin(i * .5), .05 * math.cos(i * .5)) for i, p in enumerate(P_)], w, f * .45); s.items.append((float(cam.cam(P_[0])[2]) + dz, L * a))


# ------------------------------------------------------------------ 1  flat out in the first picture
X0 = -20.
BX = lambda f: X0 + lerp(f, (0, -4.0), (13, -1.75), (22, -1.05), (26, .3), (30, 1.7), (36, 3.4)); BY = lambda f: lerp(f, (0, .55), (10, .30), (16, .12), (21, .20), (26, 1.0), (36, 1.0))
def s_bolt(f):
    """a stutter, a shoulder dropped the wrong way, then only the light is left"""
    cam = Camera3D((X0 + 3.3, 2.55 - .55 * ease(f / 24.), .46), (X0 - 1.5 + .9 * ease((f - 22) / 6.), lerp(f, (0, .30), (18, .12), (28, .25)), 1.16 + .42 * ease((f - 22) / 5.)), 1950 + 5 * f, roll=.03 * math.sin(f * .12)); s = Arena(cam, f + 40, .6, 4.2, flip=True); x, y = BX(f), BY(f); run = sprint((x - X0) / 2.9 if f < 14 or f > 22 else f * .16)
    FEINT = P(run, pel=(12, 18, 16), cst=(8, 12, -8), hL=(.66, .26, -.06), hR=(.78, .10, .02), gL='open', gR='open'); pose = run if f < 13 else seq(f, [(13, run, 'io'), (18, FEINT, 'hold'), (21, FEINT, 'out'), (24, run, 'hold')]) if f < 24 else run; h = E_ + lerp(f, (0, 0), (12, -.10), (19, -.25), (24, .55), (30, -.05))
    PK = df_.POKE; JK = df_.jockey(f * .18); xm = X0 + lerp(f, (0, -.75), (13, .05), (19, -.02), (30, .1), (46, 1.2)); ym = lerp(f, (0, -.30), (12, -.38), (18, -.42), (30, -.50), (46, .15)); hm = lerp(f, (0, W_ + .12), (21, W_ + .10), (28, W_ - .3), (35, E_ + 2 * PI + .3), (46, E_ + 2 * PI + .12)); pb = JK if f < 14 else seq(f, [(14, JK, 'in'), (19, PK, 'hold'), (23, PK, 'io'), (29, df_.PLANT, 'io'), (35, sprint(3.6), 'hold')]) if f < 35 else sprint(f * .105)
    b = V(x + .56 + .10 * abs(math.sin(f * .5)), y + lerp(f, (0, .1), (18, .16), (22, .30), (26, .05)), .125); vis = x < cam.eye[0] - 1.0
    if f < 35: pb = watch(pb, xm, ym, 0, hm, b if f < 24 else b + V(0, 0, 1.), .85)
    s.player('messi', pb, xm, ym, 0, hm, 'firm' if f < 22 else 'shout', **(dict(wide=1) if 23 <= f < 34 else {})); [dust(s, xm, ym, (f - q) / 24., 18, q, 1., .9) for q in (18, 30)]
    if f >= 23:
        for j in range(1, 5):
            q = f - .9 * j
            if 22 <= q and BX(q) < cam.eye[0] - 1.1 and f < 34: s.player('mbappe', sprint((BX(q) - X0) / 2.9), BX(q), BY(q), 0, E_); s.ghost((LIME, '#9a76f2', VIO, VIO)[j - 1], .60 - .12 * j)
        bolt(s, cam, [V(BX(q), BY(q), .85 + .3 * math.sin(q * 2.)) for q in (min(f, 31), 28, 26, 24, 22) if q <= f], 26 * max(0, 1 - max(0, f - 30) / 12.) + 2, 71, f, .3, max(0, 1 - max(0, f - 34) / 9.) * 1.6); [dust(s, BX(22) - .1 * i, BY(22), (f - 23) / 24., 18, 7 + i, -2.6, 1.1) for i in (0, 1)]
    if vis: s.player('mbappe', pose, x, y, 0, h, 'grin'); s.ball(b, f * .6, front=.2)
    im = s.render(); q = px(cam, V(BX(23), BY(23), .8))
    if 23 <= f < 33: e = 1 - (f - 23) / 10.; im = burst(comp.glow(im, q[0], q[1], 520, '#e8ff9a', .7 * e), q[0], q[1], 260, 60, '#fbffe0', f, 10, .85 * e)
    if f in (23, 24): im = burst(gold(im, 1), q[0], q[1], 220, 90, '#1d1048', f, 11)
    im = pop(im, 'FIRST TO 2!', W / 2, 390, 150, f + 4, LOO, 5, fade=16) if f < 22 else pop(im, 'ZOOOM!', W / 2, 1480, 192, f - 24, LON, 8)
    return shot_move(speed(im, f, .4, 22), f, 2.4 + (13 * math.exp(-(f - 23) * .25) if f >= 23 else 0), 1.04, seed=1)


# ------------------------------------------------------------------ 2  the cross, under a slide
CROSS3 = move('corner_kick', (-6.5, 8.2), h=E_ - .5, left=False, run=.44, inn=('roll', .30, 0))
def s_cross(f):
    df = f - 15; m = CROSS3; pose, x, y, z, h = m.at(df); x_ = x if df < 0 else m.at0[0] + .5 * (1 - math.exp(-df / 8.)); cam = Camera3D((x_ + 1.35, y + 4.5, .50), (x_ + .42, y, 1.10 + .30 * ease((df - 2) / 10.)), 1950, roll=-.03); s = Arena(cam, f + 130, .5, 3.4, flip=True); c = m.touch(who('mbappe').body); play(s, m, 'mbappe', df, 'grin' if df < -4 else 'shout', smear=True)
    xs, ys = c[0] + lerp(f, (0, -5.6), (8, -2.1), (15, -.15), (22, 1.05), (30, 1.35)), c[1] + lerp(f, (0, -3.2), (8, -2.2), (15, -1.45), (22, -1.15), (30, -1.1)); SL = df_.SLIDE; s.player('ronaldo', sprint(f * .12) if f < 8 else seq(f, [(8, sprint(.96), 'io'), (13, SL, 'hold')]), xs, ys, 0, E_ + .16, 'rage' if f < 18 else 'shout'); [dust(s, c[0] + lerp(j, (8, -2.1), (15, -.15), (22, 1.05)) + .3, c[1] + lerp(j, (8, -2.2), (15, -1.45), (22, -1.15)) + .1, (f - j) / 24., 16, j, 1.4, .8) for j in range(9, 24, 3)]
    fw = V(-math.sin(h), math.cos(h), 0); B_ = lambda q: c + V(.10 * q, -.62 * q, .34 * q - .006 * q * q) if q > 0 else c + fw * lerp(q, (-30, -9.95), (-8, -.27), (-5, .10), (0, 0)); s.ball(B_(df), f * .5, front=.4); dust(s, c[0], c[1], df / 24., 22, 3, 1.5, 1.)
    if df < 6: bolt(s, cam, [V(x, y, .9) - fw * (.3 + 1.1 * i) + V(0, 0, .35 * math.sin(f * 1.3 + i * 2)) for i in range(4)], 15 * max(0, 1 - max(0, df) / 6.) + 2, 120, f, .35)
    im = speed(s.render(), f, .4, 24); q = px(cam, c)
    if df > 0: im = comp.over(im, trail(cam, [B_(v) for v in np.linspace(df, max(.01, df - 7), 9)], .22, VOLT))
    if 0 <= df < 8: im = burst(comp.glow(im, q[0], q[1], 380, '#e8ff9a', .6 * math.exp(-df * .3)), q[0], q[1], 220, 60, '#fbffe0', f, 9, .85 * math.exp(-df * .2))
    if df >= 1: im = pop(im, 'CROSS…', 470, 420, 165, df - 1, LON, 7)
    return shot_move(im, f, 11 * math.exp(-df * .3) if df >= 0 else 3, 1.04, seed=2)


# ------------------------------------------------------------------ 3  frozen in mid-air
VOL3 = move('air_shot', (-10., 0.), goal=(2.5, 1.9), T=9)
def s_volley(f):
    hit = 20; df = lerp(f, (0, -10), (11, -5.2), (16, -3.0), (hit, 0), (hit + 4, 0), (hit + 16, 9)); m = VOL3; c = m.touch(who('haaland').body); k = ease(f / hit); cam = Camera3D((-10 + 1.7 - .3 * k, 5.0 - .6 * k, .44), (-10 + .46, 0, 1.30), 1850 + 170 * k, roll=-.05 * k); s = Arena(cam, f + 150, .4, 3.8, flip=True); tint(s, .75 * ease((f - 3) / 12.) * (1 if f < hit + 4 else 1 - .5 * ease((f - hit - 4) / 10.)), '#0b2446', '#9fdcff'); crystals(s, -10.05, 0, .95, ease((f - 5) / 13.), 15, 4, .85)
    d = min(df, 0); g = V(0, 2.5, 1.9) - c; B_ = lambda q: c + V(-.06 * q, .34 * -q, .55 * (-q / 14.) * (1.7 + q / 14.)) * (1 if q <= 0 else 0) if q <= 0 else c + g * q / 9.; b = B_(df)
    xm = lerp(f, (0, -7.6), (12, -8.55), (22, -8.75), (40, -8.7)); BLK = P(df_.STRETCH, root=(0, 0, -.06), hL=(.60, -.30, -.40), hR=(.60, -.30, -.40)); s.player('messi', watch(sprint(f * .11) if f < 7 else seq(f, [(7, sprint(.77), 'io'), (13, BLK, 'hold'), (hit + 4, BLK, 'io'), (hit + 12, P(df_.PLANT), 'hold')]), xm, -.75, 0, W_, b, .8), xm, -.75, 0, W_ - .35, 'rage' if f < hit + 4 else 'shout')
    play(s, m, 'haaland', df, 'firm' if f < 14 else 'shout', smear=True); s.ball(b, f * .4, front=.4); im = s.render(); q = px(cam, c)
    if f < hit:
        a = ease((f - 2) / 12.); im = comp.glow(im, q[0], q[1], 260, '#a8f0ff', .7 * a); L = Cel(W, H)
        for j in range(28): t = (f * .055 + h1(3, j)) % 1.; g_ = 6.28 * h1(4, j); r = 560 * (1 - t); p = q + [math.cos(g_) * r, math.sin(g_) * r]; w = 16 * a * (.5 + h1(5, j)) * math.sin(PI * t); L.fill(np.c_[p[0] + w * np.array([0, .8, 0, -.8]), p[1] + w * np.array([-1.7, 0, 1.7, 0])], '#e8fdff')
        im = comp.over(im, L.layer())
    if f > hit + 4: im = comp.over(im, trail(cam, [B_(v) for v in np.linspace(df, max(.01, df - 5), 9)], .30, ICE_T))
    im = frost(im, q, f - hit - 4 if f >= hit + 4 else -1)
    if hit <= f < hit + 4: im = burst(cold(im, (f - hit) // 2), q[0], q[1], 200, 110, '#f4feff' if f > hit + 1 else '#0c1830', f, 14)
    if f >= hit + 1: im = pop(im, 'KRAKK!', W / 2, 420, 215, f - hit - 1, LOI, 8)
    return shot_move(im, f, 18 * math.exp(-(f - hit) * .2) if f >= hit else 1.5 + 2 * k, 1.05, seed=3)


# ------------------------------------------------------------------ 4  the old wall flies, and it is still not enough
def rime(t):
    A, B, N_ = V(-10., 0., 1.05), V(0, 2.62, 1.98), V(1.42, 2.84, 1.84); u = t / 13.
    return A * (1 - u) + B * u + V(0, .4 * math.sin(PI * u), .35 * math.sin(PI * u)) if u < 1 else B * (1 - (t - 13) / 3.) + N_ * (t - 13) / 3. if t < 16 else V(1.40, 2.84, max(.125, 1.84 - .0095 * (t - 20) ** 2 * (t > 20)))


def s_net1(f):
    cam = Camera3D((5.0, 2.9, .82), (0, 1.85, 2.02), 1600 + 5 * f, roll=-.03); s = Arena(cam, f + 180, .5 + .5 * ease((f - 15) / 4.), 2.8, flip=True); hz = f - 16; b = rime(f)
    gk(s, 'vet', f, -2, rime, .05, 1, head=(0, 0, -30)); s.player('haaland', watch(VOL3.at(min(9 + f * .4, 16))[0], -10, 0, 0, E_, b), -10.2, 0, 0, E_, 'shout'); s.player('messi', watch(P(df_.PLANT), -8.9, -1.2, 0, E_ + .4, b), -8.9, -1.2, 0, E_ + .4, 'shout', wide=1); s.ball(b, f * .6); n = min(f, 16)
    if 1 < f < 24: s.items.append((float(cam.cam(b)[2]) + .1, trail(cam, [rime(q) for q in np.linspace(n, max(0, n - 8), 12)], .26, ICE_T, 1 - ease((f - 17) / 6.))))
    im = s.render(); s.im = im; s.items = []; s.goal(0, (2.84, 1.84), .95 * math.sin(min(1, hz / 3.) * PI / 2) * math.exp(-max(0, hz - 3) * .06) if hz > 0 else 0); im = s.im; q = px(cam, V(1.42, 2.84, 1.84))
    if hz >= 0:                                                                                    # the net freezes round the ball
        e = math.exp(-hz * .13); L = Cel(W, H); R_ = np.random.default_rng(5); g = out(hz / 7., 3)
        for i in range(13): a = i / 13. * 2 * PI + .2 * R_.random(); r1 = (170 + 230 * R_.random()) * g; w = 24 + 16 * R_.random(); d = np.array([math.cos(a), math.sin(a)]); o = np.array([-d[1], d[0]]); T = q + d * r1; Q = np.array([q + d * 60 * g + o * w, T, q + d * 60 * g - o * w, q + d * 20]); L.fill(Q, '#7fd2f2'); L.fill(np.array([Q[0], Q[1], (Q[0] + Q[2]) / 2]), '#f3feff'); kit.outline(L, Q[:3], 4, '#17456e', closed=True, press=.1)
        im = comp.over(im, L.layer() * .95); im = frost(burst(im, q[0], q[1], 250, 80, '#f4feff', f, 12, .9 * e), q, hz, 34)
    if f in (16, 17): im = cold(im, 1)
    if f >= 19: im = comp.over(im, paper('GOAL!', f - 19, 270, 56, 470, W / 2, 212, NEXT))
    return shot_move(im, f, 15 * math.exp(-hz * .2) if hz >= 0 else 2, 1.05, seed=4)


# ------------------------------------------------------------------ 5  he sits down in the middle of a football match
def s_om(f):
    x0 = -24.; k = ease((f - 14) / 20.); cam = Camera3D((x0 + .30 - .3 * k, -4.8 + .3 * k, .95 - .30 * k), (x0, 0, 1.22 - .08 * k), 1900 + 420 * k); s = Arena(cam, f + 250, 1. - .7 * ease((f - 18) / 10.), 3.6); y = lerp(f, (0, 2.4), (10, .15), (15, 0)); run = sprint((2.4 - y) / 2.8); b = math.sin((f - 26) * .16)
    pose = run if f < 9 else seq(f, [(9, run, 'io'), (14, SITTING, 'in'), (19, P(LOTUS, root=(0, 0, -.462), pel=(6, 0, 0), hed=(6, 0, 0)), 'out'), (24, LOTUS, 'hold')]) if f < 26 else P(LOTUS, cst=(-2 - 1.6 * b, 0, 0), hed=(1 + 1.2 * b, 0, 0)); s.player('haaland', pose, x0, y, 0, PI - .16 * ease((f - 9) / 10.), 'grin' if f < 14 else 'calm', **(CLOSED if f >= 21 else {})); crystals(s, x0, 0, 1.0, ease((f - 21) / 10.) * .9, 15, 8, .42, low=.35); t = f - 24; dust(s, x0, y - .1, (f - 18) / 24., 18, 4, 0, .7)
    for i, (n, xo, yo, h, p) in enumerate((('ronaldo', -.86, 1.9, PI - .5, mt.FACE), ('messi', .86, 1.75, PI + .5, P(mt.FACE, hR=(.46, .20, -.30), hL=(.46, .20, -.30), eL=(1, -.4, -.4), eR=(1, -.4, -.4), gL='open', gR='open')))):   # two people who have seen a lot, but not this
        g = f - 16 - 4 * i
        if g > 0: w = (1 - out(g / 11., 2)); xx = x0 + xo + (-1 if i == 0 else 1) * 2.6 * w; hw = h if w < .12 else (E_ if i == 0 else W_); pp = sprint(xx / 2.5) if w > .12 else P(p); s.player(n, watch(idle(pp, f * 2 + 9 * i), xx, yo, 0, hw, (x0, 0, .75), .9), xx, yo, 0, hw, 'firm', look=(0, -.3), **(dict(wide=1) if f > 34 else {}))
    im = s.render(ce.aura(s, x0, 0, .02, 1.35, t, '#d6f8ff') * min(1, t / 8.) if t > 0 else None)
    if t > 0: q = px(cam, (x0, 0, .8)); im = comp.glow(im, q[0], q[1], 620, '#c8f6ff', .20 * min(1, t / 12.))
    if f >= 28: im = pop(im, 'OMMM…', W / 2, 400 + 6 * math.sin(f * .3), 190, f - 28, LOI, 4)
    if f >= 38: q = px(cam, (x0 - .86, 1.9, 2.0)); im = pop(im, '?', q[0] - 30, q[1] - 70, 170, f - 38, LOO, -10); q = px(cam, (x0 + .86, 1.75, 1.85)); im = pop(im, '?', q[0] + 40, q[1] - 70, 170, f - 40, LOO, 10) if f >= 40 else im
    return shot_move(ce.bits(im, f, 60, 5, (VIO, LIME, '#fff6e6', '#7fe0ff')), f, 1.4, 1.03, seed=5)


# ------------------------------------------------------------------ 6  "too old?"
def s_old(f):
    """two tired faces; then the light comes on behind them"""
    on = 20; u = f - on; k = ease((f - on + 2) / 5.); cam = Camera3D((X0 + .10 - .10 * k, -3.2, 1.40 + .02 * k), (X0, 0, 1.47), 2550 + 6 * f + 330 * k, roll=.03 * (1 - k)); s = Arena(cam, f + 330, .2 + .8 * ease(u / 6.), 6.); s.im = (s.im * (1 - .34 * (f < on))).astype(f32); tint(s, k * .75, '#3a1204', '#ffb060', 1.1); t = f / 24.
    if f >= on:
        c = Cel(W, H); [flames(c, np.array([(-90, 1500 + o), (130, 1460 + o), (380, 1460 + o), (640, 1500 + o)]), max(8., h_ * out(u / 7., 3)), t, sd, hot=True, lw=2.4) for o, h_, sd in ((-60, 1250, 3), (0, 1000, 8), (60, 760, 14))]; L = c.layer(); R_ = Cel(W, H)
        for j in range(3):
            v = np.linspace(0, 1, 60); a = v * 6 + f * .12 + j * 2.1; x = 850 + 170 * np.sin(a); y = 1500 - v * 1250 * out(u / 7., 3); w = 26 * np.sin(v * PI) ** .5 + 6; g = np.cos(a); R_.fill(np.r_[np.c_[x, y - w], np.c_[x, y + w][::-1]], '#b8741e'); [R_.fill(np.array([(x[i], y[i] - w[i]), (x[i + 1], y[i + 1] - w[i + 1]), (x[i + 1], y[i + 1] + w[i + 1]), (x[i], y[i] + w[i])]), '#fff3b8' if g[i] > .25 else '#ffd968') for i in range(59) if g[i] > -.35]
        r = R_.layer(); s.items.append((99., (r + L * (1 - r[..., 3:])) * min(1, (u + 1) / 3.)))
    dn = 1 - ease((f - on + 3) / 5.); br = 1.5 * math.sin(f * .5) * dn; hr = P(mt.CPOSE['ronaldo'], cst=(4 * dn + br, 0, 0), nck=(8 * dn, 0, 0), hed=(12 * dn - 2, 0, -8 * (1 - dn))); hm = P(mt.CPOSE['messi'], hR=(.30, -.05, -.60), eR=(1, -.6, 0), gR='fist', cst=(4 * dn - br, 0, 0), nck=(8 * dn, 0, 0), hed=(12 * dn - 2, 0, 8 * (1 - dn)))
    s.player('ronaldo', hr, X0 - .31, .28, 0, PI + .16, 'firm' if f < on else 'grin', wind=(0, 0, .5) if f >= on else None, **(CLOSED if 5 <= f < 10 else {})); s.player('messi', hm, X0 + .30, -.04, 0, PI - .16, 'firm' if f < on else 'grin', wind=(0, 0, .5) if f >= on else None, **(CLOSED if 7 <= f < 12 else {})); im = s.render()
    if f >= on: im = put(im, embers(f, 60, 3, gain=.9)); e = math.exp(-u * .15); im = burst(im, W / 2, 900, 640, 60, '#fff3c4', f // 2, 9, .25 + .6 * e)
    if f in (on, on + 1): im = gold(im, 1)
    im = pop(im, 'TOO OLD?', W / 2, 1440, 190, f - 2, LON, 5) if f < on else im
    if f >= on + 2: im = pop(im, 'WATCH', W / 2, 1400, 215, f - on - 2, LOO, 5)
    if f >= on + 6: im = pop(im, 'THIS.', W / 2, 1590, 215, f - on - 6, LOO, 5)
    return shot_move(im, f, 13 * math.exp(-u * .2) if u >= 0 else 1., 1.04, seed=6)


# ------------------------------------------------------------------ 7  one bites, one slides, Messi is not there
MX = lambda f: X0 + lerp(f, (0, -5.6), (10, -3.6), (16, -2.65), (20, -2.05), (26, -.80), (32, .55), (46, 3.0)); MY = lambda f: lerp(f, (0, .15), (8, -.30), (13, -.44), (19, .44), (25, .36), (32, .22), (46, .0))
MZ = lambda f: .66 * 4 * (lambda u: u * (1 - u))(min(1., max(0., (f - 21) / 11.)))
def s_weave(f):
    ex = X0 + lerp(f, (0, .4), (14, 1.6), (30, 3.2), (46, 4.0)); cam = Camera3D((ex, lerp(f, (0, 1.7), (24, .9), (46, .1)), .52), (ex - 5., lerp(f, (0, -.30), (24, .10), (46, .0)), 1.04 + .42 * ease((f - 18) / 10.)), 1620, roll=.03 * math.sin(f * .12)); s = Arena(cam, f + 400, .6, 4.2); x, y, z = MX(f), MY(f), MZ(f); run = sprint((x - X0) / 2.3); v = MY(f + 1) - MY(f - 1); LEAN = P(run, pel=(12, 60 * v, 10 * np.sign(v)), cst=(8, 24 * v, 0), hL=(.66, .22, -.06), hR=(.66, .22, -.06), gL='open', gR='open'); base = LEAN if abs(v) > .05 else run
    HOP_ = P(LAND, root=(0, 0, .02), pel=(12, 0, 0), cst=(6, 0, 0), hL=(.70, .20, .20), hR=(.70, .20, .20), gL='open', gR='open', fL=(.10, .24, .36), fR=(.10, -.16, .30), kL=(.3, 1, .2), kR=(.3, 1, 0), tL=(6, -10, 0), tR=(6, -46, 0), hed=(8, 0, 0)); pose = base if f < 20 else seq(f, [(20, base, 'io'), (24, HOP_, 'hold'), (29, HOP_, 'io'), (33, run, 'hold')]) if f < 33 else base
    B_ = lambda q: V(MX(q) + .50 + .10 * abs(math.sin(q * .5)) * (q < 21), lerp(q, (0, .15), (8, -.36), (11, -.46), (15, .46), (25, .42), (32, .24), (46, .0)), .125 + .80 * 4 * (lambda u: u * (1 - u))(min(1., max(0., (q - 20) / 13.)))); b = B_(f)
    xa = X0 + lerp(f, (0, -3.7), (9, -2.5), (14, -2.15), (24, -2.1), (34, -1.7), (46, .5)); ya = lerp(f, (0, 0), (12, -.18), (24, -.34), (46, -.3)); JK = df_.jockey(f * .18); PK = df_.POKE; pa = JK if f < 8 else seq(f, [(8, JK, 'in'), (13, PK, 'hold'), (18, PK, 'io'), (25, df_.PLANT, 'io'), (32, sprint(3.3), 'hold')]) if f < 32 else sprint(f * .105); ha = lerp(f, (0, W_ + .1), (14, W_ + .15), (22, W_ - .2), (32, W_ - PI + .1))
    s.player('mbappe', watch(pa, xa, ya, 0, ha, b, .85) if f < 26 else pa, xa, ya, 0, ha, 'firm' if f < 17 else 'shout', **(dict(wide=1) if 17 <= f < 28 else {})); dust(s, xa, ya, (f - 13) / 24., 16, 3, 1., .9)
    xh = X0 + lerp(f, (0, 3.2), (14, 1.75), (20, .55), (26, -.55), (32, -1.15), (46, -1.35)); live = xh < cam.eye[0] - 1.1
    if live: s.player('haaland', sprint(f * .12) if f < 15 else seq(f, [(15, sprint(1.8), 'io'), (20, df_.SLIDE, 'hold'), (34, df_.SLIDE, 'io'), (42, P(df_.KNEEL, hed=(-4, 0, 30)), 'hold')]), xh, .42, 0, W_ + .05, 'rage' if f < 27 else 'shout'); [dust(s, X0 + lerp(j, (14, 1.75), (20, .55), (26, -.55), (32, -1.15)) - .4, .4, (f - j) / 24., 15, j, -1.4, .9) for j in range(17, 33, 3)]
    if x < cam.eye[0] - .95: s.player('messi', watch(pose, x, y, z, E_, b + V(.4, 0, 0), .5), x, y, z, E_ - 1.4 * v, 'firm' if f < 13 else 'grin')
    if b[0] < cam.eye[0] - .5: s.ball(b, f * .6, front=.2)
    if f > 2: gild(s, [B_(q) + V(-.1, 0, 0) for q in np.linspace(min(f, 42), max(0, f - 9), 30)], cam, f, .13)
    dust(s, MX(32), .2, (f - 32) / 24., 16, 9, 1., .9); im = s.render(); q = px(cam, b)
    for t, w_, xx, r in ((14, 'OLÉ!', 330, 7), (26, 'OLÉ!!', 730, -7)):
        if t <= f < t + 11 or (t == 26 and f >= t): im = pop(im, w_, xx, 430 if t == 14 else 1400, 195, f - t, LOO, r)
        if t <= f < t + 6: im = burst(im, q[0], q[1], 210, 46, '#fff0b8', f, 8, .8 * (1 - (f - t) / 6.))
    return shot_move(speed(im, f, .35, 20), f, 2.4 + 6 * math.exp(-min(abs(f - 14), abs(f - 26)) * .5), 1.04, seed=7)


# ------------------------------------------------------------------ 8  one touch, straight up
CHIP3 = move('chip', (-13., -.4), goal=(.2, 2.6), T=30, run=.30)
def s_feed(f):
    df = f - 13; m = CHIP3; c = m.touch(who('messi').body); k = ease((f - 12) / 12.); xc = lerp(f, (0, -15.6), (13, -12.55), (30, -11.9)); cam = Camera3D((xc - .5, -5.3, .44), (xc, 0, 1.30 + 1.05 * k), 1750, roll=-.03); s = Arena(cam, f + 470, .5, 3.6); B_ = lambda d: c + V(.11 * d, .010 * d, .235 * d - .0030 * d * d) if d > 0 else c + V(-math.sin(m.h) * .15 * d, math.cos(m.h) * .15 * d, 0); b = B_(df); play(s, m, 'messi', df, 'firm' if df < -2 else 'grin', smear=True)
    xs = lerp(f, (0, -8.4), (8, -10.5), (14, -11.45), (30, -11.7)); ST = P(df_.STRETCH); s.player('mbappe', watch(sprint(f * .12) if f < 8 else seq(f, [(8, sprint(.96), 'io'), (13, ST, 'hold'), (18, ST, 'io'), (25, P(READYUP), 'hold')]), xs, .55, 0, W_, b, .9 * ease((f - 6) / 5.)), xs, .55, 0, W_, 'rage' if f < 15 else 'shout', **(dict(wide=1) if f >= 16 else {})); [dust(s, xs, .5, (f - j) / 24., 14, j, -1.2, .8) for j in (9, 12)]
    s.ball(b, f * .4, front=.4); dust(s, c[0], c[1], df / 24., 16, 3, .6, .8); df > 0 and gild(s, [B_(q) for q in np.linspace(df, max(0, df - 15), 40)], cam, f, .18, -.3); im = s.render(); q = px(cam, c)
    if df >= 0: e = math.exp(-df * .20); im = burst(comp.glow(im, q[0], q[1], 420, '#ffe08a', .6 * e), q[0], q[1], 240, 50, '#fff6cf', f, 9, .75 * e); L = Cel(W, H); stars(L, [px(cam, B_(max(0, df - j * 1.6))) + [26 * math.sin(j * 3), 30 * math.cos(j * 2)] for j in range(8)], 60, f); im = comp.over(im, L.layer())
    if df >= 2: im = pop(im, 'CRIS!', 430, 520, 200, df - 2, LOO, 8)
    return shot_move(im, f, 6 * math.exp(-df * .3) if df >= 0 else 2., 1.04, seed=8)


# ------------------------------------------------------------------ 9  up there on his own
HEAD3 = move('header', (-6.4, 0.), jump=(-9, 11, 1.18), goal=(-2.1, .7), h=E_, run=.22)
def s_fly(f):
    hit = 46; df = lerp(f, (0, -14), (8, -9), (16, -6.0), (40, -1.7), (hit, 0), (hit + 4, 0), (hit + 12, 5)); m = HEAD3; body = who('ronaldo').body; c = m.touch(body); k = ease((f - 6) / 34.); an = -.36 + .50 * k; R_ = 5.2 - .5 * k; pose, x, y, z, h = m.at(df)
    cam = Camera3D((-6.7 + R_ * math.sin(an), -R_ * math.cos(an), .34), (-6.86 + .22 * k, 0, lerp(f, (0, 1.10), (10, 1.45), (20, 1.95), (30, 2.22), (hit + 12, 2.10))), 1760 + 240 * k, roll=-.05 * k); s = Arena(cam, f + 520, .6 if f < hit else 1., 3.4); s.goal(0); dk = ease((f - 8) / 12.) * (1 - .6 * ease((f - hit - 4) / 10.)); s.im = (s.im * (1 - .50 * dk) + s.im * rgb('#ff8a4a') * .34 * dk).astype(f32)
    g = V(0, -2.1, .7) - c; B_ = lambda q: c + V(-.10 * -q, 0, -.34 * q - .010 * q * q) if q <= 0 else c + g * q / 9.; b = B_(df)
    ph = mt.MOVES['header'].at(min(lerp(f, (0, -13), (8, -9), (18, -4), (40, -1), (hit + 14, 9)), 9))[0]; zh = lerp(f, (0, 0), (8, 0), (18, .46), (28, .50), (42, .22), (hit + 2, 0)); xh = c[0] + .24; s.player('haaland', watch(P(ph, hL=(.5, .3, .1), hR=(.5, .3, .1)), xh, .74, zh, W_ + .2, b, .9), xh, .74, zh, W_ + .2, 'firm' if f < 22 else 'shout', **(dict(wide=1, look=(0, .8)) if f >= 24 else {}))      # the tallest man on the pitch, and he is looking at boots
    if f < hit: pose = watch(pose, x, y, z, h, b, .55 * ease((f - 8) / 8.) * (1 - ease((f - 36) / 8.)))
    s.fighter(who('ronaldo'), pose, x, y, z, h, 'firm' if f < 24 else 'shout'); s.ball(b, f * .25, front=.5 if df >= -.5 else 0.); t = f / 24.; a = ease((f - 12) / 16.) * (1 - ease((f - hit - 6) / 8.)); q0, zz = cam.project(np.array([(x, 0, 0)], float)); sc = cam.f / zz[0]
    if a > .02 and z > .1: K_ = Skel(body, pose, x, y, z, h); [fire_on(s, [px(cam, K_.an[q_] + V(-.05 - .10 * v + .05 * math.sin(6 * v + t * 20 + sd), 0, -.04 - v * max(.2, K_.an[q_][2] - .1))) for v in np.linspace(0, 1, 9)], sc * .115 * a, t, float(cam.cam(K_.an[q_])[2]) + .12, sd) for q_, sd in (('L', 7), ('R', 12))]; L = Cel(W, H); flame_ring(L, q0[0, 0], q0[0, 1], sc * .85 * (.5 + .5 * a), sc * .13 * (.5 + .5 * a), sc * .50 * a, t, 5, n=26); s.items.append((float(zz[0]) + .8, L.layer()))
    im = s.render(); q = px(cam, c); im = put(im, embers(f, 60, 3, wind=(30., -190.), gain=.9 * a)) if a > .05 else im
    if df < 0: im = comp.over(im, ribbon(cam, [B_(v) + V(0, 0, .05 * math.cos(v * 1.4)) for v in np.linspace(df - .2, df - 4.2, 34)], .13, f * .30))
    if df > 0: im = comp.over(comp.glow(im, q[0], q[1], 560, '#ffb14a', .65 * math.exp(-(f - hit - 4) * .14)), trail(cam, [B_(v) for v in np.linspace(df, max(.01, df - 5), 9)], .30, FIRE3, 1.))
    if 18 <= f < hit: im = pop(im, 'HE CAN', 300, 420, 130, f - 18, LOO, 7); im = pop(im, 'FLY!', 262, 570, 190, f - 26, LOO, 7) if f >= 26 else im
    if hit <= f < hit + 4: im = burst(gold(im, (f - hit) // 2), q[0], q[1], 190, 110, '#fff7e4' if f > hit + 1 else '#1c0d18', f, 14)
    elif f >= hit + 4: im = burst(im, q[0], q[1], 260, 70, '#ffe9b0', f, 10, .8 * math.exp(-(f - hit - 4) * .16))
    return shot_move(im, f, 20 * math.exp(-(f - hit) * .16) if f >= hit else 1.2 + 2.2 * k, 1.05, seed=9)


# ------------------------------------------------------------------ 10  level
HA, HB = V(-7., .1, 2.9), V(1.45, -2.25, .72)
def comet(t): u = t / 9.; return HA * (1 - u) + HB * u if u < 1 else V(1.40, -2.25, max(.125, .72 - .0095 * max(0, t - 13) ** 2))
def s_net2(f):
    cam = Camera3D((-7.0, .55, .66), (0, -.95, 1.42 + .16 * ease((f - 14) / 10.)), 1700 + 150 * ease(f / 26.), roll=.03); s = Arena(cam, f + 600, .5 + .5 * ease((f - 10) / 4.), 2.8); hz = f - 9; s.goal(0, (-2.25, .72), 1.0 * math.sin(min(1, hz / 3.) * PI / 2) * math.exp(-max(0, hz - 3) * .06) if hz > 0 else 0); gk(s, 'kid', f, -7, comet, .10, -1, .95, high=False, short=.07, head=(0, 0, 32)); b = comet(f); s.ball(b, f * .6); t = f / 24.; n = min(f, 9)
    if 1 < f < 18: fire_on(s, [px(cam, comet(q)) for q in np.linspace(n, max(0, n - 6), 12)], float(cam.scale(comet(n))) * .24 * (1 - ease((f - 11) / 6.)) + 1, t, float(cam.cam(b)[2]) + .05)
    im = s.render(); q = px(cam, V(1.42, -2.25, .8))
    if hz >= 0:
        e = math.exp(-hz * .15); im = burst(comp.glow(im, q[0], q[1], 620, '#ffb14a', .7 * e), q[0], q[1], 220, 80, '#ffe9b0', f, 12, .9 * e); L = Cel(W, H); a = max(0, 1 - hz / 26.); r = 110 + 90 * out(hz / 8., 3)
        if a > .05: [flame_stream(L, np.c_[q[0] + r * np.cos(v), q[1] + r * .92 * np.sin(v)], 44 * a, t, 21 + i, smooth=.5) for i, v in enumerate((np.linspace(-1.9, 1.5, 26), np.linspace(1.2, 4.7, 26)))]; im = comp.over(im, L.layer())
    if f in (9, 10): im = gold(im, 1)
    if f >= 13: im = comp.over(im, paper('GOAL!', f - 13, 270, 56, 470, W / 2, 212, SUN))
    return shot_move(im, f, 16 * math.exp(-hz * .18) if hz >= 0 else 2, 1.05, seed=10)


# ------------------------------------------------------------------ 11  two of them
def s_siu(f):
    land = 24; x0 = -8.; u = f - land; cam = Camera3D((x0 - .20, -5.3 + .45 * ease(u / 30.), .52), (x0, 0, 1.30 - .12 * ease((u + 2) / 6.) + .42 * math.sin(min(1, max(0, (f - 5) / 19.)) * PI)), 1830 + 170 * ease((u + 2) / 6.)); s = Arena(cam, f + 660, 1., 3.4); t = f / 24.
    if 0 <= u < 20: q, zz = cam.project(np.array([(x0, .1, 0)], float)); sc = cam.f / zz[0]; e = max(0, 1 - u / 20.); L = Cel(W, H); flame_ring(L, q[0, 0], q[0, 1], sc * (.8 + .9 * out(u / 12., 3)), sc * (.10 + .20 * out(u / 12., 3)), sc * .60 * e, t, 5, n=34); s.items.append((float(zz[0]) + .9, L.layer()))
    for n, xo, yo, d in (('ronaldo', -.56, .12, 0), ('messi', .62, -.06, 2)):
        fy = f - d; y = yo + lerp(fy, (0, 2.2), (4, 1.4), (land, 0), (99, 0)); pose, z, h = mt.siu_pose(fy, land, sprint((7.2 - y) / 3.1), y); s.player(n, pose, x0 + xo, y, z, h, 'grin' if f < 8 else 'shout', **(CLOSED if n == 'messi' and 24 <= f < 40 else {})); [dust(s, x0 + xo + o, y, (fy - land) / 24., 20, 2 + i, 0, .9) for i, o in enumerate((-.3, .3))]
    im = s.render(paper('SIUUU!', u - 1, 330, 58, 480, W / 2, 192, SUN, step=1.4) if u >= 1 else None)
    if u >= 0: im = burst(im, W / 2, H * .55, 800, 60, '#fff6dc', f // 2, 7, .7 * math.exp(-u * .03)); im = ce.bits(im, u, 90, 8, (GOLD, '#fff6e6', '#7fc0ea', '#ffd05a'))
    if u in (0, 2): im = burst(gold(im, u // 2), W / 2, H * .6, 330, 90, '#fff7e4' if u else '#1c0d18', f, 12)
    return shot_move(im, f, mt.shake_in(u), 1.04, seed=11)


# ------------------------------------------------------------------ 12  all four, flat out
def s_race(f):
    x = -16. + .20 * f; cam = Camera3D((x + 3.7 - .012 * f, 0, .40), (x, 0, 1.46), 1420 + 6 * f, roll=.03 * math.sin(f * .2)); s = Arena(cam, f + 720, .8, 4.2); j = .035 * math.sin(f * .55); t = f / 24.; up = dict(nck=(-10, 0, 0), hed=(-10, 0, 0))
    for n, xo, yo, p0 in (('messi', -1.0, -1.18, .20), ('haaland', -1.0, 1.24, .70), ('ronaldo', .08 * math.sin(f * .2), -.36 + j, 0.), ('mbappe', -.08 * math.sin(f * .2), .38 + j, .46)): s.player(n, P(sprint(f * .105 + p0), **up), x + xo, yo, 0, E_, 'rage' if f > 16 else 'firm', look=(0, .4))
    c = Cel(W, H); pr = px(cam, (x - .6, -.36, 1.0)); flame_stream(c, spl(np.array([pr + [-30, 260], pr + [-190, 40], pr + [-300, -260], pr + [-330, -620]]), n=6), 120, t, 4, smooth=.6); pa = px(cam, (x - .6, .38, 1.0)); [zap(c, pa + [40 + 70 * i, 60], pa + [190 + 80 * i, -620 + 60 * math.sin(f + i)], 15, 60 + i + 5 * (f // 2), .6) for i in range(2)]; s.items.append((99., c.layer()))
    for q in range(max(0, f - 16), f, 3): dust(s, -16. + .20 * q - .1, .37 * (-1) ** (q // 3), (f - q) / 24., 12, q, -1.4, .9)
    im = speed(s.render(), f, .35, 22); im = pop(im, 'NEXT GOAL', W / 2, 370, 160, f - 3, LOO, 5); im = pop(im, 'WINS!', W / 2, 530, 185, f - 9, LON, 5) if f >= 9 else im; return shot_move(im, f, 3 + 6 * math.exp(-max(0, f - 9) * .3) * (f >= 9), 1.05, seed=12)


# ------------------------------------------------------------------ 13  the cannon, two men in the way
CAN3 = move('long_shot', (-12., 0.), left=True, h=E_ - .04, goal=(1.6, 1.6))
CAN3.keys = [(d, P(p, hR=(.74, .16, -.02), eR=(1, -.4, -.4), hL=(.66, -.30, -.20), eL=(1, -.4, -.3)) if p and d > 0 else p, e) for d, p, e in CAN3.keys]
def s_cannon(f):
    hit = 15; df = f - hit if f <= hit else 0 if f <= hit + 4 else min(7., (f - hit - 4) * .6); m = CAN3; c = m.touch(who('haaland').body); k = ease(f / 18.); cam = Camera3D((-12 + 3.9 - .25 * k, -.42, .36), (-12 - .3, -.02, 1.36), 1500 + 150 * k, roll=.05); s = Arena(cam, f + 780, .5, 4.2, flip=True); tint(s, .6 * ease(f / 10.), '#0b2446', '#9fdcff'); [crystals(s, -13.4 - 1.5 * j, .1, .8, ease((f - 2 - (2 - j) * 3) / 7.), 9, 40 + j, .9, low=1.) for j in range(3)]; play(s, m, 'haaland', df, 'rage' if f < hit else 'shout', smear=True)
    for n, sg, d in (('ronaldo', -1, 0), ('messi', 1, 2)):                                       # from both sides at once
        g = f - d; xs = -12 + lerp(g, (0, 1.6), (8, 1.0), (15, .70), (24, .62)); ys = sg * lerp(g, (0, 3.6), (7, 2.2), (14, 1.32), (22, 1.0), (36, .95)); h = (0. if sg < 0 else PI) + sg * .18; s.player(n, sprint(g * .12) if g < 6 else seq(g, [(6, sprint(.72), 'io'), (11, df_.SLIDE, 'hold')]), xs, ys, 0, h, 'rage' if f < 21 else 'shout'); [dust(s, xs, sg * lerp(q, (7, 2.2), (14, 1.38), (22, 1.06)), (g - q) / 24., 13, q, 0, .8) for q in range(8, 22, 4)]
    u = max(0, f - hit - 4); B_ = lambda v: c + unit(V(3.0, -.10, .52)) * (.030 * v + .0066 * v * v); b = B_(u); s.ball(b, f * .4, front=.5); dust(s, c[0], c[1], (f - hit) / 40., 26, 3, 1.2, 1.)
    if u > 2: s.items.append((float(cam.cam(b)[2]) + .25, trail(cam, [B_(v) for v in np.linspace(u, 0, 10)], .26, ICE_T, 1.)))
    im = s.render(); q = px(cam, c); qb = px(cam, b)
    if f < hit: im = comp.glow(im, q[0], q[1], 420, '#a8f0ff', .7 * ease(f / 12.))
    if hit <= f < hit + 4: im = burst(cold(im, (f - hit) // 2), q[0], q[1], 200, 110, '#f4feff' if f > hit + 1 else '#0c1830', f, 14)
    elif f >= hit + 4: g = Cel(W, H); kit.focus_lines(g, qb[0], qb[1], 620, n=44, w=8, col='#d6f8ff', seed=f // 2, ry=1.1); im = frost(comp.over(im, g.layer() * .55), q, u, 40, 9)
    if hit + 1 <= f: im = pop(im, 'BOOOM!', W / 2, 390, 205, f - hit - 1, LOI, 8)
    return shot_move(im, f, 18 * math.exp(-(f - hit) * .18) if f >= hit else 2, 1.05, seed=13)


# ------------------------------------------------------------------ 14  not this time
SV, ST0 = 11., V(KX - .05, 1.62, 1.66)
def shell(t): A = V(-9.6, .1, .9); return A * (1 - t / SV) + ST0 * t / SV if t <= SV else ST0 + V(-.13, .012, .235) * (t - SV) + V(0, 0, -.0042) * (t - SV) ** 2
def s_save(f):
    """fingertips.  The ball goes straight up"""
    hold = 4; tt = f if f <= SV else SV if f <= SV + hold else f - hold; k = ease((tt - SV) / 10.); cam = Camera3D((-6.2, -.25, .60), (0, .78 + .10 * k, 1.42 + .72 * k), 1850); s = Arena(cam, f + 830, .5 + .5 * ease((f - 12) / 4.), 2.8, flip=True); s.goal(0)
    gk(s, 'vet', tt, -5, shell, .05, 1, short=-.03, head=(-14, 0, -20)); b = shell(tt); s.ball(b, f * .5, front=.2); im = s.render(); q = px(cam, ST0)
    if tt <= SV: im = comp.over(im, trail(cam, [shell(v) for v in np.linspace(tt, max(0, tt - 6), 10)], .28, ICE_T))
    else: im = comp.over(im, trail(cam, [shell(v) for v in np.linspace(tt, max(SV, tt - 7), 10)], .20, (GOLD, '#ffe9a8', '#ffffff')))
    if SV <= f < SV + hold: im = burst(gold(im, int(f - SV) // 2), q[0], q[1], 180, 110, '#fff7e4' if f > SV + 1 else '#1c0d18', f, 14)
    if f >= SV + hold: u = f - SV - hold; im = frost(im, q, u, 40, 12, 1300); im = burst(im, q[0], q[1], 260, 70, '#fff2c0', f, 11, .85 * math.exp(-u * .2))
    if f >= SV + 1: im = pop(im, 'SAVED!', 675, 520, 158, f - SV - 1, LOO, 6)
    return shot_move(im, f, 17 * math.exp(-(f - SV) * .18) if f >= SV else 2, 1.05, seed=14)


# ------------------------------------------------------------------ 15  lightning does strike twice
VOLT3 = move('air_shot', (-6.4, 0.), left=False, h=E_, goal=(-1.0, 1.5)); FLYK = P(LAND, root=(0, 0, -.02), pel=(8, 0, 0), cst=(6, 0, 0), nck=(-14, 0, 0), hed=(-16, 0, 0), hL=(.60, .10, -.10), hR=(.60, .30, .10), gL='open', gR='fist', fL=(.09, -.10, .10), fR=(.10, .20, .34), kL=(.3, 1, 0), kR=(.3, 1, 0), tL=(6, -40, 0), tR=(4, -20, 0))
VOLT3.keys = [(-16, sprint(.3), 'io'), (-13, sprint(.8), 'io'), (-10, GATHER, 'out'), (-6, FLYK, 'io'), (-3, VWIND, 'in'), (0, VTOUCH, 'out'), (7, VFOL, 'io'), (14, LAND, 'hold')]
VOLT3.path = [(-16, -4.6, 0), (-13, -2.9, 0), (-10, -1.5, 0), (-6, -.62, .74), (-3, -.22, 1.16), (0, 0, 1.22), (3, .12, 1.15), (12, .7, 0)]; VOLT3.run = 0.
def s_strike(f):
    hit = 42; df = lerp(f, (0, -14.5), (6, -11), (11, -8.4), (18, -5.6), (36, -1.5), (hit, 0), (hit + 5, 0), (hit + 13, 4), (hit + 18, 7)); m = VOLT3; body = who('mbappe').body; c = m.touch(body); k = ease((f - 6) / 32.); an = -.34 + .50 * k; R_ = 5.2 - .5 * k; mx = -6.65
    cam = Camera3D((mx + R_ * math.sin(an), -R_ * math.cos(an), .34), (mx + .52 - .9 * (1 - ease(f / 13.)), 0, lerp(f, (0, 1.15), (10, 1.45), (20, 1.95), (32, 2.22), (hit + 18, 2.05))), 1700 + 260 * k, roll=.05 * k); s = Arena(cam, f + 880, .7 if f < hit else 1., 3.4, flip=True); s.goal(0); tint(s, .92 * ease((f - 5) / 8.))
    g = V(0, -1.0, 1.5) - c; B_ = lambda q: c + V(.03 * -q, 0, -.30 * q - .010 * q * q) if q <= 0 else c + g * q / 9.; b = B_(df); ph = mt.MOVES['header'].at(min(lerp(f, (0, -13), (6, -9), (15, -4), (34, -1), (hit + 16, 9)), 9))[0]; zr = lerp(f, (0, 0), (6, 0), (16, .62), (24, .66), (38, .30), (hit + 4, 0)); xr = c[0] + .12
    s.player('ronaldo', watch(ph, xr, .70, zr, W_ + .2, b, .9), xr, .70, zr, W_ + .2, 'firm' if f < 22 else 'shout', look=(0, .6), **(dict(wide=1) if f >= 24 else {})); pose, x, y, z, h = m.at(df)
    for j in range(1, 4):
        if 4 < f < 26: q = m.at(max(-16, df - 1.3 * j)); s.player('mbappe', q[0], *q[1:4], q[4]); s.ghost((LIME, '#9a76f2', VIO)[j - 1], (.55 - .13 * j) * (1 - ease((f - 18) / 8.)))
    play(s, m, 'mbappe', df, 'grin' if f < 30 else 'shout', smear=hit - 2 <= f < hit + 8); s.ball(b, f * .25, front=.5 if df >= -.5 else 0.); bolt(s, cam, [V(x, y, z + .9)] + [V(*m.at(max(-16, df - v))[1:4]) + V(0, 0, .75 + .25 * math.sin(v * 3 + f)) for v in (1.2, 2.6, 4.2, 6.5)], 20 * (1 - .75 * ease((f - 16) / 14.)) + 2, 41, f, .3)
    im = s.render(); q = px(cam, c); a = ease((f - 14) / 16.) * (1 - ease((f - hit - 6) / 8.)); ft = Skel(body, pose, x, y, z, h).an['R']; fq = px(cam, ft)
    if a > .05: L = Cel(W, H); [zap(L, fq, fq + 260 * a * np.array([math.cos(v), math.sin(v)]), 9 * a + 2, 90 + i + 7 * (f // 2), .6) for i, v in enumerate(np.arange(5) * 1.26 + f * .4)]; im = comp.over(comp.glow(im, fq[0], fq[1], 420, '#d8ff8a', .5 * a), L.layer())
    if 14 <= f < 32 and f // 2 % 5 == 0: im = im * .84 + rgb('#d9ceff') * .16                         # sheet lightning
    if df < 0: im = comp.over(im, trail(cam, [B_(df - v) for v in np.linspace(0, 4, 8)], .15, (GOLD, '#fff6e2'), .8))
    if df > 0: im = comp.over(comp.glow(im, q[0], q[1], 600, '#e8ff9a', .65 * math.exp(-(f - hit - 5) * .14)), trail(cam, [B_(v) for v in np.linspace(df, max(.01, df - 5), 9)], .32, VOLT, 1.))
    if 16 <= f < hit: im = pop(im, "IT'S NOT", 325, 400, 122, f - 16, LON, 7); im = pop(im, 'OVER!', 320, 540, 165, f - 24, LON, 7) if f >= 24 else im
    if hit <= f < hit + 5: im = burst(gold(im, (f - hit) // 2 % 2), q[0], q[1], 180, 120, '#fbffe0' if f > hit + 1 else NIGHT, f, 14)
    elif f >= hit + 5: im = burst(im, q[0], q[1], 260, 70, '#f1ffc4', f, 10, .8 * math.exp(-(f - hit - 5) * .16))
    return shot_move(im, f, 20 * math.exp(-(f - hit) * .16) if f >= hit else 1.4 + 2.2 * k, 1.05, seed=15)


# ------------------------------------------------------------------ 16  the whole goal lights up
ZA, ZB = V(-7.5, .1, 2.6), V(1.5, -1.55, 1.55)
def zing(t): u = t / 7.; return ZA * (1 - u) + ZB * u if u < 1 else V(1.42, -1.55, max(.125, 1.55 - .0095 * max(0, t - 12) ** 2))
def s_net3(f):
    cam = Camera3D((-6.6, .55, .60), (0, -.62, 1.52 - .06 * ease((f - 20) / 10.)), 1660 + 140 * ease((f - 16) / 14.), roll=-.03); s = Arena(cam, f + 960, .4 + .6 * ease((f - 9) / 4.), 2.8, flip=True); hz = f - 7; tint(s, .92 * (1 - .5 * ease((f - 12) / 14.))); s.goal(0, (-1.55, 1.55), 1.1 * math.sin(min(1, hz / 3.) * PI / 2) * math.exp(-max(0, hz - 3) * .05) if hz > 0 else 0)
    gk(s, 'vet', f, -8, zing, .35, -1, .95, short=.10, head=(0, 0, 30)); s.ball(zing(f), f * .6); im = s.render()
    if f < 15: im = comp.over(im, trail(cam, [zing(min(v, 7)) for v in np.linspace(min(f, 7), max(0, min(f, 7) - 5), 10)], .30, VOLT, 1 - ease((f - 7) / 7.)))
    q = px(cam, V(1.45, -1.55, 1.55))
    if hz >= 0:
        e = math.exp(-hz * .14); a = max(0., 1 - hz / 26.); L = Cel(W, H); F_ = [px(cam, p) for p in ((0, -3.66, 0), (0, -3.66, 2.44), (0, -1.2, 2.44), (0, 1.2, 2.44), (0, 3.66, 2.44), (0, 3.66, 0))]
        if a > .04: [zap(L, F_[i], F_[i + 1], 17 * a + 1, 11 + i + 9 * (f // 2), .8) for i in range(5)]; [zap(L, q, q + (420 * a + 60) * np.array([math.cos(v), math.sin(v)]), 13 * a + 1, 51 + i + 9 * (f // 2), .7) for i, v in enumerate(np.arange(6) * 1.05 + .3 * (f // 2))]
        im = comp.over(burst(comp.glow(im, q[0], q[1], 700, '#e8ff9a', .8 * e), q[0], q[1], 250, 90, '#fbffe0', f, 13, .9 * e), L.layer())
    if f in (7, 8): im = gold(im, 1)
    if f >= 12: im = comp.over(im, paper('GOAL!!', f - 12, 270, 54, 470, W / 2, 194, NEXT))
    return shot_move(im, f, 18 * math.exp(-hz * .16) if hz >= 0 else 2, 1.05, seed=16)


# ------------------------------------------------------------------ 17  arms folded, both of them
def s_arms(f):
    x0 = -9.; ys = [(0, 4.2), (8, 2.4), (13, 1.45), (19, .65), (25, .22), (31, .0)]; y = lerp(f, *ys); k = ease((f - 22) / 14.); cam = Camera3D((x0 - .55 + .45 * k, -4.7 + .2 * k + .004 * f, .42 + .16 * k), (x0 + .04, 0, 1.18 + .06 * k), 2050 + 130 * k); s = Arena(cam, f + 1030, 1., 3.6); run = sprint((4.2 - y) / 3.); t = f - 33
    pose = run if f < 9 else seq(f, [(9, run, 'in'), (14, KNEES, 'io'), (21, KNEES, 'io'), (28, KFOLD, 'hold')]) if f < 30 else P(KFOLD, cst=(-8 - 1.4 * math.sin(f * .2), 0, 0), hed=(-4 + 2 * math.sin(f * .2), 0, -6)); s.player('mbappe', pose, x0 - .26, y, 0, PI + .08, 'shout' if f < 24 else 'smile'); [dust(s, x0 - .26 + .1 * math.sin(j), lerp(j, *ys) + .1, (f - j) / 24., 14, j, 0, .9) for j in range(12, 30, 3)]
    yh = lerp(f, (0, 6.6), (16, 2.6), (24, 1.2), (28, 1.0)); rh = sprint((6.6 - yh) / 3.1); ph = rh if f < 22 else seq(f, [(22, rh, 'io'), (28, READYUP, 'io'), (34, PROUD, 'hold')]) if f < 34 else P(PROUD, cst=(-7 - 1.2 * math.sin(f * .17), 0, 0), hed=(-4, 0, 6)); s.player('haaland', ph, x0 + .42, yh, 0, PI - .06, 'grin' if f < 30 else 'smile'); c = Cel(W, H)
    if t >= 0:
        for i in range(6): x = 90 + 180 * i; zap(c, (x + 50 * math.sin(f // 3 * 2.3 + i), -30), (x - 40 + 60 * math.sin(f // 3 * 1.7 + i), 1250), 13 + 7 * (i % 2), 11 + f // 3 * 7 + i)
    im = s.render(c.layer() * (.35 + .65 * math.exp(-t * .10)) if t >= 0 else None)
    if t >= 0: im = burst(im, W / 2, H * .52, 760, 60, '#fbffe0', f // 2, 7, .7 * math.exp(-t * .06)); im = ce.bits(im, t + 6, 110, 8, (VIO, LIME, '#fff6e6', '#7fe0ff'))
    if t in (0, 1): im = burst(gold(im, 1), W / 2, H * .52, 330, 90, NIGHT, f, 12)
    if t >= 1: im = pop(im, 'NEW GEN', W / 2, 310, 188, t - 1, LON, 4); im = pop(im, 'WINS', W / 2, 480, 200, t - 6, LON, 4) if t >= 6 else im
    return shot_move(im, f, 14 * math.exp(-t * .2) if t >= 0 else 2.2 * (f > 8) + .8, 1.04, seed=17)


# ------------------------------------------------------------------ 18  the ball goes from one generation to the next, and off we go again
def s_torch(f):
    x0 = -20.; k = ease(f / 40.); go = f - 46; cam = Camera3D((x0 + .25 - .35 * k, -5.3 + .3 * k, .72), (x0 + .02, 0, 1.28), 1660 + 90 * k); s = Arena(cam, f + 1100, .9, 3.8); PASS = P(POSES['contra'], fR=(.08, .26, .10), kR=(.2, 1, .2), tR=(6, -10, 0), hL=(.34, .10, -.47), hR=(.34, .10, -.47), eL=(1, -.55, 0), eR=(1, -.55, 0), gL='fist', gR='fist'); STAND_ = P(PASS, fR=(.10, -.04, .043), tR=(8, 0, 0))
    b = V(lerp(f, (0, x0 - .60), (12, x0 - .58), (24, x0 + .52), (99, x0 + .52)), -.62, .125); xm = x0 - 1.04; xb = x0 + 1.0
    SHK = P(POSES['contra'], pel=(5, 0, 0), hR=(-.24, .56, -.20 + .05 * math.sin(f * .9) * (10 < f < 34)), eR=(1, -.4, -.5), gR='open', wR=(0, 0, 0), hL=(.10, .05, -.72), eL=(1, -.4, 0), gL='relax'); WAIT = P(POSES['contra'], hL=(.34, .10, -.47), hR=(.34, .10, -.47), eL=(1, -.55, 0), eR=(1, -.55, 0), gL='fist', gR='fist'); ph_ = lambda o: idle(seq(f + o, [(0, WAIT, 'io'), (4, WAIT, 'io'), (11, SHK, 'hold')]), f * 2 + 7 * o)
    for n, sg, hh in (('ronaldo', -1, E_), ('haaland', 1, W_)): s.player(n, watch(ph_(sg), x0 + sg * .37, .95, 0, hh, (x0 - sg * .37, .95, 1.78), .8), x0 + sg * .37, .95, 0, hh, 'grin' if f > 12 else 'smile')          # the two number ones shake hands
    FB = P(STAND_, hR=(.02, .74, -.02), eR=(.8, -.4, -.6), gR='point', wR=(0, 0, 0));
    pm = seq(f, [(0, STAND_, 'io'), (8, P(STAND_, fR=(.10, -.16, .10), tR=(6, -30, 0)), 'in'), (12, PASS, 'out'), (18, PASS, 'io'), (24, FB, 'hold')]); s.player('messi', watch(idle(pm, f * 2 + 3), xm, -.28, 0, E_ - .25, b if f < 20 else (xb, -.3, 1.55), .85), xm, -.28, 0, E_ - .25, 'smile' if f < 24 else 'grin')
    nod = 12 * math.sin(min(1, max(0, (f - 30) / 9.)) * PI); TRAP = P(STAND_, fL=(.08, .28, .17), kL=(.2, 1, .2), tL=(6, 10, 0)); pb = seq(f, [(0, STAND_, 'io'), (17, STAND_, 'io'), (23, TRAP, 'hold'), (40, TRAP, 'io'), (45, P(GATHER), 'hold')]); qb = watch(pb, xb, -.30, 0, W_ + .25, b if f < 28 else (xm, -.3, 1.45), .85); qb = P(qb, hed=tuple(np.asarray(qb['hed']) + [nod, 0, 0]))
    if go < 0: s.player('mbappe', idle(qb, f * 2 + 9), xb, -.30, 0, W_ + .25, 'calm' if f < 24 else 'grin'); s.ball(b, .3 + (b[0] - x0) / .125, front=.1)
    else:                                                                                          # gone: straight at the camera, which is where the film begins
        u = min(1., (go + 1) / 6.); p = lambda v: V(xb * (1 - v) + (x0 + .1) * v, -.30 - 3.3 * v ** 1.5, 0); q = p(u); [(s.player('mbappe', sprint(.3 + go * .13 - .05 * j), *p(max(0, u - .13 * j)), PI, 'grin'), s.ghost((LIME, '#9a76f2')[j - 1], .5 - .15 * j)) for j in (1, 2) if go < 7]
        if q[1] > cam.eye[1] + 1.05: s.player('mbappe', P(sprint(.3 + go * .13)), *q, PI, 'shout')
        bolt(s, cam, [p(v) + V(0, 0, .9 + .2 * math.sin(9 * v + f)) for v in np.linspace(u, 0, 5)], 24 * max(0, 1 - max(0, go - 4) / 7.) + 1, 33, f, .3); dust(s, xb, -.3, go / 24., 26, 5, 0, 1.2)
    im = ce.bits(s.render(), f + 70, 60, 9, (GOLD, VIO, LIME, '#fff6e6'))
    if go >= 2: L = Cel(W, H); [zap(L, (W / 2 + 60 * i, 1000), (W / 2 + 60 * i + 900 * math.cos(v), 1000 + 1150 * math.sin(v)), 26, 7 + i + 5 * (f // 2), .7) for i, v in enumerate((-2.2, -1.2, .6, 2.6))]; im = comp.over(comp.glow(im, W / 2, 1000, 900, '#e8ff9a', .5 * min(1, go / 6.)), L.layer())
    if 14 <= f < 48: im = pop(im, 'NOT BAD, KID.', W / 2, 360, 138, f - 14, LOO, 4)
    if 32 <= f: im = pop(im, 'AGAIN!', 640, 1500, 200, f - 32, LON, -5)
    if go >= 3: im = speed(im, f, .8, 40)
    if go >= 8: im = im * (1 - ease((go - 7) / 4.) * .75) + rgb('#f4ffd0') * ease((go - 7) / 4.) * .75
    return shot_move(im, f, 11 * math.exp(-go * .2) if go >= 0 else 1.4, 1.03, seed=18)


SHOTS = [('bolt', 36, (0, 0)), ('cross', 28, (0, 0)), ('volley', 34, (0, 0)), ('net1', 42, (0, 0)), ('om', 52, (0, 1)), ('old', 42, (0, 1)), ('weave', 42, (0, 1)), ('feed', 28, (0, 1)), ('fly', 58, (0, 1)), ('net2', 38, (0, 1)), ('siu', 48, (1, 1)), ('race', 32, (1, 1)), ('cannon', 34, (1, 1)), ('save', 32, (1, 1)), ('strike', 58, (1, 1)), ('net3', 40, (1, 1)), ('arms', 64, None), ('torch', 56, None)]
GOALS = dict(net1=(18, (0, 1), 1), net2=(11, (1, 1), 0), net3=(9, (1, 2), 1)); START = {}; N = 0
for _s in SHOTS: START[_s[0]] = N; N += _s[1]
sh.__dict__.update({k: v for k, v in list(globals().items()) if k.startswith('s_')}); sh.__dict__.update(SHOTS=SHOTS, GOALS=GOALS, START=START, N=N, score=score, DIR='out/short3', OUT='out/oldgen_vs_newgen_short.mp4')
if __name__ == '__main__': sh.main()
