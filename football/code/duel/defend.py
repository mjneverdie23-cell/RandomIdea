"""DEFEND: how a defender and a goalkeeper move, as reusable movement for any figure.
Defender: side-on, one foot ahead, knees bent, on the toes, small steps, giving ground while steering the attacker; a poke at the ball only when it is loose;
once beaten: plant, flip the hips, sprint back; the slide is the last resort.
Goalkeeper: low set stance, hands ahead, small shuffles to stay on the ball's line; a little hop that lands as the shot is struck; a step to the side of the ball;
the FAR leg pushes first, the near leg after it; the upper hand for a high ball; about 14 pictures (0.6 s) to full stretch; down on the side, then up again at once.
  python -m duel.defend"""
import math
import numpy as np
from duel.goal import *
from duel.moves import LY, B0, _a
from jj.fig_pose import mirror, cycle, seq, Skel, sprint
W_ = PI / 2
# ---------------------------------------------------------------- the defender (left foot ahead)
STANCE = P(B0, root=(0, 0, -.115), pel=(24, 0, -6), wst=(8, 0, 2), cst=(4, 0, 4), nck=(-16, 0, 0), hed=(-14, 0, 0), **_a((.60, .34, -.26), (.66, -.12, -.30), g='open'), fL=(.11, .17, .043), fR=(.14, -.15, .050), kL=(.35, 1, 0), kR=(.6, 1, 0), tL=(12, -6, 0), tR=(38, -16, 0))
BACK1 = P(STANCE, root=(.012, -.02, -.100), fR=(.17, -.27, .085), tR=(40, -24, 0), hL=(.56, .46, -.22), hR=(.62, -.22, -.34), eR=(1, -.6, -.2))
BACK2 = P(STANCE, root=(0, -.04, -.128), fL=(.12, .13, .043), fR=(.17, -.27, .046))
BACK3 = P(STANCE, root=(-.012, -.02, -.100), fL=(.10, .03, .090), tL=(12, -24, 0), hL=(.66, .16, -.32), hR=(.64, .10, -.22))
POKE = P(B0, root=(0, .13, -.150), pel=(16, 4, 24), wst=(8, 0, -8), cst=(8, 0, -14), nck=(-2, 0, 0), hed=(6, 0, 0), **_a((.62, .52, .02), (.76, -.44, .06), g='splay'), fL=(.10, -.10, .055), fR=(-.01, .50, .075), kL=(.5, 1, 0), kR=(.3, 1, .4), tL=(20, -34, 0), tR=(24, 22, 0))
PLANT = P(B0, root=(.05, -.02, -.150), pel=(30, -18, -38), wst=(6, -4, -14), cst=(6, -4, -18), nck=(-14, 0, -10), hed=(-12, 0, -14), **_a((.72, .10, -.10), (.44, .52, -.20), g='splay'), fL=(.27, .02, .043), fR=(.06, -.12, .060), kL=(.6, 1, 0), kR=(.3, 1, 0), tL=(26, 0, 0), tR=(20, -40, 0))
STRETCH = P(STANCE, root=(.02, .06, -.170), pel=(24, 8, 8), cst=(10, 4, -6), **_a((.80, .22, .02), (.86, .16, .10), g='splay'), fL=(.26, -.06, .043), fR=(.34, .20, .060), kL=(.7, 1, 0), kR=(.6, 1, .3), tL=(26, -8, 0), tR=(40, 12, 0), hed=(4, 0, 0))
SLIDE = POSES['slide']


def jockey(u):
    """giving ground: back foot, then front foot; u in steps, never crossing the feet"""
    return cycle([STANCE, BACK1, BACK2, BACK3], u)


