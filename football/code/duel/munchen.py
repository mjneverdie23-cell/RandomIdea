"""The Bastard Munchen squad: 22 players: 19 of medium build here, and 11, 23 and 50 from ace.py and mates.py, in the red and black kit, hair read off the owner's pictures.
  player('b10') -> Fig       names: b00 b01 b02 b03 b04 b05 b06 b07 b08 b09 b10 b13 b15 b16 b20 b22 b69 b76 b99
  python -m duel.munchen heads [NAME ...] | sheets [NAME ...] | team"""
import os, sys, math, functools
os.environ.setdefault('NUMBA_NUM_THREADS', '1'); os.environ.setdefault('OMP_NUM_THREADS', '1')
import numpy as np, cv2
from duel import ace as ac, mates as mt_, hair as hr
from duel.ace import *
from duel.hair import _w, Skull, HAIR3, U, N, lock, fall, rise, spike, free, mirror
from jj import kit

# ---- one medium build (between 11 and 50), one kit
BODY = dict(H=1.82, heads=7.35, mass=.97, sw=.100, limb=.99, chest=1.01, waist=.93, neck=.96, hips=.97, foot=.98)
FACE = [(-1.0, .13), (-.96, .21), (-.86, .36), (-.72, .49), (-.56, .59), (-.36, .65), (-.12, .69), (.12, .71), (.35, .72), (.6, .69), (.8, .55), (.93, .34), (1.0, .05)]
MATS.update(skinw=('#ffe6cc', '#f3c9a2', '#c18a6c', '#74463a'), skint=('#e2a878', '#bd7f52', '#80492f', '#40231a'), skind=('#b98058', '#8a5638', '#583220', '#2b1710'))
SHORT = ([0, .35, .75, 1.0, 1.2, 1.45, 1.8, 2.3, PI], [.62, .62, .58, .44, .24, .06, .06, -.22, -.34])                   # hairline of short hair: brow, temple, sideburn, over the ear, nape
SWEPT = ([0, .22, .55, .85, 1.05, 1.25, 1.45, 1.75, 2.2, PI], [.60, .66, .72, .66, .48, .26, .08, -.02, -.24, -.38])     # combed back: the temples stand clear
KIT = dict(cloth='aceblk', shorts='aceshort', trim='acecream', sock='aceblk', boot='acered', snug=.94)
NUM = {}; tab = lambda q: (lambda t: np.interp(np.abs(np.arctan2(np.sin(t), np.cos(t))), *q))


def new(no, cols, iris, hem, hair, skin='skina', brow=.75, browcol=None, eyes=None, line=None, nose=(.105, -.06, -.40, -.46, .15), **who):
    n = 'b%02d' % int(no); NUM[n] = str(no); add(n, BODY, dict(a=FACE, nose=nose, ear=(.715, .10, -.32, -.10)), cols, iris, lambda r: [], dict(KIT, skin=skin), no=str(no), ink='acecream', cheek=0, brow=brow, browcol=browcol or cols[2], line=line or hem, eyes=eyes, **who)
    ac.KITS[n] = str(no); SEED[n] = 60 + int(no) % 37; SPECS[n] = {}; HAIR3[n] = dict(hair, hem=tab(hem))


def R(seed): r = np.random.default_rng(seed); return (lambda k=1.: float(np.clip(r.normal(), -1.6, 1.6)) * k), r
span = lambda a, b, n: np.linspace(a, b, n)
def arc(S, t0, y0, t1, y1, k=1.005, bow=0., n=16): u = np.linspace(0, 1, n); return S(t0 + (t1 - t0) * u + bow * np.sin(PI * u), y0 + (y1 - y0) * u, k)


# ---- 00: silver blue, brushed straight up into two tall corners
SHAVED = ([0, .98, 1.02, 1.16, 1.24, 1.34, 1.80, 1.95, 2.4, PI], [.62, .60, .10, .02, .06, .20, .22, -.12, -.30, -.38])
def plume(j, n, top, z0, z1, rx, y0, w, back=.12, seed=0, zt=.60, rag=.035, open=.30, late=0.):
    """hair brushed straight up: roots spread over the top of the head, tips on an outline seen from the front"""
    r = np.random.default_rng(seed); L = []; X = np.linspace(-1, 1, n)
    for k, z in enumerate(np.linspace(z0, z1, 7)):
        for x in X + (k % 2) * .5 * (X[1] - X[0]):
            if abs(x) > 1.02: continue
            a, h = top(x + r.normal(0, .02), z); a += j(.02); h += r.uniform(-1.6, .9) * rag; b = rx * x; yr = y0 + .10 * (1 - abs(x)) * (z < z1 - .01); L.append(free([(b, yr, z * (1 - .28 * abs(x))), (b * (.5 + late) + a * (.52 - late), yr + (h - yr) * .55, z * .86 - back * .3), (a, h, z * zt - back)], _w(w * r.uniform(.8, 1.2), .45, .45, 1.7), o=k, open=open))
    return L


def h00():
    S = Skull(Y0=.45, TOP=1.30, AX=.88, FR=.84, BK=1.02, e=3.0); j, r = R(1)
    def top(x, z): a = 1.22 * x; k = 1 - .22 * max(0, -z) ** 1.5; return a * (1 - .06 * max(0, -z)), (float(np.interp(abs(a), [0, .25, .55, .85, 1.05, 1.20, 1.30], [1.52, 1.55, 1.63, 1.74, 1.86, 1.94, 1.80])) - .5) * k + .5
    L = plume(j, 13, top, -.72, .62, .62, .66, .30, .10, 1, rag=.10, open=.45)
    for sg in (-1, 1):
        for t, y0, y1, fl, o in ((1.30, .34, .92, .30, 5), (1.42, .12, .66, .34, 4), (1.55, -.04, .44, .30, 3), (1.62, .40, 1.04, .34, 5), (1.80, .08, .70, .36, 4), (1.95, -.12, .40, .32, 3), (2.0, .42, 1.06, .34, 5), (2.2, .10, .70, .36, 4), (2.4, -.16, .36, .32, 3), (2.45, .42, 1.06, .32, 5), (2.65, .10, .72, .34, 4), (2.85, -.20, .34, .30, 3), (2.95, .42, 1.04, .30, 5)): L.append(rise(S, sg * t, y0, sg * (t + .05), y1 + j(.05), .36, .06, fl, .02, o=o - 3))
    L.append(rise(S, PI, .08, PI, .70, .36, .06, .34, o=1))
    return dict(S=S, locks=L, upright=1, lines=[(arc(S, t, .66, t * 1.2, 1.02, 1.12), 1.3) for t in (-.85, -.52, -.24, .04, .30, .62, .92)])


new('00', ('#f4f8fd', '#c2cfe2', '#8597ba', '#26304a'), '#22222a', SWEPT, h00(), brow=.02, browcol='#f0c8a8', eyes='dot', clean=True)


# ---- 02: black, cut flat on top, shaved sides
def h02():
    S = Skull(table=[(-.5, .74, .74, .80), (.1, .76, .78, .90), (.5, .76, .82, .95), (.85, .79, .85, .96), (1.20, .83, .87, .95), (1.38, .80, .82, .90), (1.44, .55, .50, .60), (1.46, .02, .02, .02)]); j, r = R(2); L = []
    for t in span(-PI, PI, 45)[:-1]: L.append(spike(S, t + j(.03), 1.28 + j(.05), .15 + abs(j(.03)), .15, .75 + j(.15), j(.3), o=1, open=.5, hl=0))
    for t in span(-PI, PI, 41)[:-1]: L.append(spike(S, t + j(.04), 1.05 + j(.08), .10 + abs(j(.02)), .14, .35 + j(.2), j(.3), o=0, open=.5, hl=0))
    for t in span(-.80, .80, 13): L.append(fall(S, t, .82, t + j(.05), .55 + .05 * abs(t) + j(.035), .17, .03, o=2, open=.55, hl=0))
    return dict(S=S, shaved=(SHAVED, .62), locks=L, rim=.10, lines=[(arc(S, t, y, t + .10, y + .07, 1.01), 1.1, ('#56565f',) * 3) for t, y in zip(r.uniform(-1.4, 1.4, 34), r.uniform(.72, 1.18, 34))])


new('2', ('#4a4a54', '#1b1b21', '#0b0b0f', '#050507'), '#3a2a22', ([0, .75, .95, 1.05, 1.3, 1.6, 2.2, PI], [.62, .60, .56, .52, .50, .50, .46, .42]), h02(), skin='skint', brow=1.0, browcol='#16141a', eyes='big')


