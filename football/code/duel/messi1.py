"""MESSI walks: a looping upright Short in one long take.  The voice decides the timing (out/messi1/voice.json).
  python -m duel.messi1 words | look [FROM TO STEP] | big SEC SEC ... | still SEC | render | patch FROM TO          -> out/messi1
Everybody sprints, he strolls.  You mark him.  Round his head, up into the map he draws, down to you and a butterfly: he is gone.  The last seconds (you get up) are the run-up to the first picture."""
from duel.looper import *
from duel.mbappe1 import stopwatch
from duel.defend import jockey, STANCE
from duel.match import SAT, play
SCRIPT = [(0.05, "Why is *Messi just *walking?"), (2.17, "You're *marking him at the *2026 *World *Cup."), (5.04, "Everyone is *running."), (6.48, "But *64 *percent of his distance was just *walking."), (10.08, "No outfield player walked *more."), (12.32, "You think he's *tired?"), (13.59, "Look at his *head."), (14.55, "*Left."), (15.11, "*Right."), (15.71, "*Left again."), (16.45, "He's drawing a *map."), (17.57, "Where you *are."), (18.37, "And where you're *not."), (19.8, "You look away for *one *second."), (21.63, "And he's *gone."), (22.72, "*Goal."), (23.73, "He scored *8 at that World Cup."), (25.8, "And he's *39."), (27.31, "You get *up."), (28.22, "You *find him again."), (29.3, "And you *think:")]
F_ = Film('messi1', SCRIPT, 29.89); said, at, N = F_.said, F_.at, F_.N

# ------------------------------------------------------------------ when
MARK = at("you're"); YEAR = at('2026'); EVER = at('everyone'); PCT = at('64'); WLK = at('walking', 1); MORE = at('no'); TIR = at('tired'); HEADF = at('head'); L1, R1, L2 = at('left'), at('right'), at('left', 1); MAP = at('map'); ARE = at('are'); NOTW = at('and', 0); FREE = at('not')
AWAY = at('look', 1); ONE = at('one'); VAN = at('second', 0, .12); GONE = at('gone'); NETF = at('goal', 0, .08); SCO = at('he', 1 if 0 else -1) if 0 else at('scored') - 3; EIGHT = at('8'); AGE = at('39'); SO = at('get') - 8; UP = at('get'); FIND = at('find'); THINK = at('think', 1)
Z = lambda f: f - N                                                                             # the clock of the last seconds
# ------------------------------------------------------------------ who and where.  The goal is at x = 0; he attacks along +x
V_ = .050; X0 = -2.0 - 14.5 - V_ * VAN; YY = -.85; GAP = 3.3; xm = lambda g: X0 + V_ * g
GETUP = Z(UP) + 4; xy = lambda g: xm(min(max(g, GETUP + 16), AWAY + 4)) + GAP
FM = {}
TEAM = lambda c, sh, tr, sk, hair, seed: (lambda: rn.Fig('crowd', spec=dict(kit=1, cloth=c, shorts=sh, sock=c, trim=tr, skin=sk, boot='dblk', haircol=hair), body=dict(H=1.78, heads=7.3, sw=.098), seed=seed))
DK_, BR_, BL_ = ['#5a5664', '#25232b', '#131218', '#060609'], ['#8a6a4a', '#5a4030', '#34241c', '#140e0a'], ['#e8cf96', '#c9a561', '#8d6a3a', '#3c2a18']
CAST_ = dict(you=person, messi=lambda: who('messi'), a=TEAM('kitred', 'kitwhite', 'kitwhite', 'skinl', DK_, 4), b=TEAM('kitred', 'kitwhite', 'kitwhite', 'skinr', BR_, 7), c=TEAM('kitwhite', 'kitnavy', 'kitblue', 'skinl', BR_, 5), d=TEAM('kitwhite', 'kitnavy', 'kitblue', 'skinr', DK_, 9), e=TEAM('kitred', 'kitwhite', 'kitwhite', 'skinl', BL_, 12))
def fig(n):
    if n not in FM: FM[n] = CAST_[n]()
    return FM[n]


