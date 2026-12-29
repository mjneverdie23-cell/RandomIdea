"""The other number 11: number 11's slim build, tousled white hair, a teal and blue kit with black piping and white shorts, traced from the owner's pictures.
  snow() -> Fig        python -m duel.snow faces | body | sheet | team"""
import os, sys, math, functools
os.environ.setdefault('NUMBA_NUM_THREADS', '1'); os.environ.setdefault('OMP_NUM_THREADS', '1')
import numpy as np, cv2
from duel import ace as ac, mates as mt_, nine as nn
from duel.nine import *
from duel.nine import _mask, _ell, _leg, NineBody
from duel.ace import _A
NAME = 'm11'

MATS.update(msteal=('#93dde6', '#55b6c6', '#2f8298', '#174a5c'), msblue=('#3c7fb2', '#15568a', '#0d385c', '#071d33'), msglove=('#5a5a70', '#1d1d27', '#0c0c13', '#050508'), msblack=('#34343e', '#14141a', '#0a0a0e', '#050507'))
figure.DARK = type(figure.DARK)(list(figure.DARK) + ['msblue', 'msblack', 'msglove'])
add(NAME, dict(H=1.77, heads=7.0, mass=.88, sw=.091, limb=.86, chest=.95, waist=.90, neck=.90, hips=.94, foot=.96), dict(a=_A, nose=(.090, -.07, -.39, -.45, .135), ear=(.70, .10, -.32, -.10)),
    ('#ffffff', '#f7efec', '#c2a8b8', '#3e2e39'), '#7c786e', lambda r: [], dict(skin='skina', cloth='msblue', shorts='kitwhite', trim='msblue', sock='msteal', boot='aceblk', snug=.94, glove='msglove'), no='11', ink='msblue', cheek=0, brow=.55, browcol='#a8979a', line=LINE)

# ---- the kit, in pixels of the owner's picture (centre x = 167.5)
_FD = os.path.dirname(ac.FONT) + '/InterDisplay-'; _f = lambda n: _FD + n + '.otf' if os.path.exists(_FD + n + '.otf') else ac.FONT
def _k(q): q = np.asarray(q, float); return np.c_[548 + (q[:, 0] - 167.5) * 2.7, 350 + (q[:, 1] - 99) * 3 - 166.7]


_W = np.array([(104, 159), (106, 153), (108.5, 148), (109.5, 153), (113, 153), (117, 150.5), (120, 155.5), (126, 153), (134, 146), (128, 155), (122, 160), (117.5, 159.5), (115, 155), (109, 159.5), (105.5, 160)], float)
def _badge(x, y, r):
    """rings, a teal field with a notch to the right, a ball in the middle"""
    t = np.linspace(0, 2 * PI, 6)[:-1] - PI / 2
    return [([_ell(x, y, r, None, 34)], 'msblue'), ([_ell(x, y, r * .91, None, 34)], 'pxwhite'), ([_ell(x, y, r * .74, None, 30)], 'msblue'), ([_ell(x, y, r * .69, None, 30)], 'msteal'), ([np.array([(x + r * .6, y - r * .13), (x + r * .93, y - r * .13), (x + r * .93, y + r * .13), (x + r * .6, y + r * .13)])], 'msteal'),
            ([_ell(x + r * .53 * math.cos(a), y + r * .53 * math.sin(a), r * .055, None, 6) for a in np.r_[np.linspace(-2.7, -.45, 8), np.linspace(.7, 2.45, 4)]], 'msblue'), ([_ell(x, y, r * .34, None, 20)], 'pxwhite'), ([np.c_[x + r * .15 * np.cos(t), y + r * .15 * np.sin(t)]], 'msblack'), ([_ell(x + r * .29 * math.cos(a), y + r * .29 * math.sin(a), r * .065, None, 6) for a in t + PI / 5], 'msblack')]


