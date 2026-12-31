"""HAALAND, "you won't survive": a looping upright Short in two long takes.  The voice decides the timing (its word times lie in out/haaland2/voice.json).
  python -m duel.haaland2 words | look [FROM TO STEP] | big SEC SEC ... | still SEC | render          -> out/haaland2
Take 1: a normal person on the pitch, Haaland's sprint, the speed dial, the car.  Take 2: Kimmich's foul of 7 November 2020: card, knee, operation.  The last half second is the run-up to the first picture, so the film closes on itself."""
import sys, os
if 'tall' not in sys.argv: sys.argv.append('tall')
import json
from duel.haaland1 import *
from duel import haaland1 as h1
from duel.kimmich import *
from duel.clubkits import dressed
from duel.ace import _text
from duel.goal import READY
from duel.moves import B0
from jj.fig_pose import P, mirror, seq, Skel, sprint, idle, mix_pose
from duel.haaland1 import lens, pan, sm, captions, Pchip, STRIDE
st = h1.st; pp = st.pp; ar.PL = 122.; RED = '#ff2b38'; DIR = 'out/haaland2'; E_ = h1.E_; W_ = h1.W_; PI = math.pi

# ------------------------------------------------------------------ the words: (second, second, text, key word)
SCRIPT = [(0., "You won't *survive if you *run *into *Haaland."), (2.75, "You see, Haaland runs about *36 *kilometers an *hour."), (6.2, "That's over *22 *miles an *hour."), (8.6, "If you're in his *way, you would get *flattened."), (11.2, "Think of it as a *car, going *straight at *you."), (14.6, "*Kimmich from *Bayern tried to stop Haaland once."), (17.4, "He got a *yellow *card, a *knee *injury, and *surgery."), (21.0, "So,")]
def _words():
    p = f'{DIR}/voice.json'
    if os.path.exists(p): d = json.load(open(p)); return [tuple(w) for w in d['words']], d['end']
    o = []
    for (t, s), nx in zip(SCRIPT, [q[0] for q in SCRIPT[1:]] + [21.4]):
        ws = s.split(); L = np.array([len(w.strip('*.,')) + 2.5 + 3 * (w[-1] in '.,') for w in ws]); c = np.r_[0, np.cumsum(L)] / L.sum() * (nx - t - .15); o += [(t + a, t + b, w.lstrip('*'), w[0] == '*') for w, a, b in zip(ws, c[:-1], c[1:])]
    return o, 21.45


WORDS, END = _words(); N = int(round(END * 24)); LP = 13                                       # LP pictures of run-up at the end
def said(w, k=0): return [a for a, _b, q, _c in WORDS if q.strip('.,').lower() == w][k]
h1.WORDS, h1.END = WORDS, END + 1; h1.CHUNKS = h1._chunks(); sm = h1.sm; S_ = lambda t: t * 24.
R_ = lambda t: int(round(t * 24)); hit_ = lambda f, t0, k, d=.25: k * math.exp(-(f - t0) * d) if f >= t0 else 0.

# ------------------------------------------------------------------ who is where.  Take 1 runs along +x
NAME_ = R_(said('haaland')); GO = R_(said('runs')) - 4; WAY = R_(said("you're")) - 3; FLAT_ = R_(said('flattened')); CAR = R_(said('car')) + 1; HIT = R_([b for _a, b, q, _c in WORDS if q == 'you.'][-1]) + 1; CUT = min(HIT + 15, R_(said('kimmich')) - 1); RUN = .42
TRIP = R_(said('once')) - 1; YC = R_(said('yellow')); KN = R_(said('knee')); OP = R_(said('surgery')); SO = N - LP
_f = np.arange(-40, N + 40); _v = RUN * np.array([sm(GO, GO + 18, q) * (1 - .52 * sm(WAY, WAY + 10, q) * (1 - sm(HIT - 14, HIT - 6, q))) for q in _f]); _x = np.cumsum(_v); X0 = -110.; _x = _x + X0
def hx(f): return float(np.interp(f, _f, _x))
XP0, XP1 = X0 + 10.5, hx(HIT) + 1.05; SWAP = GO + 40                                              # where the person stands; moved while nobody looks
xp = lambda f: XP0 if f < SWAP else XP1
FIG = {}
def fig(n):
    if n not in FIG: FIG[n] = dict(person=person, city=lambda: dressed('haaland', 'city'), bvb=lambda: dressed('haaland', 'bvb'), kim=lambda: dressed('kimmich', 'bayern'), kimb=lambda: dressed('kimmich', 'bayern', bandage=1), ref=lambda: rn.Fig('crowd', spec=dict(kit=1, cloth='dblk', shorts='dblk', sock='dblk', trim='kitwhite', skin='skinl', boot='dblk', haircol=['#5a5664', '#25232b', '#131218', '#060609']), body=dict(H=1.80, heads=7.4, sw=.100), seed=4))[n]()
    return FIG[n]


CALM = P(POSES['pockets']); STEADY = P(POSES['contra'], pel=(0, 0, 0), cst=(-5, 0, 0), hL=(.26, .06, -.95), hR=(.26, .06, -.95), gL='fist', gR='fist', fL=(.150, .01, .043), fR=(.150, -.01, .043))
STUCK = P(POSES['contra'], root=(0, -.02, -.05), pel=(-4, 0, 0), wst=(4, 0, 0), cst=(8, 0, 0), nck=(4, 0, 0), hed=(4, 0, 0), hL=(.30, .62, .22), hR=(.30, .62, .22), eL=(1, -.2, -.7), eR=(1, -.2, -.7), gL='splay', gR='splay', fL=(.13, .02, .043), fR=(.13, -.06, .043), kL=(-.2, 1, 0), kR=(-.2, 1, 0))
stride = lambda x: mirror(sprint(x / STRIDE + .1))
def him(f):
    if f < GO + 7: return seq(f, [(NAME_ - 2, idle(STEADY, f), 'io'), (GO - 2, P(READY, root=(0, 0, -.12), pel=(30, 0, 0), gL='fist', gR='fist'), 'in'), (GO + 7, stride(hx(GO + 7) - X0), 'hold')]), hx(f), 0., 0., E_
    return stride(hx(f) - X0), hx(f), 0., 0., E_