# ---- 03: long white hair pulled into a bun, a black band, loose feathered ends
def h03():
    S = Skull(Y0=.35, TOP=1.20, AX=.86, FR=.84, BK=1.04, e=2.4); j, r = R(3); L = []
    for sg in (-1, 1):
        for t, y, t1, y1, w, fl, o in ((1.18, .42, 1.22, -.18, .20, .06, 6), (1.36, .55, 1.42, .02, .26, .26, 5), (1.44, .30, 1.50, -.30, .30, .34, 5), (1.52, .10, 1.56, -.62, .32, .40, 4), (1.60, -.05, 1.62, -.92, .34, .34, 3), (1.75, -.10, 1.72, -1.22, .36, .22, 2)): L.append(fall(S, sg * t, y, sg * t1, y1, w, .06, fl, .10, o=o))
        for t, y, y1, w, fl, o in ((1.80, .62, -.10, .36, .42, 6), (1.95, .40, -.45, .38, .44, 5), (2.15, .66, -.18, .38, .44, 6), (2.05, .10, -.85, .40, .40, 4), (2.35, .30, -.62, .40, .42, 5), (2.55, .60, -.30, .40, .42, 6), (2.45, -.05, -1.12, .40, .34, 3), (2.75, .22, -.80, .42, .40, 5), (2.95, .52, -.42, .40, .42, 6), (2.80, -.20, -1.35, .40, .24, 2)): L.append(fall(S, sg * t, y, sg * (t + j(.10)), y1 + j(.06), w, .07, fl, .12, o=o))
    L.append(fall(S, PI, .10, PI + .05, -1.0, .42, .07, .34, .10, o=4)); L.append(fall(S, PI, -.15, PI - .08, -1.42, .40, .06, .22, .06, o=2)); L.append(fall(S, PI, .75, PI, -.05, .40, .06, .42, .12, o=7))
    BUN = np.array([0, 1.38, -.42]); comb = []
    for t in np.r_[span(-1.15, 1.15, 19), span(1.4, 2 * PI - 1.4, 17)]:
        a = S(t, max(float(tab(SWEPT)(t)) + .03, .45 * (abs(t) > 1.3)), 1.); b = np.array([0, 1.17, -.38]); u = np.linspace(0, 1, 22)[:, None]; q = a * (1 - u) + b * u; d = (q - C_) / np.linalg.norm((q - C_) / AX_, axis=1, keepdims=True); comb.append((C_ + d, .75 + .5 * (r.random() > .5)))
    def extra(s, c, stage):
        if stage == 'under' or stage == 'over':                                                # the band, over the head from ear to ear
            if stage == 'over':
                a = np.linspace(-1.62, 1.62, 60); q = np.c_[.90 * np.sin(a), .12 + 1.10 * np.cos(a) * (np.cos(a) > 0) + .3 * np.cos(a) * (np.cos(a) <= 0), -.04 + .42 * np.cos(a) ** 2]; v = np.stack([-.0 * a, -.03 + 0 * a, .055 + 0 * a], -1); on = ((q - [0, .1, -.1]) @ s.R[2]) > -.10
                for i0, i1 in fh._runs(on, 4): P_ = np.vstack([s.P((q + v)[i0:i1]), s.P((q - v)[i0:i1])[::-1]]); kit.outline(c, P_, s.lf * 1.2, s.ink); c.fill(P_, s.flat('#1c1c22'))
        near = float((s.R @ (BUN - [0, .6, -.1]))[2]) > -.25
        if (stage == 'over' and near) or (stage == 'behind' and not near):
            q = s.P(BUN); rr = .29 * s.s; a = np.linspace(0, 2 * PI, 36)[:-1]; ax = s.P(BUN + [0, .1, -.05]) - q; blob = q + np.c_[np.cos(a) * 1.12, np.sin(a) * .98] * (rr * (1 + .04 * np.sin(3 * a)))[:, None]; kit.outline(c, blob, s.lo, s.ink); c.fill(blob, s.cols[1]); c.clip(blob); c.fill([blob, blob + s.ld * rr * .35], s.cols[2], .8, evenodd=True)
            for k, sg in ((.75, 1), (.35, 1), (-.05, 1), (-.45, 1), (-.85, 1)): u = np.linspace(-1, 1, 12); c.line(q + np.c_[(k + .18 * (1 - u * u)) * rr * 1.1, u * rr], s.lf * 1.1, s.hk, taper=(.2, .3))
            c.unclip()
    return dict(S=S, locks=L, lines=comb, extra=extra, long=True)


C_ = np.array([0, .22, -.08]); AX_ = np.array([.90, 1.02, .98])
new('3', ('#ffffff', '#f0f0f4', '#b4b8c6', '#26262e'), '#6f7f94', ([0, .12, .35, .7, .95, 1.2, 1.45, 1.8, 2.3, PI], [.58, .66, .74, .68, .50, .26, .02, -.16, -.40, -.55]), h03(), brow=.65, browcol='#b9bbc6', clean=True)


# ---- 04: a big round black afro
def h04():
    S = Skull(table=[(-.62, .70, .60, .72), (-.35, 1.02, .80, 1.10), (0, 1.24, .92, 1.34), (.45, 1.36, 1.06, 1.46), (.9, 1.32, 1.10, 1.42), (1.3, 1.12, .96, 1.18), (1.62, .76, .66, .80), (1.80, .40, .34, .42), (1.88, .02, .02, .02)]); r = np.random.default_rng(4); hem = tab(HAFRO); B = []
    for i in range(620):
        y = 1 - 2 * (i + .5) / 620; t = i * 2.39996; y_ = .63 + y * 1.24; t = math.atan2(math.sin(t), math.cos(t))
        if y_ < float(hem(t)) + .03: continue
        B.append((S(t, y_, .985), r.choice([.10, .13, .19], p=[.35, .4, .25]) * r.uniform(.9, 1.15), r.uniform(0, 6.28)))
    BQ = np.array([b[0] for b in B]); a = np.linspace(0, 2 * PI, 15)[:-1]; C1 = np.c_[np.cos(a), np.sin(a)]; g = np.linspace(-.3, 3.0, 10)
    def extra(s, c, stage):
        if stage not in ('behind', 'over'): return
        z = (BQ - [0, .5, -.1]) @ s.R[2]; P_ = s.P(BQ)
        idx = [i for i in np.argsort(z) if (z[i] > .02) == (stage == 'over')]
        if stage == 'behind':
            for i in idx: c.fill(P_[i] + C1 * (B[i][1] * s.s + s.lo * .8), s.ink)
            for i in idx: c.fill(P_[i] + C1 * (B[i][1] * s.s), s.cols[2])
            return
        for i in idx: c.fill(P_[i] + C1 * (B[i][1] * s.s + s.lo * .75), s.ink)
        for i in idx: c.fill(P_[i] + C1 * (B[i][1] * s.s), s.cols[1])
        for i in idx:
            q, rr, ph = P_[i], B[i][1] * s.s, B[i][2]; lit = float(((BQ[i] - [0, .5, -.1]) @ s.R.T) @ s.lc); c.fill(q + C1 * rr * .95, s.cols[1] * .55 + s.cols[2] * .45 if lit < .1 else s.cols[1])
            if s.s > 13: e = q + np.c_[np.cos(g + ph), np.sin(g + ph)] * rr * (.55 + .3 * abs(math.sin(ph * 3))); c.line(e, max(.9, s.lf * 1.25), s.cols[0] if lit > .28 else s.cols[0] * .62 + s.cols[1] * .38, taper=(.4, .5), alpha=.85)
    return dict(S=S, locks=[], extra=extra)


HAFRO = ([0, .5, .85, 1.02, 1.2, 1.4, 1.65, 2.2, PI], [.60, .60, .52, .30, -.05, -.12, .02, -.46, -.56])
new('4', ('#474751', '#1d1d22', '#0c0c10', '#050507'), '#3a2418', HAFRO, h04(), skin='skind', brow=1.0, browcol='#120f12', line=SHORT)