#        who  lane  the picture in which he passes Messi, way
RUN_ = [('a', -2.0, 7, 1), ('c', 1.7, -3, 1), ('b', 3.3, EVER + 9, -1, 1.5), ('d', 2.2, EVER + 19, 1, 1.5), ('e', -2.6, EVER + 26, -1, 1.5), ('a', -3.9, EVER + 13, 1, 1.5), ('c', 3.9, EVER + 31, -1, 1.5), ('d', -3.0, PCT + 24, 1), ('b', -5.2, WLK + 14, -1), ('c', 5.3, MORE + 16, 1), ('a', -6.6, 26, -1), ('e', 2.6, Z(FIND) - 4, -1)]
LO, HI_, VR = -64., -7., .32
def runner(i, g):
    """up and down the pitch for ever: x, way (-1..1), speed"""
    n, y, c0, w, *d = RUN_[i]; L = HI_ - LO; x0 = xm(c0) + (d[0] if d else 0) - LO; u = ((x0 if w > 0 else 2 * L - x0) + VR * (g - c0)) % (2 * L); return n, (LO + u if u < L else LO + 2 * L - u), y, 1 if u < L else -1


STROLL = dict(gL='open', gR='open')
def head_yaw(g): return 58 * (sm(L1 - 3, L1 + 2, g) - 2 * sm(R1 - 3, R1 + 2, g) + 2 * sm(L2 - 3, L2 + 2, g) - sm(L2 + 15, L2 + 24, g)) + 9 * math.sin(g * .05) * (g < TIR)
SH = (-7.0, 1.1); SHOT = NETF - 9; MV = move('tap_in', SH, h=E_ - .22, left=True, goal=(-2.3, 1.2), T=9, arc=.5, inn=('roll', .05, .1)); TURN = SHOT + 17
def messi(g):
    if g < VAN + 1:
        y = head_yaw(g); p = walk(xm(g) / 1.42); return P(p, hed=(4 + 4 * sm(TIR - 10, TIR, g) * (1 - sm(HEADF - 2, HEADF + 6, g)), 0, y * .62), nck=(2, 0, y * .38), cst=(p['cst'][0] + 1, p['cst'][1], p['cst'][2] + y * .12), **STROLL), xm(g), 0., 0., E_
    if g < TURN: return MV.at(g - SHOT)
    q, x, yy, z, h = MV.at(17); u = sm(TURN, TURN + 12, g); s_ = .052 * max(0, g - TURN - 5); p = walk(s_ / 1.42 + .1); return mix_pose(q, P(p, hed=(-2, 0, 0), **STROLL), sm(TURN, TURN + 8, g)), x - s_, yy - .05 * 0, 0., h + (W_ - h) * u


def ball(g):
    t = g - SHOT; a = MV.touch(fig('messi').body); b = V(1.35, -2.3, 1.2)
    if t < 0: return V(a[0] + .03 * t, a[1] - .32 * t, .125)
    if t < 9: u = t / 9.; p = a + (b - a) * u; p[2] += .5 * 4 * u * (1 - u); return p
    k = t - 9; return V(b[0] - .3 * (1 - math.exp(-k * .12)), b[1], .13 + 1.07 * abs(math.cos(min(k, 26) * .24)) * math.exp(-k * .10) * (k < 26))


