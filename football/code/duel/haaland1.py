"""HAALAND, one unbroken shot (upright).  "What happens if you get in Erling Haaland's way?"
  python -m duel.haaland1 look [SECONDS_FROM SECONDS_TO STEP]     contact sheet of the camera's path
  python -m duel.haaland1 still SECOND                            one picture
  python -m duel.haaland1 render                                  the whole film, 24 pictures a second: the camera moves on every picture, the drawings change on every second one
The camera is one list, KEYS: it hangs on a point (an orbit: compass angle, height angle, distance), with its own lens, tilt and focus."""
import sys, os
if 'tall' not in sys.argv: sys.argv.append('tall')
from duel.studio import *
from duel import national, match as _mt, celebrate as ce, roster, arena as ar, defend as df_, nine as nn
from duel.short3 import watch, pop, gk, CLOSED
from duel.celebrate import LOTUS, SITTING
from duel.moves import FLAT, BELLY
from jj.fig_pose import Skel
from scipy.interpolate import PchipInterpolator as Pchip
national.wear(); ar.PL = 122.; ar.FAR = (20.5, 20.5, 6.5, ar.PL + 6.5)                         # a pitch of the real length: he needs it
YOU, GK, HL = cast('pxg', 20), cast('pxg', 1), 'haaland'; roster.NAMES[YOU] = ('You', '')
YEL = '#ffd60a'; END = 30.6; N = int(END * 24); S_ = lambda t: t * 24.; sm = lambda a, b, f: ease((f - a) / float(b - a))

# ------------------------------------------------------------------ the words: 3.4 a second until the real voice is there
BEATS = [(0., "What happens if you get in *Erling *Haaland's *way?"), (2.6, "You're *six *feet tall, so you feel *safe."), (5.0, "But he's *six *foot *four."), (6.5, "And he isn't even *looking at you. He's looking at the *goal."), (10., "Then he *runs. More than *twenty-two *miles an *hour."),
         (12.7, "That's *faster than *cars are allowed to go outside many *schools."), (15.9, "So you *grab his *shirt."), (17.2, "*Bad *idea."), (18., "Because now you're not a defender... you're a *cape."), (20.8, "*One *touch. *Left *foot. *Goal."),
         (22.6, "And when you finally *let *go... he sits down, closes his *eyes, and *meditates. On *you."), (27.6, "So, would you *still get in his *way?")]


def _words():
    out_ = []
    for (t0, txt), nx in zip(BEATS, [b[0] for b in BEATS[1:]] + [END]):
        ws = txt.split(); wt = [len(w.strip('*.,?')) + 2.2 + (5.5 if w.endswith('...') else 3.5 if w[-1] in '.,?' else 0) for w in ws]; dur = min(nx - t0, len(ws) / 3.4 + .45); c = np.r_[0, np.cumsum(wt)] / sum(wt) * dur
        out_ += [(t0 + a, t0 + b, w.lstrip('*'), w[0] == '*') for w, a, b in zip(ws, c[:-1], c[1:])]
    return out_


WORDS = _words()
def said(w, k=0): return [a for a, _b, q, _c in WORDS if q.strip('.,?').lower() == w][k]       # the second in which a word starts


def _chunks():
    out_, cur = [], []
    for i, w in enumerate(WORDS):
        cur.append(w); nxt = WORDS[i + 1][2] if i + 1 < len(WORDS) else ''
        if w[2][-1] in '.,?' or len(cur) == 3 or sum(len(q[2]) + 1 for q in cur) + len(nxt) > 15: out_.append(cur); cur = []
    return out_


CHUNKS = _chunks()
@functools.lru_cache(400)
def _cap(ws):
    """one caption: white words, yellow key words, one baseline -> RGBA"""
    fo = _mt.ImageFont.truetype(_mt.BI, 108); g = fo.getlength(' ') * 1.25; w = [fo.getlength(q) for q, _ in ws]; tot = sum(w) + g * (len(ws) - 1); im = [_mt.Image.new('L', (int(tot) + 60, 190)) for _ in range(3)]; x = 30.
    for (q, key), wq in zip(ws, w): [_mt.ImageDraw.Draw(m).text((x, 132), q, 255, font=fo, anchor='ls', stroke_width=k) for m, k in ((im[0], 13), (im[1 + key], 0))]; x += wq + g
    A, B, C_y = [np.asarray(m, f32)[..., None] / 255 for m in im]; return np.concatenate([rgb('#ffffff') * B + rgb(YEL) * C_y + rgb(INK_) * np.clip(A - B - C_y, 0, 1), A], -1).astype(f32)


def captions(im, f):
    t = f / 24.
    for i, c in enumerate(CHUNKS):
        e = CHUNKS[i + 1][0][0] if i + 1 < len(CHUNKS) else END - .5
        if c[0][0] <= t < min(e, c[-1][1] + .35):
            L = _cap(tuple((w[2], w[3]) for w in c)); h, w = L.shape[:2]; k = min(1., 960. / w) * (1 + .10 * max(0, 1 - (f - S_(c[0][0])) / 4.)); y = 1345; hh = int(130 * k) + 4; M = np.float32([[k, 0, W / 2 - w * k / 2], [0, k, hh - 95 * k]]); im = im.copy(); im[y - hh:y + hh] = comp.over(im[y - hh:y + hh], cv2.warpAffine(L, M, (W, 2 * hh), flags=cv2.INTER_AREA if k < 1 else cv2.INTER_LINEAR))
    return im