# ---- 05: long white waves from black roots, two ringlets in front
K5 = ('#4a4a55', '#1d1d23', '#0d0d12')
def h05():
    S = Skull(Y0=.32, TOP=1.24, AX=.90, FR=.90, BK=1.04, e=2.2, tuck=.02); j, r = R(5); L = []; ro = lambda: dict(root=(K5, .72 + j(.12)), rooty=1, col=('#ffffff', '#f3f1ef', '#b9b6c0'))
    for sg in (-1, 1):
        for t1, y1, w, fl, wv, o, u in ((.92, -.30, .24, .02, .02, 7, .26), (1.12, -.62, .28, .04, .04, 6, .30), (1.30, -.92, .32, .14, .06, 5, .27), (1.48, -1.12, .34, .30, .07, 4, .24), (1.62, -.78, .32, .46, .06, 5, .26), (1.75, -1.32, .36, .30, .08, 3, .22), (2.0, -1.10, .38, .36, .08, 4, .24), (2.2, -1.45, .40, .22, .09, 2, .22), (2.5, -1.20, .42, .30, .08, 4, .24), (2.7, -1.55, .42, .18, .09, 2, .22), (2.95, -1.30, .42, .26, .08, 3, .23)): L.append(fall(S, sg * (.10 + .55 * (t1 > 1.4) + .75 * (t1 > 1.9)), 1.22, sg * t1, y1 - .28 + j(.05), w * 1.25, .05, fl * 1.25, .16, wave=wv * 3.0, ph=j(1.), o=o, e=.45 if t1 < 1.4 else 1.1, **ro()))
    for t, y, w, wv, o in ((PI, -1.75, .50, .12, 5), (2.75, -1.50, .48, -.12, 6), (-2.75, -1.55, .48, .12, 6), (2.35, -1.30, .46, .13, 7), (-2.35, -1.36, .46, -.13, 7), (3.0, -1.20, .44, .12, 8), (-2.9, -1.05, .42, -.12, 8), (1.9, -1.15, .42, .12, 7), (-1.9, -1.10, .42, -.12, 7)): L.append(fall(S, t * .97, 1.22, t, y, w, .05, .22, .14, wave=wv * 1.7, nw=1.4, ph=j(.6), o=o, **ro()))
    for sg in (-1, 1):
        for x, y, z, w, o in ((1.02, .10, .30, .26, 8), (1.08, -.20, .05, .28, 9), (1.02, -.05, -.35, .28, 8), (.96, -.45, .22, .26, 9), (.92, -.55, -.45, .28, 9)): L.append(free([(sg * (x - .12), y + .30, z), (sg * (x + .12), y - .25, z), (sg * (x - .02), y - .62, z), (sg * (x + .26), y - .92, z), (sg * (x + .16), y - 1.16, z), (sg * (x + .36), y - 1.24, z)], _w(w, .15, .5, 1.5), o=o - 7, open=.40, col=('#ffffff', '#f3f1ef', '#b9b6c0')))
    def ring(s, c, sg, stage):
        y = np.linspace(-.42, -1.62, 90); a = np.linspace(0, 3.35 * 2 * PI, 90); rad = np.interp(y, [-1.62, -1.40, -.42], [.03, .13, .15]); q3 = np.c_[sg * .70 + rad * np.cos(a) * sg, y, .42 + rad * np.sin(a)]; w = np.interp(y, [-1.62, -1.45, -.9, -.42], [.02, .10, .20, .17]) * .5
        zz = np.cos(a) * 0 + np.sin(a); up = np.array([0, 1., 0]); A, B = s.P(q3 + up * w[:, None]), s.P(q3 - up * w[:, None])
        for front in (False, True):
            for i0, i1 in fh._runs((zz > -.12) == front, 3): P_ = np.vstack([A[i0:i1 + 1], B[i0:i1 + 1][::-1]]); c.line(P_, s.lf * 2.2, s.ink, closed=True, taper=(0, 0)); c.fill(P_, s.cols[1] if front else s.cols[2]); (c.line((A * .35 + B * .65)[i0 + 1:i1 - 1], s.lf, s.hk, taper=(.4, .4), alpha=.7) if front and s.s > 13 and i1 - i0 > 7 else None)
    def extra(s, c, stage):
        for sg in (-1, 1):
            vis = s.R[2, 2] > -.25 and not (abs(s.hi['yaw']) > 1.1 and float((s.R @ np.array([sg, 0, 0.]))[2]) < -.3)
            if (stage == 'over' and vis) or (stage == 'behind' and not vis): ring(s, c, sg, stage)
    d = dict(S=S, locks=L, extra=extra, long=True, dye=[(.40, ('#ffffff', '#f3f1ef', '#b9b6c0')), (.50, K5)], lines=[(arc(S, sg * .04, y, sg * .7, y - .28, 1.01), 1.2, ('#8d8d98',) * 3) for sg in (-1, 1) for y in (1.16, 1.02, .90)] + [(S(0 * U, .66 + .50 * U, 1.01), 1.6, ('#8d8d98',) * 3)]); return d


new('5', ('#ffffff', '#f3f1ef', '#b9b6c0', '#1c1c22'), '#5b6a7c', ([0, .3, .6, .85, 1.0, 1.2, 1.5, 2.2, PI], [.68, .64, .52, .36, .10, -.20, -.45, -.70, -.80]), h05(), brow=.60, browcol='#3a3a42', line=SWEPT)


# ---- 06: sandy, swept up and across in spikes, shaved sides
def h06():
    S = Skull(Y0=.45, TOP=1.16, AX=.74, FR=.80, BK=.94, e=2.6); j, r = R(6)
    def top(x, z): k = 1 - .20 * max(0, -z) ** 1.4; return float(np.interp(x, [-1, -.7, -.4, 0, .4, .7, 1], [-.90, -.66, -.36, .14, .62, .94, 1.16])), (float(np.interp(x, [-1, -.7, -.4, 0, .4, .7, 1], [1.0, 1.24, 1.38, 1.56, 1.54, 1.40, 1.08])) - .5) * k + .5
    L = plume(j, 8, top, -.74, .66, .60, .62, .30, .14, 6, rag=.17, open=.62, late=.24)
    for sg in (-1, 1):
        for t, y0, y1, fl, o in ((1.45, .50, .92, .08, 1), (1.75, .44, .86, .10, 1), (2.05, .44, .90, .10, 1), (2.35, .40, .84, .10, 1), (2.65, .40, .88, .10, 1), (2.95, .36, .80, .10, 1), (1.6, .74, 1.10, .10, 2), (2.2, .72, 1.10, .10, 2), (2.8, .72, 1.08, .10, 2)): L.append(rise(S, sg * t, y0, sg * t + .14, y1 + j(.04), _w(.30, .2, .55, 1.6), .03, fl, .02, o=o, open=.6))
    return dict(S=S, locks=L, upright=1, shaved=(SHAVED, .38), lines=[(arc(S, t, .72, t + .42, .98, 1.10), 1.3) for t in (-.80, -.45, -.10, .25)])


new('6', ('#fff0cc', '#e3c48e', '#a9824e', '#3a2618'), '#4a3524', ([0, .4, .75, .95, 1.05, 1.3, 1.7, 2.3, PI], [.66, .66, .62, .54, .48, .46, .46, .34, .30]), h06(), brow=1.0, browcol='#8a6438', clean=True)


# ---- 08: a soft mop, dusty pink running into crimson, two sprouts at the crown
def h08():
    S = Skull(Y0=.30, TOP=1.34, AX=1.02, FR=.98, BK=1.10, tuck=.10); j, r = R(8); L = []
    for t, y, w, b in ((-1.02, -.18, .36, 0), (-.74, .06, .34, .04), (-.48, .00, .30, .03), (-.20, -.14, .34, .05), (.05, .02, .30, .02), (.30, .10, .28, -.03), (.56, -.04, .34, -.04), (.84, .02, .30, -.03), (1.08, -.22, .36, 0)): L.append(fall(S, t * .72, .86, t, y, w, .05, .05, bow=b, o=4))
    for sg in (-1, 1):
        for t, y, w, fl, up, o in ((1.24, -.36, .38, .18, .12, 3), (1.46, -.22, .36, .30, .16, 4), (1.66, -.48, .40, .22, .12, 2), (1.88, -.30, .38, .32, .14, 3), (2.12, -.56, .42, .22, .08, 2), (2.36, -.38, .40, .28, .12, 3), (2.62, -.66, .42, .16, .04, 2), (2.88, -.44, .42, .24, .10, 3)): L.append(fall(S, sg * t * .94, .55, sg * t, y + j(.05), w, .06, fl, up, o=o))
        for t, y0, y, fl, o in ((1.20, 1.10, .28, .16, 6), (1.62, 1.10, .22, .24, 6), (2.05, 1.12, .20, .22, 6), (2.5, 1.10, .14, .20, 6), (2.9, 1.12, .20, .18, 6), (1.45, 1.22, .62, .14, 7), (2.2, 1.22, .60, .16, 7)): L.append(fall(S, sg * (t - .1), y0, sg * t, y + j(.05), .42, .05, fl, .10, o=o))
    L += [fall(S, PI, .55, PI, -.72, .44, .05, .14, o=2)]
    for t0, t, y, w, b in ((-.10, -.86, .42, .46, -.10), (.0, -.44, .26, .44, -.08), (.12, .10, .24, .44, .10), (.2, .52, .34, .42, .10), (.3, .92, .44, .44, .10)): L.append(fall(S, t0, 1.26, t, y, w, .04, .03, bow=b, o=6))
    L += [free([(.10, 1.26, -.02), (-.06, 1.44, .06), (-.30, 1.50, .10), (-.46, 1.42, .12)], .16, o=9, open=.1), free([(.06, 1.27, -.02), (.16, 1.42, .05), (.32, 1.47, .08), (.46, 1.42, .08)], .13, o=9, open=.1), free([(.12, 1.26, -.02), (.0, 1.36, .20), (-.12, 1.34, .36)], .12, o=9, open=.1)]
    d = [(-.45, ('#9a3a58', '#6e1c3e', '#451026')), (-.05, ('#c04a70', '#9c2450', '#641836')), (.35, ('#d8808a', '#b34c68', '#7c2c48')), (.72, ('#eab0ac', '#c9807f', '#96565e')), (1.4, ('#f2bcb4', '#cf8a86', '#9c5e64'))]
    return dict(S=S, locks=L, dye=d, spots=[(arc(S, t, .92, t * 1.04, .74), 1.7) for t in (-1.1, -.62, -.52, .5, .62, 1.1, 1.8, -1.9, 2.5)])


new('8', ('#eab0ac', '#c9807f', '#96565e', '#3a1220'), '#b8406a', ([0, .6, .9, 1.1, 1.5, 2.1, PI], [.46, .44, .36, .10, -.12, -.34, -.42]), h08(), brow=.60, browcol='#8e4456', line=SHORT)


