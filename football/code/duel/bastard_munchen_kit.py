"""The Bastard Munchen kit: red front panel, black raglan sleeves, cream piping, winged-shield badge, sword, number.

Put this file in the engine's duel/ folder, then:

    from duel import bastard_munchen_kit as bm
    bm.wear('haaland', '9', shirt_name='Noa')        # any character that is already in the engine, any number of one or two digits, and the name for the back
    fig = bm.rn.Fig('haaland')     # draw the character as usual

Use it instead of duel.ace, not together with it: duel.ace already holds this same kit.
Easy changes: the colours in COLOURS, the words in FRONT (the _text lines), the badge in _shield, the sword in _sword."""
import os, math, functools
os.environ.setdefault('NUMBA_NUM_THREADS', '1'); os.environ.setdefault('OMP_NUM_THREADS', '1')
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
from duel import ronaldo as rn, players                                                         # players: registers the ready-made characters
from jj import figure
from jj.fig_body import MATS, SPEC, wrap, unit
from jj.ink import spl
PI = math.pi; KITS = {}; NAMES = {}; MUSCLE = set()                                                           # who wears the kit, with which number; whose arms are drawn with muscles
FONT = '/usr/share/fonts/opentype/inter/InterDisplay-Black.otf'                       # any heavy sans-serif font file works

# ---- colours: light, base, shadow, deepest
COLOURS = dict(
    aceblk=('#4b4a56', '#26252d', '#141319', '#0a090d'),     # shirt sleeves, collar panel, socks
    aceshort=('#454552', '#1f1f27', '#111117', '#08080b'),   # shorts
    acered=('#d9584b', '#b23a34', '#721f26', '#420f17'),     # red front and back panel, boots
    acecream=('#fff8dc', '#eadcb2', '#b39c70', '#6b5836'),   # piping, badge, sword, lettering, shirt number
    acetan=('#f6deac', '#d8b980', '#97774a', '#58422a'),     # badge and number on the shorts, stripe down the side
)
MATS.update(COLOURS); figure.DARK = type(figure.DARK)(list(figure.DARK) + ['aceblk', 'aceshort'])
CLOTHES = dict(cloth='aceblk', shorts='aceshort', trim='acecream', sock='aceblk', boot='acered', snug=.94, stripe=None)


