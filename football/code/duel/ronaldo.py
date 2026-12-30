"""Cristiano Ronaldo as a figure in the duel's style.  ronaldo() -> Fig;  ball(r, q) -> a paper-facet football mesh.
The kit is our own: plain red, gold trim, a 7.  No club or maker's marks.
  python -m duel.ronaldo test|sheet|hero"""
import os, sys, math
os.environ.setdefault('NUMBA_NUM_THREADS', '1'); os.environ.setdefault('OMP_NUM_THREADS', '1')
import numpy as np, cv2
from jj import W, H, comp, kit, figure, fig_head as fh, fig_body as fb, fig_pose as fp
from jj.fig_body import Body, MATS, SPEC, table, facet, drape, ridge, TT, PH, wrap, unit
from jj.figure import Fig, P, POSES
from jj.paint import rgb
from jj.ink import Cel, spl
from jj.cam import Camera3D
from duel import strike
PI = math.pi; NAME = 'ronaldo'
WHO = {}            # name -> what makes a player: no, ink (number colour), line (hairline keys), fade, brow (thickness), beard, small faces of the figure

# ---- colours, proportions, head
MATS.update(kitred=('#f0584a', '#cf2b32', '#7d1730', '#430c1c'), kitgold=('#ffe28a', '#e0a83a', '#9a6428', '#52320f'), kitwhite=('#ffffff', '#f6efe6', '#c3b6ca', '#b5a7bf'), skinr=('#fbd9b0', '#dfa97c', '#a56c52', '#653a32'), kitgreen=('#4a9a5c', '#1f6b43', '#123f35', '#0c2a26'), kitblue=('#6f9be0', '#2f5fb4', '#1d3672', '#101f45'), kitnavy=('#4a5688', '#26305c', '#151b3a', '#0b0f22'), kitorange=('#ffc27a', '#f0892f', '#a4482a', '#5a2418'), boot=('#ffffff', '#f3efe8', '#b0a8bc', '#5f566c'))
SPEC[NAME] = dict(top='jacket', hem=.455, collar='low', bottom='straight', legcut=.05, shoe='dress', skin='skinr', cloth='kitred', cuff=None, hair=NAME)
fp.CHAR_BODY[NAME] = dict(H=1.87, heads=7.7, mass=1.0, sw=.104, limb=1.06, chest=1.04, waist=.93, neck=1.10, hips=.98)
fh.PROP[NAME] = dict(a=[(-1.0, .15), (-.96, .24), (-.86, .37), (-.72, .50), (-.56, .585), (-.36, .635), (-.12, .675), (.12, .70), (.35, .705), (.6, .675), (.8, .545), (.93, .34), (1.0, .05)], nose=(.115, -.06, -.42, -.48, .17))
fh.HAIR[NAME] = ('#7a5a4c', '#33242a', '#1c1319', '#0b0709'); fh.IRIS[NAME] = '#6b4226'


def _hair(r, k=1.0):
    """short crop: a lifted, side-swept front and a tight textured crown"""
    C = fh.C; o = []
    for t, y, L, w, dx, dy, dz in ((-.80, .58, .30, .34, .10, .75, .20), (-.48, .62, .40, .36, .22, .95, .28), (-.14, .64, .46, .38, .32, 1.0, .30), (.20, .64, .46, .38, .42, .95, .26), (.52, .62, .38, .34, .50, .80, .16), (.82, .57, .28, .30, .50, .62, .02)): o.append(C(t, y, L, w, (dx, dy, dz), (.10, -.04, -.12), .22, .10, 2))
    for i, t in enumerate(np.linspace(0, 2 * PI, 10)[:-1] + .2): o.append(C(t, .86, .24 + .08 * r.random(), .32, (math.sin(t) * .5 + .25, .8, math.cos(t) * .4), (0, -.03, 0), .18, r.normal(0, .06), 1))
    return o


fh.GEN[NAME] = _hair
_line0, _marks0 = fh.hairline, fh.face_marks


def _hairline(char):
    if char not in WHO: return _line0(char)
    k, v = WHO[char]['line']; return lambda t: float(np.interp(abs(math.atan2(math.sin(t), math.cos(t))), k, v))


