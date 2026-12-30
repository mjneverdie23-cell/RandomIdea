"""The manager: rice-bowl haircut, rectangular black glasses, a skinny build, a long-sleeved black shirt with a golden tie, a white belt, black suit trousers and shoes.
  boss() -> Fig        python -m duel.manager faces | body | sheet
In a film: cast('manager'); poses for the touchline: 'boss_stand', 'boss_hip', 'boss_point', 'boss_folded', 'boss_shout', 'boss_fist'."""
import os, sys, math, functools
os.environ.setdefault('NUMBA_NUM_THREADS', '1'); os.environ.setdefault('OMP_NUM_THREADS', '1')
import numpy as np, cv2
from duel import munchen as mu, players as pl_
from duel.munchen import *
from duel.ace import AceBody
from jj.fig_body import Body
NAME = 'manager'

# ---- three blacks that can be told apart, and the gold
MATS.update(mgshirt=('#5a5a68', '#2b2b34', '#17171d', '#0a0a0e'), mgcoll=('#6a6a7a', '#3a3a46', '#202029', '#0c0c11'), mgpant=('#474752', '#1c1c23', '#0e0e13', '#060608'), mgbelt=('#ffffff', '#f4f4f8', '#c3c4d2', '#8a8b9c'),
            mggold=('#fff0a0', '#e6b52e', '#a67614', '#543706'), mggold2=('#f6d566', '#c08f1c', '#855a0e', '#432b04'), mgbuck=('#ffffff', '#e4e5ee', '#b4b5c6', '#7d7e90'), mgshoe=('#6a6a78', '#1a1a20', '#0b0b0f', '#040405'))
figure.DARK = type(figure.DARK)(list(figure.DARK) + ['mgshirt', 'mgcoll', 'mgpant', 'mgshoe'])


class BossBody(AceBody):
    """a dress shirt tucked into suit trousers.  x, z are metres on a man of 1.73 m, from the middle of the chest"""
    def __init__(self, *a, **k): rn.KitBody.__init__(self, *a, **k)
    def prints(self): return ()
    def leg_prints(self): return ()

    def torso(self):
        lo = self.c.loft; thin = lambda a, e, e1, R_, *q, **w: lo(a, e, e1, R_ * (.80 if (w.get('name') or '')[:3] in ('lat', 'tra') else 1.), *q, **w); self.c.loft = thin      # thin arms need a thin shoulder under them
        try: Body.torso(self)
        finally: self.c.loft = lo
        k = self.k; L = self.frame()[2] / k; BELT = -L + .058; xz = lambda q: (lambda x, z, y: (np.abs(x) / k, z / k, y))(*self.loc(q))
        def pants(t, p, q): return xz(q)[1] < BELT - .010
        def belt(t, p, q): a, z, y = xz(q); return np.abs(z - BELT) < .0135
        def buckle(t, p, q): a, z, y = xz(q); return (y > 0) & (a < .024) & (np.abs(z - BELT) < .0170)
        def hole(t, p, q): a, z, y = xz(q); return (y > 0) & (a < .012) & (np.abs(z - BELT) < .0050)
        def tie(t, p, q): a, z, y = xz(q); w = np.interp(z, [BELT + .014, BELT + .036, .196, .205], [.0, .029, .0135, .0115]); return (y > 0) & (z < .205) & (z > BELT + .014) & (a < w)
        def knot(t, p, q): a, z, y = xz(q); return (y > 0) & (z >= .205) & (z < .262) & (a < .0135 + np.minimum(z - .205, .036) * .26)
        def wing(t, p, q): a, z, y = xz(q); return (y > 0) & (a > .008) & (z > np.interp(a, [.008, .058, .086, .100, .125], [.246, .166, .216, .240, .40]))
        self.knot = knot
        for i in range(len(self.c.name)):
            if self.c.lab[i] == 'torso' and self.c.mat[i] == self.sp['cloth']: self.c.rule[i] = [(wing, 'mgcoll'), (tie, 'mggold'), (knot, 'mggold2'), (pants, 'mgpant'), (belt, 'mgbelt'), (buckle, 'mgbuck'), (hole, 'mgbelt')]

    def jacket_skirt(self, mat, ease): pass                                                    # tucked in: nothing hangs below the belt

    def torso_folds(self):
        n0 = len(self.deco); Body.torso_folds(self); out = []; BELT = .058 - self.frame()[2] / self.k
        for d in self.deco[n0:]:                                                               # no crease through the tie or the collar
            x, z, y = self.loc(self.c.point(d['prim'], *(np.repeat(d[q], 5)[:-4] + np.tile(np.arange(5) / 5, len(d[q]))[:-4] * np.repeat(np.diff(d[q], append=d[q][-1]), 5)[:-4] for q in 'tp'))); x, z = np.abs(x) / self.k, z / self.k
            if not (((y > 0) & ((x < .040) | ((z > .15) & (x < .11)))) | (z < BELT + .020)).any(): out.append(d)
        self.deco[n0:] = out

    def collar(self):
        """the band of the collar round the neck, open a little in front where the knot sits"""
        sk, c, m, H_ = self.sk, self.c, self.m, self.H; rn_ = .052 * m * self.b['neck']; n0 = sk.neck; fwd = sk.Rc[:, 1]
        self.prim['col'] = c.loft(n0 - sk.Rc[:, 2] * .02 * H_, n0 + unit(sk.Rn[:, 2]) * .026 * H_, fwd, table([(0, rn_ * 1.36, rn_ * 1.36, rn_ * 1.22, rn_ * 1.36), (1, rn_ * 1.16, rn_ * 1.14, rn_ * 1.12, rn_ * 1.14)], 2.1), 'collar', 'torso', 'mgcoll', cap=(1, 0), k=0, side=-1, name='scol',
                                  rule=self.r_cap('inside') + [(self.knot, 'mggold2')])

    def arm(self, s): Body.arm(self, s)
    def hand(self, s): Body.hand(self, s)

    def legs(self):
        keep = self.sp['cloth']; self.sp['cloth'] = 'mgpant'
        try: Body.legs(self)
        finally: self.sp['cloth'] = keep

    def foot(self, s):
        n0 = len(self.c.mat); Body.foot(self, s)
        for i in range(n0, len(self.c.mat)): self.c.mat[i] = {'black': 'mgshoe', 'sock': 'mgpant'}.get(self.c.mat[i], self.c.mat[i])