def you(f):
    """the normal person"""
    if f < SWAP:                                                                               # hands in the pockets; looks round; turns
        a = sm(NAME_ - 3, NAME_ + 4, f); b = sm(NAME_ + 10, NAME_ + 20, f); p = P(idle(CALM, f), hed=(0, 0, 66 * a * (1 - b)), nck=(0, 0, 26 * a * (1 - b)), cst=(0, 0, 12 * a * (1 - b))); return mix_pose(p, STUCK, b), xp(f), 0., .05 * math.sin(PI * sm(NAME_ + 9, NAME_ + 14, f)), E_ + PI * b
    if f < HIT:
        sh = .006 * math.sin(f * 2.4) * sm(WAY - 6, WAY + 8, f); u = sm(CAR + 9, CAR + 17, f); return P(STUCK, root=(sh, -.02, -.05 + sh * .6), hed=(4 - 6 * u, 0, -60 * u), nck=(4 - 4 * u, 0, -28 * u), cst=(8 - 6 * u, 0, -26 * u), wst=(4 - 4 * u, 0, -20 * u), pel=(-4 + 4 * u, 0, -14 * u)), xp(f), 0., 0., W_
    g = f - HIT; return P(POSES['thrown'], pel=(-60 - 21 * g, 0, 10 * math.sin(g * .5)), hL=(.62, .30, .72), hR=(.70, .10, .62), fL=(.30, .10, .12), fR=(.26, -.22, .20)), xp(f) + .10 + .15 * g, .05 * g * .5, .30 + .40 * g - .008 * g * g, W_


# ---- take 2: he runs along +x again, Kimmich comes from behind on the near side
XK = -46.; KP = np.array([XK + .55, -.62]); KH = -2.62
_v2 = RUN * np.array([(1 - .74 * sm(TRIP - 9, TRIP - 3, q) * (1 - sm(TRIP, TRIP + 9, q))) * (1 if q < TRIP else math.exp(-max(0, q - TRIP - 6) * .13)) for q in _f]); _x2 = np.cumsum(_v2); _x2 = _x2 - np.interp(TRIP, _f, _x2) + XK
def hx2(f): return float(np.interp(f, _f, _x2))
FALLH = [(0, None, 'in'), (6, P(LAUNCH_ := POSES['stagger'], pel=(40, 0, 0), cst=(18, 0, 0), hL=(.40, .70, .10), hR=(.40, .70, .10), fR=(.10, -.44, .20), fL=(.10, -.20, .12)), 'io'), (14, P(FLAT, hL=(.40, .84, .10), hR=(.40, .84, .10)), 'io'), (21, BELLY, 'hold')]
def him2(f):
    if f < TRIP: return stride(hx2(f) - XK), hx2(f), 0., 0., E_
    g = f - TRIP; k = [(a, p or stride(0.), e) for a, p, e in FALLH]; return seq(min(g, 21), k), hx2(f), .10 * sm(0, 20, g), .16 * math.sin(PI * min(1., g / 19.)) * (g < 19), E_


def ball2(f): d = f - TRIP; q = hx2(min(f, TRIP)) + .95 + .22 * math.sin(f * .55) + max(0, d) * .19 * math.exp(-max(0, d) * .02); return V(q, .06 + .02 * max(0, d), .125)


_SIT = P(B0, lead='root', root=(0, 0, -.425), pel=(-14, 0, 0), wst=(14, 0, 0), cst=(20, 0, 4), nck=(10, 0, 0), hed=(6, 0, 0), fL=(.13, .66, .045), fR=(.055, .335, .045), kL=(.25, 1, .35), kR=(.12, 1, 1.), tL=(-32, -8, 0), tR=(0, 0, 0), gL='open', gR='open') if 0 else None
def _hurt():
    """sits on the grass and holds the right knee with both hands"""
    b = fig('kim').body; p = P(root=(0, 0, -.425), pel=(-12, 0, 0), wst=(14, 0, 0), cst=(20, 0, 2), nck=(8, 0, 0), hed=(6, 0, 0), fL=(.13, .62, .045), fR=(.060, .330, .045), kL=(.3, 1, .4), kR=(.10, .6, 1.), tL=(-30, -10, 0), tR=(0, 0, 0), gL='claw', gR='claw', eL=(1, -.3, -.3), eR=(1, -.3, -.3)); p['lead'] = 'root'
    for _ in range(6):
        k = Skel(b, p, 0, 0, 0, 0.); q = {}
        for s, off in (('L', V(-.075, .035, .015)), ('R', V(.085, .025, -.005))): L = np.linalg.norm(k.el[s] - k.sh[s]) + np.linalg.norm(k.wr[s] - k.el[s]); d = (k.kn['R'] + off + V(0, -.02, .05) - k.sh[s]) / L; q['h' + s] = (-d[0] if s == 'L' else d[0], d[1], d[2])
        p = P(p, **q)
    return p


REST = lambda b: P(HURT, hL=(.34, -.42, -.80), hR=(.30, -.46, -.80), eL=(1, -.6, 0), eR=(1, -.6, 0), gL='flat', gR='flat', pel=(-20, 0, 0), cst=(16 + 2 * b, 0, 2))
HURT = _hurt(); SL_ = P(POSES['slide'])
def kim(f):
    g = f - TRIP; x = hx2(f)
    if g < -9: gap = np.interp(g, [-60, -12], [2.0, 1.08]); return stride(x * 1.0 + 1.1), x - gap, -.62 - .10 * sm(-30, -10, g), 0., E_
    xs = hx2(TRIP - 9) - 1.08 + .02; u = out(min(1., (g + 9) / 20.), 1.7); xx = xs + (KP[0] - xs) * u; a = min(1., (g + 9) / 6.); p = mix_pose(stride(hx2(TRIP - 9) + 1.1), SL_, a)
    if g < 6: return p, xx, -.72 + .10 * u, 0., E_
    v = sm(6, 19, g); b = math.sin(f * .30); q = P(HURT, cst=(20 + 2.0 * b, 0, 2), hed=(8 + 2 * b, 0, 5 * math.sin(f * .11))); q = mix_pose(q, REST(b), sm(OP - 5, OP + 3, f)); return mix_pose(SL_, q, v), xx, -.72 + .10 * u + (KP[1] + .62) * v, 0., E_ + (KH - E_) * v


REFP = np.array([XK - .55, .55]); CARD_ON = YC - 6
def ref(f):
    u = sm(TRIP + 12, CARD_ON, f); a = out(min(1, max(0, (f - CARD_ON) / 5.)), 2.) * (1 - sm(KN + 3, KN + 10, f)); d = KP - REFP; h = math.atan2(-d[0], d[1]); x, y = REFP - (1 - u) * np.array([1.9, -1.1]); w = seq((f * .11) % 4, [(0, POSES['walk_contact'], 'io'), (1, POSES['walk_pass'], 'io'), (2, mirror(POSES['walk_contact']), 'io'), (3, mirror(POSES['walk_pass']), 'io'), (4, POSES['walk_contact'], 'hold')])
    s = P(POSES['contra'], pel=(2, 0, 0), cst=(-2, 0, 0), hed=(10, 0, 0), nck=(8, 0, 0)); p = mix_pose(w, s, sm(CARD_ON - 8, CARD_ON - 2, f)); return P(p, hR=tuple(np.array(p.get('hR', (.2, .1, -.9))) * (1 - a) + np.array((.10, .16, .96)) * a), eR=(1, .2, -.2), gR='fist'), x, y, 0., h


