"""MBAPPÉ breaks the speed limit in Paris: a looping upright Short in one long camera move, a look back at you, and the run-up to the first picture.  The voice decides the timing (out/mbappe1/voice.json).
  python -m duel.mbappe1 words | look [FROM TO STEP] | big SEC SEC ... | still SEC | render | patch FROM TO         -> out/mbappe1
Real speeds, true to scale: the car does 30 km/h, he does 37.6, the ball 121.  The last sentence is spoken over the run-up to the first picture ("... because / this man is breaking the speed limit on foot")."""
import sys, os
if 'tall' not in sys.argv: sys.argv.append('tall')
import json
from duel.haaland1 import *
from duel import haaland1 as h1, haaland2 as h2, paris as pa
from duel.paris import *
from duel.kimmich import person
from duel.match import move
from duel.short3 import gk
from jj.fig_pose import P, mirror, seq, Skel, sprint, mix_pose
RED, INK_, YEL, E_ = h2.RED, h1.INK_, h1.YEL, h1.E_; DIR = 'out/mbappe1'; PI = math.pi; arrow, sm = h2.arrow, h1.sm; BLUE = '#2f8cff'

# ------------------------------------------------------------------ the words
SCRIPT = [(.05, "This man is *breaking the *speed *limit on *foot."), (2.9, "You're driving in *Paris."), (4.4, "On most streets, you can only go *30 *kilometers an *hour."), (7.8, "Kylian *Mbappé hit *37.6 at the *World *Cup."), (10.9, "In a *car, that's a *135 *euro *fine."), (13.4, "Look in your *mirror."), (14.7, "*Too *late."), (15.6, "He's already *gone."), (16.7, "And his *shot?"), (17.9, "*121 *kilometers an *hour."), (20.0, "The *goalkeeper had about *one *second."), (22.3, "That speed is only *legal on the *highway."), (24.8, "Drive like that in Paris, and you could go to *prison."), (28.3, "But he'll never get a *ticket, because")]
def _words():
    p = f'{DIR}/voice.json'
    if os.path.exists(p): d = json.load(open(p)); return [tuple(w) for w in d['words']], d['end']
    o = []
    for (t, s), nx in zip(SCRIPT, [q[0] for q in SCRIPT[1:]] + [30.0]):
        ws = s.split(); L = np.array([len(w.strip('*.,?')) + 2.5 + 3 * (w[-1] in '.,?') for w in ws]); c = np.r_[0, np.cumsum(L)] / L.sum() * (nx - t - .15); o += [(t + a, t + b, w.lstrip('*'), w[0] == '*') for w, a, b in zip(ws, c[:-1], c[1:])]
    return o, 30.1


WORDS, END = _words(); N = int(round(END * 24))
def said(w, k=0): return [a for a, _b, q, _c in WORDS if q.strip('.,?').lower() == w][k]
h1.WORDS, h1.END = WORDS, END + 1; h1.CHUNKS = h1._chunks(); n_ = sum(map(len, h1.CHUNKS)); h1.CHUNKS += [list(WORDS[n_:])] if n_ < len(WORDS) else []; R_ = lambda t: int(round(t * 24)); hit_ = h2.hit_

# ------------------------------------------------------------------ who is where
RUN, CAR_ = 37.6 / 3.6 / 24, 30. / 3.6 / 24; SHOT = 121.2 / 3.6 / 24; YM, YC = 1.0, -1.6        # metres a picture
FLASH = R_(said('speed')); YOU_ = R_(said('driving')); LIM = R_(said('30')); NAME_ = R_(said('mbappé')); NUM = R_(said('37.6')); FINE = R_(said('135')); MIR_ = R_(said('mirror')); PASS = R_(said('late') + .22); GONE = R_(said('gone')); KICK = R_(said('shot') + .30); N121 = R_(said('121')); KEEP = R_(said('goalkeeper')); GOAL = R_(said('second') + .12); CUT = R_(said('that')) - 4; HIGH_ = R_(said('highway')); DRV_ = R_(said('drive')); JAIL = R_(said('prison')) - 2; TICK = R_(said('ticket')); SO = R_(said('but')) - 5; LP = N - SO
XP = RUN * PASS; D0 = 12; RUNUP = 4.3
def mx(f):
    if f < KICK - D0: return RUN * (f - PASS) + XP
    return XK + float(np.interp(f - KICK, [-D0, -6, 0, 8, 16, 30], [-RUNUP, -1.9, 0, 1.9, 3.2, 4.2]))
