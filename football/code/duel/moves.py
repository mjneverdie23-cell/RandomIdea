"""MOVES: how footballers score, as reusable movement.  Every move is a run-up, key poses timed from the touch (frame 0), a path for the body and a ball.
Any figure can play any move:  pose, x, y, z, heading = MOVES['header'].at(df)          df = frames before (-) / after (+) the touch
  python -m duel.moves poses | sheet | render [names] | sprites | poster"""
import os, sys, math, time, subprocess, json
from PIL import Image, ImageDraw, ImageFont
from duel.goal import *
from jj.fig_pose import mirror, Skel
from duel.players import haaland, mbappe, messi, ALL
from duel.ronaldo import ronaldo, rival, keeper
from duel import strike
G = .0075                                                      # fall per frame squared, a little floaty
_a = lambda L, R, el=(1, -.4, -.2), er=(1, -.4, -.2), g='relax': dict(hL=L, hR=R, eL=el, eR=er, gL=g, gR=g)
B0 = P(lead='root')
# ---- right-footed strikes
WIND = P(B0, root=(-.03, .02, -.045), pel=(4, -8, -30), wst=(-4, 0, 6), cst=(-6, 2, 18), nck=(14, 0, 4), hed=(10, 0, 4), **_a((.86, -.10, .16), (.40, -.55, -.42), g='open'), fL=(.07, .12, .043), fR=(.10, -.40, .40), kL=(.1, 1, 0), kR=(.25, .7, -.6), tL=(8, 0, 0), tR=(6, -95, 0))
WHIP = P(B0, root=(-.03, .05, -.060), pel=(2, -12, -6), wst=(6, 0, -2), cst=(8, 4, 0), nck=(12, 0, 2), hed=(12, 0, 2), **_a((.74, .30, .02), (.46, -.42, -.40), g='open'), fL=(.07, .08, .043), fR=(.05, -.10, .24), kL=(.1, 1, 0), kR=(.2, 1, .1), tL=(8, 0, 0), tR=(6, -70, 0))
TOUCH = P(B0, root=(-.03, .04, -.045), pel=(-6, -12, 14), wst=(8, 0, -8), cst=(12, 4, -14), nck=(8, 0, 0), hed=(8, 0, 2), **_a((.52, .60, -.06), (.50, -.50, -.30), g='open'), fL=(.07, .02, .043), fR=(.01, .27, .095), kL=(.1, 1, 0), kR=(.15, 1, .3), tL=(8, 0, 0), tR=(4, -48, 0))
HIGH = P(B0, root=(-.02, .06, .0), pel=(-20, -10, 30), wst=(8, 0, -12), cst=(14, 4, -22), nck=(0, 0, -4), hed=(2, 0, -2), **_a((.16, .74, .12), (.56, -.60, -.24), g='open'), fL=(.07, .0, .060), fR=(-.12, .52, .66), kL=(.1, 1, 0), kR=(.1, .6, 1), tL=(8, -14, 0), tR=(0, 20, 0))
LOWF = P(B0, root=(-.02, .08, -.05), pel=(10, -8, 26), wst=(12, 0, -10), cst=(12, 4, -18), nck=(-8, 0, 0), hed=(-4, 0, 0), **_a((.22, .70, -.12), (.56, -.58, -.30), g='open'), fL=(.07, -.02, .043), fR=(-.09, .47, .26), kL=(.1, 1, 0), kR=(.1, 1, .6), tL=(8, 0, 0), tR=(-4, -18, 0))
SWIND = P(WIND, fR=(.15, -.28, .22), tR=(62, -30, 0), pel=(6, -6, -22)); STOUCH = P(TOUCH, fR=(.03, .20, .085), kR=(.6, 1, .1), tR=(78, 4, 0), pel=(2, -6, -4), cst=(8, 2, -2)); SFOL = P(LOWF, fR=(-.03, .42, .22), kR=(.5, 1, .3), tR=(66, 12, 0), pel=(2, -6, 14), cst=(6, 2, -10))
CTOUCH = P(TOUCH, root=(-.03, .0, -.05), pel=(-14, -8, 8), cst=(4, 2, -8), fR=(.01, .24, .060), tR=(4, -6, 0)); CFOL = P(HIGH, root=(-.03, -.02, -.02), pel=(-20, -8, 16), cst=(8, 2, -12), fR=(-.02, .38, .30), kR=(.1, 1, .7), tR=(0, 26, 0), **_a((.70, .30, .16), (.66, -.20, .06), g='open'))
KWIND = P(WIND, pel=(6, -22, -34), cst=(-2, -6, 22), root=(-.07, .02, -.05)); KTOUCH = P(TOUCH, pel=(-4, -26, 10), cst=(10, 0, -10), root=(-.09, .03, -.05), fR=(.06, .27, .090), tR=(40, -30, 0)); KFOL = P(HIGH, pel=(-10, -22, 44), cst=(8, -4, -26), root=(-.07, .05, -.01), fR=(-.30, .40, .46), tR=(30, 6, 0))
VWIND = P(B0, root=(-.05, 0, -.03), pel=(-4, -26, -34), wst=(4, 2, 6), cst=(4, 6, 20), nck=(4, 8, 10), hed=(2, 6, 8), **_a((.84, .10, .22), (.60, -.45, -.10), g='open'), fL=(.05, .04, .043), fR=(.36, -.28, .42), kL=(.1, 1, 0), kR=(1, .5, .2), tL=(20, 0, 0), tR=(30, -60, 0))
VTOUCH = P(B0, root=(-.09, -.02, -.02), pel=(-10, -48, 30), wst=(4, 8, -6), cst=(8, 14, -14), nck=(2, 16, -6), hed=(0, 12, -8), **_a((.52, .50, .40), (.66, -.44, .10), g='open'), fL=(.05, .0, .050), fR=(.24, .42, .50), kL=(.1, 1, 0), kR=(.9, .5, .8), tL=(26, 0, 0), tR=(10, -52, 0))
VFOL = P(B0, root=(-.07, .0, -.03), pel=(2, -30, 82), wst=(4, 4, 6), cst=(8, 8, 4), nck=(-2, 8, -30), hed=(-2, 6, -26), **_a((.40, .50, .10), (.62, -.40, .06), g='open'), fL=(.05, .0, .050), fR=(-.38, .34, .38), kL=(.1, 1, 0), kR=(-.2, 1, .7), tL=(-20, 0, 0), tR=(-20, -40, 0))
HWIND = P(B0, root=(0, .0, -.05), pel=(10, 0, 0), wst=(4, 0, 0), cst=(4, 0, 0), nck=(4, 0, 0), hed=(6, 0, 0), **_a((.40, .42, -.36), (.40, -.40, -.50), g='fist'), fL=(.07, .16, .043), fR=(.07, -.20, .10), kR=(.1, 1, -.3), tR=(4, -40, 0))
HTOUCH = P(B0, root=(0, -.04, -.05), pel=(12, 4, 24), wst=(6, 0, 6), cst=(8, 0, 6), nck=(-4, 0, -14), hed=(6, 0, -14), **_a((.56, .34, -.30), (.52, .10, -.44), g='relax'), fL=(.08, .10, .043), fR=(-.02, -.25, .10), kL=(.1, 1, 0), kR=(.1, 1, -.2), tL=(8, 0, 0), tR=(0, -20, 0)); HFOL = P(HTOUCH, fR=(-.05, -.40, .30), pel=(20, 4, 18), tR=(0, -60, 0))
# ---- in the air
GATHER = P(B0, root=(0, .0, -.17), pel=(26, 0, 0), wst=(14, 0, 0), cst=(8, 0, 0), nck=(-20, 0, 0), hed=(-20, 0, 0), **_a((.34, -.62, -.36), (.34, -.62, -.36), (.6, -1, .2), (.6, -1, .2), 'fist'), fL=(.09, .10, .043), fR=(.09, -.06, .050))
ARCH = P(B0, root=(0, 0, .02), pel=(-10, 0, 0), wst=(-14, 0, 0), cst=(-18, 0, 0), nck=(-8, 0, 0), hed=(-10, 0, 0), **_a((.62, .40, .34), (.62, .40, .34), (1, -.2, -.6), (1, -.2, -.6), 'fist'), fL=(.09, -.22, .22), fR=(.09, -.30, .30), kL=(.2, 1, -.3), kR=(.2, 1, -.4), tL=(6, -70, 0), tR=(6, -80, 0))
NOD = P(B0, root=(0, 0, .02), pel=(18, 0, 0), wst=(16, 0, 0), cst=(16, 0, 0), nck=(12, 0, 0), hed=(4, 0, 0), **_a((.56, -.44, -.10), (.56, -.44, -.10), (.8, -.8, .4), (.8, -.8, .4), 'fist'), fL=(.09, .16, .12), fR=(.09, .05, .10), kL=(.2, 1, .1), kR=(.2, 1, 0), tL=(6, -40, 0), tR=(6, -50, 0))
LAND = P(GATHER, root=(0, .0, -.11), pel=(16, 0, 0), nck=(-12, 0, 0), hed=(-12, 0, 0), **_a((.60, .20, -.30), (.60, .20, -.30), g='open'))
LAUNCH = P(B0, root=(0, .02, -.10), pel=(48, 0, 0), wst=(8, 0, 0), cst=(4, 0, 0), nck=(-24, 0, 0), hed=(-20, 0, 0), **_a((.40, .60, -.10), (.40, .30, -.40), g='open'), fL=(.08, -.40, .10), fR=(.08, -.10, .20), kL=(.1, 1, -.4), kR=(.2, 1, .1), tL=(4, -60, 0), tR=(4, -40, 0))
FLAT = P(B0, root=(0, .02, -.13), pel=(80, 0, 0), wst=(2, 0, 0), cst=(-6, 0, 0), nck=(-22, 0, 0), hed=(-26, 0, 0), **_a((.66, .34, -.34), (.66, .34, -.34), (1, -.6, .3), (1, -.6, .3), 'open'), fL=(.10, -.46, .50), fR=(.06, -.42, .62), kL=(.1, .3, -1), kR=(.1, .3, -1), tL=(4, -100, 0), tR=(4, -110, 0))
BELLY = P(FLAT, root=(0, .02, -.450), pel=(88, 0, 0), cst=(-14, 0, 0), nck=(-24, 0, 0), hed=(-22, 0, 0), **_a((.50, .52, -.10), (.50, .52, -.10), (1, -.4, .3), (1, -.4, .3), 'open'), fL=(.10, -.47, .06), fR=(.08, -.42, .20), tL=(4, -95, 0), tR=(4, -120, 0))
LEAN = P(B0, root=(0, -.02, -.02), pel=(-34, 0, 0), wst=(-4, 0, 0), cst=(2, 0, 0), nck=(16, 0, 0), hed=(14, 0, 0), **_a((.62, .36, .36), (.62, .36, .36), g='open'), fL=(.08, .38, .46), fR=(.08, .06, .043), kL=(.1, .8, 1), kR=(.1, 1, 0), tL=(4, -10, 0), tR=(4, -10, 0))
SCISS = P(B0, root=(0, 0, .10), pel=(-84, 0, 0), wst=(4, 0, 0), cst=(10, 0, 0), nck=(24, 0, 0), hed=(18, 0, 0), **_a((.78, -.26, -.24), (.78, -.26, -.24), (.6, 0, 1), (.6, 0, 1), 'open'), fL=(.08, .22, 1.04), fR=(.08, .34, .52), kL=(.1, .6, 1), kR=(.2, .7, .8), tL=(4, 60, 0), tR=(4, 10, 0))
OVER = P(B0, root=(0, 0, .14), pel=(-98, 0, 0), wst=(2, 0, 0), cst=(8, 0, 0), nck=(16, 0, 0), hed=(10, 0, 0), **_a((.74, -.20, -.52), (.74, -.20, -.52), (.6, 0, 1), (.6, 0, 1), 'open'), fL=(.09, .40, .66), fR=(.03, .02, 1.14), kL=(.2, .7, .9), kR=(.1, .9, .4), tL=(4, 10, 0), tR=(0, 62, 0))
BACK = P(B0, root=(0, 0, -.440), pel=(-86, 0, 0), wst=(10, 0, 0), cst=(12, 0, 0), nck=(22, 0, 0), hed=(12, 0, 0), **_a((.80, -.10, -.18), (.80, -.10, -.18), (.6, .4, 1), (.6, .4, 1), 'open'), fL=(.11, .36, .14), fR=(.09, .30, .36), kL=(.2, .4, 1), kR=(.2, .5, 1), tL=(4, 20, 0), tR=(4, 30, 0))
READYUP = P(B0, root=(0, 0, -.05), pel=(6, 0, 0), nck=(-12, 0, 0), hed=(-14, 0, 0), **_a((.46, .30, -.40), (.46, .10, -.50), g='open'), fL=(.09, .06, .043), fR=(.09, -.08, .043))