RISE = [(0, SAT, 'io'), (9, P(SAT, root=(0, .02, -.30), pel=(26, 0, 0), wst=(18, 0, 0), cst=(12, 0, 0), nck=(0, 0, 0), hed=(-4, 0, 0), hL=(.46, .24, -.84), hR=(.46, .24, -.84), gL='flat', gR='flat', fL=(.16, .20, .043), fR=(.16, .12, .043), tL=(0, 0, 0), tR=(0, 0, 0)), 'io'), (20, STANCE, 'hold')]
def you(g):
    if g < GETUP + 20:
        k = g - GETUP; p = seq(max(0, k), RISE); b = math.sin(g * .5) * (k < 0); return P(p, hed=(6 * abs(b), 7 * b, 12 * b)) if k < 0 else p, xy(g), YY, 0., W_
    x = xy(g); p = jockey((x - xy(GETUP)) / .36)
    a = sm(AWAY - 3, AWAY + 6, g); b = sm(GONE - 5, GONE, g); w = a * (1 - b)
    if w > 0: p = mix_pose(p, P(STANCE, root=(0, 0, -.03), pel=(6, 0, 0), wst=(2, 0, 0), cst=(0, 0, 10), nck=(-8, 0, 12), hed=(-18, 0, 20), hL=(.34, .20, -.80), hR=(.34, .20, -.80), gL='open', gR='open'), w)
    if b > 0: p = P(POSES['contra'], root=(0, 0, -.03), cst=(-8, 0, 0), hL=(.60, .36, .46), hR=(.60, .36, .46), eL=(1, -.2, -.4), eR=(1, -.2, -.4), gL='splay', gR='splay', fL=(.17, .0, .043), fR=(.17, .0, .043)) if b >= 1 else mix_pose(p, P(STANCE, hed=(-4, 0, 0)), b)
    return p, x, YY, 0., W_


def you_face(g):
    if g < GETUP: return dict(mood='hurt' if g % 30 < 8 else 'tired')
    if g < GETUP + 22: return dict(mood='straining')
    if g < AWAY: return dict(mood='determined' if g > 0 or 1 else 'firm')
    if g < GONE - 4: return dict(mood='smile', look=(.5, .2))
    return dict(mood='shocked')


def fly(g): u = (g - AWAY + 10) / float(GONE - AWAY + 4); return V(xy(g) - .9 + .1 * math.sin(g * .21), YY - .75 + 1.35 * u + .06 * math.sin(g * .3), 1.98 + .10 * math.sin(g * .37) + .08 * u)

