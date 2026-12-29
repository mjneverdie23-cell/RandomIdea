"""An original striker in the duel's style: slim build, dark mop of hair, the owner's own red, black and cream kit with an 11.
  ace() -> Fig          python -m duel.ace test | faces | sheet | hero"""
import os, sys, math, functools
os.environ.setdefault('NUMBA_NUM_THREADS', '1'); os.environ.setdefault('OMP_NUM_THREADS', '1')
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
from duel.arena import *
from duel import roster
from jj import figure, comp, kit
from jj.fig_body import table, wrap, unit
from jj.paint import rgb
from jj.ink import Cel, spl
PI = math.pi; NAME = 'ace'; KITS = {NAME: '11'}; BODY = {}; MUSCLE = set()                                  # who wears the kit, with which number; whose arms are drawn with muscles
FONT = '/usr/share/fonts/opentype/inter/InterDisplay-Black.otf'

# ---- colours, build, face
MATS.update(aceblk=('#4b4a56', '#26252d', '#141319', '#0a090d'), aceshort=('#454552', '#1f1f27', '#111117', '#08080b'), acered=('#d9584b', '#b23a34', '#721f26', '#420f17'), acecream=('#fff8dc', '#eadcb2', '#b39c70', '#6b5836'), acetan=('#f6deac', '#d8b980', '#97774a', '#58422a'), skina=('#fff0de', '#f8d5b6', '#cc967c', '#7e4d44'))
figure.DARK = type(figure.DARK)(list(figure.DARK) + ['aceblk', 'aceshort'])
_A = [(-1.0, .10), (-.96, .18), (-.86, .32), (-.72, .455), (-.56, .565), (-.36, .645), (-.12, .69), (.12, .71), (.35, .72), (.6, .69), (.8, .55), (.93, .34), (1.0, .05)]
add(NAME, dict(H=1.77, heads=7.0, mass=.88, sw=.091, limb=.86, chest=.95, waist=.90, neck=.90, hips=.94, foot=.96), dict(a=_A, nose=(.095, -.07, -.39, -.45, .14), ear=(.715, .10, -.32, -.10)),
    ('#b9c6ea', '#414b66', '#262a40', '#10111b'), '#39496b', lambda r: [], dict(skin='skina', cloth='aceblk', shorts='aceshort', trim='acecream', sock='aceblk', boot='acered', snug=.94),
    no='11', ink='acecream', cheek=0, brow=.62, browcol='#1d2030', line=([0, .5, .85, 1.05, 1.30, 1.6, 2.2, PI], [.62, .60, .54, .40, .20, .05, -.16, -.34]))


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
                if ((y > 0) & (x < .125) & (z > -.10) & (z < .15)).any() or ((y < 0) & (x < .115) & (z > -.06) & (z < .16)).any(): continue
            out.append(d)
        self.deco = out

    def collar(self): super().collar(); self.c.mat[self.prim['col']] = 'acecream'

    def prints(self): return (1, FRONT), (-1, _n(KITS[self.char])[0])                          # front and back of the shirt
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
            if side < 0: art = roster.back(B.char, art)                                        # the name over the number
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


_BodyA = figure.Body; figure.Body = lambda char, *a, **k: (BODY.get(char, AceBody) if char in KITS else _BodyA)(char, *a, **k); figure._Draw = _AceDraw


# ---- the hair: one full, round mop from the crown, cut into long pointed locks; the middle one falls between the eyes
Y0, TOP, AX, FR, BK = .14, 1.25, .845, .93, 1.06; TUCK, FLECK, RIM = .13, .86, True
STRANDS = (((-.01, TOP - .06, -.10), (-.03, TOP + .10, -.12), (-.11, TOP + .24, -.12)), ((.02, TOP - .06, -.10), (.07, TOP + .10, -.10), (.23, TOP + .19, -.10)))
PARTS = ((-.75, 1.19, .98, -.10), (-.25, 1.225, 1.12, -.25), (.45, 1.21, .96, .06), (.85, 1.17, .74, .08), (-1.5, 1.16, .86, 0), (1.55, 1.17, .80, 0), (2.4, 1.18, .80, .05), (-2.3, 1.17, .74, -.05), (3.0, 1.2, .9, 0))
SPIKES = (); TRACE = (); LINES = (); SPOTS = (); SMOOTH = FREE = False; FLICKS = 0; TURNED = (); FLARE = .09                                 # locks, strokes and glints traced from a front view (head units), soft shading
STYLE = {NAME: {}}                                                                              # name -> what differs from the above


