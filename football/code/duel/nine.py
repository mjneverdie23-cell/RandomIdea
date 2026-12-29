"""Number 99 of Paris X Gen: medium build, a mane swept back in flame-shaped tufts, blond to pink with white edges, two long strands before the face;
blue kit with a red and white cross and long undersleeves, traced from the owner's pictures.
  nine() -> Fig        python -m duel.nine faces | sheet | team"""
import os, sys, math, functools
os.environ.setdefault('NUMBA_NUM_THREADS', '1'); os.environ.setdefault('OMP_NUM_THREADS', '1')
import numpy as np, cv2
from duel import ace as ac, mates as mt_
from duel.mates import *
from duel.ace import AceBody, _both
NAME = 'm9'

MATS.update(pxblue=('#4c92d2', '#1f63a8', '#154478', '#0a2342'), pxnavy=('#4c5cb8', '#27358c', '#1a2262', '#0c1034'), pxred=('#b23a48', '#8e1f2d', '#5c1420', '#34090f'), pxwhite=('#ffffff', '#f5f0ea', '#b4bad2', '#848aa6'), pxink=('#2a3050', '#141a34', '#0c1022', '#060812'), skinc=('#f3c4aa', '#e0a68f', '#a86c62', '#5c3431'))
figure.DARK = type(figure.DARK)(list(figure.DARK) + ['pxnavy'])
add(NAME, dict(H=1.82, heads=7.35, mass=.97, sw=.100, limb=.99, chest=1.01, waist=.93, neck=.96, hips=.97, foot=.98),
    dict(a=[(-1.0, .13), (-.96, .21), (-.86, .36), (-.72, .49), (-.56, .59), (-.36, .65), (-.12, .69), (.12, .71), (.35, .72), (.6, .69), (.8, .55), (.93, .34), (1.0, .05)], nose=(.110, -.06, -.41, -.47, .16), ear=(.715, .10, -.32, -.10)),
    ('#fff0c8', '#f0cd94', '#b98d50', '#2a1712'), '#f0509a', lambda r: [], dict(skin='skinc', cloth='pxnavy', shorts='pxblue', trim='pxwhite', sock='pxblue', boot='kitwhite', snug=.94),
    no='99', ink='pxwhite', cheek=0, clean=True, brow=.80, browcol='#e2bd62', line=([0, .18, .45, .72, .90, 1.05, 1.25, 1.45, 1.7, 2.2, PI], [.62, .67, .70, .74, .60, .44, .26, .12, -.04, -.20, -.36]))


# ---- the kit, in pixels of the owner's photo (centre x = 127, four of our print units to a pixel)
def _k(q): q = np.asarray(q, float); return np.c_[548 + (q[:, 0] - 127) * 4, 350 + (q[:, 1] - 45) * 4 - 166.7]


def _mask(t, x0, x1, y0, y1, grow=0., font=ac.FONT):
    """lettering squeezed into a box; grow = a rim round it, in photo pixels"""
    f = ImageFont.truetype(font, 240); b = f.getbbox(t); p = 60; im = Image.new('L', (b[2] - b[0] + 2 * p, b[3] - b[1] + 2 * p)); ImageDraw.Draw(im).text((p - b[0], p - b[1]), t, 255, font=f); a = np.asarray(im); fx, fy = (x1 - x0) / (b[2] - b[0]), (y1 - y0) / (b[3] - b[1])
    if grow: a = cv2.dilate(a, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (int(2 * grow / fx) | 1, int(2 * grow / fy) | 1)))
    cs, _ = cv2.findContours((a > 127).astype(np.uint8), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE); return [np.c_[x0 + (c[:, 0] - p) * fx, y0 + (c[:, 1] - p) * fy] for c in (cv2.approxPolyDP(c, 1.2, True)[:, 0].astype(float) for c in cs) if len(c) > 2]


def _band(q, w):
    q = spl(np.array(q, float), n=8); w = np.interp(np.linspace(0, 1, len(q)), np.linspace(0, 1, len(w)), w) / 2; d = np.gradient(q, axis=0); n = np.c_[-d[:, 1], d[:, 0]] / np.hypot(*d.T)[:, None]; return np.vstack([q + n * w[:, None], (q - n * w[:, None])[::-1]])