KNEE = lambda f: Skel(fig('kim').body, *kim(f)).kn['R']

# ------------------------------------------------------------------ the camera.   P person, H him, K where Kimmich sits
#        second            anchor target           compass height dist lens  tilt focus aperture
K1 = [(-.6, 'P', (-.10, .24, 1.34), 16, -1, 2.75, 1720, .00, 'P', .010),
      (0., 'P', (-.10, .23, 1.34), 15, -1, 2.70, 1720, .00, 'P', .010),                          # the person, and far behind them somebody
      (NAME_ / 24. - .20, 'P', (-.10, .24, 1.38), 12, 0, 2.60, 1800, .00, 'P', .010),
      (NAME_ / 24. + .24, 'P', (-.60, .33, 1.36), 5.4, 0, 2.85, 2950, .02, 'H', .026),          # snaps past the shoulder: focus on him
      (GO / 24. - .10, 'P', (-.60, .34, 1.30), 5.2, 0, 2.75, 3350, .02, 'H', .026),
      (GO / 24. + .55, 'H', (.10, .00, 1.12), -20, -4, 6.2, 2000, .00, 'H', .008),               # flies down the pitch to him
      (GO / 24. + 1.5, 'H', (.10, .00, 1.10), -58, -5, 4.3, 1640, .05, 'H', .008),               # low beside him
      (said('36') + .1, 'H', (.15, .00, 1.14), -78, -4, 4.0, 1600, .04, 'H', .008),
      (said('hour') + .1, 'H', (.10, .00, 1.20), -40, -2, 3.9, 1640, .00, 'H', .008),
      (said('22') + .2, 'H', (.05, .00, 1.24), -16, -1, 4.5, 1900, .00, 'H', .010),              # looks back at his face
      (WAY / 24. - .40, 'H', (.05, .00, 1.24), -10, 0, 5.4, 1900, .00, 'H', .010),
      (WAY / 24. + .30, 'P', (-.55, -.34, 1.36), -13, 3, 3.2, 1640, .00, 'H', .010),              # and back until your shoulder comes into the picture
      (FLAT_ / 24. - .12, 'P', (-.70, -.36, 1.22), -11, 9, 3.5, 1600, .00, 'P', .008),
      (FLAT_ / 24. + .20, 'P', (-.95, -.48, .74), -9, 23, 4.3, 1560, .00, 'P', .004),            # down to the grass in front of you
      (CAR / 24. - .50, 'P', (-.95, -.46, .78), -8, 21, 4.2, 1600, .00, 'P', .004),
      (CAR / 24. + .02, 'P', (-1.0, .52, 1.06), 11, 0, 3.3, 2300, -.03, 'H', .010),                # low again: the car
      (CAR / 24. + .45, 'P', (-1.0, .54, 1.00), 12, -2, 3.2, 2350, -.04, 'H', .010),
      (CAR / 24. + .80, 'P', (-.20, .42, 1.24), 16, -3, 2.85, 1720, .00, 'P', .0022),              # you look round at us
      (HIT / 24. - .02, 'P', (-.20, .38, 1.20), 17, -5, 2.75, 1720, .00, 'P', .0022),
      (HIT / 24. + .20, 'P', (.20, .00, 2.7), 22, -14, 3.2, 1300, .06, 'P', .004),              # up after you
      (CUT / 24., 'P', (1.2, .00, 6.2), 18, -46, 3.6, 1250, .10, 'P', .004), (CUT / 24. + .3, 'P', (1.2, .00, 7.0), 18, -52, 3.6, 1250, .10, 'P', .004)]
K2 = [(CUT / 24. - .1, 'H', (.10, -.30, 6.6), -38, -44, 4.6, 1400, .06, 'H', .004), (CUT / 24., 'H', (.10, -.30, 5.6), -38, -36, 4.7, 1400, .06, 'H', .004),
      (CUT / 24. + .34, 'H', (-.90, -.30, 1.06), -40, 0, 5.8, 1560, .00, 'H', .006),              # down out of the sky: a chase
      (said('tried') + .1, 'H', (-.62, -.32, 1.02), -54, -2, 5.0, 1640, .00, 'H', .008),
      (TRIP / 24. - .30, 'H', (-.52, -.34, .82), -68, -3, 4.6, 1720, .04, 'H', .008),
      (TRIP / 24. + .06, 'K', (-.45, .20, .52), -74, -1, 3.7, 2150, .05, 'K', .008),                # the leg
      (TRIP / 24. + .62, 'K', (.10, .20, .70), -78, 2, 4.1, 1750, .02, 'K', .006),
      (YC / 24. - .10, 'K', (-.25, .30, 1.14), -64, -3, 4.3, 1560, .00, 'K', .006),                # the referee
      (YC / 24. + .55, 'K', (-.28, .30, 1.22), -62, -5, 4.0, 1640, .00, 'K', .006),
      (KN / 24. - .12, 'K', (-.10, .10, .90), -60, 0, 3.4, 1800, .00, 'K', .008),
      (KN / 24. + .16, 'K', (.12, -.18, .44), -56, 6, 2.5, 3000, .00, 'N', .016),                 # the knee
      (OP / 24. - .12, 'K', (.12, -.18, .46), -54, 6, 2.35, 3150, .00, 'N', .016),
      (OP / 24. + .22, 'K', (.06, -.06, .66), -58, 3, 2.7, 2150, .00, 'K', .010),
      (SO / 24., 'K', (.06, -.06, .70), -59, 2, 2.6, 2200, .00, 'K', .010), (SO / 24. + .3, 'K', (.06, -.06, .70), -59, 2, 2.6, 2200, .00, 'K', .010)]
def _track(K):
    K = list(K)
    for i in range(1, len(K)):
        if K[i][0] < K[i - 1][0] + .06: print(f'camera: move {i} at {K[i][0]:.2f} s pushed to {K[i - 1][0] + .06:.2f}'); K[i] = (K[i - 1][0] + .06, *K[i][1:])
    return np.array([k[0] * 24. for k in K]), Pchip(np.array([k[0] * 24. for k in K]), np.array([[k[1] == 'P', k[1] == 'H', k[1] == 'K', *k[2], k[3], k[4], math.log(k[5]), math.log(k[6]), k[7], k[9]] for k in K], float)), K
T1, T2 = _track(K1), _track(K2)
def where(f):
    """which take, and its own clock"""
    return (1, f) if f < CUT else (2, f) if f < SO else (1, f - N)


