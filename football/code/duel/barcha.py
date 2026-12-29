"""The FC Barcha squad: 20 players of medium build in the red and black hooped kit, hair read off the owner's pictures.
  player('f07') -> Fig       names: f01 f02 f03 f04 f05 f06 f07 f08 f09 f10 f13 f16 f19 f20 f22 f31 f32 f33 f35 f87
  python -m duel.barcha heads [NAME ...] | body NAME | sheets [NAME ...] | team"""
import os, sys, math, functools
os.environ.setdefault('NUMBA_NUM_THREADS', '1'); os.environ.setdefault('OMP_NUM_THREADS', '1')
import numpy as np, cv2
from duel import munchen as mu, snow as sn, city as ct
from duel.city import *
from duel.city import _long, _w
from duel.hair import U
from duel.nine import _mask, _ell, _outer, NineBody
from duel.snow import _f, _s
from duel.ace import AceBody, _both
from duel import squad
NUM = {}; OUT = 'out/fc_barcha'; RIM = ('#f0a070', '#8c2030'); SKY = ('#f6e3b0', '#8e2236')

# ---- the kit, in pixels of the owner's photo (2.5 times enlarged: neck point at y = 200, middle at x = 403)
MATS.update(bared=('#ec5468', '#cf2140', '#8c1430', '#470a1c'), bablk=('#3a3b48', '#17181f', '#0b0b10', '#050507'), bayel=('#fff07a', '#f0d42e', '#b8931c', '#5e480c'), bagold=('#ffe27a', '#ecba00', '#ad8200', '#523c00'), bamar=('#93424f', '#611f2b', '#3f131c', '#200a0e'), bablu=('#64a0dc', '#2a6cb8', '#1b4a84', '#0d2646'))
figure.DARK = type(figure.DARK)(list(figure.DARK) + ['bablk', 'bared'])
_k = lambda q: np.c_[548 + (np.asarray(q, float)[:, 0] - 403) * 1.40, 180 + (np.asarray(q, float)[:, 1] - 200) * 1.433]
_z = lambda y: .20 - (y - 200) * .00086
HOOP = [(_z(b), _z(a)) for a, b in ((247, 385), (467, 565), (643, 736), (808, 866))]            # the red ones; everything else is black
BOLT = np.array([(78, 388), (130, 270), (198, 160), (182, 235), (205, 308), (300, 235), (485, 82), (450, 250), (415, 390), (388, 392), (402, 205), (290, 310), (235, 385), (205, 470), (170, 480), (160, 400), (152, 325), (120, 335)], float)


def _tilt(P_, x0, k): return [q + np.c_[0 * q[:, 0], (q[:, 0] - x0) * k] for q in P_]
def _badge(cx, cy, k):
    """the club's crest, drawn in pixels of its own picture"""
    f = lambda P_: [(np.asarray(q, float) - [650, 650]) * k + [cx, cy] for q in P_]; two = lambda q: [np.array(q, float), np.array(q, float) * [-1, 1] + [1300, 0]]
    rim = _both(np.array([(650, 12), (668, 75), (690, 140), (712, 190), (780, 202), (905, 208), (955, 125), (990, 210), (1050, 310), (1110, 375), (1195, 440), (1130, 512), (1130, 695), (1200, 755), (1120, 812), (1132, 870), (1120, 950), (1080, 1020), (1000, 1085), (900, 1130), (798, 1152), (650, 1288)], float) - [650, 0], 650)
    c = np.array([650, 650.]); fat = c + (rim - c) * 1.045
    return [(f([fat]), 'bablk'), (f([rim]), 'bagold'), (f(two([(675, 272), (800, 290), (932, 286), (985, 360), (1032, 415), (950, 465), (850, 478), (738, 460), (695, 380)])), 'bamar'), (f(two([(675, 272), (800, 290), (932, 286), (950, 330), (820, 368), (695, 380), (680, 330)])), 'bablk'),
            (f([_ell(650, 546, 58)] + [_ell(x, y, r, None, 12) for q, y, r in ((222, 528, 30), (374, 486, 25)) for x in (650 - q, 650 + q)]), 'acecream'), (f(two([(1067, 530), (930, 575), (800, 600), (720, 645), (680, 710), (660, 830), (800, 822), (950, 780), (1050, 715)])), 'bablu'),
            (f(_tilt(_mask('BAR', 285, 595, 600, 770, 0, _f('Medium')), 440, .16) + _tilt(_mask('CHA', 710, 1015, 600, 770, 0, _f('Medium')), 860, -.16)), 'pxwhite'), (f([np.vstack([np.array([(252, 800), (450, 865), (650, 884), (850, 865), (1048, 800), (1050, 900), (1025, 965), (940, 1060), (800, 1110), (650, 1120), (500, 1110), (360, 1060), (275, 965), (250, 900)], float)])]), 'bamar'),
            (f([np.array([(275, 965), (450, 1022), (650, 1040), (850, 1022), (1025, 965), (940, 1060), (800, 1110), (650, 1122), (500, 1110), (360, 1060)], float)]), 'bablk'), (f(_mask('FOOTBALL CLUB', 330, 970, 905, 985, 0, _f('Medium'))), 'pxwhite'), (f([np.array([(550, 1120), (650, 1126), (750, 1120), (650, 1208)], float)]), 'bamar')]


FRONT = [([_k(BOLT / 4.5 + [190, 270])], 'bablk')] + _badge(*_k([(533, 322)])[0], .083) + [([_k(q) for q in _outer(_mask('BARCHA', 230, 582, 420, 528, 3.2, _f('SemiBold')))], 'bablk'), ([_k(q) for q in _mask('BARCHA', 230, 582, 420, 528, 0, _f('SemiBold'))], 'pxwhite')]
@functools.lru_cache(None)
def back(no): x0, x1 = {1: (500, 596), 2: (446, 650)}[len(no)]; return [(_outer(_mask(no, x0, x1, 318, 560, 9)), 'bablk'), (_mask(no, x0, x1, 318, 560), 'pxwhite')]
LEG_L = _badge(-6, 4, .062) + _s([([(BOLT - [290, 280]) / 9], 'bablk')], -6, 70, .82)
@functools.lru_cache(None)
def legno(no): w = {1: 8.5, 2: 17}[len(no)]; return _s([(_mask(no, -w, w, -17, 22, 0, _f('SemiBold')), 'pxwhite')], {1: 6, 2: 17}[len(no)], 6, 2.6)


class HoopBody(NineBody):
    """hoops round the body under a black yoke, black sleeves with yellow cuffs, a yellow stand-up collar with a black stripe each side of the opening"""
    printed = ('bared', 'bablk')
    def torso(self):
        rn.KitBody.torso(self); k = self.k; xz = lambda q: (lambda x, z, y: (np.abs(x) / k, z / k, y))(*self.loc(q))
        def red(t, p, q): a, z, y = xz(q); return functools.reduce(np.logical_or, [(z > lo) & (z < hi) for lo, hi in HOOP])
        def neck(q): a, z, y = xz(q); return a, z, np.where(y > 0, .190 + np.maximum(a - .010, 0) * .85, .232 + 0 * a), y
        def yel(t, p, q): a, z, v, y = neck(q); return (z > v) & (a < .115)
        for i in range(len(self.c.name)):
            if self.c.lab[i] == 'torso' and self.c.mat[i] == self.sp['cloth']: self.c.rule[i] = [(red, 'bared'), (yel, 'bayel'), (self.stripe, 'bablk')] + list(self.c.rule[i] or []) + [(self.notch, self.sp['skin'])]
        self.deco = [d for d in self.deco if not (d['kind'] in ('shard', 'cutsh', 'poly') and self.c.lab[d['prim']] in ('torso', 'collar'))]

    def notch(self, t, p, q): x, z, y = self.loc(q); a, z = np.abs(x) / self.k, z / self.k; return (y > 0) & (a < np.clip((z - .188) * 1.1, 0, .021))
    def stripe(self, t, p, q): x, z, y = self.loc(q); a, z = np.abs(x) / self.k, z / self.k; return (y > 0) & (a > .029) & (a < .038) & (z > .19)
    def collar(self): rn.KitBody.collar(self); i = self.prim['col']; self.c.mat[i] = 'bayel'; self.c.rule[i] = list(self.c.rule[i] or []) + [(self.stripe, 'bablk'), (self.notch, self.sp['skin'])]
    def arm(self, s): AceBody.arm(self, s); i = self.prim['sl' + s]; self.c.rule[i] = [(lambda t, p, q: t > 1.0005, 'inside'), (lambda t, p, q: (t > .90) & (t <= 1.0005), 'bayel')]

    def legs(self):
        AceBody.legs(self); hem = lambda t, p, q: (lambda x, z, y: (z / self.k > -.405) & (y < .02))(*self.loc(q)); i = self.prim['pelv']; self.c.rule[i] = [(lambda t, p, q: self.loc(q)[1] / self.k > -.415, 'bablk')] + list(self.c.rule[i] or [])
        for i in range(len(self.c.name)):
            if self.c.mat[i] == self.sp['shorts'] and i != self.prim['pelv']: self.c.rule[i] = [(hem, 'bablk')] + list(self.c.rule[i] or [])
        for s in 'LR': i = self.prim['st' + s]; self.c.rule[i] = self.c.rule[i][:1]; j = self.prim['sk' + s]; self.c.rule[j] = [(lambda t, p, q: (t > .02) & (t < .13), 'bayel'), (lambda t, p, q: (t > .24) & (t < .40), 'bared')]

    def prints(self): return (1, FRONT), (-1, back(ac.KITS[self.char]))
    def leg_prints(self): return ('L', -1, LEG_L), ('R', 1, legno(ac.KITS[self.char]))