# ------------------------------------------------------------------ the camera: one take.  Compass 10 = in front of him, 90 = his left side, 180 = behind him
t_ = lambda f: f / 24.
MP = lambda g: V(xm(min(g, VAN)), 0, 0); YP = lambda g: V(xy(g), YY, 0); GP = lambda g: V(-1., -.35, 0); SP = lambda g: V(messi(max(g, TURN))[1], SH[1], 0)
K = [(t_(Z(SO)) - .2, 'Y', (-.10, .05, .78), -152, 3, 3.5, 1600, .03, 'Y', .002), (t_(Z(UP)) + .05, 'Y', (-.10, .05, .84), -144, 1, 3.2, 1620, .02, 'Y', .002),       # you, on the grass
     (t_(GETUP) + .70, 'Y', (-.10, .10, 1.22), -92, 0, 3.7, 1600, .00, 'Y', .002),                 # round you while you get up
     (t_(Z(FIND)) + .45, 'Y', (-1.3, .46, 1.30), -6, 2, 3.5, 1620, .00, 'Y', .002),                # over your shoulder: there he is
     (t_(Z(THINK)) - .05, 'M', (.30, .18, 1.20), 4, 1, 3.9, 1640, .00, 'M', .003),
     (0., 'M', (.05, .06, 1.10), 10, 0, 3.55, 1640, .00, 'M', .003),                             # the first picture
     (said('walking') + .25, 'M', (.00, .02, 1.06), 16, -2, 3.35, 1640, .00, 'M', .003),
     (t_(MARK) + .55, 'Y', (-1.5, .32, 1.20), 6, 3, 4.1, 1600, .00, 'Y', .002),                  # back past your shoulder
     (t_(YEAR) + .45, 'Y', (-1.5, .22, 1.18), 18, 3, 4.6, 1600, .00, 'Y', .002),
     (t_(EVER) + .35, 'M', (1.5, -.2, 1.02), 74, 2, 7.2, 1600, .00, 'M', .002),                    # from the side: everyone runs
     (t_(PCT) - .25, 'M', (1.3, -.2, 1.02), 82, 1, 6.6, 1600, .00, 'M', .002),
     (t_(PCT) + .55, 'M', (.05, .00, 1.34), 52, -3, 3.9, 1640, .02, 'M', .003),                    # low, in front of him: the number over his head
     (t_(MORE) + .6, 'M', (.05, .00, 1.38), 24, -4, 3.7, 1640, .00, 'M', .003),
     (t_(TIR) - .10, 'M', (.02, .00, 1.50), 8, 0, 2.05, 1900, .00, 'M', .006), (t_(TIR) + .5, 'M', (.02, .00, 1.52), 12, 0, 1.75, 1950, .00, 'M', .006),         # his face
     (t_(L1) - .12, 'M', (.50, .00, 1.48), 158, 7, 2.9, 1600, .00, 'M', .002),                     # round behind him: what he sees
     (t_(L2) + .30, 'M', (.90, .00, 1.50), 176, 10, 3.5, 1560, .00, 'M', .002),
     (t_(MAP) + .15, 'M', (4.0, .30, .0), 180, 33, 12.5, 1500, .00, 'M', .001),                     # up: the map
     (t_(FREE) + .25, 'M', (5.0, .40, .0), 180, 38, 14.5, 1500, .00, 'M', .001),
     (t_(AWAY) + .10, 'Y', (.00, .46, 1.22), 180, 3, 5.6, 1800, .00, 'Y', .003),                   # down to you, over his shoulder
     (t_(VAN) - .1, 'Y', (.00, .48, 1.26), 180, 2, 5.4, 1800, .00, 'Y', .003),
     (t_(GONE) + .36, 'Y', (.00, .48, 1.26), 180, 2, 5.3, 1800, .00, 'Y', .003),
     (t_(NETF) - .12, 'G', (.00, .30, 1.30), 180, 5, 11.6, 1560, .00, 'G', .001),                 # past you: the goal
     (t_(NETF) + .40, 'G', (.00, .30, 1.36), 180, 4, 10.9, 1600, .00, 'G', .001),
     (t_(EIGHT) + .10, 'S', (.00, -.30, 1.42), 184, -3, 4.6, 1640, .00, 'S', .002),                # he walks back
     (t_(AGE) + .3, 'S', (.00, -.06, 1.50), 178, -3, 3.4, 1640, .00, 'S', .003), (t_(SO) + .3, 'S', (.00, -.04, 1.52), 177, -3, 3.1, 1640, .00, 'S', .003)]
TR = Track(K, dict(M=MP, Y=YP, G=GP, S=SP), seed=2); F_.takes((-999, TR, 0), (SO, TR, N)); look = F_.look


_OUT = []
def blocked(i, g):
    """nobody may run between the camera and the one it looks at (you while you get up, Messi in the first picture and under the 64 %): such a pass is left out from the moment he would come into the picture until he is out of it"""
    if not _OUT:
        q0, q1 = Z(SO), AWAY; look_at = lambda q: YY if q < Z(FIND) + 22 else 0. if q < MARK or PCT - 2 <= q < HEADF + 12 else None
        for j in range(len(RUN_)):
            bad = []; run = []; hit = False
            for q in range(q0, q1 + 1):
                c = TR.cam(q)[0]; _n, x, y, _w = runner(j, q); z = float(c.cam(V(x, y, 1))[2]); u = px(c, V(x, y, 1))[0] if z > .3 else 1e9; inn = z > .3 and -420 < u < W + 420
                if inn:
                    run.append(q); t = look_at(q)
                    if t is not None: o = V(xy(q) if t == YY else xm(q), t, 1); hit |= z < float(c.cam(o)[2]) + .3 and abs(u - px(c, o)[0]) < 430
                if run and (not inn or q == q1): bad += [(run[0], run[-1])] if hit else []; run, hit = [], False
            _OUT.append(bad)
    return any(a <= g <= b for a, b in _OUT[i])


