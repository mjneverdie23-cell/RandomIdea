"""Real faces for the four real players: Ronaldo, Messi, Haaland and Mbappe.  Import it once and every film, kit and emotion uses them.
Each one is measured from the eye line (y = 0) to the chin (y = -1): head outline, how high skull, nose and mouth sit, eyes, brows, nose, lips, ears, hair, beard.
  python -m duel.likeness card WHO | angles | kits | emotions WHO | test [WHO ...] | turn          -> out/real_faces"""
import os, sys, copy
from duel import arena, faces as fc, ronaldo as rn, players as pl
from duel.faces import *
from jj.head3 import Head
from jj.fig_head import C
from jj.fig_body import MATS, SPEC
fp = rn.fp
_U, _TH, _A = fc._U, fc._TH, fc._A

# ------------------------------------------------------------------ who looks like what
# head: a = half width of the head by height, f = how far the face stands forward, ear = (x, top, bottom, z), nose = (half width, bridge, tip, base, how far out)
# warp: drawing height -> real height (0 = eye line).  A lower skull, a shorter nose, a longer chin
# eye: x = middle, w / h = size, lift, slant (+ outer corner up), press / slope = a straight heavy upper lid
# brow: (x, y, half thickness) from the nose outwards.  nose: half widths of bridge, tip and nostrils.  mouth: width, lift, upper / lower lip, corners
def _traced(warp, a, f, head, wide=1., **k):
    """a head measured on photographs: heights are real ones (0 = eye line, -1 = chin); above the forehead a round skull"""
    ky, kv = np.array(warp).T; inv = lambda y: float(np.interp(y, kv, ky)); b = [(-1.0, .05), (-.9, .10), (-.72, .22), (-.5, .48), (-.2, .74), (.1, .88), (.35, .91), (.5, .90)]
    def tab(q, conv=True):
        L = [(inv(y) if conv else y, v) for y, v in q]; y0, v0 = L[-1]; return L + [(float(y), float(max(.05, v0 * (1 - ((y - y0) / (1.0 - y0)) ** 2.08) ** (1 / 2.08)))) for y in np.r_[np.linspace(y0, .92, 9)[1:], .95, .97, .985, 1.]]
    return dict(head=dict(head, a=tab([(y, v * wide) for y, v in a]), f=tab(f), b=tab(b, False)), warp=warp, soft=True, traced=True, chin='round', stubble=0., **{**dict(hollow=0., ruddy=0.), **k})


REAL = dict(
    ronaldo=dict(
        head=dict(a=[(-1.0, .26), (-.96, .355), (-.86, .455), (-.72, .540), (-.56, .588), (-.36, .612), (-.12, .640), (.12, .640), (.35, .635), (.6, .610), (.8, .51), (.93, .33), (1., .05)], nose=(.125, -.03, -.42, -.48, .190), ear=(.628, .06, -.46, -.10), cheek=.040, socket=.045, p=2.35),
        warp=[(-1., -1.), (-.665, -.615), (-.48, -.405), (0, 0), (.35, .34), (1., .87)], flare=.92,
        eye=dict(x=.292, w=.80, h=.88, lift=-.004, slant=.03, press=.050, slope=.004, iris=.86, lash=.80, flick=.2), brow=[(.098, .096, .033), (.200, .134, .042), (.330, .176, .036), (.420, .176, .024), (.520, .112, .006)], socket=.62,
        nose=dict(bridge=.050, tip=.066, wing=.138, ball=.8), mouth=dict(w=1.28, lift=0., up=.034, lo=.046, corner=-.002, col='#b9665a', k=.42), hollow=.70, chin='square', folds=.55, stubble=.10, soft=True, ruddy=0.),
    messi=dict(
        head=dict(a=[(-1.0, .17), (-.96, .26), (-.86, .375), (-.72, .465), (-.56, .520), (-.36, .553), (-.12, .578), (.12, .585), (.35, .588), (.6, .570), (.8, .48), (.93, .31), (1., .05)], nose=(.13, -.03, -.45, -.505, .215), ear=(.560, .14, -.42, -.08), cheek=.022, socket=.045, p=2.2),
        warp=[(-1., -1.), (-.665, -.615), (-.505, -.430), (0, 0), (.35, .345), (1., .90)], flare=1.32,
        eye=dict(x=.252, w=.70, h=.76, lift=.002, slant=-.02, press=.034, slope=-.004, iris=.80, lash=.70, flick=.0), brow=[(.098, .098, .020), (.190, .124, .027), (.310, .136, .024), (.400, .118, .017), (.470, .076, .005)], socket=.50,
        nose=dict(bridge=.046, tip=.076, wing=.140, ball=1.), mouth=dict(w=.98, lift=-.004, up=.018, lo=.036, corner=0., col='#d0766c', k=.55), hollow=.0, chin='round', folds=.5, stubble=0., soft=True, ruddy=0.),
    haaland=_traced(
        warp=[(-1., -1.), (-.665, -.605), (-.485, -.385), (0, 0), (.35, .36), (1., .945)],
        a=[(-1.0, .20), (-.97, .305), (-.92, .390), (-.85, .472), (-.78, .518), (-.7, .535), (-.55, .560), (-.35, .590), (-.1, .625), (.1, .640), (.3, .648), (.5, .640)],
        f=[(-1.0, .68), (-.95, .76), (-.85, .79), (-.7, .785), (-.5, .775), (-.3, .755), (-.06, .725), (.06, .750), (.2, .835), (.4, .80), (.5, .775)],
        wide=1.05, head=dict(nose=(.19, -.04, -.345, -.485, .205), ear=(.648, .07, -.44, -.10), cheek=.034, socket=.060, p=2.45), flare=1.10, lips=1.7,
        eye=dict(x=.292, w=.82, h=.78, lift=.004, slant=-.05, press=.026, slope=-.008, iris=1.06, lash=.46, flick=0.), brow=[(.100, .110, .008), (.195, .130, .021), (.315, .150, .024), (.425, .150, .018), (.520, .112, .005)], socket=1.,
        nose=dict(bridge=.064, tip=.130, wing=.206, ball=1.25), mouth=dict(w=1.72, lift=.0, up=.060, lo=.092, corner=.006, col='#c9605a', k=.50), folds=.55, ruddy=.65, hollow=.80, beam=.62, lid=.85),
    mbappe=_traced(
        warp=[(-1., -1.), (-.665, -.575), (-.475, -.385), (0, 0), (.35, .36), (1., 1.0)],
        a=[(-1.0, .17), (-.97, .265), (-.92, .350), (-.85, .432), (-.78, .486), (-.7, .528), (-.6, .563), (-.5, .583), (-.35, .615), (-.1, .642), (.1, .655), (.3, .665), (.5, .655)],
        f=[(-1.0, .62), (-.95, .70), (-.85, .75), (-.7, .775), (-.5, .775), (-.3, .755), (-.06, .735), (.06, .750), (.2, .81), (.4, .82), (.5, .80)],
        wide=1.09, head=dict(nose=(.19, -.05, -.335, -.475, .170), ear=(.705, .03, -.44, -.10), cheek=.040, socket=.035, p=2.25), flare=1.30, lips=1.4,
        eye=dict(x=.306, w=.82, h=.96, lift=.0, slant=.02, press=.034, slope=.0, iris=1.32, lash=.80, flick=.1), brow=[(.088, .146, .012), (.170, .158, .035), (.300, .176, .041), (.410, .178, .034), (.505, .120, .008)], socket=.70,
        nose=dict(bridge=.060, tip=.108, wing=.188, ball=1.1), mouth=dict(w=1.80, lift=.0, up=.068, lo=.090, corner=.006, col='#b9706c', k=.55), folds=.50, lid=.9))


BIG = 1.09            # the narrower heads drawn a little larger, growing from the neck