def mop(t, y, k=1.):
    """a point of the hair's surface (head units): t round the head from the face, y up"""
    t, y = np.asarray(t, float), np.asarray(y, float); v = np.clip((y - Y0) / (TOP - Y0), 0, 1); c = (1 - v ** 2.15) ** .5 * (1 - TUCK * np.clip(Y0 + .15 - y, 0, 1)); sx, cz = np.sin(t), np.cos(t); r = (np.abs(sx) ** 2.15 + np.abs(cz) ** 2.15) ** (-1 / 2.15)
    return np.stack([AX * c * sx * r * k, y, np.where(cz >= 0, FR, BK) * c * cz * r * k], -1)


HEM = ([0, .55, .95, 1.25, 1.60, 2.1, PI], [.40, .40, .34, .24, .08, -.20, -.34])
hem = lambda t: np.interp(np.abs(np.arctan2(np.sin(t), np.cos(t))), *HEM)
# root angle, width, tip angle, tip height, bow: read off the reference, viewer's left to right
FRINGE = [(-1.18, .40, -1.30, .06, 0), (-.88, .42, -.80, -.10, .04), (-.62, .26, -.60, .09, .02), (-.38, .30, -.29, .10, .03), (-.02, .60, .01, -.13, 0), (.34, .30, .27, .11, -.03), (.60, .30, .53, .03, -.02), (.88, .40, .76, -.06, -.04), (1.18, .40, 1.28, .10, 0)]
_r = np.random.default_rng(8)
REST = [(sg * t, .44, sg * (t + d), float(np.interp(t, [1.4, 1.75, 2.2, PI], [-.16, -.26, -.50, -.64])) + e, 0) for sg in (-1, 1) for t, d, e in ((1.46, -.06, .0), (1.72, .08, .08), (1.98, -.04, -.02), (2.26, .08, .07), (2.54, -.05, -.04), (2.84, .06, .05))] + [(PI, .46, PI - .06, -.70, 0)]
UPPER = [(sg * t, .46, sg * (t + d), float(np.interp(t, [1.2, 1.7, 2.3, PI], [.26, .14, -.06, -.16])) + e, 0) for sg in (-1, 1) for t, d, e in ((1.36, .05, 0), (1.82, -.05, .05), (2.30, .06, -.03), (2.76, -.05, .05))]


def lock(H_, L, lag, n=15, lift=.03, root=.30):
    t0, w, t1, y1, bow = L; u = np.linspace(0, 1, n); y0 = float(hem(t0)) + root; y0 = max(y0, y1 + .35); tc = t0 + (t1 - t0) * u ** 1.3 + bow * np.sin(PI * u); hw = w * .5 * (1 - u ** 1.9) ** .9; y = y0 + (y1 - y0) * u; k = 1 + lift * np.sin(PI * np.minimum(u * .8, 1)) + (FLARE * u ** 3 if 1.25 < abs(t0) < 2.6 else 0)
    S = lambda e: H_.P3(mop(tc + e * hw, y - .02 * (1 - u) * 0, k) + lag * (u ** 2)[:, None] * .5); a, b = S(-1), S(1); m = S(0); mid = mop(t0, .2); nrm = np.array([math.sin(t0), 0, math.cos(t0)]); return dict(P=np.vstack([a, b[::-1]]), a=a, b=b, m=m, fac=float((H_.R @ nrm)[2]), L=y0 - y1, t=t0)


def lay(q, k=1.):
    """a point drawn on the front view -> the hair's surface"""
    q = np.asarray(q, float); T = np.linspace(-PI / 2, PI / 2, 181); V = np.array([mop(np.interp(x, mop(T, np.full(181, y))[:, 0], T), y, k) for x, y in q])
    if FREE: out = np.abs(q[:, 0]) > np.abs(V[:, 0]); V[out, 0] = q[out, 0]                           # a tip may leave the surface
    return V


