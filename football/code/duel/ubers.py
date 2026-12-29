"""The Ubers squad: 16 players of medium build in the black and white cross kit with the golden U, hair read off the owner's pictures.
  player('u13') -> Fig       names: u01 u02 u04 u05 u06 u08 u10 u13 u17 u18 u19 u21 u23 u25 u50 u55
  python -m duel.ubers heads [NAME ...] | body NAME | sheets [NAME ...] | team"""
import os, sys, math, functools
os.environ.setdefault('NUMBA_NUM_THREADS', '1'); os.environ.setdefault('OMP_NUM_THREADS', '1')
import numpy as np, cv2
from duel import munchen as mu, snow as sn, city as ct
from duel.city import *
from duel.city import _long, _w
from duel.nine import _mask, _ell, _outer, NineBody
from duel.snow import _f, _s
from duel.ace import AceBody, _both
from duel import squad
from duel.barcha import around, burst, curls, sweep, OPEN
from scipy.interpolate import PchipInterpolator
NUM = {}; OUT = 'out/ubers'; RIM = ('#e8c050', '#34343c'); SKY = ('#f4ecd8', '#54545e')

# ---- the kit, in pixels of the owner's picture (1.86 times enlarged: neck at y = 155, middle of the cross at x = 385)
MATS.update(ublk=('#44444e', '#1a1a1f', '#0d0d11', '#050507'), uwht=('#ffffff', '#f3f3f3', '#b9bcc8', '#7c7f8c'), ugold=('#ffd45c', '#ecae14', '#ab7608', '#523804'))
figure.DARK = type(figure.DARK)(list(figure.DARK) + ['ublk'])
_k = lambda q: np.c_[548 + (np.asarray(q, float)[:, 0] - 385) * 1.40, 180 + (np.asarray(q, float)[:, 1] - 155) * 1.34]
WING = spl(np.array([(135, 180), (75, 270), (48, 350), (48, 395), (85, 419), (130, 405), (175, 355), (208, 285), (225, 345), (245, 352), (290, 325), (350, 250), (410, 150), (462, 65), (380, 170), (320, 225), (280, 245), (255, 240), (240, 205), (215, 240), (170, 275), (125, 290), (110, 270), (115, 225)], float), True, n=2)
_star = lambda x, y, r, a=0.: (lambda t: np.c_[x + np.where(np.arange(10) % 2, r * .45, r) * np.sin(t + a), y - np.where(np.arange(10) % 2, r * .45, r) * np.cos(t + a)])(np.arange(10) * PI / 5)


def _badge(cx, cy, k):
    """the club's crest, drawn in pixels of its own picture"""
    f = lambda P_: [(np.asarray(q, float) - [628, 700]) * k + [cx, cy] for q in P_]; both = lambda q: _both(np.array(q, float) - [628, 0], 628)
    rim = both([(628, 137), (800, 165), (920, 205), (1037, 262), (975, 330), (955, 410), (965, 540), (985, 680), (990, 800), (960, 930), (900, 1040), (800, 1150), (628, 1290)]); c = np.array([628, 720.]); inn = lambda e: c + (rim - c) * e
    bar = lambda x, w, y0, y1: np.array([(x - w, y0), (x + w, y0), (x + w, y1), (x - w, y1)], float)
    return [(f([_star(628, 78, 92), _star(405, 120, 92, -.12), _star(855, 120, 92, .12)]), 'ugold'), (f([inn(1.06)]), 'ugold'), (f([inn(1.02)]), 'ublk'), (f([inn(.90)]), 'uwht'), (f([bar(628, 68, 200, 1230), bar(428, 42, 240, 1030), bar(832, 42, 240, 1030)]), 'ublk'),
            (f([both([(628, 240), (880, 388), (915, 520), (890, 605), (760, 520), (628, 486)])]), 'uwht'), (f(_mask('UBERS', 436, 822, 345, 495, 0, _f('ExtraBold'))), 'ublk'),
            (f([both([(628, 940), (690, 880), (722, 760), (712, 655), (820, 680), (790, 830), (730, 970), (628, 1022)])]), 'ugold'), (f([both([(628, 640), (650, 600), (675, 520), (660, 640), (640, 740), (628, 868)]), both([(628, 1190), (684, 1072), (645, 1130), (628, 1090)])]), 'ugold')]


_u = lambda x0, x1, y0, y1: _mask('U', x0, x1, y0, y1, 0, _f('Bold'))
FRONT = _badge(*_k([(395, 288)])[0], .115) + [([_k(q) for q in _u(330, 440, 376, 515)], 'ugold'), ([_k(WING / 5.4 + [220, 400]) + [-8, 0]], 'uwht')]
@functools.lru_cache(None)
def back(no): x0, x1 = {1: (500, 596), 2: (446, 650), 3: (412, 684)}[len(no)]; return [(_mask(no, x0, x1, 300, 545), 'ugold')]
LEG_L = _badge(-6, -14, .058) + _s([([(WING - [250, 240]) / 9.5], 'ublk')], -6, 50, .95)
@functools.lru_cache(None)
def legno(no): w = {1: 8, 2: 15, 3: 21}[len(no)]; return _s([(_mask('U', -10, 10, -25, -1, 0, _f('Bold')), 'ugold'), (_mask(no, -w, w, 4, 28, 0, _f('Bold')), 'ublk')], {1: 9, 2: 15, 3: 23}[len(no)], 0, 2.6)


class CrossBody(NineBody):
    """four white blocks round a black cross, black sleeves with a white wedge under the arm, a white collar standing behind a black neckline"""
    printed = ('ublk', 'uwht')
    def torso(self):
        rn.KitBody.torso(self); k = self.k; hw = .168 * self.m * self.b['chest'] / k
        def white(t, p, q):
            x, z, y = self.loc(q); a, z = np.abs(x) / k, z / k; up = (z > .030) & (z < .186) & (a > .050 + np.maximum(0, z - .142) * 1.25) & (a < .124 + np.maximum(z - .03, 0) * .16) & (z < .250 - np.maximum(a - .086, 0) * 1.5); low = (z < -.070) & (a > .050) & (a < .122)
            return np.where(y > 0, up | low, (z < -.085) & (a > .050) & (a < .122))
        for i in range(len(self.c.name)):
            if self.c.lab[i] == 'torso' and self.c.mat[i] == self.sp['cloth']: self.c.rule[i] = [(white, 'uwht'), (self.band, 'uwht')] + list(self.c.rule[i] or [])
        self.deco = [d for d in self.deco if not (d['kind'] in ('shard', 'cutsh', 'poly') and self.c.lab[d['prim']] in ('torso', 'collar'))]

    def band(self, t, p, q): x, z, y = self.loc(q); a, z = np.abs(x) / self.k, z / self.k; return (z > np.where(y > 0, .222 + np.maximum(a - .046, 0) * .42, .238)) & (a < .11) & ((y < 0) | (a > .046))
    def collar(self): rn.KitBody.collar(self); i = self.prim['col']; self.c.rule[i] = list(self.c.rule[i] or []) + [(self.band, 'uwht')]
    def arm(self, s): AceBody.arm(self, s); i = self.prim['sl' + s]; self.c.rule[i] = [(lambda t, p, q: t > 1.0005, 'inside'), (lambda t, p, q: (t > .20) & (t < .86) & (np.abs(wrap(p - SL)) < .10 + .80 * (t - .20)), 'uwht')]; self.deco = [d for d in self.deco if not (d['kind'] == 'line' and d['prim'] == i and np.min(np.abs(wrap(np.asarray(d['p']) - SL))) < .8)]

    def legs(self):
        AceBody.legs(self); i = self.prim['pelv']; col = lambda q: (lambda x, z, y: (np.abs(x) / self.k > .050) & (np.abs(x) / self.k < .122))(*self.loc(q)); up = lambda q: self.loc(q)[1] / self.k > -.415
        self.c.rule[i] = [(lambda t, p, q: up(q), 'ublk'), (lambda t, p, q: up(q) & col(q), 'uwht')] + list(self.c.rule[i] or [])
        for i in range(len(self.c.name)):
            if self.c.mat[i] == self.sp['shorts'] and i != self.prim['pelv']: hem = lambda t, p, q: (lambda x, z, y: (z / self.k > -.405) & (y < .02))(*self.loc(q)); self.c.rule[i] = [(hem, 'ublk'), (lambda t, p, q, hem=hem: hem(t, p, q) & col(q), 'uwht')] + list(self.c.rule[i] or [])
        for s in 'LR': i = self.prim['st' + s]; self.c.rule[i] = self.c.rule[i][:2]; j = self.prim['sk' + s]; self.c.rule[j] = [(lambda t, p, q: (t > .02) & (t < .12), 'uwht'), (lambda t, p, q: (t > .20) & (t < .26), 'ugold')]

    def prints(self): return (1, FRONT), (-1, back(ac.KITS[self.char]))
    def leg_prints(self): return ('L', -1, LEG_L), ('R', 1, legno(ac.KITS[self.char]))