# ------------------------------------------------------------------ who is where
GO = 243; TOUCH_ = round(S_(said('touch')) + 3); NET = round(S_(said('goal', 1)) + 1); RUN = .42; STRIDE = 4.4; T_ = NET - TOUCH_       # 0.42 m a picture = 22.5 miles an hour
VOL = move('air_shot', (-13., 0.), h=E_, left=True, goal=(2.35, 1.95), T=T_, run=RUN); C0 = VOL.touch(who(HL).body)
_f = np.arange(-20, N + 40); _v = RUN * np.array([sm(GO, GO + 22, q) * (1 - .78 * sm(S_(17.05), S_(17.35), q) * (1 - sm(S_(18.05), S_(18.45), q))) * (1 - .72 * sm(S_(13.95), S_(14.2), q) * (1 - sm(S_(14.75), S_(15.05), q))) for q in _f]); J_ = TOUCH_ - 6
_x = np.cumsum(_v); _x = _x - np.interp(J_, _f, _x) + VOL.at(-6)[1]; X0 = float(_x[0])
def hx(f): return float(np.interp(f, _f, _x)) if f < J_ else float(VOL.at(min(f - TOUCH_, 16))[1])
def hy(f): return -.42 * sm(GO + 2, GO + 10, f) * (1 - sm(GO + 14, GO + 44, f)) + (0 if f < J_ else float(VOL.at(min(f - TOUCH_, 16))[2]))
WIDE_ = P(POSES['contra'], pel=(0, 0, 0), cst=(-5, 0, 0), hL=(.24, .06, -.95), hR=(.24, .06, -.95), gL='fist', gR='fist', fL=(.150, .01, .043), fR=(.150, -.01, .043)); SIT = S_(said('sits') + .1); LET = S_(said('let'))
stride = lambda f: mirror(sprint((hx(f) - hx(TOUCH_ - 12)) / STRIDE + (-.30 - RUN * 6) / 3.1 + .15)); SEAT = .245
def him(f):
    """pose, x, y, z, heading of Haaland"""
    if f < GO + 8: p = seq(f, [(GO - 8, idle(WIDE_, f), 'io'), (GO - 1, P(READY, root=(0, 0, -.10), pel=(26, 0, 0), gL='fist', gR='fist'), 'in'), (GO + 8, stride(GO + 8), 'hold')]); return p, hx(f), hy(f), 0., E_
    if f < TOUCH_ - 12: return stride(f), hx(f), hy(f), 0., E_
    d = f - TOUCH_; h = E_ + (PI - 2 * PI - E_) * sm(22, 34, d)                                  # turns to the camera while it is away with the ball
    if f < SIT: p, _x1, _y1, z, _h = VOL.at(min(d, 30)); dn = sm(LET + 1, LET + 5, f) * (1 - sm(SIT - 4, SIT, f)); return (p if d < 26 else seq(d, [(26, p, 'io'), (36, P(idle(WIDE_, f), hed=(26 * dn, 0, 0), nck=(4 + 14 * dn, 0, 0)), 'hold')])), hx(f), hy(f) + .34 * sm(24, 34, d), z, h
    g = f - SIT; b = math.sin(g * .13); u = sm(2, 15, g); L_ = P(LOTUS, cst=(-2 - 1.6 * b, 0, 0), hed=(1 + 1.0 * b, 0, 0)); return seq(g, [(0, WIDE_, 'io'), (9, SITTING, 'in'), (16, P(LOTUS, root=(0, 0, -.462)), 'out'), (22, L_, 'hold')]), hx(f), hy(f) + .34 * (1 - u), SEAT * u, h


GRAB = round(S_(said('grab')) + 4); CAPE = P(FLAT, pel=(92, 0, 0), cst=(-4, 0, 0), nck=(-16, 0, 0), hed=(-18, 0, 0), hL=(.08, .97, .16), hR=(.08, .97, .16), eL=(1, 0, .2), eR=(1, 0, .2), gL='fist', gR='fist')
CLUTCH = P(sprint(.1), hR=(-.02, .93, .10), eR=(.5, -.6, -.4), gR='claw'); LIE = P(BELLY, nck=(-10, 0, -22), hed=(-4, 0, -52), hL=(.34, .60, -.10), hR=(.52, .40, -.10))
GAP = Pchip([S_(12.0), S_(12.7), S_(14.2), S_(15.3), GRAB, GRAB + 8], [6.4, 4.4, 2.5, 1.7, .86, .80])
def shirt(f):
    """the spot on his back that gets grabbed"""
    p, x, y, z, h = him(f); k = Skel(who(HL).body, p, x, y, z, h); u = sm(S_(18.05), S_(18.6), f); m = (k.pel * .45 + k.chest * .55) * (1 - u) + k.neck * u; return m + k.Rc @ np.array([0., -.17 + .03 * u, -.04 * u])


