"""National kits for the four stars, after the real 2026 home shirts (looked up, then redrawn in this style):
Portugal  red with woven waves, green V-neck and cuffs, red shorts, green socks
France    royal blue with a tonal arrow weave, white polo collar, tricolour cuffs, copper cockerel and two stars, white shorts, red socks
Norway    red with the flag's cross in navy and white, a knot pattern inside it, white shorts, navy socks
Argentina the stripes he already wears
The badges are simple emblems of our own from each country's flag or symbol; there is no maker's mark.      import, then: national.wear()"""
from duel.arena import *
from duel import arena as ar_, ace as ac
from duel.ace import _text
from jj import figure
from jj.fig_body import wrap, unit
from jj.paint import rgb

MATS.update(ptred=('#f4534a', '#cc2130', '#7c1230', '#430c1c'), ptwave=('#d23440', '#a5162b', '#5f0d28', '#380a18'), ptgreen=('#3fa368', '#12703f', '#0b4532', '#06241c'),
            nored=('#ff5a4c', '#d61f2c', '#861530', '#470a1a'), nonavy=('#3f5795', '#1b2a5a', '#101839', '#080d20'), noknot=('#5f79b8', '#34498a', '#1d2a58', '#0d1430'),
            frblue=('#4f80ee', '#2350c8', '#16307e', '#0a1438'), frweave=('#3a63c8', '#1a3c9e', '#102560', '#0a1438'), copper=('#ffd0a4', '#e2935c', '#96573a', '#4b281c'))
KIT = dict(ronaldo=dict(cloth='ptred', shorts='ptred', trim='ptgreen', sock='ptgreen', ink='kitwhite', num='kitwhite', leg='kitwhite', side='ptgreen', name='RONALDO', snug=.84),
           haaland=dict(cloth='nored', shorts='kitwhite', trim='nonavy', sock='nonavy', ink='kitwhite', num='kitwhite', leg='nonavy', side='nonavy', name='HAALAND', snug=.76),
           mbappe=dict(cloth='frblue', shorts='kitwhite', trim='kitwhite', sock='kitred', ink='kitwhite', num='kitwhite', leg='frblue', side='frblue', name='MBAPPÉ', snug=.84),
           messi=dict(ink='kitink', num='kitink', leg='kitwhite', name='MESSI'))
SHIRT = dict(messi=('kitsky', 'kitwhite'), ronaldo=('ptred', 'ptgreen'), haaland=('nored', 'nonavy', 'kitwhite'), mbappe=('frblue',))
CX, CZ = .052, .030                                                                            # Norway: where the bars of the cross meet; off centre, as on the flag


