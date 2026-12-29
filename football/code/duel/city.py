"""The Manshine City squad: 17 players of medium build in the teal and blue kit, hair read off the owner's pictures.
  player('c07') -> Fig       names: c01 c02 c03 c04 c05 c06 c07 c08 c09 c14 c17 c20 c30 c36 c44 c51 c72, and m11 (number 11, from duel.snow)
  python -m duel.city heads [NAME ...] | sheets [NAME ...] | team"""
import os, sys, math, functools
os.environ.setdefault('NUMBA_NUM_THREADS', '1'); os.environ.setdefault('OMP_NUM_THREADS', '1')
import numpy as np, cv2
from duel import munchen as mu, snow as sn, pxg as px
from duel.munchen import *
from duel.hair import C0, _w
from duel.pxg import tube, tubes, geo, _long, FADE
from scipy.interpolate import CubicSpline
NUM = {}; GRID = 9
KITC = dict(cloth='msblue', shorts='kitwhite', trim='msblue', sock='msteal', boot='aceblk', snug=.94)


def new(no, cols, iris, hem, hair, skin='skina', brow=.75, browcol=None, eyes=None, line=None, nose=(.105, -.06, -.40, -.46, .15), **who):
    n = 'c%02d' % int(no); NUM[n] = str(no); add(n, BODY, dict(a=FACE, nose=nose, ear=(.715, .10, -.32, -.10)), cols, iris, lambda r: [], dict(KITC, skin=skin), no=str(no), ink='msblue', cheek=0, brow=brow, browcol=browcol or cols[2], line=line or hem, eyes=eyes, city=True, **who)
    ac.KITS[n] = str(no); ac.BODY[n] = sn.CityBody; SEED[n] = 260 + int(no) % 37; SPECS[n] = {}; HAIR3[n] = dict(hair, hem=tab(hem))


CX, AX3 = np.array([0, .22, -.08]), np.array([.90, 1.02, .98])
def over(a, via, b, r=1.03, n=24):
    """a line lying on the head: from a, past via, to b"""
    f = lambda q: (np.asarray(q, float) - CX) / AX3; u = np.linspace(0, 1, n)[:, None]; A, V, B = f(a), f(via), f(b); ra, rb = np.linalg.norm(A), np.linalg.norm(B); d = (1 - u) ** 2 * unit(A) + 2 * u * (1 - u) * unit(V) * 1.2 + u * u * unit(B); return CX + d / np.linalg.norm(d, axis=1, keepdims=True) * (ra * (1 - u) + rb * u) * AX3 * r