KITC = dict(cloth='bablk', shorts='bared', trim='bayel', sock='bablk', boot='aceblk', snug=.94)
def new(no, cols, iris, hem, hair, skin='skina', brow=.75, browcol=None, eyes=None, line=None, nose=(.105, -.06, -.40, -.46, .15), **who):
    n = 'f%02d' % int(no); NUM[n] = str(no); add(n, BODY, dict(a=FACE, nose=nose, ear=(.715, .10, -.32, -.10)), cols, iris, lambda r: [], dict(KITC, skin=skin), no=str(no), ink='pxwhite', cheek=0, brow=brow, browcol=browcol or cols[2], line=line or hem, eyes=eyes, city=True, **who)
    ac.KITS[n] = str(no); ac.BODY[n] = HoopBody; SEED[n] = 360 + int(no) % 37; SPECS[n] = {}; HAIR3[n] = dict(hair, hem=tab(hem))


# ---- helpers for the hair
def around(S, j, rows, w=.36, t0=1.2, lift=.05, wave=0., nw=1.3, open=.5, sw=0., **k):
    """locks hanging round the sides and back, row over row: (from height, [(angle, height of the ends), ...], how many, flick, turn-up, layer)"""
    L = []
    for y0, low, n, fl, up, o in rows:
        A, Y = np.array(low, float).T
        for i, t in enumerate(span(t0, 2 * PI - t0, n)): a = math.atan2(math.sin(t), math.cos(t)); L.append(fall(S, a * (.90 if y0 > 1.1 else .97) - sw, y0, a + j(.05), float(np.interp(abs(a), A, Y)) + j(.06) - .07 * (i % 2), w * (1 + j(.10)), lift, fl * (1 + j(.25)), up, bow=j(.05), wave=wave, nw=nw, ph=j(1.2), o=o, open=open, **k))
    return L


def burst(at, T, w, bend=.18, o=0, **k):
    """blades out of one point: (x, y, z) of each tip from there, bent a little sideways"""
    at = np.array(at, float); L = []
    for i, v in enumerate(T): v = np.array(v, float); m = np.array([-v[1], v[0], 0]) * bend * (1 if v[0] < 0 else -1); L.append(free([at, at + v * .5 + m, at + v], _w(w if np.ndim(w) == 0 else w[i], .45, .45, 1.4), o=o + i % 3, open=.35, **k))
    return L


def curls(S, hem, n, y0, y1, r0=.10, rows=1., cen=(0, .5, -.1), edge=None, seed=4, hi=.28, sp=1.):
    """a head of tight curls: little balls laid over the shape, drawn from far to near; `edge` colours the outermost ones"""
    r = np.random.default_rng(seed); hem = tab(hem); B = []
    for i in range(n):
        y = y1 - (y1 - y0) * (i + .5) / n; t = i * 2.39996; t = math.atan2(math.sin(t), math.cos(t))
        if y > float(hem(t)) + r0 * .3: B.append((S(t, y, .985), r0 * r.choice([.85, 1.15, 1.5], p=[.35, .4, .25]) * r.uniform(.9, 1.15), r.uniform(0, 6.28)))
    BQ = np.array([b[0] for b in B]); a = np.linspace(0, 2 * PI, 15)[:-1]; C1 = np.c_[np.cos(a), np.sin(a)]; g = np.linspace(-.3, 3.0, 10); cen = np.array(cen, float)
    def extra(s, c, stage):
        if stage not in ('behind', 'over'): return
        z = (BQ - cen) @ s.R[2]; P_ = s.P(BQ); idx = [i for i in np.argsort(z) if (z[i] > .02) == (stage == 'over')]; rim = lambda i: edge is not None and z[i] / np.linalg.norm(BQ[i] - cen) < .20
        for i in idx: c.fill(P_[i] + C1 * (B[i][1] * s.s + s.lo * (.8 if stage == 'behind' else .75)), s.ink)
        for i in idx: c.fill(P_[i] + C1 * (B[i][1] * s.s), s.flat(edge) if rim(i) else s.cols[2 if stage == 'behind' else 1])
        if stage == 'behind': return
        for i in idx:
            q, rr, ph = P_[i], B[i][1] * s.s, B[i][2]; lit = float(((BQ[i] - cen) @ s.R.T) @ s.lc)
            if not rim(i): c.fill(q + C1 * rr * .95, s.cols[1] * .55 + s.cols[2] * .45 if lit < .1 else s.cols[1])
            if s.s > 13 and r0 > .05: e = q + np.c_[np.cos(g + ph), np.sin(g + ph)] * rr * (.55 + .3 * abs(math.sin(ph * 3))); c.line(e, max(.9, s.lf * 1.25), s.cols[0] if lit > hi else s.cols[0] * .62 + s.cols[1] * .38, taper=(.4, .5), alpha=.85)
    return extra


def sweep(S, seams, col=None, w=1.6): return [(arc(S, *q, 1.05, 0, 14), w) + (((col,) * 3,) if col else ()) for q in seams]
OPEN = ([0, .3, .6, .82, .98, 1.10, 1.25, 1.45, 1.8, 2.4, PI], [.66, .64, .56, .42, .24, .08, .02, .06, -.10, -.36, -.46])


# ---- 01: black, combed back in one glossy wave over faded sides
H01 = ([0, .3, .6, .88, 1.0, 1.15, 1.5, 1.9, 2.3, 2.7, PI], [.58, .60, .62, .62, .64, .64, .54, .34, .04, -.24, -.40])
def h01():
    S = Skull(Y0=.50, TOP=1.34, AX=.84, FR=.87, BK=1.02, e=2.5, tuck=.05); j, r = R(301); L = []
    for i, t in enumerate(span(-.98, .98, 19)): L.append(rise(S, t, float(tab(H01)(t)) + .01, t * 1.04, 1.26 + .04 * (i % 2), .19, .035, .02, .03, root=.6, o=7, open=.55))
    L = _long(L)
    for sg in (-1, 1):
        for t0, y0, t, y, o in ((.98, .72, 1.80, .46, 8), (1.02, .84, 1.95, .38, 9), (1.08, .96, 2.05, .30, 10), (1.25, 1.06, 2.25, .20, 11), (1.50, 1.17, 2.5, .08, 12), (1.8, 1.26, 2.75, -.04, 13), (2.2, 1.31, 3.0, -.16, 14), (1.3, .60, 2.3, .02, 7), (1.7, .46, 2.55, -.16, 6), (2.1, .30, 2.85, -.30, 5)): L.append(fall(S, sg * t0, y0, sg * t, y, .30, .03, .02, bow=sg * .05, o=o, e=1., open=.55))
    L.append(fall(S, PI, 1.32, PI, -.32, .34, .02, .0, o=15, open=.6))
    g = [(q, w, ('#eef0f4',) * 3) for q, w in [(arc(S, t, .74 + .05 * (i % 3), t * 1.03, 1.0 + .06 * (i % 2), 1.09, 0, 8), 1.5 + .6 * (i % 2)) for i, t in enumerate(span(-.9, .9, 15))] + [(arc(S, sg * a, y, sg * (a + .55), y - .16, 1.07, 0, 9), 1.8) for sg in (-1, 1) for a, y in ((1.12, .86), (1.2, .98), (1.35, 1.08), (1.75, .74), (1.6, 1.16), (2.0, .62), (2.2, .92), (2.35, .48), (2.5, .76), (2.6, .30))]]
    return dict(S=S, locks=L, upright=1, shaved=(FADE, .52), rim=.06, extra=lambda s, c, stage: [s.stroke(c, q, s.lf * w, '#dfe2ea', (.45, .5), .12, .9) for q, w, _ in g] if stage == 'over' and s.s > 12 else None)


new('1', ('#74747e', '#16161a', '#09090b', '#030304'), '#4a4a52', H01, h01(), brow=1.0, browcol='#101013', line=SHORT)


# ---- 02: sandy, drawn back to the crown and bursting out of the tie in a great fan
def h02():
    S = Skull(Y0=.35, TOP=1.18, AX=.84, FR=.85, BK=1.0, e=2.3); j, r = R(302); KN = np.array([0, 1.12, -.42]); comb = []
    for t in np.r_[span(-1.05, 1.05, 15), span(1.2, 2 * PI - 1.2, 19)]: a = math.atan2(math.sin(t), math.cos(t)); comb.append((comb_(S, a, float(tab(PEAK)(a)) + .03, KN - [0, .02, 0]), .8 + .5 * (r.random() > .5)))
    A = [(math.radians(a), ln, z) for a, ln, z in ((-32, 1.02, -.10), (-14, 1.14, -.06), (4, 1.20, -.04), (22, 1.22, 0), (40, 1.16, .02), (58, 1.12, .04), (76, 1.10, .06), (94, 1.12, .04), (112, 1.06, .06), (130, 1.06, .04), (148, 1.12, .02), (166, 1.14, -.04), (184, 1.14, -.06), (202, 1.08, -.10), (216, .96, -.14))]
    F = burst(KN, [(math.cos(a) * l, math.sin(a) * l, z - .10) for a, l, z in A], .36, .16, 4)
    F += burst(KN, [(math.cos(a) * .92, math.sin(a) * .92, -.55) for a in np.radians((-48, -26, -4, 20, 46, 72, 98, 124, 150, 176, 202, 226))], .36, .12, 8)
    F += burst(KN - [0, .04, .06], [(x, y, -.86) for x, y in ((-.42, .40), (.0, .56), (.42, .40), (-.62, .02), (-.2, .10), (.24, .10), (.62, .02), (-.46, -.42), (.0, -.36), (.44, -.42), (-.24, -.84), (.22, -.88))], .36, .10, 12)
    L = [free([(sg * .74, .20, .36), (sg * .77, -.10, .36), (sg * .72, -.40, .40), (sg * .62, -.72, .42)], _w(.10, .9, .2, 1.1), o=3, open=.1, hl=0) for sg in (-1, 1)] + [free([(sg * .80, .34, .22), (sg * .85, .10, .24), (sg * .80, -.22, .28)], .14, o=2, open=.2, hl=0) for sg in (-1, 1)]
    L += [fall(S, t, .1, t + j(.05), -.58 - .16 * (abs(t) > 2.6) + j(.05), .28, .02, .06, .02, o=0) for t in (2.1, 2.4, 2.7, 3.0, -2.1, -2.4, -2.7, -3.0)]
    def extra(s, c, stage):
        up = s.R[2] @ unit(np.array([0, .62, -.78])) > -.10
        if stage != ('over' if up else 'behind'): return
        T = sorted([s.shape(q) for q in F], key=lambda t: (t['z'] + .02 * t['o']))
        for t in T:
            if t['run'] > .22: c.line(t['P'], s.lo * 1.6, s.ink, closed=True, taper=(0, 0)); s.paint(c, dict(t, root=None))
    return dict(S=S, locks=L, lines=comb, extra=extra, teeth=.02, rim=.12, long=True)