# the keeper after the dive: down on the side, arms still out
LY = P(DIVE, root=(.10, 0, -.415), pel=(4, 86, 0), wst=(-2, 4, 0), cst=(-2, 2, 0), nck=(-4, -8, 0), hL=(-.72, .30, .16), hR=(.80, .22, -.10), fL=(.52, .02, .16), fR=(-.46, .16, .06))


class Move:
    """keys: (df, pose, ease); path: (df, forward, up) in metres along the heading, 0,0 at the touch; run: metres a frame before the first key"""
    def __init__(s, title, who, foot, keys, path, run=.24, at=(-12., 0.), aim=0., h=None, goal=(2.6, 1.9), arc=.4, bend=0., T=16, inn=('still',), moods=('firm', 'shout'), cam=(1.5, -4.7, 1.0, 1.05, 1500), kp='dive', left=False, slip=0., n=(22, 12), back=0):
        s.__dict__.update(locals()); del s.__dict__['s']; s.keys = [(d, mirror(p) if left and p else p, e) for d, p, e in keys]; s.side = ('L' if left else 'R') if foot == 'foot' else None; d = np.array([0 - at[0], goal[0] * .6 - at[1]]); s.h = (-math.atan2(d[0], d[1]) if h is None else h) + (PI if back else 0) + slip * (-1 if left else 1); s.hit = None

    def at(s, df):
        d0 = s.keys[0][0]; fw = np.interp(df, [p[0] for p in s.path], [p[1] for p in s.path]); up = np.interp(df, [p[0] for p in s.path], [p[2] for p in s.path]); p0 = s.path[0]
        if df < p0[0]: fw = p0[1] - s.run * (p0[0] - df); up = p0[2]
        if len(s.air()) and s.air()[0] < df < s.air()[1]: a, b = s.air()[:2]; u = (df - a) / (b - a); up = max(up, s.air()[2] * 4 * u * (1 - u))
        cyc = lambda q: (lambda S: mirror(S) if s.left else S)(sprint((p0[1] - s.run * (p0[0] - q)) / 3.1 + .15)); pose = (cyc(df) if s.run > .05 else s.keys[0][1]) if df <= d0 else seq(df, [(d0, cyc(d0) if s.run > .05 else s.keys[0][1], s.keys[0][2])] + s.keys[1:])
        x, y = s.pos[0] - math.sin(s.h) * fw, s.pos[1] + math.cos(s.h) * fw
        if s.side and pose and df > d0:                                                       # legs at most 80 degrees apart, toes up after the touch, eyes on the ball
            g = np.array([-x, s.goal[0] - y]); a = math.atan2(-g[0], g[1]) - s.h; a = float(np.clip(math.atan2(math.sin(a), math.cos(a)), -.9, .9)); go = float(np.clip(df / 4., 0, 1)) * float(np.clip((22 - df) / 6., 0, 1)); up_ = (s.goal[1] - 1.6 + s.arc) / max(4., float(np.hypot(*g)))
            pose = strike.tidy(pose, s.side, 0 if s.back else float(np.clip((df - 1) / 3., 0, 1)), None if s.back else (-math.sin(a), math.cos(a), up_), go, keep_kick=s.over)
        return pose, x, y, float(up), s.h

    def air(s): return s.__dict__.get('jump', ())
    pos = property(lambda s: s.__dict__['at0'])

    def touch(s, body):
        """where the ball is met: read from the skeleton, so foot (or forehead) and ball really touch"""
        pose, x, y, z, h = s.at(0); k = Skel(body, pose, x, y, z, h)
        if s.side: q = k.an[s.side] + k.Rfoot[s.side] @ np.array([0, .11 * k.H / 1.83, -.02]) + np.array([-math.sin(h), math.cos(h), 0]) * (.10 if not s.back else -.14) * (0 if s.__dict__.get('over') else 1) + ([0, 0, .12] if s.__dict__.get('over') else [0, 0, 0])
        else: q = k.head + k.Rh @ np.array([0, k.u * .82 + .10, k.u * .45])
        if s.inn[0] in ('still', 'roll'): q[2] = .125
        return q