XK = RUN * (KICK - D0 - PASS) + XP + RUNUP
def cx(f):
    """the car at 30 km/h; on "drive like that" it speeds up to 121, and it stands still when the bars fall"""
    x = CAR_ * (min(f, JAIL if f < SO else f) - PASS) + XP + .30; t = min(f, JAIL) - DRV_ if f < SO else 0
    if t > 0: x += (SHOT - CAR_) * (t * t / 28. if t < 14 else t - 7.)
    return x
VOL = move('ground_shot', (-60., YM), h=E_, left=False, goal=(YM, 9.), T=40, run=RUN, arc=1.2, path=[(-D0, -RUNUP, 0), (-6, -1.9, 0), (0, 0, 0), (8, 1.9, 0), (16, 3.2, 0), (30, 4.2, 0)]); DX = XK + 60.
FM = {}
def fig(n):
    if n not in FM: FM[n] = person() if n == 'person' else who('mbappe')
    return FM[n]


stride = lambda f: sprint((mx(f) - mx(KICK - D0)) / 4.4 - RUNUP / 3.1 + .15)
def him(f):
    if f < KICK - D0: return stride(f), mx(f), YM, 0., E_
    p, x, y, z, h = VOL.at(min(f - KICK, 16)); return p, mx(f), y, z, h


TOUCH_ = None
XG = XK + SHOT * (GOAL - KICK); XA = XG + 15.; Street.XE1 = XG - 20.; HIT_ = (2.15, 1.85)      # a goal stands under the Arc; the ball is in it on "second"
def ball(f):
    global TOUCH_
    if TOUCH_ is None: TOUCH_ = VOL.touch(fig('mbappe').body) + [DX, 0, 0]
    if f < KICK:                                                                                # pushed ahead, rolled after
        u = min(1., max(0., (KICK - f) / 14.)); d = V(mx(f) + 1.05 + .30 * math.sin(mx(f) / 4.4 * 2 * PI), YM - .10, .12); k = f - KICK; r = TOUCH_ + [k * .30, 0, 0]; r[2] = .12; return r * (1 - u) + d * u
    t = f - KICK; u = t / float(GOAL - KICK)
    if u < 1: return V(TOUCH_[0] + SHOT * t, TOUCH_[1] + (HIT_[0] - TOUCH_[1]) * u ** 2, .12 + (HIT_[1] - .12) * u + 4.6 * 4 * u * (1 - u))
    t = f - GOAL; return V(XG + .5 + .85 * (1 - math.exp(-t * .5)), HIT_[0] + .05, max(.13, HIT_[1] - .006 * max(0, t - 5) ** 2))