_A1, _B1 = [(75, 51.5), (101, 69.5), (127, 88), (147, 104), (163, 118), (175, 135), (182, 153), (187, 180)], [(177, 50), (152, 69), (127, 88), (108, 104), (92, 118), (80, 136), (73, 156), (68, 182)]
_W, _R = [15.5, 15.5, 15.5, 15, 14, 12, 9.5, 6], [8.2, 8.2, 8.4, 8.2, 7.6, 6.4, 5, 3]
_sq = lambda x0, y0, x1, y1, g=0: np.array([(x0 - g, y0 - g), (x1 + g, y0 - g), (x1 + g, y1 + g), (x0 - g, y1 + g)], float)
_PXG = (('P', 80, 101, 113, 159), ('X', 115, 142, 112, 158), ('G', 157, 177, 112, 158)); _DOT = ((105, 149, 112.5, 157.5), (146, 149, 153.5, 157.5))


def _ell(x, y, a, b=None, n=22): t = np.linspace(0, 2 * PI, n + 1)[:-1]; return np.c_[x + a * np.cos(t), y + (b or a) * np.sin(t)]


def _crest(x, y, r):
    """a ball: white rim, dark panels, white patches, a red clover crossed by two seams"""
    o = [([_ell(x, y, r)], 'pxwhite'), ([_ell(x, y, r * .88)], 'pxink'), ([_ell(x + r * .02, y - r * .66, r * .26, r * .2, 9), _ell(x - r * .66, y - r * .05, r * .2, r * .26, 9), _ell(x + r * .68, y + r * .1, r * .16, r * .24, 9), _ell(x - r * .05, y + r * .68, r * .24, r * .18, 9)], 'pxwhite')]
    return o + [([_ell(x + dx * r * .24, y + dy * r * .24, r * .25, None, 12) for dx, dy in ((-1, -1), (1, -1), (-1, 1), (1, 1))], 'pxred')]


def _tri(x, y, k=1.):
    """the maker's peak: a white-edged dark triangle, one slash, a word below"""
    P_ = lambda *q: np.array(q, float) * k + [x, y]
    return [([P_((0, -9), (9.5, 4), (-7, 9))], 'pxwhite'), ([P_((-.1, -6.6), (7.2, 3.6), (-5.4, 7.2))], 'pxnavy'), ([P_((-3.4, -3.2), (-2.2, -4.6), (5, 4.2), (3.4, 4.8))], 'pxwhite')] + [(_mask('adibas', x - 8.5 * k, x + 10.5 * k, y + 8.5 * k, y + 14.5 * k), 'pxwhite')]


_front = [([_band(q, w)], c) for w, c in ((_W, 'pxwhite'), (_R, 'pxred')) for q in (_A1, _B1)] + _tri(74, 99) + _crest(181, 96, 10.5)
_front += [(sum([_mask(*q, grow=1.5)[:1] if q[0] == 'X' else [max(_mask(*q, grow=1.5), key=len)] for q in _PXG], []) + [_sq(*q, 1.4) for q in _DOT], 'pxink')] + [(_mask(*q), 'pxwhite') for q in _PXG] + [([_sq(*q) for q in _DOT], 'pxwhite'), (_mask('FOOTBALL', 87, 138, 168, 180), 'pxwhite'), (_mask('CLUB', 144, 167, 168, 180), 'pxwhite')]
FRONT9 = [([_k(q) for q in P_], c) for P_, c in _front]
def _outer(cs): return [c for i, c in enumerate(cs) if not any(j != i and cv2.pointPolygonTest(o.astype(np.float32).reshape(-1, 1, 2), tuple(map(float, c[0])), False) > 0 for j, o in enumerate(cs))]
@functools.lru_cache(None)
def back(no): x0, x1 = (107, 147) if len(no) == 1 else (91, 163); return [([_k(q) for q in _outer(_mask(no, x0, x1, 78, 146, 1.8))], 'pxink'), ([_k(q) for q in _mask(no, x0, x1, 78, 146)], 'pxwhite')]
_leg = lambda art, dx=0, dy=0: [([q * 4 + [dx, dy] for q in P_], c) for P_, c in art]
THIN = '/usr/share/fonts/opentype/inter/InterDisplay-Regular.otf'; THIN = THIN if os.path.exists(THIN) else ac.FONT
LEG_L = _leg(_crest(0, -6, 9.5) + _tri(0, 13, .62), 14, 0)
@functools.lru_cache(None)
def legno(no): w, dx = (6.5, -4) if len(no) == 1 else (9.5, 18); return _leg([(_mask(no, -w, w, -17, 15, 0, THIN), 'pxwhite')], dx, 4)