FRONT11 = [([_k(q) for q in P_], c) for P_, c in [([_W], 'msblack')] + _badge(217.5, 152.5, 15) + [(_mask(t, a, b, c, d, 0, _f('SemiBold')), 'msblue') for t, a, b, c, d in (('MAN', 145, 197, 186, 197.5), ('SHINE', 106, 231, 201, 220), ('CITY', 137, 201, 224, 235.5))]]
@functools.lru_cache(None)
def back(no): x0, x1 = (470, 626) if no == '11' else {1: (502, 594), 2: (452, 644), 3: (410, 686)}[len(no)]; return [(ac._text(no, x0, x1, 330, 560), 'pxwhite')]
_s = lambda art, dx, dy, k=3.: [([q * k + [dx, dy] for q in P_], c) for P_, c in art]
LEG_R = _s(_badge(0, 0, 19), 3, 20); _SW = [(_W - [119, 153]) * .95 + [1, 29]]
@functools.lru_cache(None)
def legno(no): w = {1: 9, 2: 15, 3: 21}[len(no)]; return _s([(_mask(no, -w, w, -20, 17, 0, _f('Medium')), 'msblue'), (_SW, 'msblack')], -5 if no == '11' else {1: -9, 2: -17, 3: -27}[len(no)], 0, 2.6)


class CityBody(NineBody):
    """raglan sleeves and side panels in blue, the body teal, every seam piped in black; a polo collar over a teal placket"""
    def torso(self):
        rn.KitBody.torso(self); k = self.k; hw = .168 * self.m * self.b['chest']; ka = [0, .0675, .098, .12, .141, .151, .160]; kz = [.262, .247, .214, .178, .142, .106, .055]
        def cut(q):
            x, z, y = self.loc(q); x, z = np.abs(x), z / k; a = x / hw * .153; zr = np.interp(a, ka, kz); sl = (np.interp(a + .002, ka, kz) - np.interp(a - .002, ka, kz)) / .004; side = np.interp(z, [-.42, -.30, -.18, -.08, .02], [.89, .89, .91, .96, 1.15]) * hw + np.where(z > .06, 9., 0)
            v = np.where(y > 0, np.interp(a, [0, .054, .085, .10], [.2016, .221, .304, .5]), .222 - a * .10); return x, z, y, a, zr, np.sqrt(1 + sl * sl), side, v
        def teal(t, p, q): x, z, y, a, zr, s_, sd, v = cut(q); return (z < zr) & (z < v) & (x < sd)
        def pipe(t, p, q): x, z, y, a, zr, s_, sd, v = cut(q); w = .0040; return ((np.abs(z - zr) < w * s_) & (z < v) & (a < .158)) | ((np.abs(z - v) < w * 1.25) & ((a < .085) | ((y < 0) & (z < zr + w)))) | ((np.abs(x - sd) < w * k) & (z < zr))
        def placket(t, p, q): x, z, y, a, *_ = cut(q); return (y > 0) & (a < .015 + np.maximum(z - .212, 0) * .34) & (z > .2075) & (z < .243)
        for i in range(len(self.c.name)):
            if self.c.lab[i] == 'torso' and self.c.mat[i] == self.sp['cloth']: self.c.rule[i] = [(teal, 'msteal'), (pipe, 'msblack'), (placket, 'msteal')] + list(self.c.rule[i] or []) + [(self.notch, self.sp['skin'])]
        self.deco = [d for d in self.deco if not (d['kind'] in ('shard', 'cutsh', 'poly') and self.c.lab[d['prim']] == 'torso')]

    def notch(self, t, p, q): x, z, y = self.loc(q); z = z / self.k; return (y > 0) & (np.abs(x) / self.k < .024 + .5 * np.maximum(z - .243, 0)) & (z >= .243)

    def arm(self, s):
        AceBody.arm(self, s); i = self.prim['sl' + s]; self.c.rule[i] = [(lambda t, p, q: t > 1.0005, 'inside')]; j = self.prim['fa' + s]
        if self.sp.get('glove'): self.c.rule[j] = [(lambda t, p, q: t > .84, self.sp['glove'])] + list(self.c.rule[j] or [])                            # the cuff

    def legs(self):
        AceBody.legs(self); i = self.prim['pelv']; self.c.rule[i] = [(lambda t, p, q: self.loc(q)[1] / self.k > -.415, 'msteal')] + list(self.c.rule[i] or [])      # under the shirt the shorts take its colour: nothing white shows through when he bends
        for i in range(len(self.c.name)):
            if self.c.mat[i] == self.sp['shorts'] and i != self.prim['pelv']: self.c.rule[i] = [(lambda t, p, q: (lambda x, z, y: (z / self.k > -.405) & (y < .02))(*self.loc(q)), 'msteal')] + list(self.c.rule[i] or [])
        for s in 'LR': i = self.prim['st' + s]; self.c.rule[i] = self.c.rule[i][:1] + [(lambda t, p, q: np.abs(wrap(p - PI / 2)) < .40, 'msblack'), (lambda t, p, q: np.abs(wrap(p - PI / 2)) < .32, 'msblue')]

    def prints(self): return (1, FRONT11), (-1, back(ac.KITS[self.char]))
    def leg_prints(self): return ('R', 1, LEG_R), ('L', -1, legno(ac.KITS[self.char]))