SL = -2.55                                                                                      # where round the sleeve the wedge sits: in front, by the armpit
KITC = dict(cloth='ublk', shorts='uwht', trim='uwht', sock='ublk', boot='aceblk', snug=.94)
def new(no, cols, iris, hem, hair, skin='skina', brow=.75, browcol=None, eyes=None, line=None, nose=(.105, -.06, -.40, -.46, .15), **who):
    n = 'u' + str(no).zfill(2); NUM[n] = str(no); add(n, BODY, dict(a=FACE, nose=nose, ear=(.715, .10, -.32, -.10)), cols, iris, lambda r: [], dict(KITC, skin=skin), no=str(no), ink='uwht', cheek=0, brow=brow, browcol=browcol or cols[2], line=line or hem, eyes=eyes, city=True, **who)
    ac.KITS[n] = str(no); ac.BODY[n] = CrossBody; SEED[n] = 460 + int(no) % 37 + 40 * (len(str(no)) == 3); SPECS[n] = {}; HAIR3[n] = dict(hair, hem=tab(hem))


# ---- helpers for the hair
def bandring(S, s, c, ys, w, col, k=1.05, ink=True):
    """a thin band round the hair: its height by angle from the face, its thickness"""
    t = np.linspace(-PI, PI, 160); y = PchipInterpolator(*ys)(np.abs(t)); y = np.convolve(np.pad(y, 9, mode='wrap'), np.ones(19) / 19, 'valid'); q = S(t, y, k)
    for a, b in fh._runs(((q - C0) / np.linalg.norm(q - C0, axis=1, keepdims=True)) @ s.R[2] > -.02, 4): P_ = s.P(q[a:b]); c.line(P_, s.s * (w + .036), s.ink, taper=(0, 0), press=0); c.line(P_, s.s * w, s.flat(col), taper=(0, 0), press=0)


def fluff(S, hem, n, seed, y0=-.6, y1=1.42, ln=(.28, .42), w=(.16, .24), up=(-.7, .4), lean=(.1, .8), curl=(.1, .6), hl=.5, **k):
    """tufts all over the head, each turned a little its own way; low ones point down, high ones up"""
    r = np.random.default_rng(seed); hem = tab(hem); L = []
    for i in range(n):
        y = y1 - (y1 - y0) * ((i + .5) / n); t = i * 2.39996; t = math.atan2(math.sin(t), math.cos(t))
        if y > float(hem(t)) + .06: sg = 1 if t > 0 else -1; L.append(dict(spike(S, t, y, r.uniform(*ln), r.uniform(*w), float(np.interp(y, [y0, .2, y1], [up[0], up[0] * .4, up[1]])) + r.uniform(-.12, .12), sg * r.uniform(*lean), r.uniform(*curl), o=int(y > .3) + int(y > .9), open=.42, **k), hl=float(r.random() < hl)))
    return L


def thorn(S, t, y, ln, w, out=.12, lean=0., o=0, **k):
    """a blade that lies up along the head and lets its point stand away from it"""
    n = np.array([math.sin(t), 0, math.cos(t)]); y1 = min(y + ln, S.top + .10); a, b = S(t, y, .96), S(t + lean, min((y + y1) / 2 + .02, S.top), 1.03); tip = S(t + lean * 1.6, min(y1, S.top - .02), 1.) + n * out; tip[1] = y1
    return free([a, b + n * out * .25, tip], _w(w, .75, .3, 1.3), o=o, open=.42, **k)


class Leaning:
    """a head shape whose upper part is pushed backwards"""
    def __init__(s, S, ys, zs): s.S = S; s.ys = ys; s.zs = zs; s.top, s.low = S.top, S.low
    def __call__(s, t, y, k=1.): q = s.S(t, y, k); q = np.array(q, float); q[..., 2] -= np.interp(q[..., 1], s.ys, s.zs); return q
    def __getattr__(s, n): return getattr(s.__dict__['S'], n)


def scowl(s, c, k=1.):
    """two short frown lines over the nose"""
    if s.s < 11 or s.H.facing(0., .3) < .15: return
    for e in (-1, 1): c.line(s.H.P(np.array([(e * .16 * k, .56), (e * .11 * k, .44), (e * .07 * k, .34)]), .006), max(1., s.s * .022), s.ink, taper=(.5, .4), alpha=.85)


# ---- 1: light brown, combed back over a thin black band, ends flicking out to the neck
def h01():
    S = Skull(Y0=.40, TOP=1.34, AX=.94, FR=.86, BK=1.06, e=2.2, tuck=.08); j, r = R(501); L = []
    for i, t in enumerate(span(-1.0, 1.0, 15)): L.append(rise(S, t, float(tab(PEAK)(t)) + .03, t * 1.05, 1.02, .20, .02, .02, .02, root=.5, o=2, open=.5))
    for i, t in enumerate(span(-1.1, 1.1, 11)): L.append(rise(S, t, .86 - .28 * max(0, abs(t) - .5), t * 1.25, 1.36, .34, .07, .10, .06, bow=.10, root=.5, o=6 + i % 2, open=.45))
    for sg in (-1, 1):
        for t0, y0, t, y, w, fl, o in ((.4, 1.28, 1.35, .84, .34, .22, 9), (.6, 1.16, 1.55, .56, .34, .24, 8), (.9, .96, 1.75, .34, .34, .24, 7), (.5, 1.32, 2.0, .92, .36, .20, 10), (.9, 1.24, 2.2, .62, .36, .24, 9), (1.2, 1.04, 2.4, .36, .36, .26, 8)): L.append(fall(S, sg * t0, y0, sg * t, y, w, .06, fl, .12, bow=-.05 * sg, o=o, e=1., open=.45))
        for t0, y0, t, y, w, fl, o in ((1.7, .92, 2.0, .28, .36, .22, 7), (2.0, .92, 2.3, .20, .36, .22, 8), (2.35, .92, 2.65, .26, .36, .20, 7), (2.75, .92, 3.0, .16, .36, .20, 8), (1.7, 1.18, 1.95, .62, .38, .22, 9), (2.05, 1.20, 2.35, .54, .38, .22, 10), (2.45, 1.20, 2.72, .60, .38, .20, 9), (2.85, 1.20, 3.08, .50, .38, .20, 10), (1.9, 1.33, 2.2, .94, .38, .18, 11), (2.5, 1.33, 2.75, .88, .38, .16, 11)): L.append(fall(S, sg * t0, y0, sg * t, y + j(.03), w, .06, fl, .14, bow=j(.04), o=o, open=.45))
        for t, y0, y, w, fl, o in ((1.30, .40, -.20, .22, .34, 3), (1.45, .36, -.44, .28, .42, 4), (1.62, .34, -.18, .30, .44, 5), (1.80, .30, -.66, .32, .44, 4), (2.0, .30, -.36, .34, .42, 5), (2.2, .28, -.88, .36, .36, 4), (2.45, .28, -.58, .36, .38, 5), (2.7, .26, -.98, .38, .30, 4), (2.95, .26, -.70, .38, .34, 5), (PI - .02, .3, -.96, .36, .2, 4)): L.append(fall(S, sg * t, y0, sg * t, y + j(.04), w, .03, fl, .16, wave=.03, ph=j(1.), o=o, open=.42))
        L += [free([(sg * .58, .66, .70), (sg * .70, .36, .70), (sg * .71, .04, .68), (sg * .62, -.24, .68)], _w(.11, .7, .2, 1.1), o=12, open=.12, hl=0), free([(sg * .70, .52, .56), (sg * .80, .20, .54), (sg * .76, -.10, .54)], _w(.12, .7, .2, 1.1), o=11, open=.15, hl=0)]
    def extra(s, c, stage):
        if stage == 'over': bandring(S, s, c, ([0, .5, 1.0, 1.5, 2.2, PI], [.90, .84, .62, .34, .12, .06]), .075, '#25252a', 1.04)
    return dict(S=S, locks=L, long=True, extra=extra, rim=.08)