# ------------------------------------------------------------------ things
def streaks(s, x, y, w, a, seed):
    """speed lines behind a runner"""
    cam = s.cam; c = Cel(W, H); r = np.random.default_rng(seed)
    for i in range(7):
        z = .25 + i * .24; u0, u1 = .35 + .3 * r.random(), 1.5 + 1.6 * r.random(); q = cam.clip_seg(V(x - w * u0, y, z), V(x - w * u1, y, z))
        if q is not None and np.abs(q).max() < 6000: c.line(np.array(q), float(np.clip(cam.scale(V(x, y, z)) * .030, 2, 12)), '#ffffff', taper=(.1, 1.), press=0)
    s.items.append((float(cam.cam(V(x, y, 1))[2]) + .05, c.layer() * a))


def dotted(s, n=5):
    """turn the last figure into a dashed outline of itself"""
    z, L = s.items.pop(); a = (L[..., 3] > .4).astype(np.uint8); cs, _ = cv2.findContours(a, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); c = Cel(W, H)
    for k in cs:
        q = k[:, 0].astype(float)
        if len(q) < 60: continue
        for i in range(0, len(q) - 30, 54): c.line(q[i:i + 31:5], 15, INK_, taper=(0, 0), press=0); c.line(q[i:i + 31:5], 9, '#ffffff', taper=(0, 0), press=0)
    s.items.append((z, c.layer()))


def flat(s, c_, L, col, a=1.):
    """a shape painted on the grass"""
    q, z = s.cam.project(np.c_[np.asarray(L, float), np.full(len(L), .012)])
    if z.min() > .3: c_.fill(q, col, a)


