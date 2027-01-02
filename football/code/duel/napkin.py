"""THE NAPKIN: a waiter, a man without paper and the first promise to Lionel Messi: a looping upright Short.  The voice decides the timing (out/napkin/voice.json).
  python -m duel.napkin words | look [FROM TO STEP] | big SEC SEC ... | still SEC | render | patch FROM TO          -> out/napkin
Two rooms and one napkin: the camera dives into the paper on the table, the ink becomes a boy with a ball, and it comes out of the same paper on the wall of an auction room.   The guest is nobody in particular; the writing is made up."""
from duel.looper import *
from duel.faces import feel
from duel.celebrate import SKYPT
from duel import paris as pa, manager as mg, kimmich as ki, likeness as lk, goal as gl_
from duel.manager import BossBody
from duel.arena import _brushed
from jj import figure, fig_head as fh
from jj.fig_body import Body, MATS
import functools
from jj.fig_pose import to_root
pp = gl_.pp
SCRIPT = [(0.05, "*Don't throw away this *napkin."), (2.4, "You're a *waiter at a tennis club in *Barcelona."), (5.3, "It's *December, *2000."), (7.4, "A man asks you for *paper."), (9.0, "But you *only have a *napkin."), (10.9, "He starts to *write."), (12.6, "It looks like *trash."), (14.1, "But it says *Barcelona will *sign a *13-year-old *boy."), (18.0, "*Lionel *Messi."), (19.4, "He scored *672 *goals for them."), (22.6, "And that *napkin?"), (24.0, "In *2024, it was *sold for almost *$1 *million."), (28.2, "But you *don't know that yet."), (30.0, "You want to *clean the table."), (31.6, "And the man *says:")]
F_ = Film('napkin', SCRIPT, 32.7); said, at, N = F_.said, F_.at, F_.N
t_ = lambda f: f / 24.

# ------------------------------------------------------------------ when
NAP0 = at('napkin'); WHIP = at("you're") - 4; WAIT = at('waiter'); CLUB = at('tennis'); DEC = at('december'); ASK = at('a', 2); PAP = at('paper'); ONLY = at('only'); NAP1 = at('napkin', 1); HE = at('he'); WRI = at('write'); LOOKS = at('looks'); TRASH = at('trash'); BUT = at('but', 1); BARC = at('barcelona', 1); SIGN = at('sign'); T13 = at('13-year-old'); BOY = at('boy'); LIO = at('lionel'); SCO = at('scored'); G672 = at('672'); FORT = at('for', 1); AND1 = at('and'); IN24 = at('2024'); SOLD = at('sold'); MIL = at('million'); DOL = MIL + 9; BUT2 = at('but', 2); YET = at('yet'); CLEAN = at('clean'); SAYS = at('says', 1)
CUT1 = AND1 - 2; CUT2 = BUT2 + 1; Z = lambda f: f - N

# ------------------------------------------------------------------ two people: a waiter and a guest
MATS.update(wtshirt=('#ffffff', '#fbf7f0', '#c6bcd6', '#857b98'), wtvest=('#565464', '#26242f', '#16151c', '#08080b'), wtpant=('#4a4856', '#1f1e27', '#111016', '#060608'),
            gsblue=('#dcecff', '#a9cbf0', '#7690c4', '#46557f'), gstie=('#ff8f86', '#c6303c', '#7d1c30', '#3e0e1a'), gstie2=('#e86a66', '#a12433', '#641628', '#340c16'), gspant=('#b7a58e', '#85725e', '#56473f', '#2c2424'), gsbelt=('#a8714a', '#6e4428', '#452818', '#24140c'), gsshoe=('#9a6a48', '#5f3a24', '#3a2216', '#1c100a'))
WEAR = dict(waiter=dict(mgcoll='wtshirt', mggold='wtvest', mggold2='wtvest', mgpant='wtpant', mgbelt='wtpant', mgbuck='wtpant', mgshoe='wtpant'), guest=dict(mgcoll='wtshirt', mggold='gstie', mggold2='gstie2', mgpant='gspant', mgbelt='gsbelt', mgbuck='mggold', mgshoe='gsshoe'))
HIDE = [False, False, False]                                                                          # what is not drawn: the guest's head (the lens is there), his legs (they are under the table)
class TableBody(BossBody):
    """the manager's tucked-in shirt in other colours; the waiter gets a black waistcoat and a bow tie"""
    def _map(self, n0=0):
        m = WEAR[self.who_]
        for i in range(n0, len(self.c.mat)):
            self.c.mat[i] = m.get(self.c.mat[i], self.c.mat[i])
            if self.c.rule[i]: self.c.rule[i] = [(f, m.get(q, q)) for f, q in self.c.rule[i]]
    def torso(self):
        BossBody.torso(self); k = self.k
        if HIDE[2]: self.c.__init__(); return                                                  # only the arms
        if self.who_ == 'waiter':
            xz = lambda q: (lambda x, z, y: (np.abs(x) / k, z / k, y))(*self.loc(q)); BELT = -self.frame()[2] / k + .058
            def bow(t, p, q): a, z, y = xz(q); return (y > 0) & (np.abs(z - .232) < .010 + .34 * a) & (a < .052)
            def vest(t, p, q): a, z, y = xz(q); return (z < .30) & (z > BELT - .035) & ~((y > 0) & (z > .085) & (a < (z - .085) * .52)) & (a < .155)
            def but(t, p, q): a, z, y = xz(q); return (y > 0) & (a < .008) & (z < .06) & (np.abs((z + .012) % .055 - .0275) < .008)
            for i in range(len(self.c.name)):
                if self.c.lab[i] == 'torso' and self.c.mat[i] == self.sp['cloth']: self.c.rule[i] = [(bow, 'wtpant'), (but, 'mggold')] + [r for r in self.c.rule[i] if r[1] == 'mgcoll'] + [(vest, 'wtvest')] + [r for r in self.c.rule[i] if r[1] == 'mgpant']
    def collar(self): (HIDE[2] or BossBody.collar(self)), self._map()
    def legs(self): HIDE[1] or BossBody.legs(self)
def _wrap(name):
    """recolour the whole body once it is built"""
    def make(*a, **k): TableBody.who_ = name; return TableBody(*a, **k)
    return make
_mg_foot = BossBody.foot
def _foot(self, s): (HIDE[1] and hasattr(self, 'who_')) or _mg_foot(self, s); hasattr(self, 'who_') and self._map()                     # the feet are built last
TableBody.foot = _foot
_sp = lambda shirt, skin: dict(top='suit', collar='lapel', bottom='suit', legcut=.05, shoe='dress', cuff=shirt, skin=skin, cloth=shirt, long=1)
lk.add('waiter', dict(H=1.75, heads=7.1, mass=.94, sw=.092, limb=.96, chest=.95, waist=.94, neck=.92, hips=.94), dict(a=[(-1.0, .20), (-.96, .30), (-.86, .44), (-.72, .565), (-.56, .645), (-.36, .695), (-.12, .725), (.12, .735), (.35, .74), (.6, .71), (.8, .58), (.93, .36), (1.0, .05)], nose=(.105, -.06, -.40, -.455, .150)), ('#a9775a', '#6b4433', '#3f2621', '#1d1110'), '#6b4a30', ki._tousled, _sp('wtshirt', 'skinpe'), no='0', ink='wtshirt', cheek=0, brow=.95, browcol='#4a2f24', line=([0, .5, .85, 1.05, 1.30, 1.6, 2.2, PI], [.62, .60, .52, .36, .10, .02, -.24, -.42]))
lk.add('guest', dict(H=1.80, heads=7.4, mass=1.06, sw=.104, limb=1.04, chest=1.05, waist=1.10, neck=1.06, hips=1.02), dict(a=[(-1.0, .17), (-.96, .27), (-.86, .41), (-.72, .53), (-.56, .61), (-.36, .66), (-.12, .69), (.12, .705), (.35, .71), (.6, .68), (.8, .55), (.93, .34), (1.0, .05)], nose=(.150, -.05, -.43, -.50, .200)), ('#ffffff', '#d9d5de', '#9a93a8', '#5c5668'), '#4a5a4a', _brushed, _sp('gsblue', 'skinv'), no='0', ink='gsblue', beard='#c4bfcb', bulk=1., brow=1.4, browcol='#8a8496', line=([0, .5, .85, 1.05, 1.30, 1.6, 2.2, PI], [.62, .60, .54, .34, .04, -.02, -.24, -.40]))
_B3 = figure.Body; figure.Body = lambda char, *a, **k: (_wrap(char) if char in WEAR else _B3)(char, *a, **k)
FM = {}
def fig(n):
    if n not in FM:
        if n == 'boy': FM[n] = rn.Fig('crowd', spec=dict(kit=1, cloth='kitwhite', shorts='kitnavy', sock='kitwhite', trim='kitnavy', skin='skinl', boot='dblk', haircol=['#8a6a4a', '#5a4030', '#34241c', '#140e0a']), body=dict(H=1.42, heads=5.9, sw=.090, limb=.90, neck=.85), seed=7)
        elif n == 'messi': FM[n] = who('messi')
        else: FM[n] = rn.Fig(n, spec=None, seed=dict(waiter=23, guest=17)[n])
    return FM[n]