class NatBody(rn.KitBody):
    frame, loc, at = ac.AceBody.frame, ac.AceBody.loc, ac.AceBody.at

    def torso(self):
        super().torso(); k = self.k; me = self.char; R = []
        def xzy(q): x, z, y = self.loc(q); return x / k, z / k, y
        if me == 'ronaldo':
            def vee(t, p, q): x, z, y = xzy(q); v = .135 + 1.15 * np.abs(x); return (y > 0) & (z > v) & (np.abs(x) < .10)
            R = [(vee, 'ptgreen')]
        if me == 'haaland':
            def bars(q): x, z, y = xzy(q); return np.abs(x - CX), np.abs(z - CZ), x, z, y > -.012 * k
            def navy(t, p, q): a, b, x, z, f = bars(q); return f & ((a < .027) | (b < .027))
            def white(t, p, q): a, b, x, z, f = bars(q); return f & ((a < .043) | (b < .043))
            R = [(white, 'kitwhite'), (navy, 'nonavy')]                                          # a later rule paints over an earlier one
        for i in range(len(self.c.name)):
            if self.c.lab[i] == 'torso' and self.c.mat[i] == self.sp['cloth']: self.c.rule[i] = R + list(self.c.rule[i] or [])
        self.deco = [d for d in self.deco if not (d['kind'] in ('shard', 'cutsh', 'poly') and self.c.lab[d['prim']] in ('torso', 'collar'))]     # a chip of one colour would land on the next

    def __init__(self, *a, **k):
        super().__init__(*a, **k); out = []
        for d in self.deco:                                                                    # no crease may run through a badge, a name or a number
            if d['kind'] == 'line' and self.c.lab[d['prim']] == 'torso':
                x, z, y = self.loc(self.c.point(d['prim'], np.linspace(d['t'][0], d['t'][-1], 9), np.linspace(d['p'][0], d['p'][-1], 9))); x, z = x / self.k, z / self.k
                if ((y > 0) & (np.abs(x) < .115) & (z > -.13) & (z < .12)).any() or ((y < 0) & (np.abs(x) < .125) & (z > -.10) & (z < .17)).any(): continue
            out.append(d)
        self.deco = out

    def collar(self): super().collar(); i = self.prim['col']; self.c.mat[i] = dict(ronaldo='ptgreen', mbappe='kitwhite', haaland='nonavy').get(self.char, self.c.mat[i])

    def arm(self, s):
        super().arm(s)
        if self.char == 'messi': return
        i = self.prim['sl' + s]; inside = (lambda t, p, q: t > 1.0005, 'inside'); band = lambda a, b, m: (lambda t, p, q: (t > a) & (t <= b), m)
        self.c.rule[i] = [inside] + dict(ronaldo=[band(.84, 1.0005, 'ptgreen')],
                                         mbappe=[band(.93, 1.0005, 'kitred'), band(.85, .93, 'kitwhite')],
                                         haaland=[band(.93, 1.0005, 'kitwhite'), band(.77, .93, 'nonavy'), band(.70, .77, 'kitwhite')])[self.char]

    def legs(self):
        super().legs()
        if self.char == 'messi': return
        two = dict(ronaldo=('ptred', 'ptred'), mbappe=('kitwhite', 'frblue'), haaland=('kitwhite', 'kitwhite'))[self.char]
        for s in 'LR':
            i = self.prim['st' + s]; self.c.rule[i] = self.c.rule[i][:-1] + [(lambda t, p, q: np.abs(wrap(p - PI / 2)) < .20, KIT[self.char]['side'])]                    # the stripe down the side
            j = self.prim['sk' + s]; self.c.rule[j] = [(lambda t, p, q: (t > .04) & (t < .10), two[0]), (lambda t, p, q: (t > .10) & (t < .16), two[1])]


# ---- the prints.  units: thousandths of a body, u to the right as you look at it, v up
def _st(x, y, r): a = np.arange(10) * PI / 5 + PI / 2; q = np.where(np.arange(10) % 2, r * .42, r); return np.c_[x + q * np.cos(a), y + q * np.sin(a)]
def _disc(x, y, r, n=22): a = np.linspace(0, 2 * PI, n + 1)[:-1]; return np.c_[x + r * np.cos(a), y + r * np.sin(a)]
def _sh(r, x=0, y=0): return np.array([(-.80, .92), (.80, .92), (.82, .10), (.66, -.42), (.36, -.78), (0, -1.), (-.36, -.78), (-.66, -.42), (-.82, .10)]) * r + [x, y]
COCK = spl(np.array([(-15, -26), (-6, -24), (-3, -14), (-12, -8), (-17, 2), (-18, 14), (-25, 13), (-19, 19), (-17, 26), (-13, 31), (-7, 26), (-3, 15), (4, 5), (10, 10), (9, 20), (16, 27), (25, 25), (28, 15), (24, 5), (20, 14), (17, 3), (13, -7), (5, -13), (4, -23), (12, -26)], float), True, n=4)
BADGE = dict(messi=[([_sh(33)], 'kitgold'), ([_sh(27)], 'nonavy'), ([_sh(24)], 'kitwhite'), ([np.array([(-14, 20), (-6, 20), (-6, -17), (-14, -13)], float), np.array([(6, 20), (14, 20), (14, -13), (6, -17)], float)], 'noknot'), ([_st(-17, 44, 8), _st(0, 49, 8), _st(17, 44, 8)], 'kitgold')],
             ronaldo=[([_disc(0, 0, 33)], 'kitgold'), ([_disc(0, 0, 27)], 'ptgreen'), ([_sh(27)], 'kitwhite'), ([_sh(24)], 'ptred'), ([_sh(15, 0, 1)], 'kitwhite'), ([_sh(4.6, x, y) for x, y in ((0, 1), (0, 9.5), (0, -7.5), (-8, 1), (8, 1))], 'nonavy')],
             mbappe=[([COCK], 'copper'), ([_st(-10, 47, 8.5), _st(10, 47, 8.5)], 'copper')],
             haaland=[([_sh(36)], 'kitwhite'), ([_sh(31)], 'nored'), ([np.array([(-14, 29), (2, 29), (2, 13), (25, 13), (25, -3), (2, -3), (2, -29), (-6, -27), (-14, -21), (-14, -3), (-25, -3), (-25, 13), (-14, 13)], float)], 'kitwhite'), ([np.array([(-10, 29), (-2, 29), (-2, 9), (25, 9), (25, 1), (-2, 1), (-2, -29), (-10, -24), (-10, 1), (-25, 1), (-25, 9), (-10, 9)], float)], 'nonavy')])