def traced(H_, L, lag, o, n=9):
    a, b, dark = L; a, b = spl(np.array(a + [b[-1]], float), n=5), spl(np.array(b, float), n=5); m = max(len(a), len(b)); rs = lambda e: np.stack([np.interp(np.linspace(0, 1, m), np.linspace(0, 1, len(e)), e[:, i]) for i in (0, 1)], 1); a, b = rs(a), rs(b)
    u = np.linspace(0, 1, m)[:, None]; S = lambda e: lay(e, 1.03) + lag * u ** 2 * .5; A, B = S(a), S(b); M = (A + B) / 2; c = M[m // 2]; nz = unit(np.array([c[0], 0, c[2]])); A, B = H_.P3(A), H_.P3(B); return dict(P=np.vstack([A, B[::-1]]), a=A, b=B, m=(A + B) / 2, fac=float((H_.R @ nz)[2]), L=.6, t=math.atan2(nz[0], nz[2]), ord=o, dark=dark)


def spike(H_, L, lag, n=11):
    """a tuft that leaves the surface: angle round the head, height, length, width, lift (-1 hangs, 0 straight out, 1 up), sideways lean"""
    t, y, ln, w, up, lean = L; o = mop(t, y, .93); nz = np.array([math.sin(t), 0, math.cos(t)]); sd = np.array([math.cos(t), 0, -math.sin(t)]); out = nz * math.cos(up * PI / 2) + np.array([0, math.sin(up * PI / 2), 0]); d = unit(out + sd * lean); u = np.linspace(0, 1, n)[:, None]
    m3 = o + d * ln * u + (np.array([0, .30, 0]) * max(up, 0) + sd * lean * .7 - nz * .10) * ln * u ** 2 + lag * u ** 2 * .5; q = H_.P3(m3); ax = q[-1] - q[0]; nn = np.array([-ax[1], ax[0]]) / (np.hypot(*ax) + 1e-6); hw = w * .5 * H_.s * (1 - u) ** 1.05
    a, b = q + nn * hw, q - nn * hw; return dict(P=np.vstack([a, b[::-1]]), a=a, b=b, m=q, fac=float((H_.R @ unit(nz * (1.1 - abs(up) * .5) + np.array([0, .25 + .4 * max(up, 0), 0])))[2]), L=ln + .3, L0=ln, soft=True, t=t if abs(t) > 1.3 else math.copysign(1.31, t + 1e-6))


def _shell(H_, front, ny=26, nf=80):
    th = np.linspace(-PI, PI, nf); v = np.linspace(0, 1, ny)[:, None]; Y = TOP * (1 - v ** 1.5) + hem(th)[None] * v ** 1.5; P_ = H_.P3(mop(np.repeat(th[None], ny, 0), Y)); q = np.stack([P_[:-1, :-1], P_[:-1, 1:], P_[1:, 1:], P_[1:, :-1]], 2).reshape(-1, 4, 2)
    if front: d0, d1 = q[:, 2] - q[:, 0], q[:, 3] - q[:, 1]; q = q[d0[:, 0] * d1[:, 1] - d0[:, 1] * d1[:, 0] > 0]
    if not len(q): return []
    k = max(.6, min(3., 160. / max(H_.s, 8))); lo = q.reshape(-1, 2).min(0) - 4; hi = q.reshape(-1, 2).max(0) + 4; w, h = np.ceil((hi - lo) * k).astype(int) + 2; m = np.zeros((h, w), np.uint8)
    for c in np.round((q - lo) * k * 16).astype(np.int32): cv2.fillConvexPoly(m, c, 255, cv2.LINE_8, 4)
    return [c / k + lo for c in kit.contours(cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8)) / 255., min_len=12)]