new('1', ('#e6d0a4', '#c3a77a', '#86694a', '#2c2014'), '#7c6844', PEAK, h01(), brow=.85, browcol='#8e7248', line=SHORT)


# ---- 2: dark green-black waves off a side parting, the long side running into purple
def h02():
    S = Skull(Y0=.34, TOP=1.35, AX=1.02, FR=.96, BK=1.10, e=2.05, tuck=.10); j, r = R(502); L = []; DK = ('#66726a', '#333c38', '#1d2422'); PU, MA = ('#7a5a96', '#553a6c', '#352446'), ('#b8528c', '#8c2f68', '#5a1c44')
    for t, y, w, b, fl, o, c in ((-1.50, -.92, .34, .05, .30, 3, MA), (-1.34, -1.40, .36, .05, .20, 4, MA), (-1.18, -1.10, .34, .06, .18, 5, MA), (-1.02, -.74, .32, .06, .16, 7, MA), (-.88, -.26, .30, .06, .14, 8, PU), (-.72, -.42, .28, .06, .12, 7, PU), (-.60, .10, .26, .06, .10, 9, PU)): L.append(dict(fall(S, .22, 1.32, t, y + j(.03), w * 1.2, .15, fl, .14, bow=b, wave=.26, nw=1.9, ph=j(.6), o=o, e=.92, open=.36), col=c, root=(DK, .52 if y < -.3 else .62)))
    for t0, t, y, w, o in ((.12, -.62, .72, .30, 14), (.05, -.96, .56, .32, 14), (-.1, -1.30, .34, .34, 13), (-.3, -1.62, .10, .36, 12)): L.append(fall(S, t0, 1.35, t, y, w, .17, .20, .16, bow=-.05, wave=.05, ph=j(1.), o=o, open=.48))
    for t, y, w, fl, o in ((.42, .62, .20, .06, 11), (.60, .40, .28, .10, 10), (.78, .14, .30, .16, 9), (.96, -.06, .32, .24, 8), (1.14, -.26, .32, .30, 7), (1.30, -.10, .32, .32, 6)): L.append(fall(S, .30, 1.32, t, y + j(.03), w * 1.2, .13, fl, .16, bow=.07, wave=.06, ph=j(.8), o=o, e=.85, open=.42))
    for q, w, o, c, u in (([(-.52, .92, .74), (-.78, .56, .74), (-.66, .16, .80), (-.84, -.26, .72), (-.70, -.66, .70), (-.86, -1.04, .64), (-.70, -1.36, .62)], .26, 10, MA, .42), ([(-.60, .90, .60), (-.98, .50, .52), (-.90, .06, .56), (-1.10, -.34, .48), (-.96, -.78, .50), (-1.14, -1.06, .44)], .28, 9, MA, .46), ([(-.38, .92, .84), (-.60, .54, .86), (-.46, .18, .90), (-.62, -.18, .84), (-.46, -.50, .82), (-.54, -.70, .80)], .20, 11, PU, .50), ([(-.70, .80, .40), (-1.12, .40, .34), (-1.06, .0, .38), (-1.26, -.36, .30), (-1.18, -.66, .30)], .26, 8, PU, .50)): L.append(dict(free([np.array(v) for v in q], _w(w, .5, .4, 1.2), o=o, open=.25), col=c, root=(DK, u)))
    L += around(S, j, ((.66, ((1.4, -.34), (1.7, -.40), (2.2, -.62), (2.7, -.84), (PI, -.92)), 17, .26, .16, 1), (1.02, ((1.2, .10), (1.8, .02), (2.5, -.26), (PI, -.34)), 15, .34, .20, 3), (1.30, ((1.2, .52), (2.0, .44), (PI, .28)), 13, .32, .20, 5)), w=.40, t0=1.55, wave=.07)
    L += tuft((.26, 1.31, .02), ((-.62, .22, .20), (-.92, .16, .0), (-.40, .26, -.20), (.30, .18, .12), (.42, .18, -.18)), .17)
    return dict(S=S, locks=L, long=True, rim=.10, spots=[(arc(S, t0, y0, t1, y1, 1.13, .03, 12), 2.0) for t0, y0, t1, y1 in ((.06, 1.10, -.50, .80), (-.1, 1.14, -.9, .72), (.55, 1.0, .9, .62), (1.5, .9, 1.7, .5), (-1.8, .9, -2.0, .5), (2.4, .8, 2.5, .4), (-2.6, .8, -2.7, .4))])


new('2', ('#66726a', '#333c38', '#1d2422', '#0a0d0c'), '#8a4a78', OPEN, h02(), brow=.75, browcol='#2a3230', line=SHORT)


# ---- 4: a dense cap of small dark curls, ruled straight across the brow and squared at the temples
H04 = ([0, .66, .70, .92, .96, 1.10, 1.22, 1.40, 1.7, 2.2, PI], [.56, .56, .54, .24, .10, -.10, -.02, .16, .10, -.22, -.52])
def h04():
    S = Skull(table=[(-.60, .60, .56, .76), (-.35, .74, .66, .94), (0, .86, .86, 1.08), (.40, .96, .93, 1.14), (.80, .94, .93, 1.13), (1.08, .80, .82, 1.0), (1.30, .56, .56, .72), (1.43, .24, .24, .30), (1.47, .02, .02, .02)]); C = curls(S, H04, 330, -.45, 1.45, .115, seed=504, hi=.35)
    def extra(s, c, stage):
        if stage == 'face' and s.s > 11:                                                           # the cut thinning out before the ear
            r = np.random.default_rng(54)
            for sg in (-1, 1):
                for _ in range(46):
                    y = r.uniform(-.16, .40); t = sg * (np.interp(y, [-.2, .1, .5], [1.10, .98, .92]) - r.uniform(0, .10)); q = S(np.array([t, t + sg * .05]), np.array([y, y - .05]), .93)
                    if (q[0] - C0) @ s.R[2] > .25: s.stroke(c, q, s.lf * 1.1, '#1d1614', (.2, .5), .14, .7)
        C(s, c, stage)
    return dict(S=S, locks=[], extra=extra, teeth=.01)


new('4', ('#5c4c48', '#231b1a', '#100c0c', '#050404'), '#4a2e1c', H04, h04(), skin='skind', brow=1.0, browcol='#171110')