class NineBody(AceBody):
    def torso(self):
        rn.KitBody.torso(self); k = self.k
        def blue(t, p, q):
            x, z, y = self.loc(q); a = np.abs(x) / k; zr = np.where(a < .161, np.where(y > 0, np.minimum(.234 - (a - .086) * 1.135, .234), .250 - a * 1.0), .133 + .016 - (a - .161) * 3.6); v = np.where(y > 0, .194 + np.minimum(a, .09) * .56, 9.); return (z < zr * k) & (z < v * k)
        for i in range(len(self.c.name)):
            if self.c.lab[i] == 'torso' and self.c.mat[i] == self.sp['cloth']: self.c.rule[i] = [(blue, 'pxblue')] + list(self.c.rule[i] or []) + [(self.notch, self.sp['skin'])]
        self.deco = [d for d in self.deco if not (d['kind'] in ('shard', 'cutsh', 'poly') and self.c.lab[d['prim']] == 'torso')]

    def __init__(self, *a, **k):
        super().__init__(*a, **k); out = []
        for d in self.deco:                                                                    # nor through this shirt's wider print
            if d['kind'] == 'line' and self.c.lab[d['prim']] == 'torso':
                x, z, y = self.loc(self.c.point(d['prim'], np.linspace(d['t'][0], d['t'][-1], 9), np.linspace(d['p'][0], d['p'][-1], 9)))
                if ((y > 0) & (np.abs(x) < .150 * self.k) & (z > -.165 * self.k)).any(): continue
            out.append(d)
        self.deco = out

    def notch(self, t, p, q): x, z, y = self.loc(q); return (y > 0) & (np.abs(x) < (.0085 + .05 * np.maximum(z / self.k - .20, 0)) * self.k) & (z > .199 * self.k)
    def collar(self): super().collar(); i = self.prim['col']; self.c.mat[i] = self.sp['cloth']; self.c.rule[i] = list(self.c.rule[i] or []) + [(self.notch, self.sp['skin'])]

    def arm(self, s):
        """short navy sleeve over a long blue one, down to the wrist"""
        n0 = len(self.c.name); super().arm(s)
        for i in range(n0, len(self.c.name)):
            if self.c.mat[i] == self.sp['skin'] and self.c.lab[i] not in ('hand' + s,) and not self.c.name[i].startswith(('ha', 'th', 'fi', 'pa')): self.c.mat[i] = 'pxblue'
        i = self.prim['sl' + s]; self.c.rule[i] = [(lambda t, p, q: t > 1.0005, 'inside')]

    def legs(self):
        super().legs()
        for s in 'LR': i = self.prim['st' + s]; self.c.rule[i] = self.c.rule[i][:1]

    def prints(self): return (1, FRONT9), (-1, back(ac.KITS[self.char]))
    def leg_prints(self): return ('R', 1, legno(ac.KITS[self.char])), ('L', -1, LEG_L)


ac.KITS[NAME] = '99'; ac.BODY[NAME] = NineBody


# ---- the hair: tufts root -> tip in head units (x to the viewer's right, y up from the eyes, z forward), read off the picture at 88 px a unit
def _q3(x, y): return (x - 125) / 88., (211 - y) / 88.
def _skull(x, y): return .80 * math.sqrt(max(0., 1 - (x / .80) ** 2 - ((y - .05) / 1.02) ** 2))
def _t(rx, ry, tx, ty, w, pink=1., back=.62, bend=0., order=0):
    (a, b), (c, d) = _q3(rx, ry), _q3(tx, ty); z = _skull(a, b); return (a, b, z), (c, d, z - back), w / 88., pink, bend, order