def look(f):
    k, g = where(f); ks, c, K = T1 if k == 1 else T2; g = float(np.clip(g, ks[0], ks[-1])); a, b, d_, x, y, z, az, el, d, fo, roll, ap = c(g); hp = V(hx(g), 0, 0) if k == 1 else V(hx2(g), 0, 0); j = lambda s, q: q * (math.sin(g * .071 + s) + .6 * math.sin(g * .163 + 2 * s))
    if k == 1 and g > HIT: hp = V(hx(HIT), 0, 0)
    tg = a * V(xp(g), 0, 0) + b * hp + d_ * V(KP[0], KP[1], 0) + [x, y, z]; az, el = math.radians(az + j(1, .25)), math.radians(el + j(2, .18)); D = math.exp(d); eye = tg + D * np.array([math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), math.sin(el)]); eye[2] = max(.10, eye[2])
    e_ = f - SO; yaw = -math.radians(42) * max(0., (e_ + 5) / 5.) ** 2 if -5 < e_ < 0 else math.radians(42) * max(0., 1 - e_ / 6.) ** 2 if 0 <= e_ < 6 else 0.          # the whip that hides the end of the film
    if yaw: v = tg - eye; cy, sy = math.cos(yaw), math.sin(yaw); tg = eye + [v[0] * cy - v[1] * sy, v[0] * sy + v[1] * cy, v[2]]
    cam = Camera3D(eye, tg, math.exp(fo), roll=roll); i = int(np.clip(np.searchsorted(ks, g, 'right') - 1, 0, len(K) - 2)); e = sm(ks[i], ks[i + 1], g)
    def dist(q):
        p = dict(P=lambda: V(xp(g), 0, 1.4), H=lambda: hp + [0, 0, 1.3], K=lambda: V(KP[0], KP[1], .7), N=lambda: KNEE(g))[q](); return max(.5, float(cam.cam(p)[2]))
    return cam, 1 / ((1 - e) / dist(K[i][8]) + e / dist(K[i + 1][8])), ap


# ------------------------------------------------------------------ the car he turns into
def _car():
    sky, dk, wh, gl = '#7cc0ea', '#1c2c5b', '#fff8ee', '#cdeeff'; M = []; q4 = lambda a, b, c, d, col, bk=None: M.append((np.array([a, b, c, d], float), col, bk or col))
    S = [(-2.10, .74, .44, .84), (-1.85, .86, .30, .96), (-1.0, .92, .27, .97), (.0, .92, .27, .95), (.95, .92, .27, .92), (1.70, .88, .28, .82), (2.05, .80, .34, .70)]
    for (y0, w0, a0, b0), (y1, w1, a1, b1) in zip(S, S[1:]):
        for s in (-1, 1): m0, m1 = a0 + .30, a1 + .30; q4((s * w0, y0, a0), (s * w1, y1, a1), (s * w1 * 1.02, y1, min(m1, b1 - .06)), (s * w0 * 1.02, y0, min(m0, b0 - .06)), dk); q4((s * w0 * 1.02, y0, min(m0, b0 - .06)), (s * w1 * 1.02, y1, min(m1, b1 - .06)), (s * w1 * .93, y1, b1), (s * w0 * .93, y0, b0), sky)
        for s in (-1, 1): q4((0, y0, b0 + .03), (0, y1, b1 + .03), (s * w1 * .93, y1, b1), (s * w0 * .93, y0, b0), sky)
    for y, w, a, b, col in ((S[0][0], *S[0][1:], sky), (S[-1][0], *S[-1][1:], sky)): q4((-w, y, a), (w, y, a), (w * .93, y, b), (-w * .93, y, b), col)
    B, T = [(-.80, -1.45), (.80, -1.45), (.80, .80), (-.80, .80)], [(-.62, -1.05), (.62, -1.05), (.60, .22), (-.60, .22)]; zb, zt = .95, 1.48
    for i in range(4): a, b = i, (i + 1) % 4; q4((*B[a], zb), (*B[b], zb), (*T[b], zt), (*T[a], zt), sky); P0 = [np.array((*B[a], zb)), np.array((*B[b], zb)), np.array((*T[b], zt)), np.array((*T[a], zt))]; m = sum(P0) / 4; n = m - [0, -.3, 1.2]; n[2] = .1; n = n / np.linalg.norm(n) * .012; M.append((np.array([m + (p - m) * .84 + n for p in P0]), gl, gl))
    q4(*[(*t, zt) for t in T], sky)
    H_ = '#ecd08a'; hd = '#c3a45e'; R = [(y, r * .60, z) for y, r, z in ((.36, .86, 1.44), (.26, 1.02, 1.56), (-.15, 1.08, 1.70), (-.50, 1.06, 1.72), (-.85, .88, 1.64), (-1.05, .45, 1.54))]          # the hair on the roof: combed back, a bun on top, a tail behind
    for (y0, w0, z0), (y1, w1, z1) in zip(R, R[1:]):
        for i, (u, v) in enumerate(((-1, -.72), (-.72, -.44), (-.44, -.15), (-.15, .15), (.15, .44), (.44, .72), (.72, 1))): g = lambda u, w, z: (u * w, z - .24 * abs(u) ** 2.2); q4((g(u, w0, z0)[0], y0, g(u, w0, z0)[1]), (g(v, w0, z0)[0], y0, g(v, w0, z0)[1]), (g(v, w1, z1)[0], y1, g(v, w1, z1)[1]), (g(u, w1, z1)[0], y1, g(u, w1, z1)[1]), (H_, '#f8e6ae')[i % 2])
    for j in range(5):                                                                         # the bun
        for i in range(10):
            c = lambda i, j: (math.cos(i / 10. * 2 * PI) * math.sin(j / 5. * PI) * .24, -.62 + math.sin(i / 10. * 2 * PI) * math.sin(j / 5. * PI) * .24, 1.92 + math.cos(j / 5. * PI) * .20); q4(c(i, j), c(i + 1, j), c(i + 1, j + 1), c(i, j + 1), (H_, '#f8e6ae', hd)[(i + j) % 3] if j < 4 else hd)
    q4((-.17, -.45, 1.70), (.17, -.45, 1.70), (.17, -.45, 1.79), (-.17, -.45, 1.79), dk)
    q4((-.16, -1.02, 1.42), (.16, -1.02, 1.42), (.16, -1.02, 1.66), (-.16, -1.02, 1.66), dk)
    for s in (-1, 1): q4((0, -1.04, 1.66), (s * .19, -1.12, 1.56), (s * .15, -1.52, 1.40), (0, -1.62, 1.46), H_); q4((0, -1.04, 1.42), (s * .19, -1.12, 1.56), (s * .15, -1.52, 1.40), (0, -1.70, 1.30), hd)
    for x in (-.80, .80):
        for y in (-1.30, 1.28):
            A = np.linspace(0, 2 * PI, 13)[:-1]; c = np.c_[np.cos(A) * .34 + y, np.sin(A) * .34 + .34]; sg = 1 if x > 0 else -1
            for i in range(12): p, r = c[i], c[(i + 1) % 12]; q4((x - .13, *p), (x + .13, *p), (x + .13, *r), (x - .13, *r), '#23232e')
            M.append((np.c_[np.full(12, x + sg * .14), c], '#23232e', '#23232e')); M.append((np.c_[np.full(12, x + sg * .155), np.cos(A) * .19 + y, np.sin(A) * .19 + .34], '#e9e6f0', '#e9e6f0'))
    return M