# ---- 09: short lavender white, brushed off a side parting
def h09():
    S = Skull(Y0=.38, TOP=1.32, AX=.83, FR=.82, BK=1.0, e=2.5, tuck=.10); j, r = R(9); L = []
    for t in span(-1.0, 1.05, 15): d = (.30 if t > -.38 else -.34); L.append(rise(S, t, .58 + j(.02), t + d + j(.05), .98 + j(.05), .24, .05, .05, .02, o=6, dark=.0, open=.66))
    for t in span(-1.1, 1.1, 11): d = (.34 if t > -.38 else -.30); L.append(rise(S, t, .90, t + d, 1.22 + j(.03), .24, .05, .06, .05, o=7, open=.70))
    for t in span(1.12, 2 * PI - 1.12, 27):
        a = abs(math.atan2(math.sin(t), math.cos(t))); d = .16 if t < PI else -.16; low = float(np.interp(a, [1.1, 1.25, 1.45, 1.7, 2.3, PI], [.10, .04, .22, .0, -.28, -.36]))
        L.append(fall(S, t - d, .56, t + j(.04), low + j(.03), .22, .03, .05, .02, o=2, open=.72))
        L.append(fall(S, t - d, .92, t + j(.04), .34 + j(.05), .24, .04, .08, .04, o=3, open=.72))
        L.append(fall(S, t - d, 1.20, t + j(.04), .74 + j(.05), .26, .04, .09, .05, o=4, open=.72))
    for t in span(1.0, 2 * PI - 1.0, 11): L.append(fall(S, t - .2, 1.30, t, 1.06 + j(.03), .30, .04, .08, .05, o=5, open=.72))
    return dict(S=S, locks=L, upright=1, fine=.7, lines=[(arc(S, -.36, y, -.36 + d, y + .10, 1.05), 1.5) for y, d in ((.66, -.04), (.76, .06), (.88, -.03))])


new('9', ('#ffffff', '#ebe6f3', '#b6aac9', '#3a3348'), '#c9a53c', ([0, .3, .7, .95, 1.15, 1.32, 1.5, 1.8, 2.3, PI], [.60, .62, .60, .44, .16, .06, .20, .10, -.20, -.32]), h09(), brow=.85, browcol='#8d8298', eyes='liner', clean=True)


# ---- 10: blond curtains, blue below, two long tails at the neck
def h10():
    S = Skull(Y0=.32, TOP=1.32, AX=.94, FR=.96, BK=1.06, tuck=.12); j, r = R(10); L = []
    for sg in (-1, 1):
        for t, y, w, b, o in ((.62, .22, .30, .10, 9), (.84, -.10, .34, .12, 8), (1.04, -.34, .34, .10, 7), (1.22, -.26, .32, .06, 6)): L.append(fall(S, sg * .04, 1.30, sg * t, y, w * 1.2, .07, .03, bow=sg * b, o=o, e=.60))
        for t0, y0, t, y, w, fl, up, o in ((.5, 1.26, 1.42, .62, .40, .26, .14, 7), (.8, 1.22, 1.62, .28, .42, .30, .14, 6), (1.2, .95, 1.55, -.02, .40, .28, .10, 5), (1.7, 1.22, 2.0, .50, .44, .30, .12, 7), (1.9, 1.0, 2.2, .10, .44, .32, .10, 6), (2.3, 1.22, 2.6, .45, .46, .28, .10, 7), (2.6, .98, 2.8, .02, .46, .30, .08, 6), (1.9, .6, 2.05, -.22, .40, .24, .08, 4), (2.5, .6, 2.55, -.28, .42, .22, .06, 4)): L.append(fall(S, sg * t0, y0, sg * t, y + j(.04), w, .06, fl, up, o=o))
        for t, y0, y, w, fl, o in ((1.80, .0, -.46, .32, .20, 3), (1.95, -.15, -.72, .32, .16, 2), (2.2, -.1, -.62, .34, .18, 3), (2.3, -.35, -1.02, .32, .08, 1), (2.6, -.2, -.82, .36, .12, 2), (2.75, -.5, -1.20, .32, .04, 0)): L.append(dict(fall(S, sg * t, y0, sg * (t + .12), y, w, .02, fl, o=o)))
        L.append(free([(sg * .42, -.75, -.72), (sg * .50, -1.15, -.76), (sg * .42, -1.55, -.74), (sg * .54, -1.98, -.70)], .17, o=0, open=.1)); L.append(free([(sg * .32, -.72, -.76), (sg * .37, -1.05, -.80), (sg * .44, -1.32, -.80), (sg * .40, -1.62, -.78)], .13, o=0, open=.1))
    L += [fall(S, PI, 1.22, PI + .06, .42, .46, .06, .26, .1, o=8), fall(S, PI, .6, PI, -.30, .46, .05, .22, .06, o=5), fall(S, PI, -.2, PI - .05, -1.12, .36, .02, .06, o=1)]
    d = [(-1.7, ('#3a62b8', '#1b3f92', '#10265e')), (-.8, ('#2f78cc', '#1450a4', '#0d2f6c')), (-.38, ('#5cb8ee', '#1c84ce', '#12528e')), (-.10, ('#c6ecf8', '#86cbea', '#4a90c0')), (.16, ('#fff2cf', '#e8dcba', '#b59a68')), (.5, ('#fff0cc', '#ecd2a0', '#b28a58'))]
    return dict(S=S, teeth=.006, locks=L, dye=d, long=True, lines=[(arc(S, sg * .05, 1.18, sg * .85, .55, 1.02, sg * .10), 1.3) for sg in (-1, 1)])


new('10', ('#fff0cc', '#ecd2a0', '#b28a58', '#33241c'), '#2f7fd0', ([0, .3, .6, .85, 1.05, 1.3, 1.6, 2.2, PI], [.74, .70, .58, .38, .10, -.10, -.20, -.60, -.75]), h10(), brow=.60, browcol='#a9834e', eyes='liner')


# ---- 13: ash, a tall flame of a crest over shaved sides, one thin strand across the brow
def h13():
    S = Skull(Y0=.55, TOP=1.40, AX=.74, FR=.80, BK=.94, e=2.4); j, r = R(13)
    def top(x, z): k = 1 - .26 * max(0, -z) ** 1.4; a = .88 * x; return a - .05, (float(np.interp(a, [-.92, -.80, -.60, -.40, -.18, .05, .30, .52, .72, .92], [1.22, 1.46, 1.72, 1.92, 2.12, 2.04, 1.90, 1.72, 1.50, 1.22])) - .5) * k + .5
    L = plume(j, 10, top, -.74, .62, .62, .64, .27, .10, 13, .5, rag=.15, open=.60, late=.24)
    for sg in (-1, 1):
        for t, y0, y1, fl, o in ((1.38, .56, 1.10, .05, 2), (1.55, .52, .98, .06, 1), (1.85, .50, 1.04, .06, 1), (2.15, .46, .98, .06, 1), (2.45, .44, 1.04, .06, 1), (2.75, .42, .96, .06, 1), (3.05, .42, 1.02, .06, 1), (1.7, .80, 1.24, .06, 2), (2.3, .80, 1.24, .06, 2), (2.9, .80, 1.22, .06, 2)): L.append(rise(S, sg * t, y0, sg * t, y1 + j(.04), _w(.30, .2, .55, 1.6), .03, fl, .04, o=o, open=.6))
    L.append(free([(-.16, .70, .82), (.08, .62, .86), (.32, .48, .84), (.56, .33, .68), (.74, .22, .40)], _w(.13, .5, .3, 1.3), o=9, open=.02, hl=0))
    return dict(S=S, locks=L, upright=1, shaved=(SHAVED, .36), lines=[(arc(S, t, .72, t * 1.1 + .05, 1.02, 1.12), 1.3) for t in (-.85, -.55, -.28, .02, .30, .55, .85)])


new('13', ('#f3efe6', '#cfc6b6', '#93877a', '#2c2622'), '#5d5a50', ([0, .4, .75, .95, 1.05, 1.3, 1.7, 2.3, PI], [.66, .66, .62, .56, .52, .50, .50, .40, .36]), h13(), brow=1.15, browcol='#7d7264', clean=True)