def M(title, *a, jump=(), over=False, **k): m = Move(title, *a, **k); m.__dict__.update(at0=np.array(k.get('at', (-12., 0.)), float), jump=jump, over=over); m.__dict__.pop('at', None); return m


RUN3 = [(-12, 0, 'io'), (-6, WIND, 'in'), (-2, WHIP, 'lin'), (0, TOUCH, 'out')]
MOVES = dict(
    long_shot=M('LONG SHOT', 'ronaldo', 'foot', RUN3 + [(6, HIGH, 'io'), (16, LAND, 'hold')], [(-6, -.55, 0), (0, 0, 0), (8, .45, 0), (16, .75, 0)], at=(-27., 3.), goal=(-2.9, 2.05), arc=.9, T=18),
    ground_shot=M('GROUND SHOT', 'mbappe', 'foot', RUN3 + [(5, LOWF, 'io'), (16, READYUP, 'hold')], [(-6, -.62, 0), (0, 0, 0), (8, .6, 0), (16, .95, 0)], run=.28, at=(-17., -2.), goal=(3.0, .14), arc=0., T=16, inn=('roll', .16, 0)),
    air_shot=M('AIR SHOT', 'haaland', 'foot', [(-12, 0, 'io'), (-6, VWIND, 'in'), (0, VTOUCH, 'out'), (7, VFOL, 'io'), (16, READYUP, 'hold')], [(-6, -.30, 0), (0, 0, 0), (16, .2, 0)], run=.18, at=(-13., 1.), goal=(-2.7, 1.7), arc=.25, T=13, inn=('cross', (.16, .34), .55), left=True),
    header=M('HEADER', 'ronaldo', 'head', [(-14, 0, 'io'), (-9, GATHER, 'out'), (-3, ARCH, 'in'), (0, NOD, 'out'), (5, P(NOD, cst=(10, 0, 0), nck=(-4, 0, 0)), 'io'), (10, LAND, 'io'), (18, READYUP, 'hold')], [(-9, -1.0, 0), (0, 0, 0), (9, .55, 0), (16, .7, 0)], run=.22, at=(-8., .5), goal=(2.7, 1.5), arc=.1, T=12, inn=('cross', (.10, .42), .5), jump=(-9, 9, .72), cam=(1.7, -5.0, 1.35, 1.45, 1430)),
    diving_header=M('DIVING HEADER', 'haaland', 'head', [(-12, 0, 'io'), (-6, LAUNCH, 'out'), (-1, FLAT, 'hold'), (2, FLAT, 'io'), (9, BELLY, 'hold')], [(-6, -1.35, 0), (0, 0, .06), (4, .75, -.05), (9, 1.4, 0), (18, 1.9, 0)], run=.28, at=(-7., -.5), goal=(-2.6, .7), arc=0., T=10, inn=('cross', (.05, .46), .3), cam=(1.7, -5.0, .8, .80, 1430)),
    bicycle_kick=M('BICYCLE KICK', 'ronaldo', 'foot', [(-14, READYUP, 'io'), (-10, GATHER, 'io'), (-6, LEAN, 'io'), (-3, SCISS, 'in'), (0, OVER, 'out'), (4, P(OVER, fR=(.05, .30, 1.0), pel=(-96, 0, 0)), 'io'), (11, BACK, 'hold')], [(-10, 0, 0), (0, 0, 0), (11, -.25, 0)], run=0., at=(-9., 0.), goal=(2.5, 1.9), arc=.2, T=13, inn=('cross', (.12, .30), .62), jump=(-9, 11, .42), over=True, back=1, cam=(-.9, -5.4, 1.15, 1.35, 1400)),
    tap_in=M('TAP-IN', 'haaland', 'foot', [(-10, 0, 'io'), (-4, SWIND, 'in'), (0, STOUCH, 'out'), (5, SFOL, 'io'), (14, READYUP, 'hold')], [(-4, -.6, 0), (0, 0, 0), (14, 1.0, 0)], run=.26, at=(-2.6, -.6), h=E_ + .15, goal=(-.9, .14), arc=0., T=8, inn=('roll', .05, .32), kp='late', left=True, cam=(-.6, -5.0, 1.0, 1.0, 1430)),
    narrow_angle=M('NARROW ANGLE', 'mbappe', 'foot', RUN3 + [(6, HIGH, 'io'), (16, READYUP, 'hold')], [(-6, -.6, 0), (0, 0, 0), (16, .8, 0)], run=.27, at=(-3.6, -7.5), h=E_ + .95, goal=(2.6, 2.1), arc=.1, T=13, inn=('roll', .17, 0), cam=(2.2, -4.5, .8, 1.0, 1450), kp='near'),
    corner_kick=M('CORNER KICK', 'messi', 'foot', [(-14, 0, 'io'), (-6, KWIND, 'in'), (-2, P(WHIP, pel=(4, -22, -8), root=(-.08, .04, -.06)), 'lin'), (0, KTOUCH, 'out'), (7, KFOL, 'io'), (17, READYUP, 'hold')], [(-6, -.55, 0), (0, 0, 0), (17, .5, 0)], run=.15, at=(-.7, -33.2), h=.22, goal=(2.7, 1.95), arc=2.4, bend=-3.2, T=24, left=True, cam=(-4.9, 1.3, 1.1, 1.05, 1450), n=(24, 12), kp='back'),
    chip=M('CHIP SHOT', 'messi', 'foot', [(-12, 0, 'io'), (-5, P(WIND, fR=(.10, -.28, .22)), 'in'), (0, CTOUCH, 'out'), (6, CFOL, 'io'), (17, READYUP, 'hold')], [(-5, -.5, 0), (0, 0, 0), (17, .5, 0)], run=.22, at=(-13., -1.), goal=(.7, 1.3), arc=2.7, T=24, inn=('roll', .15, 0), left=True, kp='lob'),
    free_kick=M('FREE KICK', 'messi', 'foot', [(-16, 0, 'io'), (-6, KWIND, 'in'), (-2, P(WHIP, pel=(4, -22, -8), root=(-.08, .04, -.06)), 'lin'), (0, KTOUCH, 'out'), (7, KFOL, 'io'), (17, READYUP, 'hold')], [(-6, -.58, 0), (0, 0, 0), (17, .5, 0)], run=.17, at=(-21., -3.5), goal=(-2.9, 2.05), arc=1.7, bend=1.9, T=22, left=True, slip=.45, kp='dive', cam=(-4.3, -1.9, 1.35, 1.0, 1500)),
    backheel=M('BACKHEEL', 'mbappe', 'foot', [(-12, 0, 'io'), (-6, HWIND, 'in'), (0, HTOUCH, 'out'), (5, HFOL, 'io'), (15, READYUP, 'hold')], [(-6, -.6, 0), (0, 0, 0), (15, .7, 0)], run=.20, at=(-6.8, .4), h=E_, goal=(1.4, .14), arc=0., T=10, inn=('roll', -.02, 0), back=1, kp='late', cam=(-.6, -4.9, .95, 1.0, 1450)))