def _beard(H_, line, bulk=1.):
    """a full beard: the jaw below line(theta), pushed out and down past the bone, with a tufted hem -> quads, facing"""
    th = np.linspace(-1.75, 1.75, 85); v = np.linspace(0, 1, 17)[:, None]; tuft = np.abs((th * 4.1 + .3) % 1. * 2 - 1); hem = np.interp(np.abs(th), [0, .45, .80, 1.10, 1.40, 1.75], [-1.0, -.99, -.93, -.78, -.58, -.40]) - bulk * (.030 + .022 * tuft); Y = np.array([line(abs(t)) for t in th])[None] * (1 - v) + hem[None] * v
    g = np.clip((-.25 - Y) / .45, 0, 1) * bulk; yc = np.maximum(Y, -.93); A, F = np.interp(yc, H_.yy, H_.A) * (1 + .040 * g), np.interp(yc, H_.yy, H_.F) * (1 + .035 * g); p = H_.k['p']; sx, cz = np.sin(th)[None], np.cos(th)[None]; r = (np.abs(sx) ** p + np.abs(cz) ** p) ** (-1 / p)
    X = A * sx * r; Z = np.where(cz >= 0, F, .3) * cz * r + np.clip(cz, 0, 1) * H_._mid(X, Y) * .5; return H_.P3(np.stack([X, Y, Z], -1)), (np.stack([sx * np.ones_like(Y), 0 * Y, cz * np.ones_like(Y)], -1) @ H_.R.T)[..., 2]


def _shut(cel, H_, e, s, ink, *a, **k):
    """a closed, easy eye: one lid line bowed down, lashes at the outer end"""
    if H_.facing(.325 * e, 0.) < .08: return
    p = spl(np.array([(e * .16, .012), (e * .24, -.022), (e * .335, -.034), (e * .43, -.020), (e * .53, .022)]), n=5); cel.line(H_.P(p, .006), max(1.2, s * .040), ink, taper=(.35, .2)); cel.line(H_.P(spl(np.array([(e * .13, .150), (e * .27, .200), (e * .40, .205), (e * .54, .145)]), n=5), .012), max(1.2, s * .050), _shut.brow, taper=(.15, .5))


