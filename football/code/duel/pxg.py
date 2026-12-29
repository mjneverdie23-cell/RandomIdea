"""The Paris X Gen squad: 14 players of medium build in the blue kit with the red and white cross, hair read off the owner's pictures.
  player('p09') -> Fig       names: p01 p03 p04 p06 p08 p09 p10 p20 p27 p29 p33 p59 p77 p98
  python -m duel.pxg heads [NAME ...] | sheets [NAME ...] | team"""
import os, sys, math, functools
os.environ.setdefault('NUMBA_NUM_THREADS', '1'); os.environ.setdefault('OMP_NUM_THREADS', '1')
import numpy as np, cv2
from duel import munchen as mu, nine as nn
from duel.munchen import *
from duel.hair import C0, _w
NUM = {}; GRID = 7
KITP = dict(cloth='pxnavy', shorts='pxblue', trim='pxwhite', sock='pxblue', boot='kitwhite', snug=.94)


# ---- the kit: number 9's, with anybody's number
def _outer(cs): return [c for i, c in enumerate(cs) if not any(j != i and cv2.pointPolygonTest(o.astype(np.float32).reshape(-1, 1, 2), tuple(map(float, c[0])), False) > 0 for j, o in enumerate(cs))]
@functools.lru_cache(None)
def _back(no): x0, x1 = (107, 147) if len(no) == 1 else (91, 163); return [([nn._k(q) for q in _outer(nn._mask(no, x0, x1, 78, 146, 1.8))], 'pxink'), ([nn._k(q) for q in nn._mask(no, x0, x1, 78, 146)], 'pxwhite')]
@functools.lru_cache(None)
def _legno(no): w, dx = (6.5, -4) if len(no) == 1 else (9.5, 18); return nn._leg([(nn._mask(no, -w, w, -17, 15, 0, nn.THIN), 'pxwhite')], dx, 4)


class PxgBody(nn.NineBody):
    def prints(self): return (1, nn.FRONT9), (-1, _back(ac.KITS[self.char]))
    def leg_prints(self): return ('R', 1, _legno(ac.KITS[self.char])), ('L', -1, nn.LEG_L)


def new(no, cols, iris, hem, hair, skin='skina', brow=.75, browcol=None, eyes=None, line=None, nose=(.105, -.06, -.40, -.46, .15), **who):
    n = 'p%02d' % int(no); NUM[n] = str(no); add(n, BODY, dict(a=FACE, nose=nose, ear=(.715, .10, -.32, -.10)), cols, iris, lambda r: [], dict(KITP, skin=skin), no=str(no), ink='pxwhite', cheek=0, brow=brow, browcol=browcol or cols[2], line=line or hem, eyes=eyes, **who)
    ac.KITS[n] = str(no); ac.BODY[n] = PxgBody; SEED[n] = 160 + int(no) % 37; SPECS[n] = {}; HAIR3[n] = dict(hair, hem=tab(hem))