# ---------------------------------------------------------------- the keeper (everything to the figure's right; mirror for the left)
SET = P(B0, root=(0, .015, -.125), pel=(26, 0, 0), wst=(8, 0, 0), cst=(4, 0, 0), nck=(-18, 0, 0), hed=(-14, 0, 0), **_a((.34, .56, -.34), (.34, .56, -.34), (1, -.5, -.2), (1, -.5, -.2), 'splay'), fL=(.155, .02, .046), fR=(.155, .02, .046), kL=(.45, 1, 0), kR=(.45, 1, 0), tL=(16, -10, 0), tR=(16, -10, 0))
SH1 = P(SET, root=(.015, .015, -.105), fR=(.215, .02, .075), hR=(.44, .52, -.26)); SH2 = P(SET, root=(.03, .015, -.135), fL=(.13, .02, .046), fR=(.215, .02, .046)); SH3 = P(SET, root=(.015, .015, -.105), fL=(.07, .02, .085), hL=(.42, .54, -.26))
HOPP = P(SET, root=(0, .01, -.075), pel=(18, 0, 0), hL=(.48, .48, -.20), hR=(.48, .48, -.20), fL=(.12, .0, .030), fR=(.12, .0, .030), tL=(12, -40, 0), tR=(12, -40, 0))
LOAD = P(SET, root=(.02, .02, -.185), pel=(34, 8, 0), hL=(.36, .40, -.56), hR=(.44, .36, -.52), fL=(.21, .02, .043), fR=(.19, .03, .043), kL=(.6, 1, 0), kR=(.6, 1, 0), tL=(20, 0, 0), tR=(24, 0, 0))
STEP = P(B0, root=(.09, .05, -.165), pel=(24, 26, 6), wst=(6, 4, 0), cst=(4, 6, 0), nck=(-12, -8, 0), hed=(-10, -8, 0), **_a((.20, .58, -.16), (.46, .52, -.10), (1, -.3, -.2), (1, -.4, -.2), 'splay'), fL=(.20, -.02, .050), fR=(.30, .12, .046), kL=(.5, 1, 0), kR=(.7, 1, 0), tL=(24, -18, 0), tR=(46, 0, 0))
PUSH = P(B0, root=(.17, .07, -.110), pel=(12, 48, 6), wst=(0, 6, 0), cst=(-2, 8, 0), nck=(-6, -12, 0), hed=(-6, -10, 0), **_a((-.02, .40, .62), (.26, .44, .56), (1, 0, 0), (1, 0, 0), 'splay'), fL=(.16, -.05, .085), fR=(.27, .12, .050), kL=(.4, 1, 0), kR=(.8, .9, .2), tL=(20, -62, 0), tR=(50, -24, 0))
FLY = P(DIVE, pel=(2, 70, 6), wst=(-6, 8, 0), cst=(-8, 10, 0), hL=(-.64, .16, .75), hR=(.74, .16, .64), fL=(.44, -.10, .42), fR=(-.36, .10, .20), kL=(.3, 1, 0), kR=(.6, 1, .3), tL=(10, -60, 0), tR=(10, -50, 0))
FLYT = P(FLY, hL=(-.60, .10, .79), hR=(.66, .50, .10), eR=(.6, -.4, -.6))                       # the upper hand alone, for the high ball
ELB = P(LY, root=(.08, 0, -.400), pel=(2, 62, 10), wst=(0, -12, 0), cst=(0, -14, 8), nck=(0, -8, 10), hed=(0, 0, 14), hR=(.62, .30, -.60), hL=(.10, .56, -.42), eR=(1, -.4, 0), gL='open', gR='flat', fL=(.40, .14, .05), fR=(-.30, .20, .05))
KNEEL = P(POSES['knees'], root=(0, -.02, -.250), pel=(22, 0, 0), wst=(12, 0, 0), cst=(10, 0, 0), nck=(-4, 0, 0), hed=(-6, 0, 0), hL=(.26, .46, -.80), hR=(.26, .46, -.80), eL=(1, -.5, 0), eR=(1, -.5, 0), gL='fist', gR='fist')
KUP = P(KNEEL, root=(0, -.01, -.235), pel=(4, 0, 0), cst=(-4, 0, 0), nck=(4, 0, 0), hed=(8, 0, 0), hL=(.40, .30, .72), hR=(.40, .30, .72), eL=(1, 0, .2), eR=(1, 0, .2)); KDOWN = P(KNEEL, root=(0, .02, -.275), pel=(46, 0, 0), wst=(20, 0, 0), cst=(16, 0, 0), nck=(12, 0, 0), hed=(14, 0, 0), hL=(.20, .60, -.70), hR=(.20, .60, -.70))
RISEK = P(SET, root=(0, .02, -.200), pel=(34, 0, 0), hL=(.30, .40, -.70), hR=(.30, .40, -.70), fL=(.13, .16, .043), fR=(.13, -.12, .060), tR=(10, -46, 0))