BODY = {n: None for n in ALL}


def cast(n): F = ALL[n](**({'shorts': 'kitgreen'} if n == 'ronaldo' else {})); return F


def ball_a(m, df, c):
    """the ball in the strike shot: coming, met, gone"""
    if df <= 0:
        k = m.inn; d = np.array([-math.sin(m.h), math.cos(m.h)])
        if k[0] == 'still': return c.copy()
        if k[0] == 'roll': v = d * k[1] + np.array([-d[1], d[0]]) * k[2]; return c + V(v[0] * df, v[1] * df, 0)
        return c + V(k[1][0] * -df * .6, k[1][1] * -df * (1 if m.__dict__.get('far', 1) else -1), k[2] * (-df / 14.) * (1.7 - -df / 14.))
    g = V(0, m.goal[0], m.goal[1]) - c; return c + V(g[0] / m.T * df, (g[1] / m.T + m.bend * 4 * (1 - df / m.T) / m.T) * df, 0) + V(0, 0, (g[2] * df / m.T + m.arc * 4 * (df / m.T) * (1 - df / m.T))) if df < m.T else V(1.2, m.goal[0], m.goal[1])


def shot_a(name, df, light_only=False):
    m = MOVES[name]; F = cast(m.who); pose, x, y, z, h = m.at(df); c = m.touch(F.body); ox, oy, ez, tz, foc = m.cam; fx, fy = -math.sin(m.h), math.cos(m.h); lead = float(np.interp(df, [-22, 0, 12], [-1.7, 0, .35])) * (0 if m.run < .05 else 1) * (-1 if m.back and m.foot == 'foot' and not m.over else 1); mx, my = m.pos[0] + fx * lead, m.pos[1] + fy * lead
    if m.back and not m.over: mx, my = m.pos[0] + fx * -lead, m.pos[1] + fy * -lead
    cam = Camera3D((mx + ox, my + oy, ez), (mx + .25 * (1 if m.back else 1), my, tz), foc)
    if name == 'free_kick': g_ = unit(np.array([0., 0.]) - m.pos); cam = Camera3D((mx - g_[0] * 4.9 + g_[1] * 1.9, my - g_[1] * 4.9 - g_[0] * 1.9, 1.45), (m.pos[0] + g_[0] * 4, m.pos[1] + g_[1] * 4, 1.10), foc)
    return m, F, (pose, x, y, z, h), c, cam