# ---- ropes of hair: thick round locks, twisted or woolly
def tube(s, c, M, W, twist=0., wool=0., seed=0, cols=None):
    li, ba, sh = cols or s.cols; q = s.P(M)
    if np.hypot(*(q[-1] - q[0])) < W.max() * .75 * s.s and not twist:                           # it points at us: only its round end shows
        g = np.linspace(0, 2 * PI, 40)[:-1]; rr = W.max() * .52 * s.s * (1 + wool * .7 * np.abs(np.sin(g * 3.5 + seed))); b = q[-1] + np.c_[np.cos(g), np.sin(g)] * rr[:, None]; c.line(b, s.lo * 1.25, s.ink, closed=True, taper=(0, 0)); c.fill(b, sh); c.clip(b); c.fill(b + s.ld * W.max() * .16 * s.s, ba); c.unclip(); return
    q = spl(q, n=4); W = np.interp(np.linspace(0, 1, len(q)), np.linspace(0, 1, len(W)), W) * .5 * s.s; d = np.gradient(q, axis=0); n = np.c_[-d[:, 1], d[:, 0]] / (np.hypot(*d.T)[:, None] + 1e-6); n = n if n[len(n) // 2] @ s.ld > 0 else -n
    ln = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; ph = seed * 1.7; b = 1 + wool * np.abs(np.sin(ln / s.s * 11 + ph)); b2 = 1 + wool * np.abs(np.sin(ln / s.s * 10 + ph + 2)); a, e = q + n * (W * b)[:, None], q - n * (W * b2)[:, None]
    t = d[-1] / (np.hypot(*d[-1]) + 1e-6); g = np.linspace(PI / 2, -PI / 2, 13)[1:-1]; cap = q[-1] + (np.outer(np.cos(g), t) + np.outer(np.sin(g), n[-1])) * W[-1] * (1 + wool * np.abs(np.sin(g * 3 + ph)))[:, None]; P_ = np.vstack([a, cap, e[::-1]])
    c.line(P_, s.lo * (1.5 if twist else 1.25), s.ink, closed=True, taper=(0, 0), press=.08); c.fill(P_, ba)
    if s.s < 8: return
    c.clip(P_); k = len(q); r = np.random.default_rng(seed); jag = .12 + (.30 * r.random(k) * (np.arange(k) % 3 == 0) if wool else 0); c.fill(np.vstack([e, (q - n * (W * jag)[:, None])[::-1]]), sh)
    if wool:                                                                                     # the root lies in the shade, with a torn edge
        i = max(3, int(k * .20)); w = np.linspace(-1, 1, 11); z = i + (np.arange(11) % 2) * max(2, k * .10); edge = np.array([q[min(int(j), k - 1)] + n[min(int(j), k - 1)] * W[min(int(j), k - 1)] * 1.2 * v for j, v in zip(z, w)]); c.fill(np.vstack([edge, q[0] + n[0] * W[0] * 1.4, q[0] - n[0] * W[0] * 1.4]), sh)
        for _ in range(3): j = int(r.uniform(.4, .85) * k); v = r.uniform(-.1, .7); p = q[j] + n[j] * W[j] * v; c.line(np.array([p, p + t * .05 * s.s + n[j] * .02 * s.s, p + t * .10 * s.s]), s.lf * .9, s.hk, taper=(.3, .6), alpha=.7)
    if twist and s.s > 12:
        step = twist * s.s; x = step * .5
        while x < ln[-1]:
            j = int(np.searchsorted(ln, x)); j2 = min(k - 1, int(np.searchsorted(ln, x + step * .9))); u = np.linspace(-1, 1, 7)[:, None]; m = q[j] * (1 - u) / 2 + q[j2] * (1 + u) / 2 + n[j] * u * W[j] + t * 0; c.line(m, s.lf * .8, s.hk, taper=(.1, .1), press=.1); hp = m[3:6] + (q[min(j + 1, k - 1)] - q[j]) * 1.2; c.line(hp, s.lf * 1.1, li, taper=(.4, .4), alpha=.75); x += step
    c.unclip()


def tubes(L, **kw):
    """each: middle line, widths, how far round it still counts as in front"""
    def extra(s, c, stage):
        if stage not in ('behind', 'over'): return
        o = []
        for i, (M, W) in enumerate(L):
            m = M[len(M) // 2]; f = float((s.R @ unit((m - C0) * [1, .8, 1]))[2]); near = f > -.12
            if near == (stage == 'over'): o.append((float((s.R @ m)[2]), i))
        for _, i in sorted(o): tube(s, c, L[i][0] + s.lag * (np.linspace(0, 1, len(L[i][0])) ** 2)[:, None] * .3, L[i][1], seed=i, cols=None if stage == 'over' else (s.cols[2], s.cols[1] * .45 + s.cols[2] * .55, s.cols[2] * .82), **kw)
    return extra


def geo(S, t, y, K, k=1.02, n=22):
    """the shortest way over the head from the hairline to a knot"""
    a = S(t, y, k); u = np.linspace(0, 1, n)[:, None]; q = a * (1 - u) + np.asarray(K) * u; C_, A_ = np.array([0, .22, -.08]), np.array([.90, 1.02, .98]); r0 = np.linalg.norm((a - C_) / A_); r1 = np.linalg.norm((np.asarray(K) - C_) / A_); return C_ + (q - C_) / np.linalg.norm((q - C_) / A_, axis=1, keepdims=True) * (r0 * (1 - u) + r1 * u)


def _long(L):
    """leave a lock out when it points at us, and the flat ones at the temples"""
    return [q if 'ln' in q or q.get('o', 0) >= 20 else dict(q, ln=.62 * float(np.linalg.norm(q['M'][-1] - q['M'][0]))) for q in L if 'ln' in q or q.get('o', 0) >= 20 or q['M'][-1][1] > .92 + .34 * (abs(q['M'][-1][0]) > .74)]


BLACK = ('#5e5e68', '#1f1f25', '#0d0d11', '#050507')
FADE = ([0, .95, 1.0, 1.14, 1.24, 1.34, 1.60, 1.80, 1.95, 2.4, PI], [.62, .60, .20, .00, -.10, .06, .24, .22, -.12, -.34, -.42])


# ---- 01: black cornrows drawn back into a knot, thick twisted locks bursting out of it, shaved sides
def h01():
    S = Skull(Y0=.35, TOP=1.14, AX=.80, FR=.82, BK=1.00, e=2.3); j, r = R(1); KN = np.array([0, 1.14, -.40]); rows = []
    for t in (0, .22, -.22, .44, -.44, .68, -.68, .94, -.94, 1.22, -1.22, 1.52, -1.52, 1.86, -1.86, 2.25, -2.25, 2.7, -2.7, PI): rows.append((geo(S, t, float(np.interp(abs(t), [0, .3, .7, .95, 1.2, 1.6, 2.2, PI], [.40, .60, .66, .58, .44, .34, .10, -.05])), KN, 1.03), np.interp(np.linspace(0, 1, 10), [0, .15, .5, 1], [.05, .16, .21, .15])))
    D = []
    for a, b, z, w in ((-.34, .98, .16, .30), (.26, 1.04, .12, .31), (-.76, .56, .26, .28), (.78, .70, .22, .29), (.76, .24, .16, .27), (-.60, .24, .06, .26), (-.10, .94, -.40, .30), (.38, .74, -.56, .29), (-.50, .62, -.52, .29), (.10, .32, -.76, .28), (.74, .40, -.42, .27), (-.78, .26, -.36, .26)): T = np.array([a, b, z]); u = np.linspace(0, 1, 9)[:, None]; bend = np.array([.16 * np.sign(a), -.13 - .06 * r.random(), 0]); D.append((KN + [0, .02, .05] + T * u + bend * u ** 5 + np.array([0, .12, 0]) * np.sin(PI * u), np.interp(np.linspace(0, 1, 9), [0, .3, .85, 1], [w * .8, w, w * .92, w * .70])))
    free_ = tubes(D, twist=.10)
    def extra(s, c, stage):
        if stage == 'behind' and s.R[2, 1] > -.6: free_(s, c, 'behind'); (free_(s, c, 'over') if s.R[2, 2] > .3 else None)
        if stage == 'over':
            for i, (M, W) in sorted(enumerate(rows), key=lambda e: float((s.R @ e[1][0][8])[2])):
                on = ((M - C0) / np.linalg.norm(M - C0, axis=1, keepdims=True)) @ s.R[2] > -.02
                for a, b in fh._runs(on, 5): tube(s, c, M[a:b], np.interp(np.linspace(a, b - 1, 10) / (len(M) - 1.), np.linspace(0, 1, 10), W), twist=.085, seed=i)
            if s.R[2, 2] <= .3: free_(s, c, 'over')
    return dict(S=S, locks=[], extra=extra, shaved=(FADE, .80), teeth=.01)


new('1', ('#7a7a86', '#26262c', '#111116', '#050507'), '#4a3426', ([0, .10, .3, .7, .95, 1.1, 1.3, 1.7, 2.2, PI], [.38, .46, .60, .64, .58, .46, .40, .30, .06, -.10]), h01(), skin='skind', brow=1.0, browcol='#141216', line=SHORT)


# ---- 03: a cap of tight cream curls over black shaved sides, cut in a straight line
CREAM = ('#fffaf0', '#f2e8d2', '#cdbd9c')
def h03():
    S = Skull(table=[(.30, .84, .88, .99), (.50, .90, .93, 1.04), (.75, .90, .93, 1.04), (1.0, .79, .82, .93), (1.2, .58, .60, .70), (1.33, .30, .30, .38), (1.38, .02, .02, .02)]); j, r = R(3); L = []; hem = tab(H03)
    for i in range(230):
        y = 1.34 - .92 * ((i + .5) / 230) ** .85; t = i * 2.39996; t = math.atan2(math.sin(t), math.cos(t)); h = float(hem(t))
        if y > h + .04: a = r.uniform(-.9, .9); L.append(dict(spike(S, t, y, r.uniform(.12, .19), .13, r.uniform(-.35, .55), a, r.uniform(-.3, .5), o=0, open=.55), hl=0))
    for t in span(-PI, PI, 74)[:-1]: L.append(dict(spike(S, t + j(.02), float(hem(t)) + .05, r.uniform(.12, .20), .12, r.uniform(-.75, -.3), j(.5), .2, o=1, open=.5), hl=0))
    q = [arc(S, t, y, t + r.uniform(-.10, .10), y - .07, 1.10, .05, 7) for t, y in ((r.uniform(-PI, PI), r.uniform(.55, 1.2)) for _ in range(130))]
    return dict(S=S, locks=L, fine=.42, dye=[(-2, CREAM), (2, CREAM)], shaved=(FADE, .93), teeth=.03, rim=.10, upright=1, lines=[(e, 1.0, ('#a08c6c',) * 3) for e in q])


H03 = ([0, .4, .8, 1.1, 1.5, 2.2, PI], [.60, .60, .60, .58, .54, .46, .40])
new('3', ('#3a3a42', '#17171b', '#0c0c0f', '#4a3c28'), '#5a3c22', H03, h03(), skin='skint', brow=1.0, browcol='#2a2220', line=SHORT)


# ---- 04: a big rough head of black curls falling over the temples
def h04():
    S = Skull(table=[(-.35, .74, .60, .80), (-.05, .88, .84, 1.00), (.35, 1.00, .98, 1.12), (.8, 1.02, 1.02, 1.14), (1.2, .88, .88, 1.0), (1.5, .58, .58, .68), (1.66, .24, .24, .30), (1.70, .02, .02, .02)]); j, r = R(4); L = []; hem = tab(H04)
    for i in range(210):
        y = 1.64 - 2.05 * ((i + .5) / 210); t = i * 2.39996; t = math.atan2(math.sin(t), math.cos(t))
        if y > float(hem(t)) + .08: sg = r.choice([-1, 1]); L.append(dict(spike(S, t, y, r.uniform(.20, .34), r.uniform(.15, .22), r.uniform(-.2, .5), sg * r.uniform(.5, 1.0), r.uniform(-.6, .6), o=int(y > .7), open=.35), hl=float(r.random() > .6)))
    for t, y, b in ((-1.10, .02, 0), (-.92, .14, .05), (-.74, .06, .06), (-.56, .26, .05), (-.40, .36, .05), (-.24, .50, .04), (-.08, .42, -.04), (.10, .52, .04), (.26, .40, -.05), (.44, .30, -.05), (.60, .14, -.06), (.78, .20, -.05), (.94, .04, -.05), (1.10, .10, 0)): L.append(fall(S, t * .95, .85, t, y, .24, .03, .06, .02, bow=b, wave=.05, nw=1.2, ph=j(2), o=2, open=.4, hl=0))
    def extra(s, c, stage):
        if stage == 'over' and s.s > 12:
            g = np.linspace(-.4, 3.2, 12); rr = np.random.default_rng(44)
            for _ in range(80):
                t, y, ph, k = rr.uniform(-PI, PI), rr.uniform(.1, 1.45), rr.uniform(0, 6.28), rr.uniform(.05, .09)
                if y > float(hem(t)) + .25: s.stroke(c, np.stack([S(t + k * 1.1 * math.cos(a), y + k * math.sin(a), 1.12) for a in g + ph]), s.lf * 1.1, '#4c4c57', (.4, .5), .2, .8)
    return dict(S=S, locks=L, teeth=.05, extra=extra, upright=1)


H04 = ([0, .15, .35, .6, .85, 1.05, 1.3, 1.6, 2.2, PI], [.62, .60, .50, .32, .18, .10, .06, -.02, -.32, -.42])
new('4', ('#4a4a55', '#1c1c21', '#0d0d11', '#040406'), '#3c3c44', H04, h04(), brow=1.15, browcol='#101013', eyes='liner', line=SHORT)


# ---- 06: a blond bob swept from the crown, rose-grey ends, one long pale blue feeler
ROSE = ('#f0d8dc', '#d9b6b4', '#ab858f')
def h06():
    S = Skull(Y0=.30, TOP=1.34, AX=1.0, FR=.98, BK=1.08, tuck=.08); j, r = R(6); L = []; own = ('#fff2c4', '#f2d592', '#c5a26a')
    for t, y, w, b, o in ((-1.34, -.20, .44, .10, 4), (-1.16, .02, .44, .08, 5), (-.96, .06, .44, .06, 6), (-.72, .10, .42, .04, 7), (-.46, .10, .42, .02, 8), (-.18, .14, .40, .0, 9), (.10, .20, .36, .0, 10), (.32, .34, .28, .02, 11)): L.append(fall(S, .30, 1.31, t, y + j(.02), w, .08, .10, .03, bow=b, o=o, e=1.5, open=.42))
    for t0, t, y, w, b, o in ((.40, .60, .16, .30, .08, 8), (.44, .74, -.20, .30, .08, 7), (.5, .90, -.42, .34, .06, 6), (.55, 1.06, -.60, .34, .04, 5)): L.append(fall(S, t0, 1.30, t, y, w, .07, .08, .03, bow=b, o=o))
    for sg in (-1, 1):
        for t, y, w, fl, o in ((1.20, -.46, .36, .14, 4), (1.36, -.24, .36, .22, 6), (1.52, -.54, .38, .20, 4), (1.70, -.30, .38, .26, 6), (1.90, -.56, .40, .18, 4), (2.12, -.34, .40, .24, 6), (2.36, -.60, .42, .16, 4), (2.62, -.40, .42, .20, 6), (2.88, -.62, .42, .14, 4)): L.append(fall(S, sg * (t * .75), 1.26 if o > 4 else .7, sg * t, y + j(.04), w, .06, fl, .08, bow=-.04 * sg, o=o))
        for t, y, fl in ((2.05, -.86, .14), (2.35, -.98, .12), (2.65, -.92, .16), (2.95, -1.04, .10)): L.append(fall(S, sg * t, -.1, sg * (t + j(.08)), y, .34, .02, fl, .05, o=1, col=('#e6cf9c', '#d6bb84', '#a4875c')))
    L += [fall(S, PI, 1.28, PI, -.44, .46, .06, .18, .04, o=6), fall(S, .26, 1.31, -.95, .62, .34, .15, .14, .14, bow=.06, o=12, open=.5), fall(S, .36, 1.31, .92, .44, .30, .12, .12, .12, bow=.10, o=10)]
    L += [free([(.24, 1.28, .05), (-.12, 1.56, .10), (-.67, 1.32, .22), (-1.02, 1.02, .28), (-1.28, 1.00, .28), (-1.36, 1.20, .26), (-1.10, 1.46, .22)], np.interp(U, [0, .3, .5, .72, .86, 1], [.06, .17, .08, .19, .13, 0]), o=12, open=.02, hl=0, col=('#c6d2f2', '#a3b2e0', '#7484bd')), free([(.26, 1.27, .0), (.16, 1.50, .02), (-.02, 1.56, .04), (-.20, 1.54, .06)], .07, o=11, open=.1), free([(.28, 1.27, .0), (.42, 1.44, .02), (.60, 1.42, .06)], .12, o=11, open=.1)]
    d = [(-.50, ('#e2c4cc', '#c79fa6', '#96717f')), (.05, ROSE), (.36, own), (1.5, own)]
    return dict(S=S, locks=L, dye=d, spots=[(arc(S, t, .95, t * 1.04, .74), 2.0) for t in (-1.2, -.95, -.52, -.40, .55, .9, 1.4, -1.9, 2.2, -2.7)])


new('6', ('#fff2c4', '#f2d592', '#c5a26a', '#4a3524'), '#7d8fce', ([0, .6, .9, 1.1, 1.5, 2.1, PI], [.46, .44, .36, .06, -.14, -.36, -.46]), h06(), brow=.60, browcol='#a88a54', line=SHORT)


# ---- 08: a sunburst of fat woolly cream locks
SH8 = ('#c9b48a', '#a8926a', '#87734e')
def h08():
    S = Skull(Y0=.35, TOP=1.12, AX=.80, FR=.80, BK=.96, e=2.3); j, r = R(8); L = []
    def one(t, y, up, ln, w, side=0.):
        o = S(t, y, .92); n = np.array([math.sin(t), 0, math.cos(t)]); sd = np.array([math.cos(t), 0, -math.sin(t)]); d = unit(n * math.cos(up) + np.array([0, math.sin(up), 0]) + sd * side); u = np.linspace(0, 1, 8)[:, None]; L.append((o + d * ln * u + np.array([0, -.16, 0]) * u ** 2.5, np.interp(np.linspace(0, 1, 8), [0, .25, .7, 1], [w * .62, w * .9, w, w * .9])))
    for x, a, ln, w in ((-.10, -.34, 1.00, .36), (.12, .20, 1.02, .36), (-.34, -.80, .98, .36), (.36, .74, .98, .36), (-.54, -1.14, .92, .36), (.56, 1.12, .92, .36)): z = .74 - .5 * abs(x) ** 1.6; u = np.linspace(0, 1, 8)[:, None]; T = np.array([math.sin(a) * ln, math.cos(a) * ln, -.34]); L.append((np.array([x, .64, z]) + T * u + np.array([0, 0, .16]) * np.sin(PI * u) + np.array([0, -.10, 0]) * u ** 3, np.interp(np.linspace(0, 1, 8), [0, .25, .7, 1], [w * .6, w * .9, w, w * .88])))
    for sg in (-1, 1):
        for t, y, up, ln, w in ((1.06, .56, .50, .84, .36), (1.16, .32, .14, .84, .37), (1.30, .08, -.22, .78, .36), (1.56, -.12, -.60, .66, .32)): one(sg * t, y, up, ln, w, sg * .35)
        for t, y, up, ln in ((1.55, .72, .62, .78), (1.62, .38, .20, .74), (1.95, .60, .42, .74), (2.0, .24, .02, .72), (2.05, -.12, -.40, .64), (2.35, .74, .60, .74), (2.42, .40, .22, .74), (2.45, .04, -.18, .68), (2.5, -.30, -.70, .54), (2.85, .58, .44, .74), (2.88, .20, .02, .72), (2.92, -.16, -.45, .60)): one(sg * t, y + j(.03), up, ln + .06, .40, sg * .55 * (3.1 - t))
        for t, y, up, ln in ((.75, .96, 1.05, .78), (1.4, 1.0, 1.0, .76), (2.1, 1.0, 1.0, .74), (2.75, 1.0, .95, .74)): one(sg * t, y, up, ln + .08, .38, sg * .3)
    for sg in (-1, 1): one(sg * 2.98, .22, .25, .72, .40, sg * -1.5); one(sg * 2.80, .52, .7, .74, .40, sg * -.8); one(sg * 2.80, -.10, -.6, .66, .38, sg * -.7); one(sg * 1.40, .46, .50, .80, .40, sg * 1.3); one(sg * 1.48, .16, -.10, .78, .40, sg * 1.3); one(sg * 1.45, .80, .9, .8, .40, sg * .9)
    one(PI, .50, .95, .74, .38); one(PI, .10, -.75, .66, .38); one(PI, -.30, -1.0, .52, .32); one(PI, .86, 1.1, .76, .38)
    return dict(S=S, locks=[], extra=tubes(L, wool=.16), teeth=.05, dye=[(-2, SH8), (2, SH8)])


new('8', ('#fffaec', '#f7ebcd', '#c9b48a', '#4c3d26'), '#b07a2e', ([0, .4, .75, .95, 1.1, 1.3, 1.7, 2.2, PI], [.64, .64, .56, .40, .14, .02, -.10, -.36, -.46]), h08(), skin='skinw', brow=.9, browcol='#a08a5c', line=SHORT)


# ---- 09: a dark green bob, parted far over, the long side hiding one eye
def h09():
    S = Skull(Y0=.22, TOP=1.42, AX=.99, FR=.99, BK=1.08, e=1.9, tuck=.22); j, r = R(9); L = []
    for t, y, w, b, o in ((-1.42, -.60, .60, .06, 4), (-1.16, -.84, .62, .04, 5), (-.90, -.66, .60, .0, 6), (-.62, -.58, .60, -.04, 7), (-.34, -.46, .56, -.06, 8), (-.08, -.12, .42, -.04, 9), (.14, .18, .30, .0, 10)): L.append(fall(S, .36, 1.40, t, y, w, .06, .0, bow=b, o=o, e=1.05, open=.55))
    for t, y, w, b, o in ((.56, .10, .22, .06, 9), (.70, -.22, .28, .08, 8), (.86, -.46, .34, .08, 7), (1.04, -.38, .36, .06, 6), (1.22, -.56, .40, .04, 5)): L.append(fall(S, .42, 1.40, t, y, w * 1.2, .05, .0, bow=b, o=o, e=.9, open=.5))
    for sg in (-1, 1):
        for t, y, o in ((1.45, -.46, 4), (1.62, -.58, 3), (1.82, -.44, 4), (2.05, -.60, 3), (2.30, -.50, 4), (2.55, -.72, 3), (2.82, -.60, 4)): L.append(fall(S, sg * t * .80, 1.24, sg * t, y + j(.04), .46, .05, .02, o=o, open=.5))
        for t, y in ((2.35, -.90), (2.65, -1.0), (2.95, -.94)): L.append(fall(S, sg * t, -.1, sg * t, y, .30, .0, .0, o=1))
    L.append(fall(S, PI, 1.26, PI, -.70, .48, .05, .02, o=5, open=.5))
    return dict(S=S, locks=L, teeth=.01, rim=.10, spots=[(arc(S, t, y, t * 1.05 - .02, y - d, 1.09), w) for t, y, d, w in ((-1.15, .78, .30, 2.6), (-1.0, .74, .20, 2.), (-.72, .86, .34, 3.), (-.60, .80, .22, 2.), (-.36, .84, .26, 3.), (-.28, .76, .16, 2.), (.72, .86, .26, 2.4), (.90, .82, .24, 2.6), (1.3, .8, .28, 2.6), (1.55, .8, .24, 2.4), (-1.6, .8, .28, 2.6), (-2.0, .82, .26, 2.4), (2.1, .82, .28, 2.6), (2.6, .84, .28, 2.6), (-2.6, .82, .28, 2.6), (3.05, .84, .24, 2.4))])


new('9', ('#7fb0a4', '#2b413f', '#192726', '#0a1212'), '#2f9c96', ([0, .3, .6, .85, 1.05, 1.3, 1.6, 2.2, PI], [.66, .60, .46, .30, .02, -.24, -.30, -.48, -.56]), h09(), brow=.70, browcol='#1c2c2a', eyes='liner', line=SWEPT)


# ---- 10: a buzz cut with a razor-sharp hairline and lighter temples
H10 = ([0, .10, .36, .62, .70, .76, .84, 1.0, 1.12, 1.24, 1.40, 1.75, 2.3, PI], [.48, .50, .60, .68, .68, .52, .34, .24, -.02, .02, .10, .06, -.22, -.34])
def h10():
    S = Skull(Y0=.35, TOP=1.12, AX=.79, FR=.80, BK=.97, e=2.2, tuck=.08); low = tab(H10); T = np.linspace(.70, 2 * PI - .70, 160); up = lambda t: np.interp(np.abs(np.arctan2(np.sin(t), np.cos(t))), [.70, 1.2, 1.9, PI], [.68, .80, .84, .74])
    def extra(s, c, stage):
        if stage != 'shell': return
        for a, b in fh._runs((S(T, .45) - C0) @ s.R[2] > -.10, 4):
            g = T[a:b]; P_ = s.P(np.vstack([S(g, low(g) - .06, 1.01), S(g[::-1], up(g[::-1]), 1.004)])); A, B = s.P(np.array([0, .8, 0.])), s.P(np.array([0, -.3, 0.])); c.grad([P_], A, B, [(0, s.flat('#5a584c'), 1), (.55, s.flat('#4a483e'), 1), (1, s.flat('#38352d'), 1)]); c.line(s.P(S(g, up(g), 1.004)), s.lf * 1.3, s.hk, taper=(.05, .05))
    return dict(S=S, locks=[], extra=extra, rim=.10, teeth=0.)


new('10', ('#857a68', '#3b342b', '#262019', '#0e0b08'), '#a08a24', H10, h10(), skin='skind', brow=.85, browcol='#1d1712')


# ---- 20: short brown hair standing on end, a high round forehead, great big eyes
def h20():
    S = Skull(Y0=.45, TOP=1.22, AX=.84, FR=.82, BK=.98, e=2.4, tuck=.10); j, r = R(20); L = []; hem = tab(H20)
    for i in range(150):
        y = 1.22 - 1.45 * ((i + .5) / 150) ** 1.1; t = i * 2.39996; t = math.atan2(math.sin(t), math.cos(t))
        if y > float(hem(t)) + .10: L.append(dict(spike(S, t, y, r.uniform(.17, .30), r.uniform(.14, .20), float(np.interp(y, [-.3, .6, 1.2], [-.25, .30, .72])) + j(.12), j(.35), .1, o=0, open=.4), hl=0))
    for t in span(-.98, .98, 21): L.append(dict(spike(S, t, float(hem(t)) + .10, .22 + abs(j(.05)), .17, .88, j(.3), o=1, open=.60), hl=0))
    return dict(S=S, locks=L, teeth=.035, upright=1, rim=.22)


H20 = ([0, .3, .6, .82, .96, 1.08, 1.2, 1.4, 1.8, 2.3, PI], [.80, .78, .70, .56, .36, .10, -.08, .08, .04, -.22, -.34])
new('20', ('#8b7550', '#5c4a2e', '#3a2e1b', '#140e07'), '#26362a', H20, h20(), skin='skinw', brow=1.0, browcol='#3a2e1b', eyes='huge', clean=True)


# ---- 27: a dark violet storm of a mane, blown back in blades with bright edges, a ragged fringe
def h27():
    S = Skull(Y0=.30, TOP=1.28, AX=.94, FR=.94, BK=1.04, tuck=.10); j, r = R(27); L = []; DK = ('#5a4470', '#2e2140', '#1b1326'); PU = ('#b57cc4', '#6d3c80', '#46255a')
    for t, y, w, b in ((-1.12, -.36, .40, 0), (-.88, -.04, .38, .05), (-.62, -.22, .40, .08), (-.36, .14, .34, .06), (-.10, -.04, .38, .08), (.16, .16, .32, -.05), (.42, .04, .36, -.08), (.70, .14, .34, -.05), (.90, -.20, .38, -.04), (1.14, -.42, .38, 0)): L.append(fall(S, t * .80, .90, t + .04, y, w * 1.15, .05, .05, o=3, bow=b, col=DK, hl=0, open=.4))
    def blade(a, b, w, o, u1=.42, m=None): a, b = np.array(a, float), np.array(b, float); m = np.array(m) if m is not None else (a + b) / 2 + np.array([0, .14, 0]); L.append(free([a, m, b], _w(w, .55, .40, 1.25), o=o, root=(DK, u1), col=PU, open=.30, ln=float(np.linalg.norm(b - a)) * .95, edge='#b985c6'))
    for a, b, w, o in (((-.55, .78, .58), (-.80, 1.44, .10), .34, 4), ((-.34, .84, .68), (-.52, 1.62, .10), .38, 5), ((-.10, .86, .72), (-.10, 1.72, -.02), .42, 6), ((.16, .86, .70), (.40, 2.02, -.16), .50, 7), ((.40, .84, .64), (.92, 1.84, -.26), .48, 6), ((.60, .76, .52), (1.26, 1.50, -.30), .44, 5), ((.72, .60, .40), (1.40, 1.14, -.34), .42, 4), ((.78, .40, .28), (1.36, .74, -.34), .38, 3), ((-.70, .60, .44), (-1.10, 1.14, -.10), .36, 4), ((-.78, .40, .30), (-1.18, .76, -.20), .36, 3)): blade(a, b, w, o)
    for x, y, z, X, Y, Z, w, o in ((-.42, 1.08, .0, -.60, 1.72, -.90, .46, 6), (.05, 1.18, .05, .10, 1.98, -.84, .50, 7), (.46, 1.06, .0, .76, 1.70, -.96, .46, 6), (-.72, .74, -.20, -1.06, 1.24, -1.12, .46, 5), (-.26, .92, -.62, -.36, 1.50, -1.50, .50, 5), (.26, .92, -.62, .46, 1.58, -1.46, .50, 5), (.74, .74, -.20, 1.14, 1.28, -1.06, .46, 5), (-.72, .40, -.45, -1.04, .74, -1.32, .46, 4), (0, .62, -.92, .04, 1.08, -1.74, .52, 4), (.72, .40, -.45, 1.08, .80, -1.30, .46, 4), (-.46, .30, -.85, -.62, .56, -1.60, .48, 3), (.46, .30, -.85, .68, .62, -1.58, .48, 3), (-.74, .06, -.40, -1.02, .24, -1.14, .42, 2), (.74, .06, -.40, 1.06, .28, -1.12, .42, 2), (0, .06, -.98, -.04, .24, -1.60, .48, 2)): blade((x, y, z), (X, Y, Z), w, 9 - o, .42)
    for x, y, X, Y, w, o in ((-.52, .62, -.86, 1.34, .44, 13), (-.18, .70, -.26, 1.56, .46, 14), (.20, .70, .34, 1.62, .46, 14), (.54, .62, .92, 1.38, .44, 13), (-.68, .34, -1.08, .92, .42, 15), (-.36, .36, -.58, 1.08, .46, 16), (.0, .40, .06, 1.18, .48, 17), (.38, .36, .62, 1.10, .46, 16), (.70, .34, 1.12, .96, .42, 15), (-.56, .04, -.92, .56, .42, 18), (-.20, .06, -.30, .72, .46, 19), (.20, .06, .34, .74, .46, 19), (.58, .04, .96, .58, .42, 18)): z = -.98 + .55 * x * x; blade((x, y, z), (X, Y, z - .52), w, o, .40)
    for sg in (-1, 1):
        for t, y0, y, w, fl, o in ((1.30, .4, -.30, .34, .10, 1), (1.52, .3, -.16, .34, .20, 1), (1.76, .2, -.40, .36, .22, 1), (2.05, .1, -.52, .38, .24, 1), (2.35, .05, -.74, .40, .20, 0), (2.65, .0, -.92, .40, .14, 0), (2.95, .0, -1.05, .40, .10, 0)): L.append(fall(S, sg * t, y0, sg * t, y + j(.04), w, .04, fl, .06, o=o, col=DK, hl=0))
    return dict(S=S, locks=L, upright=1, teeth=.03, lines=[(arc(S, t, .92, t + .10, 1.02, 1.05, 0, 6), 1.8, ('#a887b8',) * 3) for t in (-.62, -.56, -.50, .30, .36)])


new('27', ('#7d5f92', '#2e2140', '#1b1326', '#0d0814'), '#8a4aa8', ([0, .6, .9, 1.1, 1.5, 2.1, PI], [.46, .44, .36, .06, -.12, -.34, -.44]), h27(), brow=.95, browcol='#2a1d38', eyes='liner', line=SHORT)


# ---- 29: black hair swept up into a ragged crown, four loose threads on the brow, grey glasses
def h29():
    S = Skull(Y0=.42, TOP=1.28, AX=.86, FR=.82, BK=1.00, e=2.7); j, r = R(29)
    def top(x, z): k = 1 - .20 * max(0, -z) ** 1.5; a = 1.06 * x; return a * (1 - .05 * max(0, -z)), (float(np.interp(a, [-1.06, -.9, -.65, -.35, 0, .35, .65, .9, 1.06], [1.02, 1.30, 1.56, 1.74, 1.84, 1.80, 1.62, 1.34, 1.06])) - .5) * k + .5
    L = plume(j, 14, top, -.74, .62, .62, .64, .27, .10, 29, rag=.10, open=.50)
    for sg in (-1, 1):
        for t, y0, y1, fl, o in ((1.24, .42, .84, .22, 4), (1.34, .20, .60, .26, 3), (1.46, .04, .42, .24, 2), (1.55, .46, .96, .28, 4), (1.70, .16, .66, .30, 3), (1.85, -.06, .40, .26, 2), (2.0, .44, .98, .28, 4), (2.15, .12, .64, .30, 3), (2.4, -.12, .36, .24, 2), (2.45, .44, .98, .26, 4), (2.65, .10, .62, .28, 3), (2.9, -.18, .30, .22, 2), (2.95, .42, .96, .26, 4)): L.append(rise(S, sg * t, y0, sg * (t + .06), y1 + j(.05), .32, .05, fl, .04, o=o - 3, open=.45, ln=y1 - y0 + .10))
    L.append(rise(S, PI, .08, PI, .62, .34, .06, .28, o=0))
    for x0, x1, y1 in ((-.36, -.50, .22), (-.13, -.16, .26), (.10, .17, .24), (.33, .45, .17)): L.append(free([(x0, .68, .80), (x0 * .94 - .01, .56, .85), ((x0 + x1) / 2, .40, .84), (x1, y1, .80 - .3 * abs(x1) ** 2)], _w(.055, .8, .4, 1.6), o=20, open=.02, hl=0))
    def extra(s, c, stage):
        if stage != 'face' or s.R[2, 2] < -.2: return
        zf = lambda x, y: .90 - .62 * abs(x) ** 2.0; q3 = lambda q: s.P(np.array([(x, y, zf(x, y)) for x, y in q])); gr, dk, lt = s.flat('#a4abc0'), s.flat('#6d7590'), s.flat('#e4e8f2')
        for e in (-1, 1):
            if float((s.R @ np.array([e, 0, .15]))[2]) > -.02:
                a = s.P(np.array([(e * .62, .08, .64), (e * .76, .07, .30), (e * .78, .04, -.05)])); c.line(a, max(1.8, s.s * .085), s.ink, taper=(0, .1)); c.line(a, max(1., s.s * .050), gr, taper=(0, .1))
            if s.H.facing(.325 * e, 0.) < .02: continue
            bx = lambda g: q3([(e * x, y) for x, y in ((.115 - g, .085 + g), (.36, .100 + g), (.60 + g, .105 + g), (.625 + g, .06), (.60 + g, -.105 - g), (.56, -.130 - g), (.19, -.130 - g), (.135 - g, -.10 - g))]); O, I = bx(.034), bx(0.); kit.outline(c, O, s.lf * 1.5, s.ink); c.fill([O, I], gr, evenodd=True); c.fill(I, s.flat('#dfe6f4'), .20); c.line(I, s.lf * 1.0, s.ink, closed=True, taper=(0, 0))
            if s.s > 13: c.fill(q3([(e * .30, .09), (e * .38, .09), (e * .26, -.12), (e * .19, -.12)]) if e > 0 else q3([(-.42, .09), (-.34, .09), (-.46, -.12), (-.53, -.12)]), lt, .40)
        b = q3([(-.085, .062), (.085, .062), (.085, .004), (-.085, .004)]) + 0; kit.outline(c, b, s.lf * 1.4, s.ink); c.fill(b, dk)
    L = _long(L); return dict(S=S, locks=L, extra=extra, upright=1, cast=1, spots=[(arc(S, t, y, t * 1.03, y - .13, 1.12), 2.0) for t, y in ((-.62, 1.06), (-.52, 1.02), (-.30, 1.12), (.22, 1.14), (.34, 1.10), (.62, 1.0), (.78, .96))])


new('29', ('#74747f', '#2a292f', '#151419', '#060608'), '#5f6c86', ([0, .10, .4, .8, .98, 1.08, 1.2, 1.4, 1.8, 2.4, PI], [.56, .60, .66, .62, .46, .14, .02, .10, .04, -.24, -.36]), h29(), brow=.90, browcol='#17161a', line=SHORT)


# ---- 33: black, combed flat across from a high forehead, one hook of hair hanging loose
def h33():
    S = Skull(Y0=.40, TOP=1.22, AX=.82, FR=.82, BK=1.0, e=2.5, tuck=.10); j, r = R(33); L = []
    for t in span(-.88, .92, 17): d = (.24 if t > -.55 else -.16); y = float(np.interp(t, [-.88, -.55, 0, .5, .92], [.56, .70, .79, .76, .58])); L.append(dict(rise(S, t, y + j(.015), t + d, y + .32 + j(.03), .22, .015, .0, .0, root=.7, o=6, open=.75), hl=0))
    for t in span(1.02, 2 * PI - 1.02, 23):
        a = abs(math.atan2(math.sin(t), math.cos(t))); d = .30 if t < PI else -.30; low = float(np.interp(a, [1.0, 1.15, 1.30, 1.45, 1.7, 2.3, PI], [.40, .16, .02, .16, .06, -.24, -.34])); L.append(fall(S, t - d * .8, .62, t, low + j(.02), .24, .02, .01, o=2, open=.75, hl=0))
    L += [free([(.26, .80, .79), (.44, .74, .80), (.58, .55, .72), (.54, .28, .76)], _w(.19, .8, .3, 1.3), o=9, open=.10, hl=0), free([(.24, .78, .80), (.36, .72, .82), (.44, .60, .79), (.36, .47, .84)], _w(.10, .8, .3, 1.3), o=8, open=.10, hl=0), free([(.50, .72, .68), (.62, .60, .58), (.66, .46, .52)], _w(.10, .8, .3, 1.3), o=8, open=.1, hl=0)]
    ln = [(arc(S, -.56 + k * .03, .72 + .09 * k, .25 + .10 * k, .94 + .05 * k, 1.03, .0, 22), 1.4) for k in range(4)] + [(arc(S, sg * .85, .66 + .10 * k, sg * (1.7 + .1 * k), .44 + .10 * k, 1.02), 1.2) for sg in (-1, 1) for k in range(4)]
    return dict(S=S, locks=L, teeth=.012, fine=.8, rim=.08, upright=1, lines=ln, spots=[(arc(S, t, y, t + .12, y + .05, 1.04, 0, 6), 2.0) for t, y in ((-.34, .92), (-.26, .98), (.02, 1.0), (.14, 1.0), (.36, .98), (.48, .94))])


new('33', ('#77777f', '#2e2e31', '#18181b', '#070708'), '#5c6470', ([0, .5, .8, .95, 1.05, 1.18, 1.32, 1.5, 1.8, 2.3, PI], [.78, .74, .60, .44, .20, .02, .10, .16, .04, -.22, -.32]), h33(), skin='skinw', brow=1.35, browcol='#161618', eyes='liner')


# ---- 59: black spikes, a flame of orange above the brow, orange lids, a star in each eye
def h59():
    S = Skull(Y0=.45, TOP=1.22, AX=.80, FR=.80, BK=.97, e=2.6); j, r = R(59)
    def top(x, z): k = 1 - .18 * max(0, -z) ** 1.5; a = .98 * x; return a, (float(np.interp(a, [-.98, -.8, -.5, -.2, .1, .4, .7, .98], [1.02, 1.36, 1.56, 1.70, 1.92, 1.80, 1.52, 1.10])) - .5) * k + .5
    L = plume(j, 8, top, -.74, .60, .62, .62, .32, .10, 59, rag=.17, open=.55, late=.10)
    for sg in (-1, 1):
        for t, y0, y1, fl, o in ((1.16, .50, .96, .14, 3), (1.34, .22, .66, .12, 2), (1.55, .48, .96, .20, 3), (1.75, .10, .58, .16, 1), (2.0, .46, .96, .22, 3), (2.2, .06, .56, .18, 1), (2.45, .46, .98, .22, 3), (2.65, .02, .52, .18, 1), (2.95, .42, .94, .22, 3), (3.05, -.02, .46, .16, 1)): L.append(rise(S, sg * t, y0, sg * (t + .10), y1 + j(.06), .34, .04, fl, .04, o=o - 3, open=.5, ln=y1 - y0 + .16))
    OR = ('#ff9a62', '#e8522a', '#a8301a')
    for x0, x1, y1, w, o in ((-.42, -.50, .98, .24, 20), (.42, .50, 1.00, .24, 20), (-.27, -.36, 1.20, .28, 21), (.28, .36, 1.16, .28, 21), (-.13, -.12, 1.10, .28, 22), (.15, .20, 1.24, .28, 22), (.0, .04, 1.52, .38, 21)): L.append(free([(x0, .60 - .10 * (abs(x0) < .2), .75 - .35 * x0 * x0), ((x0 + x1) / 2, .84, .73 - .3 * x0 * x0), (x1, y1, .54)], _w(w * 1.1, .30, .28, 1.15), o=o, open=.35, col=OR, hl=1, cut=.12))
    L = _long(L); return dict(S=S, locks=L, upright=1, shaved=(SHAVED, .70), teeth=.03, rim=.12)


new('59', ('#5f5a62', '#26222a', '#131016', '#070508'), '#8c3428', ([0, .15, .5, .85, 1.0, 1.1, 1.3, 1.7, 2.3, PI], [.56, .60, .64, .60, .44, .30, .26, .22, -.06, -.16]), h59(), skin='skint', brow=1.35, browcol='#17131a', eyes='star', line=SHORT)


# ---- 77: a dark centre-parted bob over a white headband with a blue cherry blossom
def h77():
    S = Skull(Y0=.22, TOP=1.40, AX=.99, FR=.99, BK=1.08, e=1.9, tuck=.22); j, r = R(77); L = []
    for sg in (-1, 1):
        for t, y, w, b, o in ((.44, .28, .18, .14, 10), (.56, -.02, .24, .15, 9), (.70, -.42, .30, .14, 8), (.86, -.56, .36, .12, 7), (1.04, -.44, .38, .08, 6), (1.22, -.54, .40, .05, 5)): L.append(fall(S, sg * .03, 1.38, sg * t, y, w * 1.3, .06, .0, bow=sg * b, o=o, e=.62, open=.45))
        for t, y, o in ((1.42, -.40, 4), (1.60, -.52, 3), (1.80, -.38, 4), (2.02, -.54, 3), (2.28, -.44, 4), (2.54, -.62, 3), (2.82, -.52, 4)): L.append(fall(S, sg * t * .78, 1.24, sg * t, y + j(.04), .46, .05, .02, o=o, open=.5))
        for t, y in ((2.30, -.82), (2.60, -.96), (2.92, -1.04)): L.append(fall(S, sg * t, -.1, sg * t, y, .32, .0, .0, o=1))
    L.append(fall(S, PI, 1.26, PI, -.60, .48, .05, .02, o=5, open=.5))
    for y in (1.26, 1.10, .95): L += [free([(0, y - .07, .60 + (1.26 - y) * .75), (sg * .10, y - .01, .60 + (1.26 - y) * .75), (sg * .24, y - .02, .54 + (1.26 - y) * .75)], _w(.045, .9, .3, 1.3), o=12, open=.02, hl=0, col=('#17151d',) * 3) for sg in (-1, 1)]
    def extra(s, c, stage):
        if stage != 'face': return
        H_ = s.H; t = np.linspace(-1.9, 1.9, 70); ring = lambda t, y, k=1.05: np.stack([np.sin(t) * np.interp(y, H_.yy, H_.A) * k, y + 0 * t, np.cos(t) * np.where(np.cos(t) > 0, np.interp(y, H_.yy, H_.F), np.interp(y, H_.yy, H_.B)) * k], -1)
        for a, b in fh._runs((ring(t, .4) - [0, .4, 0]) @ s.R[2] > .02, 4): g = t[a:b]; P_ = np.vstack([s.P(ring(g, .235 + 0 * g)), s.P(ring(g[::-1], .585 + 0 * g))]); kit.outline(c, P_, s.lf * 1.6, s.ink); c.fill(P_, s.flat('#e9ebf6')); c.clip(P_); c.fill(np.vstack([s.P(ring(g, .20 + 0 * g)), s.P(ring(g[::-1], .285 + 0 * g))]), s.flat('#c3c8e0'), .9); c.unclip()
        ct = .30; F3 = lambda x, y: ring(np.array([ct + x / .80]), np.array([.41 + y]), 1.06)[0]
        if float((ring(np.array([ct]), np.array([.41]))[0] - [0, .41, 0]) @ s.R[2]) > .12:
            bl = s.flat('#2f55ae')
            for k in range(5):
                a = PI / 2 + k * 2 * PI / 5; pt = [(.012, 0), (.05, -.034), (.088, -.040), (.116, -.020), (.100, 0), (.116, .020), (.088, .040), (.05, .034)]; c.fill(spl(s.P(np.array([F3(r_ * math.cos(a) - v * math.sin(a), r_ * math.sin(a) + v * math.cos(a)) for r_, v in pt])), True, n=3) if s.s > 14 else s.P(np.array([F3(r_ * math.cos(a) - v * math.sin(a), r_ * math.sin(a) + v * math.cos(a)) for r_, v in pt])), bl)
                if s.s > 20: c.line(s.P(np.array([F3(0, 0), F3(.05 * math.cos(a), .05 * math.sin(a))])), max(.7, s.s * .010), '#ffffff', taper=(0, .1))
    return dict(S=S, locks=L, extra=extra, teeth=.01, rim=.10, spots=[(arc(S, t, y, t * 1.04, y - .15, 1.09), 2.2) for t, y in ((-1.1, .80), (-1.0, .84), (-.90, .80), (-.78, .84), (.78, .84), (.90, .80), (1.0, .84), (1.1, .80), (1.7, .84), (1.8, .8), (-1.7, .84), (-1.8, .8), (2.6, .84), (-2.6, .84))])


new('77', ('#8a8499', '#3a3645', '#221f2b', '#0e0c13'), '#4a62a8', ([0, .25, .45, .7, .95, 1.2, 1.5, 2.2, PI], [.76, .70, .56, .34, .04, -.20, -.28, -.48, -.56]), h77(), brow=.65, browcol='#2a2734', line=SWEPT)


# ---- 98: a blunt cream bob with ruler-straight green ends, longest in front of the ears
H98 = ([0, .60, .625, .80, 1.1, 1.5, 2.0, 2.6, PI], [.17, .17, -.84, -.78, -.66, -.52, -.42, -.36, -.34])
G98 = ([0, .60, .625, 1.1, 2.0, PI], [.41, .41, .10, .06, .10, .12])
def h98():
    S = Skull(Y0=.25, TOP=1.36, AX=1.0, FR=1.0, BK=1.08, e=2.25, tuck=.03); r = np.random.default_rng(98); hem, gr = tab(H98), tab(G98); GRN = ('#c0e894', '#8ac866', '#57923f')
    def extra(s, c, stage):
        if stage != 'shell': return
        T = np.linspace(-PI, PI, 420); jag = r_jag; top = gr(T) + jag
        for a, b in fh._runs((S(T, .2) - [0, .2, -.05]) @ s.R[2] > -.10, 4):
            g = T[a:b]; P_ = s.P(np.vstack([S(g, top[a:b], 1.004), S(g[::-1], hem(g[::-1]) - .05, 1.004)])); c.fill(P_, s.tone(GRN)[1])
            c.fill(s.P(np.vstack([S(g, hem(g) + (gr(g) - hem(g)) * (.30 + 4 * np.abs(jag[a:b])), 1.005), S(g[::-1], hem(g[::-1]) - .05, 1.005)])), s.tone(GRN)[2], .45)
        if s.s > 10:
            for t, u0, u1, w in FINE: y0, y1 = float(hem(t)), float(gr(t)); s.stroke(c, S(t + 0 * U, y0 + (y1 - y0) * (u0 + (u1 - u0) * U), 1.006), s.lf * w, '#2f5a26', (.05, .5), .05, .85)
    r_jag = np.where(np.arange(420) % 2, .055, -.02) * r.uniform(.4, 1.3, 420); FINE = [(t, 0., r.uniform(.35, .95), r.uniform(.5, 1.0)) for t in np.linspace(-PI, PI, 170) + r.normal(0, .008, 170)]
    ln = [(arc(S, t * .92, float(r.uniform(.72, 1.22)), t, float(gr(t)) - .05, 1.004, .0, 24), 1.0) for t in np.r_[(-.47, -.30, -.15, .02, .17, .33, .48), np.linspace(.66, 2 * PI - .66, 21)] for t in [math.atan2(math.sin(t), math.cos(t))]] + [(arc(S, sg * .612, 1.0, sg * .612, .16, 1.006), 1.8) for sg in (-1, 1)]
    z = np.linspace(.72, 1.18, 9); pa = [(S(np.where(np.arange(9) % 2, .05, -.05), z, 1.02), 1.4, ('#8a6c44',) * 3)] + [(arc(S, sg * .02, y, sg * .16, y - .05, 1.02, 0, 6), 1.2, ('#8a6c44',) * 3) for sg in (-1, 1) for y in (1.20, 1.12, 1.02)]
    W_ = [(arc(S, t, y, t * 1.03, y - .22, 1.01), 3.2) for t, y in ((-1.05, .78), (-.98, .70), (-.40, .72), (-.34, .66), (.34, .72), (.42, .66), (.98, .78), (1.08, .70), (1.7, .76), (1.78, .68), (-1.7, .76), (-1.78, .68), (2.5, .76), (-2.5, .76), (2.58, .68))]
    return dict(S=S, locks=[], extra=extra, teeth=0., rim=.07, long=True, lines=ln + pa, spots=W_, dye=[(.05, GRN), (.12, ('#fffaea', '#f6e9cf', '#cdb994'))])


new('98', ('#fffaea', '#f6e9cf', '#cdb994', '#4a4030'), '#5fae3e', H98, h98(), brow=.55, browcol='#a8c878', eyes='liner', line=SHORT)


# ---- eyes of their own
def _star(cel, H_, e, s, ink, iris, *a, **k):
    if H_.facing(.325 * e, 0.) < .10: return
    P_ = lambda q: H_.P(spl(np.array([(e * x, y) for x, y in q]), n=5), .012); cel.line(P_([(.16, .075), (.27, .118), (.40, .130), (.55, .085)]), s * .050, '#f0602c', taper=(.3, .4), press=0)
    look = k.get("look", (0, 0)); cx, cy = e * .318 + look[0] * .05, .002 + look[1] * .03
    for dx, dy in ((.034, 0), (0, .046)): cel.fill(H_.P(np.array([(cx - dx, cy - dy), (cx - dy * .16, cy + dx * .16), (cx + dx, cy + dy), (cx + dy * .16, cy - dx * .16)]), .009), '#ffffff')


mu.EYES['huge'] = mu._round(.172, .118)
_marksP = fh.face_marks
def _marks(cel, H_, char, s, li, lf, ink, skin, hi, pal, expr, sd):
    kind = WHO.get(char, {}).get('eyes') if char in NUM else None; keep = fh.eye, fh.eye_sharp; off = any(expr.get(k) for k in ('shut', 'wide', 'dead'))
    if kind in mu.EYES and not off: fh.eye = fh.eye_sharp = mu.EYES[kind]
    try: _marksP(cel, H_, char, s, li, lf, ink, skin, hi, pal, expr, sd)
    finally: fh.eye, fh.eye_sharp = keep
    if off or s < 13: return
    if kind == 'star':
        for e in (-1, 1): _star(cel, H_, e, s, ink, fh.IRIS[char], look=expr.get('look', (0, 0)))
    if kind == 'liner':
        for e in (-1, 1):
            if H_.facing(.325 * e, 0.) > .12: cel.line(H_.P(spl(np.array([(e * .15, -.004), (e * .24, .038), (e * .36, .058), (e * .48, .040), (e * .60, .066)]), n=5), .008), max(1., s * .034), ink, taper=(.3, .4))


fh.face_marks = _marks


def player(n, **sp): return rn.Fig(n, spec=sp or None, seed=SEED[n])
ALL = {n: functools.partial(player, n) for n in NUM}; mt_.ALL.update(ALL); mt_.OWN.update({n: mu.REST for n in NUM})


def _job(a): n, k, kw = a; cv2.setNumThreads(1); return rn.shot(player(n), *k, **kw)
def _pool(J, f='_job'):
    from multiprocessing import Pool
    from duel import pxg as me
    with Pool(4) as p: return p.map(getattr(me, f), J, chunksize=1)


def heads(*names):
    """four sides of each head, for checking"""
    names = names or tuple(NUM); T = (PI, PI * .80, PI * .5, 0.); A = _pool([(n, ('stand', h, 1.70, 3., 3000), dict(w=560, hh=1080)) for n in names for h in T]); rows = [np.hstack([im[130:790] for im in A[i * 4:i * 4 + 4]]) for i in range(len(names))]
    comp.save('qa/duel/pxg_heads_%s.jpg' % names[0], cv2.resize(comp.to8(np.vstack(rows), 0), None, fx=.75, fy=.75, interpolation=cv2.INTER_AREA), 92)


OUT = 'out/paris_x_gen'
def fname(n): return '%s/number%s_sheet.png' % (OUT, NUM[n].zfill(2))
def _sheet(n): cv2.setNumThreads(1); rn.sheet(player(n), fname(n), 'stand', ('calm', 'angry'), ('#5b86c8', '#26304e'), face=(4700, .085)); return n
def sheets(*names): os.makedirs(OUT, exist_ok=True); print('made', _pool(names or tuple(NUM), '_sheet'))


def _one(n): cv2.setNumThreads(1); F = player(n); return [[rn.shot(F, 'stand', h, 1.04, 6., 2350, w=460, hh=1080, bg=b) for b in ('#000000', '#ffffff')] for h in (PI * .95, 0.)]


def team():
    """the whole squad, front and back, in rising order of number"""
    sq = sorted(NUM, key=lambda n: int(NUM[n])); A = [[(b, np.clip(1 - (w - b).mean(-1, keepdims=True), 0, 1)) for b, w in q] for q in _pool(sq, '_one')]; os.makedirs(OUT, exist_ok=True); st = (3840 - 460) / (GRID - 1.); y = np.linspace(0, 1, 2160)[:, None, None]
    for k, (name, bg) in enumerate((('team', rgb('#6fa8dc') * (1 - y) + rgb('#1b2450') * y), ('team_backs', rgb('#c4c8d8') + 0 * y))):
        im = np.broadcast_to(bg, (2160, 3840, 3)).astype(np.float32).copy()
        for i, q in enumerate(A): c, a = q[k]; x, yy = int(round((i % GRID) * st)), 1080 * (i // GRID); im[yy:yy + 1080, x:x + 460] = c + im[yy:yy + 1080, x:x + 460] * (1 - a)
        comp.save(OUT + '/%s.png' % name, comp.to8(im if not k else cv2.resize(im, (1920, 1080), interpolation=cv2.INTER_AREA), 0))


if __name__ == '__main__':
    from duel import pxg as me
    getattr(me, sys.argv[1])(*sys.argv[2:])