def hang(pose, f, hands='LR'):
    """where the body has to be for its hands to hold his shirt"""
    k = Skel(who(YOU).body, pose, 0, 0, 0, E_); m = np.mean([k.wr[q] + (k.wr[q] - k.el[q]) * .25 for q in hands], 0); return shirt(f) - m


def you(f):
    x1 = X0 + .95; run_ = lambda q, x: P(sprint(q * .115))
    if f < GO + 6: return idle(P(POSES['contra'], hed=(-10, 0, 0)), f + 9), x1, 0., 0., W_
    if f < GO + 28: g = f - GO - 6; return seq(g, [(0, 'contra', 'in'), (4, 'stagger', 'io'), (15, 'stagger', 'io'), (22, sprint((GO + 28) * .115), 'hold')]), x1 + .25 * sm(0, 12, g), .30 * sm(0, 8, g), .10 * math.sin(PI * min(1, g / 9.)), W_ - 3 * PI * out(min(1, g / 20.), 1.6)
    if f < GRAB - 5:
        a = GO + 28; xa = x1 + .25; xb = hx(f) - float(GAP(max(f, S_(12.0)))); u = sm(a, S_(12.6), f); return run_(f, 0), xa * (1 - u) + xb * u, .30 - .50 * sm(a, a + 40, f), 0., E_ - 6 * PI * 0
    CL = lambda q: P(sprint(q * .115), **{k: CLUTCH[k] for k in ('hR', 'eR', 'gR')}); L0 = S_(18.05)
    if f < GRAB: u = (f - GRAB + 5) / 5.; p = mix_pose(run_(f, 0), CL(f), u); h1_ = hang(CL(f), f, 'R'); a = (hx(f) - float(GAP(f)), -.20, 0.); return p, a[0] * (1 - u) + h1_[0] * u, a[1] * (1 - u) + h1_[1] * u, 0., E_
    if f < L0: h1_ = hang(CL(f), f, 'R'); return CL(f), h1_[0], h1_[1], 0., E_
    if f < TOUCH_ + 34:
        g = f - L0; u = out(min(1, g / 14.), 2.); w = math.sin(g * .52); q = P(CAPE, pel=(93 + 8 * w, 5 * math.sin(g * .31), 0), wst=(2 + 6 * math.sin(g * .52 - .9), 0, 0), fL=(.10, -.46, .50 + .07 * math.sin(g * .52 - 1.8)), fR=(.06, -.42, .60 + .07 * math.sin(g * .52 - 2.2))); a, b = hang(CL(f), f, 'R'), hang(q, f)
        return mix_pose(CL(f), q, u), a[0] * (1 - u) + b[0] * u, a[1] * (1 - u) + b[1] * u, b[2] * u, E_
    return LIE, hx(f) - .10, hy(9999) - .04, .012 * math.sin(f * .13), E_


def ball(t): return ball_a(VOL, t, C0) if t < T_ else V(1.28, 2.35 * 1.03, 1.95 * .96)
def bf(f): return ball(float(np.clip(f - TOUCH_, -20, T_)))