def _mop(char, hi, roi, D, L):
    x0, y0, x1, y1 = roi; H_ = hi['H']; s = hi['s']; pal = D.pal; hc = [rgb(c) for c in fh.HAIR[char]]; hl, hb, hs, hk = hc[0] * pal.litmul + pal.add, hc[1] * pal.mul + pal.add, hc[2] * pal.shmul + pal.add * .6, hc[3]; ink = D.ink
    lw = min(D.wo, max(1., s * .10)); lo, lf = lw * .92, lw * .52; ld = np.array([D.lc[0], -D.lc[1]]); ld = ld / (np.hypot(*ld) + 1e-6); sun = -1 if D.lc[0] < 0 else 1; lag = hi['R'].T @ (hi['view'] @ np.asarray(D.fx.get('hair', np.zeros(3)), float)); new = lambda: Cel(x1 - x0, y1 - y0, x0, y0, ss=2 if s > 10 else 3)
    A = [lock(H_, q, lag) for q in REST + FRINGE] + [q for q in (spike(H_, q, lag) for q in (TURNED if FLICKS and H_.R[2, 2] < .45 else SPIKES)) if not (FLICKS and q['fac'] > .6) and ( np.hypot(*(q['m'][-1] - q['m'][0])) > q['L0'] * .74 * s or q['fac'] < -.04)] + [traced(H_, q, lag, i) for i, q in enumerate(TRACE) if i >= FLICKS or H_.R[2, 2] > .45]; top = [lock(H_, q, lag, lift=.05, root=.42) for q in UPPER]; back = [c for c in A if c['fac'] < -.04]; near = [c for c in A if c['fac'] >= -.04]; top = [c for c in top if c['fac'] > .02]; near.sort(key=lambda c: (2, c['ord']) if 'ord' in c else (abs(c['t']) < 1.3, c['fac'] if abs(c['t']) > 1.3 else c['L'])); full, face_on = _shell(H_, False), _shell(H_, True); Pn = [c['P'] for c in near]
    # behind the face: whole silhouette, far locks, two loose strands on the crown
    g = new()
    for k, Q in enumerate(STRANDS):
        u = np.linspace(0, 1, 14)[:, None]; V = np.array(Q) + np.outer([0, .3, .8], lag); q = H_.P3((1 - u) ** 2 * V[0] + 2 * u * (1 - u) * V[1] + u * u * V[2]); g.line(q, lo * 2.5, ink, taper=(.05, .5), seed=k); g.line(q, lo * .9, hb, taper=(.05, .6), seed=k)
    for c in back: kit.outline(g, c['P'], lo, ink, seed=int(c['t'] * 9))
    for P_ in full: g.line(P_, lo * 1.5, ink, closed=True, taper=(0, 0), seed=3)
    for P_ in full + [c['P'] for c in back]: g.fill(P_, hb * .6 + hs * .4 if FLICKS else hs)
    if hi['R'][2, 2] < .45:                                                                     # from behind and the side: the nape and jaw end in a line, down to the neck
        ax = np.array([.72, 1.0, .82]); v = (H_.R.T @ np.array([0, 0, 1.])) * ax; v = v / np.linalg.norm(v); e = np.cross(v, [0, 0, 1.] if abs(v[2]) < .8 else [1., 0, 0]); e = e / np.linalg.norm(e); t = np.linspace(0, 2 * PI, 121)[:-1]; Q = (np.outer(np.cos(t), e) + np.outer(np.sin(t), np.cross(v, e))) * ax + [0, -.03, .02]
        on = (Q[:, 1] < .1) & (Q[:, 1] > -.80) & (Q[:, 2] < .25); r_ = int(np.argmin(on)); q, on = np.roll(H_.P3(Q), -r_, 0), np.roll(on, -r_)
        for a_, b_ in fh._runs(on, 5): g.line(q[a_:b_], lo * .95, ink, taper=(.1, .25), seed=8)
    B = g.rgba()
    # the fringe's shadow on skin and eyes
    if s > 7 and Pn:
        m = new(); off = np.array([-ld[0] * .05, .085]) * s
        for P_ in Pn: m.fill(P_ + off, '#ffffff')
        a = m.rgba()[..., 3:]; sk = pal(D.B.sp['skin']); L = np.concatenate([L[..., :3] * (1 - a * (1 - np.clip(sk[2] / np.maximum(sk[1], .05), 0, 1))), L[..., 3:]], -1)
    # in front
    c = new()
    for q in near: kit.outline(c, q['P'], lo * .95, ink, seed=int(q['t'] * 7) + 40)
    for P_ in face_on: c.line(P_, lo * 1.25, ink, closed=True, taper=(0, 0), seed=5)
    for P_ in face_on + Pn: c.fill(P_, hb)
    if s > 7:
        c.ctx.save(); c._path(face_on + Pn); c.ctx.set_fill_rule(0); c.ctx.clip()
        d_ = lambda y: H_.P3(np.array([0, y, 0.])); al = np.vstack(face_on + Pn); mid = (hb + hs) / 2
        (ax_, ay_), (bx_, by_) = al.min(0) - 5, al.max(0) + 5; c.grad([np.array([(ax_, ay_), (bx_, ay_), (bx_, by_), (ax_, by_)])], d_(.62), d_(-.35), [(0, hb, 1), (.55, hb if SMOOTH else mid, 1), (1, mid if SMOOTH else hs, 1)])      # falls darker to the tips
        for P_ in face_on: c.clip(P_); c.fill([P_, P_ + np.array([ld[0], 0]) * .20 * s], hs, .28 if SMOOTH else .75, evenodd=True); c.unclip()                    # turned from the light
        for q in near:                                                                                                                # tips and one flank of every lock
            if SMOOTH:                                                                                                                # every lock deepens softly to its tip
                w_ = q.get('dark', .8); e_ = hs if w_ >= 0 else rgb('#ffffff'); w_ = min(1., abs(w_)); c.grad([q['P']], q['m'][0], q['m'][-1], [(0, hb, 0.), (.22, hb, 0.), (.85, hb * (1 - w_) + e_ * w_, 1), (1, hb * (1 - w_) + e_ * w_, 1)]); continue
            n = len(q['m']); i = int(n * .30); d, e = (q['a'], q['b']) if (q['a'][2] - q['b'][2]) @ ld < 0 else (q['b'], q['a']); c.fill(np.vstack([d[i:], (e * .45 + q['m'] * .55)[int(n * .62):][::-1], (q['m'] * .6 + d * .4)[i + 1:int(n * .62)][::-1]]), (hs + hb) / 2 if q.get('soft') else hs)
        c.ctx.restore()
        for q in sorted(top, key=lambda c_: c_['fac']):                                                                                     # upper layer on the sides and back
            i = len(q['m']) // 2; c.fill(np.vstack([q['a'][i:], q['b'][i:][::-1]]) + np.array([0, .06 * s]), hs, .8); c.grad([q['P']], d_(.62), d_(-.35), [(0, hb, 1), (.6, hb * .75 + hs * .25, 1), (1, mid, 1)])
    if s > 10:
        for q in near + top:
            if q['fac'] < .06: continue
            if q.get('soft') and q['fac'] > .75: continue
            i = int(len(q['m']) * (.34 if 'ord' in q else .18 if q['L'] > .75 else .40))
            for E_ in (q['a'], q['b']): c.line(E_[i:], lf * 1.15, hk, taper=(.7, .04), seed=int(q['t'] * 5), tmin=.06)
        def arc(t, a, b, w, col, bend=0., tp=(.4, .5), al=1.):
            u = np.linspace(0, 1, 10); y = a + (b - a) * u; th = t + bend * np.sin(PI * u * .5)
            if (H_.R @ np.array([math.sin(t) * .9, .35, math.cos(t) * .9]))[2] > .18: c.line(H_.P3(mop(th, y, 1.004)), w, col, taper=tp, tmin=.06, alpha=al)
        for t, a, b, bd in PARTS: arc(t, a, b, lf * 1.05, hk, bd, (.6, .5))
        for w_, col_, al_, T_ in [(lf * k, hk, 1., q) for k, q in LINES] + [(lf * 2.2, hl, .9, q) for q in SPOTS]:
            V = lay(spl(np.array(T_, float), n=5), 1.004); on = (V * [1, .5, 1]) @ H_.R[2] > .1
            for a_, b_ in fh._runs(on, 4): c.line(H_.P3(V[a_:b_]), w_, col_, taper=(.25, .5) if col_ is hk else (.4, .4), tmin=.06, alpha=al_)
        if s > 13 and not SMOOTH:
            for t in (-1.12, -.98, -.72, -.16, -.10, .16, .46, .60, .98, 1.12, 1.62, 1.95, 2.30, 2.42, 2.85, -3.05, -2.5, -2.1, -1.95, -1.6):                                                          # short bright flecks in a ring
                k = abs(math.sin(t * 37.)); arc(t, FLECK - .05 * k, FLECK - .05 * k - .13 - .16 * (1 - k), lf * (1.5 + .5 * k), hl, .02, (.35, .5), .95)
            for P_ in face_on if RIM else ():                                                                                        # a thin light along the crown
                q = P_ - [hi['x'], hi['y']]; on = (q @ (H_.P3(np.array([0, 1., 0])) - H_.P3(np.zeros(3))) / s ** 2 > .66); r_ = int(np.argmin(on)); P2, on = np.roll(P_, -r_, 0), np.roll(on, -r_); ctr = H_.P3(np.array([0, .4, 0]))
                for a_, b_ in fh._runs(on, 8): e = P2[a_:b_]; c.line(e + (ctr - e) * (.055 * s / (np.hypot(*(ctr - e).T) + 1e-6))[:, None], lf * 1.2, hl, taper=(.35, .35), alpha=.9)
    F_ = c.rgba(); out = L + B * (1 - L[..., 3:]); return F_ + out * (1 - F_[..., 3:])