new('2', ('#f8e2b4', '#e3c48c', '#a8824e', '#33220f'), '#8a6a3c', PEAK, h02(), skin='skinw', brow=.95, browcol='#94703c', line=SHORT)


# ---- 03: white, swept up to one side in a crest; dark sides with four pale bars
def h03():
    S = Skull(Y0=.55, TOP=1.34, AX=.78, FR=.82, BK=.97, e=2.4); j, r = R(303)
    L = crest(j, S, ((-.94, .96), (-.82, 1.14), (-.62, 1.30), (-.42, 1.42), (-.20, 1.62), (-.02, 1.72), (.14, 1.74), (.30, 2.02), (.46, 1.84), (.64, 1.58), (.80, 1.30), (.94, .98)), 9, .32, seed=303, rag=.09, back=.18, zt=.50, drop=.28, sides=HIGH, late=.26) + point(.40, .44)
    def extra(s, c, stage):
        if stage != 'face' or s.s < 9: return
        for sg in (-1, 1):
            for y in (.52, .40, .28, .16): u = np.linspace(0, 1, 26); s.stroke(c, S(sg * (max(.90, 1.26 - y * .6) + u * (2.45 - max(.90, 1.26 - y * .6))), y - .07 * u, 1.), max(1.3, s.s * .040), '#eceef4', (.03, .08), .04)
    return dict(S=S, locks=L, upright=1, shaved=(FADE, .92), shavecol='#4b4b52', extra=extra)


new('3', ('#ffffff', '#ececf0', '#a4a6b4', '#2a2a32'), '#7c8696', ([0, .10, .35, .75, .95, 1.05, 1.3, 1.7, 2.3, PI], [.42, .50, .62, .60, .58, .56, .56, .56, .50, .48]), h03(), brow=.95, browcol='#9a9caa', line=(FADE[0], [y + .05 * (y < .6) for y in FADE[1]]))


# ---- 04: a short cream bowl of fine feathers
def h04():
    S = Skull(Y0=.28, TOP=1.40, AX=.96, FR=.95, BK=1.05, e=2.0, tuck=.14); j, r = R(304); L = []
    for i, t in enumerate(span(-1.08, 1.08, 21)): L.append(fall(S, t * .86, .92, t + j(.02), .26 - .10 * (i % 2) - .22 * max(0, abs(t) - .8) + j(.03), .20, .04, .02, o=4 + i % 2, open=.55, hl=0))
    for i, t in enumerate(span(-1.0, 1.0, 13)): L.append(fall(S, t * .55, 1.30, t + .04 + j(.02), .66 + j(.08), .24, .04, .03, .02, o=6 + i % 2, open=.6))
    L += around(S, j, ((.70, ((1.1, -.18), (1.35, -.02), (1.8, -.14), (2.4, -.44), (PI, -.58)), 25, .07, .02, 2), (.98, ((1.1, .20), (1.6, .22), (2.4, -.02), (PI, -.10)), 21, .10, .04, 4), (1.24, ((1.1, .62), (PI, .44)), 17, .10, .04, 6)), w=.24, t0=1.12, open=.55)
    L += [free([(sg * .84, .10, .30), (sg * .87, -.14, .32), (sg * .78, -.42, .36)], _w(.17, .9, .25, 1.1), o=5, open=.4, hl=0) for sg in (-1, 1)]
    d = [(arc(S, t, y, t * 1.02 + .02, y - .13, 1.09, 0, 6), 1.5, ('#b59c78',) * 3) for t, y in zip(r.uniform(-PI, PI, 60), r.uniform(.50, 1.18, 60))]
    return dict(S=S, locks=L, rim=.12, extra=lambda s, c, stage: [s.stroke(c, q, s.lf * w, '#ad9470', (.4, .5), .12, .9) for q, w, _ in d] if stage == 'over' and s.s > 12 else None)


new('4', ('#fff8ea', '#f0dfc4', '#bfa682', '#3c2f20'), '#7f95a8', ([0, .6, .9, 1.1, 1.3, 1.5, 2.1, PI], [.46, .44, .36, .10, .06, .0, -.28, -.40]), h04(), brow=.70, browcol='#b59a72', line=SHORT)


# ---- 05: head shaved but for a strip of black from brow to nape, tied up in a small spiky tail
H05 = ([0, .16, .34, .52, .66, .80, 1.2, 2.2, 2.62, 2.86, PI], [.46, .54, .68, .80, .92, 1.05, 1.07, 1.07, .98, .46, .02])
def h05():
    S = Skull(Y0=.35, TOP=1.15, AX=.80, FR=.82, BK=.98, e=2.25, tuck=.06); j, r = R(305); KN = np.array([0, 1.17, -.42]); L = []
    for t, y, x1, y1, z1, w, o in ((0, .46, .0, 1.22, .22, .24, 9), (-.16, .54, -.10, 1.24, .20, .22, 8), (.16, .54, .10, 1.24, .20, .22, 8), (-.32, .66, -.26, 1.22, .18, .22, 7), (.32, .66, .26, 1.22, .18, .22, 7), (-.48, .78, -.44, 1.16, .16, .20, 6), (.48, .78, .44, 1.16, .16, .20, 6), (-.60, .90, -.54, 1.12, .06, .16, 5), (.60, .90, .54, 1.12, .06, .16, 5)): a = S(t, y, 1.0); b = np.array([x1, y1, z1]); L.append(free([a, (a + b) / 2 + [0, .06, .10], b], _w(w, .6, .4, 1.4), o=o, open=.4))
    for sg in (-1, 1):
        for x, y, z in ((.44, .92, .34), (.46, .98, .20), (.44, 1.02, .04), (.38, 1.06, -.12), (.30, 1.08, -.26)): L.append(free([(sg * x, y, z), (sg * (x + .07), y + .07, z - .08), (sg * (x + .11), y + .20, z - .20)], .17, o=4, open=.4))
        for x, z in ((.20, .16), (.18, -.04), (.02, .06)): L.append(free([(sg * x, 1.08, z + .20), (sg * x * .9, 1.22, z), (sg * x * .5, 1.24, z - .26)], .20, o=3, open=.45))
    for x0, x1, y1, w in ((0, .0, -.40, .30), (-.16, -.09, -.05, .24), (.16, .09, -.05, .24), (-.26, -.18, .36, .20), (.26, .18, .36, .20)): t = PI - x1; L.append(free([(x0 * .6, 1.14, -.48), S(PI - x0, .80, 1.04), S(PI - (x0 + x1) / 2, (.8 + y1) / 2, 1.03), S(PI - x1, y1, 1.02)], _w(w, .7, .3, 1.2), o=6, open=.4))
    TW = burst(KN, ((-.38, .20, .06), (-.30, .38, .02), (-.14, .50, .0), (.02, .55, .02), (.17, .50, .0), (.32, .36, .02), (.40, .18, .06), (-.24, .26, -.30), (.02, .36, -.34), (.26, .24, -.30), (-.10, .12, -.40), (.14, .10, -.40), (-.20, .30, .22), (.20, .30, .22)), .15, .14)
    def extra(s, c, stage):
        near = sees(s, (0, .95, -.30), -.55)
        if stage != ('over' if near else 'behind'): return
        for t in sorted([s.shape(q) for q in TW], key=lambda t: t['z']): c.line(t['P'], s.lo * 1.5, s.ink, closed=True, taper=(0, 0)); s.paint(c, t)
        for k in (0, 1, 2): q = s.P(KN + np.array([0, -.03 + .045 * k, 0])); u = s.P(KN + np.array([.095, -.03 + .045 * k, 0])) - q; w = max(np.hypot(*u), .08 * s.s); c.line(np.array([q - [w, 0], q + [0, w * .18], q + [w, 0]]), s.s * .055, s.ink, taper=(0, 0)); c.line(np.array([q - [w * .92, 0], q + [0, w * .18], q + [w * .92, 0]]), s.s * .034, '#f2f2f4', taper=(0, 0))
    return dict(S=S, locks=L, upright=1, shaved=(FADE, .16), extra=extra, teeth=.02, rim=.05)


new('5', ('#b8b8c2', '#1a1a1f', '#0b0b0e', '#040405'), '#4b4038', H05, h05(), skin='skinw', brow=1.1, browcol='#151418', line=FADE)