flip = lambda P_, x, y: [np.asarray(q) * [1, -1] + [x, y] for q in P_]
def _front(n, no):
    on = lambda P_, x, z, k=1.: [np.asarray(q) * k + [x, z] for q in P_]; w = 29 if len(no) > 1 else 17
    x, z, k = dict(messi=(66, 52, .95), ronaldo=(70, 62, .95), mbappe=(68, 50, 1.2), haaland=(-CX * 1000, CZ * 1000, .92))[n]; nx, nz = dict(messi=(0, -34), ronaldo=(0, -30), mbappe=(0, -34), haaland=(62, -78))[n]; out = [(on(P_, x, z, k), c) for P_, c in BADGE[n]]
    if n == 'mbappe': out += [([np.array([(-4, 215), (-62, 208), (-50, 168), (-6, 146)], float), np.array([(4, 215), (62, 208), (50, 168), (6, 146)], float)], 'kitwhite'), ([np.array([(-4, 150), (4, 150), (4, 112), (-4, 112)], float)], 'kitwhite'), ([np.array([(-7, 160), (7, 160), (0, 146)], float)], 'kitred')]        # the polo collar and its button strip
    return out + [(flip(_text(no, -w, w, -36, 36), nx, nz), KIT[n]['num'])]
def _back(n, no): w = 104 if len(no) > 1 else 60; t = KIT[n]['name']; L = min(118, 15.5 * len(t)); return [(flip(_text(t, -L, L, -16 - 7 * ('É' in t), 16), 0, 138), KIT[n]['num']), (flip(_text(no, -w, w, -92, 92), 0, 8), KIT[n]['num'])]


def weave(n):
    """the pattern in the cloth: (rows of the upper and lower edge as functions of x, colour, cloth)"""
    if n == 'ronaldo': g = lambda x: .010 * np.sin(x * 62) + .004 * np.sin(x * 23 + 1); return [(lambda x, v=v: v + g(x), .017, 'ptwave', 'ptred', 1) for v in np.arange(-.42, .20, .042)] + [(lambda x, v=v: v + g(x), .017, 'ptwave', 'ptred', -1) for v in np.arange(-.42, .22, .042)]
    if n == 'mbappe': g = lambda x: .034 * np.abs(((x / .078) % 1.) - .5) * 2; return [(lambda x, v=v: v + g(x), .017, 'frweave', 'frblue', sd) for sd in (1, -1) for v in np.arange(-.36, .19, .040)]
    if n == 'messi': return []
    return [(lambda x, sg=sg, h=h: CZ + sg * .0150 * np.sin(x * 58 + h), .0050, 'noknot', 'nonavy', 1) for sg in (1, -1) for h in (0,)]