_drawA = fh.draw
def _styled(char, *a):
    g = globals(); keep = {k: g[k] for k in STYLE[char]}; g.update(STYLE[char])
    try: return _mop(char, *a)
    finally: g.update(keep)


fh.draw = lambda char, hi, roi, D: (lambda L: _styled(char, hi, roi, D, L) if char in STYLE and hi['s'] >= 7.5 else L)(_drawA(char, hi, roi, D))


# ---- the deadpan look of the reference: a flat heavy lid, white eye, a dot
def _dead(cel, H_, e, s, ink, *a, **k):
    if H_.facing(.325 * e, 0.) < .08: return
    X = lambda q: H_.P(np.array([(e * x, y) for x, y in q]), .010); lid = [(.145, .040), (.33, .050), (.53, .046)]; low = spl(np.array([(.53, .046), (.49, -.050), (.36, -.105), (.23, -.080), (.145, .040)]), n=5); P_ = X(np.vstack([lid, low])); t = np.linspace(0, 2 * PI, 18)[:-1]
    cel.fill(P_, '#fffdf8'); cel.fill(X(np.c_[.31 + .022 * np.cos(t), -.018 + .027 * np.sin(t)]), ink); cel.line(X(low), max(1., s * .020), ink, taper=(.2, .2)); cel.line(X([(.115, .036), (.33, .056), (.56, .046)]), max(1.4, s * .050), ink, taper=(.08, .08))