# ------------------------------------------------------------------ handwriting: one line per letter, x-height 1
def _arc(x, y, a, b, t0, t1, n=14): t = np.radians(np.linspace(t0, t1, n)); return np.c_[x + a * np.cos(t), y + b * np.sin(t)]
_L = lambda *p: np.array(p, float)
GL = dict(a=(.95, [np.vstack([_arc(.45, .5, .42, .5, 50, 395), _L((.86, .9), (.86, .15), (1.02, .05))])]), b=(.9, [np.vstack([_L((.08, 1.9), (.08, .0)), _arc(.45, .5, .40, .5, 190, 530)])]), c=(.8, [_arc(.45, .5, .40, .5, 45, 315)]), d=(.95, [np.vstack([_arc(.45, .5, .42, .5, 40, 390), _L((.86, 1.9), (.86, .1), (1.02, .0))])]), e=(.85, [np.vstack([_L((.08, .5), (.80, .58)), _arc(.44, .5, .40, .5, 15, 320)])]), g=(.95, [np.vstack([_arc(.45, .5, .42, .5, 45, 395), _L((.86, .9), (.84, -.5)), _arc(.46, -.5, .38, .42, 0, -170)])]),
          i=(.45, [_L((.15, 1.), (.15, .15), (.32, .0), (.42, .1)), _L((.13, 1.45), (.20, 1.5))]), l=(.45, [_L((.10, 1.95), (.10, .2), (.26, .0), (.42, .1))]), n=(.95, [np.vstack([_L((.08, 1.), (.08, 0.), (.10, .6)), _arc(.46, .58, .36, .42, 170, 10), _L((.84, .5), (.84, .1), (1., .02))])]), o=(.9, [_arc(.45, .5, .41, .5, 80, 445)]), r=(.7, [np.vstack([_L((.08, 1.), (.08, 0.), (.10, .55)), _arc(.42, .55, .32, .42, 165, 50)])]), s=(.75, [np.vstack([_arc(.40, .76, .28, .24, 30, 260), _arc(.36, .25, .32, .26, 80, -160)])]), w=(1.2, [_L((.02, 1.), (.28, 0.), (.56, .9), (.84, 0.), (1.12, 1.))]),
          B=(1.15, [np.vstack([_L((.10, 0.), (.10, 2.), (.45, 2.)), _arc(.45, 1.53, .42, .47, 90, -90), _arc(.48, .53, .52, .53, 90, -90), _L((.10, 0.))])]), L=(1., [np.vstack([_L((.15, 2.), (.10, .05), (.90, .0))])]), M=(1.5, [_L((.05, 0.), (.20, 2.), (.68, .6), (1.16, 2.), (1.34, 0.))]), D=(1.2, [np.vstack([_L((.10, 0.), (.10, 2.)), _arc(.12, 1., .92, 1., 90, -90)])]), **{'1': (.6, [_L((.05, 1.5), (.32, 1.95), (.32, 0.))]), '4': (1., [_L((.62, 1.95), (.05, .65), (.92, .65)), _L((.66, 1.1), (.66, 0.))]), '2': (.95, [np.vstack([_arc(.43, 1.45, .38, .48, 160, -30), _L((.06, 0.), (.90, .02))])]), '0': (.95, [_arc(.44, .98, .38, .98, 90, 450)]), '.': (.4, [_L((.10, .02), (.18, .08))]), ' ': (.6, [])})
def hand(txt, x, y, size, seed=0):
    """-> strokes in napkin units (0..1, y down)"""
    r = np.random.default_rng(seed); o = []; q = x
    for ch in txt:
        w, S = GL[ch]; dy = r.normal(0, .05)
        for s_ in S: p = s_ + r.normal(0, .012, s_.shape); o.append(np.c_[q + (p[:, 0] + p[:, 1] * .20) * size, y - (p[:, 1] + dy) * size])
        q += w * size * 1.02
    return o
def _wave(x0, x1, y, a, n, seed): r = np.random.default_rng(seed); t = np.linspace(0, 1, n * 7); return [np.c_[x0 + (x1 - x0) * t + .008 * np.sin(t * n * 6.28 + 1), y + a * np.sin(t * n * 6.28) * (.6 + .4 * np.sin(t * 9 + seed)) + r.normal(0, .0006, len(t))]]
def _sig(): t = np.linspace(0, 1, 90); return [np.c_[.46 + .36 * t + .03 * np.sin(t * 30), .845 - .055 * np.sin(t * 21) * (1 - .5 * t) - .02 * t], _L((.44, .885), (.66, .872), (.88, .880))]
LINES = dict(date=hand('14 Dec 2000', .14, .165, .038, 1), notes=_wave(.14, .80, .235, .010, 16, 2), barc=hand('Barcelona', .115, .395, .072, 3), sign=hand('will sign', .17, .535, .058, 4), name=hand('Lionel Messi', .12, .705, .056, 5), sig=_sig())
WHEN = dict(date=(WRI - 2, LOOKS + 2), notes=(LOOKS + 3, TRASH + 12), barc=(BARC - 5, BARC + 13), sign=(SIGN - 7, SIGN + 9))
def inked(g):
    """-> [(strokes, share written, strength)]"""
    if g < WHIP: return [(L, 1., 1.) for L in LINES.values()]
    if g < CUT1: k = 1 - sm(LIO - 2, LIO + 12, g); k2 = 1 - sm(BOY - 6, BOY + 2, g); return [(LINES[n], float(np.clip((g - a) / (b - a), 0, 1)), k * (k2 if n == 'sign' else 1)) for n, (a, b) in WHEN.items() if g > a and k * (k2 if n == 'sign' else 1) > .01]
    k = sm(CUT1 + 3, CUT1 + 13, g); return [(L, 1., k) for L in LINES.values()] if k > .01 else []
def tip(g):
    """where the pen is on the napkin; None: it is not writing"""
    for n, (a, b) in WHEN.items():
        if a <= g <= b: P_ = LINES[n]; L = [np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))] for p in P_]; tot = sum(q[-1] for q in L); u = (g - a) / (b - a) * tot; 
        else: continue
        for p, q in zip(P_, L):
            if u <= q[-1]: return np.array([np.interp(u, q, p[:, 0]), np.interp(u, q, p[:, 1])])
            u -= q[-1]
        return P_[-1][-1]
    return None


@functools.lru_cache(None)
def held(g):
    """the same, and while he lifts the pen the place where he wrote last"""
    for q in range(g, WRI - 3, -1):
        t = tip(q)
        if t is not None: return t
    return tip(WRI - 2)
def away(g): return V(-.26, -.34, .07) * sm(SIGN + 9, SIGN + 20, g)


# ------------------------------------------------------------------ where the napkin lies: origin (upper left corner), right, down, size
TZ = .76; NS = .30; NC = V(-.22, .0, TZ + .004); AX = 100.; AK = 2.5
TAB = (NC + V(NS / 2, NS / 2, 0), V(0, -1., 0), V(-1., 0, 0), NS); WAL = (V(AX + .05, -NS * AK / 2, 1.62 + NS * AK / 2), V(0, 1., 0), V(0, 0, -1.), NS * AK)
def pt(B, u, v): return B[0] + B[1] * (u * B[3]) + B[2] * (v * B[3])
def pts(B, q): q = np.asarray(q, float); return B[0] + np.outer(q[:, 0] * B[3], B[1]) + np.outer(q[:, 1] * B[3], B[2])


@functools.lru_cache(None)
def _paper():
    n = 900; r = np.random.default_rng(3); a = cv2.GaussianBlur(r.standard_normal((n, n)).astype(f32), (0, 0), 1.2); b = cv2.GaussianBlur(r.standard_normal((n, n)).astype(f32), (0, 0), 28); im = np.ones((n, n, 3), f32) * rgb('#fffaf0') + (a / a.std() * .008 + b / b.std() * .012)[..., None]; y, x = np.mgrid[0:n, 0:n] / n
    d = np.minimum(np.minimum(x, 1 - x), np.minimum(y, 1 - y)); dots = ((np.sin(x * 210) * np.sin(y * 210)) > .55) & (d > .018) & (d < .062); im[dots] *= .945; im[(np.abs(d - .070) < .0022)] *= .93
    for q in (x, y): e = np.abs(q - .5 - .004 * np.sin((x + y) * 9)); im *= (1 - .10 * np.exp(-(e / .004) ** 2) + .05 * np.exp(-((e - .008) / .006) ** 2))[..., None]
    im *= (1 - .035 * ((x > .5) ^ (y > .5)))[..., None]; ed = .006 + .004 * np.abs(cv2.GaussianBlur(r.standard_normal((n, n)).astype(f32), (0, 0), 9)) * 12; al = np.clip((d - ed * .3) * n, 0, 1).astype(f32); return np.dstack([np.clip(im, 0, 1) * al[..., None], al]).astype(f32)