TUFTS = [_t(118, 140, 102, 40, 16, 1, .75, 0, 0), _t(112, 140, 120, 18, 26, 1, .80, -.10, 1), _t(150, 135, 169, 20, 22, 1, .80, .06, 1), _t(158, 135, 181, 30, 26, 1, .80, .08, 0),
         _t(90, 142, 70, 56, 20, 1, .70, -.05, 0), _t(104, 138, 76, 35, 42, 1, .72, -.12, 3), _t(168, 138, 204, 52, 20, 1, .70, .06, 0), _t(166, 142, 226, 57, 44, 1, .72, .14, 3),
         _t(84, 146, 38, 80, 18, 1, .60, -.05, 0), _t(92, 142, 40, 63, 40, 1, .66, -.12, 2), _t(172, 146, 223, 94, 18, 1, .60, .05, 0), _t(172, 146, 247, 98, 36, 1, .64, .12, 2),
         _t(78, 152, 36, 104, 20, 1, .55, -.08, 1), _t(76, 158, 8, 118, 28, .9, .55, -.12, 2), _t(176, 154, 238, 124, 20, .9, .55, .08, 1), _t(177, 158, 250, 138, 32, .8, .55, .12, 2),
         _t(72, 170, 12, 148, 22, .25, .50, -.08, 1), _t(66, 184, 18, 170, 18, 0, .45, -.05, 0), _t(63, 196, 26, 194, 15, 0, .45, 0, 0), _t(182, 174, 243, 168, 23, .15, .50, .08, 1), _t(186, 188, 236, 192, 19, 0, .45, .05, 0), _t(188, 202, 222, 212, 15, 0, .45, 0, 0),
         _t(128, 152, 154, 3, 52, 1, .80, .10, 5)]
TUFTS = [(a, (b[0], b[1], b[2] - (.50 if abs(b[0]) > .75 else .15)), *o) for a, b, *o in TUFTS]
# behind: long flames that start low on the skull and climb it, row over row; the last ones hang into the neck
_j = np.random.default_rng(3)
def _row(xs, ry, rz, rk, ty, dy, tz, tk, w, pk, od):
    """one row of flames, no two alike"""
    return [((x * rk, ry + .04 * _j.normal(), rz + .10 * abs(x)), (x * tk + .07 * _j.normal(), ty - dy * abs(x) + .13 * _j.normal(), tz + .22 * abs(x)), w * _j.uniform(.78, 1.22), pk, .10 * x + .05 * _j.normal(), od) for x in xs]


TUFTS += _row((-.74, -.40, -.05, .30, .68), .50, -.74, .60, 2.02, .72, -1.04, 1.62, .50, 1., 0) + _row((-.82, -.50, -.16, .18, .55, .84), .20, -.80, .68, 1.52, .62, -1.34, 1.52, .46, .95, 2) + _row((-.84, -.46, -.02, .40, .80), -.06, -.76, .78, .98, .46, -1.46, 1.20, .42, .55, 4) + _row((-.74, -.30, .14, .58), -.20, -.70, .82, .66, .22, -1.06, 1.12, .34, .10, 6) \
    + [((x * .92, .16, -.72 + .12 * abs(x)), (x * .86 + .05 * _j.normal(), -.62 - .14 * _j.random() + .10 * abs(x), -.92 + .2 * abs(x)), .30 * _j.uniform(.8, 1.2), 0., .08 * _j.normal(), -4) for x in (-.56, -.36, -.14, .08, .30, .52)] \
    + [((sg * .72, y, z), (sg * a, b, c), w, pk, sg * .06, 1) for sg in (-1, 1) for y, z, a, b, c, w, pk in ((.64, -.05, .98, 1.26, -1.06, .42, 1.), (.42, -.12, 1.02, .84, -1.30, .38, .8), (.22, -.22, .98, .44, -1.34, .34, .3), (.06, -.30, .84, .04, -1.14, .28, 0))]
STRANDS9 = [([_q3(x, y) + (z,) for x, y, z in q], w) for q, w in (([(97, 136, .70), (90, 158, .80), (84, 185, .84), (81, 215, .84), (80, 245, .82), (82, 276, .78), (86, 300, .72)], (8, 17, 12.5, 9, 8.5, 7, 0)), ([(160, 142, .68), (169, 162, .78), (175, 190, .82), (178, 218, .82), (178, 248, .80), (175, 278, .76), (170, 303, .70)], (9, 19, 14, 11, 10, 8, 0)))]