ac.KITS[NAME] = '11'; ac.BODY[NAME] = CityBody


# ---- the hair: the picture is turned and tipped a little; this sets it straight (head units, eye line at 0)
def _h(*q):
    o = []
    for x, y in q: u = (x - 103) / 63.; o.append((-.35 + (u + .35) * .82 if u < -.35 else .35 + (u - .35) * 1.42 if u > .35 else u, (105 - y - (x - 103) * .0976) / 63.))
    return o


_FREE = [  # flicks along the outline, then the sides, then the fringe; as in mates: left edge, right edge to the tip, depth of shade (below 0: to white)
    (_h((98, 22), (84, 14), (68, 14), (54, 17), (47, 15)), _h((100, 30), (80, 23), (62, 23), (50, 21), (45, 17), (43.5, 11)), .35), (_h((98, 26), (97, 16), (94, 10)), _h((106, 26), (102, 14), (97, 8), (90, 5.5)), -.6), (_h((105, 24), (108, 14)), _h((114, 24), (112, 14), (110, 5)), .2),
    (_h((110, 24), (120, 21), (128, 25)), _h((112, 32), (122, 28), (129, 28), (137, 31)), -.5), (_h((126, 32), (137, 41), (144, 42)), _h((130, 42), (140, 45), (147, 44), (150, 38)), .1), (_h((120, 44), (134, 58), (146, 67), (152, 66)), _h((126, 28), (137, 40), (144, 54), (149, 61), (158, 63)), -.4),
    (_h((96, 24), (70, 22), (50, 28), (39, 37)), _h((98, 32), (74, 32), (54, 39), (43, 44), (34.5, 48)), .45), (_h((62, 40), (46, 48), (37, 51)), _h((64, 50), (48, 55), (37, 54.5), (28, 48.5)), .25),
    (_h((64, 48), (46, 55), (33, 62), (27, 70)), _h((66, 68), (48, 73), (38, 71), (31, 71), (28, 78)), .30), (_h((64, 66), (48, 73), (37, 79)), _h((66, 78), (50, 81), (39, 85), (30, 86)), .40), (_h((66, 76), (48, 84), (35, 90)), _h((68, 92), (52, 95), (37, 96.5), (22, 95.5)), -.3),
    (_h((68, 86), (52, 96), (43, 101)), _h((70, 102), (56, 109), (45, 108.5), (35, 106.5)), .45), (_h((62, 88), (53, 102), (48, 112)), _h((74, 88), (66, 104), (59, 116), (50, 123)), .70),
    (_h((124, 54), (134, 74), (137, 92), (137, 108)), _h((142, 54), (148, 72), (149.5, 88), (145, 104), (142, 123)), .55), (_h((143, 62), (147, 72)), _h((147, 64), (150, 75), (155, 82)), .1), (_h((128, 62), (133, 80), (134, 96), (132, 110)), _h((144, 68), (146, 86), (142, 101), (136, 112), (130, 121)), .75),
    (_h((70, 66), (62, 82), (59, 98), (58, 110)), _h((86, 66), (77, 80), (69, 94), (65, 106), (62, 117)), .80), (_h((110, 60), (115, 76), (117, 88)), _h((122, 60), (124, 76), (120, 95)), .85), (_h((118, 58), (123, 74), (127, 87)), _h((136, 62), (137, 80), (135, 91), (132, 100)), .45),
    (_h((86, 50), (77, 67), (70, 83), (66, 93)), _h((106, 52), (99, 69), (89, 83), (77, 94), (64, 102)), .50), (_h((97, 60), (92, 78), (87, 91)), _h((108, 60), (101, 81), (94, 94), (83, 104.5)), .65),
    (_h((100, 56), (99, 78), (96, 96), (89, 111)), _h((114, 56), (112, 80), (108, 97), (101, 110), (89, 120), (75, 124.5)), .40), (_h((107, 58), (109, 76), (108, 92), (103, 107)), _h((118, 58), (117.5, 76), (115, 90), (109, 105), (101.5, 120)), -.35)]