# ------------------------------------------------------------------ the camera: M him, C the car, B the ball.  Compass: 0 = in front, looking back; -90 from the right-hand side; -180 from behind
t_ = lambda f: f / 24.
K = [(t_(-LP) - .05, 'M', (.00, .06, 1.02), 9, -4, 4.3, 1560, -.03, 'M', .006),
     (t_(-LP) + .7, 'M', (.00, .05, 1.08), 7, -4, 4.0, 1620, -.02, 'M', .006),
     (0., 'M', (.00, .02, 1.14), 3, -5, 3.45, 1640, .00, 'M', .006),                            # the first picture: he runs at the speed camera
     (said('foot') - .05, 'M', (.10, .00, .98), -5, -7, 3.15, 1600, .03, 'M', .006),
     (said('driving') + .16, 'C', (.00, .60, 1.14), 17, 9, 4.6, 1560, .00, 'C', .0025),           # back along the street, past the car: you
     (said('paris') + .30, 'C', (-.14, .30, 1.13), 9, 12, 3.1, 1640, .00, 'C', .0025),
     (said('30') + .1, 'C', (-.14, .33, 1.15), 12, 11, 2.75, 1660, .00, 'C', .0025),
     (said('kylian') - .34, 'C', (-.14, .42, 1.18), 16, 10, 2.9, 1660, .00, 'C', .0025),
     (said('mbappé') + .10, 'M', (.10, -.05, 1.12), -8, -2, 4.6, 1700, .00, 'M', .003),           # past the driver's shoulder to him
     (said('37.6') + .25, 'M', (.15, .00, 1.10), -62, -5, 4.2, 1600, .05, 'M', .003),             # round him, low
     (said('world') + .12, 'M', (.40, -.30, 1.20), -132, 0, 4.1, 1560, .02, 'M', .003),           # from behind: there is the car
     (said('135') - .1, 'M', (.40, -.72, 1.24), -170, 2, 4.2, 1500, .00, 'M', .002),
     (said('look') - .10, 'M', (.50, -.86, 1.28), -181, 3, 4.1, 1500, .00, 'M', .002),
     (said('mirror') - .08, 'C', (.245, -.01, 1.45), -182, 1.6, 1.05, 2150, .00, 'R', .006),      # into the car: the mirror
     (said('too') - .12, 'C', (.245, -.01, 1.45), -181, 1.2, .98, 2480, .00, 'R', .006),
     (said('late') + .06, 'C', (-.16, .42, 1.25), -50, 3, 1.95, 1260, .00, 'D', .0025),          # round to the driver's face; he goes by behind it
     (said("he's") + .02, 'C', (-.10, .46, 1.26), -47, 3, 1.90, 1300, .00, 'D', .0025),
     (said('gone') - .02, 'M', (-.10, -.15, 1.08), -94, -1, 4.4, 1500, .02, 'M', .003),           # and out after him
     (t_(KICK) - .22, 'M', (.55, -.10, .84), -106, -4, 3.7, 1560, .04, 'M', .004),
     (t_(KICK) + .04, 'M', (.95, -.10, .78), -118, -4, 3.5, 1560, .04, 'M', .004),               # the kick
     (t_(KICK) + .42, 'B', (2.4, .02, -.10), -172, 3, 4.9, 1380, .00, 'B', .0012),               # along with the ball
     (said('121') + .9, 'B', (3.0, .00, .00), -184, 2, 5.8, 1420, -.06, 'B', .0012),
     (t_(KEEP) + .2, 'B', (3.4, .00, -.15), -179, 1, 6.4, 1500, .04, 'B', .0012),
     (t_(GOAL) - .36, 'B', (4.6, -.35, -.60), -178, 2, 7.6, 1560, .00, 'B', .0012),               # the goal comes up behind it
     (t_(GOAL) - .06, 'G', (-.3, 1.62, 1.42), -175, 1, 8.6, 1560, .01, 'G', .002),
     (t_(GOAL) + .24, 'G', (.2, 1.20, 1.32), -173, 1, 7.4, 1620, .02, 'G', .002),
     (t_(CUT), 'G', (.2, .85, 1.30), -171, 1, 6.9, 1660, .02, 'G', .002), (t_(CUT) + .3, 'G', (.2, .85, 1.30), -171, 1, 6.9, 1660, .02, 'G', .002)]
K2 = [(t_(CUT) - .05, 'C', (-.14, .30, 1.13), 13, 12, 3.3, 1640, .00, 'C', .003), (said('highway') + .1, 'C', (-.15, .33, 1.16), 9, 12, 2.7, 1660, .00, 'C', .003),      # back to you
      (t_(DRV_) + .2, 'C', (-.16, .34, 1.19), 5, 11, 2.35, 1660, .00, 'C', .003), (t_(JAIL) - .05, 'C', (-.18, .36, 1.21), 1, 9, 1.95, 1680, .00, 'C', .004), (t_(SO) + .1, 'C', (-.18, .36, 1.21), 0, 8, 1.75, 1680, .00, 'C', .004), (t_(SO) + .4, 'C', (-.18, .36, 1.21), 0, 8, 1.75, 1680, .00, 'C', .004)]
def _track(K):
    K = list(K)
    for i in range(1, len(K)):
        if K[i][0] < K[i - 1][0] + .06: print(f'camera: move {i} at {K[i][0]:.2f} s pushed to {K[i - 1][0] + .06:.2f}'); K[i] = (K[i - 1][0] + .06, *K[i][1:])
    return np.array([k[0] * 24. for k in K]), Pchip(np.array([k[0] * 24. for k in K]), np.array([[k[1] == 'M', k[1] == 'C', k[1] == 'B', k[1] == 'G', *k[2], k[3], k[4], math.log(k[5]), math.log(k[6]), k[7], k[9]] for k in K], float)), K
T1, T2 = _track(K), _track(K2)
where = lambda f: f if f < SO else f - N
def whip(f):
    """quick turns that hide the two cuts"""
    for c in (CUT, SO):
        e = f - c
        if -5 < e < 0: return -math.radians(40) * ((e + 5) / 5.) ** 2
        if 0 <= e < 6: return math.radians(40) * (1 - e / 6.) ** 2
    return 0.