# ---- 5: ash-pale hair combed up into a bun
def coil(s, c, at, r):
    """a knot of hair wound round itself"""
    q = s.P(at); rr = r * s.s; a = np.linspace(0, 2 * PI, 48)[:-1]; b = q + np.c_[np.cos(a) * 1.10 + .03 * np.cos(5 * a), np.sin(a) * .84 + .03 * np.sin(4 * a + 1)] * rr; b[:, 1] = np.minimum(b[:, 1], q[1] + rr * .78)
    kit.outline(c, b, s.lo, s.ink); c.fill(b, s.cols[1]); c.clip(b); c.fill([b, b + s.ld * rr * .26], s.cols[2], .85, evenodd=True); u = np.linspace(0, 1, 16)
    for x0, y0, x1, y1, h in ((-1.05, .30, .10, -.62, -.55), (-.95, .62, .52, -.42, -.42), (-.60, .84, .84, -.05, -.30), (-.10, .90, 1.05, .35, -.16), (-.98, -.05, -.10, -.80, -.35)):
        P_ = q + np.c_[x0 + (x1 - x0) * u, y0 + (y1 - y0) * u + h * np.sin(PI * u)] * rr; c.line(P_, s.lf * 1.5, s.ink, taper=(.25, .5)); c.line(P_ + [0, -rr * .09], s.lf * 1.6, s.cols[0], taper=(.4, .5), alpha=.8)
    c.unclip()


def h05():
    S = Skull(Y0=.32, TOP=1.30, AX=.90, FR=.87, BK=1.03, e=2.2, tuck=.05); KN = np.array([0, 1.30, -.36]); comb = []; j, r = R(505)
    for t in np.r_[span(-1.10, 1.10, 11), span(1.3, 2 * PI - 1.3, 13)]: a = math.atan2(math.sin(t), math.cos(t)); comb.append((comb_(S, a, float(tab(PEAK)(a)) + .03, KN - [0, .02, 0]), .9 + .8 * (r.random() > .5)))
    L = [free([(sg * .74, .18, .40), (sg * .82, -.12, .42), (sg * .80, -.46, .46), (sg * .68, -.98, .50)], _w(.12, .8, .2, 1.0), o=5, open=.12, hl=0) for sg in (-1, 1)] + [free([(sg * .80, .26, .24), (sg * .88, -.02, .26), (sg * .84, -.36, .30)], _w(.14, .9, .2, 1.1), o=4, open=.2, hl=0) for sg in (-1, 1)]
    g = [arc(S, t, .72 + .06 * (i % 3), t * .97, .92 + .06 * (i % 2), 1.0, 0, 8) for i, t in enumerate(np.r_[span(-1.0, 1.0, 17), span(1.3, 3.0, 9), span(-3.0, -1.3, 9)])]
    def extra(s, c, stage):
        if stage == 'over' and s.s > 12: [s.stroke(c, q, s.lf * 1.5, s.cols[0], (.45, .5), .12, .9) for q in g]
        if stage == ('over' if sees(s, (0, .90, -.40), -.55) else 'behind'): coil(s, c, KN + np.array([0, .13, -.05]), .34)
    return dict(S=S, locks=L, lines=comb, extra=extra, teeth=.015, long=True, rim=.12)


new('5', ('#f6f2ea', '#d2ccc2', '#989086', '#2c2824'), '#8c8478', (PEAK[0][:-2] + [2.2, PI], PEAK[1][:-2] + [-.40, -.62]) if len(PEAK[0]) > 3 else PEAK, h05(), brow=.70, browcol='#a39b8e', eyes='liner', line=SHORT)


# ---- 19: a great round afro, black with a grey fringe of curls, one brow up
def h19():
    S = Skull(table=[(-.62, .70, .60, .72), (-.35, 1.02, .80, 1.10), (0, 1.24, .92, 1.34), (.45, 1.36, 1.06, 1.46), (.9, 1.32, 1.10, 1.42), (1.3, 1.12, .96, 1.18), (1.62, .76, .66, .80), (1.80, .40, .34, .42), (1.88, .02, .02, .02)]); C = curls(S, mu.HAFRO, 640, -.60, 1.86, .125, seed=505, edge='#77777c', hi=9.)
    def extra(s, c, stage):
        C(s, c, stage)
        if stage == 'face':
            for e, P_ in ((-1, [(-.62, .20), (-.52, .34), (-.36, .33), (-.14, .27), (-.15, .20), (-.36, .245), (-.50, .235), (-.58, .14)]), (1, [(.14, .30), (.30, .37), (.46, .47), (.62, .35), (.57, .27), (.46, .355), (.32, .28), (.17, .235)])):
                if s.H.facing(.36 * e, .3) > .06: c.fill(s.H.P(np.array(P_), .012), s.flat('#1b1718'))
    return dict(S=S, locks=[], extra=extra)


new('19', ('#3a393d', '#151416', '#0b0a0c', '#040405'), '#1c1a1a', mu.HAFRO, h19(), brow=.02, browcol='#f8d6ba', line=SHORT)


# ---- 6: a thick brown thatch of soft curls, low over the brow
H06 = ([0, .4, .7, .95, 1.1, 1.3, 1.6, 2.1, PI], [.40, .38, .30, .10, -.16, -.10, -.26, -.56, -.72])
def h06():
    S = Skull(table=[(-.75, .74, .60, .84), (-.40, .92, .72, 1.02), (0, 1.03, .90, 1.13), (.40, 1.08, .98, 1.18), (.80, 1.02, .97, 1.14), (1.10, .84, .82, .96), (1.32, .56, .54, .64), (1.44, .22, .20, .26), (1.48, .02, .02, .02)]); j, r = R(506); L = around(S, j, ((.10, ((1.3, -.42), (1.8, -.56), (2.4, -.80), (PI, -.92)), 19, .22, .20, 0), (.44, ((1.3, -.16), (1.8, -.24), (2.4, -.44), (PI, -.52)), 21, .30, .24, 1), (.76, ((1.2, .16), (1.8, .06), (2.4, -.10), (PI, -.16)), 19, .32, .26, 2), (1.02, ((1.2, .50), (1.8, .42), (2.4, .28), (PI, .22)), 17, .32, .26, 3), (1.24, ((1.2, .80), (PI, .62)), 15, .30, .26, 4), (1.42, ((1.1, 1.08), (PI, .96)), 11, .28, .22, 5)), w=.32, t0=1.18, wave=.05, nw=1.5)
    for i, t in enumerate(span(-1.05, 1.05, 13)): L.append(fall(S, t * .85, 1.0, t + j(.05), .16 - .10 * (i % 2) - .16 * max(0, abs(t) - .6) + j(.03), .27, .07, .16, .12, bow=j(.08), wave=.04, ph=j(1.), o=4, open=.42, hl=0))
    for i, t in enumerate(span(-.9, .9, 9)): L.append(fall(S, t * .5, 1.34, t + j(.05), .56 + j(.06), .32, .10, .20, .14, bow=.08 * np.sign(t), o=6 + i % 2, open=.42))
    return dict(S=S, locks=L + tuft((-.02, 1.40, .0), ((-.44, .20, .16), (-.24, .24, .24), (.26, .24, .24), (.44, .18, .14), (-.24, .22, -.28), (.28, .20, -.30)), .18), teeth=.03, rim=.04)


new('6', ('#8e6c5e', '#5e4438', '#37251e', '#160d0a'), '#5e4030', H06, h06(), skin='skinw', brow=1.0, browcol='#4a342a', line=SHORT)


