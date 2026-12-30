"""MATCH: Legends v Next Gen, two against two and a keeper at each end, first to two goals.  24 fps, drawn on twos.
Every shot is written as an attack along +X on the goal at x = 0; flip=True turns the arena round, so Next Gen attack the other end and a camera at +Y sees them run left.
  python -m duel.match sheet SHOT[:from:to:step] ... | render [SHOT ...] | join | list"""
import os, sys, math, time, subprocess, copy, functools
from duel.arena import *
from duel.moves import MOVES, LY, READYUP, GATHER, LEAN, SCISS, OVER, BACK, HIGH, TOUCH, WIND, WHIP, FLAT, BELLY
from duel.celebrate import LOTUS, SITTING, KNEES, KFOLD, KISS, SKYPT, PROUD
from jj.fig_pose import mirror, walk, Skel
from jj.fx_core import h1, leaf
from jj.fx_fire import flame_stream, flames, flame_ring, embers, PAL as FIRE
from jj.fx_flash import bolt_tree, shards, distort_ring
from jj.fx_break import shockwave
from jj.fx_core import put
BI = '/usr/share/fonts/opentype/inter/InterDisplay-BlackItalic.otf'; GOLD, PEARL, VIO, LIME, ICE, INK_ = '#f0b429', '#fff6e2', '#5b34b5', '#c6f63f', '#bff3ff', '#1a1026'
lerp = lambda f, *k: float(np.interp(f, [q[0] for q in k], [q[1] for q in k]))


# ------------------------------------------------------------------ lettering
@functools.lru_cache(None)
def _word(txt, size, st_):
    fo = ImageFont.truetype(BI, size); x0, y0, x1, y1 = fo.getbbox(txt, stroke_width=st_); q = []
    for k in (st_, 0): m = Image.new('L', (int(x1 - x0) + 8, int(y1 - y0) + 8)); ImageDraw.Draw(m).text((4 - x0, 4 - y0), txt, 255, font=fo, stroke_width=k); q.append(np.asarray(m, f32) / 255)
    return q


def word(im, txt, x, y, size, fill=PEARL, ink=INK_, st_=None, at='c', k=1., rot=0., a=1., drop=.05, low=None):
    """a line of heavy italic lettering; low = colour of its lower half"""
    if a <= 0 or k <= 0: return im
    A, B = _word(txt, int(size), int(size * .075) if st_ is None else st_); h, w = A.shape; ax = dict(l=0., c=.5, r=1.)[at] * w; M = cv2.getRotationMatrix2D((ax, h / 2.), rot, k); M[:, 2] += (x - ax, y - h / 2.); d = M.copy(); d[:, 2] += size * drop * k
    wa, wb, wd = [cv2.warpAffine(q, m, (W, H), flags=cv2.INTER_LINEAR)[..., None] * a for q, m in ((A, M), (B, M), (A, d))]; c = rgb(fill)
    if low: yy = np.arange(H, dtype=f32)[:, None, None]; t = np.clip((yy - (y + size * .04 * k)) / 2 + .5, 0, 1); c = rgb(fill) * (1 - t) + rgb(low) * t
    im = im * (1 - np.maximum(wa, wd)) + rgb(ink) * np.maximum(wa, wd); return (im * (1 - wb) + c * wb).astype(f32)


def slam(t, k0=2.2, n=6.):
    """scale and opacity of lettering that hits the picture at t = 0"""
    return (0., 0.) if t < 0 else (1 + (k0 - 1) * (1 - out(t / n, 3)) + .03 * math.exp(-t * .2) * math.sin(t * 1.4), min(1., .35 + t / 3.))


GL2 = dict(GL, G=(.68, [[(.66, .82), (.52, 1), (.16, 1), (0, .84), (0, .16), (.16, 0), (.50, 0), (.66, .16), (.66, .48), (.38, .48)]]), O=(.66, [[(.33, 1), (.16, 1), (0, .84), (0, .16), (.16, 0), (.50, 0), (.66, .16), (.66, .84), (.50, 1), (.33, 1)]]), A=(.72, [[(0, 0), (.24, 1), (.48, 1), (.72, 0)], [(.14, .32), (.58, .32)]]), L=(.52, [[(0, 1), (0, 0), (.52, 0)]]), V=(.74, [[(0, 1), (.37, 0), (.74, 1)]]))
SUN = (('#ffd05a', '#f2b23e'), ('#ffdf7e', '#f7c052'), ('#f0584a', '#cf2b32'), '#4a1428'); NEXT = (('#d4ff5a', '#a4d42e'), ('#e6ff94', '#b9ee3a'), ('#ffffff', '#cfc3f0'), '#1d1048')


def paper(txt, t, h=300, w=62, base=330, cx=W / 2, hx=250, cols=SUN, gap=.36, step=1.4):
    """big words out of folded paper strips, letters landing one after another"""
    x = 0; pos = []
    for ch in txt: pos.append(x); x += GL2[ch][0] + gap
    x -= gap; c = Cel(W, H)
    for ph in (0, 1):
        for i, ch in enumerate(txt):
            if t < i * step: continue
            k = 1 + .5 * (1 - out((t - i * step) / 5., 3)); wob = 4 * math.sin(t * 1.3 + i * 2) if t > 12 else 0
            for l in GL2[ch][1]:
                p = np.array(l, float); p = np.c_[cx + (p[:, 0] + pos[i] - x / 2) * hx, base - (p[:, 1] - .5) * h * k + wob]
                for m in range(len(p) - 1):
                    a, b = p[m], p[m + 1]; d = unit(b - a); o = np.array([-d[1], d[0]]); hw = w / 2 + (9 if ph == 0 else 0); a, b = a - d * hw * .62, b + d * hw * .62; q = cols[2] if ch == '!' else cols[m % 2]; c.fill(np.array([a + o * hw, b + o * hw, b - o * hw, a - o * hw]), cols[3] if ph == 0 else q[0])
                    if ph: c.fill(np.array([a, b, b - o * hw, a - o * hw]), q[1])
    return c.layer()


def bug(im, a, b, t=99, up=None, y=34):
    """the score, top left; t = frames since the last goal, up = the side that scored (0 or 1)"""
    c = Cel(W, H); sl = 14; P4 = lambda x0, x1, y0, y1: np.array([(x0 + sl, y0), (x1 + sl, y0), (x1 - sl, y1), (x0 - sl, y1)]); x = 66; y1 = y + 58
    c.fill(P4(x - 9, x + 599, y - 9, y1 + 9), INK_, .92); c.fill(P4(x, x + 210, y, y1), PEARL); c.fill(P4(x, x + 14, y, y1), GOLD); c.fill(P4(x + 210, x + 380, y, y1), INK_); c.fill(P4(x + 380, x + 590, y, y1), VIO); c.fill(P4(x + 576, x + 590, y, y1), LIME); im = comp.over(im, c.layer()); m = y + 29
    im = word(im, 'LEGENDS', x + 112, m, 35, INK_, PEARL, 0, drop=0); im = word(im, 'NEXT GEN', x + 478, m, 34, PEARL, VIO, 0, drop=0); j = [1 + .9 * math.exp(-t * .22) * abs(math.cos(t * .45)) if up == q else 1. for q in (0, 1)]
    im = word(im, str(a), x + 254, m, 50, GOLD, INK_, 0, k=j[0], drop=0); im = word(im, '–', x + 295, m, 40, PEARL, INK_, 0, drop=0); return word(im, str(b), x + 336, m, 50, LIME, INK_, 0, k=j[1], drop=0)


def lower(im, name, sub, t, side=0):
    """name strip, bottom left"""
    if t < 0: return im
    k = out(t / 7., 3); x = -900 + 966 * k; c = Cel(W, H); y = 912; P4 = lambda a, b, y0, y1, s=16: np.array([(a + s, y0), (b + s, y0), (b - s, y1), (a - s, y1)]); A, B, T_ = (PEARL, GOLD, INK_) if side == 0 else (VIO, LIME, PEARL); w = 60 + _word(name, 72, 0)[0].shape[1]; w2 = 60 + _word(sub, 34, 0)[0].shape[1]
    c.fill(P4(x - 10, x + w + 10, y - 10, y + 98), INK_); c.fill(P4(x, x + w, y, y + 88), A); c.fill(P4(x, x + 16, y, y + 88), B); c.fill(P4(x + 4, x + w2, y + 88, y + 138, 9), INK_); im = comp.over(im, c.layer())
    im = word(im, name, x + 40, y + 45, 72, T_, A, 0, at='l', drop=0); return word(im, sub, x + 28, y + 113, 34, B, INK_, 0, at='l', drop=0)