def flag(s, x, y):
    """corner flag"""
    c = Cel(W, H); q, z = s.cam.project(np.array([(x, y, 0), (x, y, 1.5), (x - .10, y + .42, 1.36), (x, y, 1.20)]))
    if z.min() < .4: return
    w = float(s.cam.f / z[0]) * .018; d = np.array([w, 0]); p = np.array([q[0] - d, q[1] - d, q[1] + d, q[0] + d]); c.fill(p + [[-2, 0], [-2, -2], [2, -2], [2, 0]], '#3a2634'); c.fill(p, '#ffe9a8'); kit.outline(c, q[1:4], 3, '#3a2634'); c.fill(q[1:4], '#f0584a'); s.items.append((float(z[0]), c.layer())); s.seg(V(x, y, 0), V(x, y, 1.5), .05)


def strike_shot(name, df):
    m, F, (pose, x, y, z, h), c, cam = shot_a(name, df); s = Pitch(cam, df + 40, .35, 3.4)
    if abs(m.pos[0]) < 13 or name == 'free_kick': s.goal()
    if name == 'corner_kick': flag(s, 0, -34.)
    if name == 'free_kick':                                                                  # a wall of three, jumping
        W0 = m.pos + unit(np.array([0., m.goal[0] * .3]) - m.pos) * 9.15
        for i in range(3): s.fighter(rival(), P(READY, hL=(.02, .30, -.80), hR=(.02, .30, -.80), root=(0, 0, 0), pel=(4, 0, 0)), W0[0], W0[1] - .55 + .55 * i, max(0, .28 * math.sin(min(PI, max(0, df - 1) * .28))), W_ + .1)
    if m.kp in ('late', 'near') or name == 'free_kick': s.fighter(keeper(), idle(READY, df * 3, 1.5), -.7, -.9 if m.kp == 'near' else .8 if name == 'free_kick' else 3.0, 0, W_ + (.7 if m.kp == 'near' else 0))
    mood = m.moods[0] if df < -3 else m.moods[1] if df < 9 else 'grin'
    sm = None
    if m.side and -3 <= df <= 3 and not m.back: G_ = cast(m.who); G_.anim(lambda q: dict(zip(('pose', 'x', 'y', 'z', 'heading'), m.at(q)))); sm = G_.smear(cam, max(-5, df - 3), df, 'leg' + m.side)
    s.fighter(F, pose, x, y, z, h, mood, smear=sm); b = ball_a(m, df, c); s.ball(b, df * .55, front=.35 if df >= -1 else 0.)
    if m.inn[0] in ('still', 'roll'): dust(s, c[0], c[1], df / 24., 20, 3, 1.6 * (-1 if m.back and False else 1), 1.)
    if name in ('diving_header', 'bicycle_kick'):
        for j in (9, 12): dust(s, x, y, (df - j) / 24., 18, j, 1.2, .9)
    im = s.render(); q0 = cam.project(c[None])[0][0]
    if df > 0: pt = [cam.project(ball_a(m, max(0, df - i * .5), c)[None])[0][0] for i in range(8)]; cl = Cel(W, H); w = float(cam.scale(b)) * .10; (df > .5) and np.hypot(*(pt[0] - pt[-1])) > 20 and np.abs(pt).max() < 6000 and cl.line(np.array(pt), w * 1.5, '#ffd873', taper=(.05, .95)); im = comp.over(im, cl.layer() * .6)
    if 0 <= df < 8: e = math.exp(-df * .28); im = burst(comp.glow(im, q0[0], q0[1], 330, '#ffcf6a', .50 * e), q0[0], q0[1], 200, 60, '#fff6dc', 60 + df, 9, .85 * e)
    return shot_move(im, df + 40, 10 * math.exp(-df * .35) if df >= 0 else 1.2, 1.04, seed=len(name))