# ---- 8: black layered spikes thrown across from a parting far to one side
def h08():
    S = Skull(Y0=.34, TOP=1.34, AX=.98, FR=.95, BK=1.08, e=2.1, tuck=.12); j, r = R(508); L = []; P0 = -.42
    for t, y, w, b, o in ((-.62, -.16, .24, .04, 12), (-.78, .0, .28, .05, 11), (-.94, -.10, .30, .05, 10), (-1.12, -.02, .30, .04, 9), (-1.30, -.18, .30, .03, 8)): L.append(fall(S, P0, 1.14, t, y + j(.03), w * 1.2, .09, .10, .04, bow=b, o=o, e=1.0, open=.42))
    for t, y, w, o in ((-.12, .50, .26, 11), (.12, .34, .30, 10), (.36, .22, .32, 9), (.60, .08, .34, 8), (.84, .0, .34, 7), (1.06, -.14, .34, 6), (1.28, -.24, .34, 5)): L.append(fall(S, P0 + .06, 1.16, t, y + j(.03), w * 1.2, .09, .12, .04, bow=.08, o=o, e=.95, open=.42))
    for t0, y0, t, y, w, o in ((-.36, 1.16, .30, .80, .34, 13), (-.30, 1.18, .74, .60, .36, 13), (-.22, 1.24, 1.14, .46, .38, 12), (-.1, 1.30, 1.44, .30, .38, 12), (-.30, 1.24, .9, 1.02, .36, 14), (-.1, 1.32, 1.5, .84, .38, 14)): L.append(fall(S, t0, y0, t, y, w, .13, .24, .12, bow=.05, o=o, open=.42))
    for x, y, z, X, Y, Z, w in ((-.38, 1.10, .50, -.74, 1.40, .52, .22), (-.32, 1.14, .48, -.40, 1.62, .44, .26), (-.24, 1.18, .42, -.02, 1.78, .30, .32), (-.10, 1.22, .34, .44, 1.84, .16, .36), (.10, 1.24, .20, .76, 1.70, .02, .38), (.30, 1.20, .06, 1.04, 1.52, -.12, .38), (.0, 1.26, -.04, .42, 1.74, -.44, .38), (.36, 1.18, -.16, .92, 1.52, -.56, .38), (-.24, 1.22, -.04, -.26, 1.70, -.50, .36), (.06, 1.20, -.34, .26, 1.60, -.86, .38), (-.46, 1.08, .10, -.88, 1.34, -.24, .34)): L.append(free([(x, y, z), (x * .5 + X * .5 - .02, y * .45 + Y * .55 + .08, z * .5 + Z * .5), (X, Y, Z)], _w(w, .45, .45, 1.4), o=15, open=.32))
    L += around(S, j, ((.70, ((1.3, -.34), (1.6, -.22), (2.1, -.46), (2.6, -.76), (PI, -.84)), 17, .24, .08, 1), (1.02, ((1.2, .10), (1.8, .02), (2.5, -.24), (PI, -.32)), 15, .34, .12, 3), (1.28, ((1.2, .54), (2.0, .46), (PI, .28)), 13, .34, .14, 5)), w=.38, t0=1.42)
    return dict(S=S, locks=L, upright=1, teeth=.03, rim=.05, fine=1)


new('8', ('#54525a', '#1a191d', '#0d0c0f', '#040405'), '#4a4850', ([0, .3, .6, .82, .98, 1.10, 1.25, 1.45, 1.8, 2.4, PI], [.60, .50, .42, .32, .20, .02, -.08, .02, -.12, -.40, -.52]), h08(), brow=1.1, browcol='#141317', eyes='liner', line=SHORT)


# ---- 10: a wild cream mane over a broad black headband with four white diamonds
H10 = ([0, .4, .8, 1.0, 1.2, 1.4, 1.8, 2.4, PI], [.74, .74, .70, .62, .30, .0, -.20, -.44, -.56])
def h10():
    S = Skull(Y0=.36, TOP=1.40, AX=1.02, FR=.94, BK=1.12, e=2.05, tuck=.10); j, r = R(510); L = []
    for t, y, w, b, o in ((-.24, .74, .30, .06, 9), (-.52, .70, .34, .08, 10), (-.80, .62, .36, .08, 9), (-1.06, .46, .36, .06, 8), (-1.30, .20, .36, .04, 7), (.06, .76, .28, -.04, 9), (.34, .72, .34, -.08, 10), (.64, .58, .36, -.08, 11), (.92, .48, .36, -.06, 10), (1.18, .30, .36, -.04, 8), (1.36, .08, .36, .0, 7)): L.append(fall(S, -.02, 1.37, t, y + j(.03), w * 1.2, .14, .20, .14, bow=b, wave=.05, ph=j(1.), o=o, e=1.0, open=.42))
    for x, y, z, X, Y, Z, w in ((-.10, 1.26, .34, -.56, 1.60, .34, .26), (-.04, 1.28, .30, -.24, 1.76, .24, .28), (.02, 1.30, .24, .12, 1.84, .14, .30), (.10, 1.28, .20, .46, 1.76, .06, .30), (.22, 1.24, .10, .76, 1.56, -.04, .32), (-.24, 1.22, .10, -.80, 1.46, -.02, .32), (-.12, 1.28, -.10, -.36, 1.70, -.44, .34), (.14, 1.28, -.10, .40, 1.70, -.46, .34)): L.append(free([(x, y, z), (x * .5 + X * .5, y * .4 + Y * .6 + .05, z * .5 + Z * .5), (X + .10 * np.sign(X), Y - .06, Z)], _w(w, .5, .45, 1.4), o=12, open=.35))
    L += around(S, j, ((.60, ((1.3, -.74), (1.6, -.86), (2.1, -.78), (2.6, -1.04), (PI, -1.10)), 17, .30, .20, 1), (.80, ((1.3, -.22), (1.8, -.32), (2.5, -.56), (PI, -.64)), 17, .36, .22, 3), (1.10, ((1.2, .28), (1.8, .20), (2.5, -.04), (PI, -.12)), 15, .38, .24, 5), (1.34, ((1.2, .70), (2.0, .60), (PI, .42)), 13, .34, .22, 7)), w=.36, t0=1.34, wave=.10, nw=1.7)
    def extra(s, c, stage):
        if stage != 'face': return
        H_ = s.H; t = np.linspace(-2.0, 2.0, 80); lo = lambda t: .30 - .16 * np.clip(np.abs(t) - .5, 0, 9); hi = lambda t: .80 - .20 * np.clip(np.abs(t) - .6, 0, 9); ring = lambda t, y, k=1.055: np.stack([np.sin(t) * np.interp(y, H_.yy, H_.A) * k, y + 0 * t, np.cos(t) * np.where(np.cos(t) > 0, np.interp(y, H_.yy, H_.F), np.interp(y, H_.yy, H_.B)) * k], -1)
        for a, b in fh._runs((ring(t, .5) - [0, .5, 0]) @ s.R[2] > .02, 4):
            g = t[a:b]; P_ = np.vstack([s.P(ring(g, lo(g))), s.P(ring(g[::-1], hi(g[::-1])))]); kit.outline(c, P_, s.lf * 1.6, s.ink); c.fill(P_, s.flat('#1d1c20')); c.clip(P_)
            c.fill(np.vstack([s.P(ring(g, lo(g) + .30)), s.P(ring(g[::-1], lo(g[::-1]) + .36))]), s.flat('#34333a'), .8); ct_ = .52
            for dx, dy in ((0, .115), (0, -.115), (-.115, 0), (.115, 0)):
                q = np.array([ring(np.array([ct_ + (dx + u) / .82]), np.array([.53 + dy + v]), 1.06)[0] for u, v in ((0, .075), (.075, 0), (0, -.075), (-.075, 0))])
                if (q.mean(0) - [0, .5, 0]) @ s.R[2] > .06: c.fill(s.P(q), s.flat('#f4f4f6'))
            c.unclip()
    return dict(S=S, locks=L, long=True, extra=extra, rim=.10)


new('10', ('#fffaf0', '#ecdfc6', '#b09c7c', '#362a1c'), '#8a7a58', H10, h10(), brow=.80, browcol='#b39c74', line=([0, 1.0, 1.2, PI], [.40, .30, .10, -.2]))