def cone(s, g):
    """what he looks at"""
    a = sm(HEADF, HEADF + 8, g) * (1 - .55 * sm(MAP - 6, MAP + 8, g)) * (1 - sm(AWAY - 14, AWAY - 4, g))
    if a <= .01: return
    c = Cel(W, H); x = xm(g); y = math.radians(head_yaw(int(g // 2) * 2)); f = lambda r, w: [(x + .35 * math.cos(y), .35 * math.sin(y))] + [(x + r * math.cos(y + u), r * math.sin(y + u)) for u in np.linspace(-w, w, 14)]; flat(s, c, f(9., .36), '#fff6b0', .38 * a); flat(s, c, f(6., .30), '#ffe45e', .42 * a); s.ground(c)


def chart(s, g):
    """the pitch as he sees it: a grid, a ring under everybody, the room that is free"""
    k = sm(L2 + 8, MAP + 4, g) * (1 - sm(AWAY - 12, AWAY - 3, g))
    if k <= .01: return k
    s.im = (s.im * (1 - .55 * k) + np.array([.05, .13, .30], f32) * .55 * k).astype(f32); c = Cel(W, H); cam = s.cam; ln = lambda a, b, w, col, al=1.: (lambda q: q is not None and np.abs(q).max() < 9000 and c.line(np.array(q), w, col, taper=(0, 0), press=0, alpha=al))(cam.clip_seg(V(*a, .012), V(*b, .012)))
    for x in np.arange(-45, 1, 2.5): ln((x, -12), (x, 12), 4., '#9fd4ff', .75 * k)
    for y in np.arange(-12, 12.1, 2.4): ln((xm(g) - 5, y), (0, y), 4., '#9fd4ff', .75 * k)
    t = np.linspace(0, 2 * PI, 30)
    def ring_(x, y, r, col, w=.13): q, z = cam.project(np.c_[x + r * np.cos(t), y + r * np.sin(t), np.full(30, .012)]); qi, _ = cam.project(np.c_[x + (r - w) * np.cos(t), y + (r - w) * np.sin(t), np.full(30, .012)]); z.min() > .3 and c.fill([q, qi[::-1]], col, k, evenodd=True)
    for i in range(len(RUN_)): n, x, y, w = runner(i, g); ring_(x, y, .62, '#ffffff' if n in 'cd' else '#ff6a5c')
    ring_(xm(g), 0, .75, YEL, .2); a = sm(FREE - 6, FREE + 3, g) * k
    if g > ARE - 3: ring_(xy(g), YY, .85 + .16 * abs(math.sin(g * .3)), RED, .26)
    if a > 0:                                                                                   # free: behind you
        x0 = xy(g) + .9; Z_ = np.array([(x0, .6), (x0 + 2.5, -2.6), (-3.2, -3.4), (-2.6, 1.0), (-3.4, 4.4), (x0 + .6, 4.0), (x0 - 1.4, 1.9)]); m = Z_.mean(0); u = np.linspace(0, 1, 40); flat(s, c, m + (Z_ - m) * (.25 + .75 * a), '#39e07a', (.42 + .10 * math.sin(g * .35)) * a); p0, p1, p2 = np.array([xm(g) + .9, .1]), np.array([xy(g) - .2, 3.0]), np.array([SH[0], 1.2]); Q = [(1 - v) ** 2 * p0 + 2 * v * (1 - v) * p1 + v * v * p2 for v in np.linspace(0, a, 25)]; [ln(Q[i], Q[i + 1], 13, '#ffffff') for i in range(0, 24, 2)]
        if a > .95: d = np.array(Q[-1]) - Q[-3]; d = d / np.hypot(*d); o = np.array([-d[1], d[0]]); flat(s, c, [Q[-1] + d * .9, Q[-1] - o * .55, Q[-1] + o * .55], '#ffffff')
    s.ground(c); return k


def butterfly(s, g):
    if not AWAY - 10 <= g < GONE + 6: return
    p = fly(g); cam = s.cam; c = Cel(W, H); fl = .25 + .75 * abs(math.sin(g * 1.15)); sc = float(cam.scale(p)); o = px(cam, p)
    for sg in (-1, 1):
        w = lambda L, k: np.array([o + [sg * x * sc * fl * k, -y * sc * k] for x, y in L]); up_, dn = [(0, .02), (.05, .10), (.13, .13), (.15, .07), (.10, .0), (0, -.01)], [(0, 0), (.08, -.01), (.10, -.07), (.06, -.11), (.0, -.05)]
        for L, col in ((up_, '#ff8a1e'), (dn, '#ffb52e')): q = spl(w(L, 1.), True, n=4); m = q.mean(0); c.fill(m + (q - m) * 1.22, INK_); c.fill(q, col); c.fill(m + (q - m) * .45, '#ffe28a')
    c.line(np.array([o + [0, -.06 * sc], o + [0, .07 * sc]]), .022 * sc, INK_, taper=(.3, .3)); s.items.append((float(cam.cam(p)[2]), c.layer()))


def bubble(im, t, x=W / 2, y=330):
    """what you think"""
    if t <= 0: return im
    k = out(min(1., t), 2.); a = np.linspace(0, 2 * PI, 40); B = [(-190, 10, 120), (-90, -60, 140), (60, -70, 150), (185, -5, 125), (90, 60, 130), (-70, 65, 130), (0, 0, 170), (-205, 190, 42), (-262, 258, 24)]; c = Cel(W, H); [c.fill(np.c_[x + (bx + r_ * np.cos(a) * 1.) * k, y + (by + r_ * np.sin(a) * .82) * k], cl) for e, cl in ((13, INK_), (0, '#ffffff')) for bx, by, r in B for r_ in [r + e]]; im = comp.over(im, c.layer()); return word(im, '?', x, y + 6, 250 * k, RED, INK_, 10)


def percent(im, g):
    """64 % of the way"""
    t = g - PCT
    if t < 0 or g > TIR - 6: return im
    k = out(min(1, (t + 1) / 6.), 2.) * (1 - sm(TIR - 11, TIR - 6, g))
    if k < .12: return im
    u = .64 * ease(min(1., t / 16.)); w = 760 * k; x0 = W / 2 - w / 2 - 20; im = word(im, f'{u * 100:.0f} %', W / 2 - 20, 250, 190 * k, YEL, INK_, 12); im = bar(im, x0, 392, w, 58 * k, u, YEL)
    if k < .8 and t > 6: return im
    if g >= WLK - 2: im = pop(im, 'WALKING', x0 + w * .32, 392, 56, g - WLK + 2, '#ffffff', 0)
    if g >= MORE + 3: im = pop(im, 'No. 1 OF ALL OUTFIELD PLAYERS', W / 2 - 20, 482, 50, g - MORE - 3, '#ffffff', 0)
    return im


# ------------------------------------------------------------------ one picture
def picture(f):
    i, g = F_.where(f); p = int(math.floor(g / 2.) * 2); cam, zf, ap = look(f); NIGHT[0] = False; hz = g - NETF; s = Arena(cam, p, .25 + .75 * hit_(g, NETF, 1., .012), .6); k = chart(s, g); cone(s, g); gone = g >= VAN
    s.goal(0, (-2.3, 1.2), .8 * math.sin(min(1, hz / 3.) * PI / 2) * math.exp(-max(0, hz - 3) * .06) if hz > 0 else 0)
    for j in range(len(RUN_)):                                                                     # everybody else
        if g > GONE + 8: break
        if blocked(j, g): continue
        n, x, y, w = runner(j, g); z = float(cam.cam(V(x, y, 1))[2])
        if z < 1.3 or not near(cam, x, y, 1.3) or abs(px(cam, V(x, y, 1))[0] - W / 2) > 900 or (g > AWAY - 8 and x > xy(g) - 2.6 and abs(y - YY) < 2.4): continue
        s.fighter(fig(n), sprint(runner(j, p)[1] * w / 3.1 + j * .37), x, y, 0., E_ if w > 0 else W_, 'determined' if j % 2 else 'straining'); z < 16 and streaks(s, x, y, w, .75, j)
    m = list(messi(p)); m[1] = m[1] if gone else xm(g)
    if gone and g < NETF - 7:                                                                     # only his outline is left
        q = messi(VAN)
        if near(cam, q[1], 0) and 1: keep = s.mask.copy(); s.fighter(fig('messi'), *q); s.mask = keep; dotted(s); dust(s, q[1], 0, (g - VAN) / 24., 46, 3, .6, 1.5)
    elif near(cam, m[1], m[2], .7): s.fighter(fig('messi'), *m, **face_m(p))
    y_ = you(p); g < NETF - 5 and near(cam, y_[1], y_[2], .6) and s.fighter(fig('you'), y_[0], xy(g), *y_[2:], **you_face(p)); butterfly(s, g)
    if g > VAN:
        s.ball(ball(g), g * .5 if g < NETF else 4., front=.3 if abs(g - SHOT) < 3 else 0.)
        if g > GONE: gk(s, h1.GK, g, NETF - 14, ball, .2, -1, short=.25)
    lens(s, zf, ap); F_.pan(s, f); im = s.render()
    if k > 0: im = im * (1 - .10 * k)
    # signs
    if 14 <= g < MARK - 2: o = px(cam, V(xm(g), 0, 1.74)); im = arrow(im, o + [-190, -240], o + [-34, -14], g - 14, 'MESSI', RED, -.20, 124, dy=-56)
    if YEAR <= g < EVER - 2: im = pop(im, '2026', W / 2 + 130, 300, 210, g - YEAR, YEL, -4, fade=EVER - 8 - YEAR)
    t = g - MARK - 8
    if t >= 0 and g < EVER - 2: o = px(cam, V(xy(g), YY, 1.72)); im = arrow(im, o + [-60, -270], o + [0, -26], t, 'YOU', BLUE, -.18, 124, dy=-56)
    im = percent(im, g); t = g - TIR + 2
    if t >= 0 and g < HEADF - 1: o = px(cam, V(xm(g), 0, 1.68)); im = arrow(im, np.array([300., 400.]), o + [-130, 10], t, 'TIRED?', RED, -.16, 126, dy=-58)
    for a, b, txt, xx, d in ((L1, R1 - 1, 'LEFT', 300, -1), (R1, L2 - 1, 'RIGHT', 770, 1), (L2, L2 + 16, 'LEFT', 300, -1)):
        if a <= g < b: im = arrow(im, np.array([xx - d * 60., 430.]), np.array([xx + d * 190., 430.]), g - a, None, RED, 0.); im = pop(im, txt, xx, 300, 140, g - a, YEL, 0)
    t = g - ARE + 2
    if t >= 0 and g < AWAY - 12: o = px(cam, V(xy(g), YY, 1.7)); im = arrow(im, o + [220, -250], o + [26, -24], t, 'YOU', RED, .18, 120, dy=-56)
    t = g - FREE + 1
    if t >= 0 and g < AWAY - 12: o = px(cam, V(-6.5, 2.2, 0)); im = arrow(im, np.array([330., 330.]), o, t, 'FREE', '#39e07a', -.18, 138, dy=-60)
    if ONE - 3 <= g < GONE - 4: im = stopwatch(im, g - ONE + 3, GONE - ONE - 3, 800, 380, 120)
    t = g - GONE
    if 0 <= t < 10: o = px(cam, V(xm(VAN), 0, 1.74)); im = arrow(im, np.array([330., 360.]), np.array([max(150., o[0]), max(520., o[1] - 30)]), t + 2, 'GONE', RED, -.16, 150, dy=-62)
    if 0 <= hz < 9: o = px(cam, ball(NETF)); im = burst(im, o[0], o[1], 240, 90, '#fff6da', 3, 12, .9 * (1 - hz / 9.))
    if hz >= 1 and g < SCO + 6: im = pop(im, 'GOAL!', W / 2, 330, 230, hz - 1, YEL, -5, fade=SCO - NETF)
    t = g - EIGHT
    if t >= 0 and g < AGE - 2:
        im = pop(im, '8 GOALS', W / 2, 280, 200, t, YEL, -3)
        for j in range(8): a = t - 2 - j * 2; im = icon(im, W / 2 - 385 + j * 110, 440, 42 * out(min(1, max(0, a) / 4.), 2.)) if a > 0 else im
    if g >= AGE: im = pop(im, '39', W / 2, 290, 290, g - AGE, YEL, -3); im = pop(im, 'YEARS OLD', W / 2, 450, 92, g - AGE - 3, '#ffffff', -3) if g > AGE + 2 else im
    if g < 14: im = bubble(im, min((g - Z(THINK) + 6) / 7., (14 - g) / 9.))
    im = shot_move(im, f, .6 + hit_(g, NETF, 15) + hit_(g, VAN, 6) + hit_(g, PCT, 4), 1.03, seed=4); return F_.smear(captions(im, f), f, cam)


def icon(im, x, y, r):
    """a little football"""
    c = Cel(W, H); a = np.linspace(0, 2 * PI, 30); d = lambda o, q, n=30, ph=0., cl=INK_: c.fill(np.c_[o[0] + q * np.cos(np.linspace(0, 2 * PI, n + 1)[:-1] + ph), o[1] + q * np.sin(np.linspace(0, 2 * PI, n + 1)[:-1] + ph)], cl); d((x, y), r + 6); d((x, y), r, cl='#ffffff'); d((x, y), r * .40, 5, -PI / 2); [d((x + r * .80 * math.cos(-PI / 2 + i * .4 * PI), y + r * .80 * math.sin(-PI / 2 + i * .4 * PI)), r * .20, 5, PI / 2) for i in range(5)]; return comp.over(im, c.layer())


def face_m(g):
    if g < TIR - 8: return dict(mood='calm')
    if g < HEADF - 2: return dict(mood='bored', look=(0, 0))
    if g < VAN + 2: return dict(mood='focused' if 'focused' in fc_ else 'firm', look=(0, .1))
    return dict(mood='firm') if g < TURN + 6 else dict(mood='smile' if g > AGE - 4 else 'calm')


from duel.faces import EMOTIONS as fc_
if __name__ == '__main__':
    from duel import messi1 as me
    me.F_.run(me.picture, [(k, getattr(me, k)) for k in 'MARK YEAR EVER PCT WLK MORE TIR HEADF L1 R1 L2 MAP ARE FREE AWAY ONE VAN GONE SHOT NETF EIGHT AGE SO UP GETUP FIND THINK N'.split()])