# ---- 15: loose brown waves over orange sports glasses
def h15():
    S = Skull(Y0=.30, TOP=1.34, AX=1.0, FR=.98, BK=1.08, tuck=.08); j, r = R(15); L = []
    for sg in (-1, 1):
        for t, y, w, b, o in ((.60, .10, .16, .16, 9), (.76, -.28, .20, .16, 8), (.94, -.50, .30, .14, 7), (1.14, -.72, .36, .10, 6)): L.append(fall(S, sg * .05 - .10, 1.32, sg * t, y + j(.04), w * 1.2, .10, .14, .10, bow=sg * b, wave=.07, nw=1.2, ph=sg * .4, o=o, e=.60))
        for t0, y0, t, y, w, fl, up, o in ((.5, 1.28, 1.38, -.34, .42, .24, .14, 6), (.9, 1.25, 1.55, .04, .42, .32, .16, 7), (1.4, .8, 1.60, -.58, .42, .26, .12, 4), (1.6, 1.24, 1.95, -.06, .46, .30, .12, 7), (1.9, .8, 2.05, -.50, .44, .28, .10, 5), (2.2, 1.24, 2.45, -.14, .48, .26, .08, 7), (2.4, .7, 2.5, -.66, .46, .20, .06, 4), (2.8, 1.24, 2.9, -.22, .48, .22, .06, 7), (2.8, .5, 2.85, -.86, .44, .10, .0, 3), (2.2, .2, 2.3, -.80, .40, .12, .02, 2)): L.append(fall(S, sg * t0, y0, sg * t, y + j(.05), w, .06, fl * 1.35, up * 1.5, bow=sg * .06, wave=.10, nw=1.3, ph=j(.8), o=o))
    L += [free([(sg * .16 - .05, 1.02, .82), (sg * .34, .62, .92), (sg * .46, .18, .90), (sg * .44, -.24 - .08 * (sg > 0), .86)], .10, o=11, open=.05) for sg in (-1, 1)] + [fall(S, PI, .4, PI, -.94, .46, .04, .08, o=2), fall(S, -.9, 1.26, -.52, .50, .30, .10, .0, bow=-.16, o=10), fall(S, .5, 1.27, .50, .52, .26, .10, .0, bow=.12, o=10)]
    for sg in (-1, 1):
        for x, y, z, w, o in ((.98, .20, .25, .26, 8), (1.02, -.02, -.10, .28, 9), (.96, .05, -.50, .28, 8)): L.append(free([(sg * (x - .10), y + .34, z), (sg * (x + .10), y - .06, z), (sg * (x + .02), y - .34, z), (sg * (x + .20), y - .56, z), (sg * (x + .40), y - .52, z)], _w(w, .15, .5, 1.5), o=o - 6, open=.35))
    def extra(s, c, stage):
        H_ = s.H
        if stage == 'face' and s.R[2, 2] > -.2:
            up = [(-.66, .17), (-.40, .16), (-.17, .11), (-.09, .045), (0, .03), (.09, .045), (.17, .11), (.40, .16), (.66, .17)]; dn = [(.64, .02), (.54, -.14), (.30, -.215), (.16, -.17), (.0, -.045), (-.16, -.17), (-.30, -.215), (-.54, -.14), (-.64, .02)]
            zf = lambda x, y: .90 - .62 * abs(x) ** 2.0; q3 = lambda q: s.P(np.array([(x, y, zf(x, y)) for x, y in q])); vis = 1; P_ = q3(up + dn); kit.outline(c, P_, s.lo * .9, s.ink); A, B = s.P(np.array([0, .17, .8])), s.P(np.array([0, -.21, .8])); c.grad([P_], A, B, [(0, s.flat('#e8481e'), .95), (.45, s.flat('#f58234'), .90), (1, s.flat('#ffcf96'), .84)])
            if s.s > 13: c.clip(P_); [c.fill(q3([(x, .2), (x + .10, .2), (x - .02, -.25), (x - .12, -.25)]), '#fff2dc', .45) for x in (-.36, .34)]; c.unclip()
            for e in (-1, 1):
                if float((s.R @ np.array([e, 0, .15]))[2]) > -.02: c.line(s.P(np.array([(e * .66, .15, .62), (e * .76, .13, .30), (e * .78, .10, -.05)])), max(1.6, s.s * .062), s.ink, taper=(0, .1)); c.line(s.P(np.array([(e * .66, .15, .62), (e * .76, .13, .30), (e * .78, .10, -.05)])), max(1., s.s * .036), '#f4f4f6', taper=(0, .1))
            c.line(q3(up), max(1.8, s.s * .066), s.ink, taper=(0, 0), press=0); c.line(q3(up), max(1.1, s.s * .040), '#f7f7f9', taper=(0, 0), press=0)
    return dict(S=S, locks=L, extra=extra, spots=[(arc(S, t, .98, t * 1.05, .72), 1.8) for t in (-1.2, -.9, .85, 1.25, 1.9, -2.0, 2.7)])


new('15', ('#96604a', '#4c2f2c', '#2b1a1b', '#120a0b'), '#7a4a2c', ([0, .3, .6, .85, 1.05, 1.3, 1.6, 2.2, PI], [.68, .64, .54, .36, .05, -.20, -.30, -.52, -.62]), h15(), skin='skinw', brow=.8, browcol='#3a2422', line=SWEPT)


# ---- 16: shaggy pink with one long plait
def h16():
    S = Skull(Y0=.28, TOP=1.34, AX=.98, FR=.98, BK=1.06, tuck=.12); j, r = R(16); L = []
    for t, y, w in ((-1.12, -.36, .28), (-.92, -.12, .26), (-.72, -.26, .26), (-.52, .02, .24), (-.34, -.06, .24), (-.16, .04, .22), (.02, -.24, .30), (.20, .02, .22), (.38, -.10, .24), (.56, .04, .24), (.74, -.16, .26), (.94, -.10, .26), (1.12, -.34, .28)): L.append(fall(S, t * .8, 1.0, t, y, w * 1.12, .05, .02, o=4 + (y < -.1)))
    for sg in (-1, 1):
        for t in span(1.3, 3.05, 9): L.append(fall(S, sg * t, .6, sg * (t + j(.05)), -.42 - .10 * (t > 1.8) - .12 * (t > 2.4) + j(.09), .32, .05, .12, -.02, o=2 + int(r.random() > .5)))
        for t in span(1.25, 3.0, 7): L.append(fall(S, sg * t, 1.18, sg * (t + j(.06)), .12 + j(.10), .36, .06, .22, .06, o=6))
        for t in span(1.1, 2.9, 5): L.append(fall(S, sg * t, 1.27, sg * (t + j(.06)), .66 + j(.06), .36, .06, .20, .10, o=7))
    for t0, t, y, w in ((-.2, -1.0, .30, .36), (-.1, -.62, .22, .36), (0, -.24, .26, .34), (.05, .14, .20, .36), (.1, .50, .26, .34), (.2, .88, .32, .36)): L.append(fall(S, t0, 1.28, t, y, w, .05, .02, o=6, dark=.0))
    L += [free([(.06, 1.28, -.02), (-.10, 1.46, .05), (-.36, 1.52, .08), (-.54, 1.42, .10)], .16, o=9, open=.12), free([(.10, 1.28, -.04), (.10, 1.48, .02), (.02, 1.62, .04)], .15, o=9, open=.12), free([(.10, 1.28, -.02), (.26, 1.44, .04), (.44, 1.48, .06), (.60, 1.40, .06)], .14, o=9, open=.12), free([(.04, 1.27, -.10), (-.06, 1.44, -.24), (-.14, 1.46, -.40)], .14, o=9, open=.12)]
    def extra(s, c, stage):                                                                   # the plait: crossing pads, a tie, a tuft
        vis = float((s.R @ unit(np.array([.62, 0, .55])))[2]) > -.18
        if not ((stage == 'over' and vis) or (stage == 'behind' and not vis)): return
        lag = s.lag * .6; ax = lambda y: np.array([.66 + .03 * math.sin(y * 3), y, .60]) + lag * ((-.05 - y) / 1.2) ** 2 * .5; n = 8; Y = np.linspace(-.10, -1.02, n + 1); t = np.linspace(0, 2 * PI, 22)[:-1]; ba, sh = s.cols[1], s.cols[2]
        tq = s.P(ax(-1.10)); P_ = tq + np.array([(-.05, 0), (-.10, .14), (-.07, .30), (0, .24), (.04, .33), (.09, .16), (.05, 0)]) * s.s; kit.outline(c, P_, s.lo * .9, s.ink); c.fill(P_, ba)
        for i in range(n):
            y = (Y[i] + Y[i + 1]) / 2; w = float(np.interp(i, [0, 2, n - 1], [.125, .13, .085])); sg = 1 if i % 2 else -1; q, dn = s.P(ax(y)), s.P(ax(y - .1)) - s.P(ax(y)); dn = dn / (np.hypot(*dn) + 1e-6); nn = np.array([-dn[1], dn[0]]); L_ = (Y[0] - Y[1]) * s.s * .98; g = sg * .62; e1, e2 = dn * math.cos(g) + nn * math.sin(g), nn * math.cos(g) - dn * math.sin(g); blob = q + nn * sg * w * .34 * s.s + np.outer(np.cos(t) * L_, e1) + np.outer(np.sin(t) * w * .62 * s.s, e2); c.line(blob, s.lo * 1.5, s.ink, closed=True, taper=(0, 0)); c.fill(blob, ba); c.clip(blob); c.fill([blob, blob - np.array([-s.ld[0], .4]) * w * .5 * s.s], sh, .8, evenodd=True); c.unclip()
        q0, q1 = s.P(ax(-1.03)), s.P(ax(-1.11)); c.line(np.array([q0, q1]), .17 * s.s, s.flat('#26222c'), taper=(0, 0), press=0)
    return dict(S=S, locks=L, extra=extra, spots=[(arc(S, t, y, t * 1.02, y - .2), 1.6) for t, y in ((-1.1, .70), (-.98, .66), (-.5, .74), (-.42, .70), (.12, .74), (.2, .68), (.66, .74), (.75, .68), (1.4, .8), (-1.6, .8), (2.1, .8), (-2.4, .8))])


new('16', ('#ff9cc4', '#e4639a', '#99365f', '#3c1226'), '#e0588e', ([0, .6, .9, 1.1, 1.5, 2.1, PI], [.40, .40, .32, .06, -.14, -.34, -.44]), h16(), brow=.60, browcol='#a8406e', line=SHORT)