# ---- 13: hair drawn up into one tall black spire with three red stripes
TALL = [(-.60, .62, .56, .80), (-.30, .82, .70, .98), (0, .94, .84, 1.10), (.35, .95, .88, 1.13), (.65, .90, .92, 1.08), (.95, .76, .86, .96), (1.25, .58, .68, .80), (1.55, .40, .48, .60), (1.85, .23, .26, .38), (2.08, .09, .08, .18), (2.18, .01, -.02, .06)]
H13 = ([0, .10, .30, .70, .86, .96, 1.08, 1.18, 1.32, 1.5, 1.8, 2.3, PI], [.46, .52, .57, .57, .44, .16, -.14, -.12, .10, .02, -.16, -.46, -.56])
def h13():
    S = Skull(table=TALL); j, r = R(513); L = []; hem = tab(H13)
    for y, n, ln, w, up in ((-.30, 9, .30, .20, .5), (-.05, 13, .32, .22, .9), (.22, 15, .34, .24, 1.1), (.50, 15, .34, .24, 1.2), (.80, 13, .36, .24, 1.3), (1.10, 11, .36, .22, 1.4), (1.40, 9, .34, .19, 1.5), (1.66, 7, .30, .15, 1.6)):
        for i in range(n):
            t = (i + .5 * (int(y * 10) % 2)) * 2 * PI / n; t = math.atan2(math.sin(t), math.cos(t))
            if y > float(hem(t)) + .10 and (abs(t) > .75 or y > 1.5): L.append(dict(thorn(S, t, y + j(.04), ln * 1.75 * (1 + j(.15)), w * 1.35, float(np.interp(y, [0, 1.6], [.26, .13])), o=int(y * 3) + 3), hl=float((i * 7 + int(y * 50)) % 4 == 0)))
    for t in span(-.78, .78, 9): L.append(rise(S, t, float(hem(t)) + .02, t * .55, 1.5 + j(.12), .24, .015, .0, .02, root=.7, o=9, open=.62))
    RED = '#d81e26'; st = [(-.76, 1.66, .062), (-.46, 1.92, .070), (-.12, 2.12, .092)]
    def extra(s, c, stage):
        if stage != 'over': return
        for t0, y1, w in st:
            y = np.linspace(float(hem(t0)) + .0, y1, 26); u = np.linspace(0, 1, 26); t = t0 * (1 - .15 * u); k = 1.045; W_ = w * (1 - u ** 2.2) + .004; q = S(t, y, k); d = np.c_[np.ones(26), 0 * u, 0 * u] * W_[:, None]
            if (q[6] - C0) @ s.R[2] < .16: continue
            P_ = np.vstack([s.P(q - d), s.P(q + d)[::-1]]); c.line(P_, s.lf * 1.3, s.ink, closed=True, taper=(0, 0)); c.fill(P_, s.flat(RED)); c.fill(np.vstack([s.P(q + d * .35), s.P(q + d)[::-1]]), s.flat('#9c1218'), .7)
    return dict(S=S, locks=L, upright=1, extra=extra, teeth=.02, rim=.03)


new('13', ('#5c5658', '#262224', '#141113', '#060506'), '#b02228', H13, h13(), brow=1.15, browcol='#1a1718', eyes='liner', line=SHORT)


# ---- 21: one smooth black pyramid with pale edges and a deep point on the brow
H21 = ([0, .14, .30, .46, .60, .74, .86, .98, 1.10, 1.20, 1.34, 1.5, 1.8, 2.3, 2.8, PI], [.32, .46, .57, .60, .57, .46, .36, .06, -.42, -.10, .10, .10, -.10, -.42, -.56, -.72])
def h21():
    S = Leaning(Skull(table=[(-.75, .52, .50, .74), (-.45, .72, .62, .94), (0, .88, .84, 1.08), (.35, .97, .95, 1.20), (.60, .97, .99, 1.20), (.85, .85, .92, 1.04), (1.15, .66, .76, .82), (1.45, .47, .55, .58), (1.75, .29, .34, .36), (2.0, .12, .15, .15), (2.16, .01, .01, .01)]), [.6, .85, 1.15, 1.45, 1.75, 2.0, 2.16], [0, .07, .18, .27, .33, .36, .37]); j, r = R(5013); L = []; GY = ('#a09ea6', '#77757c', '#55535a')
    for sg in (-1, 1):
        for t, y, ln, w in ((1.45, 1.00, .40, .18), (1.5, 1.26, .40, .17), (1.55, 1.50, .36, .15), (1.6, 1.72, .30, .12)): L.append(thorn(S, sg * t, y - .10, ln, w, .06, o=4, col=GY, hl=0))
    for t, y, ln, w in ((PI, .76, .50, .22), (PI, 1.1, .50, .20), (PI, 1.4, .46, .16), (2.7, .60, .46, .20), (-2.7, .60, .46, .20)): L.append(thorn(S, t, y, ln, w, .10, o=4, col=GY, hl=0))
    for t in (2.5, 2.75, 3.0, -2.5, -2.75, -3.0): L.append(fall(S, t, -.05, t, -.66 - .10 * (abs(t) > 2.8) + j(.04), .22, .0, .0, o=1, open=.6, hl=0))
    L += [free([(sg * .78, .16, .36), (sg * .80, -.14, .38), (sg * .70, -.52, .44)], _w(.18, .9, .2, 1.0), o=5, open=.45, hl=0) for sg in (-1, 1)]
    def extra(s, c, stage):
        if stage != 'shell': return
        dk, gy = s.cols[2], s.flat('#6d6b72')
        def fan(t0, y0, tip):                                                                     # dark licks running up from the hairline
            for t, y, w in tip:
                q = S(np.array([t0 - w, t, t0 + w]), np.array([y0, y, y0]), 1.004)
                if (q[1] - C0) @ s.R[2] > .05: c.fill(s.P(q), dk)
        fan(0, .46, ((-.42, .82, .10), (-.24, .92, .08), (0, 1.02, .06), (.24, .92, .08), (.42, .82, .10)))
        for sg in (-1, 1): fan(sg * .95, .34, ((sg * .62, .74, .12), (sg * .82, .70, .12), (sg * 1.2, .72, .12)))
        for sg in (-1, 1):                                                                        # the pale ragged flash up the back edge
            y = np.array([.42, .74, .66, 1.0, .92, 1.28, 1.22, 1.62, 2.1, 2.1, 1.6, 1.1, .6]); t = np.array([2.75, 2.45, 2.62, 2.35, 2.55, 2.3, 2.5, 2.3, 2.6, PI, PI, PI, PI]) * sg; q = S(t, y, 1.004)
            if (S(sg * 2.6, 1.) - C0) @ s.R[2] > .0: c.fill(s.P(q), gy)
    return dict(S=S, locks=L, upright=1, extra=extra, rim=.10, teeth=0.)


new('21', ('#8a888e', '#2f2d31', '#1a181b', '#070607'), '#8c8a92', H21, h21(), brow=1.1, browcol='#232125', eyes='liner', line=SHORT)