# ---- 06: messy brown, parted off centre, one cowlick on top
def h06():
    S = Skull(Y0=.30, TOP=1.36, AX=1.0, FR=.97, BK=1.07, e=2.05, tuck=.12); j, r = R(306); L = []
    for t, y, w, b, o in ((-1.24, -.22, .32, .04, 5), (-1.06, -.02, .30, .05, 6), (-.88, -.12, .28, .06, 7), (-.70, .08, .28, .06, 8), (-.54, .16, .24, .05, 9), (-.42, .30, .18, .04, 10)): L.append(fall(S, -.24, 1.32, t, y + j(.03), w * 1.2, .09, .10, .05, bow=b, o=o, e=.95, open=.45))
    for t, y, w, b, o in ((-.12, .26, .24, -.06, 11), (.02, .02, .32, -.08, 12), (.20, .12, .30, -.06, 11), (.36, -.12, .34, -.06, 13), (.56, .04, .32, -.05, 12), (.74, -.08, .32, -.04, 10), (.92, .02, .32, -.03, 9), (1.10, -.14, .32, -.02, 7), (1.26, -.24, .30, 0, 6)): L.append(fall(S, -.16, 1.33, t, y + j(.03), w * 1.2, .10, .08, .03, bow=b, o=o, e=1.1, open=.45))
    for t0, t, y, w, o in ((-.1, .30, .62, .34, 15), (.05, .72, .56, .36, 15), (.2, 1.10, .46, .36, 14), (-.4, -.86, .54, .30, 14), (-.5, -1.20, .42, .32, 13)): L.append(fall(S, t0, 1.35, t, y, w, .11, .16, .12, bow=.05 * np.sign(t), o=o, open=.5))
    L += around(S, j, ((.70, ((1.2, -.38), (1.5, -.30), (2.0, -.46), (2.6, -.72), (PI, -.80)), 17, .34, .16, 1), (1.05, ((1.2, .02), (1.8, .0), (2.5, -.24), (PI, -.30)), 15, .40, .22, 3), (1.30, ((1.2, .46), (2.0, .40), (PI, .24)), 13, .34, .20, 5)), w=.38, t0=1.34)
    L += tuft((-.20, 1.32, .02), ((-.16, .22, .16), (-.34, .20, .06), (-.24, .16, .30), (.62, .30, .06), (.84, .20, -.12), (.34, .22, -.34), (-.20, .20, -.30)), .17) + [free([(.02, 1.30, .02), (.18, 1.52, .04), (.42, 1.66, .02), (.72, 1.66, -.02)], .22, o=16, open=.12)]
    L += [free([(sg * .80, -.02, .30), (sg * .85, -.22, .32), (sg * .74, -.46, .38)], _w(.13, .9, .25, 1.1), o=4, open=.3, hl=0) for sg in (-1, 1)]
    return dict(S=S, locks=L, spots=[(arc(S, t, y, t * 1.04, y - .20, 1.09), 1.8) for t, y in ((-.9, .84), (-.62, .92), (.12, .94), (.34, .86), (.66, .90), (.98, .82), (1.6, .8), (-1.7, .8), (2.4, .7), (-2.5, .7))])


new('6', ('#c89a78', '#9a6d50', '#5f3e2c', '#24140c'), '#7a5434', OPEN, h06(), skin='skinw', brow=.85, browcol='#6b4632', line=SHORT)


# ---- 07: a cap of small black curls, the sides cropped in thin level lines
def h07():
    S = Skull(table=[(.30, .84, .88, .98), (.52, .89, .92, 1.03), (.80, .88, .92, 1.03), (1.05, .78, .82, .93), (1.27, .58, .60, .70), (1.42, .30, .30, .38), (1.47, .02, .02, .02)]); low = tab(FADE); C = curls(S, H07, 430, .30, 1.46, .085, seed=307)
    def extra(s, c, stage):
        C(s, c, stage)
        if stage == 'face' and s.s > 9:
            for sg in (-1, 1):
                for y in np.arange(.46, -.36, -.082):
                    t = np.linspace(.92, PI, 60); v = y - .05 * (t - .92) / 2.2; H_ = s.H; q = np.stack([np.sin(sg * t) * np.interp(v, H_.yy, H_.A) * 1.01, v, np.cos(t) * np.where(np.cos(t) > 0, np.interp(v, H_.yy, H_.F), np.interp(v, H_.yy, H_.B)) * 1.01], -1); ok = low(t) < y - .03
                    for a, b in fh._runs(ok, 4): s.stroke(c, q[a:b], max(1., s.s * .020), '#17161a', (.05, .05), .13, .9)
    return dict(S=S, locks=[], extra=extra, shaved=(FADE, .34), strokes=0, teeth=.02)


H07 = ([0, .4, .8, 1.1, 1.5, 2.2, PI], [.60, .60, .60, .58, .55, .50, .44])
new('7', ('#50505c', '#1b1b20', '#0c0c0f', '#040405'), '#4c3020', H07, h07(), skin='skind', brow=1.0, browcol='#121014', line=SHORT)


# ---- 08: dark brown with a ruler-straight fringe, bright yellow underneath at the neck
def h08():
    S = Skull(Y0=.26, TOP=1.42, AX=.97, FR=.96, BK=1.06, e=1.95, tuck=.10); j, r = R(308); L = []; YL = ('#ffe45a', '#eec820', '#a8820e')
    for i, t in enumerate(span(-.78, .78, 13)): L.append(dict(fall(S, t * .18, 1.40, t, .13 + .03 * (i % 2) + j(.015), .24, .05, .0, o=9 - abs(i - 6) * .5, open=.78), W=np.interp(U, [0, .15, .5, .94, 1], [.02, .10, .20, .19, .05])))
    for sg in (-1, 1):
        for t, y, w, fl, o in ((.94, -.24, .30, .02, 5), (1.08, -.36, .32, .08, 4), (1.24, -.32, .34, .22, 6), (1.44, -.46, .36, .34, 5), (1.68, -.38, .38, .40, 6), (1.96, -.54, .40, .34, 5), (2.26, -.44, .42, .36, 6), (2.58, -.62, .42, .28, 5), (2.92, -.52, .44, .30, 6)): L.append(fall(S, sg * t * .72, 1.34, sg * t, y + j(.03), w, .05, fl, .12, o=o, open=.55))
        for t, y, fl, o in ((1.42, -.62, .30, 1), (1.60, -.80, .42, 2), (1.85, -.72, .46, 1), (2.10, -.96, .36, 2), (2.40, -.84, .40, 1), (2.70, -1.04, .28, 2), (3.0, -.90, .32, 1)): L.append(fall(S, sg * t, -.24, sg * t, y + j(.04), .32, .0, fl, .14, o=o - 3, open=.4, col=YL))
        L.append(fall(S, sg * .02, 1.41, sg * .62, .92, .22, .06, .02, bow=sg * .04, o=12, open=.6))
    L.append(fall(S, PI, 1.38, PI, -.58, .46, .05, .26, .1, o=7, open=.55))
    return dict(S=S, locks=L, long=True, rim=.12, spots=[(arc(S, t, y, t * 1.02, y - .20, 1.08), 2.2) for t, y in ((-.8, .80), (-.55, .86), (-.42, .80), (-.1, .84), (.04, .78), (.3, .86), (.58, .80), (.85, .84), (1.4, .76), (-1.4, .76), (1.9, .74), (-2.0, .74), (2.5, .74), (-2.6, .74))])


new('8', ('#8a7a6c', '#3b332e', '#221c19', '#0d0a08'), '#c8a024', ([0, .6, .84, 1.0, 1.15, 1.5, 2.1, PI], [.30, .30, .28, .10, .0, -.24, -.44, -.50]), h08(), brow=.65, browcol='#2f2824', eyes='liner', line=SHORT)


# ---- 09: black, brushed up and across in rough spikes, a hard black stare
def h09():
    S = Skull(Y0=.45, TOP=1.28, AX=.86, FR=.83, BK=1.0, e=2.6); j, r = R(309)
    L = crest(j, S, ((-1.02, .98), (-.93, 1.36), (-.74, 1.38), (-.54, 1.84), (-.40, 1.74), (-.26, 1.90), (.02, 1.80), (.30, 1.86), (.48, 1.80), (.68, 1.66), (.90, 1.62), (.96, 1.32), (1.12, 1.04)), 7, .48, seed=309, rag=.12, sides=FULL, late=.16, drop=.22) + point(.50, .36)
    return dict(S=S, locks=L, upright=1, rim=.05, teeth=.03)


new('9', ('#4a4a52', '#141417', '#08080a', '#020203'), '#58585e', ([0, .10, .4, .78, .95, 1.06, 1.2, 1.4, 1.8, 2.4, PI], [.52, .56, .62, .66, .44, .10, -.06, .06, .0, -.30, -.42]), h09(), brow=1.6, browcol='#0e0e11', eyes='liner', line=SHORT)