ac.STYLE[NAME] = dict(Y0=.36, TOP=1.33, AX=1.0, FR=1.02, BK=1.10, TUCK=.18, SMOOTH=True, FREE=True, FLICKS=16, FLARE=.15, RIM=False, STRANDS=(), FRINGE=[], UPPER=[(1.62, .40, 1.86, .22, .05), (2.02, .44, 1.84, .02, -.06), (2.36, .42, 2.62, .30, .06), (2.70, .46, 2.52, -.04, -.05), (3.02, .42, 3.26, .20, .06), (-2.86, .46, -3.04, -.08, -.05), (-2.50, .42, -2.26, .26, .06), (-2.14, .44, -2.34, .00, -.06), (-1.78, .42, -1.56, .24, .05)], TRACE=_FREE,
    HEM=([0, .55, .85, 1.10, 1.45, 2.1, PI], [.52, .52, .46, .12, -.06, -.26, -.34]), PARTS=((-1.9, 1.10, .55, -.12), (-1.45, .80, .35, .10), (1.75, 1.12, .60, .12), (1.45, .85, .40, -.08), (2.3, 1.15, .50, .10), (2.75, .90, .30, -.10), (-2.35, 1.15, .52, -.10), (-2.8, .95, .35, .12), (3.05, 1.24, .60, .10)),
    REST=[(sg * t, w, sg * (t + d), e, .05 * sg) for sg in (-1, 1) for t, w, d, e in ((.99, .34, .06, -.12), (1.24, .40, .10, -.34), (1.50, .42, .12, -.50), (1.76, .44, .16, -.38), (2.04, .46, -.10, -.58), (2.32, .44, .12, -.46), (2.62, .46, -.08, -.66), (2.90, .40, .10, -.52))] + [(PI, .44, PI - .10, -.70, .05)],
    SPIKES=[(t, y, ln, .30, up, lean) for t, y, ln, up, lean in ((-1.75, .42, .30, -.30, -.5), (1.80, .50, .30, -.25, .5), (-2.15, .75, .32, .15, -.5), (2.20, .20, .34, -.40, .5), (2.55, .80, .30, .10, .4), (-2.60, .30, .34, -.35, -.4), (3.05, .55, .30, -.15, .5), (-2.85, 1.05, .30, .45, -.5), (2.0, 1.02, .28, .40, .5), (-1.9, .02, .34, -.45, -.3), (2.75, -.02, .32, -.5, .3))],
    TURNED=[(t, y, ln, w, up, lean) for t, y, ln, w, up, lean in ((-1.50, .98, .30, .34, .10, -1.1), (-1.80, .66, .36, .38, -.22, -.9), (-1.62, .30, .36, .36, -.50, -.8), (-2.15, 1.04, .32, .36, .22, -1.0), (-2.20, .46, .38, .38, -.38, -.7), (-2.62, .80, .34, .38, -.05, -.8), (-2.05, .12, .40, .36, -.62, -.5), (-2.75, .28, .40, .40, -.52, -.5), (-3.02, 1.08, .28, .34, .20, -1.0),
            (1.56, .84, .34, .36, -.02, 1.0), (1.70, .46, .38, .36, -.40, .8), (1.92, 1.06, .28, .32, .16, 1.2), (2.02, .24, .38, .36, -.56, .6), (2.32, .70, .38, .40, -.16, .9), (2.48, .12, .40, .38, -.60, .5), (2.70, .98, .30, .36, .08, 1.0), (2.86, .48, .38, .40, -.36, .7), (3.08, .10, .40, .38, -.60, .3),
            (2.45, 1.27, .34, .22, .55, -1.3), (-2.30, 1.29, .28, .18, .70, 1.0))],
    LINES=[(w, _h(*q)) for w, q in ((1.5, ((101, 32), (97, 41), (90, 48), (79, 51))), (1.2, ((107, 34), (110, 37), (113, 42))), (1.5, ((104, 36), (102, 47), (96, 54), (86, 58))), (1.7, ((109, 47), (106, 59), (96, 69), (76, 73))), (1.4, ((115, 44), (114, 57), (106, 67))), (1.2, ((60, 47), (55, 53), (51, 60))), (1.2, ((59, 62), (48, 67), (34, 68))), (1.3, ((76, 58), (67, 64), (56, 70))), (1.4, ((120, 32), (128, 40), (133, 52))),
                               (1.2, ((73, 26), (62, 29), (52, 35))), (1.2, ((123, 64), (130, 72), (138, 76))), (1.1, ((60, 33), (66, 36), (71, 35))), (1.2, ((92, 26), (80, 30), (68, 34))), (1.1, ((126, 48), (131, 55), (133, 62))))],
    SPOTS=[_h((88, 36), (84, 42)), _h((112, 48), (112, 55)), _h((126, 54), (129, 60)), _h((70, 46), (65, 51))])