INKC = '#1f3fb4'
def strokes(c, cam, B, S, u, a, w=.0056):
    """ink on the paper, drawn sharp at any distance"""
    L = [np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))] for p in S]; left = sum(q[-1] for q in L) * u; lw = max(1.1, w * B[3] * float(cam.scale(pt(B, .5, .5))))
    for p, q in zip(S, L):
        if left <= 0: break
        if left < q[-1]: t = np.r_[q[q < left], left]; p = np.c_[np.interp(t, q, p[:, 0]), np.interp(t, q, p[:, 1])]
        left -= q[-1]
        if len(p) > 1:
            s_, z = cam.project(pts(B, p))
            if z.min() > .06: c.line(s_, lw, INKC, taper=(.05, .12), press=.18, alpha=a)


def sketch(F, pose, x, y, h, mood, size=900., **ex):
    """a figure as a ballpoint drawing: dark lines, hatched shadows -> RGBA, pixels for a metre"""
    cam = Camera3D((0, -7., .80), (0, 0, .80), size * 7.); F.pose(pose).place(x, 0, y, h); L = F.draw(cam, 0, light=(-.5, -.5, .7), expr=dict(mood=mood, **ex)); a = L[..., 3]; lum = (L[..., :3] @ np.array([.3, .55, .15], f32)) / np.maximum(a, .05); j, i = np.mgrid[0:H, 0:W]; h1_ = (np.sin((i + j) * .52) > .15) * 1.; h2_ = (np.sin((i - j) * .52) > .25) * 1.; k = np.clip((.30 - lum) / .10, 0, 1); k = np.maximum(k, .62 * h1_ * np.clip((.62 - lum) / .12, 0, 1)); k = np.maximum(k, .55 * h2_ * np.clip((.42 - lum) / .08, 0, 1)); k = cv2.GaussianBlur((k * a).astype(f32), (0, 0), .8); col = rgb(INKC); p = np.clip(a * 1.0, 0, 1) * .93
    return np.dstack([rgb('#fffaf0') * (p * (1 - k))[..., None] + col * k[..., None], np.maximum(p, k)]).astype(f32), size


NONE = np.zeros((H, W, 4), f32)
def paste_ink(im, cam, B, T, S, u, v, k):
    """puts a sketch on the paper: its point (0, 0, 0) at (u, v); k = napkin units for a metre"""
    m = k * B[3] / S; o = pt(B, u, v) - B[1] * (W / 2 * m) - B[2] * ((H / 2 + .80 * S) * m); return comp.over(im, cam.warp_plane(T, o, B[1], B[2], W * m, H * m, interp=cv2.INTER_AREA))