# ------------------------------------------------------------------ the camera
G_ = V(0, 0, 1.3); QC = np.array([0, 0, 0.])
#        second  target from the anchor      compass height dist  lens  tilt  anchor(0 him, 1 ball)  focus aperture     compass: 0 = in front of him, -90 = from the side, -180 = behind him
KEYS = [(0.00, (.32, .00, .42), -136, -12, 1.50, 1080, .00, 0, 'H', .008),                       # in the grass behind his boots, looking up
        (0.45, (.32, .00, .62), -138, -13, 1.62, 1080, .00, 0, 'H', .008),
        (1.75, (.46, -.06, 1.60), -147, 4, 2.60, 1550, .00, 0, 'Y', .012),                        # climbs up his back and looks over his shoulder
        (2.60, (.46, -.05, 1.56), -142, 3, 2.75, 1550, .00, 0, 'Y', .012),
        (3.75, (.48, .00, 1.02), -90, 1, 4.10, 2050, .00, 0, 'H', .008),                          # a quarter circle: both in full
        (5.00, (.48, .00, 1.04), -86, 1, 3.95, 2050, .00, 0, 'H', .008),
        (5.28, (.06, .00, 1.80), -86, 0, 3.90, 4700, .03, 0, 'H', .010),                          # snap zoom
        (6.40, (.06, .00, 1.80), -80, 0, 3.80, 5000, .03, 0, 'H', .010),
        (7.15, (.05, .00, 1.76), -24, 1, 2.55, 2500, .00, 0, 'H', .050),                          # over your shoulder
        (8.35, (.03, .00, 1.80), -30, 0, 2.35, 4300, .00, 0, 'H', .050),                          # slow push to his eyes
        (9.10, (.00, -.24, 1.90), -176, 1.5, 4.6, 5200, .00, 0, 'H', .040),                       # swings round behind his head
        (9.45, (.00, -.24, 1.97), -179.0, .2, 4.8, 5800, .00, 0, 'G', .040),                       # focus runs from his neck to the goal
        (10.12, (.00, -.24, 1.98), -179.4, .1, 4.9, 6200, .00, 0, 'G', .040),
        (10.55, (-.40, -.20, 1.30), -176, 3, 6.0, 1900, .00, 0, 'H', .006),                       # he is gone: left behind
        (11.70, (.10, .00, 1.12), -100, -5, 3.9, 1560, .05, 0, 'H', .008),                       # caught up: low beside him
        (12.80, (.10, .00, 1.12), -84, -4, 3.8, 1560, .03, 0, 'H', .008),
        (13.80, (-.30, .22, 1.18), -13, 1, 5.0, 1900, .00, 0, 'H', .008),                        # overtakes and looks back
        (15.60, (-.40, .10, 1.20), -14, 2, 4.6, 1950, .00, 0, 'H', .010),
        (16.10, (-.75, -.05, 1.38), -48, 4, 3.9, 2300, .00, 0, 'Y', .060),                        # focus jumps to you
        (16.42, (-.52, -.05, 1.27), -72, 7, 3.4, 3700, -.03, 0, 'S', .016),                       # snap zoom on the hand
        (17.00, (-.42, -.05, 1.27), -72, 7, 3.3, 4200, -.03, 0, 'S', .016),
        (17.30, (.20, .00, 1.55), -26, -6, 3.0, 4300, .22, 0, 'H', .040),                         # tilts to his face and stops
        (18.02, (.20, .00, 1.55), -26, -6, 3.0, 4450, .22, 0, 'H', .040),
        (18.95, (-.85, .00, 1.20), -80, 2, 6.0, 1900, .00, 0, 'H', .006),                        # pulls out: a cape
        (20.60, (-.70, .00, 1.18), -104, -3, 5.6, 1850, -.03, 0, 'H', .006),
        (21.15, (.25, .00, .95), -128, -3, 4.6, 1650, -.03, .1, 'H', .006),
        (21.60, (1.2, .10, .05), -160, -1, 4.3, 1500, .04, 1, 'B', .006),                         # whips round with the ball
        (22.12, (.10, -.35, -.35), -158, -1, 4.6, 1500, .03, 1, 'B', .006),
        (22.52, (.10, -.35, -.35), -156, -1, 4.5, 1560, .02, 1, 'B', .006),
        (22.95, (.05, .30, 1.62), -92, 1, 3.6, 3300, .00, 0, 'H', .012),                          # whips back
        (SIT / 24., (.05, .28, 1.64), -90, 1, 3.5, 3400, .00, 0, 'H', .012),
        (SIT / 24. + .62, (.02, .00, 1.17), -90, 1, 3.4, 5300, .00, 0, 'H', .014),                # goes down with him
        (said('on') - .06, (.00, .00, 1.20), -88, 1, 3.1, 6000, .00, 0, 'H', .016),               # slow push on closed eyes
        (said('on') + .22, (.10, .00, .62), -87, 4, 4.0, 1950, .00, 0, 'H', .010),                # and down: on you
        (27.60, (.10, .00, .62), -87, 4, 4.0, 1950, .00, 0, 'H', .010),
        (28.70, (.05, .00, .66), -92, -5, 2.7, 1500, .00, 0, 'H', .010),                          # sinks into the grass, looking up at him
        (29.60, (.02, .00, .86), -94, -13, 2.45, 1900, .00, 0, 'H', .010),
        (END, (.02, .00, .88), -95, -14.5, 2.40, 1960, .00, 0, 'H', .010)]
_k = np.array([k[0] * 24. for k in KEYS]); _c = Pchip(_k, np.array([[*k[1], k[2], k[3], math.log(k[4]), math.log(k[5]), k[6], k[7], k[9]] for k in KEYS]))


def look(f):
    """the camera at frame f, the distance it is focused on and how open the lens is"""
    f = float(np.clip(f, 0, N)); x, y, z, az, el, d, fo, roll, w, ap = _c(f); H_ = V(hx(f), 0, 0) + V(0, .0, 0); B = bf(f); a = H_ * (1 - w) + B * w; j = lambda s, k: k * (math.sin(f * .071 + s) + .6 * math.sin(f * .163 + 2 * s))
    tg = a + [x, y, z]; az, el = math.radians(az + j(1, .22)), math.radians(el + j(2, .16)); D = math.exp(d); eye = tg + D * np.array([math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), math.sin(el)]); eye[2] = max(.07, eye[2]); cam = Camera3D(eye, tg, math.exp(fo), roll=roll)
    i = int(np.clip(np.searchsorted(_k, f, 'right') - 1, 0, len(KEYS) - 2)); e = sm(_k[i], _k[i + 1], f)
    def dist(c):
        if c == 'G': return 80.
        p = B if c == 'B' else V(hx(f), hy(f), 1.5) if c == 'H' else shirt(f) if c == 'S' else V(you(f)[1], you(f)[2], 1.4); return max(.5, float(cam.cam(p)[2]))
    return cam, 1 / ((1 - e) / dist(KEYS[i][8]) + e / dist(KEYS[i + 1][8])), ap