SEED[NAME] = 31; SPECS[NAME] = {}
def snow(**sp): return rn.Fig(NAME, spec=sp or None, seed=31)


mt_.ALL[NAME] = snow; mt_.OWN[NAME] = COOL
def _job(a): n, k, kw = a; cv2.setNumThreads(1); return rn.shot(mt_.ALL[n](), *k, **kw)


def _pool(J):
    from multiprocessing import Pool
    from duel import snow as me
    with Pool(4) as p: return p.map(me._job, J)


def faces():
    R = _pool([(NAME, ('stand', h, 1.66, 3., 4300), dict(w=560, hh=900, expr=dict(mood=m))) for h, m in ((PI, 'calm'), (PI * 1.10, 'calm'), (PI * .84, 'firm'), (PI * .5, 'calm'), (0., 'calm'), (PI * 1.5, 'calm'))]); comp.save('qa/duel/snow_faces.jpg', cv2.resize(comp.to8(np.vstack([np.hstack(R[:3]), np.hstack(R[3:])]), 0), None, fx=.75, fy=.75, interpolation=cv2.INTER_AREA), 92)


def body(): comp.save('qa/duel/snow_body.jpg', cv2.resize(comp.to8(np.hstack(_pool([(NAME, (COOL if i == 1 else 'stand', h), dict(w=480)) for i, h in enumerate((PI, PI * .86, PI * .5, 0.))])), 0), None, fx=.8, fy=.8, interpolation=cv2.INTER_AREA), 92)


def sheet(): rn.sheet(snow(), 'out/number11_city_sheet.png', COOL, ('calm', 'firm'), ('#8fd0d6', '#c9b8d6'), (5600, .05))


def team(dst='out/team_all_five.png'):
    cam = Camera3D((-12, -7.9, .86), (-12, 0, 1.10), 2650); s = Arena(cam, 30, .6, 4.2)
    for n, x, h in (('m50', -14.15, .18), ('ace', -13.0, .09), ('m9', -12.0, 0.), (NAME, -10.95, -.09), ('m23', -9.9, -.18)): s.player(n, mt_.OWN[n], x, 0, 0, PI + h, 'calm')
    s.ball(np.array([-12.52, -.9, .115]), .5); im = s.render(); comp.save(dst, comp.to8(comp.finish(np.asarray(im, np.float32), 0, bloom=.18, vig=.10, grain=.010, soft=.06), 0))


if __name__ == '__main__':
    from duel import snow as me
    getattr(me, sys.argv[1])(*sys.argv[2:])