# ---- 17: very long straight black-brown hair, a few strands down the middle of the face
def h17():
    S = Skull(Y0=.24, TOP=1.40, AX=.93, FR=.94, BK=1.03, e=2.0, tuck=.0, low=-3.4); j, r = R(517); L = []
    for t, y, w, b, o in ((-.52, .22, .22, .05, 9), (-.36, .44, .20, .04, 10), (.40, .40, .18, .04, 9)): L.append(fall(S, .0, 1.38, t, y, w, .05, .0, bow=b, o=o, e=.9, open=.45))
    L += [free([(-.02, 1.22, .62), (.00, .82, .92), (.04, .34, .98), (.18, -.22, .95), (.46, -.62, .86)], _w(.20, .4, .5, 1.2), o=15, open=.2), free([(.06, 1.20, .62), (.20, .80, .90), (.28, .34, .93), (.36, -.10, .90), (.52, -.46, .84)], _w(.15, .4, .5, 1.2), o=14, open=.2)]
    for sg in (-1, 1):
        for x0, x1, x2, x3, y, z, w, o in ((.56, .80, .74, .66, -2.10, .66, .22, 12), (.64, .90, .88, .92, -2.90, .50, .32, 9), (.60, .96, 1.02, 1.10, -3.10, .34, .36, 8), (.50, .98, 1.12, 1.26, -2.96, .14, .36, 7), (.44, .84, .82, .78, -2.70, .58, .24, 10)): L.append(free([(sg * x0 * .42, 1.20, z * .42 + .10), (sg * x1, .30, z * .8 + .08), (sg * x2, -.90, z + .10), (sg * x2, -1.7, max(z, .45) + .50), (sg * x3, y + j(.06), max(z, .45) + .72)], _w(w, .55, .45, 1.1), o=o, open=.35, sway=1.))
        L += [free([(sg * .86, .40, .0), (sg * 1.06, -.5, .05), (sg * 1.34, -1.5, .06), (sg * 1.46, -2.2, .06), (sg * 1.40, -2.6, .06)], .05, o=6, open=.05, hl=0)]
    for t, y in ((1.7, -2.05), (1.95, -2.35), (2.2, -2.2), (2.45, -2.45), (2.7, -2.3), (2.95, -2.5)):
        for sg in (-1, 1): X = math.sin(t) * .90; Z = math.cos(t) * .98; L.append(free([(sg * X * .40, 1.22, Z * .40), (sg * X * 1.02, .40, Z * 1.02), (sg * X * 1.08, -.7, Z * 1.04 - .06), (sg * X * 1.18, -1.5, Z * .7 - 1.0), (sg * X * 1.16, y + j(.05), Z * .5 - 1.35)], _w(.46, .6, .5, 1.2), o=4 + int(t * 10) % 2, open=.4, sway=1.))
    L.append(free([(0, 1.30, -.40), (0, .4, -1.05), (0, -.7, -1.12), (0, -1.5, -1.7), (.02, -2.45, -1.9)], _w(.50, .6, .5, 1.2), o=6, open=.45, sway=1.))
    return dict(S=S, locks=L, long=True, reach=2.6, rim=.08, spots=[(arc(S, t, y, t * 1.03, y - .24, 1.09), 2.2) for t, y in ((-1.0, .84), (-.82, .90), (-.6, .84), (-.44, .88), (.5, .88), (.72, .84), (.95, .88), (1.5, .84), (-1.5, .84), (1.9, .88), (-1.9, .88), (2.4, .84), (-2.4, .84), (2.9, .88))])


new('17', ('#7c7078', '#2c2629', '#171315', '#070506'), '#5a4650', ([0, .24, .5, .75, .95, 1.10, 1.3, 1.6, 2.2, PI], [.72, .68, .52, .30, .0, -.30, -.50, -.60, -.66, -.70]), h17(), brow=.60, browcol='#241f22', eyes='liner', line=SWEPT)


# ---- 18: coral pink, parted to one side, one long smooth lock past the cheek
def h18():
    S = Skull(Y0=.30, TOP=1.38, AX=.98, FR=.96, BK=1.07, e=2.0, tuck=.10); j, r = R(518); L = []
    L += [free([(.20, 1.24, .58), (-.30, 1.08, .82), (-.66, .62, .84), (-.80, .02, .74), (-.74, -.62, .70), (-.52, -1.18, .70)], _w(.42, .5, .5, 1.1), o=14, open=.25), free([(.14, 1.28, .48), (-.44, 1.10, .66), (-.86, .54, .62), (-.95, -.06, .56), (-.86, -.76, .58)], _w(.40, .5, .5, 1.1), o=13, open=.3)]
    for t, y, w, b, o in ((-.44, .52, .22, .06, 11), (-.60, .30, .26, .07, 10)): L.append(fall(S, .26, 1.35, t, y, w * 1.2, .12, .04, .06, bow=b, o=o, e=.85, open=.5))
    for t0, t, y, w, o in ((.18, -.70, .86, .38, 15), (.05, -1.14, .70, .40, 15), (-.2, -1.5, .46, .40, 12)): L.append(fall(S, t0, 1.37, t, y, w, .15, .18, .12, bow=-.05, o=o, open=.55))
    for t, y, w, fl, o in ((.44, .62, .20, .05, 11), (.60, .36, .28, .06, 10), (.76, .10, .30, .06, 10), (.92, -.32, .32, .02, 11), (1.10, -.10, .32, .16, 9), (1.28, -.24, .32, .26, 8)): L.append(fall(S, .30, 1.35, t, y, w * 1.2, .11, fl, .06, bow=.08, o=o, e=.82, open=.5))
    L += around(S, j, ((.66, ((1.3, -.44), (1.7, -.34), (2.2, -.54), (2.7, -.74), (PI, -.82)), 17, .36, .16, 1), (1.02, ((1.2, .04), (1.8, .0), (2.5, -.22), (PI, -.30)), 15, .42, .20, 3), (1.32, ((1.2, .54), (2.0, .46), (PI, .30)), 11, .26, .14, 5)), w=.40, t0=1.42)
    return dict(S=S, locks=L, long=True, rim=.10, spots=[(arc(S, t, y, t * 1.05, y - .16, 1.13), 2.0) for t, y in ((-1.05, .98), (-.85, 1.04), (-.6, 1.06), (.6, .98), (.82, .94), (1.5, .9), (1.7, .94), (-1.6, .9), (2.4, .9), (-2.4, .9), (3., .9))])


new('18', ('#ffc4b4', '#ec8074', '#b04c48', '#421614'), '#c8605a', OPEN, h18(), brow=.65, browcol='#c25c54', eyes='liner', line=SHORT)


# ---- 23: a shaggy indigo mop with lime green beneath at the neck
def h23():
    S = Skull(Y0=.26, TOP=1.37, AX=1.02, FR=.98, BK=1.09, e=2.05, tuck=.10); j, r = R(523); L = []; GN = ('#c0e85a', '#86b524', '#4f7212')
    for i, (t, y, w) in enumerate(((-1.12, -.10, .32), (-.94, .02, .32), (-.74, .08, .30), (-.56, .20, .26), (-.36, .06, .30), (-.16, -.12, .32), (.04, -.04, .32), (.24, .10, .30), (.44, .24, .24), (.64, .04, .30), (.84, .08, .32), (1.04, -.08, .32), (1.20, -.18, .32))): L.append(fall(S, t * .55, 1.16, t + j(.03), y + j(.03), w * 1.15, .08, .10, .06, bow=-.05 * np.sign(t), o=5 + i % 3, open=.42))
    for t0, t, y, w, b, o in ((-.05, -1.08, .54, .40, -.10, 9), (-.03, -.66, .56, .38, -.08, 10), (.0, -.24, .60, .34, -.06, 11), (.03, .18, .62, .34, .06, 11), (.05, .60, .56, .38, .08, 10), (.07, 1.04, .52, .40, .10, 9)): L.append(fall(S, t0, 1.35, t, y + j(.03), w, .11, .16, .12, bow=b, o=o, open=.46))
    L += around(S, j, ((.66, ((1.2, -.32), (1.5, -.24), (2.0, -.32), (2.6, -.42), (PI, -.46)), 19, .26, .12, 2), (1.0, ((1.2, .08), (1.8, .06), (2.5, -.08), (PI, -.12)), 15, .34, .18, 4), (1.30, ((1.2, .52), (2.0, .46), (PI, .34)), 13, .32, .20, 6)), w=.40, t0=1.26)
    L += [fall(S, t, -.14, t + j(.04), y + j(.05), .28, .0, .20, .10, o=0, open=.4, col=GN) for t, y in ((1.40, -.62), (1.58, -.84), (1.80, -.74), (2.02, -.98), (2.26, -.86), (2.50, -1.06), (2.76, -.92), (3.0, -1.10), (-1.40, -.62), (-1.58, -.84), (-1.80, -.74), (-2.02, -.98), (-2.26, -.86), (-2.50, -1.06), (-2.76, -.92), (-3.0, -1.10))]
    L += tuft((.0, 1.33, .0), ((-.40, .20, .10), (-.22, .28, .16), (.20, .20, .20), (.36, .16, .0), (-.20, .20, -.28), (.24, .18, -.28)), .17)
    return dict(S=S, locks=L, long=True, rim=.08, spots=[(arc(S, t, y, t * 1.03, y - .24, 1.12), 3.0) for t, y in ((-.78, .84), (-.66, .78), (-.54, .84), (-.16, .82), (-.04, .76), (.08, .82), (.50, .84), (.62, .78), (.74, .84), (1.5, .8), (-1.5, .8), (2.2, .78), (-2.3, .78), (3., .78))])