# ---- 20: pale blond, combed over from a high forehead, long at the sides
def h20():
    S = Skull(Y0=.34, TOP=1.22, AX=.92, FR=.86, BK=1.02, e=2.2, tuck=.12); j, r = R(20); L = []
    for t, y, w, b, o in ((.55, .62, .24, .22, 6), (.80, .30, .26, .20, 7), (1.0, .02, .28, .16, 6), (1.16, -.24, .30, .12, 5), (1.30, -.42, .32, .10, 4)): L.append(fall(S, -.42, 1.12, t, y, w * 1.2, .12, .03, bow=b, o=o, e=.8))
    for t0, y0, t, y, fl, o in ((.3, 1.2, 1.42, .22, .16, 7), (.8, 1.18, 1.62, -.10, .18, 6), (1.0, .9, 1.55, -.40, .14, 4), (1.5, 1.18, 1.95, .0, .14, 6), (1.9, 1.0, 2.1, -.38, .10, 4), (2.3, 1.18, 2.5, -.12, .10, 6), (2.5, .8, 2.6, -.52, .06, 3), (3.0, 1.18, 3.0, -.20, .08, 6)): L.append(fall(S, t0, y0, t, y + j(.04), .42, .06, fl, .03, bow=.05, o=o))
    for t0, y0, t, y, fl, o in ((-.50, 1.06, -.86, .32, .02, 6), (-.62, 1.10, -1.08, -.02, .05, 5), (-.75, 1.12, -1.28, -.30, .06, 4), (-.9, 1.16, -1.50, .02, .14, 6), (-1.2, .9, -1.60, -.40, .12, 3), (-1.6, 1.18, -1.95, -.02, .14, 6), (-1.95, .9, -2.15, -.42, .10, 4), (-2.4, 1.18, -2.55, -.14, .10, 6), (-2.65, .7, -2.7, -.54, .06, 3), (-3.1, .7, -3.12, -.58, .06, 2)): L.append(fall(S, t0, y0, t, y + j(.04), .38, .06, fl, .03, bow=-.05, o=o))
    L += [spike(S, -1.30, .80, .42, .11, .78, -.1, .1, o=8, open=.05), spike(S, 1.45, .40, .36, .12, -.35, .3, .0, o=8, open=.1)]
    return dict(S=S, locks=L, lines=[(arc(S, -.40, 1.06 - k * .10, .75 + k * .06, .74 - k * .16, 1.05, .14), 1.2) for k in range(3)])


new('20', ('#fffbe8', '#ecdfb8', '#b39f72', '#33291c'), '#6b7f8c', ([0, .3, .6, .85, 1.0, 1.2, 1.45, 1.8, 2.3, PI], [.80, .80, .72, .52, .26, .02, -.12, -.24, -.42, -.50]), h20(), brow=.85, browcol='#9c8858', clean=True)


# ---- 22: olive blond, short, a jagged fringe
def h22():
    S = Skull(Y0=.36, TOP=1.30, AX=.90, FR=.92, BK=1.04, e=2.5, tuck=.10); j, r = R(22); L = []
    for t, y, w in ((-.98, .16, .28), (-.80, .30, .24), (-.62, .18, .26), (-.44, .30, .22), (-.27, .20, .24), (-.12, .28, .20), (.06, .04, .30), (.22, .24, .22), (.38, .16, .24), (.55, .28, .22), (.70, .12, .26), (.88, .24, .24), (1.02, .08, .26)): L.append(fall(S, t * .9, .82, t, y, w * 1.15, .04, o=5, open=.42))
    for t in span(1.12, 2 * PI - 1.12, 21): a = abs(math.atan2(math.sin(t), math.cos(t))); L.append(fall(S, t, .5, t + j(.04), float(np.interp(a, [1.1, 1.4, 1.8, 2.4, PI], [.04, .02, -.02, -.24, -.34])) + j(.05), .30, .03, .05, o=3 + int(r.random() > .5), open=.42))
    for t in span(-PI, PI, 21)[:-1]: L.append(fall(S, t, 1.22, t + .12 + j(.05), .60 + j(.07), .34, .03, .05 * (abs(t) > 1.1), .02, o=7, open=.80))
    for t in span(1.15, 2 * PI - 1.15, 17): L.append(fall(S, t, .86, t + .08 + j(.04), .20 + j(.06), .32, .03, .07, .02, o=6, open=.74))
    L += [spike(S, a, y, ln, .13, up, le, .1, o=8, open=.2) for a, y, ln, up, le in ((-.95, 1.08, .32, .45, .5), (-.6, 1.16, .34, .6, .7), (-.3, 1.20, .32, .65, .7), (.5, 1.18, .34, .35, .8), (1.3, 1.02, .30, .10, .6), (1.45, .8, .28, -.1, .4), (2.4, 1.05, .30, .2, .4), (-2.4, 1.05, .30, .25, -.3), (3.0, 1.0, .28, .1, .4))]
    return dict(S=S, locks=L, spots=[(arc(S, t, .92 + .03 * math.sin(9 * t), t, .74 + .05 * math.cos(7 * t)), 1.8) for t in (-1.25, -.95, -.7, -.62, -.2, .1, .18, .55, .85, 1.2, 1.7, -1.8, 2.4, -2.5)])


new('22', ('#f3f0c0', '#cfc88a', '#928c56', '#33301c'), '#a99a3c', ([0, .6, .9, 1.05, 1.3, 1.5, 1.8, 2.3, PI], [.46, .46, .40, .28, .16, .16, .10, -.14, -.24]), h22(), skin='skinw', brow=.80, browcol='#8d8650', eyes='liner', line=SHORT)


# ---- 69: a dark violet mop of loose curls, one long lock in front
def h69():
    S = Skull(Y0=.28, TOP=1.36, AX=1.04, FR=1.0, BK=1.10, tuck=.08); j, r = R(69); L = []
    for t, y, w, b in ((-1.04, -.30, .32, 0), (-.80, -.10, .30, .04), (-.56, -.02, .28, .04), (-.32, -.12, .28, .05), (-.08, .0, .28, .04), (.16, -.06, .28, -.04), (.40, .02, .28, -.04), (.80, -.06, .30, 0), (1.06, -.34, .34, 0)): L.append(fall(S, t * .75, .95, t, y, w * 1.12, .06, .05, .04, bow=b, wave=.05, ph=j(2), o=4))
    for sg in (-1, 1):
        for t, y, fl, up, o in ((1.24, -.52, .16, .14, 3), (1.42, -.34, .26, .20, 4), (1.62, -.62, .20, .16, 2), (1.84, -.40, .28, .18, 4), (2.08, -.70, .20, .14, 2), (2.32, -.46, .26, .16, 4), (2.58, -.78, .16, .10, 2), (2.86, -.50, .22, .14, 4)): L.append(fall(S, sg * t * .95, .5, sg * t, y + j(.05), .38, .06, fl, up, wave=.09, nw=1.3, ph=j(2), o=o))
        for t, y, o in ((1.15, .34, 6), (1.55, .18, 6), (1.95, .22, 6), (2.4, .12, 6), (2.85, .18, 6), (1.4, .72, 7), (2.1, .70, 7), (2.8, .70, 7)): L.append(fall(S, sg * (t - .15), 1.24, sg * t, y + j(.06), .40, .06, .24, .16, wave=.06, ph=j(2), o=o))
    for t0, t, y, w, b in ((-.05, -.90, .40, .42, -.12), (.0, -.50, .24, .40, -.10), (.08, -.12, .28, .38, -.04), (.14, .30, .22, .40, .10), (.2, .78, .34, .42, .12)): L.append(fall(S, t0, 1.29, t, y, w, .05, .03, .03, bow=b, wave=.03, o=6))
    L += [fall(S, PI, .5, PI, -.80, .40, .05, .12, .08, wave=.08, o=3), free([(.52, .62, .78), (.62, .20, .84), (.56, -.15, .82), (.70, -.50, .72), (.58, -.82, .66), (.72, -1.08, .62), (.60, -1.16, .62)], .24, o=8, open=.12), free([(.60, .50, .72), (.74, .05, .74), (.70, -.35, .70), (.84, -.70, .60), (.78, -.92, .58)], .18, o=7, open=.12)]
    L += [free([(.06, 1.30, -.02), (-.10, 1.46, .05), (-.36, 1.52, .08), (-.54, 1.42, .10)], .16, o=9, open=.12), free([(.10, 1.30, -.04), (.10, 1.48, .02), (.02, 1.62, .04)], .15, o=9, open=.12), free([(.10, 1.30, -.02), (.26, 1.44, .04), (.44, 1.48, .06), (.60, 1.40, .06)], .14, o=9, open=.12), free([(.04, 1.27, -.10), (-.06, 1.44, -.24), (-.14, 1.46, -.40)], .14, o=9, open=.12)]
    return dict(S=S, locks=L, long=True, spots=[(arc(S, t, y, t * 1.02, y - .26), 2.0) for t, y in ((-1.05, .78), (-.98, .70), (-.34, .74), (-.24, .70), (.5, .74), (.9, .76), (1.0, .7), (1.7, .8), (-1.8, .8), (2.6, .8), (-2.7, .8))])


new('69', ('#8076c4', '#2e2a42', '#191724', '#08070d'), '#7a62c8', ([0, .6, .9, 1.1, 1.5, 2.1, PI], [.42, .42, .34, .04, -.18, -.40, -.50]), h69(), brow=.75, browcol='#1e1b2c', line=SHORT)