def net_shot(name, f):
    """the ball beating the keeper; f counts from the cut"""
    m = MOVES[name]; hi_ = 1.95 if m.kp == 'lob' else min(1.1, m.arc * .5); gy, gz = m.goal; sg = 1 if gy >= 0 else -1; t = f - 9.; cam = Camera3D((-9.6, sg * 1.7, 1.2), (0, sg * (.7 + .5 * ease(f / 10.)), 1.32), 1640 + 6 * f); s = Pitch(cam, f + 80, .4 + .6 * ease(t / 4.)); N_ = V(1.75 - (.55 if gz > 1.6 else 0), gy + sg * .08, gz * .95)
    s.goal((N_[1], N_[2]), .75 * math.sin(min(1, t / 2.) * PI / 2) * math.exp(-max(0, t - 3) * .10) if t > 0 else 0); E0 = V(0, gy, gz); st_ = V(-9., gy * (.35 if abs(m.at0[1]) < 9 else -2.2), max(.125, min(1.6, gz * .5 + m.arc * .9))) if not m.kp == 'late' else V(-3., gy * .3 - sg * .4, .125)
    u = f / 7.; b = st_ * (1 - u) + E0 * u + V(0, m.bend * .30 * 4 * u * (1 - u), hi_ * 4 * u * (1 - u)) if f < 7 else E0 + (N_ - E0) * (f - 7) / 2. if f < 9 else N_ + V(-.03 * min(8, t), 0, max(.125 - N_[2], -.0085 * t * t))
    K = keeper(); D = DIVE if sg > 0 else mirror(DIVE); C = CROUCH if sg > 0 else mirror(CROUCH)
    if m.kp in ('dive', 'near', 'back'): low = gz < 1.; ky = sg * float(np.interp(f, [0, 3, 8, 14, 22], [0, .12, .55, .78, .85])) * (1 if abs(gy) > 2 else .4); kz = float(np.interp(f, [0, 3, 8, 11, 18], [0, 0, .06 if low else .30, -.1 if low else .28, 0.])); s.fighter(K, seq(f, [(0, READY, 'io'), (4, C, 'in'), (10, D, 'io'), (17, LY if sg > 0 else mirror(LY), 'hold')]), -1., ky, kz, W_, 'shout', look=(0, .3))
    elif m.kp == 'lob': s.fighter(K, seq(f, [(0, P(READY, hed=(-20, 0, 0)), 'io'), (7, P(READY, root=(0, -.04, -.03), pel=(-12, 0, 0), cst=(-10, 0, 0), nck=(-14, 0, 0), hed=(-14, 0, 0), hL=(.25, .10, .90), hR=(.25, .10, .90)), 'io'), (18, P(READY, pel=(10, 0, 0)), 'hold')]), -3.2 + .06 * f, -.15, max(0, .35 * math.sin(min(PI, f * .3))), W_, 'shout')
    else: s.fighter(K, seq(f, [(0, READY, 'io'), (8, C, 'io'), (16, CROUCH, 'hold')]), -.7, -sg * 1.3 + sg * .03 * f, 0, W_, 'shout')
    s.ball(b, f * .6); im = s.render()
    if 0 < f < 12: pt = [cam.project((st_ * (1 - (f - i * .6) / 7.) + E0 * (f - i * .6) / 7. + V(0, m.bend * .30 * 4 * ((f - i * .6) / 7.) * (1 - (f - i * .6) / 7.), hi_ * 4 * ((f - i * .6) / 7.) * (1 - (f - i * .6) / 7.)))[None])[0][0] for i in range(8) if 0 <= f - i * .6 <= 7.5]; cl = Cel(W, H); len(pt) > 2 and cl.line(np.array(pt), float(cam.scale(b)) * .16, '#ffd873', taper=(.05, .95)); im = comp.over(im, cl.layer() * .6)
    if 9 <= f < 15: q = cam.project(N_[None])[0][0]; e = 1 - (f - 9) / 6.; im = burst(comp.glow(im, q[0], q[1], 480, '#ffd67a', .55 * e), q[0], q[1], 200, 56, '#fff6dc', f, 10, .8 * e)
    return shot_move(im, f, 8 * math.exp(-t * .25) if t >= 0 else 1.4, 1.04, seed=5)