# ---- the kit: everything is laid out in shirt coordinates, x to the wearer's right, z up from the chest, bending with the spine
class AceBody(rn.KitBody):
    def frame(self):
        sk = self.sk; ax = sk.chest - sk.pel; return sk, ax, float(np.linalg.norm(ax))

    def loc(self, q):
        sk, ax, L = self.frame(); u = ((q - sk.pel) @ ax) / L ** 2; w = np.clip(u, 0, 1)[..., None]; rt = sk.Rp[:, 0] * (1 - w) + sk.Rc[:, 0] * w; fw = sk.Rp[:, 1] * (1 - w) + sk.Rc[:, 1] * w; d = q - sk.pel - ax * w
        return (d * rt).sum(-1), np.where(u > 1, (q - sk.chest) @ sk.Rc[:, 2], np.where(u < 0, -L + (q - sk.pel) @ sk.Rp[:, 2], (u - 1) * L)), (d * fw).sum(-1)

    def at(self, x, z, side=1):
        """shirt coordinates -> a point on the cloth, front (1) or back (-1)"""
        sk, ax, L = self.frame(); m = self.m; w = np.clip(1 + z / L, 0, 1)[:, None]; rt = sk.Rp[:, 0] * (1 - w) + sk.Rc[:, 0] * w; fw = sk.Rp[:, 1] * (1 - w) + sk.Rc[:, 1] * w; o = sk.pel * (1 - w) + sk.chest * w + sk.Rc[:, 2] * np.maximum(z, 0)[:, None] + sk.Rp[:, 2] * np.minimum(z + L, 0)[:, None]
        b = np.interp(z / self.k, [-.45, -.2, 0, .1, .2], [.142, .124, .128, .122, .088] if side > 0 else [.146, .112, .118, .120, .100]) * m; a = .168 * m; return o + rt * x[:, None] + fw * side * (b * np.sqrt(np.maximum(1 - (np.abs(x) / a) ** 2.4, 0)))[:, None]

    def torso(self):
        super().torso(); k = self.k; hw = .168 * self.m * self.b['chest']; X0, X1, Z0, Z1, W_ = .26, 1.27, .232 * k - (.030 if self.char in MUSCLE else 0), .078 * k, .0062 * k
        def cut(q):
            x, z, y = self.loc(q); a = np.abs(x) / hw; zr = np.maximum(Z0 - (a - X0) / (X1 - X0) * (Z0 - Z1), Z1); s_ = 1.35                                       # raglan seams, armpit to neck
            side = np.interp(z / k, [-.42, -.34, -.24, -.17, -.12], [.66, .69, .79, .92, 1.12]) * hw + np.where(z > -.115 * k, 9., 0)                                          # the curved side panels
            v = np.where(y > 0, Z0 - (.034 * k) * (1 - np.minimum(a / X0, 1)), 9.); return np.abs(x), z, zr, side, v, s_
        def red(t, p, q): x, z, zr, sd, v, _ = cut(q); return (z < zr) & (z < v) & (x < (np.minimum(sd, 1.25 * hw) if self.char in MUSCLE else sd)) & (z > -.375 * k)
        def pipe(t, p, q):
            x, z, zr, sd, v, s_ = cut(q); on = (z > -.375 * k); return on & (((np.abs(z - zr) < W_ * s_) & (x < (X1 + .06) * hw) & (z < np.where(v > 1, 9., Z0 + W_))) | ((np.abs(z - v) < W_ * 1.2) & (x < X0 * hw * 1.05)) | ((np.abs(x - sd) < W_ * 1.05) & (z < zr)) | ((z > v + .024 * k) & (x < X0 * hw * 1.2)))
        for i in range(len(self.c.name)):
            if self.c.lab[i] == 'torso' and self.c.mat[i] == self.sp['cloth']: self.c.rule[i] = [(red, 'acered'), (pipe, 'acecream')] + list(self.c.rule[i] or [])
        self.deco = [d for d in self.deco if not (d['kind'] in ('shard', 'cutsh', 'poly') and self.c.lab[d['prim']] == 'torso')]

    def __init__(self, *a, **k):
        super().__init__(*a, **k); out = []
        for d in self.deco:                                                                    # no crease may run through a print
            if d['kind'] == 'line' and self.c.lab[d['prim']] == 'torso':
                x, z, y = self.loc(self.c.point(d['prim'], np.linspace(d['t'][0], d['t'][-1], 9), np.linspace(d['p'][0], d['p'][-1], 9))); x, z = np.abs(x) / self.k, z / self.k
                if ((y > 0) & (x < .125) & (z > -.10) & (z < .15)).any() or ((y < 0) & (x < .115) & (z > -.08) & (z < .16)).any(): continue
            out.append(d)
        self.deco = out

    def collar(self): super().collar(); self.c.mat[self.prim['col']] = 'acecream'

    def prints(self): return (1, FRONT), (-1, _back(NAMES.get(self.char, ''), KITS[self.char], self.char in MUSCLE))                          # front and back of the shirt
    def leg_prints(self): return ('R', 1, CREST2), ('L', -1, _n(KITS[self.char])[1])

    def arm(self, s):
        n0 = len(self.deco); lb = self.b['limb']; big = self.char in MUSCLE; self.b['limb'] = lb * (1. if big else .92); super().arm(s); self.b['limb'] = lb; self.deco[n0:] = [d for d in self.deco[n0:] if big or d.get('mat') != 'skinln']                     # no drawn muscles
        for i in range(len(self.c.name)):                                                      # the shoulder under the sleeve is cloth too
            if self.c.name[i] == 'delt' + s: self.c.mat[i] = self.sp['cloth']; self.c.lab[i] = 'sleeve' + s
            if self.c.name[i] == 'ua' + s: self.c.rule[i] = [(lambda t, p, q: t < .57, self.sp['cloth'])]
        i = self.prim['sl' + s]; self.c.rule[i] = [(lambda t, p, q: t > 1.0005, 'inside'), (lambda t, p, q: (t > .78) & (t < .87), 'acecream')]

    def legs(self):
        super().legs()
        for s in 'LR': i = self.prim['st' + s]; r = self.c.rule[i]; self.c.rule[i] = [r[0], (lambda t, p, q: np.abs(wrap(p - PI / 2)) < .17, 'acetan')]