# ---- 10: black waves thrown over from a high side parting, loose curls before one eye
def h10():
    S = Skull(Y0=.36, TOP=1.35, AX=.96, FR=.93, BK=1.05, e=2.1, tuck=.12); j, r = R(310); L = []
    for t, y, w, b, fl, o in ((-1.30, -.24, .34, .05, .22, 5), (-1.12, -.02, .34, .06, .20, 6), (-.94, -.20, .32, .06, .14, 7), (-.78, .10, .30, .06, .12, 8), (-.62, .26, .26, .05, .10, 9), (-.46, .46, .24, .03, .06, 10), (-.22, .60, .22, .0, .04, 11)): L.append(fall(S, .34, 1.31, t, y + j(.03), w * 1.25, .14, fl, .12, bow=b, wave=.06, nw=1.2, ph=j(.8), o=o, e=1.05, open=.45))
    for t0, t, y, w, o in ((.24, -.70, .84, .32, 14), (.16, -1.10, .70, .34, 14), (.0, -1.36, .40, .36, 13), (-.2, -1.6, .18, .36, 12)): L.append(fall(S, t0, 1.34, t, y, w, .16, .18, .14, bow=-.04, wave=.05, ph=j(1.), o=o, open=.5))
    for t, y, w, fl, o in ((.58, .56, .22, .06, 10), (.76, .34, .28, .12, 9), (.94, .16, .30, .20, 8), (1.12, -.06, .32, .26, 7), (1.30, -.22, .32, .24, 6)): L.append(fall(S, .40, 1.31, t, y + j(.03), w * 1.2, .10, fl, .12, bow=.06, wave=.05, ph=j(.8), o=o, e=.9, open=.45))
    L += [free([(-.10, .82, .86), (-.24, .56, .92), (-.18, .26, .92), (-.30, .00, .88), (-.38, .04, .88)], _w(.10, .6, .35, 1.4), o=15, open=.08), free([(-.26, .78, .84), (-.46, .44, .88), (-.40, .12, .88), (-.54, -.14, .82), (-.62, -.10, .80)], _w(.13, .6, .35, 1.4), o=15, open=.08), free([(.02, .84, .86), (-.02, .66, .92), (.02, .50, .90)], _w(.07, .6, .3, 1.3), o=14, open=.1, hl=0)]
    L += around(S, j, ((.70, ((1.3, -.34), (1.6, -.24), (2.1, -.46), (2.6, -.72), (PI, -.84)), 17, .20, .12, 1), (1.05, ((1.2, .06), (1.8, .04), (2.5, -.22), (PI, -.30)), 15, .26, .16, 3), (1.30, ((1.2, .50), (2.0, .44), (PI, .28)), 13, .24, .16, 5)), w=.38, t0=1.42, wave=.07)
    L += tuft((.34, 1.31, .02), ((-.70, .24, .12), (-.96, .18, -.06), (-.40, .26, -.20), (.26, .16, .10), (.36, .18, -.18)), .18)
    g = [(arc(S, t0, y0, t1, y1, 1.13, b, 12), 2.2) for t0, y0, t1, y1, b in ((.10, 1.08, -.62, .74, .05), (-.05, 1.16, -.95, .72, .05), (-.4, 1.12, -1.2, .56, .03), (.55, 1.0, .95, .56, .03), (1.5, .9, 1.7, .46, 0), (-1.7, .9, -1.9, .46, 0), (2.4, .8, 2.5, .36, 0), (-2.6, .8, -2.7, .36, 0))]
    return dict(S=S, locks=L, teeth=.04, extra=lambda s, c, stage: [s.stroke(c, q, s.lf * w, '#8a8a96', (.4, .5), .15, .8) for q, w in g] if stage == 'over' and s.s > 12 else None)


new('10', ('#767682', '#25252a', '#121215', '#050506'), '#54443a', OPEN, h10(), skin='skint', brow=.95, browcol='#17171a', line=SHORT)


# ---- 13: smooth pale lavender, one long green lock across the face and green at the nape
GR = ('#46a468', '#1f7440', '#0f4a28')
def h13():
    S = Skull(Y0=.26, TOP=1.42, AX=.97, FR=.97, BK=1.06, e=1.95, tuck=.12); j, r = R(313); L = []
    for t, y, w, b, o in ((-1.24, -.64, .34, .04, 4), (-1.08, -.34, .34, .03, 5), (-.92, -.50, .32, .03, 6), (-.76, -.18, .30, .02, 7), (-.60, -.30, .28, .02, 8), (-.44, .10, .24, .02, 9), (-.30, .04, .22, .0, 10)): L.append(fall(S, -.02, 1.39, t, y, w * 1.2, .06, .0, bow=b, o=o, e=.95, open=.5))
    for t, y, w, b, o in ((.10, .16, .18, .02, 10), (.24, .06, .22, .03, 9), (.38, -.10, .24, .04, 9), (.52, -.34, .28, .05, 11), (.66, -.92, .34, .06, 12), (.80, -.70, .34, .05, 10), (.96, -.50, .34, .04, 8), (1.12, -.28, .34, .02, 6), (1.26, -.16, .34, .0, 5)): L.append(fall(S, .03, 1.39, t, y, w * 1.2, .06, .0, bow=b, o=o, e=.92, open=.5))
    L.append(free([(.03, 1.28, .52), (.04, 1.00, .86), (.01, .62, .99), (-.05, .22, .99), (-.18, -.18, .93), (-.36, -.54, .84)], _w(.25, .35, .5, 1.3), o=15, open=.25, col=GR))
    L += around(S, j, ((1.30, ((1.3, -.22), (1.55, -.10), (2.0, -.22), (2.6, -.40), (PI, -.46)), 19, .04, .02, 4), (.9, ((1.3, -.30), (1.6, -.24), (2.1, -.36), (PI, -.56)), 17, .02, .0, 2)), w=.36, t0=1.38, open=.55)
    L += [fall(S, t, -.14, t + j(.04), -.78 - .12 * (abs(t) > 2.4) + j(.06), .28, .0, .08, .02, o=0, open=.4, col=GR) for t in (1.75, 1.95, 2.15, 2.4, 2.65, 2.9, PI, -1.75, -1.95, -2.15, -2.4, -2.65, -2.9)]
    return dict(S=S, locks=L, long=True, rim=.12, spots=[(arc(S, t, y, t * 1.03, y - .22, 1.08), 2.4) for t, y in ((-.95, .84), (-.7, .90), (-.5, .82), (.36, .88), (.62, .84), (.9, .86), (1.6, .82), (-1.7, .82), (2.3, .8), (-2.4, .8))])


new('13', ('#ffffff', '#dcdaf0', '#9d9ac2', '#2c2a42'), '#3f9660', ([0, .3, .6, .85, 1.05, 1.2, 1.4, 1.7, 2.2, PI], [.62, .58, .46, .30, .08, .0, .04, -.10, -.40, -.50]), h13(), brow=.55, browcol='#8f8cb4', eyes='liner', line=SWEPT)


# ---- 16: head shaved close, a dark pattern cut into it: a pointed edge, a row of bricks, two rings, teeth, a cap
H16 = ([0, .07, .20, .60, .72, .80, .90, 1.02, 1.14, 1.26, 1.45, 1.8, 2.4, PI], [.44, .51, .54, .62, .60, .46, .34, .20, -.04, -.02, .10, .06, -.22, -.34])
def h16():
    S = Skull(Y0=.35, TOP=1.13, AX=.79, FR=.80, BK=.97, e=2.2, tuck=.08); hem = tab(H16); T = np.linspace(-PI, PI, 260); sag = lambda t: -.030 * np.cos(np.clip(t, -PI / 2, PI / 2)) ** 2
    DARK = '#3b2520'; ring = lambda t, a, b: np.vstack([S(t, a(t), 1.004), S(t[::-1], b(t[::-1]), 1.004)])
    def extra(s, c, stage):
        if stage != 'shell': return
        d = s.flat(DARK); li = s.cols[1]; face = (S(T, .7) - C0) @ s.R[2] > -.35
        def band(a, b, col):
            for i0, i1 in fh._runs(face, 4): c.fill(s.P(ring(T[i0:i1], a, b)), col)
        lo = lambda t: np.maximum(hem(t) - .05, -9); top = lambda t: np.where(np.abs(t) < .9, .655 + sag(t), np.interp(np.abs(t), [.9, 1.2, 1.5, PI], [.62, .50, .52, .50])); band(lo, top, d)
        band(lambda t: .655 + sag(t), lambda t: .755 + sag(t), d)
        for k in range(26):
            t = np.linspace((k + .13) * 2 * PI / 26, (k + .87) * 2 * PI / 26, 8) - PI - PI / 26; m = float(t[4])
            if (S(m, .7) - C0) @ s.R[2] > .02: c.fill(s.P(ring(t, lambda t: .672 + sag(t), lambda t: .736 + sag(t))), li)
        band(lambda t: .822 + sag(t), lambda t: .866 + sag(t), d); band(lambda t: .912 + sag(t), lambda t: .950 + sag(t), d); band(lambda t: 1.056 + sag(t) * .6, lambda t: 1.088 + sag(t) * .6, d)
        for k in range(22):
            t = (k + np.array([0, .5, 1.])) * 2 * PI / 22 - PI
            if (S(t[1], .98) - C0) @ s.R[2] > .02: c.fill(s.P(S(t, np.array([1.040, .972, 1.040]) + sag(t) * .7, 1.004)), d)
        for sg in (-1, 1):                                                                       # the two light notches over the ear
            for y in (.34, .20): q = S(sg * np.array([1.02, 1.16, 1.30, 1.30, 1.16, 1.04]), y + np.array([.05, .06, .05, -.02, -.015, -.02]), 1.004); (c.fill(s.P(q), li) if (q[1] - C0) @ s.R[2] > .1 else None)
    def mark(s, c, stage):
        extra(s, c, stage)
        if stage == 'face' and s.H.facing(0., .27) > .10:
            a = np.linspace(0, 2 * PI, 22)[:-1]; P_ = s.H.P(np.c_[.036 * np.cos(a), .262 + .036 * np.sin(a)], .006); c.fill(P_, s.flat('#2c1a16'))
            if s.s > 18: [c.fill(s.H.P(np.c_[.008 * np.cos(a) + .018 * math.cos(b), .262 + .008 * np.sin(a) + .018 * math.sin(b)], .008), s.flat('#8a5a3c')) for b in (PI / 2, PI / 2 + 2.1, PI / 2 - 2.1)]
    return dict(S=S, locks=[], extra=mark, rim=.06, teeth=0.)


new('16', ('#b07c54', '#8e6040', '#613d28', '#1c100c'), '#c9a640', H16, h16(), skin='skind', brow=.42, browcol='#1e1210', eyes='liner')