CARM = _car()
def _face():
    """lights, teeth, plate: laid on the front"""
    y = 2.075; F = []; at = lambda L, c: F.append((np.array([(x, y, z) for x, z in L], float), c, c))
    for s in (-1, 1): at([(s * .77, .76), (s * .29, .60), (s * .31, .46), (s * .74, .47)], INK_); at([(s * .735, .715), (s * .33, .585), (s * .345, .49), (s * .71, .50)], '#fff6c4'); at([(s * .54, .62), (s * .43, .585), (s * .43, .50), (s * .54, .505)], INK_); at([(s * .80, .86), (s * .24, .665), (s * .25, .60), (s * .80, .765)], '#b98f4c')          # angry eyes under blond brows
    at([(-.27, .58), (.27, .58), (.34, .47), (.24, .44), (-.24, .44), (-.34, .47)], INK_)
    for i in range(6): x = -.25 + i * .1; at([(x - .042, .575), (x + .042, .575), (x, .50)], '#ffffff')
    at([(-.36, .42), (.36, .42), (.36, .27), (-.36, .27)], INK_); at([(-.34, .405), (.34, .405), (.34, .285), (-.34, .285)], '#ffffff'); return F


CARF = _face()
def car(s, x, f):
    cam = s.cam; bob = .025 * math.sin(f * 1.9); o = V(x - 2.1, 0, bob); M = pp.move(CARM, pp.rz(E_), o); c = Cel(W, H); z = float(cam.cam(V(x - .6, 0, .7))[2])
    if z < .8: return
    lw = float(np.clip(cam.scale(V(x, 0, .7)) * .012, 1., 7)); kw = dict(sun=(-.2, .75, .62), lw=lw, lit=(1., .98, .94), shade=(.72, .64, .78)); pp.paint(c, M, cam, **kw)
    if cam.eye[0] > x + .05:
        [c.fill(cam.project(q)[0], col) for q, col, _b in pp.move(CARF, pp.rz(E_), o)]; w = lambda L: [cam.project(pp.move([(np.c_[q[:, 0], np.full(len(q), 2.085), q[:, 1]], 0, 0)], pp.rz(E_), o)[0][0])[0] for q in L]
        c.fill(w([q * [-.0024, -.0024] + [0, .345] for q in _text('HAALAND 9', -118, 118, -17, 17)]), INK_, evenodd=True)
        c.fill([cam.project(pp.move([(np.c_[-q[:, 0] * .0030, 1.42 + q[:, 1] * .0050, .90 - .16 * np.clip((q[:, 1] * .005 + .47) / .9, 0, 1) + .035], 0, 0)], pp.rz(E_), o)[0][0])[0] for q in [q * [1, 1] for q in _text('9', -60, 60, -70, 70)]], '#1c2c5b', evenodd=True)
    s.items.append((z, c.layer())); [s.seg(V(x - 2.0, y, .5), V(x, y, .5), .5) for y in (-.6, 0, .6)]


# ------------------------------------------------------------------ pointers and signs
def arrow(im, a, b, t, txt=None, col=RED, bend=.22, size=96, w=15, dy=0):
    """a drawn pointer: grows from its label to the thing it means"""
    if t < 0: return im
    a, b = np.array(a, float), np.asarray(b, float)
    if txt: w_ = h1._mt.ImageFont.truetype(h1._mt.BI, int(size)).getlength(txt) / 2 + 34; a[0] = float(np.clip(a[0], w_, W - w_ - 20)); a[1] = max(a[1], 150 + size * .5 - dy)
    d = b - a; L = np.hypot(*d) + 1e-6; n = np.array([-d[1], d[0]]) / L; g = out(min(1., (t + 1) / 6.), 2.4); wob = 5 * math.sin(t * .34) * (t > 6); u = np.linspace(0, g, 22)[:, None]; m = (a + b) / 2 + n * L * bend; Q = a * (1 - u) ** 2 + 2 * m * u * (1 - u) + b * u ** 2; Q = Q - d / L * wob; e = Q[-1] - Q[-3]; e = e / (np.hypot(*e) + 1e-6); o = np.array([-e[1], e[0]]); T = Q[-1]; Q = Q[:-2]; hd = lambda k: np.array([T + e * 10 * k, T - e * (54 + 6 * k) + o * (38 + 7 * k), T - e * (54 + 6 * k) - o * (38 + 7 * k)])
    c = Cel(W, H)
    for k, cl, ww in ((2.6, INK_, w + 26), (1.6, '#ffffff', w + 14), (0., col, w)): c.line(Q, ww, cl, taper=(0, 0), press=0); c.fill(hd(k * 1.6), cl)
    im = comp.over(im, c.layer()); return pop(im, txt, a[0], a[1] + dy, size, t, '#ffffff', 0) if txt else im


def ring(im, p, r, t, col=RED):
    """a circle drawn round something, then breathing"""
    if t < 0: return im
    g = min(1., (t + 1) / 6.); r = r * (1 + .05 * math.sin(t * .5)); a = np.linspace(-2.2, -2.2 + 2 * PI * g * 1.04, 46); Q = np.c_[p[0] + r * np.cos(a), p[1] + r * .94 * np.sin(a)]; c = Cel(W, H); [c.line(Q, ww, cl, taper=(0, 0), press=0) for ww, cl in ((38, INK_), (27, '#ffffff'), (14, col))]; return comp.over(im, c.layer())