def _face_marks(cel, H_, char, s, li, lf, ink, skin, hi, pal, expr, sd):
    me = WHO.get(char)
    if me and me.get('fade'):                                                                 # the fade: two shorter steps under the crop, down to a clean sideburn
        hb = rgb(fh.HAIR[char][1]) * pal.mul + pal.add
        for drop, k in ((.44, .42), (.24, .72)):
            ln = lambda t: (lambda a: _hairline(char)(t) - (drop * float(np.interp(a, [.98, 1.14, 1.5, 2.3, PI], [0, 1., .92, .7, .6]))))(abs(math.atan2(math.sin(t), math.cos(t))))
            for q in fh.cap(H_, ln, .010, True): cel.fill(q, skin[1] * (1 - k) + hb * k)
    if me and me.get('clean') and s > 9:                                                     # combed-back hair throws a plain edge, not a fringe
        F_ = H_.face(); cel.clip(F_); cel.fill(H_.P([(-.66, .80), (-.64, .34), (-.3, .32), (0, .30), (.3, .32), (.64, .34), (.66, .8)]), skin[1])
        for q in fh.face_shadow(H_, hi['lc'], .10): cel.fill(q, skin[2])
        cel.fill(H_.P(spl(np.array([(-.66, .80), (-.62, .47), (-.38, .565), (0, .60), (.38, .565), (.62, .47), (.66, .8)]), n=5)), skin[2]); cel.unclip()
    if me and me.get('beard'):
        bc = rgb(me['beard']) * pal.mul + pal.add; k = [.0, .22, .36, .60, .90, 1.15, 1.34, 1.50, 1.75]; Q, fz = _beard(H_, lambda a: float(np.interp(a, k, [-.775, -.76, -.54, -.44, -.30, -.08, .14, .26, .26])), me.get('bulk', 1.)); lit = skin[1] * .05 + bc * .95; dk = skin[2] * .05 + bc * .62; deep = rgb(fh.HAIR[char][2]) * pal.mul + pal.add
        q = np.stack([Q[:-1, :-1], Q[:-1, 1:], Q[1:, 1:], Q[1:, :-1]], 2).reshape(-1, 4, 2); mask = list(q[(fz[:-1, :-1] > -.02).ravel()])
        if len(mask):
            lo_ = np.concatenate(mask).min(0) - 3; hi_ = np.concatenate(mask).max(0) + 3; z_ = 3.; m = np.zeros((int((hi_ - lo_)[1] * z_) + 2, int((hi_ - lo_)[0] * z_) + 2), np.uint8)
            for q_ in mask: cv2.fillConvexPoly(m, np.round((q_ - lo_) * z_).astype(np.int32), 255)
            ps = [c / z_ + lo_ for c in kit.contours(cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)) / 255., min_len=12)]; head = [q_.astype(np.float32)[:, None] for q_ in (H_.face(), H_._sil([H_._mesh(-.50, .70, 0)]))]
            for c in ps:                                                                      # ink only the outside
                o = np.array([max((cv2.pointPolygonTest(h, (float(x), float(y)), True) for h in head if len(h) > 2), default=-1e9) for x, y in c]) < -.004 * s; r_ = int(np.argmin(o)); c_, o = np.roll(c, -r_, 0), np.roll(o, -r_)
                for a_, b_ in fh._runs(o, 6): cel.line(c_[a_:b_:max(1, (b_ - a_) // 60)], li * 2.5, ink, taper=(.06, .06), press=.1)
            for c in ps: cel.fill(c, lit)
            if H_.facing(0, -.6) > .02: cel.fill(H_.P(spl(np.array([(-.44, -.60), (-.30, -.515), (-.12, -.495), (0, -.520), (.12, -.495), (.30, -.515), (.44, -.60), (.36, -.82), (.20, -.79), (.225, -.645), (.10, -.615), (0, -.620), (-.10, -.615), (-.225, -.645), (-.20, -.79), (-.36, -.82)]), True, n=4), .010), lit)
            cel.ctx.save(); cel._path(ps); cel.ctx.set_fill_rule(0); cel.ctx.clip()
            for q_ in fh.face_shadow(H_, hi['lc'], .10): cel.fill(q_, dk)
            if s > 16:                                                                        # the hair itself: short strokes that follow the jaw
                g_ = np.random.default_rng(4)
                for i in range(46):
                    x = g_.uniform(-.62, .62); y = g_.uniform(-1.02, -.36 - .30 * (1 - min(1, abs(x) / .5)))
                    if abs(x) < .22 and y > -.80 or H_.facing(x, y) < .1: continue
                    cel.line(H_.P([(x, y), (x * 1.02, y - .045), (x * .98, y - .09)], .02), lf * g_.uniform(.7, 1.2), deep if i % 3 else rgb(me['beard']) * 1.25, taper=(.3, .6))
            cel.ctx.restore()
    if expr.get('shut'): keep = fh.eye, fh.eye_sharp; _shut.brow = rgb(me.get('browcol', fh.HAIR[char][3])) if me else ink; fh.eye = fh.eye_sharp = _shut
    try: _marks0(cel, H_, char, s, li, lf, ink, skin, hi, pal, expr, sd)
    finally:
        if expr.get('shut'): fh.eye, fh.eye_sharp = keep
    if not me or s < 9: return
    mood = expr.get('mood', 'calm'); a = dict(firm=-.030, calm=0., smile=.012, grin=-.012, rage=-.08, shout=-.06).get(mood, 0.); hk = rgb(me.get('browcol', fh.HAIR[char][3])); bw = me.get('brow', 1.)
    for e in (-1, 1):
        if H_.facing(.33 * e, .1) < .08: continue
        if not expr.get('shut'): cel.fill(H_.P(spl(np.array([(e * .115, .150 - .058 * bw + a), (e * .125, .150 + a), (e * .25, .186 + a * .6), (e * .39, .212), (e * .54, .150 - a * .3), (e * .38, .212 - .044 * bw), (e * .24, .186 - .052 * bw + a * .6)]), True, n=4), .012), hk)      # straight, heavy brows
        if s > 18 and not me.get('beard'):
            if me.get('cheek', 1): cel.line(H_.P(spl(np.array([(e * .555, -.18), (e * .47, -.33), (e * .40, -.50)]), n=5), .006), lf, skin[3], taper=(.3, .7))                        # cheek plane
            if mood in ('smile', 'grin'): cel.line(H_.P(spl(np.array([(e * .185, -.40), (e * .275, -.52), (e * .285, -.64)]), n=5), .006), lf, skin[3], taper=(.3, .5))
    if s > 24: cel.line(H_.P([(-.035, -.845), (0, -.865), (.035, -.845)], .004), lf, skin[3], taper=(.4, .4))


fh.hairline, fh.face_marks = _hairline, _face_marks
_draw0 = fh.draw
fh.draw = lambda char, hi, roi, D: _draw0(char, hi.update(lc=D.lc) or hi, roi, D)
WHO[NAME] = dict(no='7', ink='kitwhite', fade=True, line=([0, .5, .85, 1.05, 1.30, 1.6, 2.2, PI], [.60, .59, .55, .42, .34, .30, .06, -.18]))


# ---- the kit
class KitBody(Body):
    def arm(self, s):
        """bare athletic arm in a short sleeve"""
        if self.sp.get('long'): return super().arm(s)
        sp, c, sk, m = self.sp, self.c, self.sk, self.m * self.b['limb']; keep = sp['top']; n0 = len(self.deco); sp['top'] = 'bare'; super().arm(s); sp['top'] = keep
        self.deco[n0:] = [d for d in self.deco[n0:] if not (d['prim'] == self.prim['ua' + s] and np.min(d['t']) < .60)]
        sg = -1 if s == 'L' else 1; sh, el = sk.sh[s], sk.el[s]; e1 = sk.e1a[s]; ua = unit(el - sh); G = 'arm' + s; L = np.linalg.norm(el - sh); end = sh + ua * L * .60
        R = table([(0, .062, .066, .058, .058), (.35, .072, .070, .064, .062), (.75, .074, .066, .072, .064), (1, .077, .068, .076, .067)], 2.2) * m
        if self.lod: R = R + facet(31 + (s == 'R') * 7, .004 * m, 4, 6, (.3, 0)) + ridge(TT, PH, .45, PI, .12, .10, 1.2, .006 * m)
        i = self.prim['sl' + s] = c.loft(sh, end, e1, R, G, 'sleeve' + s, sp['cloth'], cap=(1.05, 0), k=.012, side=sg, name='sl' + s, rule=[(lambda t, p, q: t > 1.0005, 'inside'), (lambda t, p, q: (t > .86) & (t <= 1.0005), sp.get('trim', 'kitgold'))])
        c.ball(sh + ua * .034 * m + e1 * .004, (.069 * m, .096 * m, .069 * m), G, 'sleeve' + s, sp['cloth'], ax=ua, e1=e1, k=.02, name='slb' + s)
        if self.lod: self.blade(i, (.22, 1.3), (.80, 1.05), .13, .35, 0., 0, False); self.blade(i, (.80, PI - .4), (.40, PI - 1.4), .12, .3, 0., 1, True, .8); self.line(i, [.30, .52, .70], [PI + .5, PI + .9, PI + 1.2], .8, pri=1)

    def hand(self, s):
        keep = self.sp['skin']; self.sp['skin'] = self.sp.get('glove', keep); super().hand(s); self.sp['skin'] = keep

    def legs(self):
        """shorts, bare knees, long socks"""
        sk, c, sp, H_, m = self.sk, self.c, self.sp, self.H, self.m; b = self.b; lm = b['limb'] * m; hp = b['hips']; fwd, up = sk.Rp[:, 1], sk.Rp[:, 2]; sh, skin = sp.get('shorts', 'kitwhite'), sp['skin']; n_ = len(c.mat)
        a = sk.pel + up * .03 * H_; e = sk.pel - up * .045 * H_
        self.prim['pelv'] = c.loft(a, e, fwd, table([(0, .090 * hp, .126 * hp, .092 * hp, .126 * hp), (.6, .090 * hp, .134 * hp, .106 * hp, .134 * hp), (1, .076 * hp, .112 * hp, .095 * hp, .112 * hp)], 2.4) * m * 1.05, 'pelvis', 'pelvis', sh, cap=(1.3, 1.5), k=.05, side=-1, name='pelv')
        for s, sg in (('L', -1), ('R', 1)):
            hip, kn, an = sk.hip[s], sk.kn[s], sk.an[s]; e1 = sk.e1l[s]; G = 'leg' + s; c.group(G, hip, .26 * m, .09 * m); sa, ta = unit(an - kn), unit(kn - hip); kb = min(1., sk.kbend[s] / 1.8)
            T1 = table([(0, .066, .064, .070, .058), (.35, .084, .080, .086, .074), (.62, .080, .074, .078, .068), (.82, .066, .064, .062, .058), (1, .056, .054, .055, .050)], 2.2) * lm
            T2 = table([(0, .054, .052, .056, .050), (.12, .054, .054, .060, .052), (.32, .050, .060, .074, .057), (.60, .043, .046, .054, .043), (.88, .036, .036, .041, .034), (1, .036, .035, .042, .034)], 2.2) * lm
            self.prim['th' + s] = c.loft(hip, kn, e1, T1, G, 'thigh' + s, skin, cap=(1., 1.05), k=.03, side=sg, name='th' + s, rule=[(lambda t, p, q: t < .56, sh)])        # whatever shows above the hem is shorts, never skin
            top = .17; self.prim['sn' + s] = c.loft(kn, an - sa * .020 * H_, e1, T2, G, 'shin' + s, skin, cap=(1., 0), k=.03, side=sg, name='sn' + s); u0 = np.linspace(top, 1, TT.shape[0]); T3 = np.stack([np.interp(u0, TT[:, 0], T2[:, j]) for j in range(T2.shape[1])], 1) * 1.05 + .003 * lm
            self.prim['sk' + s] = c.loft(kn + (an + sa * .010 * H_ - kn) * top, an - sa * .018 * H_, e1, T3, G, 'sock' + s, sp.get('sock', sp['cloth']), cap=(0, 0), k=.008, side=sg, name='sk' + s, rule=[(lambda t, p, q: (t > .05) & (t < .11), sp.get('trim', 'kitgold'))])
            c.ball(kn + e1 * .018 * lm + ta * .004, np.array([.043, .050, .043]) * lm, G, 'shin' + s, skin, ax=unit(ta + sa), e1=e1, k=.035, name='knee' + s)
            c.ball(hip - fwd * .038 * m + up * .004 * H_ + sk.Rp[:, 0] * sg * .004, np.array([.066, .076, .064]) * m * hp, 'pelvis', 'pelvis', sh, ax=up, e1=fwd, k=.05)
            LT = np.linalg.norm(kn - hip); hem = hip + ta * LT * .66; S = table([(0, .084, .080, .090, .072), (.4, .098, .096, .102, .086), (1, .112, .110, .112, .094)], 2.3) * lm * (1 - (1 - sp.get('snug', 1.)) * TT)
            if self.lod: S = S + facet(51 + (s == 'R') * 7, .005 * lm, 5, 6, (.2, 0)) + (drape(151 + (s == 'R') * 7, .007 * lm, 4, (.15, .9), sign=sg) if self.lod > 1 else 0) + ridge(TT, PH, .20, .2, .10 * sg, .09, 1.4, (.006 + .012 * kb) * lm)
            i = self.prim['st' + s] = c.loft(hip, hem, e1, S, G, 'pelvis', sh, cap=(1., 0), k=.03, side=sg, name='st' + s, rule=[(lambda t, p, q: t > 1.0005, 'inside'), (lambda t, p, q: (np.abs(wrap(p - PI / 2 * 1.)) < .13), sp['cloth'])])
            if self.lod:
                self.line(i, [.16, .34, .55], [-.5 * sg, -.2 * sg, .3 * sg], 1., pri=0); self.line(i, [.60, .80, .98], [.55, .48, .45], .9, pri=1); self.line(i, [.58, .82, .98], [-.6, -.5, -.48], .9, pri=1); self.blade(i, (.30, -.9), (.92, -.55), .10, .35, 0., 1, False); self.line(i, [.35, .6, .85], [PI + .3, PI + .2, PI + .3], .9, pri=1)
                self.line(self.prim['sn' + s], [.045, .075, .06], [-.45, 0, .45], .8, pri=1); self.line(self.prim['sk' + s], [.14, .32, .50], [1.9, 2.15, 2.3], .8, pri=1); self.line(self.prim['th' + s], [.76, .88, .96], [.62, .58, .42], .8, pri=1)

        if sp.get('over'):                                                                     # the shirt hangs over the shorts: what bulges through it above the hem is shirt
            for i in range(n_, len(c.mat)):
                if c.mat[i] == sh or (c.name[i] or '').startswith('th'): c.rule[i] = [(lambda t, p, q: ((q - sk.pel) @ up > -.055 * H_) & ((q - sk.pel) @ fwd < .012 * H_) & (np.abs((q - sk.pel) @ sk.Rp[:, 0]) < .118 * H_), sp['cloth'])] + list(c.rule[i] or [])

    def torso_folds(self):
        """a light shirt: keep the big pulls, drop the jacket's small creases; then the number"""
        n0 = len(self.deco); super().torso_folds(); new = self.deco[n0:]; seen = 0; out = []
        for d in new:
            if d['kind'] == 'shard':
                seen += 1
                if seen % 3 != 1 or d['prim'] == self.prim['ribs'] and abs(float(np.mean(wrap(d['p'])))) > 2.2: continue                       # keep the number's panel clean
            out.append(d)
        self.deco[n0:] = out

    def jacket_skirt(self, mat, ease): super().jacket_skirt(mat, ease * 1.13)

    def torso(self):
        super().torso(); st = self.sp.get('stripe')
        if not st: return
        self.deco = [d for d in self.deco if not (d['kind'] in ('shard', 'cutsh', 'poly') and self.c.lab[d['prim']] in ('torso', 'collar'))]        # a chip of one stripe's colour would land on the next
        sk, m = self.sk, self.m; ax = sk.chest - sk.pel; L2 = float(ax @ ax); w = .054 * m
        def bar(t, p, q):                                                                      # vertical stripes that bend with the spine
            u = np.clip(((q - sk.pel) @ ax) / L2, 0, 1)[..., None]; rt = sk.Rp[:, 0] * (1 - u) + sk.Rc[:, 0] * u; x = ((q - sk.pel - ax * u) * rt).sum(-1); return (np.abs((x / w + .5) % 2 - .5) < .5) & (np.abs(x) < 2.5 * w)
        for i in range(len(self.c.name)):
            if self.c.lab[i] == 'torso' and self.c.mat[i] == self.sp['cloth']: self.c.rule[i] = [(bar, st)] + (self.c.rule[i] or [])

    def foot(self, s):
        n0 = len(self.c.mat); super().foot(s)
        for i in range(n0, len(self.c.mat)): self.c.mat[i] = {'black': self.sp.get('boot', 'boot'), 'sock': self.sp.get('sock', self.sp['cloth'])}.get(self.c.mat[i], self.c.mat[i])
        i = self.prim['ft' + s]; low = self.c.rule[i][0][0]
        for j in range(n0, len(self.c.mat)):
            if self.c.rule[j]: self.c.rule[j] = [(low, 'kitgold')]


_o = lambda y0, y1, x=.62, c=.26: [(-x + c, y1), (x - c, y1), (x, y1 - c), (x, y0 + c), (x - c, y0), (-x + c, y0), (-x, y0 + c), (-x, y1 - c)]
GLYPH = {'7': [[(-.62, 1.), (.62, 1.), (.62, .62), (.10, -1.), (-.36, -1.), (.12, .56), (-.62, .56)]], '1': [[(-.34, 1.), (.20, 1.), (.20, -1.), (-.22, -1.), (-.22, .56), (-.50, .56)]], '0': [_o(-1., 1.), _o(-.58, .58, .21, .08)],
         '9': [[(-.36, 1.), (.36, 1.), (.62, .74), (.62, -.74), (.36, -1.), (-.36, -1.), (-.60, -.76), (-.60, -.48), (-.20, -.48), (-.20, -.60), (.20, -.60), (.20, -.16), (-.36, -.16), (-.62, .10), (-.62, .74)], _o(.22, .60, .20, .07)]}


class _KitDraw(figure._Draw):
    def decals(s):
        super().decals()
        if s.ink_only or not isinstance(s.B, KitBody) or s.B.char not in WHO or s.px < 70: return
        B, sk = s.B, s.B.sk; m = B.m; up, fwd, rt = sk.Rc[:, 2], sk.Rc[:, 1], sk.Rc[:, 0]; view = unit(s.cam.eye - sk.chest)
        for side, hw, hh, zc, xc in ((1, .027, .034, .052, .066), (-1, .092, .112, .022, 0.)):                      # small on the chest, large on the back
            if (fwd @ view) * side < .12: continue
            me = WHO[B.char]; no = me['no']; two = len(no) > 1; kw = .80 if two else 1.; xys = []; r = .150 if side > 0 else .128
            for i, g in ((i, g) for i, ch in enumerate(no) for g in GLYPH[ch]):
                pts = figure.resample2(np.array(g + g[:1]) * [hw * kw, hh], .008); X = pts[:, 0] + ((i - .5) * hw * 1.16 + (hw * .08 if i == 0 else hw * .06) if two else 0) + xc; Z = pts[:, 1] + zc
                Q = sk.chest + (rt * -side) * (X[:, None] * m) + up * (Z[:, None] * m) + fwd * side * ((np.sqrt(np.maximum(r * r - (X * .72) ** 2, 0)) * m)[:, None]); xys.append(s.cam.project(Q)[0])
            cel = s.cel; xy = xys; cel.ctx.save(); cel._path(s.matpoly.get(B.sp['cloth'], xys)); cel.ctx.set_fill_rule(0); cel.ctx.clip(); _l, base, shd, _d = s.pal(me.get('ink', 'kitwhite')); cel.fill(xy, base, evenodd=True); cel.ctx.save(); cel._path(xy); cel.ctx.set_fill_rule(1); cel.ctx.clip(); cel.fill(s.Sp, shd, evenodd=True); cel.ctx.restore(); cel.ctx.restore()


_Body0 = figure.Body
figure.Body = lambda char, *a, **k: (KitBody if char in WHO or (len(a) > 3 and (a[3] or {}).get('kit')) else _Body0)(char, *a, **k)
figure._Draw = _KitDraw


def ronaldo(**sp): return Fig(NAME, spec=sp or None, seed=7)


def rival(): return Fig('crowd', spec=dict(kit=1, cloth='kitblue', shorts='kitnavy', trim='kitwhite', hem=.455, shoe='dress', haircol=['#c08a5a', '#7a4a2c', '#46281c', '#1e100c']), body=dict(H=1.84, heads=7.5, limb=1.04, waist=.94), seed=3)


def keeper(): return Fig('crowd', spec=dict(kit=1, long=1, glove='kitwhite', cloth='kitorange', shorts='kitnavy', trim='kitwhite', hem=.455, shoe='dress', haircol=['#5a5664', '#25232b', '#131218', '#060609']), body=dict(H=1.93, heads=7.8, limb=1.04, waist=.95), seed=9)


# ---- football: truncated icosahedron as shaded facets
def ball(r=.115, M=None):
    g = (1 + 5 ** .5) / 2; I = np.array([v for a in (-1, 1) for b in (-g, g) for v in ((0, a, b), (a, b, 0), (b, 0, a))], float); D = np.linalg.norm(I[:, None] - I[None], axis=2); out = []
    def face(pts, col, col2):
        n = unit(pts.mean(0)); u = unit(np.cross(n, [.3, .5, .8])); v = np.cross(n, u); o = np.argsort(np.arctan2(pts @ v, pts @ u)); q = pts[o]; q = q / np.linalg.norm(q, axis=1)[:, None] * r; out.append((q if M is None else q @ M.T, col, col2))
    for i in range(12): face(np.array([I[i] * 2 / 3 + I[j] / 3 for j in np.nonzero(np.abs(D[i] - 2) < 1e-6)[0]]), '#24202c', '#24202c')
    for i in range(12):
        for j in range(i + 1, 12):
            for k in range(j + 1, 12):
                if max(abs(D[i, j] - 2), abs(D[j, k] - 2), abs(D[i, k] - 2)) < 1e-6: face(np.array([I[a] * 2 / 3 + I[b] / 3 for a in (i, j, k) for b in (i, j, k) if a != b]), '#fbf3e2', '#fbf3e2')
    return out


def shot(F, pose, h, tz=.94, dist=5.4, foc=2350, w=640, hh=1080, expr=None, bg='#d9a7a0', **k):
    cam = Camera3D((0, -dist, tz), (0, 0, tz), focal=foc); F.pose(pose, **k).place(0, 0, 0, heading=h); L = F.draw(cam, 0, light=(-.5, .7, .45), expr=expr or dict(mood='firm')); im = comp.over(np.zeros((H, W, 3), np.float32) + rgb(bg), L); return im[:hh, W // 2 - w // 2:W // 2 + w // 2]


KICK = strike.tidy(P(lead='root', root=(-.02, .03, -.012), pel=(-12, -8, 20), wst=(4, 0, -8), cst=(12, 4, -16), nck=(2, 0, 0), hed=(0, 0, 0), hL=(.42, .66, .02), hR=(.60, -.56, -.20), eL=(1, -.4, -.3), eR=(1, -.4, -.2), gL='open', gR='open', fL=(.05, -.01, .043), fR=(-.02, .60, .43), kL=(.15, 1, 0), kR=(.1, .8, .8), tL=(10, 0, 0), tR=(0, 40, 0)), toes=1., look=(0, 1, .10))      # the instep strike, just after the ball has gone
POWER = P(POSES['contra'], hL=(.42, .10, -.72), hR=(.42, .10, -.72), eL=(1, -.3, 0), eR=(1, -.3, 0), gL='fist', gR='fist', fL=(.17, .05, .043), fR=(.17, -.05, .043), cst=(-10, 0, 0), hed=(-6, 0, 0))
CELEB = P(POSES['leap'])


def test():
    F = ronaldo(); t = PI
    A = [shot(F, 'stand', t), shot(F, POWER, t * .92), shot(F, KICK, t * .55, w=900), shot(F, 'run_fly', t * .62, w=800), shot(F, 'leap', t * .8, w=700), shot(F, 'stand', t * .9, 1.60, 3., 4200, expr=dict(mood='grin'))]
    comp.save('qa/r1.jpg', comp.to8(np.hstack(A), 0), 90)


def ball_layer(cam, c, r=.115, M=None, lw=3., k=1.):
    from duel import paper as pp
    cel = Cel(W, H); pp.paint(cel, pp.move(ball(r * k, M), None, c), cam, sun=(-.35, -.55, .75), lw=lw, lit=(1., .97, .94), shade=(.72, .56, .72)); return cel.layer()


def sheet(F=None, dst='out/ronaldo_sheet.png', power=None, moods=('grin', 'firm'), panel=('#f0a98c', '#c793b0'), face=(6500, 0)):
    """turnaround, one action pose, two faces"""
    from duel.stage import Sc
    from duel import paper as pp
    bg = Sc(Camera3D((0, -16, 1.1), (0, 0, 2.4), 1800), 0).render(glints=0); bg = cv2.GaussianBlur(np.asarray(bg, np.float32), (0, 0), 26); im = bg * .40 + rgb('#fbeadd') * .60
    c = Cel(W, H)
    for x0, y0, x1, y1, col in ((1330, 40, 1880, 520, panel[0]), (1330, 560, 1880, 1040, panel[1])): c.fill(np.array([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], float), col); c.line(np.array([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], float), 4, '#3a1d24', closed=True, taper=(0, 0))
    im = comp.over(im, c.layer()); F = F or ronaldo(); HT = F.body['H'] / 1.87; light = (-.5, .7, .45); pal = dict(mul='#fff4ec', shmul='#dcc0d6')
    def fig(cx, cy, pose, h, z0, foc, dist=6., expr=None, clip=None, ball_=None):
        nonlocal im
        cam = Camera3D((0, -dist, z0), (0, 0, z0), focal=foc); cam.cx, cam.cy = cx, cy; F.pose(pose).place(0, 0, 0, heading=h); L = F.draw(cam, 0, light=light, pal=pal, expr=expr or dict(mood='firm'))
        g = Cel(W, H); q = cam.project(np.array([(0, 0, 0.)]))[0][0]; a = np.linspace(0, 6.283, 40)
        if clip is None: g.fill(np.c_[q[0] + 105 * np.cos(a), q[1] + 13 * np.sin(a)], '#8d5a78', .35); im = comp.over(im, g.layer())
        if ball_ is not None: L = comp.over4(L, ball_layer(cam, ball_)) if hasattr(comp, 'over4') else (lambda b: b + L * (1 - b[..., 3:]))(ball_layer(cam, ball_))
        if clip is not None: m = np.zeros((H, W, 1), np.float32); m[clip[1]:clip[3], clip[0]:clip[2]] = 1; L = L * m
        im = comp.over(im, L)
    S = 2620
    fig(165, 540, 'stand', PI, .94, S); fig(517, 540, power or POWER, PI * .86, .94, S, ball_=np.array([-.42, -.22, .115])); fig(860, 540, 'stand', PI * .5, .94, S); fig(1150, 540, 'stand', 0., .94, S)
    fig(1605, 338, 'stand', PI * .90, 1.655 * HT + face[1], face[0], expr=dict(mood=moods[0]), clip=(1332, 42, 1878, 518)); fig(1605, 858, 'stand', PI * 1.17, 1.655 * HT + face[1], face[0], expr=dict(mood=moods[1]), clip=(1332, 562, 1878, 1038))
    comp.save(dst, comp.to8(comp.finish(im.astype(np.float32), 0, bloom=.08, vig=.05, grain=.008, soft=.0), 0))


def hero():
    from duel.stage import Sc, ring3, light
    from duel import paper as pp
    cam = Camera3D((.95, -4.6, .50), (.52, 0, 1.02), 2020); s = Sc(cam, 12, ox=250); F = ronaldo(); s.rings(0, 0, .30, n=4, r=2.6); s.splash(.45, .25, .16, 1.1, 40, 4, 3.); r = np.random.default_rng(4); M = []
    s.fighter(F, 'ronaldo', 0, KICK, 0, 0, 0, -PI / 2 - float(os.environ.get('TURN', .55)), expr=dict(mood='shout'), wind=(-.8, 0, .1), wt=1.1); s.splash(-.15, -.3, .13, .6, 22, 9, 2.); fo = max(F.info['skel'].an.values(), key=lambda q: q[2]); b = np.array([fo[0] + .75, fo[1] - .55, fo[2] + .22]); im = s.render()
    d = unit(b - fo); c = Cel(W, H); q0, q1 = cam.project(np.array([fo + d * .1, b]))[0]; n = np.array([-(q1 - q0)[1], (q1 - q0)[0]]); n = n / np.hypot(*n); e = r.uniform(-1, 1, 11)
    for u in e: c.line(np.array([q0 + n * u * 26, (q0 + q1) / 2 + n * u * 58, q1 + n * u * 62]), 5 + 7 * r.random(), '#fff1c4' if r.random() < .6 else '#ffc552', taper=(.75, .15))
    im = comp.over(im, c.layer())
    for i, (R, w) in enumerate(((.26, .020), (.46, .016), (.74, .012))): im = light(im, ring3(cam, b - d * (.12 + .22 * i), R, d, w, seed=i, gaps=.12, ticks=36 if i == 1 else 0), amt=1.05 - .25 * i)
    im = comp.over(im, ball_layer(cam, b, .125, pp.rot((.3, .5, 1), .6), 4.)); k = Cel(W, H); q = cam.project(b[None])[0][0]; kit.focus_lines(k, q[0], q[1], 760, n=44, w=7, col='#fff1d8', seed=3, ry=.7); im = comp.over(im, k.layer() * .5)
    comp.save('out/ronaldo_hero.png', comp.to8(comp.finish(np.asarray(im, np.float32), 0, bloom=.24, vig=.12, grain=.010, soft=.08), 0))


if __name__ == '__main__':
    from duel import ronaldo as me, likeness; getattr(me, sys.argv[1])()