# the front, flame by flame from the picture: outline from the root over the tip and back, how pink; drawn in this order
FLAMES = [([(98, 128), (97, 80), (98, 58), (102, 42), (105, 60), (106, 90), (108, 128)], 1.), ([(116, 142), (109, 112), (105, 82), (104, 58), (109, 42), (119, 23), (117, 38), (119, 50), (126, 70), (126, 142)], 1.), ([(118, 142), (115, 90), (117, 60), (121, 43), (127, 31), (135, 19), (132, 34), (140, 60), (138, 142)], 1.),
          ([(140, 150), (158, 90), (166, 56), (169, 20), (172, 38), (177, 60), (176, 90), (162, 135)], 1.), ([(145, 148), (164, 116), (174, 80), (177, 54), (180, 30), (183, 50), (186, 72), (182, 100), (168, 135)], 1.), ([(166, 138), (180, 100), (188, 73), (197, 66), (205, 51), (202, 64), (200, 82), (190, 120)], 1.),
          ([(92, 134), (76, 112), (70, 86), (70, 54), (75, 74), (84, 95), (96, 128)], 1.), ([(84, 142), (62, 138), (46, 124), (39, 112), (36, 102), (44, 112), (54, 118), (70, 126), (88, 138)], 1.), ([(172, 146), (198, 124), (211, 108), (224, 92), (220, 106), (214, 126), (190, 146)], 1.), ([(180, 156), (205, 148), (225, 137), (240, 121), (233, 135), (222, 148), (196, 162)], .9), ([(80, 156), (56, 152), (40, 140), (27, 121), (40, 133), (56, 141), (80, 148)], .9),
          ([(62, 206), (50, 211), (43, 208), (40, 203), (33, 193), (44, 197), (54, 194), (64, 192)], 0), ([(68, 192), (52, 193), (42, 189), (36, 182), (27, 171), (40, 178), (54, 177), (70, 176)], 0), ([(74, 178), (55, 177), (42, 169), (33, 160), (19, 150), (36, 156), (54, 157), (74, 156)], .15), ([(80, 158), (58, 161), (42, 156), (31, 146), (22, 134), (13, 121), (26, 128), (39, 136), (58, 141), (82, 145)], .9),
          ([(188, 206), (200, 214), (208, 215), (216, 213), (208, 221), (199, 226), (188, 220)], 0), ([(185, 192), (202, 198), (216, 198), (231, 196), (221, 206), (209, 214), (197, 217), (187, 208)], 0), ([(181, 174), (200, 175), (218, 174), (238, 171), (227, 181), (216, 188), (201, 195), (185, 194)], .12), ([(178, 154), (200, 150), (215, 144), (229, 142), (245, 139), (236, 152), (226, 163), (213, 171), (196, 176), (180, 176)], .85),
          ([(166, 144), (186, 133), (203, 119), (214, 108), (229, 103), (248, 97), (241, 110), (234, 122), (223, 136), (204, 146), (180, 154)], 1.), ([(150, 146), (167, 122), (180, 102), (188, 78), (199, 70), (213, 65), (227, 57), (222, 73), (218, 89), (211, 104), (199, 120), (184, 133), (166, 145)], 1.),
          ([(86, 146), (64, 126), (50, 108), (45, 92), (43, 77), (39, 62), (50, 69), (60, 74), (69, 80), (72, 97), (78, 113), (87, 126), (98, 138)], 1.), ([(98, 140), (86, 120), (78, 99), (75, 78), (75, 60), (78, 48), (77, 34), (85, 46), (93, 54), (100, 63), (106, 82), (109, 102), (112, 122), (118, 146)], 1.),
          ([(122, 154), (115, 126), (112, 100), (114, 80), (119, 62), (127, 46), (138, 32), (147, 20), (154, 2), (158, 16), (164, 30), (169, 44), (171, 57), (167, 72), (161, 92), (154, 113), (145, 133), (131, 154)], 1.)]
WISPS = [((117, 50), (119, 34), (124, 15)), ((126, 44), (130, 32), (138, 16)), ((169, 44), (168, 30), (169, 15)), ((178, 56), (178, 42), (179, 25)), ((219, 74), (221, 60), (219, 45)), ((71, 78), (68, 64), (70, 48)), ((46, 98), (41, 88), (37, 77)), ((198, 68), (203, 58), (208, 48)), ((228, 136), (233, 128), (240, 118)), ((222, 104), (224, 96), (225, 88)), ((36, 112), (34, 104), (36, 95)), ((230, 166), (236, 159), (243, 154)), ((38, 170), (30, 162), (24, 158))]


def _deep(q):
    """front view -> 3D: the mane is a bowl that leans back from the hairline"""
    q = np.asarray(q, float); return np.c_[q, .74 - .62 * np.maximum(0, np.hypot(q[:, 0], q[:, 1] - .45) - .25) - .28 * np.abs(q[:, 0])]