def dial(im, f, t0, t1, t2, t3, x=W / 2, y=322, R=168):
    """a speedometer: the needle climbs to 36 km/h, then the dial turns over and says 22 mph"""
    if not t0 <= f < t3: return im
    flip_ = sm(t2 - 5, t2 + 3, f); mph = f >= t2 - 1; sx = abs(math.cos(PI * flip_)) * .98 + .02; k = out(min(1, (f - t0 + 1) / 6.), 2.) * (1 - .9 * sm(t3 - 5, t3, f)); top, val = (30., 22.4) if mph else (45., 36.); v = val * (ease(min(1, max(0, (f - t0 - 3) / max(1., t1 - t0 - 3)))) if not mph else 1.); no = f'{v:.0f}'; v += .25 * math.sin(f * 1.7) * (f > t1)          # the needle trembles, the number does not
    c = Cel(W, H); A = lambda q: PI * 1.22 - q / top * PI * 1.44; pt = lambda a, r: np.stack([x + np.cos(a) * r * sx * k, y - np.sin(a) * r * k], -1); full = np.linspace(0, 2 * PI, 60); c.fill(pt(full, R + 16), INK_); c.fill(pt(full, R + 8), '#ffffff'); c.fill(pt(full, R - 4), '#1d2446')
    for a, b, col in ((0, .45, '#46d07a'), (.45, .70, '#ffd60a'), (.70, 1., RED)): q = np.linspace(A(a * top), A(b * top), 24); c.fill(np.vstack([pt(q, R - 14), pt(q[::-1], R - 38)]), col)
    for i in range(int(top // 5) + 1): c.line(pt(np.full(2, A(i * 5)), np.array([R - 44, R - (66 if i % 2 == 0 else 56)])), 5, '#ffffff', taper=(0, 0))
    a = A(v); tip = pt(np.array([a]), R - 34)[0]; bs = pt(np.array([a + PI / 2, a - PI / 2]), 11); c.fill(np.array([tip, bs[0], bs[1]]), RED); c.fill(pt(full, 17), '#ffffff'); im = comp.over(im, c.layer())
    if sx > .25: im = word(im, no, x, y + 80 * k, 112 * k, '#ffffff', INK_, 9, k=1.); im = word(im, 'MPH' if mph else 'KM/H', x, y + 188 * k, 74 * k, YEL, INK_, 9)
    return im


def path_(s, f):
    """the warning on the grass: red chevrons that run from him to your feet, then a chalk figure where you will lie"""
    a = sm(WAY + 6, WAY + 14, f) * (1 - sm(HIT - 3, HIT, f)); c = Cel(W, H); cam = s.cam; g = lambda L: (lambda q, z: q if (z > .35).all() else None)(*cam.project(np.c_[np.asarray(L, float), np.full(len(L), .012)])); XF = XP1 - .45
    if a > 0:
        for i in range(26):
            x = XF - .2 - i * 1.15 + (f * .16) % 1.15; k = 1 - i / 26.
            if x < hx(f) + 1.0 or x > XF: continue
            q = g([(x, 0), (x - .40, .42), (x - .74, .42), (x - .34, 0), (x - .74, -.42), (x - .40, -.42)]); q is not None and (c.fill(q, '#ffffff', .85 * k * a), c.fill(q.mean(0) + (q - q.mean(0)) * .82, RED, k * a))
        t = np.linspace(0, 2 * PI, 40); r = .62 + .05 * math.sin(f * .5)
        for ro, col in ((r, '#ffffff'), (r - .05, RED), (r - .14, '#ffffff')):
            q, qi = g(np.c_[XP1 + ro * np.cos(t), ro * np.sin(t)]), g(np.c_[XP1 + (ro - .055) * np.cos(t), (ro - .055) * np.sin(t)]); q is not None and qi is not None and c.fill([q, qi[::-1]], col, a, evenodd=True)
    b = (f - FLAT_ + 2) / 9.
    if 0 < b and f < HIT:
        B = np.array([(0, .92), (.13, .86), (.13, .68), (.06, .60), (.22, .55), (.62, .74), (.66, .62), (.26, .36), (.20, -.05), (.44, -.78), (.28, -.84), (.02, -.22), (-.24, -.84), (-.40, -.78), (-.20, -.05), (-.26, .34), (-.64, .10), (-.72, .22), (-.24, .55), (-.06, .60), (-.13, .68), (-.13, .86)]); from_ = kit.__dict__.get('spl')
        q = spl(B, True, n=5); q = np.vstack([q, q[:1]]); q = q[:max(3, int(len(q) * min(1, b)))]; q = g(np.c_[XP1 - .95 + q[:, 1] * -1.0, -1.12 + q[:, 0] * .95]); sc = float(cam.scale(V(XP1 - 1.6, 0, 0)))
        if q is not None: c.line(q, sc * .085, INK_, taper=(0, 0), press=0, alpha=.35); c.line(q, sc * .062, '#ffffff', taper=(0, 0), press=0)
    s.ground(c)


def card(s, f):
    """the yellow card in the referee's hand"""
    if f < CARD_ON or f > KN + 8: return
    k = Skel(fig('ref').body, *ref(f)); p = k.wr['R'] + (k.wr['R'] - k.el['R']) * .30; w, h = .085, .125; cam = s.cam; r = cam.R[0]; q = [p + r * a * w + V(0, 0, 1) * (b * h + .06) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; Q = cam.project(np.array(q))[0]; c = Cel(W, H); sc = float(cam.scale(p)); c.line(np.vstack([Q, Q[:2]]), sc * .030, INK_, taper=(0, 0)); c.fill(Q, '#ffd60a'); c.fill(np.array([Q[3], Q[3] * .4 + Q[2] * .6, Q[0]]), '#fff08a'); s.items.append((float(cam.cam(p)[2]) + .02, c.layer()))


def cross(im, x, y, t, R=104):
    """the hospital sign"""
    if t < 0: return im
    k = (1.5 - .5 * min(1, t / 4.)) * min(1., (t + 1) / 3.); a = np.linspace(0, 2 * PI, 50); c = Cel(W, H); d = lambda r, col: c.fill(np.c_[x + r * k * np.cos(a), y + r * k * np.sin(a)], col); d(R + 14, INK_); d(R + 6, '#ffffff'); d(R - 4, RED); b, e = 22 * k, 62 * k; c.fill(np.array([(x + p, y + q) for p, q in ((-b, -e), (b, -e), (b, -b), (e, -b), (e, b), (b, b), (b, e), (-b, e), (-b, b), (-e, b), (-e, -b), (-b, -b))]), '#ffffff'); return comp.over(im, c.layer())


def smear(im, v):
    """the whole picture dragged along a whip"""
    n = min(300., float(np.hypot(*v)))
    if n < 26: return im
    q = 4; m = int(n / q) | 1; K = np.zeros((m, m), f32); d = np.asarray(v) / np.hypot(*v) * m / 2; cv2.line(K, tuple(int(round(k)) for k in m / 2 - .5 - d), tuple(int(round(k)) for k in m / 2 - .5 + d), 1., 1, cv2.LINE_AA); lo = cv2.resize(im, (W // q, H // q), interpolation=cv2.INTER_AREA); return cv2.resize(cv2.filter2D(lo, -1, K / K.sum()), (W, H), interpolation=cv2.INTER_LINEAR)


# ------------------------------------------------------------------ one picture
_sky0 = st.sky; NIGHT = [False]; st.sky = lambda kind: _sky0('night' if NIGHT[0] and kind == 'sunset' else kind)
def picture(f):
    k, g = where(f); p = int(math.floor(g / 2.) * 2); cam, zf, ap = look(f); NIGHT[0] = k == 2; s = Arena(cam, p, .25 + .75 * hit_(g, HIT, 1., .02) * (k == 1) + (.55 * (k == 2)), .6); near = lambda x, y, r=.5: math.hypot(cam.eye[0] - x, cam.eye[1] - y) > r
    if k == 2: s.im = (s.im * np.array([.50, .58, .82], f32) + np.array([.010, .012, .035], f32)).astype(f32); im = take2(s, cam, g, p, zf, ap, near)
    else: im = take1(s, cam, g, p, zf, ap, near)
    e = f - SO
    if -5 <= e < 7:
        a, b = look(max(f - .5, SO) if e >= 0 else f - .5)[0], look(f + .5 if e >= 0 else min(f + .5, SO - .01))[0]; P_ = cam.eye + cam.R[2] * 16; im = smear(im, (px(b, P_) - px(a, P_)) * 1.1)
    e = f - CUT
    if -4 <= e < 7: im = smear(im, (0, max(40, 230 - 34 * abs(e))))
    return captions(im, f) if f < SO or 1 else im


def take1(s, cam, f, p, zf, ap, near):
    hp, *ph, hh = him(p); yp, *py, yh = you(p); ph[0] = hx(f); py[0] = you(f)[1]; py[2] = you(f)[3]; isc = f >= CAR; s.goal(0)
    if f > WAY - 12: path_(s, f)
    if not isc and near(ph[0], 0): s.fighter(fig('city'), hp, *ph, hh, 'firm' if f < GO - 6 else 'determined' if f < WAY else 'evil', **(dict(eyes='flow') if WAY <= f else {}))
    if isc: car(s, hx(min(f, HIT + 30)), f)
    if near(py[0], 0) and (f < GO + 14 or f > WAY - 14): s.fighter(fig('person'), yp, *py, yh, **you_face(p))
    if GO < f and not isc:
        for i in range(6): q = f - 3 * i - f % 3; q > GO + 2 and crystals(s, hx(q) - .3, (.12 if q // 3 % 2 else -.12), .16, min(1., (f - q) / 5.) * max(0., 1 - (f - q) / 22.), 5, q // 3, .26)
        dust(s, X0, 0, (f - GO - 2) / 24., 26, 4, -1.2, 1.1)
    if isc:
        for i in range(5): q = f - 3 * i - f % 3; dust(s, hx(q) - 2.2, .7 if i % 2 else -.7, (f - q + 2) / 24., 8, q // 3, -1.2, .8)
    dust(s, hx(CAR), 0, (f - CAR) / 24., 40, 9, 0, 2.0); lens(s, zf, ap); h1.look = look; f < CUT - 6 and pan(s, f if f >= 0 else f + N); im = s.render()
    if isc and f < HIT:                                                                          # the lights come on
        for sg in (-1, 1): q = px(cam, V(hx(f) + .02, sg * .53, .62)); im = comp.glow(im, q[0], q[1], 60 + float(cam.scale(V(hx(f), 0, .6))) * .55, '#fff0b0', .75 * sm(CAR + 2, CAR + 7, f))
    sp = float(np.interp(f, [GO + 6, GO + 18, WAY - 4, WAY + 6, CAR, CAR + 4, HIT], [0, .34, .26, 0, 0, .22, .30]))
    if sp > .02 and f < HIT + 3: im = speed(im, p, sp, 22)
    if 0 <= f - CAR < 9: q = px(cam, V(hx(f), 0, 1.)); im = puff(im, q, float(cam.scale(V(hx(f), 0, 1))) * 1.15, f - CAR)
    # pointers
    t = f - R_(said('you') + .28)
    if t >= 0 and f < NAME_ + 2: q = px(cam, V(xp(f), 0, 1.80)); im = arrow(im, q + [235, -205], q + [70, -20], t, 'YOU', '#2f8cff', .22, 128)
    if NAME_ + 3 <= f < GO + 9: q = px(cam, V(hx(f), 0, 2.02)); im = arrow(im, q + [-40, -330], q + [0, -26], f - NAME_ - 3, 'HAALAND', RED, -.18, 122, dy=-56)
    im = dial(im, f, GO + 12, R_(said('36')) + 2, R_(said('22')), WAY + 2)
    a = f - WAY - 12
    if 0 <= a and f < FLAT_ - 1: q = px(cam, V(XP1, 0, 1.80)); im = arrow(im, q + [250, -190], q + [80, 0], a, 'YOU', '#2f8cff', .22, 116)
    a = f - FLAT_ - 5
    if 0 <= a and f < CAR - 4: q = px(cam, V(XP1 - 1.5, -1.15, 0)); im = arrow(im, q + [-30, -330], q + [0, -60], a, 'YOU, SOON', RED, -.20, 112, dy=-50)
    a = f - HIT
    if 0 <= a < 12: q = px(cam, V(XP1, 0, 1.1)) if a < 1 else np.array([W / 2, 1000.]); im = burst(im, W / 2, 980, 330, 110, '#fff6da', 3, 16, .95 * (1 - a / 12.)); im = pop(im, 'BONK!', W / 2, 560, 250, a, YEL, -7)
    if 0 <= a < 6: im = im + (1 - im) * .80 * math.exp(-a * .7)
    return shot_move(im, f, .7 + hit_(f, HIT, 26, .20) + hit_(f, CAR, 7) + (3.2 * sm(CAR + 6, HIT, f) if CAR < f < HIT else 0) + (1.6 if GO + 8 < f < WAY else 0), 1.035, seed=4)


def you_face(p):
    if p < NAME_ - 1: return dict(mood='calm', look=(0, 0))
    if p < SWAP: return dict(mood='shocked')
    if p < CAR + 9: return dict(mood='scared')
    if p < HIT - 1: return dict(mood='nervous', look=(-.5, .1))
    return dict(mood='shocked')


def puff(im, q, r, t):
    """a cartoon cloud"""
    c = Cel(W, H); r_ = np.random.default_rng(6); a = np.linspace(0, 2 * PI, 30); B = [(q + np.array([math.cos(u), math.sin(u)]) * r * (.30 + .14 * t ** .8) * (.7 + .5 * r_.random()), r * (.42 + .1 * r_.random()) * max(.0, 1 - (t / 9.) ** 2)) for u in np.linspace(0, 2 * PI, 12)[:-1]] + [(q, r * .62 * max(0., 1 - (t / 8.) ** 2))]
    [c.fill(o + (R + 7) * np.c_[np.cos(a), np.sin(a)], INK_) for o, R in B if R > 3]; [c.fill(o + R * np.c_[np.cos(a), np.sin(a)], '#fff8ee') for o, R in B if R > 3]; [c.fill(o + [R * .15, R * .25] + R * .62 * np.c_[np.cos(a), np.sin(a)], '#e6dcf0') for o, R in B if R > 3]; return comp.over(im, c.layer())


def take2(s, cam, f, p, zf, ap, near):
    hp, *ph, hh = him2(p); kp, *pk, kh = kim(p); ph[0] = hx2(f); g = f - TRIP
    if near(ph[0], ph[1]) and f < TRIP + 90: s.fighter(fig('bvb'), hp, *ph, hh, 'determined' if g < 0 else 'surprised' if g < 14 else 'hurt', marks=None)
    if near(pk[0], pk[1]): s.fighter(fig('kimb' if f >= OP else 'kim'), kp, *pk, kh, 'determined' if g < 0 else 'straining' if g < 12 else 'hurt' if f < OP + 8 else 'sad', **({} if g < 12 else dict(look=(0, -.5) if f < OP + 6 else dict(look=(0, 0)).get('look'))))
    if g > 8: rp, *pr, rh = ref(p); s.fighter(fig('ref'), rp, *pr, rh, 'firm'); card(s, p)
    s.ball(ball2(f), hx2(f) * 8 if g < 0 else g * .4)
    if f < TRIP + 30: dust(s, KP[0] - .5, -.5, (f - TRIP + 4) / 24., 26, 4, 1.0, 1.0)
    lens(s, zf, ap); h1.look = look; CUT + 7 < f < SO - 6 and pan(s, f); im = s.render()
    if CUT + 6 < f < TRIP - 6: im = speed(im, p, .20, 18)
    a = f - CUT - 7
    if 0 <= a and f < TRIP - 4: im = pop(im, '7 NOV 2020', W / 2, 215, 92, a, '#ffffff', 0) if f < R_(said('stop')) else im; q = px(cam, V(pk[0] + (hx2(f) - hx2(p)), pk[1], 1.80)); im = arrow(im, q + [40, -200], q + [0, -20], a - 1, 'KIMMICH', RED, .18, 116, dy=-52)
    if 0 <= g < 8: q = px(cam, V(XK + .05, -.2, .25)); im = burst(im, q[0], q[1], 190, 70, '#fff6da', 3, 11, .9 * (1 - g / 8.))
    a = f - YC
    if 0 <= a and f < KN - 3: k = Skel(fig('ref').body, *ref(p)); q = px(cam, k.wr['R'] + V(0, 0, .14)); im = arrow(im, q + [300, -40], q + [92, 0], a, 'CARD', RED, -.20, 118, dy=-62)
    a = f - KN
    if 0 <= a and f < OP - 1: q = px(cam, KNEE(p)); r = float(cam.scale(KNEE(p))) * .17; im = ring(im, q, r, a); im = arrow(im, q + [-300, -430], q + np.array([-.62, -.80]) * (r + 26), a - 2, 'KNEE', RED, -.16, 132, dy=-60)
    a = f - OP
    if 0 <= a and f < SO + 2: q = px(cam, KNEE(p)); im = cross(im, 850, 360, a); im = arrow(im, np.array([862., 500.]), q + [104, -40], a - 2, None, RED, -.34)
    return shot_move(im, f, .7 + hit_(f, TRIP, 11) + hit_(f, KN, 5) + (1.4 if f < TRIP else 0), 1.035, seed=5)


def _pic(f):
    cv2.setNumThreads(1)
    try: return f, comp.to8(comp.finish(np.asarray(picture(f), f32), f, bloom=.20, vig=.11, grain=.004, soft=.07), f)
    except Exception: import traceback; return f, traceback.format_exc()


def main():
    a = [q for q in sys.argv[1:] if q != 'tall']; _sky0('sunset'); _sky0('night'); os.makedirs(DIR, exist_ok=True); t0 = time.time(); mode = a[0] if a else 'look'; ctx = multiprocessing.get_context('fork')
    if mode == 'words': print('\n'.join(f'{q[0]:6.2f} {q[1]:6.2f} {q[2]}' for q in WORDS)); print({k: round(globals()[k] / 24., 2) for k in ('NAME_', 'GO', 'WAY', 'FLAT_', 'CAR', 'HIT', 'CUT', 'TRIP', 'YC', 'KN', 'OP', 'SO', 'N')}, 'person at', round(XP1, 1)); return
    if mode == 'still': f, im = _pic(R_(float(a[1]))); sys.exit(im) if isinstance(im, str) else cv2.imwrite(f'{DIR}/still_{a[1]}.png', im[..., ::-1]); return
    with ctx.Pool(4) as pool:
        if mode == 'big': r = pool.map(_pic, [R_(float(q)) for q in a[1:]], chunksize=1); [print(im[-900:]) for _q, im in r if isinstance(im, str)]; comp.save(f'{DIR}/big.jpg', np.hstack([cv2.resize(im, (540, 960), interpolation=cv2.INTER_AREA) for _q, im in r if not isinstance(im, str)]), 90)
        elif mode == 'look':
            r = [float(q) for q in a[1:4]] or [0, END, .75]; ims = []
            for f, im in pool.imap(_pic, [R_(q) for q in np.arange(*r) if R_(q) < N]):
                if isinstance(im, str): print(f / 24., im[-900:]); im = np.zeros((H, W, 3), np.uint8)
                q = cv2.resize(im, (270, 480), interpolation=cv2.INTER_AREA); [cv2.putText(q, f'{f / 24.:.2f}', (8, 24), 0, .6, c, t, cv2.LINE_AA) for c, t in (((0, 0, 0), 4), ((255, 255, 0), 1))]; ims.append(q)
            n = 8
            while len(ims) % n: ims.append(ims[0] * 0)
            comp.save(f'{DIR}/look.jpg', np.vstack([np.hstack(ims[i:i + n]) for i in range(0, len(ims), n)]), 90)
        elif mode in ('render', 'patch'):                                                      # patch FROM TO: only these pictures, set into the finished picture.mkv
            A_, B_ = (0, N) if mode == 'render' else (int(a[1]), int(a[2])); dst = f'{DIR}/picture.mkv' if mode == 'render' else f'{DIR}/patch.mkv'
            pr = subprocess.Popen([FF, '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '24', '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '12', '-pix_fmt', 'yuv420p', dst], stdin=subprocess.PIPE); bad = 0
            for f, im in pool.imap(_pic, range(A_, B_)):
                if isinstance(im, str): bad += 1; print(f, im[-600:], flush=True); im = np.zeros((H, W, 3), np.uint8)
                pr.stdin.write(im.tobytes()); f % 96 or print(f'{f / 24.:.0f} s of film, {time.time() - t0:.0f} s', flush=True)
            pr.stdin.close(); pr.wait(); print('failed', bad)
            if mode == 'patch':
                g = f'[0:v]trim=end_frame={A_},setpts=PTS-STARTPTS[a];[1:v]setpts=PTS-STARTPTS[b];[0:v]trim=start_frame={B_},setpts=PTS-STARTPTS[c];[a][b][c]concat=n=3:v=1:a=0[v]'
                subprocess.run([FF, '-y', '-v', 'error', '-i', f'{DIR}/picture.mkv', '-i', dst, '-filter_complex', g, '-map', '[v]', '-r', '24', '-c:v', 'libx264', '-preset', 'fast', '-crf', '10', '-pix_fmt', 'yuv420p', f'{DIR}/joined.mkv'], check=True); os.replace(f'{DIR}/joined.mkv', f'{DIR}/picture.mkv')
    print(f'{time.time() - t0:.0f} s')


if __name__ == '__main__':
    from duel import haaland2 as me
    me.main()