# ---- 19: pale lilac waves from a side parting, one long curl before the face
def h19():
    S = Skull(Y0=.30, TOP=1.38, AX=1.02, FR=.97, BK=1.10, e=2.05, tuck=.10); j, r = R(319); L = []
    for t, y, w, b, fl, o in ((-1.32, -.44, .38, .05, .20, 4), (-1.14, -.20, .36, .06, .18, 6), (-.98, -.40, .36, .06, .12, 7), (-.82, -.04, .32, .06, .12, 8), (-.66, .10, .28, .06, .10, 9), (-.50, .30, .24, .05, .06, 10), (-.30, .52, .22, .02, .04, 11)): L.append(fall(S, .16, 1.35, t, y + j(.03), w * 1.25, .14, fl, .12, bow=b, wave=.07, nw=1.2, ph=j(.8), o=o, e=1.0, open=.45))
    L.append(free([(-.10, 1.02, .80), (-.36, .66, .94), (-.40, .28, .96), (-.24, -.06, .94), (-.26, -.36, .90), (-.52, -.46, .84), (-.62, -.38, .82)], _w(.26, .5, .35, 1.3), o=14, open=.12))
    for t0, t, y, w, o in ((.10, -.62, .78, .34, 15), (.0, -1.02, .62, .38, 15), (-.2, -1.40, .36, .38, 13)): L.append(fall(S, t0, 1.37, t, y, w, .16, .18, .14, bow=-.04, wave=.06, ph=j(1.), o=o, open=.5))
    for t, y, w, fl, o in ((.36, .54, .22, .06, 11), (.52, .22, .28, .10, 10), (.68, -.02, .30, .12, 9), (.86, -.12, .32, .20, 8), (1.04, -.34, .34, .22, 7), (1.24, -.30, .34, .24, 6)): L.append(fall(S, .22, 1.35, t, y + j(.03), w * 1.2, .12, fl, .12, bow=.06, wave=.06, ph=j(.8), o=o, e=.85, open=.45))
    for t0, t, y, w, o in ((.35, 1.0, .62, .34, 13), (.5, 1.35, .38, .36, 12)): L.append(fall(S, t0, 1.36, t, y, w, .12, .20, .14, wave=.05, o=o, open=.5))
    L += around(S, j, ((.70, ((1.3, -.50), (1.6, -.40), (2.1, -.62), (2.6, -.86), (PI, -.96)), 17, .20, .12, 1), (1.05, ((1.2, -.04), (1.8, -.04), (2.5, -.32), (PI, -.42)), 15, .28, .16, 3), (1.32, ((1.2, .46), (2.0, .40), (PI, .24)), 13, .26, .16, 5)), w=.40, t0=1.38, wave=.09)
    return dict(S=S, locks=L, long=True, dye=[(-.8, ('#cbb0cc', '#ab8cae', '#7e6284')), (-.1, ('#f0e0ee', '#d8c2d8', '#a489aa')), (1.4, ('#fbf2f8', '#e8d6e6', '#b59ab8'))], spots=[(arc(S, t0, y0, t1, y1, 1.13, .03, 12), 2.2) for t0, y0, t1, y1 in ((.0, 1.12, -.56, .80), (-.2, 1.14, -.95, .72), (.5, 1.0, .9, .6), (1.5, .9, 1.7, .5), (-1.7, .9, -1.9, .5), (2.4, .8, 2.5, .4), (-2.6, .8, -2.7, .4))])


new('19', ('#fbf2f8', '#e8d6e6', '#b59ab8', '#3a2a3e'), '#9a7aa8', OPEN, h19(), brow=.60, browcol='#a88cac', eyes='liner', line=SHORT)


# ---- 20: a bright blue shag of short spikes with long pointed sideburns
H20 = ([0, .3, .6, .82, .98, 1.10, 1.22, 1.4, 1.8, 2.4, PI], [.62, .62, .54, .38, .18, .0, -.06, .0, -.18, -.50, -.60])
def h20():
    S = Skull(table=[(-.70, .66, .60, .80), (-.35, .76, .66, .92), (0, .85, .83, 1.01), (.4, .93, .91, 1.08), (.8, .92, .91, 1.08), (1.12, .77, .75, .90), (1.32, .48, .48, .58), (1.42, .16, .16, .20), (1.45, .02, .02, .02)]); j, r = R(320); L = []; hem = tab(H20)
    for i in range(170):
        y = 1.42 - 2.05 * ((i + .5) / 170); t = i * 2.39996; t = math.atan2(math.sin(t), math.cos(t))
        if y > float(hem(t)) + .06: sg = 1 if t > 0 else -1; L.append(dict(spike(S, t, y, r.uniform(.26, .40), r.uniform(.15, .22), float(np.interp(y, [-.6, .2, 1.4], [-.70, -.15, .45])) + j(.12), sg * r.uniform(.1, .8), r.uniform(-.1, .4), o=int(y > .3) + int(y > .9), open=.45), hl=float(r.random() > .5)))
    for i, t in enumerate(span(-1.0, 1.0, 17)): L.append(fall(S, t * .82, 1.0, t, .44 - .12 * (i % 2) - .16 * max(0, abs(t) - .6) + j(.03), .20, .04, .08, .03, o=3, open=.5))
    for t in np.r_[span(1.35, 3.1, 8), span(-3.1, -1.35, 8)]:
        for y, o in ((.86, 3), (.52, 2), (.20, 1), (-.10, 0)): L.append(dict(fall(S, t - np.sign(t) * .06, y + .40, t + j(.10), y - .26 + j(.08), .26, .04, .14, .04, bow=j(.06), o=o, open=.5), hl=float(r.random() > .5)))
    for sg in (-1, 1): L += [free([(sg * .84, .30, .34), (sg * .90, .04, .34), (sg * .84, -.24, .38), (sg * .70, -.56, .44)], _w(.20, .9, .25, 1.05), o=6, open=.35), free([(sg * .86, .34, .20), (sg * .96, .08, .22), (sg * .98, -.18, .24)], .18, o=5, open=.4)]
    return dict(S=S, locks=L, teeth=.04, spots=[(arc(S, t, y, t + .10, y - .14, 1.13, 0, 6), 2.6) for t, y in zip(r.uniform(-PI, PI, 34), r.uniform(.55, 1.10, 34))])


new('20', ('#8cd0ff', '#2c8af0', '#1557b0', '#08224c'), '#2a78d8', H20, h20(), brow=.85, browcol='#1a5cb8', line=SHORT)


# ---- 22: cream spikes bursting from one point above the brow, a few long ones over the face
def h22():
    S = Skull(Y0=.36, TOP=1.24, AX=.90, FR=.88, BK=1.02, e=2.3, tuck=.10); j, r = R(322); L = []; B = blades(None, ('#fff7e2', '#f4e6c6', '#bba982')); O = np.array([.02, .92, .84])
    for x, y, z, w, o in ((-.02, 1.84, .18, .30, 6), (.22, 1.80, .14, .30, 7), (-.26, 1.76, .14, .30, 6), (.48, 1.74, .02, .32, 8), (-.54, 1.66, .02, .34, 8), (.80, 1.52, -.10, .36, 9), (-.86, 1.40, -.08, .36, 9), (1.08, 1.22, -.16, .38, 10), (-1.10, 1.10, -.14, .38, 10), (1.28, .86, -.16, .38, 11), (-1.28, .74, -.14, .38, 11), (1.24, .46, -.06, .36, 12), (-1.22, .36, -.06, .36, 12), (1.10, .10, .06, .34, 13), (-1.08, .02, .08, .34, 13)): t = np.array([x, y, z]); a = O + (t - O) * .10 + [0, 0, -.04]; L.append(B(a, t, w, o, lift=.10))
    for x, y, z, w, o in ((-.90, -.30, .40, .30, 15), (-.66, -.62, .60, .28, 16), (-.52, .02, .80, .26, 17), (-.30, .18, .90, .22, 18), (-.12, .34, .93, .16, 18), (.07, -.30, .94, .24, 20), (.30, .06, .92, .24, 19), (.52, -.10, .82, .28, 18), (.60, -.66, .66, .28, 17), (.90, -.34, .40, .30, 15)): t = np.array([x, y, z]); L.append(free([O + [x * .06, -.02, 0], (O + t) / 2 + [x * .24, .16, .12], t], _w(w, .4, .4, 1.3), o=o, open=.25))
    for x, y, z, X, Y, Z, w, o in ((-.40, 1.04, .30, -.62, 1.72, -.80, .44, 4), (.06, 1.12, .30, .14, 1.90, -.84, .46, 5), (.46, 1.02, .28, .78, 1.68, -.86, .44, 4), (-.72, .74, .10, -1.16, 1.26, -.94, .44, 3), (.72, .74, .10, 1.20, 1.28, -.92, .44, 3), (-.80, .44, -.10, -1.26, .74, -1.02, .44, 3), (.80, .44, -.10, 1.28, .78, -1.0, .44, 3), (-.80, .14, -.10, -1.20, .24, -.98, .42, 2), (.80, .14, -.10, 1.22, .28, -.96, .42, 2), (-.74, -.10, -.20, -1.04, -.26, -.98, .40, 1), (.74, -.10, -.20, 1.06, -.24, -.98, .40, 1), (-.50, .98, .10, -.84, 1.60, -1.10, .46, 5), (.50, .98, .10, .90, 1.62, -1.08, .46, 5), (-.26, 1.10, -.10, -.36, 1.80, -1.16, .46, 6), (.28, 1.10, -.10, .46, 1.82, -1.14, .46, 6), (-.66, .84, .0, -1.04, 1.42, -1.06, .44, 4), (.66, .84, .0, 1.08, 1.44, -1.04, .44, 4)): L.append(B((x, y, z), (X, Y, Z), w, o))
    for y, up, ln, w, o, T in ((.16, -.75, .52, .40, 9, (-.80, -.42, -.06, .32, .72)), (.42, -.45, .56, .42, 10, (-.95, -.58, -.22, .16, .54, .92)), (.68, .10, .58, .42, 11, (-.80, -.40, .02, .42, .82)), (.92, .75, .58, .42, 12, (-.70, -.26, .20, .66)), (1.12, 1.1, .56, .40, 13, (-.46, .02, .48))):
        for a in T: L.append(spike(S, math.atan2(math.sin(PI - a), math.cos(PI - a)), y, ln, w, up, (-a * 1.1 or .3), .1, o=o, open=.4))
    L += [fall(S, t, .1, t + j(.05), -.66 - .14 * (i % 2) + j(.05), .32, .02, .22, .0, o=0, open=.4) for i, t in enumerate((1.7, 1.95, 2.2, 2.45, 2.7, 2.95, -1.7, -1.95, -2.2, -2.45, -2.7, -2.95))]
    return dict(S=S, locks=L, upright=1, rim=.10)