# ---- 76: a black buzz cut with a sharp hairline
H76 = ([0, .18, .40, .56, .70, .86, 1.0, 1.12, 1.24, 1.40, 1.75, 2.3, PI], [.50, .52, .60, .70, .66, .50, .34, .28, -.02, .10, .08, -.20, -.32])
def h76():
    S = Skull(Y0=.35, TOP=1.12, AX=.79, FR=.80, BK=.97, e=2.2, tuck=.08)
    def extra(s, c, stage):
        if stage == 'shell' and s.s > 9:
            for t0 in (-.95, .75): q = arc(S, t0, .98, t0 * 1.35, .55, 1.); s.stroke(c, q, s.s * .10, s.cols[0], (.5, .5), .1, .5)
    return dict(S=S, locks=[], extra=extra, rim=.16, teeth=0.)


new('76', ('#6c7076', '#2c2e33', '#17181c', '#08080a'), '#4b4b50', H76, h76(), skin='skinw', brow=1.55, browcol='#1c1b1e', eyes='round')


# ---- 99: white hair tied up in a topknot with a red ribbon, black roots in front, two long straight locks
K99 = ('#5a5a62', '#2b2b2e', '#151518')
def h99():
    S = Skull(Y0=.34, TOP=1.22, AX=.88, FR=.88, BK=1.02, e=2.2, tuck=.10); j, r = R(99); L = []; KN = np.array([0, 1.24, -.20])
    for sg in (-1, 1):
        for t, y, w, b, o, u in ((.62, -.55, .16, .16, 9, .26), (.80, -1.62, .30, .16, 8, .24), (.98, -1.30, .26, .14, 7, .28), (1.12, -.62, .22, .10, 6, .30)): L.append(fall(S, sg * .05, 1.10, sg * t, y, w * 1.15, .08, -.04, bow=sg * b * .6, o=o, root=(K99, u), sway=1.2, e=.42))
        for t, y0, y, w, o in ((1.5, .12, -.36, .28, 1), (1.7, .16, -.52, .32, 2), (1.95, .16, -.62, .34, 1), (2.2, .14, -.74, .34, 2), (2.5, .12, -.84, .36, 1), (2.8, .12, -.92, .36, 2)): L.append(fall(S, sg * t, y0, sg * (t + .10), y + j(.04), w, .03, .02, o=o, col=K99, hl=0))
        for t in span(1.15, 3.0, 8): L.append(dict(fall(S, sg * t * .9, .98, sg * t, .10 - .10 * (t > 2) + j(.05), .34, .035, .02, o=4), hl=.0))
    L.append(fall(S, PI, .10, PI, -.98, .36, .03, .02, o=2, col=K99, hl=0))
    comb = []
    for t in np.r_[span(-3.0, -1.1, 9), span(1.1, 3.1, 10)]:
        a = S(t, .30, 1.); u = np.linspace(0, 1, 22)[:, None]; q = a * (1 - u) + KN * u; d = (q - C_) / np.linalg.norm((q - C_) / (AX_ * [1, 1.02, 1]), axis=1, keepdims=True); comb.append((C_ + d, 1.2))
    def extra(s, c, stage):
        if stage == 'shell':                                                                  # black in front of a jagged edge, and the zigzag parting
            t = np.linspace(-1.35, 1.35, 41); yb = np.interp(np.abs(t), [0, .5, 1., 1.35], [1.10, 1.06, .88, .62]) + .05 * np.where(np.arange(41) % 2, 1, -1); q = np.vstack([S(t, yb, 1.01), S(t[::-1], .2 + 0 * t, 1.01)])
            if s.R[2, 2] > -.1: c.fill(s.P(q), s.tone(K99)[1])
        if stage == 'over' and s.s > 9: z = np.linspace(.70, 1.12, 9); s.stroke(c, S(np.where(np.arange(9) % 2, .055, -.055), z, 1.05), s.lf * 1.6, s.ink, (0, .2))
        if stage == ('over' if s.R[2, 1] > -.55 else 'behind'):
            b = KN + [0, -.02, 0]; P3 = s.P; up = P3(b + [0, .9, -.10]) - P3(b); ln = np.hypot(*up) + 1e-6; up = up / ln; nn = np.array([-up[1], up[0]]); q = P3(b); K = lambda e: q + nn * e[0] * s.s + up * e[1] * s.s
            prof = [(-.10, .0), (-.17, .20), (-.235, .42), (-.21, .62), (-.10, .78), (0, .82), (.10, .78), (.21, .62), (.235, .42), (.17, .20), (.10, .0)]; P_ = spl(np.array([K(e) for e in prof]), n=6); kit.outline(c, P_, s.lo, s.ink); c.fill(P_, s.cols[1]); c.clip(P_); c.fill([P_, P_ + s.ld * .10 * s.s], s.cols[2], .8, evenodd=True); [c.line(spl(np.array([K((x * .5, .03)), K((x, .40)), K((x * .55, .74))]), n=6), s.lf * 1.1, s.hk, taper=(.1, .5)) for x in (-.13, -.02, .10)]; c.unclip()
            red = s.flat('#8e2a2e')
            for e in (-1, 1): rb = np.array([K((e * .04, .02)), K((e * .26, .0)), K((e * .50, .14)), K((e * .53, .07)), K((e * .28, -.07)), K((e * .04, -.05))]); kit.outline(c, rb, s.lf * 1.3, s.ink); c.fill(rb, red)
            kn = np.array([K((-.13, .05)), K((.13, .05)), K((.14, -.05)), K((-.14, -.05))]); kit.outline(c, kn, s.lf * 1.3, s.ink); c.fill(kn, red)
    return dict(S=S, teeth=0., rim=0., locks=L, lines=comb, extra=extra, long=True)


new('99', ('#ffffff', '#e4e4ec', '#a7a8ba', '#24242c'), '#8a3a3e', ([0, .2, .5, .8, 1.0, 1.2, 1.5, 2.2, PI], [.76, .72, .62, .44, .22, .02, -.05, -.22, -.30]), h99(), brow=.65, browcol='#34343a', clean=True)


# ---- 01 and 07 have no picture: their hair is free invention.  01: auburn, parted at one side, a full fringe swept across, ends turned out
def h01():
    S = Skull(Y0=.32, TOP=1.32, AX=.96, FR=.95, BK=1.07, e=2.3, tuck=.12); j, r = R(101); L = []
    for t, y, w, b, o in ((-1.06, -.12, .34, -.04, 5), (-.84, .10, .34, -.06, 6), (-.62, .26, .32, -.06, 7), (-.14, .34, .36, .10, 8), (.14, .22, .38, .14, 9), (.40, .12, .40, .16, 8), (.66, .02, .38, .14, 7), (.90, -.10, .36, .10, 6), (1.10, -.24, .34, .06, 5)): L.append(fall(S, -.40 + (t + .40) * .30, 1.12, t, y + j(.02), w * 1.12, .10, .04, .02, bow=b, o=o, open=.5))
    for sg in (-1, 1):
        for t, y, w, fl, up, o in ((1.24, -.30, .36, .16, .10, 3), (1.46, -.16, .36, .26, .14, 4), (1.68, -.42, .38, .20, .10, 2), (1.92, -.24, .38, .30, .14, 3), (2.16, -.50, .40, .20, .08, 2), (2.42, -.32, .40, .28, .12, 3), (2.70, -.56, .42, .16, .04, 2), (2.95, -.38, .42, .24, .10, 3)): L.append(fall(S, sg * t * .92, .62, sg * t, y + j(.05), w, .06, fl, up, o=o, open=.5))
        for t, y0, y, fl, o in ((1.22, 1.14, .34, .12, 6), (1.62, 1.12, .24, .20, 6), (2.05, 1.12, .22, .20, 6), (2.5, 1.10, .16, .20, 6), (2.9, 1.12, .20, .18, 6), (1.45, 1.24, .66, .10, 7), (2.2, 1.24, .62, .12, 7)): L.append(fall(S, sg * (t - .12), y0, sg * t, y + j(.05), .42, .05, fl, .08, o=o, open=.55))
    L += [fall(S, PI, .55, PI, -.52, .44, .05, .16, o=2), free([(-.34, 1.24, .14), (-.44, 1.44, .22), (-.30, 1.54, .30), (-.10, 1.46, .36)], .13, o=10, open=.1)]
    return dict(S=S, locks=L, lines=[(arc(S, -.40, .82, -.36, 1.18, 1.05), 1.5)])


new('1', ('#e08a54', '#a9482a', '#6c2618', '#2c100b'), '#4f8a5c', ([0, .6, .9, 1.1, 1.5, 2.1, PI], [.50, .48, .38, .10, -.10, -.30, -.40]), h01(), skin='skinw', brow=.95, browcol='#7a3420', line=SHORT)