_D0 = figure._Draw
class _NatDraw(_D0):
    def decals(s):
        if not isinstance(s.B, NatBody): return super().decals()
        super(rn._KitDraw, s).decals(); B, sk = s.B, s.B.sk; k = B.k; no = WHO[B.char]['no']
        if s.ink_only or s.px < 60: return
        den = lambda P_: figure.resample2(np.vstack([P_, P_[:1]]), 5.)
        for row, w, col, cloth, side in weave(B.char) if s.px > 90 else []:                       # woven, so without an outline; only the part of the trunk that faces us
            x = np.linspace(-.21, .21, 100); a = np.clip(x / .168, -1, 1); n = sk.Rc[:, 0] * a[:, None] + sk.Rc[:, 1] * side * np.sqrt(1 - a * a)[:, None]; ok = n @ unit(s.cam.eye - sk.chest) > -.05; z = row(x)
            if ok.sum() < 5: continue
            x, z = x[ok], z[ok]; s.on_([s.cam.project(B.at(np.r_[x, x[::-1]] * k, np.r_[z + w / 2, z[::-1] - w / 2] * k, side))[0]], (cloth,), col)
        for side, art in ((1, _front(B.char, no)), (-1, _back(B.char, no))):
            if (sk.Rc[:, 1] @ unit(s.cam.eye - sk.chest)) * side < .14: continue
            for polys, col in art: s.on_([s.cam.project(B.at(-q[:, 0] * .001 * k * side, q[:, 1] * .001 * k, side))[0] for q in map(den, polys)], SHIRT[B.char], col)
        for leg, sg, polys, col in (('L', -1, flip(_text(no, *((-24, 24) if len(no) > 1 else (-14, 14)), -26, 26), 0, 0), KIT[B.char]['leg']),):
            hip, kn = sk.hip[leg], sk.kn[leg]; ta = unit(kn - hip); e1 = unit(sk.e1l[leg] - ta * (sk.e1l[leg] @ ta)); rt = unit(np.cross(e1, -ta)); lm = B.m * B.b['limb']; o = hip + ta * np.linalg.norm(kn - hip) * .50; r = .104 * lm
            rt = rt if rt @ sk.Rp[:, 0] > 0 else -rt; n = unit(e1 + rt * sg * .30)
            if n @ unit(s.cam.eye - o) < .2 or not s.vis((o + n * r)[None], B.prim['st' + leg], .06)[1][0]: continue
            P_ = []
            for q in map(den, polys): x = -q[:, 0] * .001 * k + sg * .030 * k; P_.append(s.cam.project(o + rt * x[:, None] - ta * (q[:, 1] * .001 * k)[:, None] + e1 * (np.sqrt(np.maximum(r * r - x * x, 0)))[:, None])[0])
            s.on_(P_, (B.sp['shorts'],), col)

    def on_(s, polys, mats, col):
        """print polygons on the visible cloth"""
        clip = [p for m in mats for p in (s.matpoly.get(m) or [])]
        if not clip: return
        c = s.cel; c.ctx.save(); c._path(clip); c.ctx.set_fill_rule(0); c.ctx.clip(); _l, base, shd, _d = s.pal(col); c.fill(polys, base, evenodd=True); c.ctx.save(); c._path(polys); c.ctx.set_fill_rule(1); c.ctx.clip(); c.fill(s.Sp, shd, evenodd=True); c.ctx.restore(); c.ctx.restore()


ON = set(); _B0 = figure.Body; figure.Body = lambda char, *a, **k: (NatBody if char in ON else _B0)(char, *a, **k); figure._Draw = _NatDraw


def wear():
    """put the national kits on"""
    for n, v in KIT.items():
        ON.add(n)
        if n != 'messi': ar_.SPECS[n] = dict({q: v[q] for q in ('cloth', 'shorts', 'trim', 'sock', 'snug')}, stripe=None, over=1)
        ar_.WHO[n]['ink'] = v['ink']
    ar_.SPECS['messi'] = dict(snug=.84, over=1)                                               # sky blue and white stripes, black shorts, as before