# ------------------------------------------------------------------ four powers
def zap(c, p0, p1, w, seed, branch=.55, edge='#4a22b0', mid='#cdf53c', core='#ffffff'):
    """lightning: violet edge, lime body, white heart"""
    po, ln = bolt_tree(p0, p1, w, seed, branch=branch)
    for _k, q in po: c.fill(q, edge)
    for q, _k in po: c.fill(q, mid)
    for q in ln[:1 + len(ln) // 2]: c.line(q, max(1.4, w * .42), core, taper=(.1, .7), seed=seed)


def ribbon(cam, P_, w=.12, ph=0., tw=.55, cols=('#fff3b8', '#f7c23c', '#b8741e', '#5a3410')):
    """a twisting golden ribbon through points in space, the first one leading"""
    P_ = np.asarray(P_, float); c = Cel(W, H); n = len(P_)
    if n < 4: return c.layer()
    T = np.gradient(P_, axis=0); T /= np.linalg.norm(T, axis=1)[:, None] + 1e-9; S = np.cross(T, V(0, 0, 1)); S /= np.linalg.norm(S, axis=1)[:, None] + 1e-9; U = np.cross(S, T); a = ph + np.arange(n) * tw; v = np.linspace(0, 1, n); k = (w * np.minimum(1, v * 7 + .25) * (1 - v) ** .55)[:, None]; N_ = S * np.cos(a)[:, None] + U * np.sin(a)[:, None]
    (qa, za), (qb, zb) = cam.project(P_ + N_ * k), cam.project(P_ - N_ * k); ok = (za > .4) & (zb > .4) & (np.abs(qa).max(1) < 5000) & (np.abs(qb).max(1) < 5000); lw = np.clip(cam.f / np.maximum(za, .4) * .010, 1.2, 5)
    for ph_ in (0, 1):
        for i in range(n - 2, -1, -1):
            if not (ok[i] and ok[i + 1]): continue
            q = np.array([qa[i], qa[i + 1], qb[i + 1], qb[i]]); e1, e2 = q[1] - q[0], q[3] - q[0]; s_ = e1[0] * e2[1] - e1[1] * e2[0]
            if ph_ == 0: c.line(np.array([qa[i], qa[i + 1]]), lw[i] * 2, cols[3], taper=(0, 0)); c.line(np.array([qb[i], qb[i + 1]]), lw[i] * 2, cols[3], taper=(0, 0))
            else: c.fill(q, cols[1] if s_ > 0 else cols[2]); s_ > 0 and c.fill(np.array([qa[i], qa[i + 1], qa[i + 1] * .62 + qb[i + 1] * .38, qa[i] * .62 + qb[i] * .38]), cols[0])
    return c.layer()


def stars(c, P_, r, f, col='#fff7cf', seed=0):
    """four-pointed glints"""
    for i, p in enumerate(P_):
        k = r * (.4 + .8 * h1(seed, i, 1)) * abs(math.sin(f * .5 + i * 1.9)); a = np.arange(8) * PI / 4; q = np.where(np.arange(8) % 2 == 0, k, k * .18); c.fill(np.c_[p[0] + q * np.sin(a), p[1] - q * np.cos(a) * 1.3], col)


def crystals(s, x, y, R_, g, n=12, seed=0, h=.62, front=True, low=.5):
    """ice breaking out of the ground in a ring; g 0..1"""
    if g <= 0: return
    L = (Cel(W, H), Cel(W, H)); rt = np.asarray(s.cam.R[0]); fw = np.asarray(s.cam.R[2]); it = []
    for i in range(n):
        a = (i + .7 * h1(seed, i, 1)) / n * 2 * PI; r = R_ * (.55 + .75 * h1(seed, i, 2)); u = out(max(0., min(1., g * 1.6 - .6 * h1(seed, i, 3))), 3); hh = h * (.35 + .9 * h1(seed, i, 4)) * u * (1. if (math.cos(a) * fw[0] + math.sin(a) * fw[1]) > .1 else low); b = V(x + math.cos(a) * r, y + math.sin(a) * r, 0)
        if hh > .02: it.append((float((b - [x, y, 0]) @ fw), b, hh, a, i))
    for d, b, hh, a, i in sorted(it, key=lambda q: -q[0]):
        w = hh * (.17 + .10 * h1(seed, i, 5)); tip = b + V(math.cos(a) * .42 * hh, math.sin(a) * .42 * hh, hh); q, z = s.cam.project(np.array([b - rt * w, b + rt * w, tip, b + rt * w * .25, (b + tip) / 2 - rt * w * .9, (b + tip) / 2 + rt * w * 1.0]))
        if z.min() < .4: continue
        c = L[0] if d > 0 else L[1]; o = np.array([q[0], q[4], q[2], q[5], q[1]]); c.fill(o, '#7fd2f2'); c.fill(np.array([q[0], q[4], q[2], q[3]]), '#f3feff'); kit.outline(c, o, float(np.clip(s.cam.f / z.min() * .010, 1.2, 4)), '#17456e', closed=True, press=.1)
    s.items.append((float(s.cam.cam(V(x, y, .5))[2]) + .3, L[0].layer())); front and s.items.append((float(s.cam.cam(V(x, y, .5))[2]) - .3, L[1].layer()))


def cold(im, mode=0):
    """impact drawing in ink, ice and paper"""
    q = gold(im, mode); a = rgb('#ffb52e'); m = np.clip(1 - np.abs(q - a).sum(-1, keepdims=True) * 2.5, 0, 1); return (q * (1 - m) + rgb('#58c6f2') * m).astype(f32)


def trail(cam, P_, w, cols, a=.8):
    """tapering streak behind a ball: list of points, newest first; cols from the outside in"""
    q, z = cam.project(np.asarray(P_, float)); ok = z > .5; q = q[ok]
    if len(q) < 3 or np.abs(q).max() > 7000 or np.hypot(*(q[0] - q[-1])) < 12: return np.zeros((H, W, 4), f32)
    c = Cel(W, H)
    for i, col in enumerate(cols): c.line(q, w * cam.f / z[ok][0] * (1 - i / (len(cols) + .4)), col, taper=(.04, .95), seed=i)
    return c.layer() * a


def px(cam, p): return cam.project(np.asarray(p, float)[None])[0][0]


def move(name, at, who_=None, left=None, **k):
    """one of the scoring moves, played from another spot (and with the other foot if asked)"""
    m = copy.copy(MOVES[name]); m.__dict__.update(at0=np.array(at, float), **k)
    if left is not None and left != m.left: m.keys = [(d, mirror(p) if p else p, e) for d, p, e in m.keys]; m.left = left; m.side = 'L' if left else 'R'
    return m


def play(s, m, n, df, mood='firm', smear=False, **k):
    """put a player into a move, df frames from the touch"""
    F = who(n); pose, x, y, z, h = m.at(df); sm = None
    if smear and m.side and -3 <= df <= 3: G_ = who(n); G_.anim(lambda q: dict(zip(('pose', 'x', 'y', 'z', 'heading'), m.at(q)))); sm = G_.smear(s.cam, max(-5, df - 3), df, 'leg' + m.side)
    return s.fighter(F, pose, x, y, z, h, mood, smear=sm, **k)


# ------------------------------------------------------------------ poses of this film
B1 = P(lead='root'); HIP = dict(hL=(.34, .10, -.47), hR=(.34, .10, -.47), eL=(1, -.55, 0), eR=(1, -.55, 0), gL='fist', gR='fist')
FACE = P(POSES['contra'], pel=(9, 0, 0), wst=(5, 0, 0), cst=(7, 0, 0), nck=(4, 0, 0), hed=(-10, 0, 0), fL=(.10, .06, .043), fR=(.10, -.10, .043), **HIP)
GUARD = P(READY, root=(0, 0, -.075), pel=(16, 0, 0), hL=(.60, .22, -.40), hR=(.60, .22, -.40), gL='open', gR='open', fL=(.15, .10, .043), fR=(.17, -.10, .043))
SPIN = P(B1, root=(0, 0, .0), pel=(-4, 6, 0), cst=(-6, 0, 0), hed=(-6, 0, 0), hL=(.80, .10, .22), hR=(.86, -.06, .05), eL=(1, -.3, -.3), eR=(1, -.3, -.3), gL='splay', gR='splay', fL=(.05, .0, .050), fR=(.20, .10, .20), kR=(.7, 1, .2), tR=(20, -20, 0), tL=(0, -8, 0))
CATCH = P(READY, root=(0, -.02, -.07), pel=(12, 0, 0), wst=(6, 0, 0), cst=(8, 0, 0), nck=(-6, 0, 0), hed=(-10, 0, 0), hL=(-.07, .80, -.02), hR=(-.07, .80, -.02), eL=(1, -.1, -.8), eR=(1, -.1, -.8), gL='open', gR='open', wL=(0, -40, 0), wR=(0, -40, 0), fL=(.16, .10, .043), fR=(.16, -.06, .043))
SKID = P(CATCH, root=(0, -.10, -.13), pel=(-2, 0, 0), wst=(8, 0, 0), cst=(14, 0, 0), nck=(-2, 0, 0), hed=(-6, 0, 0), hL=(-.07, .84, -.06), hR=(-.07, .84, -.06), fL=(.13, .22, .052), fR=(.13, .14, .052), tL=(10, 26, 0), tR=(10, 26, 0))
SAT = P(SITTING, root=(0, -.02, -.44), pel=(-20, 0, 0), wst=(14, 0, 0), cst=(16, 0, 0), nck=(8, 0, 0), hed=(2, 0, 0), hL=(-.02, .62, -.38), hR=(-.02, .62, -.38), gL='open', gR='open', eL=(1, -.2, -.6), eR=(1, -.2, -.6), fL=(.14, .46, .060), fR=(.12, .40, .060), kL=(.5, .4, 1), kR=(.5, .4, 1), tL=(16, 30, 0), tR=(16, 34, 0), lead='root')
HOP = P(B1, cst=(-10, 0, 0), hed=(-8, 0, 0), hL=(.36, .10, .84), hR=(.36, .10, .84), gL='splay', gR='splay', fL=(.12, -.10, .14), fR=(.12, .02, .12), kL=(.3, 1, 0), kR=(.3, 1, 0), tL=(8, -40, 0), tR=(8, -40, 0))


# ------------------------------------------------------------------ 1  the arena
LINE = (('vet', -PL + 1.0, 0, E_), ('ronaldo', CX - 4.5, 3.2, E_), ('messi', CX - 1., 0, E_), ('mbappe', CX + 1., 0, W_), ('haaland', CX + 4.5, -3.2, W_), ('kid', -1., 0, W_))
def s_open(f):
    k = ease(f / 48.); cam = Camera3D((CX - 13 * (1 - k), -44 + 20 * k, 25 - 18.6 * k), (CX, -4 + 4.8 * k, .3 + 3.0 * k), 1130 - 120 * k); s = Arena(cam, f, 1., 1.6); s.goal(0); s.goal(1)
    for n, x, y, h in LINE: s.player(n, idle(READY if n in ('vet', 'kid') else 'contra', f + x), x, y, 0, h)
    s.ball((CX, 0, .125), .4); im = shot_move(s.render(), f, 1.5, 1.02, seed=1); t = f - 10
    for i, (tx, x, y, c, lo, at) in enumerate((('LEGENDS', 880, 236, '#fff3c4', GOLD, 'r'), ('NEXT GEN', 1040, 236, '#efffb8', '#9ed62c', 'l'))): q, a = slam(t - 7 * i, 1.7); im = word(im, tx, x, y, 150, c, INK_ if i == 0 else '#1d1048', k=q, a=a, at=at, rot=2, low=lo)
    q, a = slam(t - 7, 1.7); im = word(im, 'v', 957, 250, 104, PEARL, k=q, a=a, rot=2); q, a = slam(t - 14, 1.6); im = word(im, 'TWO AGAINST TWO  +  KEEPERS', W / 2, 372, 62, PEARL, k=q, a=a, rot=2); q, a = slam(t - 20, 1.6); return word(im, 'FIRST TO TWO GOALS WINS', W / 2, 446, 46, '#ffdf7e', k=q, a=a, rot=2)


# ------------------------------------------------------------------ 2  who plays whom
CARD = ((('ronaldo', 'RONALDO', 'FIRE IN THE AIR'), ('haaland', 'HAALAND', 'ICE CANNON')), (('messi', 'MESSI', 'GOLDEN TOUCH'), ('mbappe', 'MBAPPÉ', 'LIGHTNING LEGS')), (('vet', 'THE OLD WALL', 'KEEPER, LEGENDS'), ('kid', 'THE SPRING', 'KEEPER, NEXT GEN'))); CUT = 28
SPLIT = (np.array([(0, 0), (1062, 0), (858, H), (0, H)], float), np.array([(1062, 0), (W, 0), (W, H), (858, H)], float))
def backing(sd, n, f):
    """one half of the card: team colour, moving stripes and the player's power"""
    c = Cel(W, H); c.fill(SPLIT[sd], GOLD if sd == 0 else '#4c2aa6'); c.clip(SPLIT[sd]); sg = 1 if sd == 0 else -1
    for i in range(-3, 16): x = i * 170 + (f * 9 * sg) % 170; c.fill(np.array([(x, 0), (x + 74, 0), (x - 130, H), (x - 204, H)], float), '#f8cb58' if sd == 0 else '#5f3bc2')
    if n == 'ronaldo': flames(c, np.array([(-60, H + 40), (300, H + 10), (640, H + 10), (980, H + 40)]), 760, f / 24., 3, hot=True, lw=2.2)
    if n == 'messi':
        for j in range(3): u = np.linspace(0, 1, 60); a = u * 7 + f * .10 + j * 2.1; x = 470 + (330 - 60 * j) * np.sin(a); y = H + 40 - u * (H + 120); w = 26 * np.sin(u * PI) ** .5 + 6; g = np.cos(a); c.fill(np.r_[np.c_[x, y - w], np.c_[x, y + w][::-1]], '#b8741e'); [c.fill(np.array([(x[i], y[i] - w[i]), (x[i + 1], y[i + 1] - w[i + 1]), (x[i + 1], y[i + 1] + w[i + 1]), (x[i], y[i] + w[i])]), '#fff3b8' if g[i] > .25 else '#ffd968') for i in range(59) if g[i] > -.35]
    if n == 'haaland':
        for j in range(11): x = 930 + j * 102 + 30 * h1(5, j); hh = (420 + 420 * h1(6, j)) * out(max(0, f - j % 4) / 9., 3); w = 48 + 40 * h1(7, j); l = (h1(8, j) - .5) * 200; t = np.array([x + l, H + 20 - hh]); b0, b1, m0, m1 = np.array([x - w, H + 20.]), np.array([x + w, H + 20.]), np.array([x - w * 1.15 + l * .6, H + 20 - hh * .62]), np.array([x + w * 1.1 + l * .6, H + 20 - hh * .55]); q = np.array([b0, m0, t, m1, b1]); c.fill(q, '#6cc6ee'); c.fill(np.array([b0, m0, t, np.array([x + w * .2, H + 20.])]), '#e4fbff'); kit.outline(c, q, 5, '#17456e', closed=True, press=.1)
    if n == 'mbappe':
        for j in range(5): x = 1010 + j * 215; zap(c, (x + 90 * math.sin(f // 4 * 2.3 + j), -30), (x - 120 + 60 * math.sin(f // 4 * 1.7 + j), H + 30), 15 + 9 * (j % 2), 11 + f // 4 * 7 + j)
    if n == 'vet':
        for r in range(12):
            for q in range(-1, 8):
                g = out((f - (11 - r) * .7) / 5., 3)
                if g > 0: x, y = q * 170 + (r % 2) * 85, r * 92 + (1 - g) * 300; c.fill(np.array([(x, y), (x + 162, y), (x + 162, y + 84), (x, y + 84)], float), '#ffe08a' if h1(r, q) > .6 else '#e39f2a' if h1(r, q) > .3 else '#f7c23c'); c.fill(np.array([(x, y + 70), (x + 162, y + 70), (x + 162, y + 84), (x, y + 84)], float), '#a86a22')
    if n == 'kid':
        for j, x in enumerate((1180, 1440, 1700)): u = np.linspace(0, 1, 140); hh = 860 * (.72 + .28 * abs(math.sin(f * .28 + j))); q = np.c_[x + 92 * np.cos(u * 2 * PI * 7), H + 20 - u * hh + 26 * np.sin(u * 2 * PI * 7)]; c.line(q, 24, '#1d1048', taper=(0, 0)); c.line(q, 14, '#7dffe0' if j % 2 else LIME, taper=(0, 0))
    c.unclip(); return c.layer()


def cutout(n, pose, x, dist, cx, cz, h, mood, foc=1750, **ex):
    F = who(n); cam = Camera3D((x, -dist, cz), (x, 0, cz - .02), foc, cx=cx); F.pose(pose).place(x, 0, 0, h); return F.draw(cam, 0, light=(-.5, .7, .45), rim=dict(dir=(.5, .5, -.55), col='#fff0c0', thr=.55, amt=.9), pal=dict(mul='#fff6ea', shmul='#cdb0cc'), expr=dict(mood=mood, **ex))


CPOSE = dict(ronaldo=P(POSES['contra'], cst=(-6, 0, 0), fL=(.16, .03, .043), fR=(.16, -.03, .043), **HIP), haaland=pl.OWN['haaland'], messi=P(POSES['contra'], cst=(-4, 0, 0), hR=(-.05, .62, -.20), eR=(1, -.3, -.5), gR='open', hL=(.30, -.05, -.60), eL=(1, -.6, 0), gL='fist'), mbappe=pl.OWN['mbappe'], vet=P(READY, root=(0, 0, 0), pel=(4, 0, 0), wst=(2, 0, 0), cst=(-2, 0, 0), nck=(0, 0, 0), hed=(-2, 0, 0), hL=(.46, .52, .10), hR=(.46, .52, .10), eL=(1, -.2, -.8), eR=(1, -.2, -.8)), kid=P(HOP, hL=(.50, .20, .62), hR=(.50, .20, .62)))
MOOD = dict(ronaldo='smile', haaland='shout', messi='grin', mbappe='smile', vet='firm', kid='grin')
def s_versus(f):
    i, t = min(3, f // CUT), f - min(3, f // CUT) * CUT; im = np.zeros((H, W, 3), f32); M_ = []
    for sd in (0, 1): c = Cel(W, H); c.fill(SPLIT[sd], '#ffffff'); M_.append(c.layer()[..., 3:])
    for sd in (0, 1):
        sg = -1 if sd == 0 else 1; dx = sg * (900 * (1 - out((t + 1) / 6., 3)) - 1.6 * t); n = CARD[i][sd][0] if i < 3 else None; im = comp.over(im, backing(sd, n if i < 3 else ('ronaldo', 'mbappe')[sd], f if i > 2 else t) * M_[sd]); cx = (500, 1420)[sd] + dx; h = PI - sg * .42
        if i < 3: L = cutout(n, idle(CPOSE[n], f * 2), 0, 3.35, cx, 1.24 if n != 'messi' else 1.14, h, MOOD[n]); im = comp.over(im, L * M_[sd])
        else:
            for n, ox, d in ((CARD[2][sd][0], (175, 1745)[sd], 5.0), (CARD[1][sd][0], (655, 1285)[sd], 4.9), (CARD[0][sd][0], (420, 1520)[sd], 4.15)): im = comp.over(im, cutout(n, idle(CPOSE[n], f * 2), 0, d, ox + dx * .6, 1.18, h, MOOD[n]) * M_[sd])
    c = Cel(W, H); w = 13 + 26 * math.exp(-t * .4); e = np.array([(1062, 0), (858, H)], float); c.fill(np.array([e[0] + [-w - 9, 0], e[0] + [w + 9, 0], e[1] + [w + 9, 0], e[1] + [-w - 9, 0]]), INK_); c.fill(np.array([e[0] + [-w, 0], e[0] + [w, 0], e[1] + [w, 0], e[1] + [-w, 0]]), '#fffdf4'); im = comp.over(im, c.layer())
    if i < 3:
        for sd in (0, 1): n, a, b = CARD[i][sd]; at = 'lr'[sd]; x = (74, W - 74)[sd]; q, o = slam(t - 3, 1.3); big = 150 if len(a) < 9 else 112; im = word(im, a, x, 872, big, '#fffaf0' if sd == 0 else '#f1ffc4', k=q, a=o, at=at, low='#ffe08a' if sd == 0 else LIME); q, o = slam(t - 7, 1.4); im = word(im, b, x, 984, 54, INK_ if sd == 0 else PEARL, GOLD if sd == 0 else '#1d1048', k=q, a=o, at=at, drop=0)
    else:
        im = burst(im, W / 2, H / 2, 330, 70, '#fffbe8', f // 2, 12, .8); im = comp.over(im, paper('VS', t - 1, 300, 72, H / 2 + 330, W / 2, 270, SUN, .34, 2.5))
        if 3 <= t < 5: im = im * .35 + rgb('#fff7e0') * .65
    return shot_move(im, f, 16 * math.exp(-t * .5) if t < 10 else 1.2, 1.03, seed=2 + i)


# ------------------------------------------------------------------ 3  nose to nose, and the whistle
def s_stare(f):
    k = ease(f / 34.); cam = Camera3D((CX + .22 - .44 * k, -3.5 + .45 * k, .46), (CX, 0, .90 + .36 * k), 1640 + 420 * k, roll=.05 - .02 * k); s = Arena(cam, f, .35, 4.); b = .006 * math.sin(f * .9); s.player('messi', idle(FACE, f * 2), CX - .53 + b, 0, 0, E_, 'firm' if f < 18 else 'grin'); s.player('mbappe', idle(P(FACE, hed=(-2, 0, 0)), f * 2 + 9), CX + .53 - b, 0, 0, W_, 'firm' if f < 22 else 'grin'); s.ball((CX, -.42, .125), .4)
    im = s.render(); a, b_ = px(cam, (CX - .235, 0, 1.485)), px(cam, (CX + .225, 0, 1.545)); m = (a + b_) / 2
    if f >= 4:
        c = Cel(W, H); g = f // 2; zap(c, a, m + [0, 6 * math.sin(g)], 7, 31 + g, .7, '#8a4a10', '#ffd35a'); zap(c, b_, m + [0, 6 * math.sin(g)], 7, 57 + g, .7); stars(c, [m, m + [14, -26], m + [-20, 18]], 40, f); im = comp.over(comp.glow(im, m[0], m[1], 240, '#fff0b0', .5), c.layer())
    return shot_move(im, f, 2., 1.03, seed=5)


ZIG = np.array([(CX + 1., 0), (CX - 1.6, -2.4), (CX - 4.4, 5.4), (CX - 8.2, -1.6), (CX - 12.5, 3.0), (-PL + 7.4, 6.2)])
def zig(u): L = np.r_[0, np.cumsum(np.hypot(*np.diff(ZIG, axis=0).T))]; q = min(max(u, 0), 1) * L[-1]; return np.array([np.interp(q, L, ZIG[:, 0]), np.interp(q, L, ZIG[:, 1])])
def s_kick(f):
    cam = Camera3D((CX - .05 * f, -25.5, 6.7), (CX - .05 * f, .8, 2.1), 1010); s = Arena(cam, f + 60, .5, 1.8); s.goal(0); s.goal(1); go = (f - 6) / 9.; p = zig(go)
    for n, x, y, h in LINE:
        if n == 'mbappe' and f >= 6: h = math.atan2(*(-(zig(go + .02) - zig(go - .02)))) if 0 < go < 1 else W_; s.player(n, sprint(f * .13), p[0], p[1], 0, h if go < 1 else W_, 'grin'); s.ball((p[0] - .5, p[1], .125), f); continue
        late = f >= 14; s.player(n, idle(READY if n in ('vet', 'kid') else GUARD if n in ('ronaldo', 'messi') else 'contra', f), x, y, 0, h + (PI * ease((f - 14) / 5.) if n in ('messi',) and late else 0), 'firm', **(dict(wide=1) if late else {}))
    if f < 6: s.ball((CX, 0, .125), .4)
    im = s.render()
    if f >= 6:
        u = np.linspace(max(0, go - .9 * 0), min(go, 1), 2); c = Cel(W, H); e = max(0., 1 - max(0, f - 15) / 11.); n = int(6 * min(go, 1) * 5)
        P_ = [px(cam, (*q, .55)) for q in ZIG]; k = min(go, 1) * 5
        for i in range(5):
            if k > i and e > .12: zap(c, P_[i], P_[i] + (P_[i + 1] - P_[i]) * min(1, k - i), 20 * e + 3, 71 + i + 5 * (f // 2), .45)
        im = comp.over(im, c.layer() * min(1, e * 1.5))
        for q in P_[1:1 + int(k)]: im = comp.glow(im, q[0], q[1], 230, '#e8ff9a', .6 * e)
    q, a = slam(f - 1, 1.7, 5); a *= 1 - ease((f - 18) / 6.); im = word(im, 'FWEEEEET!', W / 2, 250, 120, '#ffffff', k=q, a=a, rot=5, low='#ffe08a'); return shot_move(im, f, 2 if f < 6 else 7 * math.exp(-(f - 6) * .15), 1.03, seed=6)


# ------------------------------------------------------------------ 4  Mbappé: too quick to see
def s_dash(f):
    """Ronaldo waits for him; lightning goes by three times and leaves him spinning"""
    x0 = -24.; kz = ease((f - 22) / 8.); cam = Camera3D((x0, 5.0 - .9 * kz, .95 + .25 * kz), (x0, 0, 1.0 + .34 * kz), 1540 + 420 * kz); s = Arena(cam, f + 90, .4, 3.6, flip=True); t = f - 7; sp_ = 2 * PI * 2.75 * out(max(0, t) / 26., 2.2); pose = idle(GUARD, f * 2) if t < 0 else seq(t, [(0, GUARD, 'out'), (4, SPIN, 'hold'), (20, SPIN, 'io'), (27, P(FACE, hL=(.5, .1, -.7), hR=(.5, .1, -.7), gL='open', gR='open', pel=(2, 9 * math.sin(f * .6), 0)), 'hold')]); s.player('ronaldo', pose, x0, 0, 0, W_ + sp_, 'firm' if t < 0 else 'shout', **(dict(wide=1) if t >= 2 else {}))
    im = None; c = Cel(W, H)
    for i, (t0, y, d) in enumerate(((0, 1.15, 1), (6, -1.3, -1), (12, 1.05, 1))):                 # d = +1: towards the goal, right to left on this screen
        u = t - t0
        if -1 <= u < 9:
            X = x0 - d * 4.4 + d * 8.8 * (u + 1) / 4.
            if u < 3: s.player('mbappe', sprint(.2 + .37 * i + u * .1), X, y, 0, E_ if d > 0 else W_, 'grin'); [None for _ in (0,)]
            for j in range(1, 4):
                if u < 5 and abs(X - d * j * .95 - x0) < 4.2 and u < 4: s.player('mbappe', sprint(.2 + .37 * i + u * .1 - j * .06), X - d * j * .95, y, 0, E_ if d > 0 else W_); s.ghost((LIME, '#9a76f2', VIO)[j - 1], .62 - .14 * j)
            a, b = px(cam, (x0 - d * 4.6, y, .9 + .3 * math.sin(i * 2))), px(cam, (min(X, x0 + 4.8) if d > 0 else max(X, x0 - 4.8), y, .9)); e = max(0, 1 - max(0, u - 3) / 4.); L = Cel(W, H); e > .1 and zap(L, a, b, 19 * e + 3, 90 + i * 9 + f // 2, .6); s.layer(L.layer() * min(1, e * 1.6), x0, y, .3); dust(s, x0, y, u / 24., 22, i, 2.6 * d, 1.)
    im = s.render()
    if t >= 20:                                                                                    # seeing footballs
        q = px(cam, (x0, 0, 2.06)); c = Cel(W, H); b = np.linspace(0, 2 * PI, 28)[:-1]
        for a in sorted((f * .30 + j * PI / 2 for j in range(4)), key=math.sin):
            p = q + [170 * math.cos(a), 40 * math.sin(a)]; r = 34 + 9 * math.sin(a); C1 = lambda o, k: np.c_[p[0] + o[0] + k * np.cos(b), p[1] + o[1] + k * np.sin(b)]; c.fill(C1((0, 0), r + 5), INK_); c.fill(C1((0, 0), r), '#fffdf6'); c.clip(C1((0, 0), r)); w = a * 1.6
            for g in range(6): o = (0, 0) if g == 0 else (.86 * r * math.cos(w + g * 1.2566), .86 * r * math.sin(w + g * 1.2566)); v = np.arange(5) * 1.2566 + w + (g > 0) * PI; c.fill(np.c_[p[0] + o[0] + r * .36 * np.cos(v), p[1] + o[1] + r * .36 * np.sin(v)], '#c93a3a')
            c.unclip()
        im = comp.over(im, c.layer())
    return shot_move(im, f, 8 * math.exp(-(t % 6) * .3) if 0 <= t < 18 else 1.5, 1.04, seed=7)


CROSS = move('corner_kick', (-6.5, 8.2), h=E_ - .5, left=False, run=.44, inn=('roll', .30, 0))
def s_cross(f):
    """flat out down the wing, then the cross"""
    df = f - 22; m = CROSS; pose, x, y, z, h = m.at(df); x_ = x if df < 0 else m.at0[0] + .5 * (1 - math.exp(-df / 8.)); cam = Camera3D((x_ + 1.9, y + 4.3, .62), (x_ + .75, y, 1.02), 1500); s = Arena(cam, f + 130, .5, 3.4, flip=True); s.goal(0); c = m.touch(who('mbappe').body); play(s, m, 'mbappe', df, 'grin' if df < -4 else 'shout', smear=True)
    if df <= 0: g_ = lerp(df, (-30, -9.95), (-8, -.27), (-5, .10), (0, 0)) + (.22 * math.sin(df * .9) if df < -8 else 0); b = c + V(-math.sin(h) * g_, math.cos(h) * g_, .05 * abs(math.sin(df * .8)) if df < -6 else 0)
    else: b = c + V(.10 * df, -.62 * df, .30 * df - .006 * df * df)
    s.ball(b, f * .5, front=.4); dust(s, c[0], c[1], df / 24., 22, 3, 1.5, 1.); im0 = s.im; L = Cel(W, H); hx, hy = -math.sin(h), math.cos(h)
    for j in range(4 if df < 2 else 2): p = V(x, y, .35 + .38 * j); zap(L, px(cam, p - V(hx, hy, 0) * .25), px(cam, p - V(hx, hy, 0) * (3.4 + .8 * math.sin(f + j)) + V(0, 0, .3 * math.sin(f * 1.3 + j * 2))), 11 * (1 if df < 0 else max(0, 1 - df / 6.)) + 1, 120 + j + 5 * (f // 2), .7)
    s.layer(L.layer(), x, y, -.35); im = s.render(); im = speed(im, f, .40, 26, (0, 0, W, int(cam.cy + 90)))
    if df > 0: im = comp.over(im, trail(cam, [c + V(.10 * q, -.62 * q, .30 * q - .006 * q * q) for q in np.linspace(df, max(0, df - 7), 9)], .22, (VIO, LIME, '#ffffff')))
    if 0 <= df < 6: q = px(cam, c); im = burst(comp.glow(im, q[0], q[1], 300, '#e8ff9a', .6 * math.exp(-df * .3)), q[0], q[1], 190, 56, '#fbffe0', f, 9, .8 * math.exp(-df * .2))
    return shot_move(im, f, 11 * math.exp(-df * .3) if df >= 0 else 3, 1.04, seed=8)


# ------------------------------------------------------------------ 5  Haaland's volley, and a keeper who does catch it
VOL = move('air_shot', (-10., 0.), goal=(.2, 1.15), T=9)
def s_volley(f):
    hit = 24; df = lerp(f, (0, -11), (14, -5.5), (20, -3.2), (hit, 0), (hit + 2, 0), (hit + 14, 10)); m = VOL; c = m.touch(who('haaland').body); k = ease(f / hit); cam = Camera3D((-10 + 1.9 - .3 * k, 4.9 - .7 * k, .55), (-10 + .1, 0, 1.12), 1500 + 150 * k, roll=-.05 * k); s = Arena(cam, f + 150, .4, 3.8, flip=True); crystals(s, -10.05, 0, 1.0, ease((f - 6) / 16.), 15, 4, .85); play(s, m, 'haaland', df, 'firm' if f < 18 else 'shout', smear=True)
    d = min(df, 0); b = c + V(.10 * -d * .6, .34 * -d, .55 * (-d / 14.) * (1.7 + d / 14.) + .02 * d * d * 0) if df <= 0 else c + (V(-1.6, .2, 1.18) - c) * df / 9.; s.ball(b, f * .4, front=.4); im = s.render(); q = px(cam, c); an = px(cam, who('haaland').pose(m.at(df)[0]).place(*m.at(df)[1:]).skel().an['L'])
    if f < hit:                                                                                    # cold gathers on the boot, the light goes
        a = ease((f - 4) / 14.); im = im * (1 - .30 * a) + im * rgb('#7fb8ff') * .30 * a; im = comp.glow(im, an[0], an[1], 210, '#a8f0ff', .75 * a); L = Cel(W, H)
        for j in range(26): t = (f * .055 + h1(3, j)) % 1.; g = 6.28 * h1(4, j); r = 420 * (1 - t); p = an + [math.cos(g) * r, math.sin(g) * r * .8]; w = 13 * a * (.5 + h1(5, j)) * math.sin(PI * t); L.fill(np.c_[p[0] + w * np.array([0, .8, 0, -.8]), p[1] + w * np.array([-1.7, 0, 1.7, 0])], '#e8fdff'); 
        im = comp.over(im, L.layer())
    if f > hit: im = comp.over(im, trail(cam, [c + (V(-1.6, .2, 1.18) - c) * max(0, df - g) / 9. for g in np.linspace(0, 5, 8)], .30, ('#2a86c8', '#8fe4ff', '#ffffff'))); L = Cel(W, H); shards(L, q[0], q[1], (f - hit) / 24., 6, 46, 1500, 4, 40, black='#e4fbff', red='#2f8ecb', r0=60); im = comp.over(comp.glow(im, q[0], q[1], 460, '#a8f0ff', .8 * math.exp(-(f - hit) * .25)), L.layer())
    if f in (hit, hit + 2): im = burst(cold(im, (f - hit) // 2), q[0], q[1], 170, 90, '#f4feff' if f > hit else '#0c1830', f, 13)
    return shot_move(im, f, 17 * math.exp(-(f - hit) * .25) if f >= hit else 1.5 + 2 * k, 1.05, seed=9)


def furrows(s, x0, x1, y):
    c = Cel(W, H)
    for d in (-.24, .24):
        q = s.cam.project(np.array([(x0, y + d - .05, 0), (x1, y + d - .06, 0), (x1, y + d + .06, 0), (x0, y + d + .05, 0)], float))[0]; c.fill(q, '#4b3524'); c.fill(np.array([q[0], q[1], q[1] * .6 + q[2] * .4, q[0] * .6 + q[3] * .4]), '#7a5a3a')
    s.ground(c)


CAMK = lambda f, k=0., foc=1800: Camera3D((-5.5 - .75 * k, 1.75 + .55 * k, 1.16), (.2, .10, 1.13 - .10 * k), foc - 60 * k)
def s_carried(f):
    """he catches it.  It does not stop."""
    k = ease((f - 24) / 16.); cam = CAMK(f, k, 1800 + 330 * ease((f - 42) / 18.)); s = Arena(cam, f + 190, .4 + .6 * ease((f - 38) / 5.), 2.8, flip=True); x = lerp(f, (0, -1.35), (6, -1.35), (10, -1.0), (18, -.86), (26, -.30), (32, .55), (37, 1.42), (60, 1.46)); hz = f - 37; amt = 1.05 * math.sin(min(1, hz / 3.) * PI / 2) * math.exp(-max(0, hz - 3) * .05) if hz > 0 else 0; s.goal(0, (.1, .8), amt); x > -1.2 and furrows(s, -1.25, min(x - .30, 1.1), .1)
    pose = seq(f, [(0, READY, 'in'), (6, CATCH, 'out'), (10, SKID, 'io'), (18, P(CATCH, root=(0, 0, -.03), hed=(-4, 0, 0)), 'io'), (24, SKID, 'hold'), (36, SKID, 'in'), (42, SAT, 'hold')]); st_ = dict(mood='firm') if f < 10 else dict(mood='grin') if f < 22 else dict(mood='shout', wide=1); s.player('vet', pose, x, .1, 0, W_, look=(0, -.5) if 10 <= f < 22 else (0, 0), **st_); sk = s.items and None
    F = who('vet').pose(pose).place(x, .1, 0, W_).skel(); hold = (F.wr['L'] + F.wr['R']) / 2 + V(-.16, 0, .03)
    b = V(-9.4, -.1, .95) * (1 - f / 6.) + hold * (f / 6.) if f < 6 else hold; s.ball(b, f * .9, front=.5)
    for j in range(8, 38, 3): dust(s, lerp(j, (8, -1.4), (18, -1.1), (26, -.6), (32, .2), (37, 1.1)), .1 + .2 * math.sin(j), (f - j) / 24., 13, j, -1.3, .9)
    im = s.render(); q = px(cam, b)
    if f < 9: im = comp.over(im, trail(cam, [V(-9.4, -.1, .95) * (1 - max(0, f - g) / 6.) + hold * (max(0, f - g) / 6.) for g in np.linspace(0, 4, 7) if f - g < 6.5], .34, ('#2a86c8', '#8fe4ff', '#ffffff')))
    if f >= 6:                                                                                     # the ball still pushing: cold rings and a jet
        e = (.35 if f < 20 else 1.) if f < 38 else max(.0, 1 - (f - 38) / 8.); L = Cel(W, H)
        for j in range(2 if f >= 20 else 0): t = ((f - 6) / 9. + j / 2.) % 1.; kit.outline(L, np.c_[q[0] + (60 + 330 * t) * np.cos(np.linspace(0, 2 * PI, 40)[:-1]), q[1] + (60 + 330 * t) * np.sin(np.linspace(0, 2 * PI, 40)[:-1])], 10 * (1 - t) + 1, '#d6f8ff', seed=j)
        shards(L, q[0], q[1], ((f - 6) % 8) / 24., 9 + (f - 6) // 8, 18, 1100, 4, 24, black='#e4fbff', red='#2f8ecb', r0=30); im = comp.over(comp.glow(im, q[0], q[1], 300, '#a8f0ff', .5 * e), L.layer() * e)
    if f in (6, 38): im = burst(im, q[0], q[1], 200, 80, '#f4feff', f, 12, .9)
    if 11 <= f < 24: a, o = slam(f - 11, 1.8, 4); im = word(im, 'GOT IT!', 1385, 330, 128, '#ffffff', k=a, a=o, rot=8, low='#ffd9a8')
    if 26 <= f < 38: im = word(im, 'WHOOOOA!', 1330 + 5 * math.sin(f * 2.1), 330 + 6 * math.cos(f * 2.7), 128, '#ffffff', k=1 + .012 * (f - 26), rot=8, low=ICE)
    if f >= 40: im = comp.over(im, paper('GOAL!', f - 40, 270, 58, 335, W / 2 + 40, 240, NEXT))
    return shot_move(im, f, 13 * math.exp(-((f - 6) if f < 37 else (f - 37)) * .22) if f >= 6 else 1.5, 1.04, seed=10)


# ------------------------------------------------------------------ 6  one sits down, the other slides in
def s_cel1(f):
    x0 = -24.; k = ease((f - 24) / 34.); cam = Camera3D((x0 + .35 - .2 * k, -4.7 + .55 * k, .92 - .14 * k), (x0 + .30, 0, 1.0 - .30 * k), 1560 + 330 * k); s = Arena(cam, f + 250, 1., 3.6); y = lerp(f, (0, 2.9), (14, .15), (18, 0)); run = sprint((2.9 - y) / 2.9); xa, xb = x0 - .62, x0 + 1.02
    pose = run if f < 13 else seq(f, [(13, run, 'io'), (18, SITTING, 'in'), (24, P(LOTUS, root=(0, 0, -.462), pel=(6, 0, 0), hed=(6, 0, 0)), 'out'), (30, LOTUS, 'hold')]); b = math.sin((f - 30) * .16)
    if f > 30: pose = P(LOTUS, cst=(-2 - 1.6 * b, 0, 0), hed=(1 + 1.2 * b, 0, 0))
    s.player('haaland', pose, xa, y, 0, PI - .30 * ease((f - 13) / 10.), 'grin' if f < 18 else 'calm', **(dict(shut=1) if f >= 26 else {})); s.items.append((99., np.zeros((H, W, 4), f32)))
    g = f - 16; ym = lerp(g, (0, 7.4), (14, 3.3), (18, 2.3), (24, 1.1), (30, .42), (36, .10), (42, .0)); rn_ = sprint((7.4 - ym) / 3.); pm = rn_ if g < 14 else seq(g, [(14, rn_, 'in'), (19, KNEES, 'io'), (26, KNEES, 'io'), (33, KFOLD, 'hold')])
    if g > 33: pm = P(KFOLD, cst=(-8 - 1.4 * math.sin(g * .2), 0, 0), hed=(-6 + 2 * math.sin(g * .2), 0, 6 * ease((g - 38) / 8.)))
    if g > -6: s.player('mbappe', pm, xb, ym + .1, 0, PI, 'shout' if g < 28 else 'smile'); [dust(s, xb + .1 * math.sin(j), lerp(j, (14, 3.3), (18, 2.3), (24, 1.1), (30, .42), (36, .1)) + .1, (g - j) / 24., 13, j, 0, .9) for j in range(18, 38, 3)]
    s.player('kid', P(HOP, hL=(.36 + .2 * math.sin(f * .5), .1, .84)), x0 - 3.1, 9.5, 1.25 * abs(math.sin(f * .19)), PI, 'grin')
    t = f - 32; im = s.render(ce_aura(s, xa, 0, t) if t > 0 else None)
    if t > 0: q = px(cam, (xa, 0, .8)); im = comp.glow(im, q[0], q[1] + 60, 560, '#c8f6ff', .16 * min(1, t / 12.))
    if 49 <= f < 58: q = px(cam, (xb, 0, .85)); im = burst(im, q[0], q[1], 330, 56, '#fbffe0', f, 8, .8 * (1 - (f - 49) / 9.))
    return shot_move(ce.bits(im, f, 64, 5, (VIO, LIME, '#fff6e6', '#7fe0ff')), f, 4 * math.exp(-max(0, g - 18) * .2) if g >= 18 else 1.5, 1.03, seed=11)


from duel import celebrate as ce
def ce_aura(s, x, y, t): return ce.aura(s, x, y, .02, 1.35, t, '#d6f8ff') * min(1, t / 8.)


# ------------------------------------------------------------------ 7  play goes on; somebody is still meditating
SN1 = P(B1, root=(0, 0, -.030), pel=(12, 0, 0), wst=(8, 0, 0), cst=(12, 0, 0), nck=(-12, 0, 0), hed=(-10, 0, 0), hL=(.24, .50, -.14), hR=(-.12, .50, .14), eL=(1, -.4, -.6), eR=(1, .1, -.8), gL='relax', gR='point', wL=(0, 60, 0), wR=(0, 0, 0), fL=(.05, .15, .078), fR=(.05, -.15, .088), tL=(4, -34, 22), tR=(4, -56, 30))
SN2 = P(SN1, root=(0, 0, .022), fL=(.05, .0, .084), fR=(.07, .11, .30), kR=(.2, 1, .4), tR=(4, -30, 0)); _swap = lambda p: P(mirror(p), **{k: SN1[k] for k in ('hL', 'hR', 'eL', 'eR', 'gL', 'gR', 'wL', 'wR')}); SNEAK = [SN1, SN2, _swap(SN1), _swap(SN2)]
BYE = P(READYUP, hR=(.34, .22, .80), eR=(1, .1, -.2), gR='open', hL=(.30, .10, -.60), cst=(-4, 0, 0))


def mark_(c, x, y, r, col='#e8303c'):
    """the cross little vein of an annoyed anime forehead"""
    for a in range(4): b = a * PI / 2 + .3; R2 = np.array([[math.cos(b), -math.sin(b)], [math.sin(b), math.cos(b)]]); q = np.array([(.22, 1.), (.26, .42), (.42, .26), (1., .22)]) * r; q = kit.spl(q, n=8) if hasattr(kit, 'spl') else q; q = q @ R2.T + [x, y]; c.line(q, r * .34 + 5, INK_, taper=(.1, .1)); c.line(q, r * .30, col, taper=(.1, .1))


def s_sneak(f):
    x0 = -26.; k = ease((f - 40) / 12.); cam = Camera3D((x0 + .1, -3.15 + .35 * k, 1.06), (x0 + .1 + .25 * k, 0, .98), 1560 + 160 * k); s = Arena(cam, f + 340, .15, 4.6); b = math.sin(f * .16); awake = 44 <= f; an = f >= 58
    s.player('haaland', P(LOTUS, cst=(-2 - 1.6 * b * (not awake), 0, 0), hed=(1 + 1.2 * b * (not awake), 0, -12 * ease((f - 43) / 4.))), x0, 0, 0, PI, 'calm' if not an else 'shout', look=(1, .1) if awake and not an else (.8, 0), **(dict(peek=1) if awake and not an else dict(wide=1) if an else dict(shut=1)))
    xm = lerp(f, (0, -2.55), (40, 1.45), (43, 1.55), (54, 1.55), (58, 1.8), (66, 5.4)); u = (min(xm, 1.55) + 2.55) / 1.12; go = f >= 54
    pose = fp.cycle(SNEAK, u) if f < 43 else seq(f, [(43, SN2, 'hold'), (47, P(SN2, hed=(-6, 0, -34), hR=(.30, .40, .20), hL=(.30, .40, .20), eL=(1, -.3, -.6), eR=(1, -.3, -.6), gR='splay', gL='splay', wL=(0, 0, 0)), 'hold'), (52, P(SN2, hed=(-6, 0, -34)), 'io'), (55, sprint(.2), 'hold')]) if f < 56 else sprint((xm - 1.8) / 3. + .2)
    if xm < 4.6: s.player('messi', pose, x0 + xm, 1.55, 0, E_ - (.75 if 45 <= f < 53 else 0), 'smile' if f < 43 else 'shout' if f < 54 else 'grin', **(dict(wide=1) if 44 <= f < 54 else {}))
    xb = xm + .46 + .05 * math.sin(u * 4 * PI) if f < 54 else xm + .8; s.ball((x0 + xb, 1.50, .125), xb / .125)
    for j in range(54, 66, 3): dust(s, x0 + lerp(j, (54, 1.55), (58, 1.8), (66, 5.4)) - .2, 1.5, (f - j) / 24., 20, j, -1.8, 1.)
    im = s.render(ce_aura(s, x0, 0, f + 40) * (1 if f < 44 else max(0, 1 - (f - 44) / 6.))); q = px(cam, (x0 + xm, 1.55, 1.78)) if xm < 4 else None
    if 6 <= f < 40: a = min(1, (f - 6) / 5.); im = word(im, 'shhh…', q[0] + 96, q[1] - 34 + 5 * math.sin(f * .5), 68, '#ffffff', k=.9 + .1 * a, a=a, rot=6, low='#ffe9b0')
    if 44 <= f < 54: a, o = slam(f - 44, 2., 3); im = word(im, '!', q[0] + 20, q[1] - 60, 170, '#ffe14a', k=a, a=o, rot=-6, low='#ff9a2e')
    if an: e = px(cam, (x0 + .17, -.12, 1.09)); c = Cel(W, H); a, _o = slam(f - 58, 2.2, 4); mark_(c, e[0] + 10, e[1] - 62, 46 * a); im = comp.over(im, c.layer())
    if 57 <= f: a, o = slam(f - 57, 1.8, 4); im = word(im, 'HEY!', 420, 330, 150, '#ffffff', INK_, k=a, a=o, rot=8, low=ICE)
    return shot_move(im, f, 9 * math.exp(-(f - 57) * .3) if f >= 57 else 1.2, 1.03, seed=21)


# ------------------------------------------------------------------ 8  through the legs
WIDE = P(READY, root=(0, 0, -.095), pel=(14, 0, 0), wst=(6, 0, 0), cst=(6, 0, 0), hL=(.66, .20, -.34), hR=(.66, .20, -.34), gL='splay', gR='splay', fL=(.235, .02, .043), fR=(.235, -.02, .043), kL=(.35, 1, 0), kR=(.35, 1, 0))
UPSIDE = P(B1, root=(0, -.10, -.02), pel=(96, 0, 0), wst=(28, 0, 0), cst=(26, 0, 0), nck=(26, 0, 0), hed=(22, 0, 0), hL=(.16, .34, -.62), hR=(.16, .34, -.62), eL=(1, .2, .3), eR=(1, .2, .3), gL='open', gR='open', fL=(.235, .02, .043), fR=(.235, -.02, .043), kL=(.35, 1, 0), kR=(.35, 1, 0))
def s_nutmeg(f):
    """seen from behind the defender: Messi, a gap, and then no ball"""
    xd = -15.; k = ease((f - 26) / 10.); cam = Camera3D((xd + 2.75, .10, .52 + .10 * k), (xd - 3., -.02, .80 - .14 * k), 1230); s = Arena(cam, f + 420, .3, 4.2); b_ = idle(WIDE, f * 2); d = 26
    xm = lerp(f, (0, -7.4), (20, -1.75), (26, -1.45), (34, .2), (42, 2.9)); ym = lerp(f, (0, .25), (12, -.22), (20, .06), (26, .10), (34, 1.12), (44, 1.25)); xm += xd; hh = E_ + (.5 * math.sin(f * .55) if f < 18 else .45 if 27 <= f < 33 else 0)
    run = sprint((xm - xd) / 2.7); pose = run if f < 16 else seq(f, [(16, run, 'io'), (19, P(WIND, fR=(.10, -.24, .16)), 'in'), (22, P(TOUCH, fR=(.02, .30, .075), tR=(8, -10, 0)), 'hold'), (25, P(TOUCH, fR=(.02, .30, .075), tR=(8, -10, 0)), 'io'), (29, sprint((xm - xd) / 2.7), 'hold')]) if f < 29 else run
    if xm < cam.eye[0] - .9: s.player('messi', pose, xm, ym, 0, hh, 'firm' if f < 18 else 'grin')
    keep = MATS['inside']; MATS['inside'] = ('#5a37b4', '#3b2283', '#281560', '#160a38')                                   # we look into the shirt here: violet cloth in shade, not a black hole
    s.player('mbappe', seq(f, [(0, b_, 'hold'), (d, b_, 'io'), (d + 9, UPSIDE, 'hold')]) if f < d + 9 else P(UPSIDE, hed=(22 + 3 * math.sin(f * .5), 0, 0)), xd, 0, 0, W_, 'firm' if f < d else 'shout', **(dict(wide=1) if f >= d else {})); MATS['inside'] = keep
    path = lambda q: V(xd + lerp(q, (22, -1.10), (26, -.35), (30, .55), (36, 1.95), (40, 3.2)), .02 + .012 * (q - 22), .125)
    B_ = V(xm + .62 + .12 * abs(math.sin(f * .5)), ym * .9, .125) if f < 20 else path(22) * ((f - 20) / 2.) + V(xm + .62, ym * .9, .125) * (1 - (f - 20) / 2.) if f < 22 else path(f)
    if f < 38: s.ball(B_, f * .5, front=0 if f < 26 else .1)
    if f >= 23: L = ribbon(cam, [path(q) + V(0, .13 * math.sin(q * 1.15) * min(1, (min(f, 37) - q) / 2.), -.10) for q in np.linspace(min(f, 37) - .7, max(22, f - 11), 40)], .085, PI, 0.); s.items.append((float(cam.cam(B_)[2]) + .14 if f < 38 else .5, L * (1 if f < 38 else max(0, 1 - (f - 38) / 5.))))
    im = s.render()
    if f >= 22: q = [px(cam, path(j)) for j in np.linspace(min(f, 35), max(22, f - 8), 5)]; c = Cel(W, H); stars(c, [p + [30 * math.sin(i * 2 + f), -40 - 14 * i] for i, p in enumerate(q)], 46, f); im = comp.over(im, c.layer())
    if f >= d + 8: a, o = slam(f - d - 8, 2., 4); im = word(im, '?!', 1330, 300, 210, '#ffffff', k=a, a=o, rot=-8, low=LIME)
    return shot_move(im, f, 1.6, 1.03, seed=22)


# ------------------------------------------------------------------ 9  the chip
CHIP = move('chip', (-9.2, -.6), goal=(.9, 1.35), T=30, run=.30)
RUSH = P(READY, hL=(.70, .30, .10), hR=(.70, .30, .10))
def s_chip(f):
    df = f - 16; m = CHIP; c = m.touch(who('messi').body); k = ease(f / 24.); xc = lerp(f, (0, -11.0), (15, -8.9), (24, -7.25), (30, -6.95)); cam = Camera3D((xc - .15, -5.7, .78), (xc, 0, 1.18 + .5 * ease((f - 16) / 12.)), 1480); s = Arena(cam, f + 480, .5, 3.6); s.goal(0); play(s, m, 'messi', df, 'firm' if df < -2 else 'grin', smear=True); xk = lerp(f, (0, -3.0), (16, -5.0), (22, -5.35), (32, -5.4)); kr = sprint(f * .12 + .3)
    s.player('kid', P(kr, hL=RUSH['hL'], hR=RUSH['hR'], gL='splay', gR='splay') if f < 14 else seq(f, [(14, RUSH, 'io'), (20, P(GATHER, hL=(.6, .2, -.3), hR=(.6, .2, -.3)), 'hold')]), xk, .35, 0, W_, 'firm' if f < 18 else 'shout', **(dict(wide=1, look=(0, .8)) if f >= 19 else {}))
    B_ = lambda d: c + V(.30 * d, .012 * d, .235 * d - .0040 * d * d) if d > 0 else c + V(-math.sin(m.h) * .15 * d, math.cos(m.h) * .15 * d, 0); s.ball(B_(df), f * .4, front=.4); dust(s, c[0], c[1], df / 24., 16, 3, .6, .8)
    if df > 0: L = ribbon(cam, [B_(q) + V(0, .05 * math.sin(q), .05 * math.cos(q)) for q in np.linspace(df, max(0, df - 13), 40)], .15, f * .45); s.items.append((float(cam.cam(B_(df))[2]) - .3, L))
    im = s.render(); q = px(cam, c)
    if df >= 0: e = math.exp(-df * .22); im = burst(comp.glow(im, q[0], q[1], 330, '#ffe08a', .6 * e), q[0], q[1], 230, 46, '#fff6cf', f, 7, .55 * e); L = Cel(W, H); stars(L, [px(cam, B_(max(0, df - j * 1.5))) + [26 * math.sin(j * 3), 30 * math.cos(j * 2)] for j in range(7)], 50, f); im = comp.over(im, L.layer())
    return shot_move(im, f, 5 * math.exp(-df * .3) if df >= 0 else 1.5, 1.04, seed=23)


REACH = P(HOP, pel=(-6, 0, 0), cst=(-14, 0, 0), nck=(-14, 0, 0), hed=(-20, 0, 0), hL=(.14, .02, .96), hR=(.20, .04, .94)); LOB = 24
def lob(t):
    """over his gloves and down into the goal"""
    A, B = V(-8.6, -.7, 1.0), V(.35, .95, 1.10); u = t / LOB
    if u <= 1: return A * (1 - u) + B * u + V(0, 0, 2.62 * 4 * u * (1 - u) * (1 - .10 * u))
    N_ = V(1.55, 1.0, .85); w = min(1, (t - LOB) / 3.); return B * (1 - w) + N_ * w if w < 1 else V(1.50, 1.0, max(.125, .85 - .010 * (t - LOB - 3) ** 2))


def s_lob(f):
    k = ease((f - 14) / 16.); cam = Camera3D((-9.2, -2.5, .95), (-1.0, .15 + .35 * k, lerp(f, (0, 2.0), (7, 2.75), (15, 2.65), (25, 1.30))), 1340 + 330 * k); s = Arena(cam, f + 520, .5 + .5 * ease((f - 26) / 4.), 2.9); hz = f - LOB - 3; s.goal(0, (1.0, .9), .55 * math.sin(min(1, hz / 3.) * PI / 2) * math.exp(-max(0, hz - 3) * .08) if hz > 0 else 0)
    u = min(1, max(0, (f - 3) / 19.)); z = 1.12 * 4 * u * (1 - u); xk = -4.3 + .035 * min(f, 22); pose = seq(f, [(0, P(GATHER), 'out'), (6, REACH, 'hold'), (16, REACH, 'io'), (22, SAT, 'hold')]); fall = f >= 20; s.player('kid', pose if f < 24 else P(SAT, hed=(2, 0, 60 * ease((f - 25) / 5.)), nck=(8, 0, 30 * ease((f - 25) / 5.))), xk, .15, z, W_, 'shout', wide=1, look=(0, .8) if f < 22 else (.6, 0))
    if 4 <= f < 22:                                                                                # the spring he jumps on
        o, z_ = cam.project(np.array([(xk, .15, 0), (xk, .15, max(.05, z - .02))], float)); v = np.linspace(0, 1, 110); r = 46; q = np.c_[o[0, 0] + r * np.cos(v * 2 * PI * 5), o[0, 1] * (1 - v) + o[1, 1] * v + 12 * np.sin(v * 2 * PI * 5)]; c = Cel(W, H); c.line(q, 15, INK_, taper=(0, 0)); c.line(q, 8, '#7dffe0', taper=(0, 0)); s.items.append((float(z_[0]) + .05, c.layer()))
    dust(s, xk, .1, (f - 22) / 24., 22, 6, 0, .9); s.ball(lob(f), f * .35, front=.2 if f < 14 else 0.); L = ribbon(cam, [lob(q) + V(0, .06 * math.sin(q * .9), .06 * math.cos(q * .9)) for q in np.linspace(min(f, LOB + 2), max(0, f - 14), 46)], .17, f * .45); s.items.append((float(cam.cam(lob(min(f, LOB)))[2]) - .1, L * (1 if f < LOB + 4 else max(0, 1 - (f - LOB - 4) / 7.)))); im = s.render()
    c = Cel(W, H); stars(c, [px(cam, lob(max(0, min(f, LOB + 2) - j * 1.7))) + [24 * math.sin(j * 3), 26 * math.cos(j * 2)] for j in range(8)], 44, f); im = comp.over(im, c.layer() * (1 if f < LOB + 4 else max(0, 1 - (f - LOB - 4) / 7.)))
    if 4 <= f < 18: a, o = slam(f - 4, 1.8, 4); im = word(im, 'BOING!', 1420, 700, 130, '#eafff8', k=a, a=o, rot=-8, low='#5fe6cc')
    if hz >= 0: q = px(cam, V(1.5, 1.0, .9)); e = math.exp(-hz * .2); im = burst(comp.glow(im, q[0], q[1], 420, '#ffe08a', .6 * e), q[0], q[1], 190, 60, '#fff6cf', f, 10, .8 * e)
    if f >= LOB + 5: im = comp.over(im, paper('GOAL!', f - LOB - 5, 270, 58, 335, W / 2 + 40, 240, SUN))
    return shot_move(im, f, 9 * math.exp(-hz * .22) if hz >= 0 else 1.5, 1.04, seed=24)


# ------------------------------------------------------------------ 10  Messi points at the sky; Ronaldo wants to know what is up there
PEER = P(POSES['contra'], pel=(-4, 0, 0), wst=(-4, 0, 0), cst=(-8, 0, 0), nck=(-8, 0, 0), hed=(-8, 0, 4), hR=(-.02, .36, .46), eR=(1, .3, .3), gR='flat', wR=(0, 0, -20), hL=(.34, .06, -.46), eL=(1, -.55, 0), gL='fist', fL=(.11, .04, .043), fR=(.10, -.06, .043))
def s_cel2(f):
    x0 = -20.; k = ease((f - 12) / 26.); cam = Camera3D((x0 + .5 - .2 * k, -4.8 + .5 * k, .95), (x0 + .28, 0, 1.12 + .22 * k), 1640 + 300 * k); s = Arena(cam, f + 580, 1., 3.6); y = lerp(f, (0, 2.6), (12, .30), (17, 0)); run = sprint((2.6 - y) / 2.5); xa, xb = x0 - .48, x0 + .78; b = math.sin(f * .17)
    pose = run if f < 11 else seq(f, [(11, run, 'io'), (16, KISS, 'io'), (25, SKYPT, 'hold')]) if f < 25 else P(SKYPT, cst=(-5 - 1.2 * b, 0, 0), hL=(.24, .20, .90 + .015 * b), hR=(.24, .20, .90 + .015 * b)); t = f - 20; u = None
    if t > 0:
        c = Cel(W, H); q = px(cam, V(xa, 1.5, 3.4))
        for i, a in enumerate(np.linspace(-.62, .62, 9)): a += .02 * math.sin(f * .1 + i); d = lambda z: np.array([math.sin(a + z), math.cos(a + z)]); o = np.array([q[0], q[1] - 420]); c.fill(np.array([o + d(-.022) * 60, o + d(.022) * 60, o + d(.022) * 1500, o + d(-.022) * 1500]), '#fff0c0')
        u = cv2.GaussianBlur(c.layer(), (0, 0), 7) * .26 * min(1, t / 14.)
    s.player('messi', pose, xa, y, 0, PI + .06, 'grin' if f < 18 else 'smile', **(dict(shut=1) if 34 <= f < 50 else {})); xr = lerp(f, (12, 3.2), (26, .12), (30, 0)); rr = sprint(xr / 2.8); pr_ = rr if f < 25 else seq(f, [(25, rr, 'io'), (30, READYUP, 'io'), (36, PEER, 'hold'), (50, PEER, 'io'), (57, SKYPT, 'hold')])
    if f >= 6: s.player('ronaldo', pr_, xb + xr, .12, 0, lerp(f, (24, W_), (32, PI - .12)), 'grin' if f < 32 else 'firm' if f < 50 else 'smile', look=(-.3, .7) if f >= 34 else (0, 0))
    im = s.render(u)
    if 38 <= f < 52: a, o = slam(f - 38, 1.8, 4); q = px(cam, (xb, 0, 2.0)); im = word(im, '?', q[0] + 150, q[1] + 40, 150, '#ffffff', k=a, a=o, rot=-10, low='#ffd97a')
    if f >= 52: q = [px(cam, V(xa - .28, 0, 2.02)), px(cam, V(xa + .28, 0, 2.02)), px(cam, V(xb - .3, 0, 2.2)), px(cam, V(xb + .3, 0, 2.2))]; c = Cel(W, H); stars(c, q[:2] + (q[2:] if f >= 57 else []), 62, f); im = comp.over(im, c.layer())
    if t > 0: q = px(cam, V(x0, 0, 2.2)); im = comp.glow(im, q[0], q[1], 640, '#ffe2a0', .24 * min(1, t / 14.))
    return shot_move(ce.bits(im, f, 70, 9, (GOLD, '#fff6e6', '#ffd05a', '#ffffff')), f, 1.4, 1.03, seed=25)


# ------------------------------------------------------------------ 11  next goal wins
def s_next(f):
    """four pairs of eyes, one strip each"""
    im = np.zeros((H, W, 3), f32) + rgb(INK_); X = (('ronaldo', 0, 'firm', 0., 1.722), ('haaland', 1, 'rage', 0., 1.800), ('messi', 0, 'firm', 0., 1.555), ('mbappe', 1, 'grin', 0., 1.640))
    for i, (n, sd, mood, dx, ez) in enumerate(X):
        t = f - 3 * i
        if t < 0: continue
        o = (1 - out((t + 1) / 6., 3)) * W * (-1 if i % 2 == 0 else 1); y0, y1 = i * H / 4., (i + 1) * H / 4.; sl = 20; q = np.array([(-60 + o, y0 + 5 + sl), (W + 60 + o, y0 + 5 - sl), (W + 60 + o, y1 - 5 - sl), (-60 + o, y1 - 5 + sl)]); c = Cel(W, H); c.fill(q, '#ffffff'); m = c.layer()[..., 3:]; c = Cel(W, H); c.fill(q, GOLD if sd == 0 else '#4c2aa6')
        c.clip(q); kit.speed_lines(c, 0, n=34, w=6, L=(500, 1500), col='#ffe49a' if sd == 0 else '#7a55dd', seed=f // 2 + i * 9, box=(0, int(y0), W, int(y1))); c.unclip(); im = comp.over(im, c.layer()); F = who(n); foc = 6300; cam = Camera3D((0, -2.2, ez), (0, 0, ez), foc + 16 * t, cx=(560, 1370, 700, 1290)[i] + o + (3 - .9 * t) * (1 if i % 2 else -1), cy=(y0 + y1) / 2 + (88, 6, 158, 78)[i]); F.pose(P('stand')).place(0, 0, 0, PI + (.16 if i % 2 else -.16)); L = F.draw(cam, 0, light=(-.5, .7, .45), rim=dict(dir=(.5, .5, -.55), col='#fff0c0', thr=.55, amt=.9), pal=dict(mul='#fff6ea', shmul='#cdb0cc'), expr=dict(mood=mood)); im = comp.over(im, L * m)
    t = f - 16
    if t >= 0: a, o = slam(t, 1.9, 5); c = Cel(W, H); y = H / 2; w = 112 * min(1, (t + 1) / 3.); c.fill(np.array([(-10, y - w + 30), (W + 10, y - w - 30), (W + 10, y + w - 30), (-10, y + w + 30)]), INK_, .92); im = comp.over(im, c.layer()); im = word(im, 'NEXT GOAL WINS', W / 2, y, 196, '#ffffff', INK_, k=a, a=o, rot=1.8, low='#ffd35a')
    return shot_move(im, f, 13 * math.exp(-t * .4) if t >= 0 else 3, 1.03, seed=26)


# ------------------------------------------------------------------ 12  the cannon again, straight at us
CAN = move('long_shot', (-15., .15), left=True, h=E_, run=.40, goal=(0., 1.1))
def s_cannon(f):
    hit = 20; df = f - hit if f <= hit else 0 if f <= hit + 2 else (f - hit - 2) * 1.1; m = CAN; c = m.touch(who('haaland').body); k = ease(f / 20.); cam = Camera3D((-15 + 3.5 - .35 * k, -.62 + .2 * k, .34), (-15.6, .10, .98 - .06 * k), 1290 + 60 * k, roll=.06 * k); s = Arena(cam, f + 660, .5, 3.8, flip=True)
    for j in range(4): crystals(s, -15.9 - 1.5 * j, .1, .95, ease((f - 3 - (3 - j) * 4) / 8.), 11, 40 + j, 1.0, low=1.)
    play(s, m, 'haaland', df, 'rage' if f < 14 else 'shout', smear=True); u = max(0, f - hit - 2) / 5.; b = c + (np.asarray(cam.eye) + V(-.42, .02, -.02) - c) * min(u, 1) ** 1.3 if f > hit + 2 else c; s.ball(b, f * .5, front=.5); im = s.render(); q = px(cam, c); a = ease((f - 2) / 14.)
    if f < hit: im = im * (1 - .28 * a) + im * rgb('#7fb8ff') * .28 * a; im = comp.glow(im, q[0], q[1], 260, '#a8f0ff', .55 * a); im = burst(im, W / 2, H * .46, 620, 60, '#e4fbff', f // 2, 7, .55 * a)
    if f in (hit, hit + 2): im = burst(cold(im, (f - hit) // 2), q[0], q[1], 200, 100, '#f4feff' if f > hit else '#0c1830', f, 14)
    if f > hit + 2: L = Cel(W, H); shards(L, q[0], q[1], (f - hit) / 24., 6, 60, 2100, 4, 60, black='#e4fbff', red='#2f8ecb', r0=80); im = comp.over(comp.glow(im, q[0], q[1], 700, '#c8f6ff', .8), L.layer()); im = im * (1 - ease((u - .55) / .6)) + rgb('#eafcff') * ease((u - .55) / .6)
    return shot_move(im, f, 18 * math.exp(-(f - hit) * .2) if f >= hit else 2 + 3 * k, 1.05, seed=31)


# ------------------------------------------------------------------ 13  the old wall
GRIT = P(SKID, root=(0, -.06, -.15), pel=(4, 0, 0), cst=(12, 0, 0), fL=(.17, .20, .052), fR=(.17, .10, .052)); TWIND = P(READYUP, pel=(-6, 0, -34), cst=(-8, 0, -22), hL=(.24, .82, .30), hR=(.62, -.50, .46), eL=(1, -.1, -.4), eR=(1, -.4, .2), gL='open', gR='open', fL=(.10, .24, .043), fR=(.12, -.22, .043), hed=(-6, 0, 30)); TREL = P(READYUP, root=(0, .06, -.06), pel=(14, 0, 26), cst=(16, 0, 22), hR=(.02, .96, .30), hL=(.62, -.40, -.30), eR=(1, 0, -.2), eL=(1, -.5, 0), gR='splay', gL='open', fL=(.10, .24, .043), fR=(.12, -.26, .06), tR=(6, -46, 20), hed=(-8, 0, -24))
def bricks(s, g, a=1.):
    """a wall of gold on the goal line; g(r, q) = how far each brick has grown"""
    c = Cel(W, H); n, m = 10, 8; bw, bh = 7.32 / n, 2.44 / m
    for r in range(m):
        for q in range(-1, n + 1):
            y0 = -3.66 + (q + .5 * (r % 2)) * bw; y1 = min(3.66, y0 + bw); y0 = max(-3.66, y0); k = g(r, (y0 + y1) / 2)
            if y1 - y0 < .05 or k <= 0: continue
            cy, cz, w, h = (y0 + y1) / 2, (r + .5) * bh, (y1 - y0) / 2 * k, bh / 2 * k; z0 = .05 + .8 * (1 - k); Q = lambda a_, b_, d_, e_: s.cam.project(np.array([(z0, cy + a_ * w, cz + b_ * h), (z0, cy + d_ * w, cz + b_ * h), (z0, cy + d_ * w, cz + e_ * h), (z0, cy + a_ * w, cz + e_ * h)]))[0]
            c.fill(Q(-1, -1, 1, 1), '#6b3f12'); c.fill(Q(-.95, -.88, .95, .90), ('#f7c23c', '#efb02c', '#ffd35a')[int(h1(r, q + 5) * 2.99)]); c.fill(Q(-.95, .50, .95, .90), '#ffeaa0'); c.fill(Q(-.95, -.88, .95, -.60), '#b8741e')
    s.items.append((float(s.cam.cam(V(.3, 0, 1))[2]), c.layer() * a))


def s_wall(f):
    """same keeper, same ball.  This time the wall holds."""
    cam = CAMK(f, 0., 1800 + 160 * ease((f - 26) / 20.)); s = Arena(cam, f + 700, .5 + .5 * ease((f - 30) / 5.), 2.8, flip=True); s.goal(0); x = lerp(f, (0, -1.35), (6, -1.35), (10, -1.12), (20, -.84), (30, -.44)); furrows(s, -1.30, x - .34, .1); bricks(s, lambda r, y: min(1.12, out((f - 11 - r * 1.1 - abs(y - .1) * .9) / 4., 3)), 1 - ease((f - 58) / 7.))
    pose = seq(f, [(0, READY, 'in'), (6, CATCH, 'out'), (10, GRIT, 'hold'), (31, GRIT, 'out'), (36, P(CATCH, root=(0, 0, -.02), hed=(-6, 0, 0), cst=(2, 0, 0)), 'hold'), (44, P(CATCH, root=(0, 0, -.02), hed=(-6, 0, 0), cst=(2, 0, 0)), 'io'), (52, TWIND, 'in'), (57, TREL, 'hold'), (62, TREL, 'io'), (70, READYUP, 'hold')])
    if 10 <= f < 30: j = .012 * math.sin(f * 2.7); pose = P(pose, root=(j, -.06 + j, -.15))
    s.player('vet', pose, x, .1, 0, W_, 'firm' if f < 8 else 'rage' if f < 32 else 'grin' if f < 52 else 'shout'); F = who('vet').pose(pose).place(x, .1, 0, W_).skel(); hold = (F.wr['L'] + F.wr['R']) / 2 + V(-.16, 0, .03); hand = F.wr['R'] + V(-.12, 0, .10); w = ease((f - 44) / 5.); hold = hold * (1 - w) + hand * w
    b = V(-9.4, -.1, .95) * (1 - f / 6.) + hold * (f / 6.) if f < 6 else hold if f < 56 else V(-1.6, .1, 2.0) + V(-.62, -.10, .135) * (f - 56) * 1.0; s.ball(b, f * .9 if f < 30 else 0 if f < 44 else f * .3, front=.5)
    for j in range(8, 30, 3): dust(s, lerp(j, (8, -1.4), (20, -1.1), (30, -.7)), .1 + .2 * math.sin(j), (f - j) / 24., 13, j, -1.3, .9)
    im = s.render(); q = px(cam, b)
    if f < 9: im = comp.over(im, trail(cam, [V(-9.4, -.1, .95) * (1 - max(0, f - g) / 6.) + hold * (max(0, f - g) / 6.) for g in np.linspace(0, 4, 7) if f - g < 6.5], .34, ('#2a86c8', '#8fe4ff', '#ffffff')))
    if 6 <= f < 32:
        L = Cel(W, H); e = 1 - .5 * ease((f - 20) / 10.); A = np.linspace(0, 2 * PI, 40)[:-1]
        for j in range(2): t = ((f - 6) / 9. + j / 2.) % 1.; kit.outline(L, np.c_[q[0] + (60 + 330 * t) * np.cos(A), q[1] + (60 + 330 * t) * np.sin(A)], 10 * (1 - t) + 1, '#d6f8ff', seed=j)
        shards(L, q[0], q[1], ((f - 6) % 8) / 24., 9 + (f - 6) // 8, 18, 1100, 4, 24, black='#e4fbff', red='#2f8ecb', r0=30); im = comp.over(comp.glow(im, q[0], q[1], 300, '#a8f0ff', .5 * e), L.layer() * e)
    if 30 <= f < 44: L = Cel(W, H); shards(L, q[0], q[1], (f - 30) / 24., 77, 44, 1300, 4, 34, black='#e4fbff', red='#2f8ecb', r0=30, grav=900.); im = comp.over(im, L.layer()); e = math.exp(-(f - 30) * .22); im = burst(comp.glow(im, q[0], q[1], 520, '#ffe08a', .6 * e), q[0], q[1], 260, 80, '#fff2c0', f, 11, .85 * e)
    if f == 6: im = burst(im, q[0], q[1], 200, 80, '#f4feff', f, 12, .9)
    if 33 <= f < 54: a, o = slam(f - 33, 1.8, 4); im = word(im, 'NOT TODAY!', 480, 470, 138, '#ffffff', k=a, a=o * (1 - ease((f - 45) / 4.)), rot=8, low='#ffd35a')
    if f > 56: im = comp.over(im, trail(cam, [V(-1.6, .1, 2.0) + V(-.62, -.10, .135) * max(0, f - 56 - g) for g in np.linspace(0, 4, 7)], .20, (GOLD, '#fff3b8')))
    return shot_move(im, f, 13 * math.exp(-((f - 6) if f < 30 else (f - 30)) * .22) if f >= 6 else 1.5, 1.04, seed=32)


# ------------------------------------------------------------------ 14  one touch from Messi
FEED = move('corner_kick', (-13., -6.), left=True, h=E_ + .75, run=.24)
def s_feed(f):
    df = f - 15; m = FEED; c = m.touch(who('messi').body) + V(0, 0, .10); d = V(-math.sin(m.h), math.cos(m.h), 0); k = ease((f - 14) / 14.); B_ = lambda q: c + V(.30 * q, .05 * q, -.33 * q - .010 * q * q) if q <= 0 else c + d * .50 * q + V(0, 0, .40 * q - .0085 * q * q)
    x_ = lerp(f, (0, -1.5), (11, 0.), (40, 0.)); cam = Camera3D((-13 + 1.2 + .6 * x_, -6 - 4.9, .72), (-13 + .45 + 1.3 * k + x_, -6 + 1.2 * k, 1.10 + 1.25 * k), 1500); s = Arena(cam, f + 780, .7, 3.6); play(s, m, 'messi', df, 'firm' if df < -2 else 'grin', smear=True); b = B_(df); s.ball(b, f * .5, front=.4); dust(s, c[0], c[1], df / 24., 16, 3, .6, .8)
    if df > 0: L = ribbon(cam, [B_(q) + V(0, .06 * math.sin(q * .9), .06 * math.cos(q * .9)) for q in np.linspace(df, max(0, df - 13), 44)], .17, f * .45); s.items.append((float(cam.cam(b)[2]) - .3, L))
    im = s.render(); q = px(cam, c)
    if df < 0: im = comp.over(im, trail(cam, [B_(max(-24, df - g)) for g in np.linspace(0, 5, 8)], .16, (GOLD, '#fff3b8')))
    if df >= 0: e = math.exp(-df * .22); im = burst(comp.glow(im, q[0], q[1], 330, '#ffe08a', .6 * e), q[0], q[1], 230, 46, '#fff6cf', f, 7, .6 * e); L = Cel(W, H); stars(L, [px(cam, B_(max(0, df - j * 1.5))) + [26 * math.sin(j * 3), 30 * math.cos(j * 2)] for j in range(7)], 50, f); im = comp.over(im, L.layer())
    return shot_move(im, f, 6 * math.exp(-df * .3) if df >= 0 else 1.5, 1.04, seed=33)


# ------------------------------------------------------------------ 15  fire in the air
BIKE = move('bicycle_kick', (-6.4, .1), jump=(-9, 11, .92), goal=(-2.75, 2.05), h=W_)
BIKE.keys = [(d, P(p, hL=(.46, .16, -.66), eL=(1, -.3, .2)) if -7 < d < 10 else p, e) for d, p, e in BIKE.keys]
def s_bike(f):
    hit = 58; df = lerp(f, (0, -14), (10, -9), (20, -5.2), (50, -1.6), (hit, 0), (hit + 4, 0), (hit + 12, 4), (hit + 24, 10)); m = BIKE; body = who('ronaldo').body; c = m.touch(body); k = ease((f - 8) / 40.); an = -.42 + .62 * k; R_ = 4.9 - .55 * k; mid = V(-6.4, .1, 0)
    cam = Camera3D((mid[0] + R_ * math.sin(an), mid[1] - R_ * math.cos(an), .36), (mid[0] + .12, mid[1], lerp(f, (0, 1.02), (12, 1.25), (30, 2.02), (hit + 6, 2.12), (hit + 24, 1.62))), 1300 + 40 * k, roll=-.07 * k); s = Arena(cam, f + 820, .6 if f < hit else 1., 3.4); s.goal(0); dk = ease((f - 12) / 14.) * (1 - .6 * ease((f - hit - 6) / 12.)); s.im = (s.im * (1 - .50 * dk) + s.im * rgb('#ff8a4a') * .34 * dk).astype(f32)
    for n, x, y, h in (('kid', -1.0, -.2, W_), ('haaland', -3.3, 4.3, PI - .5), ('mbappe', -5.4, 5.4, PI + .2)): s.player(n, idle(READY if n == 'kid' else P(FACE, hed=(-16, 0, 0), hL=(.4, .1, -.75), hR=(.4, .1, -.75), gL='open', gR='open'), f + 9 * x), x, y, 0, h, 'shout', wide=1, look=(0, .6))
    pose, x, y, z, h = m.at(df); play(s, m, 'ronaldo', df, 'firm' if f < 26 else 'shout', smear=hit - 2 <= f < hit + 8); foot = lambda q: (lambda S: S.an['R'] + S.Rfoot['R'] @ np.array([0, .12, 0]))(Skel(body, *m.at(q)))
    d_in = lambda q: c + V(.50 * q, .05 * q, .10 * q - .010 * q * q); g = V(0, -2.75, 2.05) - c; b = d_in(df) if df <= 0 else c + g * df / 9.; s.ball(b, f * .25, front=.4 if df >= -.5 else 0.); t = f / 24.
    a = ease((f - 14) / 26.) * (1 - ease((f - hit - 10) / 10.)); q0, zz = cam.project(np.array([(x, y, 0)], float)); sc = cam.f / zz[0]
    if a > .02: L = Cel(W, H); flame_ring(L, q0[0, 0], q0[0, 1], sc * 1.25 * (.5 + .5 * a), sc * .16 * (.5 + .5 * a), sc * .95 * a, t, 5, n=30); s.items.append((float(zz[0]) + 1.0, L.layer()))
    fp_ = [px(cam, foot(q)) for q in np.linspace(df, max(-9, df - (3.4 if df < 1 else 4.5)), 12)]; w = sc * .19 * a
    if w > 4 and f < hit + 12: L = Cel(W, H); flame_stream(L, spl(np.array(fp_), n=6), w, t, 7, smooth=.6); s.items.append((float(cam.cam(foot(df))[2]) + .06, L.layer()))
    im = s.render()
    if df < 0: im = comp.over(im, ribbon(cam, [d_in(q) + V(0, 0, .06 * math.cos(q * 1.4)) for q in np.linspace(df - .25, df - 5.5, 40)], .15, f * .30)); L = Cel(W, H); stars(L, [px(cam, d_in(df - j * .8)) + [22 * math.sin(j * 3), 26 * math.cos(j * 2)] for j in range(6)], 44, f); im = comp.over(im, L.layer())
    fq = px(cam, foot(df)); im = comp.glow(im, fq[0], fq[1], 420, '#ff9a3c', .55 * a); im = put(im, embers(f, 60, 3, wind=(30., -190.), gain=.9 * a)) if a > .05 else im; q = px(cam, c)
    if df > 0: P_ = np.array([px(cam, c + g * v / 9.) for v in np.linspace(df, max(0, df - 5), 9)]); ok = np.abs(P_).max(1) < 6000; L = Cel(W, H); ok.all() and np.hypot(*(P_[0] - P_[-1])) > 60 and flame_stream(L, spl(P_, n=6), sc * .20, t, 9, smooth=.7); im = comp.over(im, L.layer()); im = comp.glow(im, q[0], q[1], 620, '#ffb14a', .7 * math.exp(-(f - hit - 4) * .12))
    if hit <= f < hit + 4: im = burst(gold(im, (f - hit) // 2), q[0], q[1], 180, 110, '#fff7e4' if f > hit else '#1c0d18', f, 14)
    elif f >= hit + 4: im = burst(im, q[0], q[1], 260, 70, '#ffe9b0', f, 10, .8 * math.exp(-(f - hit - 4) * .16))
    return shot_move(im, f, 20 * math.exp(-(f - hit) * .16) if f >= hit else 1.2 + 2.5 * k, 1.05, seed=34)


# ------------------------------------------------------------------ 16  three of them dive.  Nobody gets there
def fireball(t): A, B, N_ = V(-7.4, .6, 1.9), V(0, -2.72, 2.02), V(1.42, -2.95, 1.86); return A * (1 - t / 13.) + B * t / 13. + V(0, .55 * math.sin(PI * t / 13.), .22 * math.sin(PI * t / 13.)) if t < 13 else B * (1 - (t - 13) / 3.) + N_ * (t - 13) / 3. if t < 16 else V(1.40, -2.95, max(.125, 1.86 - .0095 * (t - 19) ** 2 * (t > 19)))
def s_winner(f):
    k = ease((f - 12) / 14.); cam = Camera3D((-9.0, 1.3, 1.10), (0, -.35 - .85 * k, 1.42), 1440 + 200 * k); s = Arena(cam, f + 910, .5 + .5 * ease((f - 15) / 4.), 2.8); hz = f - 16; s.goal(0, (-2.95, 1.86), .95 * math.sin(min(1, hz / 3.) * PI / 2) * math.exp(-max(0, hz - 3) * .06) if hz > 0 else 0)
    D, C_c, L_ = mirror(DIVE), mirror(CROUCH), mirror(LY); u = lerp(f, (0, 0), (4, .10), (14, 1.75), (22, 2.15), (28, 2.2)); jz = lambda a, b, h_: h_ * 4 * max(0, min(1, (f - a) / (b - a))) * (1 - max(0, min(1, (f - a) / (b - a))))
    s.player('kid', seq(f, [(0, READY, 'io'), (4, C_c, 'in'), (11, D, 'io'), (20, L_, 'hold')]), -.9, .2 - u * .72, jz(4, 20, .52), W_, 'shout', wide=1, look=(0, .3))
    for n, x, y0, t0, zh, sp_ in (('haaland', -1.7, 2.5, 2, .80, 1.05), ('mbappe', -2.5, 4.1, 4, .66, 1.15)): g = f - t0; yy = y0 - sp_ * lerp(g, (0, 0), (3, .25), (14, 2.0), (20, 2.4), (28, 2.5)); s.player(n, seq(g, [(0, READYUP, 'io'), (3, P(GATHER), 'out'), (8, FLAT, 'hold'), (14, FLAT, 'io'), (20, BELLY, 'hold')]), x, yy, .05 + jz(t0 + 2, t0 + 20, zh) if g < 20 else 0, PI, 'shout', wide=1); dust(s, x, yy - .5, (g - 19) / 24., 20, 5, 0, .9)
    b = fireball(f); s.ball(b, f * .6, front=.3 if f < 12 else 0); t = f / 24.; tl = [px(cam, fireball(q)) for q in np.linspace(min(f, 16), max(0, min(f, 16) - 7.5), 12)]; sc = float(cam.scale(fireball(min(f, 16)))); L = Cel(W, H)
    if 1 < f < 22: flame_stream(L, spl(np.array(tl), n=6), sc * .21 * (1 - ease((f - 17) / 5.)) + 1, t, 5, smooth=.7); s.items.append((float(cam.cam(b)[2]) + (.05 if f < 14 else -.2), L.layer()))
    im = s.render(); q = px(cam, b); im = comp.glow(im, q[0], q[1], 420, '#ff9a3c', .6 * (1 if f < 22 else math.exp(-(f - 22) * .06))); im = put(im, embers(f, 40, 8, gain=.8))
    if hz >= 0:
        q = px(cam, V(1.42, -2.95, 1.86)); e = math.exp(-hz * .15); im = burst(comp.glow(im, q[0], q[1], 620, '#ffb14a', .7 * e), q[0], q[1], 220, 80, '#ffe9b0', f, 12, .9 * e); L = Cel(W, H); a = max(0, 1 - hz / 24.); r = 120 + 90 * out(hz / 8., 3)
        if a > .05: [flame_stream(L, np.c_[q[0] + r * np.cos(v), q[1] + r * .92 * np.sin(v)], 46 * a, t, 21 + i, smooth=.5) for i, v in enumerate((np.linspace(-1.9, 1.5, 26), np.linspace(1.2, 4.7, 26)))]; im = comp.over(im, L.layer())
    if f >= 21: im = comp.over(im, paper('GOAL!!', f - 21, 270, 58, 335, W / 2 + 30, 240, SUN))
    return shot_move(im, f, 15 * math.exp(-hz * .2) if hz >= 0 else 2, 1.05, seed=35)


# ------------------------------------------------------------------ 17  the celebration
def siu_pose(f, land, run_, y_, x=0.):
    """run, leap, full turn, landing: pose, height and heading around the landing frame"""
    a = land - 20; t = max(0., min(1., (f - a) / 20.)); h = PI - 2 * PI * ease((f - a + 1) / 18.); z = 1.0 * 4 * t * (1 - t)
    if f < a - 4: return run_, z, PI
    return seq(f, [(a - 4, run_, 'io'), (a, P(LANDS, hL=(.3, -.3, -.5), hR=(.3, -.3, -.5)), 'out'), (a + 6, JUMP, 'hold'), (a + 14, JUMP, 'in'), (land, LANDS, 'out'), (land + 5, SIU, 'hold')]) if f <= land + 5 else idle(SIU, f * 2, 1.6), z, h


def shake_in(u, a=15, d=.16): return a * math.exp(-u * d) if u >= 0 else 2


def s_siu(f):
    land = 40; x0 = -8.; y = lerp(f, (0, 4.6), (19, .5), (land, 0), (99, 0)); u = f - land; cam = Camera3D((x0 - .30 + .004 * f, -5.2 + .5 * ease(u / 40.), .78), (x0, 0, 1.30 - .12 * ease((u + 2) / 6.) + .22 * math.sin(min(1, max(0, (f - 20) / 20.)) * PI)), 1560 + 360 * ease((u + 2) / 6.)); s = Arena(cam, f + 960, 1., 3.4); pose, z, h = siu_pose(f, land, sprint((7.2 - y) / 3.1), y); t = f / 24.
    if u >= 0 and u < 20: q, zz = cam.project(np.array([(x0, 0, 0)], float)); sc = cam.f / zz[0]; e = max(0, 1 - u / 20.); L = Cel(W, H); flame_ring(L, q[0, 0], q[0, 1], sc * (.7 + 1.5 * out(u / 12., 3)), sc * (.10 + .20 * out(u / 12., 3)), sc * .62 * e, t, 5, n=34); s.items.append((float(zz[0]) + .8, L.layer()))
    s.player('ronaldo', pose, x0, y, z, h, 'grin' if f < 20 else 'shout'); [dust(s, x0 + o, y, u / 24., 26, 2 + i, 0, 1.) for i, o in enumerate((-.4, .4))]; im = s.render(paper('SIUUU!', u - 1, 470, 88, 445, W / 2, 360, SUN, step=1.6) if u >= 1 else None)
    if u >= 0: im = burst(im, W / 2, H * .55, 760, 60, '#fff6dc', f // 2, 7, .75 * math.exp(-u * .03)); im = ce.bits(im, u, 110, 8, (GOLD, '#fff6e6', '#f0584a', '#ffd05a'))
    if u in (0, 2): im = burst(gold(im, u // 2), W / 2, H * .6, 330, 90, '#fff7e4' if u else '#1c0d18', f, 12)
    return shot_move(im, f, shake_in(u), 1.04, seed=36)


CREW = (('kid', -.72, 1.3, 0), ('haaland', -3.15, .9, 0), ('mbappe', 3.15, .9, 0), ('messi', -1.92, .35, 0), ('vet', 1.88, .45, 0), ('ronaldo', .54, .0, 0))
def s_all(f):
    """even the other side cannot help it"""
    land = 26; x0 = -10.; u = f - land; cam = Camera3D((x0 + .2 - .004 * f, -6.9 + .5 * ease(u / 30.), .70), (x0, 0, 1.40 - .1 * ease((u + 2) / 6.) + .25 * math.sin(min(1, max(0, (f - 6) / 20.)) * PI)), 1440 + 90 * ease((u + 2) / 6.)); s = Arena(cam, f + 1030, 1., 3.4)
    for i, (n, x, y, _k) in enumerate(CREW):
        d = 0 if n == 'ronaldo' else (1 if n in ('messi', 'vet') else 2) * (f < land); pose, z, h = siu_pose(f - d, land, P(LANDS), 0); s.player(n, pose, x0 + x, y, z * (1.5 if n == 'kid' else 1.), h, 'shout' if f > 8 or n in ('ronaldo', 'kid') else 'grin'); dust(s, x0 + x, y, u / 24., 16, i, 0, .9)
    im = s.render(paper('SIUUUUU!', u - 1, 280, 58, 292, W / 2, 246, SUN, step=1.1) if u >= 1 else None)
    if f < 20: a, o = slam(f - 1, 1.8, 5); im = word(im, 'EVERYBODY!', W / 2, 200, 170, '#ffffff', k=a, a=o * (1 - ease((f - 15) / 5.)), rot=3, low='#ffd35a')
    if u >= 0:
        q, zz = cam.project(np.array([(x0, .6, 0)], float)); L = Cel(W, H); shockwave(L, q[0, 0], q[0, 1], min(1, u / 16.), 200, 1700, .13, 40, 3, '#fff6dc', '#7a9a44'); im = comp.over(im, L.layer()) if u < 16 else im; im = burst(im, W / 2, H * .55, 860, 50, '#fff6dc', f // 2, 7, .7 * math.exp(-u * .05)); im = ce.bits(im, u + 9, 130, 8, (GOLD, VIO, LIME, '#fff6e6', '#f0584a'))
    return shot_move(im, f, shake_in(u, 17), 1.04, seed=37)


# ------------------------------------------------------------------ 18  the photograph
TEAM = (('vet', -1.78, .55, P(READYUP, hR=(.42, .16, .74), gR='fist', hL=(.36, .08, -.46), eL=(1, -.55, 0), gL='fist', root=(0, 0, 0), pel=(0, 0, 0), nck=(0, 0, 0), hed=(-2, 0, 0)), 'grin'), ('ronaldo', -.60, .45, CPOSE['ronaldo'], 'grin'), ('mbappe', .60, .45, pl.OWN['mbappe'], 'smile'), ('kid', 1.74, .60, P(HOP, fL=(.12, .02, .043), fR=(.12, -.02, .043), tL=(12, 0, 0), tR=(12, 0, 0)), 'grin'), ('messi', 1.20, -.85, P(POSES['kneel'], pel=(0, 0, 0), wst=(2, 0, 0), cst=(-2, 0, 0), nck=(0, 0, 0), hed=(-3, 0, 0)), 'grin'), ('haaland', -1.18, -1.0, LOTUS, 'calm'))
def group(f):
    x0 = -CX * 0 - 22.; cam = Camera3D((x0, -6.1 + .010 * f, 1.12), (x0 + .02, 0, .98), 1690); s = Arena(cam, f + 1090, 1., 3.2)
    for n, x, y, p, m in TEAM: s.player(n, idle(p, f * 2 + 7 * x), x0 + x, y, 0, PI, m, **(dict(shut=1) if n == 'haaland' and f < 26 else dict(peek=1, look=(0, .3)) if n == 'haaland' else {}))
    s.ball((x0 + .02, -1.25, .125), .4); return ce.bits(s.render(), f + 40, 90, 8, (GOLD, VIO, LIME, '#fff6e6', '#f0584a'))


@functools.lru_cache(1)
def photo(): return group(30)


def s_final(f):
    sh = 30
    if f < sh:
        im = group(f)
        for i, tx in enumerate('321'):
            if 4 + i * 8 <= f < 12 + i * 8: a, o = slam(f - 4 - i * 8, 1.7, 4); im = word(im, tx, W / 2, 190, 230, '#ffffff', k=a, a=o, low='#ffd35a')
        return shot_move(im, f, 1.2, 1.03, seed=38)
    t = f - sh; im = np.zeros((H, W, 3), f32)
    for sd in (0, 1): im = comp.over(im, backing(sd, None, f))
    ph = photo(); k = out((t - 1) / 9., 3); z = .97 - .37 * k; a = -3.2 * k; M_ = cv2.getRotationMatrix2D((W / 2., H / 2.), a, z); M_[:, 2] += (0, 40 * k); b = 26 / z; fr = cv2.warpAffine(np.ones((H, W), f32), M_, (W, H), flags=cv2.INTER_LINEAR); pad = np.array([[-b, -b], [W + b, -b], [W + b, H + b * 1.0], [-b, H + b * 1.0]]); Q = pad @ M_[:, :2].T + M_[:, 2]; c = Cel(W, H); c.fill(Q + [12, 16], INK_, .55); c.fill(Q, '#fffdf6'); im = comp.over(im, c.layer()); im = im * (1 - fr[..., None]) + cv2.warpAffine(ph.astype(f32), M_, (W, H), flags=cv2.INTER_AREA)
    if t < 6: im = im * (1 - .92 * math.exp(-t * .5)) + .92 * math.exp(-t * .5)
    if t >= 8: a, o = slam(t - 8, 1.7, 5); im = word(im, 'LEGENDS', 700, 112, 112, '#fff3c4', INK_, k=a, a=o, at='r', low=GOLD); im = word(im, '2 – 1', W / 2 + 6, 112, 150, '#ffffff', k=a, a=o, low='#ffe9b0'); im = word(im, 'NEXT GEN', 1232, 112, 112, '#efffb8', '#1d1048', k=a, a=o, at='l', low='#9ed62c')
    if t >= 18: a, o = slam(t - 18, 1.6, 5); im = word(im, 'FULL TIME', 640, 1008, 78, PEARL, k=a, a=o)
    if t >= 28: a, o = slam(t - 28, 2.4, 4); im = word(im, 'REMATCH?', 1425, 893, 150, '#ff6a5a', '#fffdf6', 10, k=a, a=o, rot=8, low='#d92a3a')
    im = im * (1 - ease((f - 80) / 9.)); return shot_move(im, f, (7 * math.exp(-(t - 28) * .4) if t >= 28 else 5 * math.exp(-t * .4)), 1.015, seed=39)


# ------------------------------------------------------------------ the running order: name, frames, score shown, lower strip
SHOTS = [('open', 52, None), ('versus', 112, None), ('stare', 34, (0, 0)), ('kick', 28, (0, 0)), ('dash', 36, (0, 0)), ('cross', 32, (0, 0)), ('volley', 38, (0, 0)), ('carried', 62, (0, 0)), ('cel1', 84, (0, 1)), ('sneak', 72, (0, 1)), ('nutmeg', 52, (0, 1)), ('chip', 30, (0, 1)), ('lob', 50, (0, 1)), ('cel2', 68, (1, 1)), ('next', 42, None), ('cannon', 30, (1, 1)), ('wall', 66, (1, 1)), ('feed', 32, (1, 1)), ('bike', 82, (1, 1)), ('winner', 48, (1, 1)), ('siu', 68, (2, 1)), ('all', 56, (2, 1)), ('final', 90, None)]
STRIP = dict(cel1=('HAALAND', 'ICE CANNON  ·  AND THE KEEPER WENT WITH IT', 44, 1), cel2=('MESSI', 'GOLDEN TOUCH  ·  OVER THE SPRING', 26, 0), siu=('RONALDO', 'FIRE IN THE AIR  ·  THE WINNER', 48, 0)); GOALS = dict(carried=(40, (0, 1), 1), lob=(LOB + 4, (1, 1), 0), winner=(18, (2, 1), 0))
START = {}; _n = 0
for _s in SHOTS: START[_s[0]] = _n; _n += _s[1]
N = _n


def picture(name, f):
    sc = next(q for q in SHOTS if q[0] == name)[2]; im = np.asarray(globals()['s_' + name](f), f32)
    if name in STRIP: a, b, t0, sd = STRIP[name]; im = lower(im, a, b, f - t0, sd)
    g = GOALS.get(name); hit = g and f >= g[0]
    if sc: im = bug(im, *(g[1] if hit else sc), t=f - g[0] if hit else 99, up=g[2] if hit else None)
    return comp.to8(comp.finish(im, START[name] + f, bloom=.20, vig=.11, grain=.005, soft=.07), f)


def job(a):
    cv2.setNumThreads(1); t = time.time()
    try: return a, picture(*a), time.time() - t
    except Exception:
        import traceback; return a, traceback.format_exc(), 0


def main():
    from multiprocessing import Pool
    st.sky('sunset'); mode, a = sys.argv[1], sys.argv[2:]; os.makedirs('out/match', exist_ok=True); FF = '.mm/env/bin/ffmpeg'; LEN = {q[0]: q[1] for q in SHOTS}
    if mode == 'list': print(N, '%.1f s' % (N / 24.)); [print('%4d %5.2f  %-9s %d' % (START[q[0]], START[q[0]] / 24., q[0], q[1])) for q in SHOTS]; return
    if mode == 'sheet':
        J = []
        for q in a: n, *r = q.split(':'); r = list(map(int, r)); J += [(n, f) for f in range(*(r if r else (0, LEN[n], 6)))]
        ims = []; t0 = time.time()
        with Pool(4) as p:
            for (n, f), im, t in p.imap(job, J, chunksize=1):
                if isinstance(im, str): print(n, f, im[-700:]); im = np.zeros((H, W, 3), np.uint8)
                q = cv2.resize(im, (640, 360), interpolation=cv2.INTER_AREA); cv2.putText(q, f'{n} {f} {t:.1f}s', (8, 350), 0, .5, (255, 255, 0), 1); ims.append(q)
        while len(ims) % 3: ims.append(ims[0] * 0)
        comp.save('qa/duel/match_%s.jpg' % a[0].split(':')[0], np.vstack([np.hstack(ims[i:i + 3]) for i in range(0, len(ims), 3)]), 86); print(len(J), 'pictures %.0fs' % (time.time() - t0)); return
    if mode == 'render':
        t0 = time.time(); bad = 0
        with Pool(4) as p:
            for n in a or [q[0] for q in SHOTS]:
                pr = subprocess.Popen([FF, '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '12', '-i', '-', '-r', '24', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '10', '-pix_fmt', 'yuv444p', f'out/match/{n}.mkv'], stdin=subprocess.PIPE)
                for _q, im, _t in p.imap(job, [(n, f) for f in range(0, LEN[n], 2)], chunksize=1):
                    if isinstance(im, str): bad += 1; print(n, _q, im[-500:], flush=True); im = np.zeros((H, W, 3), np.uint8)
                    pr.stdin.write(im.tobytes())
                pr.stdin.close(); pr.wait(); print(n, '%.0fs' % (time.time() - t0), flush=True)
        print('failed pictures:', bad, flush=True)
    if mode == 'join':
        out = a[0] if a else 'out/legends_vs_nextgen.mp4'; snd = 'out/match/match.wav'; open('out/match/list.txt', 'w').write(''.join(f"file '{q[0]}.mkv'\n" for q in SHOTS)); has = os.path.exists(snd)
        subprocess.run([FF, '-y', '-v', 'error', '-f', 'concat', '-i', 'out/match/list.txt'] + (['-i', snd, '-c:a', 'aac', '-b:a', '256k', '-ar', '48000'] if has else []) + ['-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-movflags', '+faststart', '-t', '%.3f' % (N / 24.), out], check=True); print(out, '%.1f MB' % (os.path.getsize(out) / 1e6), 'with sound' if has else 'silent')


from duel import likeness                                      # the real faces of the four real players
if __name__ == '__main__':
    from duel import match as me
    me.main()