# ---- 07: short black hair pushed forward into thick points with teal ends, close-cut sides
def h07():
    S = Skull(Y0=.45, TOP=1.22, AX=.79, FR=.84, BK=.97, e=2.5); j, r = R(107); L = []
    for t, y, w in ((-.92, .30, .30), (-.66, .16, .30), (-.40, .30, .28), (-.16, .14, .30), (.10, .28, .28), (.34, .12, .30), (.60, .28, .28), (.84, .18, .30)): L.append(fall(S, t * .8, 1.10, t, y + j(.02), w * 1.2, .16, .10, .03, bow=.05, o=9, open=.35))
    for t in span(-1.0, 1.0, 7): L.append(spike(S, t, 1.04 + j(.04), .44, .26, .50, .25 + j(.1), .15, o=8, open=.35))
    for t in span(-PI, PI, 15)[:-1]: L.append(spike(S, t, 1.12 + j(.05), .40, .26, .72, j(.35), .1, o=6, open=.4))
    for t in span(1.15, 2 * PI - 1.15, 12): L.append(spike(S, t, .92 + j(.05), .34, .26, .30, j(.3), .1, o=5, open=.4))
    for t in span(1.2, 2 * PI - 1.2, 19): L.append(fall(S, t, .86, t + j(.04), .46 + j(.05), .24, .03, .05, .02, o=2, open=.6))
    return dict(S=S, locks=L, upright=1, shaved=(SHAVED, .46))


new('7', ('#4fb7b4', '#1c2b31', '#10181c', '#05090b'), '#2f8f8c', ([0, .5, .8, .95, 1.05, 1.3, 1.7, 2.3, PI], [.60, .60, .56, .52, .48, .46, .46, .34, .30]), h07(), skin='skint', brow=1.05, browcol='#12181b', eyes='liner', clean=True)


# ---- the two goalkeepers
from duel import keeper as kp
_KL = lambda no: (('R', 1, [([_o2], 'acecream'), ([_i2], 'aceblk'), (_w2, 'acecream')]), ('L', -1, kp.flat(ac._n(no)[1], {'acetan': 'acecream'})))
from duel.ace import _o, _i, _w as _wi, _o2, _i2, _w2, _bars
for _n_ in ('b01', 'b99'): kp.keeper(_n_, 'kpgreen', [(_bars(388, 350), 'acecream')] + kp.big([([_o], 'acecream'), ([_i], 'aceblk'), (_wi, 'acecream')]), lambda no: ac._n(no)[0], _KL, boot='aceblk')


# ---- eyes that are not the house style's
def _dot(cel, H_, e, s, ink, *a, **k):
    if H_.facing(.325 * e, 0.) < .08: return
    t = np.linspace(0, 2 * PI, 22)[:-1]; cel.fill(H_.P(np.c_[.32 * e + .066 * np.cos(t), -.01 + .078 * np.sin(t)], .008), ink)
    cel.line(H_.P(spl(np.array([(e * .24, .235), (e * .32, .285), (e * .42, .27), (e * .47, .235)]), n=5), .010), s * .105, ink, taper=(.25, .25), press=0); cel.line(H_.P(spl(np.array([(e * .245, .237), (e * .32, .283), (e * .42, .268), (e * .465, .237)]), n=5), .011), s * .068, '#dfe5ee', taper=(.25, .25), press=0)
    if s > 20: cel.fill(H_.P(np.c_[.32 * e - .020 + .020 * np.cos(t), .018 + .022 * np.sin(t)], .010), '#ffffff')


def _round(r, iris_r):
    def f(cel, H_, e, s, ink, iris, *a, look=(0, 0), **k):
        if H_.facing(.325 * e, 0.) < .08: return
        t = np.linspace(0, 2 * PI, 30)[:-1]; W_ = H_.P(np.c_[.325 * e + r * 1.08 * np.cos(t), -.015 + r * .92 * np.sin(t)], .006); cx = .315 * e + look[0] * .05; cy = -.015 + look[1] * .03; O = lambda k_, x=0, y=0: H_.P(np.c_[cx + x + k_ * np.cos(t), cy + y + k_ * np.sin(t)], .007); kit.outline(cel, W_, max(1., s * .020), ink); cel.fill(W_, '#fffdf8'); cel.clip(W_); cel.fill(O(iris_r), iris if not isinstance(iris, str) else rgb(iris)); cel.fill(O(iris_r * .52), ink); cel.fill(O(iris_r * .24, -.03, .035), '#ffffff'); cel.unclip()
        q = np.linspace(.12 * PI, .88 * PI, 12); cel.line(H_.P(np.c_[.325 * e + r * 1.14 * np.cos(q), -.015 + r * .98 * np.sin(q)], .008), max(1.3, s * .036), ink, taper=(.25, .25))
    return f


EYES = dict(dot=_dot, round=_round(.168, .100), big=_round(.128, .088))
_marks0 = fh.face_marks
def _marks(cel, H_, char, s, li, lf, ink, skin, hi, pal, expr, sd):
    kind = WHO.get(char, {}).get('eyes') if char in NUM else None; keep = fh.eye, fh.eye_sharp
    if kind in EYES and not any(expr.get(k) for k in ('shut', 'wide', 'dead')): fh.eye = fh.eye_sharp = EYES[kind]
    try: _marks0(cel, H_, char, s, li, lf, ink, skin, hi, pal, expr, sd)
    finally: fh.eye, fh.eye_sharp = keep
    if kind == 'liner' and s > 13 and not any(expr.get(k) for k in ('shut', 'wide', 'dead')):
        for e in (-1, 1):
            if H_.facing(.325 * e, 0.) > .12: cel.line(H_.P(spl(np.array([(e * .15, -.004), (e * .24, .038), (e * .36, .058), (e * .48, .040), (e * .60, .066)]), n=5), .008), max(1., s * .034), ink, taper=(.3, .4))


fh.face_marks = _marks


def player(n, **sp): return rn.Fig(n, spec=sp or None, seed=SEED[n])
ALL = {n: functools.partial(player, n) for n in NUM}; mt_.ALL.update(ALL)
REST = P(POSES['contra'], pel=(-3, 0, 0), wst=(-1, 0, 0), cst=(-6, 0, 0), nck=(-1, 0, 0), hed=(0, 0, 0), hL=(.20, .10, -.60), eL=(1, -.55, -.1), gL='fist', hR=(.13, .12, -.95), fL=(.14, .03, .043), fR=(.13, -.03, .043)); mt_.OWN.update({n: REST for n in NUM})


def _job(a): n, k, kw = a; cv2.setNumThreads(1); return rn.shot(player(n), *k, **kw)
def _pool(J, f='_job'):
    from multiprocessing import Pool
    from duel import munchen as me
    with Pool(4) as p: return p.map(getattr(me, f), J, chunksize=1)


def heads(*names):
    """four sides of each head, for checking"""
    names = names or tuple(NUM); T = (PI, PI * .80, PI * .5, 0.); A = _pool([(n, ('stand', h, 1.70, 3., 3000), dict(w=560, hh=1080)) for n in names for h in T]); rows = [np.hstack([im[130:790] for im in A[i * 4:i * 4 + 4]]) for i in range(len(names))]
    comp.save('qa/duel/munchen_heads.jpg', cv2.resize(comp.to8(np.vstack(rows), 0), None, fx=.75, fy=.75, interpolation=cv2.INTER_AREA), 92)



OUT = 'out/bastard_munchen'
def fname(n): return '%s/number%s_sheet.png' % (OUT, ac.KITS[n].zfill(2))
def _sheet(n): cv2.setNumThreads(1); rn.sheet(player(n), fname(n), 'stand', ('calm', 'angry'), ('#b03a34', '#26262e'), face=(4700, .085)); return n
def sheets(*names): os.makedirs(OUT, exist_ok=True); print('made', _pool(names or tuple(NUM), '_sheet'))


def _fig(n):
    from duel import nine as nn, snow as sn
    return player(n) if n in ALL else mt_.ALL[n]()
def _one(n): cv2.setNumThreads(1); F = _fig(n); return [rn.shot(F, 'stand', h, 1.04, 6., 2350, w=460, hh=1080, bg='#000000') for h in (PI * .95, 0.)], [_alpha(F, h) for h in (PI * .95, 0.)]
def _alpha(F, h): im = [rn.shot(F, 'stand', h, 1.04, 6., 2350, w=460, hh=1080, bg=b) for b in ('#000000', '#ffffff')]; return np.clip(1 - (im[1] - im[0]).mean(-1, keepdims=True), 0, 1)


def team():
    """the whole squad, front and back, in rising order of number"""
    sq = sorted(list(NUM) + ['ace', 'm50', 'm23'], key=lambda n: (int(ac.KITS[n]), n)); A = _pool(sq, '_one'); W_, Hh = 3840, 2160; os.makedirs(OUT, exist_ok=True)
    y = np.linspace(0, 1, Hh)[:, None, None]; G = -(-len(sq) // 2); st = (W_ - 460) / (G - 1.)
    for k, (name, bg) in enumerate((('team', rgb('#c9544a') * (1 - y) + rgb('#4a1c22') * y), ('team_backs', rgb('#b9b4c0') + 0 * y))):
        im = np.broadcast_to(bg, (Hh, W_, 3)).astype(np.float32).copy()
        for i, (cs, als) in enumerate(A): c, a = cs[k], als[k]; x, yy = int(round((i % G) * st)), 1080 * (i // G); im[yy:yy + 1080, x:x + 460] = c + im[yy:yy + 1080, x:x + 460] * (1 - a)
        comp.save(OUT + '/%s.png' % name, comp.to8(im, 0))


if __name__ == '__main__':
    from duel import munchen as me
    getattr(me, sys.argv[1])(*sys.argv[2:])