new('23', ('#8088c4', '#3c4076', '#23264c', '#0c0d20'), '#7aa028', ([0, .6, .9, 1.1, 1.5, 2.1, PI], [.42, .40, .30, .02, -.12, -.24, -.30]), h23(), brow=.75, browcol='#30335f', line=SHORT)


# ---- 25: a short black fuzzy bowl, paler at the edge, cropped at the nape
H25 = ([0, .5, .8, .98, 1.12, 1.24, 1.42, 1.8, 2.3, PI], [.30, .30, .24, .06, -.18, .02, .12, -.06, -.30, -.42])
def h25():
    S = Skull(table=[(-.60, .62, .56, .74), (-.30, .74, .66, .86), (-.04, .96, .84, 1.06), (.36, 1.02, .96, 1.13), (.76, .99, .95, 1.10), (1.06, .82, .80, .92), (1.28, .56, .54, .62), (1.40, .22, .20, .26), (1.44, .02, .02, .02)]); j, r = R(525); L = fluff(S, H25, 210, 525, -.10, 1.42, (.22, .34), (.13, .20), (-.35, .40), (.1, .8), (.0, .4), .30, edge='#6a6872')
    L += around(S, j, ((.10, ((1.3, -.06), (1.8, -.18), (PI, -.30)), 27, .16, .10, 0), (.34, ((1.3, .10), (1.8, .06), (PI, -.04)), 27, .18, .12, 1), (.58, ((1.2, .32), (PI, .24)), 25, .18, .12, 2), (.82, ((1.2, .56), (PI, .48)), 23, .18, .12, 3), (1.04, ((1.2, .80), (PI, .72)), 19, .17, .12, 4), (1.24, ((1.2, 1.02), (PI, .94)), 15, .16, .10, 5)), w=.22, t0=1.2, hl=.3, edge='#6a6872')
    for i, t in enumerate(span(-1.02, 1.02, 25)): L.append(fall(S, t * .94, .72, t + j(.03), .14 - .09 * (i % 2) - .10 * max(0, abs(t) - .6) + j(.03), .17, .04, .06, .02, o=3, open=.5, hl=0))
    L += tuft((.0, 1.38, .0), ((-.32, .16, .10), (-.18, .22, .12), (.02, .24, .10), (.20, .20, .12), (.34, .14, .08), (-.16, .16, -.22), (.18, .16, -.22)), .12)
    return dict(S=S, locks=L, teeth=.03, rim=.0)


new('25', ('#6a6872', '#2b2930', '#17161a', '#070709'), '#5a5862', H25, h25(), brow=.95, browcol='#222026')


# ---- 50: a very dark green crop, hard brows
def h50():
    S = Skull(Y0=.35, TOP=1.17, AX=.81, FR=.82, BK=.98, e=2.2, tuck=.08); r = np.random.default_rng(550); g = [(t, y) for t, y in zip(r.uniform(-PI, PI, 70), r.uniform(.70, 1.02, 70))]
    def extra(s, c, stage):
        if stage == 'shell' and s.s > 11: [s.stroke(c, arc(S, t, y, t * 1.01, y - .08, 1., 0, 4), s.lf * 1.3, '#93a896', (.35, .5), .14, .85) for t, y in g]
        if stage == 'face': scowl(s, c, 1.15)
    return dict(S=S, locks=[], extra=extra, rim=.07, teeth=.05)


new('50', ('#5c7460', '#2d3f32', '#1a271f', '#0a100c'), '#3c5c4a', mu.H76, h50(), skin='skinw', brow=1.65, browcol='#22332a', eyes='liner')


# ---- 55: short rough white hair pushed over, the other side shaved dark
H55 = ([0, .3, .6, .74, .86, .98, 1.10, 1.24, 1.5, 2.2, PI], [.60, .60, .58, .54, .40, .16, -.10, -.02, .08, -.24, -.34])
def h55():
    S = Skull(Y0=.40, TOP=1.24, AX=.86, FR=.84, BK=1.0, e=2.35, tuck=.08); j, r = R(555); hem = tab(H55); L = []; T = np.linspace(.74, 2.70, 90); cut = lambda t: PchipInterpolator([.70, 1.1, 1.8, 2.25, 2.72], [.70, .84, .84, .52, -.34])(np.clip(t, .70, 2.72))
    for i, t in enumerate(span(-1.0, .86, 17)): L.append(fall(S, t + .16, 1.02, t, .50 + .10 * max(0, t) - .10 * max(0, -t - .5) - .05 * (i % 2) + j(.03), .17, .04, .06, .03, o=6, open=.5, hl=0))
    for i in range(150):
        y = 1.26 - 1.55 * (i + .5) / 150; t = i * 2.39996; t = math.atan2(math.sin(t), math.cos(t))
        if y < float(hem(t)) + .06 or (.70 < t < 2.72 and y < float(cut(t)) + .06): continue
        L.append(dict(spike(S, t, y, r.uniform(.22, .34), r.uniform(.13, .20), float(np.interp(y, [-.3, .5, 1.2], [-.6, .0, .9])) + j(.2), -.45 + j(.3), r.uniform(-.1, .3), o=int(y > .5) + int(y > .95), open=.42), hl=0))
    for y0, o in ((.24, 1), (.52, 2), (.80, 3), (1.06, 4)):
        for t in np.r_[span(1.6, PI, 8), span(-PI, -1.2, 10)]:
            y1 = y0 - .30 + j(.04)
            if t < 0 or y1 > float(cut(t)) - .06: L.append(fall(S, t + .05, y0, t - .05 + j(.04), y1, .22, .03, .10, .06, o=o, open=.5, hl=0))
    def extra(s, c, stage):
        if stage == 'face': scowl(s, c)
        if stage != 'shell': return
        for a, b in fh._runs((S(T, .5) - C0) @ s.R[2] > -.25, 4): g = T[a:b]; c.fill(s.P(np.vstack([S(g, hem(g) - .06, 1.004), S(g[::-1], cut(g[::-1]) + .10, 1.004)])), s.flat('#5b5b72'))
    d = [(arc(S, t, y, t - .10, y - .05, 1.10, .02, 5), 1.7, ('#8b8fb0',) * 3) for t, y in zip(r.uniform(-1.2, .6, 16), r.uniform(.72, 1.1, 16))]
    return dict(S=S, locks=L, upright=1, extra=extra, rim=0., spots=[], lines=d, teeth=.04)


new('55', ('#ffffff', '#eef0fb', '#b4b9dc', '#33344a'), '#2f4a30', H55, h55(), skin='skint', brow=.55, browcol='#e6e8f4', line=SHORT)


# ---- the two goalkeepers
from duel import keeper as kp
for _n in ('u01', 'u50'): kp.keeper(_n, 'kporange', _badge(694, 345, .125) + [([_k(WING / 5.4 + [225, 262])], 'ublk')], lambda no: [(back(no)[0][0], 'ublk')], lambda no: (('L', -1, _badge(-6, -14, .058)), ('R', 1, kp.flat(legno(no), {'ugold': 'ublk'}))), glove='ublk', boot='ublk')


def player(n, **sp): return rn.Fig(n, spec=sp or None, seed=SEED[n])
ALL = {n: functools.partial(player, n) for n in NUM}; mt_.ALL.update(ALL); mt_.OWN.update({n: mu.REST for n in NUM})

if __name__ == '__main__': squad.main('duel.ubers', sys.argv)