def _flame(P_, n=22):
    q = np.array([_q3(*p) for p in P_]); c = (q[0] + q[-1]) / 2; i = int(np.argmax(np.hypot(*(q - c).T))); rs = lambda e: (lambda d: np.stack([np.interp(np.linspace(0, 1, n), d / d[-1], e[:, j]) for j in (0, 1)], 1))(np.r_[0, np.cumsum(np.hypot(*np.diff(e, axis=0).T))]); return _deep(rs(spl(q[:i + 1], n=6))), _deep(rs(spl(q[i:][::-1], n=6)))


FLAMES = [(*_flame(q), pk) for q, pk in FLAMES]; WISPS = [_deep(spl(np.array([_q3(*p) for p in q]), n=5)) for q in WISPS]; NF = 23


def _mane(hi, roi, D, L):
    x0, y0, x1, y1 = roi; H_ = hi['H']; s = hi['s']; pal = D.pal; lit = lambda c: rgb(c) * pal.mul + pal.add; ink = D.ink; hk = rgb('#2a1712'); R = H_.R
    blond, cream, shade, pink, rose, white = lit('#efca8e'), lit('#fbe2bb'), lit('#b98d50'), lit('#ff94ba'), lit('#c4607f'), rgb('#ffffff') * np.minimum(pal.litmul, 1.05) + pal.add
    lo = min(D.wo, max(1., s * .10)) * .58; lf = lo * .62; ld = np.array([D.lc[0], -D.lc[1]]); ld = ld / (np.hypot(*ld) + 1e-6); lag = R.T @ (hi['view'] @ np.asarray(D.fx.get('hair', np.zeros(3)), float)); new = lambda: Cel(x1 - x0, y1 - y0, x0, y0, ss=2 if s > 10 else 3); U = np.linspace(0, 1, 22)

    def shape(M, w):
        q = H_.P3(M); d = np.gradient(q, axis=0); n = np.c_[-d[:, 1], d[:, 0]] / (np.hypot(*d.T)[:, None] + 1e-6); n = n * (1 if n[len(n) // 2] @ ld > 0 else -1); hw = (w * .5 * s)[:, None]; return q, q + n * hw, q - n * hw                                                       # a = the lit edge

    T = []; front = R[2, 2] > .52
    for r_, t_, w, pk, bend, od in ([] if R[2, 2] > .90 else TUFTS[NF:] if front else TUFTS):
        r_, t_ = np.array(r_), np.array(t_); v = t_ - r_; ln = np.linalg.norm(v); side = np.array([v[1], -v[0], 0]) / (np.hypot(v[0], v[1]) + 1e-6); c_ = (r_ + t_) / 2 + side * bend * ln + np.array([0, 0, .12 * ln]); u = U[:, None]; M = (1 - u) ** 2 * r_ + 2 * u * (1 - u) * c_ + u * u * t_ + lag * u ** 2 * .55
        pr = np.hypot(*(H_.P3(t_) - H_.P3(r_))) / (s * ln); W_ = w * np.interp(U, [0, .10, .25, .42, .58, .72, .84, .94, 1], [.40, .60, .90, 1.08, 1.02, .72, .40, .14, 0.]) * min(1., .62 * pr * ln / w); q, a, b = shape(M, W_); nr = unit(r_ - np.array([0, .10, 0.])); T.append(dict(q=q, a=a, b=b, P=np.vstack([a, b[::-1]]), pk=pk, fac=float((R @ nr)[2]), z=float((R @ (M[8]))[2]) + od * .10, w=w, W=W_, pr=pr))

    def paint(c, t, far=False):
        q, a, b, P_, pk = t['q'], t['a'], t['b'], t['P'], t['pk']; c.line(np.vstack([a, b[::-1]]), lo * 2, ink, taper=(.02, .02), press=.1, seed=int(t['w'] * 90)); c.fill(P_, blond); tipc = blond * (1 - min(1, pk * 1.2)) + pink * min(1, pk * 1.2)
        if far: c.fill(P_, shade * .7 + blond * .3 if pk < .5 else rose * .6 + pink * .4); return
        c.grad([P_], q[0], q[-1], [(0, shade, 1), (.10, shade, 1), (.24, blond, 1), (.42, cream, 1), (.55, blond * .55 + tipc * .45, 1), (.70, tipc, 1), (1, tipc if pk > .3 else blond, 1)])
        if s < 9: return
        c.clip(P_); i = 7; d_ = b; c.fill(np.vstack([d_[i:], (d_ * .52 + q * .48)[i:-3][::-1]]), (rose if pk > .5 else shade), .62)                                                                # the flank turned from the light
        if pk > .2:
            for e in (a, b): c.line(e[8:], max(1.2, s * .075) , white, taper=(.55, .02), press=.1)
        c.unclip()
        if s > 13:
            for k_, i0, i1 in ((.36, 1, 9),) if t['w'] < .4 else ((.42, 1, 10), (-.30, 1, 8)): e = q + (a - q) * k_; c.line(e[i0:i1], lf * 1.05, hk, taper=(.1, .7), tmin=.06)
            e = q + (b - q) * .10; c.line(e[13:20], lf, hk, taper=(.6, .15), tmin=.06)
            for k_, i0 in ((.62, 7), (.15, 8), (-.05, 7)): e = q + (a - q) * k_; c.line(e[i0:i0 + 3 + int(t['w'] * 5)], lf * 1.5, '#fff8e2', taper=(.4, .5), alpha=.85)
            if t['w'] > .3 and t['pr'] > .6: e = b if t['w'] * 100 % 2 < 1 else a; v = q[-1] - q[-5]; c.line(np.array([e[15], e[16] + v * .35, e[17] + v * .8]), lf * 1.6, ink, taper=(.05, .7), tmin=.05)                  # a loose hair beside the tip

    near = sorted([t for t in T if t['fac'] > .04 and t['pr'] > .42], key=lambda t: t['z']); far = sorted([t for t in T if t['fac'] <= .04], key=lambda t: t['z'])
    if front:
        near = []
        for a, b, pk in FLAMES:
            G_ = lag * (np.linspace(0, 1, len(a)) ** 2)[:, None] * .55; a, b = H_.P3(a + G_), H_.P3(b + G_); a, b = (a, b) if (a[9] - b[9]) @ ld > 0 else (b, a); near.append(dict(q=(a + b) / 2, a=a, b=b, P=np.vstack([a, b[::-1]]), pk=pk, w=float(np.hypot(*(a[9] - b[9])) / s), pr=0.))
    S_ = []
    for pts, w in STRANDS9:
        V = np.array(pts); k = np.linspace(0, 1, len(V)); u = np.linspace(0, 1, 34); M = np.stack([np.polyval(np.polyfit(k, V[:, i], 4), u) for i in range(3)], 1) + lag * (u ** 1.5)[:, None] * .9; q, a, b = shape(M, np.interp(u, k, w) / 88. ); S_.append(dict(q=q, a=a, b=b, P=np.vstack([a, b[::-1]]), vis=float((R @ np.array([0, 0, 1.]))[2]) > -.15, z=float((R @ M[16])[2])))
    g = new(); [paint(g, t, float((R @ np.array([0, 0, 1.]))[2]) > .55 and t['z'] < -.35) for t in far]

    def strand(c, t):
        q, P_ = t['q'], t['P']; kit.outline(c, P_, lo * .85, ink, seed=3); c.fill(P_, blond); c.grad([P_], q[0], q[-1], [(0, cream, 1), (.18, blond, 1), (.32, blond * .5 + pink * .5, 1), (.44, pink, 1), (1, pink, 1)])
        if s > 9: c.clip(P_); c.line(t['a'][6:], max(1., s * .050), white, taper=(.4, .05), press=.1); c.line(t['b'][4:], max(1., s * .040), rose, taper=(.5, .05), press=.1, alpha=.7); c.unclip()
    [strand(g, t) for t in S_ if not t['vis']]; B = g.rgba()
    if s > 9 and any(t['vis'] for t in S_):                                                      # the strands' shadow on the face
        m = new(); off = np.array([-ld[0] * .07, .03]) * s; [m.fill(t['P'] + off, '#ffffff') for t in S_ if t['vis']]; a = m.rgba()[..., 3:]; sk = pal(D.B.sp['skin']); L = np.concatenate([L[..., :3] * (1 - a * (1 - np.clip(sk[2] / np.maximum(sk[1], .05), 0, 1))), L[..., 3:]], -1)
    c = new(); [paint(c, t) for t in near]; [c.line(H_.P3(w_), lf * 1.7, ink, taper=(.05, .75), tmin=.05) for w_ in (WISPS if front and s > 13 else ())]; [strand(c, t) for t in sorted(S_, key=lambda t: t['z']) if t['vis']]; F_ = c.rgba(); out = L + B * (1 - L[..., 3:]); return F_ + out * (1 - F_[..., 3:])


_draw9 = fh.draw
fh.draw = lambda char, hi, roi, D: (lambda L: _mane(hi, roi, D, L) if char == NAME and hi['s'] >= 5 else L)(_draw9(char, hi, roi, D))

_marks9 = fh.face_marks
def _liner(cel, H_, char, s, li, lf, ink, skin, hi, pal, expr, sd):
    _marks9(cel, H_, char, s, li, lf, ink, skin, hi, pal, expr, sd)
    if char != NAME or s < 14 or any(expr.get(k) for k in ('shut', 'wide', 'dead')): return
    for e in (-1, 1):                                                                          # heavy dark liner, drawn out into a wing
        if H_.facing(.325 * e, 0.) < .12: continue
        cel.line(H_.P(spl(np.array([(e * .60, .045), (e * .52, .004), (e * .42, -.044), (e * .30, -.058), (e * .20, -.036), (e * .135, -.040)]), n=5), .008), max(1., s * .034), ink, taper=(.35, .35)); cel.line(H_.P(spl(np.array([(e * .15, -.004), (e * .24, .038), (e * .36, .058), (e * .48, .040), (e * .62, .060)]), n=5), .008), max(1., s * .036), ink, taper=(.3, .4))


fh.face_marks = _liner
SEED[NAME] = 9; SPECS[NAME] = {}
def nine(**sp): return rn.Fig(NAME, spec=sp or None, seed=9)


mt_.ALL[NAME] = nine; mt_.OWN[NAME] = COOL
HIP = P(POSES['contra'], pel=(-3, 0, 0), wst=(-1, 0, 0), cst=(-6, 0, 0), nck=(-1, 0, 0), hed=(-1, 0, 0), hL=(.20, .10, -.60), eL=(1, -.55, -.1), gL='fist', hR=(.13, .12, -.95), fL=(.14, .03, .043), fR=(.13, -.03, .043)); mt_.OWN[NAME] = HIP
def _job(a): n, k, kw = a; cv2.setNumThreads(1); return rn.shot(mt_.ALL[n](), *k, **kw)


def _pool(J):
    from multiprocessing import Pool
    from duel import nine as me
    with Pool(4) as p: return p.map(me._job, J)


def faces():
    R = _pool([(NAME, ('stand', h, 1.70, 3., 3300), dict(w=560, hh=900, expr=dict(mood=m))) for h, m in ((PI, 'calm'), (PI * .85, 'firm'), (PI * 1.2, 'calm'), (PI * .5, 'calm'), (0., 'calm'), (PI * .25, 'calm'))]); comp.save('qa/duel/nine_faces.jpg', cv2.resize(comp.to8(np.vstack([np.hstack(R[:3]), np.hstack(R[3:])]), 0), None, fx=.75, fy=.75, interpolation=cv2.INTER_AREA), 92)


def body(): comp.save('qa/duel/nine_body.jpg', cv2.resize(comp.to8(np.hstack(_pool([(NAME, (HIP if i == 1 else 'stand', h), dict(w=480)) for i, h in enumerate((PI, PI * .86, PI * .5, 0.))])), 0), None, fx=.8, fy=.8, interpolation=cv2.INTER_AREA), 92)


def sheet(): rn.sheet(nine(), 'out/number99_sheet.png', HIP, ('calm', 'firm'), ('#e8a0c0', '#8fb8dc'), (4300, .10))


def team(dst='out/team_11_9_23_50.png'):
    cam = Camera3D((-12, -6.8, .78), (-12, 0, 1.06), 2650); s = Arena(cam, 30, .6, 4.2)
    for n, x, h in (('m50', -13.75, .14), ('ace', -12.55, .05), (NAME, -11.45, -.05), ('m23', -10.30, -.14)): s.player(n, mt_.OWN[n], x, 0, 0, PI + h, 'calm')
    s.ball(np.array([-12.02, -.8, .115]), .5); im = s.render(); comp.save(dst, comp.to8(comp.finish(np.asarray(im, np.float32), 0, bloom=.18, vig=.10, grain=.010, soft=.06), 0))


if __name__ == '__main__':
    from duel import nine as me
    getattr(me, sys.argv[1])(*sys.argv[2:])