def look(f):
    g = where(f); KS, KC, K = T2 if CUT <= f < SO else T1; g = float(np.clip(g, KS[0], KS[-1])); a, b, d_, e0, x, y, z, az, el, d, fo, roll, ap = KC(g); j = lambda s, q: q * (math.sin(g * .071 + s) + .6 * math.sin(g * .163 + 2 * s)); k_ = 1. if b < .5 else .35
    tg = a * V(mx(g), YM, 0) + b * V(cx(g), YC, 0) + d_ * ball(g) + e0 * V(XG, 0, 0) + [x, y, z]; az, el = math.radians(az + j(1, .25 * k_)), math.radians(el + j(2, .18 * k_)); D = math.exp(d); eye = tg + D * np.array([math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), math.sin(el)]); eye[2] = max(.12, eye[2]); yaw = whip(f)
    if yaw: v = tg - eye; c_, s_ = math.cos(yaw), math.sin(yaw); tg = eye + [v[0] * c_ - v[1] * s_, v[0] * s_ + v[1] * c_, v[2]]
    cam = Camera3D(eye, tg, math.exp(fo), roll=roll); i = int(np.clip(np.searchsorted(KS, g, 'right') - 1, 0, len(K) - 2)); e = sm(KS[i], KS[i + 1], g)
    def dist(q): p = dict(M=lambda: V(mx(g), YM, 1.3), C=lambda: V(cx(g) - .2, YC + .3, 1.2), B=lambda: ball(g), G=lambda: V(XG, 0, 1.2), R=lambda: V(cx(g) + .245, YC, 1.33), D=lambda: V(cx(g) - .3, YC + .36, 1.3))[q](); return max(.5, float(cam.cam(p)[2]))
    return cam, 1 / ((1 - e) / dist(K[i][8]) + e / dist(K[i + 1][8])), ap


# ------------------------------------------------------------------ drawn signs
def dial(im, f, t0, t1, t3, top, val, no, mph, x=W / 2, y=330, R=165, warn=.0, v0=0.):
    """a speedometer whose needle climbs to val; miles stand underneath"""
    if not t0 <= f < t3: return im
    k = out(min(1, (f - t0 + 1) / 6.), 2.) * (1 - .9 * sm(t3 - 5, t3, f)); u = ease(min(1, max(0, (f - t0 - 2) / max(1., t1 - t0 - 2)))); v = v0 + (val - v0) * u; txt = no if u > .999 else f'{v:.{1 if "." in no else 0}f}'; v += .012 * val * math.sin(f * 1.7) * (f > t1)
    c = Cel(W, H); A = lambda q: PI * 1.22 - q / top * PI * 1.44; pt = lambda a, r: np.stack([x + np.cos(a) * r * k, y - np.sin(a) * r * k], -1); full = np.linspace(0, 2 * PI, 60); c.fill(pt(full, R + 16), INK_); c.fill(pt(full, R + 8), '#ffffff'); c.fill(pt(full, R - 4), '#1d2446')
    for a, b, col in ((0, warn, '#46d07a'), (warn, 1., RED)): q = np.linspace(A(a * top), A(b * top), 24); c.fill(np.vstack([pt(q, R - 14), pt(q[::-1], R - 38)]), col)
    st_ = top / 9.; [c.line(pt(np.full(2, A(i * st_)), np.array([R - 44, R - (66 if i % 2 == 0 else 56)])), 5, '#ffffff', taper=(0, 0)) for i in range(10)]
    a = A(v); tip = pt(np.array([a]), R - 34)[0]; bs = pt(np.array([a + PI / 2, a - PI / 2]), 11); c.fill(np.array([tip, bs[0], bs[1]]), RED); c.fill(pt(full, 17), '#ffffff'); im = comp.over(im, c.layer()); im = word(im, txt, x, y + 84 * k, 112 * k, '#ffffff', INK_, 9); im = word(im, 'KM/H', x, y + 190 * k, 76 * k, YEL, INK_, 9)
    return pop(im, mph, x, y + 268, 62, f - t1 - 4, '#ffffff', 0) if f >= t1 + 4 and f < t3 - 5 else im


def roundsign(im, no, x, y, t, R=150, label=None, out_=99, col='#ffffff'):
    """a limit sign that lands in the picture"""
    if t < 0 or t > out_: return im
    k = (1.5 - .5 * min(1, t / 5.)) * min(1., (t + 1) / 3.) * (1 - .95 * sm(out_ - 5, out_, t)); a = np.linspace(0, 2 * PI, 60); c = Cel(W, H); d = lambda r, cl: c.fill(np.c_[x + r * k * np.cos(a), y + r * k * np.sin(a)], cl); d(R + 15, INK_); d(R + 7, '#ffffff'); d(R, '#e0202c'); d(R * .74, '#ffffff'); im = comp.over(im, c.layer()); im = word(im, no, x, y, (R * .86 if len(no) < 3 else R * .66) * k, INK_, '#ffffff', 1)
    return pop(im, label, x, y + R + 62, 70, t - 3, col, 0) if label and 3 <= t < out_ - 5 else im