# ---- the hair: a bowl turned over the head and cut round the rim in one line; below it everything is cropped
RIM_ = ([0, .55, .85, 1.10, 1.35, 1.7, 2.3, PI], [.205, .20, .17, .10, .04, .0, -.03, -.05])
CROP = ([0, 1.0, 1.60, 1.80, 1.92, 2.4, PI], [.62, .60, .40, .20, -.14, -.36, -.44])
def hbowl():
    S = Skull(Y0=.16, TOP=1.37, AX=.99, FR=1.0, BK=1.08, e=2.2, tuck=.05); r = np.random.default_rng(77); rim = tab(RIM_); wr = lambda t: math.atan2(math.sin(t), math.cos(t))
    ln = [(arc(S, t * .90, y0, t + float(r.normal(0, .02)), float(rim(t)) + .02 + float(r.random() ** 2) * (y0 - .4), 1.004, float(r.normal(0, .012)), 22), float(r.uniform(.7, 1.6))) for t, y0 in [(wr(q), float(r.uniform(.60, 1.22))) for q in np.linspace(-PI, PI, 50)[:-1] + r.normal(0, .045, 49)]]
    a = np.linspace(-PI, PI, 97)[:-1]; ring = [(arc(S, t, .86 + .05 * math.sin(5 * t) + .025 * (i % 2), t, .86 + .05 * math.sin(5 * t) - .10 - .05 * (i % 3), 1.012, 0, 7), 2.0) for i, t in enumerate(a) if math.sin(3 * t + .6) > -.35]      # the ring of light every bowl cut has
    def extra(s, c, stage):
        if stage == 'shell' and s.s > 7:                                                       # the rim has a thickness: a darker band along the cut
            T = np.linspace(-PI, PI, 300)
            for i0, i1 in fh._runs((S(T, .2) - [0, .2, -.05]) @ s.R[2] > -.10, 4): g = T[i0:i1]; c.fill(s.P(np.vstack([S(g, rim(g) + .07, 1.005), S(g[::-1], rim(g[::-1]) - .05, 1.005)])), s.cols[2], .85)
        if stage == 'face' and s.R[2, 2] > -.2: glasses(s, c)
    return dict(S=S, locks=[], extra=extra, teeth=.018, rim=.07, lines=ln, spots=ring, shaved=(CROP, .55), cast=1)