NET = 26                                                         # length of the second cut


def frame_(name, f):
    m = MOVES[name]; a, b = m.n; im = strike_shot(name, f - a) if f < a + b else net_shot(name, f - a - b); return comp.to8(comp.finish(np.asarray(im, np.float32), f, bloom=.18, vig=.10, grain=.004, soft=.06), f)


def job(a):
    cv2.setNumThreads(1)
    try: return a, frame_(*a)
    except Exception:
        import traceback; return a, traceback.format_exc()


def spr(a):
    """one transparent picture of the figure and ball, neutral light, following the body"""
    cv2.setNumThreads(1); name, df = a[:2]; m, F, (pose, x, y, z, h), c, _c = shot_a(name, df); side = V(math.cos(m.h) * -1, math.sin(m.h) * -1, 0) if name != 'corner_kick' else V(math.cos(m.h) * -1, math.sin(m.h) * -1, 0)
    side = -V(math.cos(m.h), math.sin(m.h), 0) * (-1 if not m.back else 1); fw = V(-math.sin(m.h), math.cos(m.h), 0) * (-1 if m.back else 1); o = V(x, y, 0); cam = Camera3D(o + side * 7. + fw * 1.9 + V(0, 0, 1.25), o + V(0, 0, 1.24), 2000)
    F.pose(pose).place(x, y, z, h); L = F.draw(cam, 0, light=(-.5, .7, .45), expr=dict(mood=m.moods[0] if df < -3 else m.moods[1])); b = ball_a(m, df, c); bl = Cel(W, H); q, z_ = cam.project(b[None]); r = 2350 * .16 / float(z_[0]); inside = 420 + r < q[0][0] < 1500 - r and r < q[0][1] < H - r          # a ball that would be cut by the cell is left out
    if inside and (len(a) < 3 or a[2]): pp.paint(bl, pp.move(ball(.125, pp.rot((0, 1, 0), df * .55) @ pp.rot((.4, .2, 1), .6)), None, b), cam, sun=(-.35, -.55, .75), lw=2.2, lit=(1., .98, .95), shade=(.74, .62, .74))
    B = bl.layer()
    return a, np.clip(B + L * (1 - B[..., 3:]), 0, 1).astype(np.float32)


KEYS = {n: [-12, -6, -2, 0, 5, 11] for n in MOVES}; KEYS['bicycle_kick'] = [-12, -7, -3, 0, 5, 11]