def comb_(S, t, y, K): q = geo(S, t, y, K, 1.); return S(np.arctan2(q[:, 0], q[:, 2]), np.minimum(q[:, 1], S.top - .004), .995)
def on_head(s, c, rows, **kw):
    """ropes that lie on the head: only the stretch that faces us"""
    for i, (M, W) in sorted(enumerate(rows), key=lambda e: float((s.R @ e[1][0][len(e[1][0]) // 2])[2])):
        on = ((M - C0) / np.linalg.norm(M - C0, axis=1, keepdims=True)) @ s.R[2] > (.10 if s.R[2, 2] < 0 else -.02)
        for a, b in fh._runs(on, 9): tube(s, c, M[a:b], np.interp(np.linspace(a, b - 1, 10) / (len(M) - 1.), np.linspace(0, 1, len(W)), W), seed=i, **kw)


def sees(s, d, lim=-.18): return float((s.R @ unit(np.array(d, float)))[2]) > lim
def bun(s, c, at, r, tie):
    """a ball of hair with a band under it"""
    q = s.P(at); rr = r * s.s; up = s.P(at + np.array([0, .5, -.08])) - q; up = up / (np.hypot(*up) + 1e-6); nn_ = np.array([-up[1], up[0]]); a = np.linspace(0, 2 * PI, 40)[:-1]
    b = q + np.outer(np.cos(a) * 1.04, nn_) * rr + np.outer(np.sin(a) * .98, up) * rr; bd = np.array([q - up * rr * .80 + nn_ * rr * .74, q - up * rr * 1.22 + nn_ * rr * .84, q - up * rr * 1.22 - nn_ * rr * .84, q - up * rr * .80 - nn_ * rr * .74])
    kit.outline(c, bd, s.lo, s.ink); c.fill(bd, s.flat(tie)); kit.outline(c, b, s.lo, s.ink); c.fill(b, s.cols[1]); c.clip(b); c.fill([b, b + s.ld * rr * .30], s.cols[2], .8, evenodd=True); u = np.linspace(-1, 1, 12)
    for k in (-.75, -.4, -.05, .3, .65): c.line(q + np.outer((k + .10 * np.sign(k + .05) * (1 - u * u)), nn_) * rr + np.outer(u, up) * rr, s.lf * 1.1, s.cols[0], taper=(.35, .35), alpha=.9)
    c.unclip()


def braid(s, c, pts, W, n, end=.30, part=None):
    """a plait along a line in space"""
    pts = np.array(pts, float); f = CubicSpline(np.linspace(0, 1, len(pts)), pts); ax = lambda u: f(u) + np.multiply.outer(np.square(u), s.lag) * .3; ba, sh = s.cols[1], s.cols[2]; t = np.linspace(0, 2 * PI, 22)[:-1]
    vis = lambda u: part is None or (float((s.R @ (ax(u) - C0))[2]) > -.42) == (part == 'over')
    if end and vis(1.):
        q, d = s.P(ax(1.)), s.P(ax(1.)) - s.P(ax(.93)); d = d / (np.hypot(*d) + 1e-6); m = np.array([-d[1], d[0]]); P_ = np.array([q + (d * y + m * x) * s.s for x, y in ((-.05, -.05), (-.11, end * .5), (-.08, end), (-.02, end * .8), (.03, end * 1.1), (.09, end * .7), (.10, end * .4), (.05, -.05))]); kit.outline(c, P_, s.lo * .9, s.ink); c.fill(P_, ba)
    L_ = float(np.linalg.norm(np.diff(ax(np.linspace(0, 1, 30)), axis=0), axis=1).sum()) / n * s.s
    for i in range(n):
        u = (i + .5) / n
        if not vis(u): continue
        w = float(np.interp(u, np.linspace(0, 1, len(W)), W)); sg = 1 if i % 2 else -1; q = s.P(ax(u)); dn = s.P(ax(min(u + .03, 1.))) - s.P(ax(max(u - .03, 0))); dn = dn / (np.hypot(*dn) + 1e-6); m = np.array([-dn[1], dn[0]]); g = sg * .60; e1, e2 = dn * math.cos(g) + m * math.sin(g), m * math.cos(g) - dn * math.sin(g); o = q + m * sg * w * .25 * s.s
        b = o + np.outer(np.cos(t) * L_ * 1.75, e1) + np.outer(np.sin(t) * np.abs(np.sin(t)) ** .25 * max(w * .34 * s.s, L_ * .72), e2); c.line(b, s.lo * 1.3, s.ink, closed=True, taper=(0, 0)); c.fill(b, ba); c.clip(b); c.fill([b, b - np.array([-s.ld[0], .4]) * w * .5 * s.s], sh, .8, evenodd=True)
        if s.s > 13: [c.line(np.array([o - e1 * L_ * 1.2 + e2 * k * w * s.s, o + e1 * L_ * 1.2 + e2 * k * w * s.s]), s.lf * .8, s.cols[0], taper=(.4, .4), alpha=.7) for k in (-.08, .10)]
        c.unclip()


def fuzz(S, hem, n, seed, col, ln=.07, y1=1.22, w=1.1, k=1.01):
    """short strokes all over cropped hair"""
    r = np.random.default_rng(seed); L = []
    for _ in range(n):
        t, y = r.uniform(-PI, PI), r.uniform(-.2, y1)
        if y > float(tab(hem)(t)) + .08: L.append((arc(S, t, y, t + r.uniform(-.05, .05), y - ln * r.uniform(.7, 1.4), k, 0, 5), w, (col,) * 3))
    return L


def crest(j, S, prof, n, w, z0=-.74, z1=.62, seed=0, back=.10, rag=.10, zt=.60, sides=(), late=.10, drop=.2, open=.45, y0=.62):
    """hair standing on an outline seen from the front (x, y pairs), with rows of tufts up the sides and back"""
    X, Y = np.array(prof, float).T; m = max(abs(X[0]), abs(X[-1]))
    def top(x, z): k = 1 - drop * max(0, -z) ** 1.5; a = m * x; return a * (1 - .06 * max(0, -z)), (float(np.interp(a, X, Y)) - .5) * k + .5
    L = plume(j, n, top, z0, z1, .62, y0, w, back, seed, zt, rag=rag, open=open, late=late)
    for sg in (-1, 1):
        for t, a, b, fl, o in sides: L.append(rise(S, sg * t, a, sg * (t + .06), b + j(.05), .33, .05, fl, .04, o=o - 3, open=open, ln=b - a + .10))
    return _long(L)


def point(y=.42, w=.46): return [free([(sg * .10, 1.02, .44), (sg * .07, .78, .54), (sg * .01, y, .63)], _w(w, .9, .2, 1.1), o=9, open=.7, hl=0, cut=.35) for sg in (-1, 1)]
def tuft(at, X, w=.15): at = np.array(at, float); return [free([at, at + np.array([x * .35, h * .85, z * .35]), at + np.array([x * .75, h, z * .75]), at + np.array([x, h * .62, z])], w, o=15, open=.1) for x, h, z in X]
FULL = ((1.24, .42, .86, .22, 4), (1.34, .20, .62, .26, 3), (1.46, .04, .44, .24, 2), (1.55, .46, .98, .28, 4), (1.70, .16, .68, .30, 3), (1.85, -.06, .42, .26, 2), (2.0, .44, 1.0, .28, 4), (2.15, .12, .66, .30, 3), (2.4, -.12, .38, .24, 2), (2.45, .44, 1.0, .26, 4), (2.65, .10, .64, .28, 3), (2.9, -.18, .32, .22, 2), (2.95, .42, .98, .26, 4), (3.10, .06, .62, .26, 3))
HIGH = ((1.30, .56, 1.06, .10, 4), (1.50, .50, 1.00, .12, 3), (1.75, .50, 1.06, .14, 4), (2.0, .46, 1.0, .16, 3), (2.25, .46, 1.06, .16, 4), (2.5, .42, 1.0, .16, 3), (2.75, .42, 1.04, .16, 4), (3.0, .40, 1.0, .16, 3), (3.14, .42, 1.04, .16, 4), (1.6, .80, 1.26, .10, 5), (2.1, .80, 1.26, .12, 5), (2.6, .80, 1.24, .12, 5), (3.1, .80, 1.24, .12, 5))
PEAK = ([0, .10, .35, .7, .95, 1.08, 1.2, 1.4, 1.8, 2.4, PI], [.46, .52, .64, .64, .46, .14, -.04, .10, .02, -.28, -.40])
def blades(DK, col, edge=None):
    def f(a, b, w, o, u1=.30, lift=.14): a, b = np.array(a, float), np.array(b, float); return free([a, (a + b) / 2 + np.array([0, lift, 0]), b], _w(w, .55, .40, 1.25), o=o, open=.30, ln=float(np.linalg.norm(b - a)) * .95, col=col, **(dict(root=(DK, u1)) if DK else {}), **(dict(edge=edge) if edge else {}))
    return f


# ---- 01: cream hair brushed up and back in ragged tufts from a sharp peak
def h01():
    S = Skull(Y0=.42, TOP=1.26, AX=.85, FR=.82, BK=1.00, e=2.6); j, r = R(101)
    L = crest(j, S, ((-1.02, .98), (-.86, 1.24), (-.70, 1.40), (-.55, 1.70), (-.36, 1.48), (-.12, 1.82), (.12, 1.62), (.36, 1.56), (.60, 1.42), (.82, 1.20), (1.02, .92)), 10, .32, seed=101, rag=.09, sides=FULL, late=.22) + point(.42, .50)
    return dict(S=S, locks=L, upright=1, rim=.14)


new('1', ('#fff6de', '#ecdcb6', '#ab9468', '#2e2417'), '#6d7f52', PEAK, h01(), brow=.95, browcol='#a48c5e', line=SHORT)


# ---- 02: cropped black hair with two lines shaved into each temple
H02 = ([0, .12, .45, .72, .80, .94, 1.05, 1.16, 1.30, 1.45, 1.8, 2.4, PI], [.62, .64, .68, .66, .42, .32, .16, -.10, .06, .12, .04, -.26, -.40])
def h02():
    S = Skull(Y0=.35, TOP=1.17, AX=.82, FR=.82, BK=.99, e=2.3, tuck=.08)
    def extra(s, c, stage):
        if stage == 'shell':
            sk = s.pal(s.D.B.sp['skin'])[1]
            for sg in (-1, 1):
                for y in (.53, .40):
                    q = arc(S, sg * .70, y + .03, sg * 1.42, y - .05, 1.01, 0, 14); on = ((q - C0) / np.linalg.norm(q - C0, axis=1, keepdims=True)) @ s.R[2] > .02
                    for a, b in fh._runs(on, 3): c.line(s.P(q[a:b]), max(1.6, s.s * .058), sk, taper=(0, 0), press=0)
    return dict(S=S, locks=[], extra=extra, teeth=.022, rim=.10, lines=fuzz(S, H02, 420, 2, '#4b4b52', .08))


new('2', ('#5a5a62', '#1d1d21', '#0f0f12', '#060608'), '#4a3324', H02, h02(), skin='skind', brow=1.05, browcol='#131215', line=SHORT)


# ---- 03: a tall red flame over dark red shaved sides
def h03():
    S = Skull(Y0=.55, TOP=1.40, AX=.76, FR=.80, BK=.95, e=2.4); j, r = R(103)
    L = crest(j, S, ((-.86, 1.02), (-.72, 1.28), (-.57, 1.54), (-.40, 1.76), (-.22, 1.98), (-.05, 2.27), (.12, 2.08), (.26, 1.90), (.43, 1.68), (.59, 1.48), (.74, 1.22), (.86, .98)), 9, .28, seed=103, rag=.07, back=.16, zt=.52, drop=.30, sides=HIGH, late=.16) + point(.44, .42)
    return dict(S=S, locks=L, upright=1, shaved=(FADE, .88), shavecol='#5e161b', lines=[(arc(S, t, .60, t * .8, 1.02, 1.10), 1.2) for t in (-.6, -.3, .0, .3, .6)])


new('3', ('#f4553f', '#cc2320', '#851217', '#2a0608'), '#7a2a22', ([0, .10, .35, .75, .95, 1.05, 1.3, 1.7, 2.3, PI], [.44, .52, .64, .62, .56, .52, .50, .50, .40, .36]), h03(), brow=1.15, browcol='#7c1518', line=(FADE[0], [y + .05 * (y < .6) for y in FADE[1]]))


# ---- 04: a thick black shag, every tuft its own way
H04C = ([0, .3, .6, .82, .98, 1.10, 1.22, 1.4, 1.8, 2.4, PI], [.64, .64, .56, .40, .20, .0, -.06, -.02, -.20, -.52, -.62])
def h04():
    S = Skull(table=[(-.70, .66, .60, .80), (-.35, .76, .66, .92), (0, .86, .84, 1.02), (.4, .94, .93, 1.10), (.8, .94, .93, 1.10), (1.15, .78, .76, .92), (1.38, .48, .48, .58), (1.50, .16, .16, .20), (1.53, .02, .02, .02)]); j, r = R(104); L = []; hem = tab(H04C)
    for i in range(150):
        y = 1.48 - 2.1 * ((i + .5) / 150); t = i * 2.39996; t = math.atan2(math.sin(t), math.cos(t))
        if y > float(hem(t)) + .06: sg = 1 if t > 0 else -1; L.append(dict(spike(S, t, y, r.uniform(.26, .42), r.uniform(.17, .25), float(np.interp(y, [-.6, .2, 1.4], [-.55, -.05, .55])) + j(.12), sg * r.uniform(.2, .9), r.uniform(-.1, .5), o=int(y > .3) + int(y > .9), open=.45), hl=float(r.random() > .5)))
    for t, y in ((-.95, .24), (-.78, .36), (-.60, .44), (-.42, .56), (-.24, .48), (-.06, .60), (.12, .46), (.30, .58), (.48, .44), (.66, .48), (.84, .30), (1.0, .20)): L.append(fall(S, t * .82, 1.0, t, y + j(.02), .24, .03, .08, .04, o=3, open=.5))
    for t in np.r_[span(1.35, 3.1, 7), span(-3.1, -1.35, 7)]:
        for y, o in ((.86, 3), (.52, 2), (.20, 1), (-.10, 0)): L.append(dict(fall(S, t - np.sign(t) * .06, y + .40, t + j(.10), y - .22 + j(.08), .30, .04, .12, .06, bow=j(.06), o=o, open=.5), hl=float(r.random() > .5)))
    return dict(S=S, locks=L, teeth=.04, spots=[(arc(S, t, y, t + .10, y - .12, 1.13, 0, 6), 2.4) for t, y in zip(r.uniform(-PI, PI, 34), r.uniform(.55, 1.15, 34))])


new('4', ('#5d5d66', '#1e1e23', '#0e0e12', '#050507'), '#3e3a40', H04C, h04(), brow=1.0, browcol='#121215', line=SHORT)


# ---- 05: a sandy mane blown back in big curved blades, dark sides with pale stripes
def h05():
    S = Skull(Y0=.55, TOP=1.28, AX=.80, FR=.82, BK=.97, e=2.5); j, r = R(105); L = []; B = blades(None, ('#f2d6a6', '#deba84', '#a87f4c'))
    for a, b, w, o in (((-.60, .62, .52), (-1.34, .94, .12), .34, 3), ((-.54, .68, .58), (-1.10, 1.34, .10), .38, 4), ((-.40, .68, .68), (-.72, 1.72, .02), .42, 5), ((-.22, .62, .76), (-.24, 1.80, .02), .40, 6), ((-.02, .50, .82), (.06, 2.06, -.10), .46, 8), ((.18, .60, .77), (.56, 1.92, -.16), .46, 7), ((.36, .66, .70), (.98, 1.68, -.20), .44, 6), ((.52, .68, .60), (1.26, 1.38, -.20), .42, 5), ((.60, .64, .50), (1.42, 1.06, -.16), .38, 4), ((.62, .58, .44), (1.36, .74, -.10), .32, 3)): L.append(B(a, b, w, o, lift=.10))
    for x, y, z, X, Y, Z, w, o in ((-.40, .98, .30, -.62, 1.70, -.86, .46, 6), (.10, 1.06, .30, .22, 1.90, -.90, .50, 7), (.50, .96, .24, .92, 1.60, -.94, .46, 6), (-.70, .70, .0, -1.24, 1.16, -.76, .44, 5), (.72, .70, .0, 1.30, 1.18, -.78, .44, 5), (-.74, .56, -.20, -1.20, .82, -1.02, .40, 6), (.74, .56, -.20, 1.24, .84, -1.02, .40, 6), (-.62, .54, -.55, -.94, .74, -1.34, .42, 7), (.62, .54, -.55, .98, .76, -1.36, .42, 7)): L.append(B((x, y, z), (X, Y, Z), w, o))
    for x, y, X, Y, w, o in ((-.42, .96, -.66, 1.64, .46, 13), (.0, 1.02, .04, 1.86, .50, 14), (.44, .96, .72, 1.62, .46, 13), (-.60, .72, -1.02, 1.28, .44, 15), (-.20, .74, -.30, 1.46, .48, 16), (.22, .74, .36, 1.48, .48, 16), (.62, .72, 1.06, 1.26, .44, 15), (-.46, .50, -.80, .98, .44, 18), (.0, .48, .04, 1.10, .48, 19), (.48, .50, .84, .98, .44, 18)): z = -.96 + .5 * x * x; L.append(B((x, y, z), (X, Y * .90, z - .80), w, o))
    for sg in (-1, 1):
        for a, b, w, o in (((.60, .66, .34), (1.20, 1.16, -.46), .40, 5), ((.56, .86, .30), (1.04, 1.50, -.50), .42, 6), ((.40, 1.0, .20), (.74, 1.78, -.50), .44, 7), ((.70, .60, .10), (1.24, .92, -.72), .36, 6), ((.12, 1.10, .24), (.26, 1.98, -.44), .44, 7)): L.append(B((sg * a[0], a[1], a[2]), (sg * b[0], b[1] + j(.05), b[2]), w, o))
    L += [B((x, 1.10, .0), (x * 1.3, 1.80, -1.05 - .2 * abs(x)), .50, 9) for x in (-.36, -.02, .34)] + point(.44, .44)
    def extra(s, c, stage):
        if stage != 'face' or s.s < 9: return
        for sg in (-1, 1):
            for y in (.50, .37, .24, .11): q = S(sg * np.linspace(.86 if y > .3 else (1.0 if y > .2 else 1.40), 2.5, 30), y - .06 * np.linspace(0, 1, 30), 1.0) * [1.0, 1, 1.0]; s.stroke(c, q, max(1.2, s.s * .034), '#e6c48c', (.05, .1), .04)
    return dict(S=S, locks=L, upright=1, shaved=(FADE, .92), shavecol='#4b3020', extra=extra)


new('5', ('#f2d6a6', '#deba84', '#a87f4c', '#33200f'), '#8a5a2a', ([0, .10, .35, .75, .95, 1.05, 1.3, 1.7, 2.3, PI], [.46, .52, .62, .60, .56, .54, .52, .52, .46, .44]), h05(), skin='skint', brow=1.05, browcol='#8a6236', line=SHORT)


# ---- 06: pale grey, a long feathered fringe thrown over one eye, the other side cut close
def h06():
    S = Skull(Y0=.34, TOP=1.38, AX=.98, FR=.98, BK=1.06, e=2.0, tuck=.14); j, r = R(106); L = []
    for t, y, w, b, o in ((-1.36, -.10, .40, .06, 4), (-1.18, -.26, .40, .05, 5), (-.98, -.20, .38, .04, 6), (-.80, -.36, .38, .02, 7), (-.62, -.30, .36, .0, 8), (-.44, -.24, .36, -.02, 9), (-.26, -.02, .34, -.02, 10), (-.08, .12, .32, .0, 11), (.12, .30, .30, .02, 12), (.32, .48, .26, .04, 12)): L.append(fall(S, .30, 1.36, t, y + j(.03), w * 1.15, .08, .10, .03, bow=b, wave=.03, o=o, e=1.35, open=.45))
    for t, y, y1, w, fl, o in ((-1.25, .95, .30, .32, .24, 13), (-.95, 1.05, .46, .32, .18, 13), (-.60, 1.14, .56, .30, .16, 14), (-.28, 1.18, .60, .28, .14, 14)): L.append(fall(S, t + .30, y + .10, t, y1, w, .10, fl, .10, bow=.05, o=o, open=.55))
    for t, y, w, fl, o in ((.56, .56, .28, .10, 11), (.78, .40, .32, .16, 10), (1.0, .34, .34, .22, 9), (1.22, .24, .36, .26, 8), (1.45, .30, .38, .30, 7), (1.70, .18, .38, .28, 6)): L.append(fall(S, .42, 1.36, t, y, w, .08, fl, .10, bow=.06, o=o, open=.5))
    for t0, y0, t, y, fl, o in ((1.6, 1.24, 1.95, .34, .16, 7), (2.0, 1.24, 2.3, .04, .16, 6), (2.4, 1.26, 2.7, .42, .14, 8), (2.9, 1.26, 3.05, .12, .14, 6), (-1.4, 1.24, -1.62, .06, .20, 6), (-1.7, 1.24, -1.95, .34, .18, 8), (-2.1, 1.24, -2.35, -.04, .16, 6), (-2.5, 1.26, -2.75, .40, .14, 8), (1.9, 1.1, 2.1, -.12, .16, 5), (2.6, 1.1, 2.85, -.18, .14, 5), (-2.3, 1.1, -2.55, -.20, .14, 5), (-1.8, 1.1, -1.8, -.10, .18, 5), (-1.5, .7, -1.58, -.36, .16, 3), (-1.8, .7, -1.86, -.44, .18, 4), (-2.1, .7, -2.2, -.50, .16, 3), (-2.45, .7, -2.5, -.62, .14, 4), (-2.8, .7, -2.85, -.56, .14, 3), (3.1, .7, 3.12, -.70, .12, 4), (2.75, .7, 2.8, -.60, .14, 3), (2.4, .7, 2.45, -.48, .14, 4), (2.05, .7, 2.05, -.34, .16, 3)): L.append(fall(S, t0, y0, t, y + j(.04), .38, .06, fl, .08, o=o, open=.5))
    L += tuft((.28, 1.33, .02), ((-.56, .24, .12), (-.30, .28, .34), (.42, .20, .16), (.16, .24, .40), (-.30, .24, -.30), (.24, .20, -.34)), .16)
    d = [(-.75, ('#a9a9b4', '#83838f', '#5e5e6a')), (.02, ('#c9c9d2', '#a9a9b5', '#777783')), (.28, ('#f7f7fa', '#dcdbe2', '#9e9dab'))]
    return dict(S=S, locks=L, dye=d)


new('6', ('#f7f7fa', '#dcdbe2', '#9e9dab', '#34343e'), '#7a8794', ([0, .6, .9, 1.1, 1.5, 2.1, PI], [.50, .48, .36, .06, -.10, -.32, -.42]), h06(), brow=.60, browcol='#8a8a96', line=SHORT)


# ---- 07: golden waves parted in the middle over brown roots
def h07():
    S = Skull(Y0=.36, TOP=1.37, AX=.96, FR=.93, BK=1.05, e=2.05, tuck=.12); j, r = R(107); L = []; ro = lambda: dict(root=(('#a86a44', '#7e4a30', '#55301f'), .13))
    for sg in (-1, 1):
        for t, y, w, b, fl, o in ((.50, .52, .24, .16, .04, 9), (.64, .24, .30, .18, .06, 10), (.76, -.10, .36, .16, .06, 11), (.92, .06, .38, .12, .10, 10), (1.08, -.12, .40, .10, .12, 9), (1.26, .10, .40, .08, .18, 8), (1.42, -.04, .40, .06, .20, 7)): L.append(fall(S, sg * .03, 1.30, sg * t, y + j(.03), w * 1.2, .10, fl, .10, bow=sg * b, wave=.045, nw=1.2, ph=sg * .5, o=o, e=.86, open=.42, **ro()))
        for t0, y0, t, y, fl, o in ((.5, 1.28, 1.35, .66, .12, 13), (.35, 1.29, .98, .74, .14, 14), (.9, 1.26, 1.62, .32, .18, 7), (1.5, 1.26, 1.86, .02, .16, 6), (1.9, 1.26, 2.1, .40, .16, 8), (2.2, 1.26, 2.4, .04, .16, 6), (2.6, 1.26, 2.7, .38, .14, 8), (2.95, 1.26, 3.0, .04, .14, 6), (1.7, .6, 1.72, -.18, .16, 3), (2.0, .6, 2.05, -.30, .16, 4), (2.35, .6, 2.4, -.40, .14, 3), (2.7, .6, 2.75, -.48, .12, 4), (3.05, .6, 3.08, -.44, .12, 3)): L.append(fall(S, sg * t0, y0, sg * t, y + j(.04), .40, .07, fl, .12, wave=.05, nw=1.3, ph=j(.8), o=o, open=.5))
    z = [(S(.0 * U, .72 + .56 * U, 1.02), 2.2, ('#6e3f28',) * 3)] + [(arc(S, sg * .02, y, sg * .20, y - .02, 1.03, 0, 6), 1.8, ('#7e4a30',) * 3) for sg in (-1, 1) for y in (1.22, 1.12, 1.02, .92, .82)]
    return dict(S=S, locks=L, teeth=.03, dye=[(.40, ('#fff6c2', '#f1d07a', '#bf8a52')), (.70, ('#fff6c2', '#f1d07a', '#bf8a52'))], lines=z, spots=[(arc(S, t, y, t * 1.05, y - .16, 1.10), 2.4) for t, y in ((-.75, .98), (-.55, 1.06), (.6, 1.04), (.85, .96), (1.4, .98), (-1.4, .98), (2.1, .98), (-2.2, .98), (2.8, .98))])


new('7', ('#fff6c2', '#f1d07a', '#bf8a52', '#3f2413'), '#5f97d4', ([0, .3, .6, .82, .98, 1.10, 1.25, 1.45, 1.8, 2.4, PI], [.68, .68, .62, .46, .28, .10, .02, .06, -.06, -.30, -.40]), h07(), skin='skinw', brow=1.05, browcol='#a87848', eyes='liner', line=SWEPT)


# ---- 08: a thick black crop with a ruler-straight front, three lines at each temple
H08C = ([0, .5, .86, .92, 1.5, 1.9, 2.4, PI], [.55, .55, .54, .36, .34, .24, .02, -.12])
def h08():
    S = Skull(Y0=.42, TOP=1.30, AX=.86, FR=.87, BK=1.02, e=2.4, tuck=.06)
    def extra(s, c, stage):
        if stage != 'face' or s.s < 8: return
        for sg in (-1, 1):
            for y in (.27, .17, .07): s.stroke(c, S(sg * np.linspace(.95, 1.30, 10), y - .04 * np.linspace(0, 1, 10), 1.) * [.93, 1, .93], max(1.1, s.s * .030), '#1b1b20', (0, .1), .0)
    return dict(S=S, locks=[], extra=extra, teeth=.026, rim=.10, lines=fuzz(S, H08C, 460, 8, '#55555c', .07, 1.28))


new('8', ('#606068', '#212125', '#111114', '#060608'), '#5a4028', H08C, h08(), skin='skint', brow=1.0, browcol='#151417', line=([0, .5, .84, .95, 1.2, 1.5, 2., PI], [.60, .60, .60, .50, .46, .44, .36, .20]))


# ---- 09: black cornrows from brow to nape, all running into one long plait over the shoulder
def h09():
    S = Skull(Y0=.35, TOP=1.17, AX=.82, FR=.83, BK=1.0, e=2.3); KN = np.array([-.10, -.34, -.86]); rows = []
    for t in (0, .24, -.24, .48, -.48, .72, -.72, .96, -.96, 1.14, -1.14, 1.32, -1.32, 1.62, -1.62, 2.0, -2.0):
        a = abs(t); y = float(np.interp(a, [0, .3, .7, .95, 1.15, 1.35, 1.6, 2.0], [.50, .62, .64, .50, .30, .10, .10, .02])); sd = np.sign(t); via = np.array([sd * float(np.interp(a, [0, .5, 1., 1.3, 2.0], [0, .62, .95, .98, .86])), float(np.interp(a, [0, .5, .8, 1., 1.3, 2.0], [1.9, 1.5, 1.05, .66, .18, -.06])), float(np.interp(a, [0, 1.3, 2.0], [-.30, -.30, -.7]))]); rows.append((over(S(t, y, 1.), via, KN + [sd * .10, 0, 0], 1.02, 34), np.array([.06, .17, .20, .20, .19, .16, .12])))
    P_ = [(-.12, -.34, -.92), (-.42, -.66, -.84), (-.74, -1.00, -.40), (-.88, -1.36, .16), (-.94, -1.78, .40), (-1.02, -2.12, .44)]
    def extra(s, c, stage):
        if stage == 'over': on_head(s, c, rows, twist=.075)
        if stage in ('behind', 'over'): braid(s, c, P_, [.20, .26, .27, .26, .23, .16], 15, .26, stage)
    return dict(S=S, locks=[], extra=extra, teeth=.01, long=True, lines=[])


new('9', ('#6d6d76', '#232328', '#111115', '#050507'), '#4e3422', ([0, .10, .35, .7, .95, 1.08, 1.2, 1.4, 1.8, 2.4, PI], [.44, .52, .62, .62, .46, .20, .0, .10, .04, -.24, -.34]), h09(), skin='skind', brow=1.0, browcol='#141216', line=SHORT)


# ---- 14: violet, two long curtains in front, the rest up in a little spiked tail
def h14():
    S = Skull(Y0=.32, TOP=1.28, AX=.92, FR=.92, BK=1.02, e=2.1, tuck=.06); j, r = R(114); L = []; KN = np.array([0, 1.16, -.62])
    for sg in (-1, 1):
        for t, y, w, b, o in ((.36, -.02, .10, .10, 12), (.46, .22, .12, .12, 13), (.62, -.70, .22, .16, 11), (.76, -1.36, .34, .16, 10), (.92, -1.22, .34, .14, 9), (1.08, -.92, .32, .10, 8), (1.20, -.60, .28, .06, 7)): L.append(fall(S, sg * .03, 1.22, sg * t, y + j(.03), w * 1.25, .10, -.02, bow=sg * b, o=o, e=.50, sway=1.2, open=.45))
    comb = []
    for t in np.r_[span(-3.05, -1.15, 11), span(1.15, 3.05, 11), PI]: comb.append((comb_(S, t, float(np.interp(abs(t), [1.1, 1.6, 2.2, PI], [.30, .02, -.44, -.54])), KN - [0, .06, 0]), 1.3))
    TW = [(free([KN, KN + np.array([x * .45, y * .75, z * .5]), KN + np.array([x, y, z])], w, open=.1)) for x, y, z, w in ((-.50, .30, .06, .17), (-.36, .50, .02, .18), (-.12, .60, .0, .18), (.14, .58, .0, .18), (.38, .46, .0, .18), (.52, .24, .04, .16), (-.30, .36, -.36, .18), (.28, .34, -.38, .18), (.02, .42, -.44, .18), (-.16, .10, -.48, .16), (.20, .06, -.48, .16))]
    def extra(s, c, stage):
        near = sees(s, (0, .30, -.75), -.15)
        if stage == ('over' if near else 'behind'):
            T = sorted([s.shape(q) for q in TW], key=lambda t: t['z'])
            for t in T: c.line(t['P'], s.lo * 1.6, s.ink, closed=True, taper=(0, 0)); s.paint(c, t)
            q = s.P(KN); a = np.linspace(0, 2 * PI, 24)[:-1]; b = q + np.c_[np.cos(a) * .17, np.sin(a) * .11] * s.s; kit.outline(c, b, s.lf * 1.4, s.ink); c.fill(b, s.flat('#1b1a22'))
    return dict(S=S, locks=L, teeth=.045, rim=.10, long=True, extra=extra, lines=comb, dye=[(-.45, ('#7a50ac', '#52307e', '#361e58')), (.10, ('#bd93e6', '#7a4aaa', '#4b2a72'))], spots=[(geo(S, t, .5, KN, 1.03)[4:11], 2.4) for t in (-2.4, -1.9, -1.5, 1.5, 1.9, 2.4)] + [(arc(S, t, .86, t * 1.1, .60, 1.12), 2.6) for t in (-.92, -.78, .70, .86, 1.0)])


new('14', ('#bd93e6', '#7a4aaa', '#4b2a72', '#1c0f2c'), '#7b52b8', ([0, .3, .6, .85, 1.02, 1.12, 1.3, 1.5, 1.9, 2.4, PI], [.72, .68, .56, .40, .20, .06, .02, .04, -.24, -.54, -.62]), h14(), brow=.60, browcol='#54307e', eyes='liner', line=SWEPT)


# ---- 17: black, drawn up into a round bun, one hair-thin strand before the face, a wisp at the neck
def h17():
    S = Skull(Y0=.35, TOP=1.17, AX=.83, FR=.83, BK=1.0, e=2.3); j, r = R(117); KN = np.array([0, 1.20, -.44]); comb = []
    for t in np.r_[span(-1.05, 1.05, 17), span(1.2, 2 * PI - 1.2, 17)]: t_ = math.atan2(math.sin(t), math.cos(t)); comb.append((comb_(S, t_, float(tab(PEAK)(t_)) + .03, KN - [0, .06, 0]), 1.0 + .6 * (r.random() > .5), ('#5c5c68',) * 3))
    L = [free([(-.16, .60, .84), (-.40, .30, .98), (-.48, -.20, 1.00), (-.47, -.80, .92), (-.36, -1.30, .84)], _w(.045, .9, .5, 1.4), o=20, open=.02, hl=0, sway=1.6), free([(.46, -.36, -.72), (.62, -.80, -.66), (.66, -1.20, -.58), (.76, -1.52, -.54)], .20, o=1, open=.1), free([(.40, -.36, -.76), (.52, -.80, -.72), (.52, -1.30, -.66), (.62, -1.72, -.62)], .20, o=2, open=.1)]
    for sg in (-1, 1): L.append(free([(sg * .72, .24, .34), (sg * .75, -.04, .36), (sg * .71, -.40, .38)], _w(.09, .9, .2, 1.1), o=4, open=.1, hl=0))
    def extra(s, c, stage):
        near = sees(s, (0, .55, -.60), -.55)
        if stage == ('over' if near else 'behind'): bun(s, c, KN + [0, .36, -.04], .33, '#55545f')
    return dict(S=S, locks=L, lines=comb, extra=extra, teeth=.014, rim=.08, long=True)


new('17', ('#7a7a88', '#1c1c21', '#0d0d11', '#040406'), '#54545e', PEAK, h17(), brow=.85, browcol='#141417', eyes='liner', line=SHORT)


# ---- 20: midnight violet combed straight back, waves down to the shoulders
def h20():
    S = Skull(Y0=.38, TOP=1.38, AX=.90, FR=.86, BK=1.04, e=2.05, tuck=.02); j, r = R(120); L = []
    for t in span(-1.02, 1.02, 13): y = float(tab(PEAK)(t)) + .02; L.append(rise(S, t, y, t * 1.10 + j(.02), y + .52 + j(.05), .30, .09, .06, .02, bow=.05 * np.sign(t), root=.45, o=6, open=.55))
    for t in span(-1.15, 1.15, 9): L.append(rise(S, t, 1.02, t * 1.3, 1.30, .36, .08, .04, .04, o=5, open=.6))
    for sg in (-1, 1):
        for t0, y0, t, y, w, fl, o in ((1.02, .66, 1.62, .10, .30, .10, 9), (1.10, .48, 1.70, -.30, .30, .12, 8), (1.16, .26, 1.66, -.62, .28, .12, 7), (1.3, 1.10, 1.95, -.10, .40, .14, 8), (1.7, 1.18, 2.3, -.20, .42, .14, 8), (2.2, 1.22, 2.7, -.10, .44, .14, 8), (2.7, 1.24, 3.0, -.24, .44, .12, 8)): L.append(fall(S, sg * t0, y0, sg * t, y + j(.04), w, .07, fl, .04, wave=.05, nw=1.2, ph=j(.8), o=o, open=.5))
        for t0, t, y, w, fl, wv, o in ((1.55, 1.52, -1.10, .28, .34, .10, 3), (1.65, 1.60, -1.52, .32, .38, .12, 4), (1.85, 1.78, -1.34, .34, .40, .12, 5), (2.0, 1.95, -1.70, .36, .28, .13, 4), (2.25, 2.25, -1.48, .38, .32, .12, 5), (2.5, 2.5, -1.80, .38, .24, .13, 4), (2.8, 2.85, -1.60, .40, .26, .12, 5), (3.05, 3.10, -1.86, .40, .22, .13, 4)): L.append(fall(S, sg * t0, .30, sg * t, y + j(.06), w, .05, fl, .16, wave=wv, nw=1.4, ph=j(1.2), o=o - 3, open=.45))
    return dict(S=S, locks=L, long=True, upright=1, spots=[(arc(S, t, 1.0, t * 1.1, 1.14, 1.12, 0, 7), 2.6) for t in (-.5, -.34, .12, .28, .52)])


new('20', ('#7f74b4', '#3b3558', '#201c34', '#0c0a15'), '#6a5a9a', PEAK, h20(), skin='skinw', brow=.90, browcol='#2a2540', line=SHORT)


# ---- 30: a black pyramid of spikes with silver edges, eyebrows that end in a curl, staring eyes
H30 = ([0, .4, .78, .86, .98, 1.08, 1.2, 1.4, 1.8, 2.4, PI], [.70, .70, .68, .44, .30, .10, .0, .10, .06, -.20, -.32])
def h30():
    S = Skull(Y0=.45, TOP=1.22, AX=.83, FR=.81, BK=.98, e=2.4); j, r = R(130); L = []; G = '#a2a2a6'
    X = np.array([-1.02, -.86, -.66, -.44, -.24, -.04, .16, .36, .58, .82, 1.02]); Y = np.array([.62, .98, 1.18, 1.36, 1.52, 1.68, 1.54, 1.38, 1.18, .94, .58])
    for k in range(8):
        for i, x in enumerate(np.linspace(-1.0, 1.0, 19)): z = -.72 + .15 * k + j(.09); x = x + j(.05); y = (float(np.interp(x, X, Y)) - .2) * (1 - .26 * max(0, -z) ** 1.6 - .5 * max(0, z - .1) ** 2) + .2 + j(.05); x_ = x * .90; L.append(dict(free([(x_ * .70, y * .62 + .20, z), (x_ * .92, y * .88, z * .95), (x * 1.04 + j(.02), y + j(.05), z * .9)], _w(.19, .8, .3, 1.2), o=k, open=.35, ln=.34), hl=0, edge=G))
    for t in span(1.30, 2 * PI - 1.30, 24):
        for y, o in ((.18, 1), (.50, 2), (.82, 3)): L.append(dict(spike(S, t + j(.05), y + j(.05) - .16 * (abs(t - PI) < 1.0) * (o == 1), .24, .18, .25 + .2 * o, j(.3), .1, o=o, open=.45), hl=0, edge=G))
    def extra(s, c, stage):
        if stage != 'over' or s.s < 13: return
        for e in (-1, 1):
            if s.H.facing(.33 * e, .18) < .08: continue
            q = spl(np.array([(e * .12, .150), (e * .24, .165), (e * .40, .235), (e * .52, .300), (e * .575, .370), (e * .545, .425), (e * .490, .415), (e * .485, .372)]), n=5); c.line(s.H.P(q, .012), max(1.6, s.s * .052), s.ink, taper=(.12, .35), press=.1); c.line(s.H.P(np.array([(e * .10, .20), (e * .07, .28), (e * .10, .36)]), .010), max(1., s.s * .018), s.ink, taper=(.3, .5))
    return dict(S=S, locks=L, upright=1, extra=extra, teeth=.02, rim=.06)


new('30', ('#55555b', '#232326', '#121214', '#060607'), '#6e5648', H30, h30(), skin='skinw', brow=.02, browcol='#f0c8a2', eyes='stare')


# ---- 36: a smooth russet bowl flicking out at the ears
def h36():
    S = Skull(Y0=.26, TOP=1.42, AX=.98, FR=.97, BK=1.07, e=1.95, tuck=.10); j, r = R(136); L = []
    for t, y, w, b, o in ((-1.02, .06, .34, .0, 6), (-.84, .16, .34, .02, 7), (-.64, .12, .32, .02, 8), (-.46, .20, .30, .02, 9), (-.30, .12, .28, .02, 10), (-.14, .18, .26, .01, 11), (.02, .10, .28, .0, 12), (.18, .20, .26, -.01, 11), (.34, .12, .28, -.02, 10), (.52, .20, .30, -.02, 9), (.70, .14, .32, -.02, 8), (.88, .18, .34, .0, 7), (1.04, .04, .34, .0, 6)): L.append(fall(S, t * .42 + .04, 1.34, t, y, w * 1.05, .04, .02, o=o, bow=b, open=.72))
    for sg in (-1, 1):
        for t, y, w, fl, up, o in ((1.16, -.16, .30, .16, .08, 3), (1.30, .14, .32, .28, .14, 5), (1.42, -.20, .32, .24, .12, 3), (1.56, .06, .34, .32, .15, 5), (1.72, -.24, .34, .26, .12, 3), (1.90, .02, .36, .30, .14, 5), (2.10, -.30, .36, .24, .10, 3), (2.32, -.06, .38, .28, .12, 5), (2.55, -.40, .38, .20, .08, 3), (2.80, -.14, .40, .24, .10, 5), (3.02, -.44, .40, .18, .08, 3)): L.append(fall(S, sg * t * .97, .62, sg * t, y + j(.03), w, .02, fl, up, o=o, open=.55))
        for t, y in ((1.2, .36), (1.5, .24), (1.8, .34), (2.1, .20), (2.45, .30), (2.8, .16)): L.append(fall(S, sg * t * .80, 1.30, sg * t, y + j(.04), .36, .04, .02, o=7, open=.75))
    L.append(fall(S, PI, 1.32, PI, .26, .46, .04, .02, o=7, open=.75))
    ln = [(arc(S, .06, 1.34, t1, y1, 1.07, b, 16), 1.5) for t1, y1, b in ((-.30, .66, .06), (.42, .72, .04), (.60, .62, .06))]
    return dict(S=S, locks=L, rim=.12, lines=ln, spots=[(arc(S, t, y, t * 1.04, y - .20, 1.08), 2.4) for t, y in ((-.84, .82), (-.72, .86), (-.10, .92), (.0, .80), (.70, .84), (.82, .80), (1.6, .84), (-1.7, .84), (2.4, .84), (-2.5, .84))])


new('36', ('#dd9186', '#a5534e', '#773635', '#2c1012'), '#b8483a', ([0, .6, .9, 1.1, 1.5, 2.1, PI], [.40, .38, .30, .06, -.02, -.22, -.30]), h36(), brow=.55, browcol='#7c3c38', eyes='wide', line=SHORT)


# ---- 44: long crimson hair, a fringe swept to the cheek, a plait behind one ear
def h44():
    S = Skull(Y0=.25, TOP=1.40, AX=.98, FR=.98, BK=1.08, e=1.95, tuck=.05); j, r = R(144); L = []
    for t, y, w, b, o in ((-1.28, -1.72, .46, .04, 4), (-1.06, -1.98, .44, .02, 5), (-.90, -1.60, .38, .0, 6), (-.72, -.70, .40, -.04, 7), (-.54, -.80, .40, -.05, 8), (-.36, -.52, .38, -.05, 9), (-.18, -.22, .34, -.04, 10), (.02, .06, .28, -.02, 11)): L.append(fall(S, .34, 1.38, t, y, w * 1.2, .07, .0, bow=b, o=o, e=.95, open=.5))
    for t, y, w, b, o in ((.50, .10, .22, .06, 11), (.66, -.14, .26, .08, 10), (.80, -1.96, .26, .10, 12), (.94, -1.50, .22, .08, 9)): L.append(fall(S, .40, 1.38, t, y, w * 1.15, .07, .0, bow=b, o=o, e=.75, open=.5))
    for sg in (-1, 1):
        for t, y, w, o in ((1.48, -1.86, .40, 2), (1.70, -2.05, .42, 1), (1.95, -1.90, .44, 2), (2.2, -2.10, .46, 1), (2.5, -1.95, .46, 2), (2.8, -2.12, .46, 1)):
            if sg > 0 and t < 1.6: continue
            L.append(fall(S, sg * t * .84, 1.24, sg * t, y + j(.05), w, .04, .05, .02, o=o, open=.5))
    for t in np.r_[span(1.62, 3.1, 7), span(-3.1, -1.45, 8)]: L.append(dict(fall(S, t * .9, 1.2, t + j(.03), -1.72 + j(.14), .46, .0, .03, o=0, open=.6), dark=.3, hl=0))
    L.append(fall(S, PI, 1.28, PI, -2.0, .48, .04, .04, o=3, open=.5)); L.append(fall(S, 1.55, .0, 1.50, -1.80, .30, .02, .05, o=1, open=.4))
    for t0, t, y in ((.9, 1.22, .66), (1.1, 1.30, .46), (1.4, 1.38, .30)): L.append(fall(S, t0, 1.26, t, y, .30, .04, .0, o=5, open=.5))
    PL = [S(t, y, 1.06) for t, y in ((.95, 1.12), (1.22, .92), (1.42, .62), (1.50, .30), (1.50, .0))]
    def extra(s, c, stage):
        if stage == 'over' and sees(s, (.95, .35, -.1), -.05): braid(s, c, PL, [.30, .40, .40, .34, .22], 11, .16)
    return dict(S=S, locks=L, long=True, extra=extra, teeth=.01, rim=.10, spots=[(arc(S, t, y, t * 1.03, y - .28, 1.09), 2.8) for t, y in ((-1.1, .80), (-.98, .74), (-.5, .82), (-.38, .74), (.62, .80), (-1.7, .82), (-2.2, .80), (2.1, .82), (2.5, .8), (3.0, .82))])


new('44', ('#fa9aa8', '#da3f5b', '#9b2340', '#380a18'), '#b23a56', ([0, .3, .6, .85, 1.0, 1.10, 1.25, 1.45, 1.8, 2.4, PI], [.66, .60, .46, .30, .16, .08, .16, .10, -.40, -.60, -.70]), h44(), brow=.55, browcol='#a03048', eyes='liner', line=SWEPT)


# ---- 51: thick pale blue locks, the upper half tied behind the crown, the rest hanging
def h51():
    S = Skull(Y0=.35, TOP=1.17, AX=.83, FR=.83, BK=1.0, e=2.3); j, r = R(151); KN = np.array([0, 1.02, -.82]); rows = []
    for t in (0, .26, -.26, .52, -.52, .80, -.80, 1.06, -1.06, 1.26, -1.26, 1.52, -1.52, 1.80, -1.80, 2.10, -2.10, 2.42, -2.42, 2.76, -2.76, PI): rows.append((geo(S, t, float(np.interp(abs(t), [0, .3, .75, 1., 1.3, 1.6, 1.9, 2.4, PI], [.46, .62, .64, .50, .22, .14, .0, -.12, -.16])), KN, 1.04), np.interp(np.linspace(0, 1, 10), [0, .12, .5, 1], [.05, .22, .27, .16])))
    D = []; W_ = lambda w: np.array([w * .75, w, w, w, w * .95, w * .9])
    def loc_(P_, w): P_ = np.array(P_, float); D.append((CubicSpline(np.linspace(0, 1, len(P_)), P_)(np.linspace(0, 1, 10)), W_(w)))
    for x, y, z in ((-.40, .44, -.46), (-.16, .56, -.42), (.12, .58, -.42), (.38, .46, -.46), (-.54, .18, -.52), (.54, .18, -.52), (-.24, .20, -.72), (.22, .20, -.72), (-.40, -.16, -.62), (.38, -.18, -.62), (.0, -.10, -.76), (-.14, -.42, -.52), (.16, -.42, -.52)): loc_([KN, KN + [x * .55, y * .62 + .10, z * .5], KN + [x, y, z]], .23)
    TL, D = D, []
    for sg in (-1, 1):
        for t, y1, o_ in ((1.80, -1.10, .36), (1.90, -1.44, .30), (2.10, -1.30, .36), (2.30, -1.56, .26), (2.55, -1.38, .32), (2.80, -1.62, .22), (3.05, -1.46, .28)): a = S(t * sg, .16, .90); n = np.array([math.sin(t * sg), 0, math.cos(t)]); loc_([a, S(t * sg, -.42, 1.) + n * .02, S(t * sg, (y1 - .42) / 2, 1.) + n * o_ * .45, S(t * sg, y1, 1.) + n * o_], .23)
    f, g = tubes(D, twist=.17), tubes(TL, twist=.17)
    def extra(s, c, stage):
        if stage == 'behind': f(s, c, 'behind'); g(s, c, 'behind')
        if stage == 'over':
            f(s, c, 'over'); on_head(s, c, rows, twist=.15); g(s, c, 'over')
            if sees(s, (0, .3, -.8), .05): q = s.P(KN + [0, .04, -.10]); a = np.linspace(0, 2 * PI, 24)[:-1]; b = q + np.c_[np.cos(a) * .15, np.sin(a) * .12] * s.s; kit.outline(c, b, s.lf * 1.4, s.ink); c.fill(b, s.flat('#1b1b22'))
    return dict(S=S, locks=[], extra=extra, teeth=.02, long=True, dye=[(-2, ('#8c9ccc', '#7688bc', '#56669a')), (2, ('#8c9ccc', '#7688bc', '#56669a'))])


new('51', ('#e8eefd', '#bccaee', '#8294c8', '#2c3654'), '#5b74b8', ([0, .10, .35, .75, .95, 1.08, 1.2, 1.4, 1.8, 2.4, PI], [.40, .48, .60, .62, .48, .20, .0, .10, .06, -.20, -.30]), h51(), skin='skind', brow=.85, browcol='#6a7cb0', line=SHORT)


# ---- 72 (100 on the owner's list): a yellow mullet, the fringe in three big teeth, a feathered tail down the neck
def h72():
    S = Skull(Y0=.32, TOP=1.40, AX=1.0, FR=.98, BK=1.06, e=2.0, tuck=.14); j, r = R(200); L = []; Y1 = ('#f9e795', '#e7c850', '#a8882c')
    for t, y, w, o in ((-1.10, -.10, .36, 5), (-.92, .16, .32, 6), (-.74, -.04, .38, 7), (-.52, .10, .34, 8), (-.36, .34, .26, 9), (-.18, .46, .26, 9), (.0, .22, .34, 10), (.18, .0, .42, 11), (.38, .30, .30, 9), (.54, .12, .34, 8), (.74, -.06, .38, 7), (.94, .14, .32, 6), (1.12, -.12, .36, 5)): L.append(fall(S, t * .45 + .03, 1.34, t, y + j(.02), w * 1.15, .06, .06, .02, o=o, open=.62))
    for sg in (-1, 1):
        for t, y, fl, up, o in ((1.26, .10, .24, .10, 6), (1.42, -.10, .28, .10, 5), (1.58, .16, .32, .12, 6), (1.78, -.06, .30, .10, 5), (2.0, .16, .30, .12, 6), (2.25, -.04, .28, .10, 5), (2.5, .14, .28, .10, 6), (2.8, -.04, .24, .08, 5)): L.append(fall(S, sg * t * .72, 1.30, sg * t, y + j(.04), .38, .06, fl, up, o=o, open=.6))
        for t, y, w, fl, up, o in ((1.66, -.72, .28, .36, .10, 1), (1.78, -1.00, .30, .42, .12, 2), (1.95, -1.26, .32, .30, .06, 1), (2.1, -.90, .34, .44, .16, 3), (2.3, -1.38, .36, .26, .06, 2), (2.45, -1.04, .36, .40, .16, 3), (2.65, -1.48, .38, .22, .04, 1), (2.85, -1.16, .38, .36, .14, 3), (3.05, -1.52, .40, .20, .04, 2)): L.append(fall(S, sg * t, .70, sg * t, y + j(.05), w, .02, fl, up, o=o - 2, open=.6))
    L += [fall(S, PI, 1.32, PI, .06, .44, .06, .26, .10, o=6, open=.6), fall(S, PI, .6, PI, -.96, .38, .02, .38, .16, o=2, open=.4)]
    L += tuft((.0, 1.35, .0), ((-.62, .20, .10), (-.42, .24, .34), (.0, .24, .46), (.42, .24, .34), (.64, .18, .10), (-.44, .22, -.30), (.02, .22, -.46), (.46, .20, -.30)))
    ht = [(arc(S, t, y + .12, t * 1.03, y - .16, 1.08, 0, 7), 1.0) for t in np.linspace(-PI, PI, 88) for y in [.78 + float(r.uniform(-.06, .06))]]
    return dict(S=S, locks=L, long=True, extra=lambda s, c, stage: [s.stroke(c, q, s.lf * w, '#7d6420', (.3, .5), .10, .9) for q, w in ht] if stage == 'over' and s.s > 12 else None)


new('72', ('#f9e795', '#e7c850', '#a8882c', '#3e300c'), '#6d8f4a', ([0, .6, .9, 1.1, 1.3, 1.5, 1.9, 2.4, PI], [.50, .46, .36, .08, .06, -.04, -.40, -.60, -.70]), h72(), skin='skinw', brow=.75, browcol='#a08430', line=SHORT)


mu.EYES['stare'] = mu._round(.150, .092); mu.EYES['wide'] = mu._round(.142, .098)
# ---- the goalkeeper
from duel import keeper as kp
kp.keeper('c01', 'kpviolet', [([sn._k(q) for q in P_], c) for P_, c in [([sn._W], 'pxwhite')] + kp.big(sn._badge(214, 153, 15))], sn.back, lambda no: (('R', 1, sn.LEG_R), ('L', -1, kp.flat(sn.legno(no), {'msblue': 'pxwhite', 'msblack': 'pxwhite'}))))


def player(n, **sp): return sn.snow(**sp) if n == sn.NAME else rn.Fig(n, spec=sp or None, seed=SEED[n])
ALL = {n: functools.partial(player, n) for n in NUM}; mt_.ALL.update(ALL); mt_.OWN.update({n: mu.REST for n in NUM}); SQUAD = (*NUM, sn.NAME)


def _job(a): n, k, kw = a; cv2.setNumThreads(1); return rn.shot(player(n), *k, **kw)
def _pool(J, f='_job'):
    from multiprocessing import Pool
    from duel import city as me
    with Pool(4) as p: return p.map(getattr(me, f), J, chunksize=1)


def heads(*names):
    """four sides of each head, for checking"""
    names = names or tuple(NUM); T = (PI, PI * .80, PI * .5, 0.); A = _pool([(n, ('stand', h, 1.70, 3., 3000), dict(w=560, hh=1080)) for n in names for h in T]); rows = [np.hstack([im[130:790] for im in A[i * 4:i * 4 + 4]]) for i in range(len(names))]
    comp.save('qa/duel/city_heads_%s.jpg' % names[0], cv2.resize(comp.to8(np.vstack(rows), 0), None, fx=.75, fy=.75, interpolation=cv2.INTER_AREA), 92)


OUT = 'out/manshine_city'
def fname(n): return '%s/number%s_sheet.png' % (OUT, ac.KITS[n].zfill(2))
def _sheet(n): cv2.setNumThreads(1); rn.sheet(player(n), fname(n), 'stand', ('calm', 'angry'), ('#8fd0d6', '#1d4a6c'), face=(4700, .085)); return n
def sheets(*names): os.makedirs(OUT, exist_ok=True); print('made', _pool(names or SQUAD, '_sheet'))


def _one(n): cv2.setNumThreads(1); F = player(n); return [[rn.shot(F, 'stand', h, 1.04, 6., 2350, w=460, hh=1080, bg=b) for b in ('#000000', '#ffffff')] for h in (PI * .95, 0.)]


def team():
    """the whole squad, front and back, in rising order of number"""
    sq = sorted(SQUAD, key=lambda n: int(ac.KITS[n])); A = [[(b, np.clip(1 - (w - b).mean(-1, keepdims=True), 0, 1)) for b, w in q] for q in _pool(sq, '_one')]; os.makedirs(OUT, exist_ok=True); st = (3840 - 460) / (GRID - 1.); y = np.linspace(0, 1, 2160)[:, None, None]
    for k, (name, bg) in enumerate((('team', rgb('#f3e3cf') * (1 - y) + rgb('#3b7f96') * y), ('team_backs', rgb('#d8d2dc') + 0 * y))):
        im = np.broadcast_to(bg, (2160, 3840, 3)).astype(np.float32).copy()
        for i, q in enumerate(A): c, a = q[k]; x, yy = int(round((i % GRID) * st)), 1080 * (i // GRID); im[yy:yy + 1080, x:x + 460] = c + im[yy:yy + 1080, x:x + 460] * (1 - a)
        comp.save(OUT + '/%s.png' % name, comp.to8(im, 0))


if __name__ == '__main__':
    from duel import city as me
    getattr(me, sys.argv[1])(*sys.argv[2:])