def glasses(s, c):
    """rectangles in a thick black frame"""
    zf = lambda x, y: .91 - .62 * abs(x) ** 2.0; q3 = lambda q: s.P(np.array([(x, y, zf(x, y)) for x, y in q])); K, hi = s.flat('#121217'), s.flat('#6c6c7c')
    for e in (-1, 1):
        if float((s.R @ np.array([e, 0, .15]))[2]) > -.02: a = s.P(np.array([(e * .64, .085, .64), (e * .77, .075, .30), (e * .79, .04, -.05)])); c.line(a, max(2., s.s * .070), K, taper=(0, .1))      # the arm to the ear
        if s.H.facing(.325 * e, 0.) < .02: continue
        box = lambda x0, x1, y0, y1: q3([(e * x, y) for x, y in ((x0, y1), ((x0 + x1) / 2, y1), (x1, y1), (x1, (y0 + y1) / 2), (x1, y0), ((x0 + x1) / 2, y0), (x0, y0), (x0, (y0 + y1) / 2))])
        O, I = box(.075, .665, -.175, .165), box(.125, .612, -.128, .108); c.fill([O, I], K, evenodd=True); c.fill(I, s.flat('#dfe6f4'), .14)
        if s.s > 13:
            c.fill(q3([(x, y) for x, y in (((.30, .10), (.37, .10), (.27, -.12), (.20, -.12)) if e > 0 else ((-.44, .10), (-.37, .10), (-.47, -.12), (-.54, -.12)))]), s.flat('#ffffff'), .38)
            c.line(q3([(e * .12, .143), (e * .36, .143), (e * .60, .143)]), max(.8, s.lf * .8), hi, taper=(.2, .3), alpha=.8)
    if s.H.facing(0., .05) > .02: c.fill(q3([(-.085, .085), (0, .100), (.085, .085), (.085, .030), (0, .046), (-.085, .030)]), K)


SPEC_ = dict(top='suit', collar='lapel', bottom='suit', legcut=.05, shoe='dress', cuff='mgcoll', skin='skina', cloth='mgshirt', long=1)
add(NAME, dict(H=1.80, heads=7.3, mass=.80, sw=.082, hw=.036, hand=.098, limb=.80, chest=.82, waist=.80, neck=.92, hips=.76, foot=.92), dict(a=FACE, nose=(.110, -.06, -.40, -.46, .16), ear=(.715, .10, -.32, -.10)), ('#6d6d7c', '#1d1d24', '#0e0e13', '#050507'), '#4a3a30', lambda r: [], SPEC_, no='0', ink='mggold', cheek=0, brow=.85, browcol='#17171c', line=RIM_, city=True)
SEED[NAME] = 77; SPECS[NAME] = {}; HAIR3[NAME] = dict(hbowl(), hem=tab(RIM_))
_Body1 = figure.Body; figure.Body = lambda char, *a, **k: (BossBody if char == NAME else _Body1)(char, *a, **k)


def boss(**sp): return rn.Fig(NAME, spec=sp or None, seed=77)
_S = P(POSES['contra'], pel=(-2, 0, 0), wst=(-1, 0, 0), cst=(-4, 0, 0), nck=(1, 0, 0), hed=(1, 0, 0), hL=(.14, .06, -.92), hR=(.14, .08, -.92), fL=(.12, .03, .043), fR=(.12, -.03, .043))
LINE = dict(stand=_S, hip=P(_S, hL=(.20, .10, -.60), eL=(1, -.55, -.1), gL='fist'), point=P(_S, hR=(.30, .86, .14), eR=(1, -.3, -.4), gR='point', hL=(.20, .10, -.60), eL=(1, -.55, -.1), gL='fist', cst=(-2, 0, -10), fR=(.14, .10, .043)))
LINE.update(folded=P(pl_.FOLD, pel=(-2, 0, 0)),
            shout=P(_S, hL=(.27, .10, .13), hR=(.27, .10, .13), eL=(.5, .7, -.7), eR=(.5, .7, -.7), gL='open', gR='open', cst=(8, 0, 0), hed=(-6, 0, 0)),
            fist=P(_S, hR=(.42, .34, .30), eR=(1, .1, -.8), gR='fist', hL=(.20, .10, -.60), eL=(1, -.55, -.1), gL='fist', cst=(-6, 0, 4)))
POSES.update({'boss_' + k: v for k, v in LINE.items()})
mt_.ALL[NAME] = boss; mt_.OWN[NAME] = LINE['hip']


def _job(a): k, kw = a; cv2.setNumThreads(1); return rn.shot(boss(), *k, **kw)
def _pool(J):
    from multiprocessing import Pool
    from duel import manager as me
    with Pool(4) as p: return p.map(me._job, J, chunksize=1)


def faces(): comp.save('qa/duel/manager_faces.jpg', comp.to8(np.hstack(_pool([(('stand', h, 1.66, 3., 4300), dict(w=640, hh=1000)) for h in (PI, PI * .80, PI * .5, 0.)])), 0), 92)
def body(): comp.save('qa/duel/manager_body.jpg', comp.to8(np.hstack(_pool([((LINE[n], h), dict(w=560)) for n, h in (('stand', PI), ('hip', PI * .84), ('folded', PI * .95), ('shout', PI * .86), ('fist', PI * 1.1), ('point', PI * .66))])), 0), 92)
def sheet(): rn.sheet(boss(), 'out/manager_sheet.png', LINE['hip'], ('calm', 'firm'), ('#e0b24a', '#3a3a4c'), face=(5400, .015))


if __name__ == '__main__':
    from duel import manager as me
    getattr(me, sys.argv[1])(*sys.argv[2:])