new('22', ('#fff7e2', '#f4e6c6', '#bba982', '#3a3020'), '#a8b46a', ([0, .4, .7, .95, 1.1, 1.3, 1.7, 2.3, PI], [.70, .64, .50, .28, .06, .0, -.10, -.36, -.46]), h22(), brow=.75, browcol='#b8a070', eyes='liner', line=SHORT)


# ---- 31: a long lavender-grey bob, longer on one side
def h31():
    S = Skull(Y0=.22, TOP=1.43, AX=.99, FR=.98, BK=1.08, e=1.9, tuck=.14); j, r = R(331); L = []
    for t, y, w, b, o in ((-1.44, -.86, .56, .06, 4), (-1.24, -1.02, .54, .05, 5), (-1.06, -1.14, .52, .04, 6), (-.90, -1.26, .48, .02, 7), (-.78, -.94, .40, .0, 8), (-.62, -.24, .28, -.02, 9), (-.46, .22, .20, -.02, 10)): L.append(fall(S, .22, 1.41, t, y, w, .06, .0, bow=b, o=o, e=.62, open=.55))
    for t, y, w, b, o in ((.44, .60, .16, .06, 10), (.58, .40, .24, .08, 9), (.74, .20, .30, .08, 8), (.92, .02, .34, .08, 7), (1.08, -.10, .36, .06, 6)): L.append(fall(S, .26, 1.41, t, y, w * 1.2, .06, .0, bow=b, o=o, e=.72, open=.5))
    for t, y, o in ((1.24, -.70, 4), (1.42, -.90, 5), (1.62, -.82, 4)): L.append(fall(S, t * .62, 1.34, t, y, .44, .05, .02, o=o, open=.55))
    for i, t in enumerate(np.r_[span(1.8, 3.05, 6), span(-3.05, -1.62, 7), PI]): L.append(fall(S, t * .82, 1.32, t, (-.86 if t > 0 else -.92) + j(.05) - .06 * (i % 2), .46, .05, .02, o=3 + i % 2, open=.55))
    for i, t in enumerate(np.r_[span(1.5, 3.0, 6), span(-3.0, -1.5, 6)]): L.append(dict(fall(S, t, .2, t, -1.0 + j(.08), .32, .0, .02, o=0), dark=.4, hl=0))
    ln = [(arc(S, .24, 1.41, t, y, 1.07, b, 18), 1.5) for t, y, b in ((-.40, .62, .04), (-.80, .50, .04), (-1.2, .34, .04), (.62, .66, .05), (1.0, .56, .04))]
    return dict(S=S, locks=L, long=True, rim=.12, teeth=.01, lines=ln, spots=[(arc(S, t, y, t * 1.03, y - .26, 1.09), 2.8) for t, y in ((-1.1, .80), (-.98, .74), (-.86, .80), (-.72, .72), (.8, .86), (1.5, .8), (1.62, .74), (-1.8, .8), (-2.4, .8), (2.2, .8), (2.7, .78), (3.1, .8))])


new('31', ('#eceffa', '#b6bcd6', '#7f86a8', '#23263a'), '#7a84b8', ([0, .24, .45, .7, .95, 1.10, 1.25, 1.45, 1.8, 2.4, PI], [.78, .76, .62, .44, .20, .02, .06, -.10, -.50, -.60, -.66]), h31(), brow=.55, browcol='#7c83a4', eyes='liner', line=SWEPT)


# ---- 32: a slate-blue tangle of soft curls, three bright blue ones in front
def h32():
    S = Skull(Y0=.28, TOP=1.34, AX=1.04, FR=.99, BK=1.12, e=2.05, tuck=.08); j, r = R(332); L = []; BL = ('#a9b4f4', '#7482d8', '#4a55a2')
    for t, y, w, b in ((-1.10, -.18, .32, .03), (-.90, .0, .30, .05), (-.70, -.10, .30, .05), (-.50, .06, .30, .05), (-.30, .0, .30, .05), (-.10, .12, .28, .04), (.10, .0, .32, -.05), (.30, .10, .30, -.05), (.52, -.02, .30, -.05), (.74, .06, .30, -.05), (.94, -.06, .32, -.04), (1.12, -.20, .32, -.02)): L.append(fall(S, t * .70, .96, t, y + j(.03), w * 1.15, .07, .10, .04, bow=b, o=4 + int(abs(t * 10) % 2), open=.45))
    for t0, t, y, w, b, fl, o in ((-.05, -1.12, .52, .40, -.10, .26, 8), (-.05, -.74, .40, .40, -.10, .18, 9), (.0, -.34, .44, .38, -.08, .14, 10), (.05, .06, .40, .36, .06, .14, 11), (.10, .46, .46, .40, .10, .16, 10), (.12, .84, .38, .40, .10, .20, 9), (.14, 1.20, .50, .40, .08, .28, 8)): L.append(fall(S, t0, 1.32, t, y + j(.03), w, .10, fl, .14, bow=b, o=o, open=.42))
    L += around(S, j, ((.64, ((1.2, -.44), (1.5, -.36), (2.0, -.50), (2.6, -.74), (PI, -.84)), 17, .26, .14, 1), (.98, ((1.2, .0), (1.8, -.02), (2.5, -.22), (PI, -.30)), 15, .32, .20, 3), (1.28, ((1.2, .48), (2.0, .42), (PI, .28)), 13, .30, .20, 6)), w=.42, t0=1.24, wave=.05)
    L += [free([(sg * .84, -.10, .28), (sg * .88, -.34, .28), (sg * .78, -.60, .34)], _w(.17, .9, .3, 1.1), o=3, open=.35, hl=0) for sg in (-1, 1)] + tuft((.02, 1.31, .0), ((-.62, .20, .12), (-.42, .26, .28), (.46, .24, .28), (.66, .18, .10), (-.34, .22, -.32), (.36, .20, -.34), (.10, .22, .34)), .20)
    L += [free([(x - .20 * sg, y + .02, z), (x, y - .07, z + .05), (x + .21 * sg, y + .05, z - .02)], np.interp(U, [0, .5, 1], [.0, .13, .0]), o=20, open=.02, hl=0, col=BL) for x, y, z, sg in ((-.44, .60, .98, -1), (.22, .46, 1.04, 1), (.36, .20, 1.03, 1))]
    return dict(S=S, locks=L, spots=[(arc(S, t, y, t * 1.03, y - .20, 1.10), 2.0) for t, y in ((-.95, .94), (-.55, 1.0), (.5, 1.0), (.92, .94), (1.6, .8), (-1.7, .8), (2.4, .76), (-2.5, .76))])


new('32', ('#b4b8ce', '#7c7f98', '#50526a', '#1c1d2a'), '#6a78d0', ([0, .6, .9, 1.1, 1.5, 2.1, PI], [.42, .40, .32, .04, -.16, -.40, -.50]), h32(), brow=.70, browcol='#555870', line=SHORT)


# ---- 33: dark green, parted in the middle under a thin dark band, curling out at the shoulder, one curl on top
def h33():
    S = Skull(Y0=.28, TOP=1.38, AX=.94, FR=.93, BK=1.04, e=1.95, tuck=.06); j, r = R(333); L = []
    for sg in (-1, 1):
        for t, y, w, b, o in ((.44, .62, .22, .12, 10), (.62, .40, .30, .12, 9), (.80, .24, .34, .10, 8), (.98, .12, .36, .08, 7), (1.16, .02, .36, .05, 6)): L.append(fall(S, sg * .02, 1.35, sg * t, y, w * 1.25, .05, .0, bow=sg * b, o=o, e=.66, open=.6))
        for t, y in ((1.36, .10), (1.6, .02), (1.86, .06), (2.12, .0), (2.4, .04), (2.7, -.02), (3.0, .02)): L.append(fall(S, sg * t * .72, 1.34, sg * t, y, .40, .04, .0, o=5, open=.7))
        for t, y, w, fl, wv, o in ((1.24, -.58, .20, .26, .08, 2), (1.36, -.86, .26, .42, .10, 3), (1.50, -1.12, .28, .54, .12, 4), (1.66, -1.36, .32, .40, .13, 3), (1.84, -1.52, .34, .24, .13, 2), (2.05, -1.30, .36, .46, .12, 4), (2.28, -1.56, .38, .30, .13, 3), (2.52, -1.40, .38, .42, .12, 4), (2.78, -1.62, .40, .26, .13, 3), (3.02, -1.46, .40, .34, .12, 4)): L.append(dict(fall(S, sg * t, float(np.interp(t, [.8, 1.6, PI], [.46, .30, .16])) + .03, sg * t, y + j(.05), w * 1.15, .03, fl, .22, wave=wv, nw=1.4, ph=j(1.0), o=o + 9, open=.42), W=_w(w * 1.15, .95, .35, 1.6)))
    L += [free([(-.02, 1.34, .02), (-.17, 1.50, .02), (-.16, 1.72, .02), (.04, 1.84, .02), (.27, 1.76, .02)], np.interp(U, [0, .15, .45, .7, 1], [.12, .16, .24, .16, 0]), o=16, open=.06), free([(.0, 1.38, .03), (.0, 1.54, .04), (.14, 1.62, .04)], .10, o=17, open=.05, hl=0)]
    def extra(s, c, stage):
        if stage not in ('over', 'behind'): return
        t = np.linspace(-PI, PI, 120); H_ = s.H; y = np.interp(np.abs(t), [0, .8, 1.6, PI], [.50, .46, .30, .16]); q = S(t, y, 1.045); q[:, 2] = np.where(np.abs(t) < .62, np.minimum(q[:, 2], .90), q[:, 2])
        if stage == 'over':
            for a, b in fh._runs(((q - C0) / np.linalg.norm(q - C0, axis=1, keepdims=True)) @ s.R[2] > -.02, 4): P_ = s.P(q[a:b]); c.line(P_, s.s * .082, s.ink, taper=(0, 0), press=0); c.line(P_, s.s * .046, s.flat('#3b3a40'), taper=(0, 0), press=0)
    return dict(S=S, locks=L, long=True, extra=extra, rim=.12, spots=[(arc(S, sg * a, y, sg * (a + .05), y - .22, 1.07), 2.6) for sg in (-1, 1) for a, y in ((.62, .94), (.72, .86), (.95, .88), (1.05, .80), (1.7, .84), (1.82, .78), (2.4, .84), (2.9, .8))])