_marksA = fh.face_marks
def _marks(cel, H_, char, s, li, lf, ink, skin, hi, pal, expr, sd):
    keep = fh.eye, fh.eye_sharp
    if expr.get('dead'): fh.eye = fh.eye_sharp = _dead
    try: _marksA(cel, H_, char, s, li, lf, ink, skin, hi, pal, expr, sd)
    finally: fh.eye, fh.eye_sharp = keep


fh.face_marks = _marks


SPECS[NAME] = {}; SEED[NAME] = 23


def ace(**sp): return rn.Fig(NAME, spec=sp or None, seed=23)


# ---- pictures
def _job(a):
    k, kw = a; F = ace(); return rn.shot(F, *k, **kw)


def _grid(jobs, dst, scale=.75):
    from multiprocessing import Pool
    from duel import ace as me
    cv2.setNumThreads(1)
    with Pool(4) as p: R = p.map(me._job, jobs)
    comp.save(dst, cv2.resize(comp.to8(np.hstack(R), 0), None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA), 92)


def test(): _grid([(('stand', h), dict(w=430)) for h in (PI, PI * .78, PI * .5, 0.)] + [((rn.KICK, PI * .60), dict(w=860))], 'qa/duel/ace_body.jpg')


def faces():
    z = 1.655 * 1.77 / 1.87; _grid([(('stand', h, z, 3., 4600), dict(w=520, hh=900, expr=e)) for h, e in ((PI, dict(mood='calm')), (PI * .82, dict(mood='firm')), (PI * 1.22, dict(mood='grin')), (PI * .5, dict(mood='calm')), (0., {}), (PI, dict(mood='calm', dead=1)))], 'qa/duel/ace_faces.jpg', .7)