# ------------------------------------------------------------------ depth of field
def soft(L, r):
    if r < .7: return L
    if r < 5: return cv2.GaussianBlur(L, (0, 0), r)
    q = 4 if r < 16 else 8; return cv2.resize(cv2.GaussianBlur(cv2.resize(L, (W // q, H // q), interpolation=cv2.INTER_AREA), (0, 0), r / q), (W, H), interpolation=cv2.INTER_LINEAR)


def pan(s, f):
    """the ground and the stands smear in the direction the camera moves; the players stay sharp"""
    a, b = look(f - .5)[0], look(f + .5)[0]; P_ = s.cam.eye + s.cam.R[2] * 16; v = (px(b, P_) - px(a, P_)) * .55; n = min(110., float(np.hypot(*v)))
    if n < 7: return
    q = 4 if n > 40 else 2; m = int(n / q) | 1; K = np.zeros((m, m), f32); d = v / np.hypot(*v) * m / 2; cv2.line(K, tuple(int(round(k)) for k in m / 2 - .5 - d), tuple(int(round(k)) for k in m / 2 - .5 + d), 1., 1, cv2.LINE_AA)
    lo = cv2.resize(s.im, (W // q, H // q), interpolation=cv2.INTER_AREA); s.im = cv2.resize(cv2.filter2D(lo, -1, K / K.sum()), (W, H), interpolation=cv2.INTER_LINEAR)


def lens(s, zf, ap):
    """blur everything by its distance from the plane the lens is focused on"""
    cam = s.cam; j, i = np.mgrid[0:H:8, 0:W:8].astype(f32); d = (i - cam.cx) / cam.f * cam.R[0, 2] + (j - cam.cy) / cam.f * cam.R[1, 2] + cam.R[2, 2]; z = np.where(d < -1e-4, -cam.eye[2] / np.minimum(d, -1e-4), 60.); z = np.clip(z, .3, 60.); r = np.minimum(15., ap * cam.f * np.abs(1 / z - 1 / zf)).astype(f32); r = cv2.resize(r, (W, H), interpolation=cv2.INTER_LINEAR)
    if r.max() > .7:
        lv = [0., 2., 5., 10., 15.]; out_ = s.im * np.clip(1 - r / lv[1], 0, 1)[..., None]
        for a, b, c in zip(lv, lv[1:], lv[2:] + [99.]):
            w = np.minimum(np.clip((r - a) / (b - a), 0, 1), np.clip((c - r) / (c - b), 0, 1) if c < 99 else 1.)
            if w.max() > 0: out_ += soft(s.im, b) * w[..., None]
        s.im = out_.astype(f32)
    s.items = [(z_, soft(L, min(60., ap * cam.f * abs(1 / max(z_, .3) - 1 / zf)))) for z_, L in s.items if z_ > .25]


# ------------------------------------------------------------------ things on the pitch
XS = hx(S_(14.15)) + .3
def sign(s):
    """a round 20 sign on a post beside his path"""
    cam = s.cam; y, z0, R_ = 1.45, 1.95, .40
    if cam.cam(V(XS, y, z0))[2] < .6: return
    c = Cel(W, H); a = np.linspace(0, 2 * PI, 41)[:-1]; ring = lambda r, dx=0.: cam.project(np.c_[np.full(40, XS + dx), y + r * np.cos(a), z0 + r * np.sin(a)])[0]; bx = lambda y0, y1, a0, a1: cam.project(np.array([(XS, y0, a0), (XS, y1, a0), (XS, y1, a1), (XS, y0, a1)]))[0]; k = 1 if cam.eye[0] > XS else -1
    c.fill(bx(y - .05, y + .05, 0, z0), INK_); c.fill(bx(y - .032, y + .032, 0, z0), '#b9b4c8'); c.fill(ring(R_ + .025), INK_); c.fill(ring(R_), '#e0202c' if k > 0 else '#8f8aa0')
    c.fill(bx(y - .36, y + .36, z0 - .72, z0 - .44), INK_); c.fill(bx(y - .34, y + .34, z0 - .70, z0 - .46), '#ffffff' if k > 0 else '#8f8aa0')
    if k > 0:
        c.fill(ring(R_ * .76), '#ffffff')
        for t, u0, u1, v0, v1 in (('20', -.20, .20, -.15, .15), ('SCHOOL', -.30, .30, -.075, .075)):
            zc = z0 if t == '20' else z0 - .58; c.fill([cam.project(np.c_[np.full(len(q), XS), y + q[:, 0], zc - q[:, 1]])[0] for q in nn._mask(t, u0 * 200, u1 * 200, v0 * 200, v1 * 200, 0) for q in [q / 200.]], INK_)
    s.layer(c.layer(), XS, y); s.seg(V(XS, y, 0), V(XS, y, 2.3), .10)


def blades(im, g, f):
    """grass right in front of the lens: the film rises out of it and sinks back into it"""
    if g <= 0: return im
    r = np.random.default_rng(4); c = Cel(W, H)
    for i in range(120):
        x = r.uniform(-80, W + 80); h = H * (1.55 * g) * r.uniform(.55, 1.); w = r.uniform(26, 60); b = r.uniform(-120, 120) + 14 * math.sin(f * .12 + i); y0 = H + 40; u = np.linspace(0, 1, 9); mid = np.c_[x + b * u ** 2, y0 - h * u]; q = np.r_[mid + np.c_[w * (1 - u) ** .8, u * 0], (mid - np.c_[w * (1 - u) ** .8, u * 0])[::-1]]; c.fill(q, ('#2f6b22', '#4d9430', '#74b83a', '#22521d')[i % 4])
    return comp.over(im, soft(c.layer(), 9))


def tag(im, cam, p, txt, f, a=1., col='#ffffff'):
    """a glowing arrow over somebody"""
    q = px(cam, p) + [0, 8 * math.sin(f * .25)]; c = Cel(W, H); A = np.array([(-46, -72), (46, -72), (0, 0)], float) + q; c.fill(A + [0, 5], INK_); L = Cel(W, H); L.fill(A, col); im = comp.over(comp.glow(im, q[0], q[1] - 60, 190, '#7fd0ff', .55 * a), kit_ring(c, A).layer() * a); im = comp.over(im, L.layer() * a); return word(im, txt, q[0], q[1] - 140, 104, col, INK_, 11, a=a)


def kit_ring(c, A): c.line(np.r_[A, A[:1]], 20, INK_, taper=(0, 0)); return c


def ruler(im, cam, x, z, txt, t, side, col):
    """a line at the top of a head with the height on it"""
    if t < 0: return im
    k = out(min(1, t / 6.), 3); a, b = px(cam, (x - .30 * k, 0, z)), px(cam, (x + .30 * k, 0, z)); c = Cel(W, H); c.line(np.array([a, b]), 20, INK_, taper=(0, 0)); L = Cel(W, H); L.line(np.array([a, b]), 10, col, taper=(0, 0)); im = comp.over(comp.over(im, c.layer()), L.layer()); return pop(im, txt, *(px(cam, (x, 0, z)) + [side, -78]), 112, t, col, 0)


def freeze(im, cam, t, f):
    """the net freezes round the ball"""
    q = px(cam, bf(9999)); e = math.exp(-t * .13); L = Cel(W, H); r = np.random.default_rng(5); g = out(min(1, t / 7.), 3)
    for i in range(13): a = i / 13. * 2 * PI + .2 * r.random(); r1 = (150 + 210 * r.random()) * g; w = 22 + 14 * r.random(); d = np.array([math.cos(a), math.sin(a)]); o = np.array([-d[1], d[0]]); T = q + d * r1; Q = np.array([q + d * 50 * g + o * w, T, q + d * 50 * g - o * w, q + d * 18]); L.fill(Q, '#7fd2f2'); L.fill(np.array([Q[0], Q[1], (Q[0] + Q[2]) / 2]), '#f3feff'); L.line(np.r_[Q[:3], Q[:1]], 4, '#17456e', taper=(0, 0))
    im = comp.over(im, L.layer() * .95); return burst(im, q[0], q[1], 230, 70, '#f4feff', f, 12, .9 * e * (1 - t / 9.)) if t < 9 else im


# ------------------------------------------------------------------ one picture
def face_h(p):
    if p < GO: return dict(mood='firm' if p < S_(6.4) else 'determined', look=(0, .25))
    if p < S_(17.1): return dict(mood='determined' if p < S_(15.9) else 'firm')
    if p < TOUCH_ - 14: return dict(mood='evil', eyes='flow', blink=0.) if p < S_(18.3) else dict(mood='grin')
    if p < TOUCH_ + 30: return dict(mood='firm' if p < TOUCH_ - 2 else 'shout')
    if p < S_(said('closes') + .25): return dict(mood='calm', look=(0, -.6 * sm(LET + 1, LET + 5, p) * (1 - sm(SIT - 4, SIT, p))))
    return dict(mood='calm', **(CLOSED if p < S_(29.3) else dict(peek=1)))
def face_y(p):
    if p < GO: return dict(mood='nervous', look=(0, .35))
    if p < GO + 40: return dict(mood='shocked')
    if p < S_(17.25): return dict(mood='straining' if p < S_(15.8) else 'determined')
    if p < TOUCH_ + 34: return dict(mood='stunned' if p < S_(18.6) else 'scared')
    return dict(mood='deadpan', marks='scuff')


def picture(f):
    p = f // 2 * 2; cam, zf, ap = look(f); s = Arena(cam, p, .25 + .75 * sm(NET, NET + 5, f) * (1 - .7 * sm(NET + 20, NET + 50, f)), .6); ph = him(f)[1:4]; py = you(f)[1:4]
    t = f - TOUCH_; hz = f - NET; s.goal(0, (2.42, 1.87), .8 * math.sin(min(1, hz / 3.) * PI / 2) * math.exp(-max(0, hz - 3) * .06) if hz > 0 else 0)
    if abs(XS - ph[0]) < 30: sign(s)
    hp, _x1, _y1, _z1, hh = him(p); yp, _a, _b, _c1, yh = you(p); near = lambda x, y, r=.45: math.hypot(cam.eye[0] - x, cam.eye[1] - y) > r
    if p < J_: hp = watch(hp, *ph, hh, (0, 0, 1.6), .5)
    if near(ph[0], ph[1]): s.player(HL, hp, *ph, hh, **face_h(p))
    if near(py[0], py[1]): s.player(YOU, yp, *py, yh, **face_y(p))
    if 0 < cam.cam(V(-1, 0, 1))[2] < 40 or p > TOUCH_ - 60: gk(s, GK, t, max(1, T_ - 21), ball, .05, 1, short=.2)
    if TOUCH_ - 16 < f: s.ball(bf(f), min(f, NET) * .5, front=.35 if -1 <= t < 4 else 0.)
    if 1 < t < T_ + 6: s.items.append((float(cam.cam(bf(f))[2]) + .1, trail(cam, [ball(q) for q in np.linspace(min(t, T_), max(0, min(t, T_) - 7), 12)], .24, ('#2a86c8', '#8fe4ff', '#ffffff'), 1 - ease((t - T_) / 6.))))
    if GO < f < TOUCH_ - 6:                                                                     # ice behind his boots
        for i in range(7): q = f - 3 * i - f % 3; q > GO + 2 and crystals(s, hx(q) - .3, hy(q) + (.12 if q // 3 % 2 else -.12), .16, min(1., (f - q) / 5.) * max(0., 1 - (f - q) / 22.), 5, q // 3, .26)
        dust(s, X0, 0, (f - GO - 2) / 24., 26, 4, -1.2, 1.1)
    if f > SIT + 10: crystals(s, ph[0], 0, 1.15, ease((f - SIT - 14) / 12.) * .8, 15, 8, .30, low=.30); s.im = comp.over(s.im, ce.aura(s, ph[0], 0, .02, 1.4, f - SIT - 12, '#d6f8ff') * min(1, max(0, f - SIT - 12) / 8.))
    dust(s, hx(f), -.1, (f - LET - 2) / 24., 18, 4, 0, .8); lens(s, zf, ap); pan(s, f); im = s.render()
    if hz >= 0 and f < S_(22.8): im = freeze(im, cam, hz, f)
    if f > SIT + 16: q = px(cam, (ph[0], 0, 1.1)); im = comp.glow(im, q[0], q[1], 620, '#c8f6ff', .18 * sm(SIT + 16, SIT + 28, f))
    fl = f - S_(14.55)
    if 0 <= fl < 8: im = im + (1 - im) * .85 * math.exp(-fl * .55)                                # the speed camera
    sp = max(0., np.interp(f, [GO + 6, GO + 20, S_(15.8), S_(16.1), S_(18.3), S_(18.9), S_(20.6), S_(21.2)], [0, .30, .22, 0, 0, .28, .28, 0]))
    if sp > .02: im = speed(im, p, sp, 20)
    a = sm(8, 14, f) * (1 - sm(S_(2.55), S_(2.75), f))
    if a > 0: im = tag(im, cam, V(py[0], py[1], 1.98), 'YOU', f, a)
    if S_(said('six')) <= f < S_(6.45): im = ruler(im, cam, X0 + .95, 1.87, '6 FT', f - S_(said('six')), 30, '#8fd8ff')
    if S_(said('six', 1)) <= f < S_(6.45): im = ruler(im, cam, X0, 2.02, '6 FT 4', f - S_(said('six', 1)), 0, '#ff6a5c')
    b = f - S_(said('twenty-two'))
    if 0 <= b < 40: im = pop(im, '22+', W / 2 - 110, 235, 270, b, '#8fe4ff', 4, fade=34); im = pop(im, 'MPH', W / 2 + 270, 262, 130, b - 4, '#8fe4ff', 4, fade=30)
    e = float(cam.eye[2]); im = blades(im, .62 * max(0., 1 - f / 14.) ** 1.2 if f < 14 else .62 * max(0., (f - (N - 17)) / 16.) ** 1.2 if f > N - 17 else .0, p)
    hit = lambda t0, k: k * math.exp(-(f - t0) * .25) if f >= t0 else 0.
    im = shot_move(im, f, .8 + hit(GRAB, 9) * (f < GRAB + 24) + hit(NET, 14) * (f < NET + 24) + hit(TOUCH_, 7) * (f < TOUCH_ + 12) + hit(LET + 2, 6) * (f < LET + 20), 1.03, seed=4); return captions(im, f)


def _pic(f):
    cv2.setNumThreads(1)
    try: return f, comp.to8(comp.finish(np.asarray(picture(f), f32), f, bloom=.20, vig=.11, grain=.004, soft=.07), f)
    except Exception: import traceback; return f, traceback.format_exc()


# ------------------------------------------------------------------ the sounds: the owner's own effects on the moves
def cues():
    t = said; return [(.05, 'whoosh_up', .30), (.45, 'pop', .40), (2.9, 'whoosh', .30), (t('six'), 'tick', .5), (t('six', 1), 'boing', .30), (t('six', 1) + .02, 'whip', .30), (6.6, 'whoosh_down', .22), (7.4, 'heartbeat', .55), (8.5, 'whoosh', .30), (9.3, 'tink', .30), (GO / 24. + .1, 'whoosh', .55), (GO / 24. + .35, 'swish', .35), (t('twenty-two'), 'impact', .45),
        (14.55, 'shutter', .7), (GRAB / 24. - .25, 'swish', .4), (GRAB / 24., 'hit_soft', .7), (t('bad') + .05, 'record_scratch', .35), (t('bad') + .3, 'sting', .22), (18.1, 'whoosh_up', .5), (t('cape'), 'plane', .30), (TOUCH_ / 24. - .5, 'whoosh', .25), (TOUCH_ / 24., 'kick', .9), (TOUCH_ / 24. + .2, 'whip', .35), (NET / 24., 'impact', .5), (NET / 24. + .04, 'glitch', .12), (NET / 24. + .06, 'cheer', .16),
        (22.65, 'whoosh', .4), (t('let') + .1, 'fall', .22), (t('let') + .35, 'thud', .6), (SIT / 24. + .35, 'hit_soft', .3), (t('meditates') + .05, 'sparkle', .25), (t('on') + .02, 'whoosh_down', .4), (t('you', -1) if 0 else t('on') + .30, 'bounce', .45), (27.9, 'whoosh_down', .2), (29.3, 'ping', .4)] + [(round((GO + 12 + 5.25 * i) / 24., 3), 'step', .28) for i in range(48) if GO + 12 + 5.25 * i < TOUCH_ - 8]


def sound(dst, D):
    import soundfile as sf
    SR = 48000; m = np.zeros(int(END * SR)); rd = lambda n: (lambda x: x if x.ndim < 2 else x.mean(1))(sf.read(os.path.join(D, n + '.wav'))[0])
    for t, n, g in cues(): x = rd(n); a = int(t * SR); x = x[:len(m) - a]; m[a:a + len(x)] += x * g
    c = rd('crowd_murmur'); lap = SR // 2; e = np.minimum(1, np.minimum(np.arange(len(c)), len(c) - 1 - np.arange(len(c))) / lap)
    for a in range(-lap, len(m), len(c) - lap): q0, q1 = max(a, 0), min(a + len(c), len(m)); m[q0:q1] += (c * e)[q0 - a:q1 - a] * .10
    m *= .80 / max(.3, np.abs(m).max()); sf.write(dst, np.stack([m, m], 1), SR)


if __name__ == '__main__':
    a = [q for q in sys.argv[1:] if q != 'tall']; st.sky('sunset'); os.makedirs('out/haaland1', exist_ok=True); t0 = time.time(); mode = a[0] if a else 'look'
    if mode == 'still':
        f, im = _pic(int(float(a[1]) * 24)); sys.exit(im) if isinstance(im, str) else cv2.imwrite(f'out/haaland1/still_{a[1]}.png', im[..., ::-1]); print('drawn')
    elif mode == 'words': print('\n'.join(f'{q[0]:6.2f} {q[1]:6.2f} {q[2]}' for q in WORDS)); print('start', round(X0, 1), 'go', GO, 'touch', TOUCH_, 'net', NET, 'grab', GRAB, 'sit', SIT)
    elif mode == 'big':
        with multiprocessing.get_context('fork').Pool(4) as pool: r = pool.map(_pic, [int(float(q) * 24) for q in a[1:]])
        [print(im[-900:]) for _q, im in r if isinstance(im, str)]; comp.save('out/haaland1/big.jpg', np.hstack([cv2.resize(im, (540, 960), interpolation=cv2.INTER_AREA) for _q, im in r if not isinstance(im, str)]), 90)
    else:
        with multiprocessing.get_context('fork').Pool(4) as pool:
            if mode == 'look':
                r = [float(q) for q in a[1:4]] or [0, END, .75]; F = [int(q * 24) for q in np.arange(*r)]; ims = []
                for f, im in pool.imap(_pic, F):
                    if isinstance(im, str): print(f / 24., im[-900:]); im = np.zeros((H, W, 3), np.uint8)
                    q = cv2.resize(im, (270, 480), interpolation=cv2.INTER_AREA); [cv2.putText(q, f'{f / 24.:.2f}', (8, 24), 0, .6, c, t, cv2.LINE_AA) for c, t in (((0, 0, 0), 4), ((255, 255, 0), 1))]; ims.append(q)
                n = 7
                while len(ims) % n: ims.append(ims[0] * 0)
                comp.save('out/haaland1/look.jpg', np.vstack([np.hstack(ims[i:i + n]) for i in range(0, len(ims), n)]), 90)
            else:
                pr = subprocess.Popen([FF, '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '24', '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '12', '-pix_fmt', 'yuv420p', 'out/haaland1/picture.mkv'], stdin=subprocess.PIPE); bad = 0
                for f, im in pool.imap(_pic, range(N)):
                    if isinstance(im, str): bad += 1; print(f, im[-600:], flush=True); im = np.zeros((H, W, 3), np.uint8)
                    pr.stdin.write(im.tobytes()); f % 120 or print(f'{f / 24.:.0f} s of film, {time.time() - t0:.0f} s', flush=True)
                pr.stdin.close(); pr.wait(); sound('out/haaland1/sound.wav', os.environ['SFX']); subprocess.run([FF, '-y', '-v', 'error', '-i', 'out/haaland1/picture.mkv', '-i', 'out/haaland1/sound.wav', '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-shortest', 'out/haaland1/haaland1.mp4'], check=True); print('failed', bad)
        print(f'{time.time() - t0:.0f} s')