new('33', ('#8ba08c', '#4a5c4e', '#2f3b34', '#111713'), '#5c8060', ([0, .12, .36, .60, .80, .98, 1.10, 1.25, 1.45, 1.8, 2.4, PI], [1.00, .90, .66, .44, .28, .14, .02, .10, -.10, -.40, -.60, -.66]), h33(), brow=.60, browcol='#36463a')


# ---- 35: orange drawn up into a spiky knot, tiger stripes round the sides, two dots for brows
H35 = ([0, .10, .30, .60, .72, .82, .94, 1.04, 1.16, 1.28, 1.45, 1.8, 2.4, PI], [.44, .52, .60, .68, .64, .50, .44, .30, .02, -.02, .08, .04, -.22, -.34])
def h35():
    S = Skull(Y0=.35, TOP=1.17, AX=.80, FR=.82, BK=.98, e=2.25, tuck=.08); hem = tab(H35); KN = np.array([0, 1.16, -.20]); BK_ = '#2b2626'; T = np.linspace(-PI, PI, 240); wv = lambda t: .018 * np.sin(np.abs(t) * 7)
    comb = [(comb_(S, t, float(hem(t)) + .10, KN - [0, .02, 0])[:15], 2.0) for t in (-.44, -.22, .02, .24, .46)] + [(comb_(S, t, .88, KN - [0, .02, 0])[:14], 1.3) for t in (2.0, 2.4, 2.8, PI, -2.0, -2.4, -2.8)]
    TW = burst(KN, ((-.40, .34, .06), (-.46, .56, .0), (-.24, .62, .02), (.03, .74, .02), (.20, .94, .02), (.38, .74, .0), (.44, .42, .06), (-.22, .30, -.30), (.04, .46, -.30), (.28, .28, -.30), (.10, .52, .16)), (.19, .17, .20, .24, .24, .20, .18, .18, .20, .18, .18), .20)
    for i, q in enumerate(TW): q.update(col=(('#5a5050', '#2b2626', '#171313') if i in (3, 5, 1, 7) else ('#ffa878', '#e2763c', '#a04a20')))
    def extra(s, c, stage):
        if stage == 'shell':
            bk, wh, od = s.flat(BK_), s.flat('#f2efee'), s.flat('#c8622e')
            for sg in (-1, 1):
                t = np.linspace(.56, PI, 90)
                if sg * s.R[2, 0] < -.80: pass
                on = (S(sg * t, .6) - C0) @ s.R[2] > -.25; y = lambda a, b, d: np.interp(t, [.56, .95, 1.5, 2.2, PI], [a, a - d, b, b + .04, b + .05]) + wv(t)
                for lo, hi, col in ((y(-.5, -.5, 0), y(.56, .40, .10), od), (y(.50, .30, .10), y(.70, .42, .14), bk), (y(.70, .42, .14), y(.80, .56, .12), wh), (y(.80, .56, .12), y(.98, .74, .08), bk)):
                    for a, b in fh._runs(on, 4): c.fill(s.P(np.vstack([S(sg * t[a:b], lo[a:b], 1.004), S(sg * t[a:b][::-1], hi[a:b][::-1], 1.004)])), col)
            if s.s > 13:
                rr = np.random.default_rng(35)
                for _ in range(80):
                    a, y = rr.uniform(.92, PI) * rr.choice([-1, 1]), rr.uniform(-.2, .30); q = S(a, y, 1.0)
                    if (q - C0) @ s.R[2] > .15 and y > float(hem(a)) + .02: e = s.P(q); c.fill(e + np.array([(-1, 0), (0, -1), (1, 0), (0, 1)]) * s.s * .012, s.flat('#6e3014'))
        if stage == ('over' if sees(s, (0, .98, -.2), -.6) else 'behind'):
            for t in sorted([s.shape(q) for q in TW], key=lambda t: t['z']): c.line(t['P'], s.lo * 1.6, s.ink, closed=True, taper=(0, 0)); s.paint(c, t)
        if stage == 'face':
            for e in (-1, 1):
                if s.H.facing(.20 * e, .27) < .08: continue
                a = np.linspace(0, 2 * PI, 22)[:-1]; P_ = s.H.P(np.c_[e * .235 + .062 * np.cos(a), .265 + .046 * np.sin(a) + .010 * np.cos(a) * -e], .010); kit.outline(c, P_, s.lf * 1.2, s.ink); c.fill(P_, s.flat('#d8703c'))
    return dict(S=S, locks=[], extra=extra, lines=comb, teeth=.02, rim=.06)


new('35', ('#ffa878', '#e2763c', '#a04a20', '#2a1008'), '#9c8038', H35, h35(), skin='skinw', brow=.02, browcol='#f3c9a2', eyes='huge', line=([0, 1.0, 1.2, PI], [.62, .30, .10, -.2]))


# ---- 87: a yellow mane blown back, black sides with a white chequer, a feathered tail down the neck
def h87():
    S = Skull(Y0=.55, TOP=1.34, AX=.80, FR=.83, BK=.98, e=2.4, low=-1.6); j, r = R(387); L = []
    L += crest(j, S, ((-1.08, .84), (-.96, 1.06), (-.80, 1.30), (-.62, 1.50), (-.44, 1.68), (-.24, 1.80), (-.04, 2.06), (.10, 1.98), (.30, 1.78), (.50, 1.62), (.70, 1.42), (.90, 1.16), (1.08, .86)), 8, .44, seed=387, rag=.09, back=.22, zt=.46, drop=.26, sides=HIGH, late=.20) + point(.40, .46)
    for sg in (-1, 1):
        for x, y, z, X, Y, Z, w, o in ((.62, .70, .34, .98, 1.06, -.20, .30, 6), (.68, .66, .16, 1.04, .92, -.46, .30, 6), (.70, .62, -.06, 1.04, .76, -.72, .30, 6)): L.append(free([(sg * x, y, z), (sg * (x * .4 + X * .6), y * .5 + Y * .5 + .02, (z + Z) / 2), (sg * X, Y, Z)], _w(w, .5, .45, 1.4), o=o, open=.35))
        for t, y0, y, w, fl, up, o in ((1.84, .30, -.56, .22, .36, .16, 1), (1.96, .36, -.82, .28, .42, .18, 2), (2.10, .40, -1.06, .32, .44, .16, 3), (2.24, .50, -1.28, .34, .30, .10, 2), (2.42, .56, -.98, .36, .42, .16, 4), (2.60, .60, -1.36, .38, .28, .10, 3), (2.80, .62, -1.10, .38, .38, .14, 4), (3.0, .62, -1.42, .40, .26, .10, 3), (2.2, .66, -.20, .36, .36, .16, 5), (2.6, .70, -.40, .38, .34, .16, 5), (3.05, .70, -.60, .40, .32, .14, 5)): L.append(fall(S, sg * t, y0, sg * t, y + j(.05), w, .03, fl, up, wave=.04, ph=j(1.), o=o - 2, open=.4))
    def extra(s, c, stage):
        if stage != 'face' or s.s < 8: return
        for sg in (-1, 1):
            for i in range(6):
                for k in range(3):
                    if (i + k) % 2: continue
                    t = .98 + .135 * i + np.array([0, .135, .135, 0]); y = .56 - .125 * k - .028 * i + np.array([0, -.028, -.153, -.125]); q = S(sg * t, y, 1.) * [.97, 1, .97]
                    if (q.mean(0) - C0) @ s.R[2] > .12 and y.min() > float(tab(FADE)(t.mean())) + .02: c.fill(s.P(q), s.flat('#f4f4f6'))
    return dict(S=S, locks=L, upright=1, long=True, shaved=(FADE, .94), shavecol='#262529', extra=extra)


new('87', ('#fff08a', '#f0cb3c', '#b08214', '#3a2806'), '#c09020', ([0, .10, .35, .75, .95, 1.05, 1.3, 1.7, 2.0, 2.3, PI], [.40, .48, .60, .60, .60, .60, .60, .54, .30, .10, .0]), h87(), skin='skinw', brow=1.0, browcol='#a87e1c', line=(FADE[0], [y + .05 * (y < .6) for y in FADE[1]]))


mu.EYES.setdefault('stare', mu._round(.150, .092))
# ---- the goalkeeper
from duel import keeper as kp
kp.keeper('f01', 'kppink', [([_k(BOLT / 4.5 + [190, 270])], 'bablk')] + kp.big(_badge(*_k([(518, 318)])[0], .083)), lambda no: [(back(no)[1][0], 'bablk')], lambda no: (('L', -1, _badge(-6, 4, .062)), ('R', 1, kp.flat(legno(no), {'pxwhite': 'bablk'}))), glove='bablk', boot='bablk')


def player(n, **sp): return rn.Fig(n, spec=sp or None, seed=SEED[n])
ALL = {n: functools.partial(player, n) for n in NUM}; mt_.ALL.update(ALL); mt_.OWN.update({n: mu.REST for n in NUM})

if __name__ == '__main__':
    squad.main('duel.barcha', sys.argv)