# ---- the prints, traced from the owner's design; units of one shirt pixel, y down, centred on x = 548
def _text(t, x0, x1, y0, y1):
    f = ImageFont.truetype(FONT, 240); b = f.getbbox(t); im = Image.new('L', (b[2] - b[0] + 20, b[3] - b[1] + 20)); ImageDraw.Draw(im).text((10 - b[0], 10 - b[1]), t, 255, font=f); a = np.asarray(im); cs, _ = cv2.findContours((a > 127).astype(np.uint8), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
    return [np.c_[x0 + (c[:, 0] - 10) / (b[2] - b[0]) * (x1 - x0), y0 + (c[:, 1] - 10) / (b[3] - b[1]) * (y1 - y0)] for c in (cv2.approxPolyDP(c, 1.2, True)[:, 0].astype(float) for c in cs) if len(c) > 2]


def _both(h, cx): h = np.asarray(h, float); return np.vstack([h, (h * [-1, 1])[::-1]]) + [cx, 0]


def _sword(cx, y0, k=1.):
    """ring pommel, grip, curled guard, long tapering blade"""
    t = np.linspace(0, 2 * PI, 17)[:-1]; S = lambda a: np.asarray(a, float) * k + [cx, y0]
    g = np.vstack([spl(np.array([(0, 60), (14, 62), (30, 52), (44, 50), (54, 62), (52, 80), (46, 92)]), n=4), spl(np.array([(46, 92), (45, 76), (40, 66), (30, 68), (16, 78), (0, 80)]), n=4)])
    return [S(np.c_[11 * np.cos(t), 14 + 12 * np.sin(t)]), S(np.c_[5 * np.cos(t), 14 + 6 * np.sin(t)]), S([(-3, 0), (3, 0), (2, 5), (-2, 5)]), S(_both([(4, 25), (4, 61)], 0)), S(np.vstack([g, (g * [-1, 1])[::-1]])), S(_both([(6, 79), (11, 106), (8, 116), (7, 180), (1, 252)], 0))]


def _shield(cx, cy, k=1.):
    o = np.array([(0, -60), (7, -48), (20, -43), (37, -47), (35, -24), (37, 0), (29, 27), (14, 47), (0, 60)], float) * k; i = np.array([(0, -45), (15, -36), (29, -37), (28, -20), (29, -2), (22, 21), (11, 38), (0, 47)], float) * k; w = np.array([(6, -8), (11, 0), (15, -6), (18, 1), (24, -9), (21, 7), (14, 11), (6, 8)], float) * k
    return _both(o, 0) + [cx, cy], _both(i, 0) + [cx, cy], [w + [cx, cy], w * [-1, 1] + [cx, cy]] + [q for q in _sword(cx, cy - 42 * k, .33 * k)]


def _bars(cx, y1, k=1.): return [np.array(q, float) * k + [cx, y1] for q in ([(-38, 0), (-33, -8), (-20, -14), (-11, 0)], [(-14, -18), (-2, -25), (13, 0), (-4, 0)], [(3, -28), (15, -41), (39, 0), (19, 0)])]


_o, _i, _w = _shield(670, 330); FRONT = [(_bars(388, 350), 'aceblk'), ([_o], 'acecream'), ([_i], 'aceblk'), (_w, 'acecream'), (_sword(544, 340), 'acecream'), (_text('BAS', 387, 516, 501, 581), 'acecream'), (_text('ARD', 574, 708, 501, 581), 'acecream'), (_text('MUNCHEN', 472, 623, 598, 633), 'acecream')]
_o2, _i2, _w2 = _shield(0, 0, .95); CREST2 = [([_o2], 'acetan'), ([_i2], 'aceshort'), (_w2, 'acetan')]; _n = functools.lru_cache(None)(lambda no: ([(_text(no, *((470, 626) if no == '11' or len(no) == 1 else (418, 678)), 330, 560), 'acecream')], [(_text(no, *((-27, 25) if no == '11' or len(no) == 1 else (-40, 38)), -62, 26), 'acetan'), (_bars(0, 74, .95), 'acetan')]))      # number on the back, on the shorts
@functools.lru_cache(None)
def _back(name, no, wide):
    """the number, and over it the name; long names get narrower, then smaller"""
    art = _n(no)[0]
    if not name: return art
    half, most = 23. * len(name), 132. if wide else 158.; k = min(1., most / half / .74) if half > most else 1.; half = min(half, most); y = 301.; h = 31. * k
    return [(_text(name, 548 - half, 548 + half, y - h, y + h), 'acecream')] + [([q + [0, 34] for q in P_], c) for P_, c in art]


class _AceDraw(rn._KitDraw):
    def stroke(s, P, w, col=None, seed=0, taper=(.2, .2), split=True, press=.34):
        """unbroken outlines: on pale skin the house style's pen lifts look like dashes"""
        if not isinstance(s.B, AceBody): return super().stroke(P, w, col, seed, taper, split, press)
        P = np.asarray(P, float); L = np.hypot(*np.diff(P, axis=0).T).sum() if len(P) > 1 else 0
        if len(P) < 4 or L < 5: return
        if w > s.wo * .7:                                                                      # close the hairline gaps where two parts of a limb meet
            e = max(2.5, s.px * .0055); k = min(4, len(P) - 1); u, v = P[0] - P[k], P[-1] - P[-1 - k]; P = np.vstack([P[0] + u / (np.hypot(*u) + 1e-6) * e, P, P[-1] + v / (np.hypot(*v) + 1e-6) * e])
        t = [min(q, 5. / L) for q in taper]; s.cel.line(P, w, s.ink if col is None else col, taper=t, press=press * .7, seed=seed * 17, tremor=.22, tmin=.6)

    def tones(s, clip, nm, Sp, Hp, Dp): s._hd = Hp, Dp; return super().tones(clip, nm, Sp, Hp, Dp)

    def panels(s):
        """carry the shirt's panels right out to its edge, so the main colour does not peep round them"""
        for i, (raw, cl) in s.lpoly.items():
            if s.lname[i] not in ('torso', 'uarmL', 'uarmR') or not cl: continue
            m = s.lab == i; mats, cnt = np.unique(s.mat[m], return_counts=True); main = mats[np.argmax(cnt)]; r = max(5, int(s.g * 5) | 1)
            for q in mats:
                mm = m & (s.mat == q)
                if q == main or mm.sum() < 4: continue
                P_ = s.polys(((cv2.dilate(mm.astype(np.uint8), np.ones((r, r), np.uint8)) > 0) & (~m | mm)).astype(np.uint8), min_area=3.)
                if not P_: continue
                s.cel.ctx.save(); s.cel._path([c[0] for c in cl]); s.cel.ctx.set_fill_rule(0); s.cel.ctx.clip(); s.cel._path(P_); s.cel._src(s.pal(s.mn[q])[1], 1.); s.cel.ctx.set_fill_rule(1); s.cel.ctx.fill(); s.tones(P_, s.mn[q], s.Sp, *s._hd); s.cel.ctx.restore()
                P_ = s.polys(((cv2.dilate(mm.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0) & (mm | ~m) & s.hit & (s.lab != s.hl)).astype(np.uint8), min_area=3.) if s.mn[q] == s.B.sp['cloth'] else []      # and into the seam with sleeve and collar
                if P_: s.cel._path(P_); s.cel._src(s.pal(s.mn[q])[1], 1.); s.cel.ctx.set_fill_rule(1); s.cel.ctx.fill(); s.tones(P_, s.mn[q], s.Sp, *s._hd)

    def ink_in(s, polys, mat, col):
        c = s.cel; c.ctx.save(); c._path(s.matpoly.get(mat) or polys); c.ctx.set_fill_rule(0); c.ctx.clip(); _l, base, shd, _d = s.pal(col); c.fill(polys, base, evenodd=True); c.ctx.save(); c._path(polys); c.ctx.set_fill_rule(1); c.ctx.clip(); c.fill(s.Sp, shd, evenodd=True); c.ctx.restore(); c.ctx.restore()

    def decals(s):
        if not isinstance(s.B, AceBody): return super().decals()
        if not s.ink_only: s.panels()
        super(rn._KitDraw, s).decals(); B, sk = s.B, s.B.sk; U = .00060 * B.k
        if s.ink_only or s.px < 70: return
        den = lambda P_: figure.resample2(np.vstack([P_, P_[:1]]), 5.)
        for side, art in B.prints():
            if (sk.Rc[:, 1] @ unit(s.cam.eye - sk.chest)) * side < .14: continue
            for polys, col in art:
                o = []
                for q in polys: q = den(q); o.append(s.cam.project(B.at(-(q[:, 0] - 548) * U * side, (.098 - (q[:, 1] - 350) * .00060) * B.k, side))[0])
                s.ink_in(o, B.sp['cloth'], col)
        for leg, sg, art in B.leg_prints():
            hip, kn = sk.hip[leg], sk.kn[leg]; ta = unit(kn - hip); e1 = unit(sk.e1l[leg] - ta * (sk.e1l[leg] @ ta)); rt = unit(np.cross(e1, -ta)); lm = B.m * B.b['limb']; o = hip + ta * np.linalg.norm(kn - hip) * .50; r = .104 * lm
            rt = rt if rt @ sk.Rp[:, 0] > 0 else -rt; n = unit(e1 + rt * sg * .30)
            if n @ unit(s.cam.eye - o) < .2 or not s.vis((o + n * r)[None], B.prim['st' + leg], .06)[1][0]: continue
            for polys, col in art:
                P_ = []
                for q in polys: q = den(q); x = -q[:, 0] * U + sg * .030 * B.k; P_.append(s.cam.project(o + rt * x[:, None] - ta * (-q[:, 1] * U)[:, None] + e1 * (np.sqrt(np.maximum(r * r - x * x, 0)))[:, None])[0])
                s.ink_in(P_, B.sp['shorts'], col)


# ---- putting it on
_BodyA = figure.Body; figure.Body = lambda char, *a, **k: (AceBody if char in KITS else _BodyA)(char, *a, **k); figure._Draw = _AceDraw


def wear(name, number='11', muscles=False, shirt_name=''):
    """dress a character of the engine in this kit; shirt_name is printed over the number"""
    KITS[name] = str(number); NAMES[name] = shirt_name.upper(); SPEC[name] = {**SPEC[name], **CLOTHES}
    if muscles: MUSCLE.add(name)