def shuffle(u, side=1):
    """sideways in small steps, feet never together"""
    p = cycle([SET, SH1, SH2, SH3], u); return p if side > 0 else mirror(p)


KEYS = [(-5, SET, 'io'), (-2.5, HOPP, 'in'), (0, LOAD, 'out'), (3.5, STEP, 'in'), (7, PUSH, 'out'), (11, None, 'hold'), (15, None, 'io'), (20.5, LY, 'out'), (24, LY, 'io'), (30, ELB, 'io'), (36, KNEEL, 'io'), (41, KUP, 'in'), (45, KDOWN, 'hold'), (47, KDOWN, 'io'), (56, P(KNEEL, hed=(16, 0, 0), nck=(8, 0, 0)), 'hold')]           # ... and hits the grass
def save(g, side=1, dist=1.5, up=.5, high=True, keys=KEYS):
    """the whole save; g = pictures from the moment the shot is struck.  Returns pose, sideways (metres, + = the figure's right), height"""
    fl = FLYT if high else FLY; p = seq(g, [(a, q or fl, e) for a, q, e in keys]); y = float(np.interp(g, [0, 3.5, 7, 15, 20.5, 25], [0, .10, .30, .84, .98, 1.])) * dist; j = max(0., min(1., (g - 6.) / 14.5)); z = 4 * up * j * (1 - j) + (.10 * math.sin(PI * (g + 4.5) / 4.5) if -4.5 < g < 0 else 0)
    return (p, y, z) if side > 0 else (mirror(p), -y, z)


def reach(body, x, y0, ball, t, side=1, k=1., high=True, short=.09, h=W_):
    """choose the length and height of the dive so that the fingers come within `short` metres of the ball's line; ball(f) is the ball, the shot is struck at f = t, k < 1 = quicker"""
    fs = np.linspace(t, t + 26 * max(1., k), 500); f0 = float(fs[int(np.argmin([abs(ball(f)[0] - (x - .05)) for f in fs]))]); b = np.asarray(ball(f0)); d, up = 1.2, .4
    for _ in range(14):
        p, y, z = save((f0 - t) / k, side, d, up, high); s = Skel(body, p, x, y0 + y, z, h); q = s.wr['L' if side > 0 else 'R']; f_ = float(np.interp((f0 - t) / k, [0, 3.5, 7, 15, 20.5, 25], [0, .10, .30, .84, .98, 1.])); j = max(.05, min(.95, ((f0 - t) / k - 6) / 14.5)); d += (b[1] - side * (short + .10) - q[1]) * side / max(f_, .2) * .8; up += (b[2] - .08 - q[2]) / (4 * j * (1 - j)) * .8; d, up = float(np.clip(d, .2, 2.3)), float(np.clip(up, .02, .85))
    return dict(dist=d, up=up), f0, float(np.linalg.norm(q - b))


def main():
    """a sheet of every key, defender from the front quarter, keeper from the front"""
    from duel import arena as ar, ace as ac
    from duel.ronaldo import shot
    a, k = ar.who('ace'), ar.who('kid'); q = PI - .7
    g = [[shot(a, p, q, w=620) for p in (STANCE, BACK1, BACK3, POKE, PLANT, STRETCH, SLIDE)], [shot(k, p, PI, w=620) for p in (SET, SH1, SH3, HOPP, LOAD, STEP, PUSH)], [shot(k, p, PI, w=868, dist=6.2) for p in (FLY, FLYT, LY, ELB, KNEEL)]]
    g = [np.hstack(r) for r in g]; comp.save('qa/duel/defend.jpg', cv2.resize(comp.to8(np.vstack([r[:, :4340] for r in g]), 0), None, fx=.42, fy=.42, interpolation=cv2.INTER_AREA), 90)


if __name__ == '__main__':
    from duel import likeness
    main()