# ------------------------------------------------------------------ the ink comes alive
TAL = [(c, r) for r in range(9) for c in range(15)]
GOALS_ = [SCO - 3, SCO + 12, G672 + 1, G672 + 13, G672 + 25]                                     # the pictures in which the drawn ball goes in
def story(im, cam, B, g):
    """a boy with a ball, goals, and one stroke for every goal"""
    if not BOY - 4 <= g < CUT1 + 13: return im
    a = 1 - sm(CUT1 + 2, CUT1 + 12, g); im0 = im; p = int(g // 2 * 2); grow = sm(G672 - 4, FORT + 6, g); d = sm(BOY - 4, BOY + 9, g); c = Cel(W, H); ln = lambda q, w=.0032, al=1.: (lambda s_, z: z.min() > .06 and c.line(s_, max(1.2, w * B[3] * float(cam.scale(pt(B, .5, .5)))), INKC, taper=(.1, .15), press=.15, alpha=al))(*cam.project(pts(B, q)))
    run = sm(LIO - 2, LIO + 8, g); xs = (g - LIO) * .013 * run; base = .665; fin = FORT + 8; stop = sm(fin - 6, fin, g); xs = xs if g < fin else (fin - LIO) * .013
    for i in range(-3, 40):                                                                    # the ground goes by
        u = .5 + (i * .055 - xs) 
        if .20 < u < .80: ln(_L((u, base + .012), (u + .030, base + .010 + .003 * (i % 3))), .0026, d); i % 2 and ln(_L((u + .01, base + .004), (u + .016, base - .010), (u + .022, base + .004)), .0024, d)
    t = [q for q in GOALS_ if q >= g - 5]; nx = t[0] if t and g >= LIO - 2 else None
    if nx is not None and nx - g < 13:                                                         # a goal, and the ball in it
        u = .5 + .165 + max(0, (nx - g)) * .013 * (nx > g); hz = g - nx; b_ = .010 * math.exp(-max(0, hz) * .4) * (hz >= 0); ln(_L((u, base + .008), (u, base - .155), (u + .085, base - .155), (u + .085 + b_, base + .008)), .0046); [ln(_L((u + .085 * q, base - .155), (u + .085 * q + b_, base + .006)), .0018) for q in (.25, .5, .75)]; [ln(_L((u, base - .155 * q), (u + .085 + b_, base - .155 * q)), .0018) for q in (.2, .4, .6, .8)]
    bt = None if nx is None else g - (nx - 5)
    if bt is not None and bt >= 0 and g <= nx + 4: u = min(1., bt / 5.); bx, by = .5 + .055 + .145 * u, base - .012 - .10 * math.sin(u * 1.9) * .9
    else: bx, by = .5 + .058 + .014 * math.sin(g * .5), base - .010 - .010 * abs(math.sin(g * .5))
    if g > fin: bx, by = .5 + .06, base - .010
    an = np.linspace(0, 2 * PI, 22); rb = .0145; s_, z = cam.project(pts(B, np.c_[bx + rb * np.cos(an), by + rb * np.sin(an)])); z.min() > .06 and c.fill(s_, '#fffaf0', d); ln(np.c_[bx + rb * np.cos(an), by + rb * np.sin(an)], .0034, d); w_ = g * .35; ln(np.array([(bx + .006 * math.cos(w_ + q), by + .006 * math.sin(w_ + q)) for q in np.linspace(0, 6.28, 6)]), .0030, d)
    n = int(round(672 * ease(np.clip((g - SCO + 2) / float(FORT + 10 - SCO), 0, 1)))) if g >= SCO - 2 else 0                                    # the tally
    for i in range((n + 4) // 5):
        cx, cy = TAL[i][0], TAL[i][1]; x0, y0 = .262 + cx * .0325, .205 + cy * .0232; m = min(5, n - i * 5); [ln(_L((x0 + j * .0052, y0), (x0 + j * .0052 - .001, y0 + .0155)), .0021) for j in range(min(4, m))]; m == 5 and ln(_L((x0 - .004, y0 + .012), (x0 + .020, y0 + .003)), .0020)
    im = comp.over(im, c.layer())
    if g < fin - 4:
        F, K, hh = fig('boy'), .150 + .020 * grow, 1.42; pose = sprint(p / 15.) if run > .5 else P(POSES['contra'], hL=(.2, .1, -.9), hR=(.2, .1, -.9), fL=(.06, .03, .043), fR=(.10, .09, .043)); u0 = nx is not None and -1 <= (g - (nx - 5)) < 4
        if u0: pose = P(pose, fR=(.04, .42, .16), fL=(.05, -.05, .043), hL=(.5, .4, -.3), hR=(.4, -.5, -.4), cst=(8, 0, 12))
        T, S = sketch(F, pose, 0, 0, E_, 'smile' if g < SCO else 'grin')
    else:                                                                                       # grown up
        k = g - fin; T, S = sketch(fig('messi'), SKYPT if k > 2 else P(SKYPT, root=(0, 0, -.06), hL=(.4, .3, .2), hR=(.4, .3, .2)), 0, .0 + .12 * abs(math.sin(min(k, 9) * .35)) * (k < 9), PI, 'happy'); K, hh = .124, 1.9
    if d < 1: T = T.copy(); rows = np.linspace(1.15, -.15, H)[:, None]; T *= np.clip((d * 1.3 - .15 - (1 - rows)) * 14, 0, 1)[..., None].astype(f32)
    im = paste_ink(im, cam, B, T, S, .5 - .02, base, K); return im if a >= 1 else im0 * (1 - a) + im * a


def napkin(im, cam, B, g, sh=True):
    """the paper and what is on it"""
    q = np.array([(0, 0), (1, 0), (1, 1), (0, 1)], float); s_, z = cam.project(pts(B, q))
    if z.min() < .06 and z.max() < .06: return im
    if sh and z.min() > .06: c = Cel(W, H, ss=1); k = float(cam.scale(pt(B, .5, .5))); c.fill(s_ + np.array([.010, .016]) * k * B[3] / .3, '#3a2438', .38); im = comp.over(im, cv2.GaussianBlur(c.layer(), (0, 0), max(1., .006 * k * B[3] / .3)))
    im = comp.over(im, cam.warp_plane(_paper(), B[0], B[1], B[2], B[3], B[3], interp=cv2.INTER_AREA)); S = inked(g)
    if S:
        c = Cel(W, H); [strokes(c, cam, B, L, u, a) for L, u, a in S]; im = comp.over(im, c.layer())
    return story(im, cam, B, g)


# ------------------------------------------------------------------ the rooms
def _txt(im, t, x, y, size, col, ink=None):
    """sign lettering on a wall picture"""
    fo = h1._mt.ImageFont.truetype(h1._mt.BI, size); m = h1._mt.Image.fromarray((np.clip(im, 0, 1) * 255).astype(np.uint8)); h1._mt.ImageDraw.Draw(m).text((x, y), t, tuple(int(v * 255) for v in rgb(col)), font=fo, anchor='mm', stroke_width=6 if ink else 0, stroke_fill=tuple(int(v * 255) for v in rgb(ink)) if ink else None); return np.asarray(m).astype(f32) / 255


@functools.lru_cache(None)
def wall(kind):
    """a wall, 9 x 3.4 m, 200 pixels a metre"""
    w, h = 1800, 680; c = Cel(w, h); R_ = lambda x0, y0, x1, y1, col, a=1.: c.fill(np.array([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], float), col, a); R_(0, 0, w, h, '#f3dcb8'); R_(0, 0, w, 60, '#e2bd8c'); R_(0, 470, w, h, '#a5643e'); R_(0, 462, w, 478, '#6b3a26'); [R_(x, 486, x + 84, 664, '#b9754a') or R_(x + 6, 492, x + 78, 658, '#94552f') for x in range(8, w, 100)]
    if kind in ('court', 'side'):
        for x0, x1 in (((90, 760), (1040, 1710)) if kind == 'court' else ((240, 860), (940, 1560))):
            R_(x0 - 22, 92, x1 + 22, 452, '#6b3a26'); R_(x0 - 10, 104, x1 + 10, 440, '#fff3dc'); R_(x0, 114, x1, 430, '#ffd9a0'); R_(x0, 114, x1, 220, '#f7b98e'); R_(x0, 250, x1, 318, '#5f8f5a'); [c.fill(np.c_[x + 38 * np.cos(np.linspace(0, 6.3, 20)), 262 + 34 * np.sin(np.linspace(0, 6.3, 20))], '#4b7a4c') for x in range(x0 + 30, x1 - 10, 52)]; R_(x0, 312, x1, 430, '#c9603a'); L = lambda q, t=4: c.line(np.array(q, float), t, '#fff6ea', taper=(0, 0), press=0); L([(x0 + 70, 424), (x0 + 190, 322), (x1 - 190, 322), (x1 - 70, 424)]); L([(x0 + 128, 372), (x1 - 128, 372)], 3); c.fill(np.array([(x0 + 104, 352), (x1 - 104, 352), (x1 - 104, 380), (x0 + 104, 380)], float), '#3b3350', .55); L([(x0 + 104, 351), (x1 - 104, 351)], 6); R_((x0 + x1) / 2 - 7, 114, (x0 + x1) / 2 + 7, 430, '#fff3dc'); c.fill(np.array([(x0, 114), (x0 + 150, 114), (x0 + 40, 430), (x0, 430)], float), '#ffffff', .18)
    if kind == 'bar':
        R_(160, 120, 1100, 440, '#7a4528'); [R_(180, y, 1080, y + 10, '#4f2a1a') for y in (210, 310, 420)]; r = np.random.default_rng(2)
        for y in (210, 310, 420):
            for x in range(196, 1060, 34): hh = r.integers(44, 78); q = r.choice(['#3f7f5c', '#c9803a', '#b43a44', '#e7d9a8', '#5a6fae']); R_(x, y - hh, x + 22, y, q); R_(x + 7, y - hh - 14, x + 15, y - hh, q); R_(x + 3, y - hh + 6, x + 7, y - 6, '#ffffff', .4)
        R_(1260, 110, 1560, 680, '#6b3a26'); R_(1280, 130, 1540, 680, '#8d5433'); c.fill(np.c_[1410 + 62 * np.cos(np.linspace(0, 6.3, 30)), 260 + 62 * np.sin(np.linspace(0, 6.3, 30))], '#fff3dc')
    if kind == 'side2':
        for x, q in ((240, '#c9603a'), (620, '#3f7f5c'), (1000, '#33608f'), (1380, '#c9603a')): R_(x, 130, x + 230, 420, '#4f2a1a'); R_(x + 14, 144, x + 216, 406, '#fff3dc'); R_(x + 28, 158, x + 202, 392, q); c.fill(np.c_[x + 115 + 40 * np.cos(np.linspace(0, 6.3, 24)), 236 + 50 * np.sin(np.linspace(0, 6.3, 24))], '#ffe9b0'); c.line(np.array([(x + 115, 286), (x + 115, 370)], float), 12, '#ffe9b0', taper=(0, 0), press=0)
    im = np.ascontiguousarray(c.rgba()[..., :3]).astype(f32)
    if kind == 'court': im = _txt(_txt(im, 'TENNIS', 900, 200, 60, '#b43a2e'), 'CLUB', 900, 268, 60, '#b43a2e'); im = _txt(im, 'BARCELONA', 900, 322, 38, '#6b3a26')
    return im


@functools.lru_cache(None)
def floor():
    n = 900; y, x = np.mgrid[0:n, 0:n]; k = ((x // 50 + y // 50) % 2)[..., None]; r = np.random.default_rng(5); q = r.normal(0, .025, (18, 18)).repeat(50, 0).repeat(50, 1)[..., None]; im = rgb('#d98a5c') * k + rgb('#f2cfa0') * (1 - k) + q; g = (x % 50 < 2) | (y % 50 < 2); im[g] = rgb('#9a5a3c'); return im.astype(f32)


@functools.lru_cache(None)
def beams():
    """the ceiling: cream boards between dark beams"""
    n = 900; y, x = np.mgrid[0:n, 0:n]; im = np.ones((n, n, 3), f32) * rgb('#d9a878'); im[(y % 30) < 2] = rgb('#b98557'); b = (x % 150) < 30; im[b] = rgb('#7a4528'); im[(x % 150 >= 30) & (x % 150 < 42)] *= .80; return im.astype(f32)


@functools.lru_cache(None)
def gallery():
    """the wall of the auction room, 12 x 5 m"""
    w, h = 1800, 750; y, x = np.mgrid[0:h, 0:w].astype(f32); u = ((x // 30 + y // 30) % 2); im = rgb('#5b1e3a') * (1 + .05 * u[..., None]); k = np.exp(-((x - 900) / 250.) ** 2 - ((y - 500) / 190.) ** 2); im = im * (.42 + 1.25 * k[..., None]) + rgb('#ffcf8a') * (.16 * k[..., None]); im[640:] = rgb('#2b1524') * (.7 + .8 * k[640:, :, None]); im[636:646] = rgb('#c9963a') * .7; return im.astype(f32)


class Room(Arena):
    """things are laid on top of each other in the order in which they are put in; each with its own distance for the lens"""
    def __init__(s, cam, p, zf, ap):
        s.cam, s.f, s.zf, s.ap, s.items, s.mask, s.sd = cam, p, zf, ap, [], np.zeros((H, W), np.uint8), np.array([.25, .15]); s.im = np.zeros((H, W, 3), f32) + rgb('#3a2030')
        if cam.eye[0] > 50:
            s.im = comp.over(s.im, cam.warp_plane(gallery(), V(AX, -6, 4.95), V(0, 1, 0), V(0, 0, -1), 12., 5.)); s.im = h1.soft(s.im, s.r(float(cam.cam(V(AX, 0, 1.6))[2]))).astype(f32); return
        e = cam.eye; L = [(floor(), V(-4.5, -4.5, 0), V(1, 0, 0), V(0, 1, 0), 9., 9.)]
        L.append((beams(), V(-4.5, 4.5, 3.4), V(1, 0, 0), V(0, -1, 0), 9., 9.))
        for n, o, e1, ok in (('court', V(-4.2, -4.5, 3.4), V(0, 1, 0), cam.R[2, 0] < .6), ('bar', V(4.5, 4.5, 3.4), V(0, -1, 0), cam.R[2, 0] > -.6), ('side', V(-4.5, 4.5, 3.4), V(1, 0, 0), cam.R[2, 1] > -.6), ('side2', V(4.5, -4.5, 3.4), V(-1, 0, 0), cam.R[2, 1] < .6)):
            if ok: L.append((wall(n), o, e1, V(0, 0, -1), 9., 3.4))
        for t, o, a, b, mw, mh in L:
            if (V(*o) + a * mw / 2 + b * mh / 2 - e) @ cam.R[2] > 0 or t.shape[0] == 900: s.im = comp.over(s.im, cam.warp_plane(t, o, a, b, mw, mh, interp=cv2.INTER_AREA))
        s.im = h1.soft(s.im.astype(f32), max(2.2, s.r(4.5))); s.im = (s.im * np.array([1.0, .95, .90], f32)).astype(f32)
    def r(s, z): return min(26., s.ap * s.cam.f * abs(1 / max(z, .25) - 1 / s.zf))
    def put(s, L, z):
        """only the part of the picture that the thing covers, with room for its blur"""
        a = L[..., 3]; ys, xs = np.flatnonzero(a.any(1)), np.flatnonzero(a.any(0)); R = s.r(z); m = int(R * 3.2) + 9
        if not len(ys): return
        if s.im.dtype != f32: s.im = s.im.astype(f32)
        y0, y1, x0, x1 = (max(0, int(ys[0]) - m) // 8) * 8, min(H, int(ys[-1]) + m), (max(0, int(xs[0]) - m) // 8) * 8, min(W, int(xs[-1]) + m); y1, x1 = min(H, y0 + (y1 - y0 + 7) // 8 * 8), min(W, x0 + (x1 - x0 + 7) // 8 * 8); q = L[y0:y1, x0:x1].astype(f32)
        if R >= .7:
            if R < 5: q = cv2.GaussianBlur(q, (0, 0), R)
            else: n = 4 if R < 16 else 8; h_, w_ = q.shape[:2]; q = cv2.resize(cv2.GaussianBlur(cv2.resize(q, (w_ // n, h_ // n), interpolation=cv2.INTER_AREA), (0, 0), R / n), (w_, h_), interpolation=cv2.INTER_LINEAR)
        b = s.im[y0:y1, x0:x1]; s.im[y0:y1, x0:x1] = b * (1 - q[..., 3:4]) + q[..., :3]
    def mesh(s, m, at_, lw=.006, **k):
        z = float(s.cam.cam(np.asarray(at_, float))[2])
        if z < .2: return
        q_, z_ = s.cam.project(np.vstack([np.asarray(v[0], float) for v in m])); c = None
        if z_.min() > .1:                                                                       # a small sheet, only as big as the thing
            x0, y0 = max(0, int(q_[:, 0].min()) - 12), max(0, int(q_[:, 1].min()) - 12); x1, y1 = min(W, int(q_[:, 0].max()) + 12), min(H, int(q_[:, 1].max()) + 12)
            if x1 - x0 < 2 or y1 - y0 < 2: return
            c = Cel(x1 - x0, y1 - y0, x0, y0)
        c = c or Cel(W, H); pa._ink(c, m, V(0, 0, 0), s.cam, float(np.clip(s.cam.f / max(z, .3) * lw, 1., 5)), lit=(1., .97, .92), shade=(.76, .62, .72), near=.08, **k); s.put(c.layer(), z)
    def man(s, F, pose, x, y, z, h, **ex):
        F.pose(pose).place(x, y, z, h); return F.draw(s.cam, s.f, light=(.45, -.55, .70), rim=dict(dir=(-.6, .3, -.55), col='#ffd9a0', thr=.58, amt=.7), pal=dict(mul='#fff4e4', shmul='#cdb2c6'), expr=ex)
    def render(s, under=None): return s.im.astype(f32)


def _tube(x, y, z0, prof, col, n=20):
    """something turned on a lathe: [(height, radius)]"""
    a = np.linspace(0, 2 * PI, n + 1); M = []
    for (h0, r0), (h1_, r1) in zip(prof, prof[1:]): M += [(np.array([V(x + r0 * math.cos(a[i]), y + r0 * math.sin(a[i]), z0 + h0), V(x + r0 * math.cos(a[i + 1]), y + r0 * math.sin(a[i + 1]), z0 + h0), V(x + r1 * math.cos(a[i + 1]), y + r1 * math.sin(a[i + 1]), z0 + h1_), V(x + r1 * math.cos(a[i]), y + r1 * math.sin(a[i]), z0 + h1_)]), col, col, []) for i in range(n)]
    return M
def _disc(x, y, z, r, col, n=28): a = np.linspace(0, 2 * PI, n + 1)[:-1]; return [(np.c_[x + r * np.cos(a), y + r * np.sin(a), np.full(n, z)], col, col)]
RT = .58
@functools.lru_cache(None)
def table():
    a = np.linspace(0, 2 * PI, 49); rw = lambda i: RT + .03 + .035 * math.sin(a[i] * 12); M = []
    for i in range(48): p, q = (math.cos(a[i]), math.sin(a[i])), (math.cos(a[i + 1]), math.sin(a[i + 1])); M.append((np.array([V(p[0] * RT, p[1] * RT, TZ), V(q[0] * RT, q[1] * RT, TZ), V(q[0] * rw((i + 1) % 48), q[1] * rw((i + 1) % 48), TZ - .34), V(p[0] * rw(i), p[1] * rw(i), TZ - .34)]), '#fff6e8', '#d9c4d0', [2]))
    return M, _disc(0, 0, TZ, RT, '#fffaf0', 48)
def _chair(x, y, h):
    M = []; c, s_ = math.cos(h), math.sin(h); q = lambda u, v, z: V(x + u * c - v * s_, y + u * s_ + v * c, z)      # u = forward
    for v in (-.19, .19): pa._grid(M, q(-.24, v - .022, .0), q(-.24, v + .022, .0), q(-.30, v + .022, .98), q(-.30, v - .022, .98), '#8d5433', 1, 3)
    for z in (.62, .76, .90): pa._grid(M, q(-.285, -.19, z), q(-.285, .19, z), q(-.29, .19, z + .07), q(-.29, -.19, z + .07), '#a5643e', 2, 1)
    pa._grid(M, q(-.24, -.21, .46), q(.20, -.21, .46), q(.20, .21, .46), q(-.24, .21, .46), '#c98a5c', 1, 1); return M
SIDE = [(-2.9, -2.1, .4), (-2.7, 2.4, 2.0), (2.6, -2.6, 1.0), (2.7, 2.7, .2)]


def tray(o):
    M = _tube(o[0], o[1], o[2], [(0, .19), (.018, .205)], '#c9c7d6', 24) + _disc(o[0], o[1], o[2] + .004, .195, '#e9e8f2'); G = []
    for dx, dy in ((.07, .05), (-.07, -.03)): G += _tube(o[0] + dx, o[1] + dy, o[2] + .01, [(0, .030), (.075, .036)], '#e0762e', 12) + _tube(o[0] + dx, o[1] + dy, o[2] + .085, [(0, .036), (.045, .039)], '#dff1f6', 12)
    return M, G


# ------------------------------------------------------------------ what they do
MX = -.69
SIT = P(lead='root', root=(0, 0, -.235), pel=(2, 0, 0), wst=(4, 0, 0), cst=(4, 0, 0), nck=(2, 0, 0), hed=(0, 0, 0), hL=(.20, .62, -.34), hR=(.20, .62, -.34), eL=(1, -.3, -.6), eR=(1, -.3, -.6), gL='relax', gR='relax', fL=(.09, .25, .043), fR=(.09, .25, .043), kL=(.1, 1, .6), kR=(.1, 1, .6))
T_L, T_R = V(-.26, .30, TZ + .05), V(-.26, -.30, TZ + .05)
def guest(g):
    """pose and the two wrists (world): a hand that rests lies on the table"""
    if g < WHIP or g >= SAYS - 7:                                                                # STOP
        q = 1. if g < WHIP else ease(np.clip((g - SAYS + 7) / 6., 0, 1)); b = math.sin(g * .5) * .01; L = T_L * (1 - q) + V(-.14, .20 + b, .985) * q; return P(SIT, pel=(8 * q, 0, 0), cst=(6 + 4 * q, 0, 8 * q), nck=(-2, 0, 8 * q), hed=(-4 * q, 0, 14 * q), gL='splay' if q > .4 else 'relax', wL=(0, -50 * q, 0), eL=(1, -.2, -.9)), L, T_R + V(.06, .10, 0) * q
    if g < NAP1 + 6:                                                                            # asks for paper: writes in the air
        k = sm(ASK - 2, ASK + 6, g) * (1 - sm(ONLY - 2, ONLY + 6, g)); r = sm(NAP1 - 4, NAP1 + 4, g); w = np.array([0, .05 * math.sin(g * .9), .025 * math.cos(g * 1.8)]) * k; R_ = T_R * (1 - k) + (V(-.24, -.20, 1.16) + w) * k; L = T_L * (1 - r) + V(-.16, .22, .90) * r; return P(SIT, nck=(2, 0, 12 * max(k, r)), hed=(0, 0, 30 * max(k, r) + 4 * (1 - k)), gR='hold' if g > ASK - 2 else 'relax', gL='open' if r > .3 else 'relax', cst=(4 + 6 * r, 0, 4 * r)), L, R_
    if g < LIO:                                                                                 # writes
        q = sm(HE - 2, HE + 8, g); t = held(g); p = pt(TAB, *t) + away(g); R_ = p + V(-.115, -.055, .075); up = (tip(g) is None) * .012; L = pt(TAB, .16, .78) + V(-.10, .02, .04); u = sm(NAP1 + 6, NAP1 + 14, g); return P(SIT, pel=(2 + 5 * q, 0, 0), wst=(4 + 3 * q, 0, 0), cst=(6 + 2 * q, 0, -3 * q), nck=(8 + 10 * q, 0, 0), hed=(6 + 12 * q, 0, 14 * (1 - q)), eR=(1, -.3, -.6 + .36 * q), gR='hold', gL='flat'), V(-.16, .22, .90) * (1 - u) + L * u, (T_R * (1 - u) + (R_ + V(0, 0, up)) * u)
    w = math.sin(g * .12); return P(SIT, cst=(0, 0, 0), nck=(0, 0, -6), hed=(-2, 0, -14 + 5 * w), gL='relax', gR='relax'), T_L, T_R
def guest_face(g):
    if g < WHIP: return feel(g, (0, 'panic' if 0 else 'shocked'), (8, 'angry'), (NAP0 - 2, 'shocked'))
    return feel(g, (0, 'calm'), (ASK - 2, 'nervous'), (ONLY - 4, 'confused'), (NAP1 + 2, 'relieved'), (HE + 2, 'focused'), (CUT2, 'relieved'), (SAYS - 6, 'shocked'))


YS = P(POSES['contra'], hL=(.20, .10, -.90), hR=(.20, .10, -.90), cst=(-3, 0, 0))
LEAN = P(YS, root=(0, .02, -.02), pel=(24, 0, 0), wst=(14, 0, 0), cst=(12, 0, 6), nck=(-10, 0, 0), hed=(-14, 0, 0), gL='open', gR='relax', hR=(.25, -.25, -.85), eL=(1, -.2, -.6), fL=(.09, .06, .043), fR=(.09, -.05, .043))
HL = V(-.02, .10, TZ + .085)
def waiter(g):
    """pose, x, y, heading, right wrist (world) or None, tray, napkin in his hand"""
    if g < WHIP:
        b = math.sin(g * .5) * .006; q = 1 - .30 * sm(4, 12, g); return P(LEAN, nck=(-10, 0, 14), hed=(-14, 0, 24 - 14 * (1 - q) * 3)), -.02, .84, PI - .10, V(-.06, .21 + .12 * (1 - q) + b, TZ + .085 + .03 * (1 - q)), 0, 0
    if g < CUT1:
        k = sm(ASK - 4, ASK + 8, g); e = sm(NAP1 - 8, NAP1 + 1, g) * (1 - sm(NAP1 + 9, NAP1 + 17, g)); s_ = sm(ONLY - 8, ONLY - 2, g) * (1 - e) * (g < NAP1 + 4); x, y = .42 - .24 * k, 1.30 - .26 * k; w = math.sin(g * .15); p = P(YS, hL=(.62, .26, .04), eL=(1, -.3, -.8), gL='open', wL=(0, -70, 0), hR=(.22 - .1 * s_, .12 + .2 * s_, -.88 + .38 * s_), cst=(-3 + 12 * e + .8 * w, 0, 0), nck=(4, 0, -16 * k), hed=(-2 + 10 * s_ + 1.5 * w, 0, 6 * math.sin(g * .07) - 26 * k * (1 - s_)), gR='hold' if s_ > .5 or e > .2 else 'relax', pel=(8 * e, 0, 0)); return p, x, y, E_ * (1 - k) - 2.45 * k, (V(-.18, .30, .97) if e > .02 else None), 1, e if e > .02 else s_
    k = g - CUT2; a = sm(YET - 10, YET + 8, g); r = sm(CLEAN - 6, CLEAN + 9, g); w = math.sin(g * .16); x, y = .50 - .52 * a, 1.50 - .66 * a; p0 = P(YS, hR=(.18, .12, -.88), hL=(.20, .28, -.55), hed=(2, 0, 12 * math.sin(g * .10)), gL='open', root=(0, 0, .006 * math.sin(k * .6) * (1 - a))); p = mix_pose(p0, P(LEAN, nck=(-10, 0, 14), hed=(-14, 0, 24)), r); R_ = V(.10, .60, 1.0) * (1 - r) + V(-.06, .21, TZ + .085) * r; return p, x, y, PI - .10 - .5 * (1 - a), (R_ if r > .03 else None), 0, 0
def waiter_face(g):
    if g < WHIP: return feel(g, (0, 'surprised'), (10, 'confused'))
    return feel(g, (0, 'happy'), (DEC, 'smile'), (ASK + 4, 'calm'), (ONLY - 6, 'nervous'), (NAP1, 'smile'), (HE + 6, 'confused'), (CUT2, 'bored' if 'bored' in EM_ else 'calm'), (CLEAN - 4, 'smile'), (SAYS - 2, 'surprised'))
from duel.faces import EMOTIONS as EM_


# ------------------------------------------------------------------ the camera
NP = lambda g: NC; WP = lambda g: V(waiter(g)[1], waiter(g)[2], 0); MP = lambda g: V(MX, 0, 0); AP = lambda g: V(AX + .05, 0, 1.62)
EL = 83
K0 = [(0., 'N', (-.02, .30, .24), -8, 15, 2.55, 1600, .00, 'N', .004), (t_(NAP0), 'N', (.0, .26, .18), -2, 19, 2.25, 1620, .00, 'N', .004), (t_(WHIP), 'N', (.0, .25, .17), 0, 20, 2.15, 1620, .00, 'N', .004)]
K1 = [(t_(WHIP), 'W', (.0, .0, 1.34), 14, 2, 2.3, 1620, .00, 'W', .006), (t_(WAIT) + .15, 'W', (.0, .0, 1.28), 8, 2, 2.5, 1620, .00, 'W', .006),                 # you
      (t_(CLUB) + .45, 'W', (-.2, -.62, 1.18), -10, 5, 3.6, 1500, .00, 'W', .003), (t_(DEC) + .35, 'W', (-.3, -.66, 1.16), -16, 6, 3.6, 1520, .00, 'M', .003),       # the room
      (t_(PAP) - .05, 'M', (.3, .50, 1.00), -26, 8, 3.5, 1600, .00, 'M', .005), (t_(ONLY) + .1, 'M', (.3, .56, 1.02), -18, 8, 3.4, 1600, .00, 'M', .004),            # what he wants
      (t_(NAP1) + .35, 'M', (.35, .44, .98), -34, 12, 3.1, 1600, .00, 'N', .004),
      (t_(WRI) + .05, 'N', (.0, .0, .14), -66, 24, 1.9, 1600, .00, 'N', .002), (t_(TRASH) - .1, 'N', (.0, .0, .0), -100, 58, 1.0, 1600, .00, 'N', .002),            # round his shoulder
      (t_(BARC) - .1, 'N', (-.01, .0, .0), -174, 78, .55, 1600, .00, 'N', .003), (t_(T13) - .1, 'N', (-.01, .0, .0), -179, 79, .52, 1600, .00, 'N', .003), (t_(BOY) + .1, 'N', (-.02, .0, .0), -180, 80, .45, 1600, .00, 'N', .003),
      (t_(LIO) + .42, 'N', (-.004, .0, .0), -180, EL, .245, 1600, .00, 'N', .001), (t_(CUT1), 'N', (.0, .0, .0), -180, EL, .235, 1600, .00, 'N', .001)]
K2 = [(t_(CUT1), 'A', (.0, .0, .0), 0, 0, .235 * AK, 1600, .00, 'A', .001), (t_(CUT1) + .2, 'A', (.0, .0, .0), 0, 0, .26 * AK, 1600, .00, 'A', .001), (t_(IN24) + .1, 'A', (.0, .0, -.06), 10, 3, 2.9, 1600, .00, 'A', .003), (t_(SOLD) + .2, 'A', (.0, .0, -.06), 4, 2, 2.75, 1600, .00, 'A', .003), (t_(DOL) + .15, 'A', (.0, .0, -.04), -5, 1, 2.45, 1600, .00, 'A', .003),
      (t_(CUT2) - .08, 'A', (.0, .0, .0), 0, 0, .25 * AK, 1600, .00, 'A', .001), (t_(CUT2), 'A', (.0, .0, .0), 0, 0, .24 * AK, 1600, .00, 'A', .001)]
K3 = [(t_(CUT2), 'N', (.0, .0, .0), -180, EL, .24, 1600, .00, 'N', .001), (t_(CUT2) + .12, 'N', (.0, .0, .0), -180, EL - 1, .26, 1600, .00, 'N', .001), (t_(YET) - .10, 'N', (.06, .10, .10), -142, 42, 1.45, 1600, .00, 'N', .003), (t_(CLEAN) - .05, 'N', (.0, .24, .26), -62, 20, 2.2, 1600, .00, 'N', .003), (t_(SAYS) - .25, 'N', (-.02, .30, .25), -16, 15, 2.65, 1600, .00, 'N', .004), (N / 24., 'N', (-.02, .30, .24), -8, 15, 2.55, 1600, .00, 'N', .004)]
TT = Track(K0, dict(N=NP), seed=2), Track(K1, dict(N=NP, W=WP, M=MP), seed=2, calm=.6), Track(K2, dict(A=AP), seed=3, calm=0.), Track(K3, dict(N=NP), seed=2, calm=.6)
F_.takes((-999, TT[0], 0), (WHIP, TT[1], 0), (CUT1, TT[2], 0, 'cut'), (CUT2, TT[3], 0, 'cut')); look = F_.look


# ------------------------------------------------------------------ one picture
_hd = fh.draw
def _head(char, hi, roi, D): return np.zeros((int(roi[3] - roi[1]), int(roi[2] - roi[0]), 4), f32) if HIDE[0] and char == 'guest' else _hd(char, hi, roi, D)
fh.draw = _head; 


def arms(s, F, L, body=0.):
    """only the part of a figure that lies over the table: forearms and hands"""
    cam, k = s.cam, F.sk; m = np.zeros((H, W), np.uint8)
    for q in 'LR':
        a, b = k.el[q], k.wr[q]; d = (b - a) / (np.linalg.norm(b - a) + 1e-6)
        for p0, p1, r in ((a + d * (.0 if a[2] > TZ - .04 else .03), b, .062), (b, b + d * .17, .095)) + (((k.sh[q], a, .075),) if body > 0 and a[2] > TZ - .04 else ()):
            z = cam.cam(np.array([p0, p1]))[:, 2]
            if z.min() > .15: o = px(cam, p0), px(cam, p1); cv2.line(m, tuple(int(v) for v in o[0]), tuple(int(v) for v in o[1]), 255, max(2, int(2 * r * cam.f / z.min())), cv2.LINE_AA)
    if body >= 1:                                                                                # his chest and head, where they stand over the table
        up = k.neck - k.pel; a = k.pel + up * np.clip((TZ + .24 - k.pel[2]) / max(.1, up[2]), 0, 1)
        for p0, p1, r in ((a, k.neck, .17), (k.head - V(0, 0, .05), k.head + V(0, 0, .06), .19)):
            if cam.cam(np.array([p0, p1]))[:, 2].min() > .3: o = px(cam, p0), px(cam, p1); cv2.line(m, tuple(int(v) for v in o[0]), tuple(int(v) for v in o[1]), 255, max(2, int(2 * r * cam.f / cam.cam(np.array([p0, p1]))[:, 2].min())), cv2.LINE_AA)
    c = Cel(W, H, ss=1); q, z = cam.project(table()[1][0][0]); z.min() > .1 and (c.fill(q, '#ffffff'), c.line(np.vstack([q, q[:1]]), 16, '#ffffff', taper=(0, 0), press=0)); t = c.layer()[..., 3]; return L * ((m.astype(f32) / 255) * t)[..., None]


def pen(s, a, b, k=1.):
    c = Cel(W, H); q, z = s.cam.project(np.array([a, b]))
    if z.min() < .1: return
    w = float(s.cam.scale(a)) * .0075; c.line(q, w * 2 + 6, INK_, taper=(.1, 0), press=0); c.line(q, w * 2, '#2c5fe0', taper=(.16, 0), press=0); m = q[0] + (q[1] - q[0]) * .62; c.line(np.array([m, q[1]]), w * 2, '#ffffff', taper=(0, 0), press=0); s.put(c.layer(), float(z.mean()))


def on_table(s, g):
    """cup, plate, glass"""
    x, y = .30, -.26; M = _tube(x, y, TZ, [(.002, .05), (.012, .085)], '#fffaf0') + _disc(x, y, TZ + .004, .05, '#f3e6da'); M += _tube(x, y, TZ + .01, [(0, .026), (.05, .042), (.062, .043)], '#fffaf0') + _disc(x, y, TZ + .066, .040, '#5a3424'); s.mesh(M, V(x, y, TZ + .03), .004)
    x, y = .26, .30; s.mesh(_tube(x, y, TZ, [(.001, .032), (.10, .040)], '#cfe9f2') + _disc(x, y, TZ + .07, .037, '#eaf7fb'), V(x, y, TZ + .05), .004)
    x, y = .06, -.42; r = np.random.default_rng(4); M = []
    for i in range(16): a = r.normal(0, 1, 3); a /= np.linalg.norm(a); b = np.cross(a, r.normal(0, 1, 3)); b /= np.linalg.norm(b); e = np.cross(a, b); o = V(x, y, TZ + .036) + a * .026 * [1, 1, .8]; M.append((np.array([o + b * .024, o + e * .022, o - b * .024, o - e * .020]), '#fffdf6', '#e6d9e0'))
    s.mesh(M, V(x, y, TZ + .03), .004)


def bidders(s, g):
    """people who want to buy it, from behind"""
    cam = s.cam; c = Cel(W, H); t = g - IN24 + 6; B_ = [(-.52, 1.15, 1.10, 3), (-.06, 1.0, 1.03, 8), (.40, 1.15, 1.12, 14), (.82, 1.05, 1.06, 1), (-.95, 1.2, 1.05, 10)]
    for y, x, z, d in B_:
        o = V(AX + x, y, z); q = px(cam, o); k = float(cam.scale(o)); a = np.linspace(0, 2 * PI, 40); e = lambda cx, cy, rx, ry: np.c_[q[0] + (cx + rx * np.cos(a)) * k, q[1] + (cy + ry * np.sin(a)) * k]; col, hi = '#2a1730', '#8a4a66'
        up = out(np.clip((t - d) / 6., 0, 1), 2.) * (1 - sm(DOL + 2, DOL + 10, g))
        if up > .02:                                                                            # a paddle
            h_ = np.array([q[0] + .20 * k, q[1] + (.16 - .42 * up) * k]); c.line(np.array([[q[0] + .17 * k, q[1] + .30 * k], h_]), .075 * k, col, taper=(0, 0), press=0); c.line(np.array([h_, h_ - [0, .10 * k]]), .020 * k, '#c9963a', taper=(0, 0), press=0); p = h_ - [0, .19 * k]; c.fill(np.c_[p[0] + .105 * k * np.cos(a), p[1] + .105 * k * np.sin(a)], INK_); c.fill(np.c_[p[0] + .093 * k * np.cos(a), p[1] + .093 * k * np.sin(a)], '#fff3dc'); PAD.append((p, k, d))
        for dx, col_ in ((-.012, hi), (0, col)): c.fill(e(dx, .42, .245, .24), col_); c.fill(e(dx, 0, .088, .118), col_); c.fill(e(dx, .14, .05, .08), col_)
    s.put(c.layer(), float(cam.cam(V(AX + 1.5, 0, 1))[2])); return
PAD = []


def picture(f):
    i, g = F_.where(f); p = int(math.floor(g / 2.) * 2); cam, zf, ap = look(f); NIGHT[0] = False; s = Room(cam, p, zf if i != 2 else max(.3, AX * 0 + cam.eye[0] - AX), ap); PAD.clear()
    if i == 2:                                                                                  # the auction
        B = WAL; e = .085; x = AX + .03; q = NS * AK / 2; M = []; zc = 1.62; d0 = float(cam.eye[0] - AX)
        for a, col in ((q + .30, '#8a5f1c'), (q + .265, '#f0bf4a'), (q + .17, '#b8852a'), (q + .145, '#1f1424')): M.append((np.array([V(x + (q + .3 - a) * .02, -a, zc - a), V(x + (q + .3 - a) * .02, a, zc - a), V(x + (q + .3 - a) * .02, a, zc + a), V(x + (q + .3 - a) * .02, -a, zc + a)]), col, col))
        d0 > .9 and s.mesh(M, V(AX, 0, zc), .005); c = Cel(W, H); sh = lambda y, z: px(cam, V(x + .01, y, z))
        if d0 > .9: [c.fill(np.array([sh(y0, zc + q + .16 + .09), sh(y1, zc + q + .16 + .09), sh(y1 - .05, zc + q + .16 + .06), sh(y0 - .05, zc + q + .16 + .06)]), '#fff3c4', .7) for y0, y1 in ((-.5, -.1), (.0, .12))]; pl = [sh(-.16, zc - q - .40), sh(.16, zc - q - .40), sh(.16, zc - q - .48), sh(-.16, zc - q - .48)]; c.fill(np.array(pl), '#f0bf4a'); s.put(c.layer(), d0)
        elif d0 <= .9: s.im[:] = rgb('#1f1424')
        s.im = napkin(s.im, cam, B, g, d0 > .9).astype(f32)
        if g >= CUT1 + 8 and d0 > 1.9: bidders(s, g)
        im = s.render(); cone = sm(1.2, 2.4, d0)
        if cone > 0: im = comp.glow(im, *px(cam, V(AX, 0, zc)), 760, '#ffd68a', .20 * cone)
        for q_, k, d in PAD: im = word(im, str(12 + d * 7), q_[0], q_[1] + 2, .085 * k, INK_, '#fff3dc', 0)
    else:
        F, Y = fig('guest'), fig('waiter'); gp, gl, gr = guest(p); BK = .62 * sm(LOOKS - 4, BUT + 2, g) * (g < CUT1); mx = MX - BK; gp = P(gp, sL=1 + 1.15 * BK, sR=1 + 1.15 * BK, fL=(.09, .25 - .6 * BK, .043), fR=(.09, .25 - .6 * BK, .043)) if BK > 0 else gp; gp = reach(F, gp, mx, 0, 0, E_, L=gl, R=gr); sk_ = Skel(F.body, gp, mx, 0, 0, E_); zm = float(cam.cam(V(MX, 0, .9))[2]); zh = float(cam.cam(sk_.head)[2]); k_ = sm(.42, .62, zh); HIDE[0] = k_ < 1; gone = LIO <= g < CUT1 or CUT2 <= g < CUT2 + 4; GL_ = s.man(F, gp, mx, 0, 0, E_, **guest_face(p)) if k_ >= 1 else None; fr_ = zm > float(cam.cam(V(0, 0, .9))[2]) + .25; HIDE[1:] = [True, fr_ and k_ >= 1]; GA = NONE if gone and k_ < 1 else s.man(F, gp, mx, 0, 0, E_, **guest_face(p)); HIDE[1:] = [False, False]; ga = GA if gone and k_ < 1 else arms(s, F, GA); HIDE[0] = False
        if 0 < k_ < 1: GF = s.man(F, gp, mx, 0, 0, E_, **guest_face(p))
        wr = sk_.wr['R'].copy(); gt = arms(s, F, GA, .5 if fr_ else 1.) if k_ >= 1 else ga
        wp, wx, wy, wh, wR, tr, nh = waiter(p)
        for x, y, h in SIDE:
            if not (BUT + 6 <= g < CUT1) and float(cam.cam(V(x, y, .8))[2]) > 1.0: s.mesh([(m[0] + V(x, y, 0), *m[1:]) for m in table()[0] + table()[1]], V(x, y, .7), .006); s.mesh(_chair(x - .75 * math.cos(h), y - .75 * math.sin(h), h), V(x - .75 * math.cos(h), y - .75 * math.sin(h), .6), .006)
        ch = _chair(MX - .02, 0, 0.); cz = V(MX - .25, 0, .7); near_w = cam.eye[1] > .2 and 0
        if k_ >= 1: float(cam.cam(cz)[2]) > .4 and s.mesh(ch, cz, .005); s.put(GL_, zm)
        elif k_ > 0: s.put(GF * k_, max(.3, zm))
        behind = float(cam.cam(V(wx, wy, 1.))[2]) > float(cam.cam(V(0, 0, 1.))[2]) + .30                                                                # seen from his side the waiter stands beyond the table
        WL = []
        def draw_waiter():
            a = [px(cam, V(wx + dx, wy + dy, z)) for dx in (-.45, .45) for dy in (-.45, .45) for z in (.0, .9, 1.9) if cam.cam(V(wx + dx, wy + dy, z))[2] > .15]
            if not a or max(q[0] for q in a) < -60 or min(q[0] for q in a) > W + 60 or max(q[1] for q in a) < -60 or min(q[1] for q in a) > H + 60: return          # he is outside the picture
            q = reach(Y, to_root(wp), wx, wy, 0, wh, **{'R' if i == 1 else 'L': wR}) if wR is not None else wp; L = s.man(Y, q, wx, wy, 0, wh, **waiter_face(p)); z = float(cam.cam(V(wx, wy, 1.))[2])
            if z > .4:
                s.put(L, z)
                if behind: HIDE[1] = True; WL.extend((s.man(Y, q, wx, wy, 0, wh, **waiter_face(p)), z)); HIDE[1] = False
                if tr: o = Y.sk.wr['L'] + V(.02, 0, .085); a, b = tray(o); s.mesh(a, o, .005); s.mesh(b, o, .004)
                if nh: o = Y.sk.wr['R'] + unit_(Y.sk.wr['R'] - Y.sk.el['R']) * .15; e1, e2 = unit_(V(cam.R[0, 0], cam.R[0, 1], -.15)), V(.10, .05, -.98); s.put(cam.warp_plane(_paper(), o - e1 * .09 - e2 * .02, e1, unit_(e2), .18, .18, interp=cv2.INTER_AREA), z - .1); c = Cel(W, H); qq = np.array([px(cam, o - e1 * .09 - e2 * .02 + e1 * .18 * u + unit_(e2) * .18 * v) for u, v in ((0, 0), (1, 0), (1, 1), (0, 1), (0, 0))]); c.line(qq, 3.5, INK_, taper=(0, 0), press=0); s.put(c.layer(), z - .1)
        if behind: draw_waiter()
        T0, T1 = table(); cf = float(cam.cam(V(0, 0, TZ))[2]); cam.eye[2] < 3 and s.mesh(T0, V(0, 0, .6), .005); s.mesh(T1, V(0, 0, TZ) if cf > .25 else NC, .004)
        if g < WHIP or g >= NAP1 + 9: lay = 1.
        else: lay = 0
        far_ = [1]; on_table(s, g)
        if lay: s.im = napkin(s.im, cam, TAB, g).astype(f32)
        q = float(cam.cam(wr)[2])
        if q > .15 and (g < LIO or g > CUT2 + 4): s.put(gt, q)
        if 0 < k_ < 1: s.put(arms(s, F, GF, 1.) * k_, max(.3, zh))
        if WHIP <= g < LIO - 2 and g >= ASK - 2 and (cam.cam(wr)[2] > .2):
            t = tip(p); a = pt(TAB, *held(p)) + away(p) + V(0, 0, .002 if t is not None else .014) if g > NAP1 + 13 else wr + V(.15, .01, -.03); pen(s, a, a + V(-.085, -.045, .125) if g > NAP1 + 13 else wr + V(.05, -.03, .10))
        if not behind: draw_waiter()
        elif WL: s.put(arms(s, Y, WL[0], 1.), WL[1])
        im = s.render(); im = comp.glow(im, 820, 120, 900, '#ffd9a0', .10)
    # signs
    if 4 <= g < WHIP - 3 and i == 0: o = px(cam, pt(TAB, .86, .25)); im = arrow(im, np.array([120., 620.]), o + [-10, -16], g - 4, None, RED, -.20)
    t = g - WAIT + 2
    if t >= 0 and g < CLUB + 10 and i == 1: o = px(cam, WP(g) + V(0, 0, 1.78)); im = arrow(im, np.array([330., 400.]), o + [-60, 10], t, 'YOU', BLUE, -.18, 130, dy=-60)
    if DEC - 1 <= g < ASK - 1: im = pop(im, 'DEC 2000', W / 2, 260, 170, g - DEC + 1, YEL, -3, fade=ASK - 7 - DEC)
    if PAP <= g < ONLY - 2: im = pop(im, 'PAPER?', W / 2 - 60, 290, 170, g - PAP, '#ffffff', -4, fade=ONLY - 8 - PAP)
    if NAP1 - 1 <= g < HE + 3: im = pop(im, 'NAPKIN!', W / 2, 270, 160, g - NAP1 + 1, YEL, -4, fade=HE - 3 - NAP1)
    t = g - TRASH
    if 0 <= t and g < BUT + 2: o = px(cam, pt(TAB, .40, .30)); im = arrow(im, np.array([330., 430.]), o, t, 'TRASH?', RED, -.16, 150, dy=-66)
    if T13 <= g < LIO - 2: im = pop(im, '13 YEARS OLD', W / 2, 250, 128, g - T13, YEL, -3, fade=LIO - 8 - T13)
    if LIO - 1 <= g < SCO - 3: im = pop(im, 'MESSI', W / 2, 330, 250, g - LIO + 1, YEL, -4, fade=SCO - 9 - LIO)
    if G672 - 2 <= g < CUT1: im = pop(im, '672 GOALS', W / 2, 225, 150, g - G672 + 2, YEL, -3)
    if i == 2:
        t = g - IN24
        if t >= 0 and g < SOLD - 1: im = pop(im, '2024', W / 2, 260, 230, t, '#ffffff', -3, fade=SOLD - 7 - IN24)
        t = g - SOLD
        if t >= 0 and g < CUT2 - 9: v = 380000 + 585000 * ease(np.clip(t / float(MIL - SOLD), 0, 1)); im = pop(im, f'${int(v / 5000) * 5000:,}', W / 2, 260, 176, t, YEL, 0)
        t = g - DOL
        if t >= 0 and g < CUT2 - 9: o = px(cam, V(AX, 0, 1.62)); im = pop(im, 'SOLD', o[0] + 30, o[1] + 60, 250, t, RED, -12)
    if i == 3 and CUT2 + 12 <= g < CLEAN - 8: o = px(cam, pt(TAB, .5, .1)); im = arrow(im, np.array([760., 400.]), np.array([float(np.clip(o[0], 120, 960)), float(np.clip(o[1], 480, 1180))]), g - CUT2 - 12, '$965,000', RED, .16, 120, dy=-58)
    im = shot_move(im, f, .5 + hit_(g, TRASH, 4) + hit_(g, DOL, 12) + hit_(g, G672, 6), 1.03, seed=8); return F_.smear(captions(im, f), f, cam)
def unit_(v): v = np.asarray(v, float); return v / (np.linalg.norm(v) + 1e-9)


if __name__ == '__main__':
    from duel import napkin as me
    me.F_.run(me.picture, [(k, getattr(me, k)) for k in 'NAP0 WHIP WAIT CLUB DEC ASK PAP ONLY NAP1 HE WRI LOOKS TRASH BUT BARC SIGN T13 BOY LIO SCO G672 FORT CUT1 IN24 SOLD MIL DOL CUT2 YET CLEAN SAYS N'.split()])