class RealHead(Head):
    """a head with its own heights, lips, ears"""
    def __init__(s, me):
        s.me = me; s.ky, s.kv = np.array(me['warp']).T; s.lp = me.get('lips', 1.); super().__init__(**me['head'])
        if me.get('traced'):                                                                   # the crown stays round
            q = np.clip((s.yy - .55) / .12, 0, 1); s.A, s.F, s.B = (v * (1 - q) + np.interp(s.yy, *np.array(s.k[n]).T) * q for v, n in ((s.A, 'a'), (s.F, 'f'), (s.B, 'b')))
    def P3(s, Q): Q = np.array(Q, float); y = Q[..., 1]; Q[..., 1] = np.interp(y, s.ky, s.kv) + np.where(y > 1, y - 1, 0) + np.where(y < -1, y + 1, 0); Q = Q * BIG; Q[..., 1] += (BIG - 1) * .85; return super().P3(Q)
    def _mid(s, x, y):
        g = lambda y0, sy, sx, k: k * np.exp(-((y - y0) / sy) ** 2) * np.exp(-(x / sx) ** 2); q = s.lp
        return g(-.585, .050, .19, .036 * q) + g(-.715, .046, .17, .034 * q) - g(-.650, .018, .18, .012 * q) - g(-.805, .045, .2, .030) + g(-.925, .07, .24, .034) + g(.17, .08, .42, .024) - g(.05, .07, .16, .035)
    def _mesh(s, y0, y1, half, *a, **k):
        if half or y0 > -.4 or s.R[2, 2] > -.1: return super()._mesh(y0, y1, half, *a, **k)
        M = super()._mesh(-.84, y1, half, *a, **k); q = np.clip((-.18 - M[..., 1]) / .60, 0, 1); M[..., 0] *= 1 - .46 * q; M[..., 2] *= 1 - .30 * q; return M          # from behind the skull runs down into the neck
    def ear(s, side=1):
        ex, t, b, z = s.k['ear']; fl = s.me['flare']; h = t - b; out = [(.0, b + .02), (.015, b - .035), (.055, b - .030), (.085, b + .05), (.105, b + .30 * h), (.150, b + .60 * h), (.165, t - .10 * h), (.140, t + .02), (.085, t + .045), (.030, t + .01), (.0, t - .14)]
        inn = [(.045, t - .10), (.085, t - .035), (.125, t - .06), (.130, t - .16), (.100, b + .52 * h), (.070, b + .28 * h)]; in2 = [(.035, t - .24), (.085, t - .17), (.080, t - .30), (.045, b + .36 * h), (.060, b + .22 * h)]
        bk = float(np.clip((-.35 - s.R[2, 2]) / .2, 0, 1)); fx, fz = fl + (1.45 - fl) * bk, (1.75 - .55 * fl) * (1 - bk) + .10 * bk; Q = lambda L: s.P3(np.array([(side * (ex + u * fx), v, z - u * fz) for u, v in L])); return dict(outer=spl(Q(out), n=6), inner=spl(Q(inn), n=6), tragus=spl(Q(in2), n=6), vis=float((s.R @ np.array([side * .84, 0, -.35 + .62]))[2]))


for n_, q_ in dict(haaland=1.09, mbappe=1.13).items(): fp.CHAR_BODY[n_]['neck'] = q_
for n_, me_ in REAL.items(): fh.PROP[n_] = me_['head']; fh._heads[n_] = RealHead(me_)


class _At:
    """the face with one feature moved and resized: what is drawn for the usual face lands where this player has it"""
    def __init__(s, H, fx): s.__dict__.update(H=H, fx=fx)
    def __getattr__(s, n): return getattr(s.H, n)
    def P(s, xy, dz=0.): xy = np.asarray(xy, float); return s.H.P(np.stack(s.fx(xy[..., 0], xy[..., 1]), -1), dz)
    def facing(s, x, y): x, y = s.fx(np.float64(x), np.float64(y)); return s.H.facing(float(x), float(y))


def eyes_at(H, E, tall=True):
    sx = lambda x: np.sign(x) * np.maximum(E['x'] + (np.abs(x) - .338) * E['w'], .02)
    return _At(H, lambda x, y: (sx(x), (y * E['h'] + E['lift'] + E['slant'] * (np.abs(x) - .338)) if tall else y))


# ------------------------------------------------------------------ hair
def _spikes(row, r, d, curl, bulge, pr): return [C(t, y, L * (.92 + .16 * r.random()), w, (d[0] + .30 * math.sin(t), d[1], d[2] * math.cos(t)), curl, bulge, r.normal(0, .05), pr) for t, y, L, w in row]
def hair_ronaldo(r):
    """short on top, gelled up and to one side into a ridge; the sides cut to the skin"""
    front = [(t, .585 + .035 * math.cos(t * 1.4), .47 - .17 * abs(t - .20), .20) for t in np.linspace(-.90, .90, 10)]; mid = [(t, .80, .40, .24) for t in np.linspace(-1.2, 1.2, 8)]; top = [(t, .93, .26, .30) for t in np.linspace(0, 2 * PI, 9)[:-1] + .2]
    return _spikes(front, r, (.30, 1., .26), (.12, -.03, -.10), .14, 2) + _spikes(mid, r, (.30, .95, .0), (.10, -.05, -.05), .16, 1) + _spikes(top, r, (.28, .66, -.16), (.06, -.06, -.06), .16, 1)
def hair_messi(r):
    """thick on top, brushed up and across; short sides"""
    front = [(t, .585 + .03 * math.cos(t * 1.4), .52 - .17 * abs(t - .15), .24) for t in np.linspace(-.90, .90, 9)]; mid = [(t, .80, .48, .30) for t in np.linspace(-1.15, 1.15, 6)]; top = [(t, .93, .30, .36) for t in np.linspace(0, 2 * PI, 8)[:-1] + .2]
    return _spikes(front, r, (.36, .98, .26), (.24, -.12, -.10), .20, 2) + _spikes(mid, r, (.36, .90, -.05), (.18, -.12, -.10), .22, 1) + _spikes(top, r, (.30, .55, -.25), (.10, -.12, -.10), .22, 1)
def hair_haaland(r): return []
def hair_mbappe(r): return []


fh.GEN.update(ronaldo=hair_ronaldo, messi=hair_messi, haaland=hair_haaland, mbappe=hair_mbappe)
fh.HAIR.update(ronaldo=('#5f4a42', '#2a1f22', '#171015', '#0b0709'), messi=('#8a5f48', '#472d23', '#2a1a16', '#160c0a'), haaland=('#fff3cb', '#e5c987', '#b39556', '#6b5029'), mbappe=('#4b3d3c', '#211a1c', '#120e11', '#080607'))
fh.IRIS.update(ronaldo='#7d5430', messi='#5c3a24', haaland='#86a3a8', mbappe='#3a2118')
WHO['ronaldo'].update(browcol='#1f1617', line=([0, .5, .80, .92, 1.10, 1.30, 1.6, 2.2, PI], [.600, .605, .625, .56, .40, .34, .30, .06, -.18]))
WHO['messi'].update(browcol='#4a3024', beard='#8a4e30', fade=True, line=([0, .5, .78, .92, 1.10, 1.30, 1.6, 2.2, PI], [.590, .595, .615, .55, .40, .34, .30, .06, -.18]))
WHO['haaland'].update(browcol='#c49a70', clean=False, bun=False, line=([0, .25, .45, .62, .78, .92, 1.08, 1.30, 1.6, 2.2, PI], [.690, .682, .660, .620, .560, .480, .380, .270, .10, -.26, -.50]))
MATS.update(skinkm=('#eec5a4', '#c98f69', '#955f48', '#43261f')); SPEC['mbappe']['skin'] = 'skinkm'
WHO['mbappe'].update(browcol='#21171a', line=([0, .5, .80, .90, .97, 1.05, 1.20, 1.35, 1.6, 2.2, PI], [.598, .600, .605, .575, .50, .46, .44, .42, .38, .12, -.10]))