# the owner's character on show
COOL = P(POSES['contra'], pel=(-2, 0, 0), wst=(-2, 0, 0), cst=(-4, 0, 0), nck=(2, 0, 0), hed=(3, 0, 0), hL=(.20, .10, -.60), eL=(1, -.55, -.1), gL='fist', hR=(.12, .10, -.95), fL=(.11, .03, .043), fR=(.10, -.03, .043))


def sheet(): rn.sheet(ace(), 'out/ace_sheet.png', COOL, ('calm', 'firm'), ('#d8a08e', '#a9a3b8'))


def _run(i):
    cv2.setNumThreads(1); F = ace(); F.blow(-.9, 0, .1); return rn.shot(F, (sprint(i / 8.) if i < 8 else rn.KICK), (-PI / 2 - .5) if i < 4 else (PI / 2 + .3), w=560, dist=6.)


def run():
    from multiprocessing import Pool
    from duel import ace as me
    with Pool(4) as p: comp.save('qa/duel/ace_run.jpg', cv2.resize(comp.to8(np.hstack(p.map(me._run, range(8))), 0), None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA), 90)


def hero(dst='out/ace_strike.png'):
    """on the pitch, just after the strike: the ball leaves along the swing of the leg and the eyes go with it"""
    from duel import strike
    cam = Camera3D((-12 + .95, -4.6, .62), (-12 + .62, 0, .98), 2150, roll=.04); s = Arena(cam, 30, .5, 4.2); s.goal(1); h = E_ - .52; x = -12.; sk = lambda p: (lambda F: F.pose(p).place(x, 0, 0, h).skel())(who(NAME)); k = sk(rn.KICK); d = unit(np.array([-math.sin(h) + .25, math.cos(h) + .15, .30])); fo = k.an['R'] + k.Rfoot['R'] @ np.array([0, .10, .02]); b = fo + d * .95
    v = b - k.head; c_, s_ = math.cos(h), math.sin(h); pose = strike.look_at(rn.KICK, (v[0] * c_ + v[1] * s_, -v[0] * s_ + v[1] * c_, v[2]))
    q0, q1 = cam.project(np.array([fo + d * .14, b]))[0]; n = np.array([-(q1 - q0)[1], (q1 - q0)[0]]); n = n / np.hypot(*n); r = np.random.default_rng(4); c = Cel(W, H)
    for u in np.linspace(-1, 1, 13): c.line(np.array([q0 + n * u * 20, (q0 + q1) / 2 + n * u * 40, q1 + n * u * 42]), 4 + 6 * r.random(), '#fff1c4' if r.random() < .5 else '#e8503c', taper=(.75, .15))
    s.player(NAME, pose, x, 0, 0, h, 'firm', wind=(-.8, 0, .1)); s.layer(c.layer() * .9, b[0], b[1], .05); s.ball(b, .8, front=.6); im = s.render()
    k = Cel(W, H); kit.focus_lines(k, q1[0], q1[1], 760, n=44, w=6, col='#fff1d8', seed=3, ry=.7); im = comp.over(im, k.layer() * .45); comp.save(dst, comp.to8(comp.finish(np.asarray(im, np.float32), 0, bloom=.20, vig=.12, grain=.010, soft=.08), 0))


if __name__ == '__main__':
    from duel import ace as me
    getattr(me, sys.argv[1])(*sys.argv[2:])