def finder(im, a, f):
    """what the speed camera sees: four corners, a red dot"""
    if a <= 0: return im
    c = Cel(W, H); x0, x1, y0, y1, L = 84, W - 84, 190, 1240, 120
    for w, col in ((22, INK_), (11, '#ffffff')):
        for px_, py_, sx, sy in ((x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)): c.line(np.array([(px_ + sx * L, py_), (px_, py_), (px_, py_ + sy * L)], float), w, col, taper=(0, 0), press=0)
    b = np.linspace(0, 2 * PI, 30); (f // 8) % 2 or [c.fill(np.c_[x1 - 62 + r * np.cos(b), y0 + 62 + r * np.sin(b)], cl) for r, cl in ((22, INK_), (15, RED))]; return comp.over(im, c.layer() * a)


def ticket(im, x, y, t, out_, low, size=56, head='TICKET'):
    """a speeding ticket"""
    if t < 0 or t > out_: return im
    k = 1.12 * out(min(1, (t + 1) / 6.), 2.4) * (1 - .95 * sm(out_ - 5, out_, t)); an = -.10 + .02 * math.sin(t * .3); R = np.array([[math.cos(an), -math.sin(an)], [math.sin(an), math.cos(an)]]); T = lambda q: (np.asarray(q, float) * k) @ R.T + [x, y]; c = Cel(W, H); z = np.array([(-150, -190), (150, -190), (150, 176)] + [(150 - 25 * i, 190 if i % 2 else 168) for i in range(1, 12)] + [(-150, 176)], float); c.fill(T(z * 1.05), INK_); c.fill(T(z), '#fffaf0'); c.fill(T(pa._box(-150, 150, -190, -118)), RED)
    for yy, w in ((-20, 110), (10, 80)): c.fill(T(pa._box(-112, -112 + 2 * w, yy, yy + 10)), '#c9c4d4')
    im = comp.over(im, c.layer()); deg = -math.degrees(an); p = lambda a, b: T([(a, b)])[0]; im = word(im, head, *p(0, -154), 58 * k, '#ffffff', INK_, 5, rot=deg); im = word(im, '37.6 KM/H', *p(0, -66), 50 * k, INK_, '#fffaf0', 1, rot=deg); q = (1.6 - .6 * min(1, max(0, t - 5) / 4.)) * (t >= 5); return word(im, low, *p(0, 92), size * k * max(q, .01), RED, '#fffaf0', 2, rot=deg) if t >= 5 else im


def stopwatch(im, t, n, x=W / 2, y=345, R=150):
    """one second runs off"""
    if t < 0: return im
    k = out(min(1, (t + 1) / 5.), 2.); u = min(1., max(0., t / float(n))); a = np.linspace(0, 2 * PI, 60); c = Cel(W, H); d = lambda r, cl, xx=x, yy=y: c.fill(np.c_[xx + r * k * np.cos(a), yy + r * k * np.sin(a)], cl); c.fill(np.array([(x - 30 * k, y - (R + 60) * k), (x + 30 * k, y - (R + 60) * k), (x + 30 * k, y - R * k), (x - 30 * k, y - R * k)]), INK_); d(R + 16, INK_); d(R + 8, '#ffffff'); d(R - 4, '#1d2446'); b = np.linspace(-PI / 2, -PI / 2 + 2 * PI * u, 50)
    if u > .01: c.fill(np.vstack([np.c_[x + (R - 14) * k * np.cos(b), y + (R - 14) * k * np.sin(b)], [(x, y)]]), RED)
    d(R * .62, '#1d2446'); im = comp.over(im, c.layer()); im = word(im, f'{u:.1f}', x, y - 8, 104 * k, '#ffffff', INK_, 8); return word(im, 'SECOND', x, y + R + 50, 66 * k, YEL, INK_, 9)


def bars(im, t):
    """prison bars fall in front of you"""
    if t < -3: return im
    u = min(1., (t + 4) / 4.); dy = -H * (1 - u ** 2) - 34 * math.exp(-max(0, t) * .35) * abs(math.sin(max(0, t) * .9)); c = Cel(W, H)
    for yy in (150, 1500): c.fill(np.array([(-20, yy - 34 + dy), (W + 20, yy - 34 + dy), (W + 20, yy + 34 + dy), (-20, yy + 34 + dy)]), INK_); c.fill(np.array([(-20, yy - 24 + dy), (W + 20, yy - 24 + dy), (W + 20, yy + 24 + dy), (-20, yy + 24 + dy)]), '#5d5a78'); c.fill(np.array([(-20, yy - 24 + dy), (W + 20, yy - 24 + dy), (W + 20, yy - 10 + dy), (-20, yy - 10 + dy)]), '#a5a2c0')
    for i in range(6):
        x = 90 + i * 180.; q = lambda a, b: np.array([(x + a, -40 + dy), (x + b, -40 + dy), (x + b, H + 40 + dy), (x + a, H + 40 + dy)]); c.fill(q(-32, 32), INK_); c.fill(q(-22, 22), '#6b6888'); c.fill(q(-14, -3), '#c3c0dc'); c.fill(q(12, 22), '#3f3c58')
    return comp.over(im, c.layer())


# ------------------------------------------------------------------ faces and the driver
def driver(s, f, p):
    """you: eyes on the road, up to the mirror, and after him"""
    y = lambda a, b, q=f: sm(a, b, q); up = y(MIR_ - 8, MIR_, p) * (1 - y(PASS + 7, PASS + 12, p)); ya = float(np.interp(p, [PASS + 7, PASS + 13, PASS + 22, PASS + 34], [0, 58, 40, 6])); q = seat(fig('person'), hed=(4 * up, 0, ya * .62 - 14 * up), nck=(2, 0, ya * .38), cst=(6, 0, .12 * ya))
    if p >= CUT: q = seat(fig('person'), hed=(2, 0, 2 * math.sin(p * .2)), cst=(6 - 5 * y(JAIL - 3, JAIL + 3), 0, 0)); s.fighter(fig('person'), q, cx(f) + DRV[0], YC + DRV[1], .012 * math.sin(f * .9), E_, **(dict(mood='nervous') if p < DRV_ + 6 else dict(mood='surprised') if p < JAIL - 2 else dict(mood='scared'))); return
    e = dict(mood='calm') if p < YOU_ + 4 else dict(mood='grin') if p < LIM else dict(mood='calm') if p < MIR_ - 6 else dict(mood='surprised', look=(-.3, .5)) if p < PASS - 14 else dict(mood='surprised', look=(-.2, .4)) if p < PASS + 3 else dict(mood='shocked'); s.fighter(fig('person'), q, cx(f) + DRV[0], YC + DRV[1], .012 * math.sin(f * .9), E_, **e)


def face_m(p):
    if p < -14: return dict(mood='grin')
    if p < YOU_: return dict(mood='determined')
    if p < MIR_ - 6: return dict(mood='determined')
    if p < GONE + 6: return dict(mood='grin')
    return dict(mood='determined') if p < KICK else dict(mood='shout')


def goal_(s, g):
    """the goal under the Arc and its keeper; both are drawn with their own origin on the goal line"""
    cam = s.cam; z = float(cam.cam(V(XG, 0, 1.2))[2])
    if not 1. < z < 170: return
    keep = cam.eye; cam.eye = keep - [XG, 0, 0]; h = g - GOAL
    try: s.goal(0, HIT_, .8 * math.sin(min(1, h / 3.) * PI / 2) * math.exp(-max(0, h - 3) * .06) if h > 0 else 0); z < 75 and gk(s, h1.GK, min(h + 21, 7 + 44), 7, lambda t: ball(GOAL - 21 + t) - [XG, 0, 0], .0, 1, short=.22)
    finally: cam.eye = keep


SIGN = mx(FLASH) + 3.3 - 9.2                                                                     # the 30 sign behind him when the camera flashes
def world(cam, f, g, p, a=None, b=None, n=4):
    s = Street(cam, p, a, b, n=n); back = cam.R[2][0] < .25
    if back: eiffel(s, cam.eye[0] - 800.)
    if cam.R[2][0] > -.25: arc(s, XA)
    lo, hi = (cam.eye[0] - 110, cam.eye[0] + 6) if cam.R[2][0] < -.5 else (cam.eye[0] - 6, min(Street.XE1 - 3, cam.eye[0] + 110)) if cam.R[2][0] > .5 else (cam.eye[0] - 40, min(Street.XE1 - 3, cam.eye[0] + 40)); s.noshade = KICK + 4 < g < CUT; furnish(s, lo, hi)
    for x in (SIGN, SIGN - 46.8, SIGN + 46.8, SIGN + 93.6): sign30(s, x, ROAD + .45)
    for x in np.arange(SIGN + 20, Street.XE1 - 10, 46.8): sign30(s, x, -ROAD - .45, True)
    return s


def picture(f):
    g = where(f); last = CUT <= f < SO; p = int(math.floor(g / 2.) * 2); cam, zf, ap = look(f); lo, hi = [(0, CUT), (CUT, SO), (SO, N + 9)][(f >= CUT) + (f >= SO)]; lim = lambda q: min(max(q, lo), hi - .01); a, b = look(lim(f - .28))[0], look(lim(f + .28))[0]; s = world(cam, f, g, p, a, b); near = lambda x, y, r=.55: math.hypot(cam.eye[0] - x, cam.eye[1] - y) > r
    hx_ = mx(g); xc = cx(g)
    if not last:
        hp, _x, hy, hz, hh = him(p); goal_(s, g)
        if MIR_ - 10 < p < GONE + 8 and g < KICK: hp = h1.watch(hp, hx_, hy, hz, hh, (xc - .3, YC + .36, 1.35), .8)
        if near(hx_, hy) and -1 < cam.cam(V(hx_, hy, 1.))[2] < 60: s.fighter(fig('mbappe'), hp, hx_, hy, hz, hh, **face_m(p))
        if near(ball(g)[0], ball(g)[1], .7): s.ball(ball(g), ball(g)[0] * 8 if g < KICK else min(g, GOAL) * .55, front=.35 if -1 <= g - KICK < 4 else 0.)
        if g > KICK: pts = [ball(q) for q in np.linspace(min(g, GOAL), max(KICK, min(g, GOAL) - 7), 12)]; s.items.append((float(cam.cam(ball(g))[2]) + .1, trail(cam, pts, .22, ('#1c4fb0', '#8fd0ff', '#ffffff'), .9 * max(0., 1 - max(0, g - GOAL) / 6.))))
        dust(s, XK, YM, (g - KICK) / 24., 26, 4, 1.2, 1.0)
    if -2.4 < float(cam.cam(V(xc, YC, .8))[2]) < 70: cab(s, xc, YC, g, lambda q: driver(q, g, p), mirror_view(f, g, p) if R_(said('look')) - 2 < g < PASS + 4 else None)
    s.lens(zf, ap); im = s.render()
    sp = float(np.interp(g, [DRV_ + 2, DRV_ + 16, JAIL - 2, JAIL], [0, .36, .36, 0])) if last else float(np.interp(g, [-LP, -LP + 6, said('foot') * 24, YOU_ + 6, NAME_, NAME_ + 8, MIR_ - 20, MIR_ - 8, GONE, GONE + 6, KICK, KICK + 8, GOAL - 6, GOAL + 3], [.18, .20, .20, .0, .0, .26, .26, 0, 0, .20, .20, .42, .42, 0]))
    if sp > .02: im = speed(im, p + 900, sp, 22)
    if not last:
        im = finder(im, 1 - sm(said('foot') * 24 + 2, said('foot') * 24 + 8, g), int(g) + 800); t = g - FLASH                 # what the speed camera sees
        if 0 <= t < 10: im = im + (1 - im) * .88 * math.exp(-t * .42)
        if t >= 1 and g < YOU_ - 8: im = pop(im, 'TOO FAST!', W / 2, 392, 138, t - 1, RED, -4, fade=YOU_ - 16 - FLASH)
        t = g - YOU_ - 5
        if t >= 0 and g < LIM - 3: q = px(cam, V(xc + DRV[0], YC + DRV[1], 1.50)); im = arrow(im, q + [-170, -330], q + [-20, -40], t, 'YOU', BLUE, -.22, 128, dy=-56)
        im = roundsign(im, '30', 742, 372, g - LIM, 150, '19 MPH', NAME_ - 2 - LIM); t = g - NAME_ - 3
        if t >= 0 and g < NUM - 2: q = px(cam, V(hx_, YM, 1.84)); im = arrow(im, q + [-60, -290], q + [0, -30], t, 'MBAPPÉ', RED, -.18, 124, dy=-56)
        im = dial(im, g, NUM - 2, NUM + 14, FINE - 6, 45., 37.6, '37.6', '23 MPH', warn=30 / 45.); im = ticket(im, 760, 420, g - FINE + 6, MIR_ - 14 - FINE + 6, '€135', 104, 'FINE'); t = g - MIR_ - 2
        if t >= 0 and g < PASS - 9: q = px(cam, V(xc + .245, YC, 1.51)); im = arrow(im, np.array([q[0] - 10, 440.]), q + [0, -44], t, 'HIM', RED, .16, 128, dy=-60)
        t = g - GONE - 5
        if t >= 0 and g < KICK - 12: q = px(cam, V(hx_, YM, 1.84)); im = arrow(im, q + [150, -270], q + [14, -28], t, 'GONE', RED, .18, 124, dy=-58)
        t = g - KICK
        if 0 <= t < 8: q = px(cam, ball(KICK)); im = burst(im, q[0], q[1], 200, 80, '#fff6da', 3, 11, .9 * (1 - t / 8.))
        im = dial(im, g, N121 - 4, N121 + 16, KEEP - 1, 160., 121., '121', '75 MPH', warn=30 / 160.); im = stopwatch(im, g - KEEP - 1, max(6, GOAL - KEEP - 1)); t = g - GOAL
        if 0 <= t < 9: q = px(cam, ball(GOAL)); im = burst(im, q[0], q[1], 210, 80, '#fff6da', 3, 12, .9 * (1 - t / 9.))
    else:
        t = g - JAIL; t2 = t + 18                                                                   # a police light, then the bars
        if t2 > 0: u = .5 + .5 * math.sin(g * .9); w = np.clip(np.abs(np.linspace(-1, 1, W)) - .25, 0, 1)[None, :, None] * .55 * min(1, t2 / 10.); im = im * (1 - w * .6) + (rgb('#ff2b38') * u + rgb('#2f6bff') * (1 - u)) * w * .75
        if CUT + 5 <= g < HIGH_ - 4: im = pop(im, '121 KM/H', W / 2, 372, 142, g - CUT - 5, YEL, -3, fade=HIGH_ - 10 - CUT - 5)
        im = roundsign(im, '130', W / 2, 352, g - HIGH_ + 3, 150, 'HIGHWAY LIMIT', DRV_ - HIGH_ + 4); im = dial(im, g, DRV_ + 3, DRV_ + 17, JAIL - 1, 160., 121., '121', '75 MPH', warn=30 / 160., v0=30.); im = bars(im, t)
    t = f - TICK + 8
    if t >= 0: im = ticket(im, 800, 470, t, N - 3 - TICK + 8, 'PLATE: ?')
    t = f - R_(said('never'))
    if t >= 0 and f < N - 7: q = px(cam, V(hx_ + .1, YM - .25, 1.22)); im = arrow(im, np.array([318., 430.]), q + [-22, -26], t, 'NO PLATE', RED, .14, 92, dy=-56)
    im = shot_move(im, f, .6 + hit_(g, KICK, 15) * (not last) + hit_(g, GOAL, 16) * (not last) + hit_(g, FLASH, 7) + hit_(g, PASS, 5) + hit_(f, JAIL, 20) * last + (2.0 if KICK + 6 < g < GOAL and not last else 0), 1.03, seed=4)
    for c in (CUT, SO):
        e = f - c
        if -5 <= e < 7: a, b = look(max(f - .5, c) if e >= 0 else f - .5)[0], look(f + .5 if e >= 0 else min(f + .5, c - .01))[0]; P_ = cam.eye + cam.R[2] * 16; im = h2.smear(im, (px(b, P_) - px(a, P_)) * 1.1)
    return captions(im, f)


def mirror_view(f, g, p):
    """what the mirror shows: the street behind, and him"""
    o = V(cx(g) + .245, YC, 1.455); m = V(mx(g), YM, 1.42); d = m - o; cam = Camera3D(o, o + [d[0], d[1] * .90, d[2] * .8], 1650.); keep = s_f = None; s = Street(cam, p, n=3); eiffel(s, cam.eye[0] - 800.); furnish(s, cam.eye[0] - 70, cam.eye[0]); hp, _x, hy, hz, hh = him(p); hp = h1.watch(hp, mx(g), hy, hz, hh, tuple(o), .8); s.fighter(fig('mbappe'), hp, mx(g), hy, hz, hh, **face_m(p)); im = s.render(); return np.clip(im * .96 + .03, 0, 1.1)


def _pic(f):
    cv2.setNumThreads(1)
    try: return f, comp.to8(comp.finish(np.asarray(picture(f), f32), f, bloom=.20, vig=.11, grain=.004, soft=.07), f)
    except Exception: import traceback; return f, traceback.format_exc()


if __name__ == '__main__':
    from duel import mbappe1 as me
    if 'words' in sys.argv: print('\n'.join(f'{q[0]:6.2f} {q[1]:6.2f} {q[2]}' for q in me.WORDS)); print({k: round(getattr(me, k) / 24., 2) for k in ('FLASH', 'YOU_', 'LIM', 'NAME_', 'NUM', 'MIR_', 'PASS', 'GONE', 'KICK', 'N121', 'KEEP', 'GOAL', 'CUT', 'HIGH_', 'DRV_', 'JAIL', 'SO', 'TICK', 'N')}, 'kick at', round(me.XK, 1), 'goal at', round(me.XG, 1)); sys.exit()
    os.makedirs(DIR, exist_ok=True); pa.day(); h2._pic, h2.DIR, h2.END, h2.N = me._pic, me.DIR, me.END, me.N; h2.main()                       # the same look / big / render / patch as haaland2