# ------------------------------------------------------------------ the parts
def _mixc(a, b, k): return np.asarray(a, float) * (1 - k) + np.asarray(b, float) * k


def _beard(cel, H, me, w, s, li, lf, ink, skin, tone, lc, hcol):
    """a short full beard: thin on the cheek, dense on the jaw and chin, open round the lips"""
    bc = np.asarray(tone(w['beard']), float); K = [.0, .20, .34, .55, .80, 1.05, 1.28, 1.48, 1.75]
    def polys(up, bulk):
        Q, fz = rn._beard(H, lambda a: float(np.interp(a, K, [-.80, -.80, -.64, -.575, -.48, -.32, -.10, .10, .22])) + up, bulk); q = np.stack([Q[:-1, :-1], Q[:-1, 1:], Q[1:, 1:], Q[1:, :-1]], 2).reshape(-1, 4, 2); mask = list(q[(fz[:-1, :-1] > -.02).ravel()])
        if not mask: return []
        lo = np.concatenate(mask).min(0) - 3; hi = np.concatenate(mask).max(0) + 3; z = 3.; m = np.zeros((int((hi - lo)[1] * z) + 2, int((hi - lo)[0] * z) + 2), np.uint8)
        for q_ in mask: cv2.fillConvexPoly(m, np.round((q_ - lo) * z).astype(np.int32), 255)
        return [c / z + lo for c in kit.contours(cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)) / 255., min_len=12)]
    soft, main = polys(.055, .30), polys(-.02, .42)
    if not main: return
    head = [q.astype(np.float32)[:, None] for q in (H.face(), H._sil([H._mesh(-.50, .70, 0)]))]
    for c in main:                                                                             # ink only the outside
        o = np.array([max((cv2.pointPolygonTest(h, (float(x), float(y)), True) for h in head if len(h) > 2), default=-1e9) for x, y in c]) < -.004 * s; r = int(np.argmin(o)); c_, o = np.roll(c, -r, 0), np.roll(o, -r)
        for a, b in fh._runs(o, 6): cel.line(c_[a:b:max(1, (b - a) // 60)], li * 2.3, ink, taper=(.06, .06), press=.1)
    lit = _mixc(skin[1], bc, .92); thin = _mixc(skin[1], bc, .50); dk = bc * .62
    for c in soft: cel.fill(c, thin)
    for c in main: cel.fill(c, lit)
    front = H.facing(0, -.6) > .02
    M_ = [(-.300, -.660), (-.255, -.592), (-.130, -.545), (-.045, -.548), (0, -.562), (.045, -.548), (.130, -.545), (.255, -.592), (.300, -.660), (.330, -.80), (.235, -.80), (.222, -.690), (.130, -.612), (0, -.606), (-.130, -.612), (-.222, -.690), (-.235, -.80), (-.330, -.80)]
    if front:
        cel.fill(H.P(spl(np.array([(x * 1.06, y + (.016 if y > -.6 else 0)) for x, y in M_]), True, n=4), .008), thin); cel.fill(H.P(spl(np.array(M_), True, n=4), .010), lit)
        cel.fill(H.P(spl(np.array([(-.050, -.790), (.050, -.790), (.085, -.90), (-.085, -.90)]), True, n=4), .010), lit)
    cel.ctx.save(); cel._path(main); cel.ctx.set_fill_rule(0); cel.ctx.clip()
    for q_ in fh.face_shadow(H, lc, .10): cel.fill(q_, dk)
    if front: cel.fill(H.P(spl(np.array([(-.34, -.90), (-.16, -.87), (0, -.90), (.16, -.87), (.34, -.90), (.30, -1.08), (-.30, -1.08)]), True, n=4), .012), bc * .70)
    if s > 16:
        g = np.random.default_rng(4)
        for i in range(70):
            x = g.uniform(-.54, .54); y = g.uniform(-1.02, -.42 - .22 * (1 - min(1, abs(x) / .45)))
            if abs(x) < .20 and y > -.82 or H.facing(x, y) < .1: continue
            cel.line(H.P([(x, y), (x * 1.02, y - .040), (x * .99, y - .080)], .02), lf * g.uniform(.6, 1.05), hcol if i % 3 else np.clip(bc * 1.28, 0, 1), taper=(.3, .6), alpha=.75)
    cel.ctx.restore()


def _now_f(): return fc._now['f']


def _brow(cel, H, B, F, e, s, col, li):
    if H.facing(.30 * e, .12) < .06: return
    q = np.array(B, float); o = F['one'] * (e > 0); t = np.linspace(0, 1, len(q)); k = .85
    q[:, 1] += np.interp(t, [0, .3, .65, 1], [F['bin'] + o * .05, F['bin'] * .55 + F['bmid'] * .5 + o * .088, F['bmid'] + F['bout'] * .3 + o * .095, F['bout'] + o * .05]) * k; q[:, 0] -= F['near'] * (1 - t) * .8; q[:, 2] *= F['thick']; xy = spl(q[:, :2], n=7) * [e, 1]; n = len(xy); w = np.maximum(np.interp(np.linspace(0, 1, n), t, q[:, 2]), .003)
    if s < 13: cel.line(H.P(xy, .012), max(1.2, s * .055 * q[:, 2].max() / .034), col, taper=(.1, .5)); return
    cel.fill(H.P(np.vstack([xy + np.c_[0 * w, w], (xy - np.c_[0 * w, w])[::-1]]), .012), col)
    if s > 40:                                                                                 # single hairs at the inner end and along the top
        for i in range(2, n - 6, 3): cel.line(H.P(np.array([xy[i] + [0, -w[i] * .3], xy[i] + [e * .022, w[i] * 1.0 + .012]]), .013), s * .010, col, taper=(.1, .8))


# ------------------------------------------------------------------ the whole face
def _real(cel, H, char, s, li, lf, ink, skin, hi, pal, expr, sd):
    me, w = REAL[char], WHO[char]; F = fc._now['F'] or face('calm'); f = fc._now['f']; M = F['marks']; tone = lambda c: (rgb(c) if isinstance(c, str) else np.asarray(c, float)) * pal.mul + pal.add
    ink = rgb(ink) if isinstance(ink, str) else np.asarray(ink, float); skin = [np.asarray(q, float) for q in skin]; iris = np.asarray(tone(fh.IRIS[char]), float); hcol = np.asarray(tone(fh.HAIR[char][2]), float); hb = np.asarray(tone(fh.HAIR[char][1]), float); yaw = hi['yaw']; lc = hi['lc']; sg = -sd; lo = li / .66 * .92; mid = _mixc(skin[1], skin[2], .55); E = me['eye']; see = lambda x, y, v=.08: H.facing(x, y) > v
    # ---- skin again, inside the drawn outline: planes of this face in place of the general ones
    W_ = H.face(); d = W_.mean(0) - W_; In = W_ + d / (np.linalg.norm(d, axis=1, keepdims=True) + 1e-6) * lo * .55; cel.clip(In); cel.fill(W_, skin[1])
    t1, t2 = _planes(cel, H, me, w, s, lc, skin, sg, yaw, tone, char)
    if me['stubble'] and s > 13:                                                              # shaved, but dark along jaw and lip
        for q in ([(-.62, -.34), (-.50, -.52), (-.34, -.62), (-.26, -.555), (0, -.548), (.26, -.555), (.34, -.62), (.50, -.52), (.62, -.34), (.66, -1.1), (-.66, -1.1)],): cel.fill(H.P(spl(np.array(q), True, corners=(0, 8, 9, 10), n=4)), hcol, me['stubble'] * .55)
    if me.get('shadow') and s > 15:
        for q in ([(-.24, -.640), (-.17, -.575), (-.05, -.560), (0, -.572), (.05, -.560), (.17, -.575), (.24, -.640), (.13, -.610), (0, -.606), (-.13, -.610)], [(-.07, -.880), (0, -.868), (.07, -.880), (.08, -.95), (0, -.975), (-.08, -.95)]): cel.fill(H.P(spl(np.array(q), True, n=4), .004), hcol, .45 * me['shadow'])
    cel.unclip()
    if w.get('fade'):
        import cairo; ears = [H.ear(e) for e in (-1, 1)]; far = 1e5; cel.ctx.save(); cel._path([W_, H._sil([H._mesh(-.50, .70, 0)])]); cel.ctx.set_fill_rule(cairo.FILL_RULE_WINDING); cel.ctx.clip()
        for q in ears: q['vis'] > .10 and (cel._path([np.array([(-far, -far), (far, -far), (far, far), (-far, far)]), q['outer']]), cel.ctx.set_fill_rule(cairo.FILL_RULE_EVEN_ODD), cel.ctx.clip())
        for drop, k in ((.44, .34), (.30, .58), (.15, .82)):
            ln = lambda t: (lambda a: rn._hairline(char)(t) - (drop * float(np.interp(a, [1.00, 1.12, 1.5, 2.3, PI], [0, 1., .92, .7, .6]))))(abs(math.atan2(math.sin(t), math.cos(t))))
            for q in fh.cap(H, ln, .010, True): cel.fill(q, _mixc(skin[1], hb, k))
        cel.ctx.restore(); cel.ctx.set_fill_rule(cairo.FILL_RULE_WINDING)
    if abs(yaw) > .18:                                                                         # the jaw's edge in a turned head
        for e in (-1, 1):
            if H.ear(e)['vis'] > .10 and e * yaw < 0: J = H.jaw(e); cel.line(spl(J[2:], n=5), li * .9, ink, taper=(.65, .10), seed=15 + e)
    if w.get('beard'): _beard(cel, H, me, w, s, li, lf, ink, skin, tone, lc, hcol)
    if abs(yaw) > .62: np_ = H.nose_profile(); cel.fill(H.P3(np_), skin[2] if np.sign(yaw) * sg > 0 and lc[2] < .6 else skin[1]); cel.line(H.P3(np_[1:8]), lo * (.95 if abs(yaw) > .95 else .7), ink, taper=(.45, .15), seed=5)
    if s < 9: _tiny(cel, H, me, w, F, s, li, ink, tone); return
    fc.under_marks(cel, H, M, s, skin, tone, f); EH = eyes_at(H, E)
    if F['cheek'] > .2 and s > 15:
        for e in (-1, 1): see(.36 * e, -.15, .1) and cel.line(EH.P(spl(np.array([(e * .22, -.110), (e * .33, -.140), (e * .46, -.100)]), n=5), .006), lf * (.7 + .5 * F['cheek']), skin[3], taper=(.4, .4))
        if F['cheek'] > .35 and s > 24:
            for e in (-1, 1):
                for q in (.03, -.015): see(.50 * e, 0, .1) and cel.line(H.P([(e * (E['x'] + .17), q * .8 - .01), (e * (E['x'] + .235), q * 2.4 - .01)], .006), lf * .8, skin[3], taper=(.2, .6))          # laughing lines
    if F['crease'] > .15 and s > 14:
        for e in (-1, 1): cel.line(H.P([(e * .034, .165 + F['bin'] * .5), (e * .026, .10 + F['bin'] * .5), (e * .044, .035)], .012), lf * (.6 + .7 * F['crease']), skin[3], taper=(.35, .45))
    far_ = float(np.clip((46 - s) / 26, 0, 1)); sk = [q * .5 for q in skin] if M.get('shade') else skin; own = F['kind'] in ('normal', 'dull', 'flow', 'slit', 'dot'); G = dict(F, iris=F['iris'] * (E['iris'] if own else 1.), lash=F['lash'] * E['lash'] * (1 + 1.1 * far_), flick=F['flick'] * E['flick'])
    if own and F['up'] < 1.5 and F['close'] < .5: G.update(press=min(F['press'], E['press'] + .10 * max(0., F['up'] - 1.15)), slope=F['slope'] + E['slope'])
    for e in (-1, 1): draw_eye(cel, EH, G, e, s, ink, iris, sk, li, lf, tone, None, False, f)
    if s > 24 and F['close'] < .5 and F['up'] < 1.6 and F['cheek'] < .4:
        for e in (-1, 1): see(.33 * e, -.08) and cel.line(EH.P(spl(np.array([(e * .19, -.085), (e * .29, -.125), (e * .42, -.100)]), n=5), .006), lf * .75, sk[2] * .92, taper=(.3, .7))          # the lower lid
    bc = _mixc(tone(w['browcol']), skin[3], (.60 if char == 'haaland' else .0) * far_)          # pale brows and lids keep their weight when small
    for e in (-1, 1): _brow(cel, H, me['brow'], F, e, s, bc, li)
    _nose(cel, H, me['nose'], s, lf, ink, skin, sg, yaw, tone, t1, t2, me['ruddy'])
    m = me['mouth']; X = dict(F, w=min(.31, F["w"] * m["w"]), dy=F['dy'] + m['lift'], smile=F['smile'] + m['corner'], lipline=False)
    if me.get('beam') and F['smile'] > .02 and F['hu'] + F['hd'] > .03: X.update(smile=X['smile'] * me['beam'], low=max(F['low'], .20))          # smiles straight across, both rows
    if F['grit'] > .5 and F['smile'] > .02: X.update(grit=0., teeth=.80, hd=F['hd'] * 1.25, w=min(.30, X['w'] * 1.06))          # a real smile shows the upper teeth
    _lips(cel, H, X, m, s, skin, tone, t1, t2); draw_mouth(cel, H, X, s, ink, skin, li * .92, lf, tone, f)
    if s > 20 and me['folds'] and F['fold'] < .1 and not w.get('beard'):
        for e in (-1, 1): see(.27 * e, -.5) and cel.line(H.P(spl(np.array([(e * (me['nose']['wing'] + .045), -.42), (e * .245, -.50), (e * .285, -.60)]), n=5), .006), lf * .9, skin[3], taper=(.25, .7), alpha=me['folds'])
    fc.tear_marks(cel, eyes_at(H, E, False), F, M, s, ink, tone, f)


def _form(H, lv, thr, soft=.030):
    """where the form turns away from the light, with a round edge"""
    y = np.linspace(-1, .86, 96); u = np.linspace(-1, 1, 80); a = np.interp(y, H.yy, H.A)[:, None]; X = u[None] * a * .995; Y = np.repeat(y[:, None], 80, 1); Z = H.z(X, Y); e = .02; g = lambda dx, dy: H.z(np.clip(X + dx, -a, a), Y + dy)
    n = np.stack([-(g(e, 0) - g(-e, 0)) / (2 * e), -(g(0, e) - g(0, -e)) / (2 * e), np.ones_like(Z)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True); l = np.asarray(lv, float); l = H.R.T @ (l / np.linalg.norm(l)); v = cv2.GaussianBlur((n @ l).astype(np.float32), (0, 0), 3.2); m = v < thr
    P = H.P3(np.stack([X, Y, Z], -1)); q = np.stack([P[:-1, :-1], P[:-1, 1:], P[1:, 1:], P[1:, :-1]], 2).reshape(-1, 4, 2)[(m[:-1, :-1] & m[1:, 1:]).ravel()]
    if len(q) < 6: return []
    k = max(.8, min(4., 190. / max(H.s, 6))); lo = q.reshape(-1, 2).min(0) - 12; hi = q.reshape(-1, 2).max(0) + 12; w, h = np.ceil((hi - lo) * k).astype(int) + 2; M = np.zeros((h, w), np.uint8)
    for c in np.round((q - lo) * k * 16).astype(np.int32): cv2.fillConvexPoly(M, c, 255, cv2.LINE_8, 4)
    M = cv2.GaussianBlur(cv2.morphologyEx(M, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)), (0, 0), max(.8, soft * H.s * k)); return [c / k + lo for c in kit.contours(M / 255., min_len=20)]


def _planes(cel, H, me, w, s, lc, skin, sg, yaw, tone, char):
    """the still parts of a traced face: big soft shadow, eye sockets, cheeks, chin, light"""
    ky, kv = np.array(me['warp']).T; T = lambda L: np.array([(x, float(np.interp(y, kv, ky))) for x, y in L]); S = lambda L, d=.003: H.P(spl(T(L), True, n=5), d); see = lambda x, y, v=.08: H.facing(x, float(np.interp(y, kv, ky))) > v
    t1, t2 = _mixc(skin[1], skin[2], .38), _mixc(skin[1], skin[2], .86)
    for q in _form(H, lc, .36): cel.fill(q, t1)
    for q in _form(H, lc, .13): cel.fill(q, t2)
    for q in fh.cap(H, lambda t: rn._hairline(char)(t) - .045, .008, True): cel.fill(q, t2, .75)
    if s < 11: return t1, t2
    for e in (-1, 1):
        if not see(.30 * e, .05, .04): continue
        dk = t2 if e == sg else _mixc(t1, t2, .35); m = lambda L: [(e * x, y) for x, y in L]
        cel.fill(S(m([(.075, .112), (.150, .120), (.260, .148), (.380, .160), (.468, .118), (.455, .060), (.380, .082), (.290, .098), (.205, .078), (.150, .022), (.118, -.055), (.080, -.020)])), dk, me['socket'])          # the hollow under the brow
        if s > 16: cel.fill(S(m([(.170, -.045), (.240, -.078), (.330, -.086), (.420, -.050), (.360, -.112), (.270, -.128), (.200, -.100)])), t1, .75)
        if me['hollow'] and (e == sg or abs(yaw) < .5): cel.fill(S(m([(.84, -.20), (.600, -.300), (.480, -.420), (.410, -.560), (.400, -.690), (.470, -.660), (.560, -.580), (.80, -.56)])), t2 if e == sg else t1, me['hollow'])
        if s > 20 and e == -sg: cel.fill(S(m([(.205, -.165), (.300, -.140), (.420, -.130), (.500, -.165), (.455, -.225), (.350, -.245), (.255, -.225)])), skin[0], .16)          # light on the cheekbone
    if s > 16 and see(0, -.72):
        cel.fill(S([(-.150, -.700), (-.075, -.712), (0, -.716), (.075, -.712), (.150, -.700), (.115, -.765), (.050, -.792), (-.050, -.792), (-.115, -.765)] if char == 'mbappe' or char == 'ronaldo' else [(-.150, -.755), (-.075, -.768), (0, -.772), (.075, -.768), (.150, -.755), (.105, -.800), (.045, -.815), (-.045, -.815), (-.105, -.800)]), t2, .80)          # under the lower lip
        cel.fill(S([(-sg * q, y) for q, y in ((-.05, -.835), (.06, -.822), (.150, -.838), (.165, -.885), (.09, -.918), (-.02, -.905))]), skin[0], .15)
        cel.fill(S([(-.034, -.425), (.0, -.418), (.034, -.425), (.040, -.480), (.022, -.508), (0, -.500), (-.022, -.508), (-.040, -.480)]), t1, .9)          # the groove above the lip
    if me.get('ruddy'):
        for e in (-1, 1):
            if see(.40 * e, -.22, .10):
                for r in (1., .84, .68, .52): cel.fill(H.P(np.c_[.400 * e + .19 * r * np.cos(_A), -.27 + .13 * r * np.sin(_A) + .05 * r * np.cos(_A)], .004), tone('#ee5a52'), .045 * me['ruddy'])
    return t1, t2


def _nose(cel, H, N, s, lf, ink, skin, sg, yaw, tone, t1, t2, ruddy=0.):
    """a broad nose: soft bridge, round tip, drawn wings, open nostrils"""
    w, yt, tip, yb, d = H.k['nose']; hy = [yb, tip - .04, tip, tip + .07, (yt + tip) / 2, yt, .10]; hh = [.42, .88, 1., .92, .60, .24, .02]; h = lambda y: float(np.interp(y, hy, hh)) * d
    Q = lambda L: H.P3(np.array([(x, y, float(H.z(0., y)) + k * h(y) * max(0., 1 - .25 * (x / .16) ** 2)) for x, y, k in L])); G = lambda L, c=False, n=6: spl(np.array(Q(L)), c, n=n); b, t, v = N['bridge'], N['tip'], N['wing']; see = lambda e: H.facing(e * .26, -.40) > .20 and e * yaw < .62; e = sg
    if abs(yaw) < 1.15 and see(sg) or abs(yaw) < .3: cel.fill(G([(e * b * 1.6, .120, .2), (e * b * .95, .040, .7), (e * b * .90, -.13, .8), (e * t * .70, tip + .075, .9), (e * t * .98, tip - .02, .8), (e * v * .62, yb + .03, .6), (e * v * 1.0, yb + .035, .3), (e * v * 1.02, tip - .03, .25), (e * v * .72, tip + .085, .2), (e * b * 1.75, -.15, .1), (e * b * 1.9, .0, .0), (e * b * 2.5, .085, .0)], True), t2, .92)
    if s > 15 and abs(yaw) < 1.2: cel.fill(G([(-v * .96, yb + .050, .35), (-v * .62, yb + .050, .7), (-t * .45, tip - .092, .95), (0, tip - .108, 1.), (t * .45, tip - .092, .95), (v * .62, yb + .050, .7), (v * .96, yb + .050, .35), (v * .72, yb - .018, .3), (.03, yb - .034, .3), (-.03, yb - .034, .3), (-v * .72, yb - .018, .3)], True), t2)
    if ruddy and s > 14: cel.fill(H.P3(np.array([(t * .85 * math.cos(a), tip + .01 + .070 * math.sin(a), float(H.z(0., tip)) + d * .8) for a in _A])), tone('#ee6a5e'), .13 * ruddy)
    if s > 22 and abs(yaw) < 1.: cel.fill(G([(-e * .008, .03, 1.), (-e * b * .50, -.06, 1.), (-e * b * .55, -.20, 1.), (-e * b * .35, tip + .07, 1.), (e * .006, tip + .08, 1.), (e * .010, -.10, 1.)], True), skin[0], .55); cel.fill(G([(-e * (.022 + t * .48 * math.cos(a)), tip + .012 + .036 * math.sin(a) + .010 * math.cos(2 * a), 1.) for a in np.linspace(0, 2 * PI, 9)[:-1]], True), skin[0], .62)
    if s > 13:
        for e in (-1, 1):
            if not see(e): continue
            cel.fill(G([(e * v * .20, yb + .020, .75), (e * v * .42, yb + .046, .75), (e * v * .72, yb + .040, .58), (e * v * .80, yb + .016, .48), (e * v * .52, yb + .004, .60)], True), _mixc(skin[3], ink, .55))          # the nostril
            if s > 18: cel.line(G([(e * v * .80, tip + .070, .30), (e * v * 1.01, tip + .010, .30), (e * v * 1.05, yb + .055, .30), (e * v * .88, yb + .008, .42)]), lf * 1.15, skin[3], taper=(.75, .20))
        if s > 18 and abs(yaw) < 1.: cel.line(G([(-v * .24, yb + .006, .8), (0, yb - .016, .78), (v * .24, yb + .006, .8)]), lf * .8, skin[3], taper=(.3, .3))
    elif s > 9 and abs(yaw) < 1.: cel.line(G([(-v * .7, yb + .02, .5), (0, yb, .8), (v * .7, yb + .02, .5)]), max(1., lf), skin[3], taper=(.2, .2))
    if .16 < abs(yaw): np_ = H.nose_profile(); e = np.sign(yaw); cel.line(spl(H.P3(np_[1:6] + [[e * b * q, 0, 0] for q in (.7, .6, .5, .3, .1)]), n=5), lf * 1.05, skin[3], taper=(.6, .15))


def _lips(cel, H, F, M, s, skin, tone, t1, t2):
    """full lips with a drawn bow"""
    turn = float(H.R[2, 2]); near = 1 if H.facing(.3, -.6) > H.facing(-.3, -.6) else -1
    if s < 13 or H.facing(.22 * near, -.60) < .10: return
    x, a, b, p = mouth_lines(F, _now_f()); u = -np.cos(_TH)
    if turn < .34: x = np.where(x * near < 0, x * max(0., (turn - .05) / .29), x * (1 + .55 * min(1., (.34 - turn) / .34)))
    q = np.abs(u); k = 1 / (1 + 2.0 * (F['hu'] + F['hd'])); U = M['up'] * k * np.interp(q, [0, .10, .26, .45, .70, .90, 1.], [.80, .86, 1., .84, .46, .16, 0.]); L = M['lo'] * k * np.interp(q, [0, .25, .45, .62, .78, .90, 1.], [1., .97, .82, .58, .28, .08, 0.]); g = np.hanning(5); g /= g.sum(); sm = lambda v: np.convolve(np.pad(v, 2, 'edge'), g, 'valid'); U, L = sm(U), sm(L); U[[0, -1]] = L[[0, -1]] = 0; P = lambda x, y: H.P(np.c_[x, y], .004); rose = np.asarray(tone(M['col']), float)
    up, lo = _mixc(skin[2], rose, M['k'] * .85), _mixc(skin[0], rose, M['k']); cel.fill(np.vstack([P(x, a + U), P(x[::-1], (a - .006)[::-1])]), up); cel.fill(np.vstack([P(x, b + .006), P(x[::-1], (b - L)[::-1])]), lo)
    if s > 26: c = slice(10, 23); cel.fill(np.vstack([P(x[c], (b - L * .26)[c]), P(x[c][::-1], (b - L * .60)[c][::-1])]), _mixc(lo, [1, 1, 1], .30), .75)


def _tiny(cel, H, me, w, F, s, li, ink, tone):
    """far away: brows, two dots, a mouth"""
    for e in (-1, 1):
        if H.facing(.33 * e, .05) > .08: _brow(cel, H, me['brow'], F, e, s, np.asarray(tone(w['browcol']), float), li); cel.line(H.P([(e * (me['eye']['x'] - .08), .0), (e * (me['eye']['x'] + .09), .0)]), max(1., li), ink, taper=(.1, .1))
    if H.facing(0, -.665) > .02 and s > 5: h = F['hu'] + F['hd']; q = .13 * me['mouth']['w']; cel.fill(H.P(np.c_[q * np.cos(_A), -.665 + (h * .5) * np.sin(_A)]), tone('#4a141c')) if h > .05 else cel.line(H.P([(-q, -.665), (q, -.665)]), max(.8, li * .8), ink, taper=(.2, .2))


# ------------------------------------------------------------------ hooks
_mk0, _wanted0, _draw0_, _flame0 = fh.face_marks, fc.wanted, fh.draw, fc.eye_flame; _who = [None]
def _marks(cel, H, char, *a, **k): return _real(cel, H, char, *a, **k) if char in REAL else _mk0(cel, H, char, *a, **k)


def wanted(x):
    """these four always use the new faces, also for the old words shut, wide and peek"""
    if _who[0] in REAL and x and x.get('mood') == 'grin' and not any(x.get(q) for q in ('brows', 'face')): x = dict(x, brows='level')
    F = _wanted0(x)
    if F is not None or _who[0] not in REAL: return F
    x = x or {}; m = x.get('mood', 'calm'); k = {}
    if x.get('shut'): k = dict(eyes='happy' if m in ('smile', 'grin') else 'closed')
    elif x.get('wide'): k = dict(eyes='wide', brows='shocked')
    elif x.get('dead'): k = dict(eyes='blank')
    F = face(m if m in EMOTIONS else 'calm', look=x.get('look'), **k)
    if x.get('peek'): F['left'] = 1.
    return F


def _draw(char, hi, roi, D):
    if char not in REAL: return _draw0_(char, hi, roi, D)
    keep, _who[0] = _who[0], char; mat = D.B.sp['skin']; D.pal(mat); had = D.pal.cache[mat]; q = float(np.clip((-.05 - hi['R'][2, 2]) / .40, 0, 1)); D.pal.cache[mat] = (had[0], had[1], had[2] * (1 - q) + had[1] * q, had[3])          # seen from behind the head has the same light as the neck
    try: L = _draw0_(char, hi, roi, D)
    finally: _who[0] = keep; D.pal.cache[mat] = had
    if hi['s'] > 9: L = _crown(char, hi, roi, D, L, had)
    return (_curls if char == 'mbappe' else _combed)(char, hi, roi, D, L) if char in ('mbappe', 'haaland') and hi['s'] > (13 if char == 'mbappe' else 5) else L


def _crown(char, hi, roi, D, L, skin):
    """closes the cap on top of the head, and behind: the fade and the hair's shadow down the back of the head"""
    import cairo; x0, y0, x1, y1 = roi; H = hi['H']; s = hi['s']; pal = D.pal; hb = rgb(fh.HAIR[char][1]) * pal.mul + pal.add; c = Cel(x1 - x0, y1 - y0, x0, y0, ss=2); a = float(H.A[-1]) + .10
    if hi['R'][2, 1] > .02: c.fill(H.P3(np.c_[a * np.cos(_A), 0 * _A + 1.03, a * np.sin(_A)]), hb)
    G = c.rgba()
    if hi['R'][2, 2] < -.35:
        ln = rn._hairline(char); c = Cel(x1 - x0, y1 - y0, x0, y0, ss=2); W = fh.cap(H, ln, .045, True); far = 1e5; c.ctx.save(); c._path([H._sil([H._mesh(-.50, .70, 0)])]); c.ctx.set_fill_rule(cairo.FILL_RULE_WINDING); c.ctx.clip()
        for q in W: c._path([np.array([(-far, -far), (far, -far), (far, far), (-far, far)]), q]); c.ctx.set_fill_rule(cairo.FILL_RULE_EVEN_ODD); c.ctx.clip()
        for drop, k in ((.30, .30), (.20, .55), (.10, .80)) if WHO[char].get('fade') else ((.07, 0.),):
            for q in fh.cap(H, lambda t: ln(t) - drop, .012, True): c.fill(q, _mixc(skin[1], hb, k) if k else skin[2])
        c.ctx.restore(); B = c.rgba(); L = B * L[..., 3:] + L * (1 - B[..., 3:]); lw = min(D.wo, max(1., s * .10)); yaw = hi['yaw']
        if abs(yaw) >= 2.9:                                                                    # both ears, from straight behind
            c = Cel(x1 - x0, y1 - y0, x0, y0, ss=2); [kit.shape(c, H.ear(e)['outer'], skin[2], lw * .75, D.ink, seed=7 + e) for e in (-1, 1)]; B = c.rgba(); L = L + B * (1 - L[..., 3:])
        elif abs(yaw) < 2.75:                                                                  # cheek and jaw past the neck
            S = H._sil([H._mesh(-.50, .70, 0)]); o = H.P3(np.array([(0, .15, 0), (0, -.80, 0), (0, -.75, -.30)])); d = 1 if hi['R'][0, 2] > 0 else -1; ok = ((S[:, 0] - o[2, 0]) * d > .44 * s) & (S[:, 1] > o[0, 1]); r = int(np.argmin(ok)); S, ok = np.roll(S, -r, 0), np.roll(ok, -r); c = Cel(x1 - x0, y1 - y0, x0, y0, ss=2)
            for a_, b_ in fh._runs(ok, 5): c.line(S[a_:b_], lw * .8, D.ink, taper=(.12, .12), seed=11)
            B = c.rgba(); L = B + L * (1 - B[..., 3:])
    return G * L[..., 3:] + L * (1 - G[..., 3:])


_C0, _AX, KNOT = np.array([0, .24, 0]), np.array([.625, .755, .87]), np.array([0, -.34, -.62])
def _combed(char, hi, roi, D, L):
    """slicked straight back from the forehead, tied low behind the head, a loose tail down the neck"""
    x0, y0, x1, y1 = roi; H = hi['H']; s = hi['s']; pal = D.pal; hc = [rgb(q) for q in fh.HAIR[char]]; hl, hb, hs, hk = hc[0] * pal.mul + pal.add, hc[1] * pal.mul + pal.add, hc[2] * pal.shmul + pal.add * .6, hc[3]; ln = rn._hairline(char); fz = hi['R'][2, 2]; lw = min(D.wo, max(1., s * .10)); on = lambda q: _C0 + (q - _C0) / np.linalg.norm((q - _C0) / _AX, axis=-1, keepdims=True); base = on(KNOT)
    if s > 11:
        c = Cel(x1 - x0, y1 - y0, x0, y0, ss=2); g = np.random.default_rng(5); N = 110 if s > 40 else 34; ld = np.array([D.lc[0], -D.lc[1]]); ld = ld / (np.hypot(*ld) + 1e-6)
        for q in fh.cap(H, ln, .043, True): c.fill(q, hb); c.clip(q); m_ = H.P3(np.array([[0, .42, 0]]))[0] + np.array([ld[0] * .30, 0]) * s; c.fill(q, hs); c.fill(m_ + np.c_[.84 * np.cos(_A), 1.05 * np.sin(_A)] * s, hb); c.unclip()          # shade only on the far side, no brim over the forehead
        for i, t in enumerate(np.linspace(-PI, PI, N + 1)[:-1]):
            y = ln(t) + (.0 if i % 3 == 0 else .03); r = float(np.interp(y, H.yy, H.A)); p0 = np.array([math.sin(t) * r * 1.0, y, math.cos(t) * float(np.interp(y, H.yy, H.F if math.cos(t) > 0 else H.B))]); u = np.linspace(0, (.55 + .4 * g.random()) if i % 2 else .95, 24)[:, None]; Q = on(p0 * (1 - u) + base * u + np.array([0, .25 + 1.15 * max(0., math.cos(t)), 0]) * u * (1 - u)) * 1.045
            n = (Q - _C0) / _AX ** 2; vis = ((n / np.linalg.norm(n, axis=1, keepdims=True)) @ H.R.T)[:, 2] > .15
            for a, b in fh._runs(vis, 8): c.line(H.P3(Q[a:b]), max(.8, s * (.013, .015, .022)[i % 3]), (hk, hl, hs)[i % 3], taper=(.06, .7), press=.2, alpha=(.50, .85, .75)[i % 3])
        cap_ = c.rgba(); L = cap_ * L[..., 3:] + L * (1 - cap_[..., 3:] * (L[..., 3:] > 0))
    v = np.linspace(0, 1, 14); lag = (hi['view'] @ np.asarray(D.fx.get('hair', np.zeros(3)), float))[:2] * [1, -1] * s; o = KNOT + [0, -.02, -.04]; mid = H.P3(np.stack([-.72 * v ** 1.15 + .03 * np.sin(v * 5), o[1] - .04 - .62 * v + .10 * v ** 3, o[2] - .10 * np.sin(v * PI) + .30 * v], -1)) + np.outer(v ** 1.5, lag) * .55; k = H.P3(o[None])[0]
    T = np.gradient(mid, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-6; M = np.stack([-T[:, 1], T[:, 0]], -1); w = (.115 + .165 * np.sin(np.clip(v * 1.05, 0, 1) * PI * .72)) * s
    side = lambda q: mid + M * (w * q)[:, None]; q_ = [(.95, .02), (.72, -.10), (.55, .10), (.34, -.08), (.16, .16), (-.08, -.06), (-.26, .13), (-.48, -.09), (-.66, .06), (-.92, -.05)]; tip = [side(a)[-1] + T[-1] * b * s for a, b in q_]; tail = np.vstack([side(1.)[:-1], tip, side(-1.)[:-1][::-1]]); knot = k + np.c_[np.cos(_A) * .125, np.sin(_A) * .100] * s
    g = Cel(x1 - x0, y1 - y0, x0, y0, ss=2); front = fz > 0
    if front:                                                                                  # the neck hides it, except what hangs beside it
        nx = H.P3(np.array([[0, -.75, -.30]]))[0]; sd = 1 if k[0] > nx[0] else -1; e = nx[0] + sd * (.60 * fz + .34 * (1 - fz)) * s; g.clip(np.array([(e, y0 - 9), (e + sd * 9 * s, y0 - 9), (e + sd * 9 * s, y1 + 9), (e, y1 + 9)], float))
    ld = np.array([D.lc[0], -D.lc[1]]); ld = ld / (np.hypot(*ld) + 1e-6)
    kit.outline(g, tail, lw * .85, D.ink, seed=3); g.fill(tail, hs); g.clip(tail); g.fill(tail + ld * .07 * s, hb)
    if s > 11:
        for i, q in enumerate((-.7, -.4, -.1, .2, .5, .78)): g.line(side(q)[:-1], max(.8, s * .018), (hk, hl)[i % 2], taper=(.1, .4), alpha=.85)
    g.unclip(); kit.outline(g, knot, lw * .8, D.ink, seed=5); g.fill(knot, hs); g.clip(knot); g.fill(knot + ld * .05 * s, hb); g.line(np.array([k + [-.14 * s, .01 * s], k + [0, .04 * s], k + [.14 * s, .01 * s]]), max(1., s * .040), rgb('#2b2f45'), taper=(0, 0)); g.unclip()
    if front: g.unclip()
    B = g.rgba(); return L + B * (1 - L[..., 3:]) if front else B + L * (1 - B[..., 3:])


def _curls(char, hi, roi, D, L):
    """short curls: a bumpy outline, a hairline that is not ruled, little coils that catch the light"""
    x0, y0, x1, y1 = roi; H = hi['H']; s = hi['s']; pal = D.pal; g = np.random.default_rng(3); hl, hb = (rgb(fh.HAIR[char][k]) * pal.mul + pal.add for k in (0, 1)); hs, hk = rgb(fh.HAIR[char][2]) * pal.shmul + pal.add * .6, rgb(fh.HAIR[char][3]); ln = rn._hairline(char); lw = min(D.wo, max(1., s * .10)) * .62
    u = Cel(x1 - x0, y1 - y0, x0, y0, ss=2); o = Cel(x1 - x0, y1 - y0, x0, y0, ss=2); lt = np.asarray(D.lc); at = lambda th, y, r: fh.surf(H, np.atleast_1d(th), np.atleast_1d(y), r)[0][0]; B = []
    for y in np.linspace(.42, 1.0, 13):
        n_ = max(3, int(34 * math.sqrt(max(.02, 1 - y * y))))
        for th in np.linspace(-PI, PI, n_ + 1)[:-1] + y * 9:
            if y < ln(th) + .07: continue
            n = np.array([math.sin(th), (y - .30) * 1.35, math.cos(th)]); n /= np.linalg.norm(n); v = hi['R'] @ n
            if -.30 < v[2] < .34: B.append((at(th, y, .045 + .020 * g.random()), s * (.050 + .020 * g.random())))
    for p, r in B: u.fill(p + (r + lw) * np.c_[np.cos(_A), np.sin(_A)], D.ink)
    for p, r in B: u.fill(p + r * np.c_[np.cos(_A), np.sin(_A)], hb)
    U = u.rgba(); L = L + U * (1 - L[..., 3:])
    for i in range(300):
        th = g.uniform(-PI, PI); y = g.uniform(max(.24, ln(th) + .06), .99); n = np.array([math.sin(th), (y - .30) * 1.2, math.cos(th)]); n /= np.linalg.norm(n); v = hi['R'] @ n
        if v[2] < .15: continue
        lit = float(v @ lt); p = at(th, y, .05); r = s * g.uniform(.026, .040); a0 = g.uniform(0, 2 * PI); a = a0 + np.linspace(0, 4.4, 12); q = p + (r * np.linspace(1, .45, 12))[:, None] * np.c_[np.cos(a), np.sin(a) * .8]; o.line(q, max(.8, s * .016), hl if lit > .42 and i % 3 else hk, taper=(.2, .4), alpha=.62 if lit > .42 else .55)
    for th in np.linspace(-.92, .92, 34):
        n = hi['R'] @ np.array([math.sin(th), 0, math.cos(th)])
        if n[2] > .12: p = at(th, ln(th) + .012, .03); r = s * g.uniform(.020, .034); o.fill(p + r * np.c_[np.cos(_A), np.sin(_A)], hs)
    G = o.rgba(); return G + L * (1 - G[..., 3:])


def _flame(c, H, *a, **k): q = H if isinstance(H, RealHead) else None; return _flame0(c, eyes_at(H, q.me['eye'], False) if q else H, *a, **k)
fh.face_marks, fc.wanted, fh.draw, fc.eye_flame = _marks, wanted, _draw, _flame
FOUR = ('ronaldo', 'messi', 'haaland', 'mbappe')


if not hasattr(rn.KitBody, 'build0'):
    rn.KitBody.build0 = rn.KitBody.build
    def _build(self):
        """the plain ball the body keeps for a head must stay inside these smaller, narrower ones"""
        c = self.c; ball = c.ball
        def small(o, r, *a, **k):
            if a[:1] != ('head',): return ball(o, r, *a, **k)
            u = r[0] / .70; return ball(o - self.sk.Rh[:, 2] * .10 * u, (.50 * u, .80 * u, .64 * u), *a, **k)
        if self.char in REAL: c.ball = small
        try: return self.build0()
        finally: c.__dict__.pop('ball', None)
    rn.KitBody.build = _build


def test(*who):
    who = who or FOUR; V = ((1., 'calm'), (1.18, 'firm'), (.80, 'smile'), (.52, 'calm')); R = _pool([dict(who=n, mood=m, h=PI * h, foc=4400, w=560, hh=660, dz=.03) for n in who for h, m in V]); comp.save('qa/duel/tmp_real.jpg', np.vstack([np.hstack(R[i:i + 4]) for i in range(0, len(R), 4)]), 92)


NAMES = dict(ronaldo='Ronaldo', messi='Messi', haaland='Haaland', mbappe='Mbappé'); OUT = 'out/real_faces'


def card(who='mbappe'):
    """one player in the national shirt: a large portrait, the head from four sides, four moods"""
    os.makedirs(OUT, exist_ok=True); b = dict(who=who, kit=1); V = [('front', 'calm', 1.), ('three quarter', 'firm', .82), ('side', 'calm', .5), ('behind', 'calm', .12), ('laugh', 'laugh', 1.12), ('shout', 'shout', .90), ('determined', 'determined', 1.1), ('sad', 'sad', .92)]
    R = _pool([dict(b, mood='smile' if who == 'messi' else 'grin', h=PI * 1.12, foc=5000, w=800, hh=906, dz=.030)] + [dict(b, mood=m, h=PI * h, foc=2550, w=400, hh=400, dz=.045) for _, m, h in V]); S_ = [fc._label(r, n) for r, (n, *_) in zip(R[1:], V)]; q = S_[0].shape[0]
    big = fc._label(R[0][:2 * q - (S_[0].shape[0] - 400)], NAMES[who]); comp.save(f'{OUT}/{who}.jpg', np.hstack([big, np.vstack([np.hstack(S_[:4]), np.hstack(S_[4:])])]), 93)


def angles():
    """the four heads all the way round"""
    os.makedirs(OUT, exist_ok=True); R = _pool([dict(kit=1, who=n, mood='calm', h=PI * h, foc=2500, w=330, hh=360, dz=.05) for n in FOUR for h in (1., 1.14, 1.28, 1.5, 1.72, 0., .5, .84)]); comp.save(f'{OUT}/angles.jpg', np.vstack([np.hstack(R[i:i + 8]) for i in range(0, len(R), 8)]), 92)


def emotions(who='mbappe'): os.makedirs(OUT, exist_ok=True); fc.Q = OUT + '/%s.jpg'; fc._pool = sys.modules['duel.likeness']._pool; fc.emotions(who, '1.08')


def _side(i):
    cv2.setNumThreads(1); from duel import national as na; na.wear(); x0 = arena.CX; cam = Camera3D((x0, -6.4, 1.0), (x0, 0, 1.0), 2150); s = arena.Arena(cam, 9, .6, 6.)
    for k, n in enumerate(FOUR if i == 0 else FOUR): s.player(n, 'stand', x0 + (k - 1.5) * .86, 0, 0, (PI if i == 0 else 0) + (-.06, -.02, .02, .06)[k], mood='grin' if n in ('mbappe', 'haaland') else 'smile')
    im = comp.to8(comp.finish(np.asarray(s.render(), np.float32), 0, bloom=.16, vig=.06, grain=.004, soft=.05), 0); return im[40:1060, 300:1620]
def kits():
    """the four on the pitch in their national kits, front and back"""
    from multiprocessing import Pool; os.makedirs(OUT, exist_ok=True); me = sys.modules['duel.likeness']; arena.st.sky('sunset')
    with Pool(2) as p: comp.save(f'{OUT}/national_kits.jpg', np.hstack(p.map(me._side, (0, 1))), 92)


def turn(*w):
    """all the way round, from below and above, and small"""
    a = [dict(who=n, mood='calm', h=PI * h, foc=2500, w=300, hh=340, dz=.05) for n in FOUR for h in (1., 1.12, 1.25, 1.4, 1.5, 1.7, 0., .3, .5, .62, .75, .88)]
    if w: R = _pool(a); comp.save('qa/duel/tmp_turn.jpg', np.vstack([np.hstack(R[i:i + 12]) for i in range(0, 48, 12)]), 92); return
    b = [dict(who=n, mood='smile', h=PI * h, foc=2500, w=300, hh=340, dz=.05, tilt=q) for n in FOUR for q in (-24, 22) for h in (1., 1.2, .7)]; d = [dict(who=n, mood='grin', h=PI * 1.1, foc=f, w=300, hh=340, dz=.05) for n in FOUR for f in (1400, 800, 450, 260)]
    R = _pool(a + b + d); comp.save('qa/duel/tmp_turn.jpg', np.vstack([np.hstack(R[i:i + 12]) for i in range(0, 48, 12)]), 92); T = R[48:]; comp.save('qa/duel/tmp_tilt.jpg', np.vstack([np.hstack(T[i * 6:i * 6 + 6] + T[24 + i * 4:28 + i * 4]) for i in range(4)]), 92)


def _job(a):
    cv2.setNumThreads(1); a = dict(a)
    if a.pop('kit', 0): from duel import national as na; na.wear()
    q = a.pop('tilt', 0)
    if q:
        F = arena.who(a['who']); w, hh = a['w'], a['hh']; z = F.body['H'] * .905 + a['dz']; cam = Camera3D((0, -3., z), (0, 0, z), focal=a['foc'], cx=w / 2, cy=hh / 2); cam.w, cam.h = w, hh; F.pose(P(POSES['stand'], hed=(q, 0, 0))).place(0, 0, 0, heading=a['h']); return comp.over(np.zeros((hh, w, 3), np.float32) + rgb('#efd9c2'), F.draw(cam, 8, light=(-.5, .7, .45), expr=dict(mood=a['mood'])))
    return shot(**a)
def _pool(J):
    from multiprocessing import Pool
    from duel import likeness as me
    with Pool(4) as p: return p.map(me._job, J, chunksize=1)


if __name__ == '__main__':
    from duel import likeness as me; getattr(me, sys.argv[1])(*sys.argv[2:])