if __name__ == '__main__':
    from multiprocessing import Pool
    from duel import likeness
    st.sky('sunset'); mode, a = sys.argv[1], sys.argv[2:]; t0 = time.time(); os.makedirs('out/moves', exist_ok=True)
    if mode == 'poses':
        names = a or list(MOVES)
        with Pool(4) as p: R = dict(p.imap_unordered(spr, [(n, d) for n in names for d in KEYS[n]]))
        rows = [np.hstack([cv2.resize((R[(n, d)][..., :3] + rgb('#d9a7a0') * (1 - R[(n, d)][..., 3:]))[:, 420:1500], (270, 270), interpolation=cv2.INTER_AREA) for d in KEYS[n]]) for n in names]
        if len(rows) % 2: rows.append(rows[0] * 0)
        h_ = len(rows) // 2; comp.save('qa/duel/moves_poses.jpg', comp.to8(np.hstack([np.vstack(rows[:h_]), np.vstack(rows[h_:])]), 0), 90)
    FF = '.mm/env/bin/ffmpeg'; font = lambda z: ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf', z)
    if mode == 'sheet':
        names = a or list(MOVES); todo = [(n, f) for n in names for f in (8, MOVES[n].n[0] - 2, MOVES[n].n[0] + 2, sum(MOVES[n].n) + 6, sum(MOVES[n].n) + 12)]; ims = []
        with Pool(4) as p:
            for k, im in p.imap(job, todo):
                if isinstance(im, str): print(k, im[-500:]); im = np.zeros((H, W, 3), np.uint8)
                q = cv2.resize(im, (480, 270), interpolation=cv2.INTER_AREA); cv2.putText(q, '%s %d' % k, (6, 262), 0, .45, (255, 255, 0), 1); ims.append(q)
        comp.save('qa/duel/moves_sheet.jpg', np.vstack([np.hstack(ims[i:i + 5]) for i in range(0, len(ims), 5)]), 88)
    elif mode == 'render':
        with Pool(4) as p:
            for n in a or list(MOVES):
                N_ = sum(MOVES[n].n) + NET; pr = subprocess.Popen([FF, '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '12', '-i', '-', '-r', '24', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '17', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', f'out/moves/{n}.mp4'], stdin=subprocess.PIPE); bad = 0
                for k, im in p.imap(job, [(n, f) for f in range(0, N_, 2)]):
                    if isinstance(im, str): print(k, im[-400:]); bad += 1; im = np.zeros((H, W, 3), np.uint8)
                    pr.stdin.write(im.tobytes())
                pr.stdin.close(); pr.wait(); print(n, 'bad', bad, '%.0fs' % (time.time() - t0), flush=True)
    elif mode == 'sprites':
        dfs = list(range(-16, 16, 2)); names = a or list(MOVES); man = json.load(open('out/moves/moves.json')) if os.path.exists('out/moves/moves.json') else {}
        with Pool(4) as p:
            for n in names:
                R = [cv2.resize(np.clip(L, 0, 1)[:, 420:1500], (480, 480), interpolation=cv2.INTER_AREA) for _k, L in p.imap(spr, [(n, d) for d in dfs])]; S_ = np.vstack([np.hstack(R[:8]), np.hstack(R[8:])]); al = S_[..., 3:]; rgb8 = np.clip(S_[..., :3] / np.maximum(al, 1e-4), 0, 1) * 255
                cv2.imwrite(f'out/moves/{n}_sprites.png', np.dstack([rgb8[..., ::-1], al * 255]).round().astype(np.uint8)); m = MOVES[n]; man[n] = dict(title=m.title, player=m.who, sheet=f'{n}_sprites.png', cell=[480, 480], columns=8, rows=2, pictures=16, fps=12, touch_picture=8, foot={'R': 'right', 'L': 'left', None: 'head'}[m.side]); print(n, '%.0fs' % (time.time() - t0), flush=True)
        json.dump(man, open('out/moves/moves.json', 'w'), indent=1)
    elif mode == 'poster':

        with Pool(4) as p: POS = dict(p.imap_unordered(spr, [(n, k, k == 0) for n in MOVES for k in (-8, -2, 0, 6)]))
        PW, PH = 2880, 3000; im = Image.new('RGB', (PW, PH), '#fbeadd'); d = ImageDraw.Draw(im); d.text((90, 62), '12 WAYS TO SCORE', font=font(120), fill='#3a1d24'); cols = ('#f0a98c', '#c9dc8c', '#8fc4e0', '#f2cf7c', '#e8a0a0', '#b9b0e0')
        for i, n in enumerate(MOVES):
            cx, cy = 90 + (i % 3) * 910, 260 + (i // 3) * 680; m = MOVES[n]; d.rounded_rectangle((cx, cy, cx + 880, cy + 650), 26, fill=cols[(i + i // 3) % 6], outline='#3a1d24', width=5)
            L4 = [POS[(n, k, k == 0)] for k in (-8, -2, 0, 6)]; bx = [np.where(L[..., 3].max(0) > .05)[0] for L in L4]; ys = np.where(np.max([L[..., 3].max(1) for L in L4], 0) > .05)[0]; y0, y1 = ys[0], ys[-1] + 1       # each cut to its own width, one shared height
            tot = sum(b[-1] - b[0] + 1 for b in bx); gap = 26; k_ = min((820 - 3 * gap) / tot, 490. / (y1 - y0), .80); x = cx + 440 - (tot * k_ + 3 * gap) / 2
            for L, b in zip(L4, bx):
                q = L[y0:y1, b[0]:b[-1] + 1]; q = cv2.resize(q, None, fx=k_, fy=k_, interpolation=cv2.INTER_AREA); al = q[..., 3:]; q8 = np.dstack([np.clip(q[..., :3] / np.maximum(al, 1e-4), 0, 1), al]); t = Image.fromarray((q8 * 255).round().astype(np.uint8), 'RGBA'); im.paste(t, (int(x), int(cy + 536 - q.shape[0])), t); x += q.shape[1] + gap
            d.text((cx + 34, cy + 560), m.title, font=font(52), fill='#3a1d24'); w_ = d.textlength(m.who.upper().replace('MBAPPE', 'MBAPPÉ'), font=font(30)); d.text((cx + 846 - w_, cy + 578), m.who.upper().replace('MBAPPE', 'MBAPPÉ'), font=font(30), fill='#7a4a48')
        im.save('out/moves/poster.png')
    print(mode, '%.0fs' % (time.time() - t0))
