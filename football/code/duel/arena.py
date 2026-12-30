"""ARENA: a small-sided pitch with a goal at each end, two teams in team kits and two keepers, for duel.match.
x runs along the pitch: Next Gen's goal is at x = 0, the Legends' goal at x = -PL; y across, z up, metres.   python -m duel.arena test"""
from duel.goal import *                                        # figures' pitch class, poses, dust, bursts, easing (and the thread settings)
from duel import goal as gl, players as pl, ronaldo as rn
from duel.players import haaland, mbappe, messi, WHO, add, _brushed, C as CLUMP
from jj.fig_body import MATS, Body
from jj import fig_head as fh, fig_pose as fp
from jj.ink import spl
from PIL import Image, ImageDraw, ImageFont
PL, HW, CX = 44., 15., -22.                                    # length, half width, centre spot
FAR = (20.5, 20.5, 6.5, PL + 6.5)                              # where the stands start: +y, -y, +x, -x


@njit(cache=True, fastmath=True)
def _arena(eye, R, fo, cx, cy, W, H, tm, jump, PAL, SHIRT, SKIN, BOARD, sky, PL, HW, D, sun):
    im = np.empty((H, W, 3), np.float32); far = np.zeros((H, W), np.float32); SH, SW = sky.shape[:2]
    for j in range(H):
        for i in range(W):
            a, b = (i - cx) / fo, (j - cy) / fo; dx = R[2, 0] + a * R[0, 0] + b * R[1, 0]; dy = R[2, 1] + a * R[0, 1] + b * R[1, 1]; dz = R[2, 2] + a * R[0, 2] + b * R[1, 2]
            best = 1e9; kind = 0; side = 0
            if dz < -1e-6: best = -eye[2] / dz; kind = 1
            for s in range(4):
                if s == 0: o0, od = eye[1] - D[0], dy
                elif s == 1: o0, od = -eye[1] - D[1], -dy
                elif s == 2: o0, od = eye[0] - D[2], dx
                else: o0, od = -eye[0] - D[3], -dx
                if od < 1e-6: continue
                t = -o0 / od; z = eye[2] + t * dz
                if 0 < t < best and 0 <= z <= 1.1: best, kind, side = t, 2, s
                q = dz - .6 * od
                if abs(q) > 1e-9:
                    t = (1.1 + .6 * o0 - eye[2]) / q; o = o0 + t * od
                    if 0 < t < best and 0 <= o <= 15: best, kind, side = t, 3, s
                t = (16.5 - o0) / od; z = eye[2] + t * dz
                if 0 < t < best and 10.1 <= z <= 13.6: best, kind, side = t, 4, s
                q = dz - .72 * od
                if abs(q) > 1e-9:
                    t = (13.6 + .72 * (o0 - 16.5) - eye[2]) / q; o = o0 + t * od
                    if 0 < t < best and 16.5 <= o <= 30: best, kind, side = t, 5, s
                t = (14 - o0) / od; z = eye[2] + t * dz
                if 0 < t < best and 27 <= z <= 29: best, kind, side = t, 6, s
                if dz > 1e-6:
                    t = (27 - eye[2]) / dz; o = o0 + t * od
                    if 0 < t < best and 14 <= o <= 34: best, kind, side = t, 7, s
            t = best; r0, g0, b0 = 0., 0., 0.
            if kind == 0:
                az = math.atan2(dy, dx) - PI / 2; el = math.atan2(dz, math.hypot(dx, dy)); u = int(SW * .62 + az * 900) % (2 * SW); u = u if u < SW else 2 * SW - 1 - u; v = min(SH - 1, max(0, int(SH - 2 - el * 1300))); im[j, i, 0], im[j, i, 1], im[j, i, 2] = sky[v, u, 0], sky[v, u, 1], sky[v, u, 2]; far[j, i] = 1; continue
            x, y, z = eye[0] + t * dx, eye[1] + t * dy, eye[2] + t * dz
            if kind == 1:
                X = min(-x, PL + x); ay = abs(y); inside = X >= 0 and ay <= HW; e = 1e9
                c = PAL[2] if not inside else PAL[int(math.floor(x / 4.4)) & 1]
                if X >= -.2 and ay <= HW + .2:
                    e = min(abs(ay - HW), abs(X), abs(x + PL / 2), abs(math.hypot(x + PL / 2, y) - 4.5), max(0., math.hypot(x + PL / 2, y) - .09), max(0., math.hypot(X - 6.6, y) - .07), abs(math.hypot(X, ay - HW) - .8))
                    if ay < 8.9: e = min(e, abs(X - 8.6))
                    if X < 8.6: e = min(e, abs(ay - 8.8))
                    if ay < 5.3: e = min(e, abs(X - 3.1))
                    if X < 3.1: e = min(e, abs(ay - 5.2))
                    if X > 8.6: e = min(e, abs(math.hypot(X - 6.6, y) - 3.7))
                aa = max(.012, t / fo * (1 + .35 / max(-dz, .02))); k = min(1., max(0., (.06 - e) / aa + .5)) * min(1., .16 / aa + .35)
                n = (_h2(math.floor(x * 14), math.floor(y * 14), 3) - .5) * .11 * min(1., 7 / t) + (_h2(math.floor(x * 2.2), math.floor(y * 2.2), 5) - .5) * .035
                ed = (y - (sun + .20 * (x + 22))) / max(.05, t / fo * 2); sh = min(1., max(0., ed)); sr, sg, sb = 1 - .46 * sh, 1 - .38 * sh, 1 - .10 * sh
                r0, g0, b0 = [(c[q] * (1 + n) * (1 - k) + PAL[3, q] * k) for q in range(3)]; r0 *= sr; g0 *= sg; b0 *= sb
            elif kind in (3, 5):
                l = x if side < 2 else y; o = (y if side == 0 else -y if side == 1 else x if side == 2 else -x) - D[side]; o = o if kind == 3 else o - 16.5; s = o / .85; r = math.floor(s); fr = s - r; ll = l / .62 + .5 * (int(r) & 1); c = math.floor(ll); fl = ll - c - .5; sd = side * 7 + kind; h1, h2, h3 = _h2(r, c, sd), _h2(r, c, sd + 50), _h2(r, c, sd + 90); px = fo / t * .62
                m = (l + 700) % 13.
                if m < 1.0: k = .82 if fr < .5 else 1.; r0, g0, b0 = PAL[6, 0] * k, PAL[6, 1] * k, PAL[6, 2] * k
                else:
                    S_ = SHIRT[int(h2 * 9.99)]; K_ = SKIN[int(h3 * 3.99)]; v = fr * 1.3 - jump * .34 * max(0., math.sin(tm * 11 + h1 * 6.283)); r0, g0, b0 = PAL[5] if fr < .25 else PAL[4]
                    if h1 < .93:
                        if (fl / .20) ** 2 + ((v - .78) / .21) ** 2 < 1:
                            r0, g0, b0 = K_
                            if v > .84: r0, g0, b0 = .20 + .25 * h2, .13 + .16 * h2, .13 + .08 * h2
                        elif abs(fl) < .37 and v < .60: q = .80 if fl > .12 else 1.; r0, g0, b0 = S_[0] * q, S_[1] * q, S_[2] * q
                        elif jump > .3 and h3 < .7 and .27 < abs(fl) < .39 and v < 1.12: r0, g0, b0 = K_
                    k = min(1., max(0., (px - 2.5) / 5)); w = .62 * h1 + .2; r0 = r0 * k + (1 - k) * (PAL[4, 0] * (1 - w) * .8 + S_[0] * w); g0 = g0 * k + (1 - k) * (PAL[4, 1] * (1 - w) * .8 + S_[1] * w); b0 = b0 * k + (1 - k) * (PAL[4, 2] * (1 - w) * .8 + S_[2] * w)
                lit = (.90 if kind == 3 else .82) * (1. if side != 2 else .92)
                r0 *= lit * 1.03; g0 *= lit * .94; b0 *= lit * 1.04
            elif kind == 2:
                l = x if side < 2 else y; q = (l + 900 + z * .8) / 5.; B_ = BOARD[int(math.floor(q)) % 6]; d = 1. if (q - math.floor(q)) < .8 else .82; r0, g0, b0 = B_[0] * d, B_[1] * d, B_[2] * d
                if z > 1.0 or z < .08: r0, g0, b0 = .16, .13, .20
            else: r0, g0, b0 = PAL[8] if kind == 4 else PAL[7]
            if kind > 1:
                k = 1 - math.exp(-t / 420.); r0 += (PAL[9, 0] - r0) * k; g0 += (PAL[9, 1] - g0) * k; b0 += (PAL[9, 2] - b0) * k; far[j, i] = 1
            im[j, i, 0], im[j, i, 1], im[j, i, 2] = r0, g0, b0
    return im, far


@njit(cache=True, fastmath=True)
def _h2(a, b, c):
    n = (int(a) * 374761393 + int(b) * 668265263 + int(c) * 2147483647) & 0xffffffff; n = ((n ^ (n >> 13)) * 1274126177) & 0xffffffff; return ((n ^ (n >> 16)) & 0xffffff) / 16777216.


SHIRT2 = C_('#e9e2d4', '#e9e2d4', '#c9474c', '#5a4a9a', '#5a4a9a', '#33406e', '#e0b050', '#6b4a5a', '#b9c6de', '#3f7f6c'); BOARD2 = C_('#5b34b5', '#f2ebdc', '#e6ad3e', '#2b2350', '#f2ebdc', '#1f6b63')


class Arena(Pitch):
    """duel.goal's pitch with this ground, and a goal at either end"""
    def __init__(s, cam, f, jump=0., dof=2.6, sun=9., flip=False):
        """flip: the whole arena turned half round, so a shot written as an attack on x = 0 is an attack on the Legends' goal"""
        M = np.diag([-1., -1., 1.]) if flip else np.eye(3); s.sd = np.array([.95, .55]) * (-1 if flip else 1); eye = M @ np.asarray(cam.eye, float) + ([-PL, 0, 0] if flip else [0, 0, 0]); R = np.ascontiguousarray(np.asarray(cam.R, float) @ M)
        s.cam, s.f = cam, f; im, far = _arena(eye, R, cam.f, cam.cx, cam.cy, W, H, f / 24., jump, PAL, SHIRT2, SKIN, BOARD2, st.sky('sunset'), PL, HW, FAR, sun); k = cv2.GaussianBlur(far, (0, 0), 1.2)[..., None]; s.im = (im * (1 - k) + cv2.GaussianBlur(im, (0, 0), dof) * k).astype(f32); s.items = []; s.mask = np.zeros((H, W), np.uint8)

    def goal(s, end=0, hit=None, amt=0.):
        """end 0: Next Gen's goal (x = 0), end 1: the Legends' (x = -PL)"""
        if end == 0: return super().goal(hit, amt)
        c = s.cam; keep = c.eye, c.R; M = np.diag([-1., 1., 1.])                                # the same goal, mirrored to the other end
        try: c.eye, c.R = M @ (np.asarray(keep[0]) + [PL, 0, 0]), keep[1] @ M; super().goal(hit, amt)
        finally: c.eye, c.R = keep

    def seg(s, a, b, r):
        """shadow of one limb, thrown the way the sun points"""
        g = s.sd; A, B = [np.array([p[0] + g[0] * p[2], p[1] + g[1] * p[2], .0]) for p in (a, b)]; q = s.cam.clip_seg(A, B)
        if q is None or np.abs(q).max() > 9000: return
        w = float(s.cam.scale((A + B) / 2)) * r * 1.1; cv2.line(s.mask, tuple(int(v * 8) for v in q[0]), tuple(int(v * 8) for v in q[1]), 255, max(1, int(w)), cv2.LINE_AA, 3)

    def player(s, n, pose, x, y, z=0., h=0., mood='firm', wind=None, **k):
        F = who(n); wind and F.blow(*wind); return s.fighter(F, pose, x, y, z, h, mood, **k)

    def ghost(s, col, a=.5):
        """turn the last figure into a flat coloured after-image"""
        z, L = s.items[-1]; s.items[-1] = (z + .05, np.concatenate([L[..., 3:] * rgb(col), L[..., 3:]], -1).astype(f32) * a)

    def ground(s, c, a=1.):
        """marks on the grass, under every shadow"""
        s.im = comp.over(s.im.astype(f32), c.layer() * a)

    def layer(s, L, x, y, dz=0.): s.items.append((float(s.cam.cam(V(x, y, .9))[2]) - dz, L))    # any drawing, sorted by where it stands


# ---- the teams
MATS.update(kitpearl=('#ffffff', '#f7f1e6', '#c9b7cc', '#a99ab4'), kitaur=('#fff0a8', '#f0b429', '#a86a22', '#5a3812'), kitviolet=('#9a76f2', '#5b34b5', '#321c74', '#1d1048'), kitlime=('#efffa0', '#b9ee3a', '#6c9a2c', '#38521c'), kitnight=('#5a4c86', '#2b2350', '#17122e', '#0c091a'), kitcoral=('#ffc08a', '#f2743c', '#a23c30', '#58201e'), kitmint=('#c4fff0', '#3fd0b4', '#1f7f80', '#0f4450'), bootw=('#ffffff', '#f3efe8', '#b0a8bc', '#5f566c'), skinv=('#f3cdae', '#d99f7c', '#9c6452', '#5d3630'), skink=('#ffdcc0', '#eeb692', '#b0765e', '#683f34'))
LEG = dict(cloth='kitpearl', shorts='kitpearl', trim='kitaur', sock='kitpearl', stripe=None); GEN = dict(cloth='kitviolet', shorts='kitnight', trim='kitlime', sock='kitviolet', stripe=None)
for n_, k_ in dict(ronaldo='kitaur', messi='kitaur', haaland='kitlime', mbappe='kitlime').items(): WHO[n_]['ink'] = k_


def _spiky(r):
    """a young keeper's hair: short at the sides, a tall ragged front"""
    o = [CLUMP(t, y, L, w, (dx, 1., dz), (.0, .05, -.05), .24, r.normal(0, .08), 2) for t, y, L, w, dx, dz in ((-.85, .56, .42, .34, -.35, .25), (-.50, .61, .60, .36, -.20, .40), (-.16, .63, .74, .38, -.02, .46), (.18, .63, .70, .38, .16, .42), (.52, .61, .56, .36, .32, .34), (.86, .56, .38, .32, .45, .20))]
    return o + [CLUMP(t, .84, .46 + .16 * r.random(), .40, (math.sin(t) * .5, .9, math.cos(t) * .5 - .1), (0, 0, 0), .24, r.normal(0, .08), 1) for t in np.linspace(0, 2 * PI, 10)[:-1] + .2] + [CLUMP(t, .48, .26, .36, (math.sin(t) * .5, .3, math.cos(t) * .4), (0, 0, 0), .2, 0, 0) for t in np.linspace(1.7, 2 * PI - 1.7, 7)]


_a = [(-1.0, .17), (-.96, .27), (-.86, .41), (-.72, .53), (-.56, .61), (-.36, .66), (-.12, .69), (.12, .705), (.35, .71), (.6, .68), (.8, .55), (.93, .34), (1.0, .05)]
add('vet', dict(H=1.88, heads=7.5, mass=1.08, sw=.108, limb=1.10, chest=1.08, waist=1.04, neck=1.08, hips=1.0), dict(a=_a, nose=(.150, -.05, -.43, -.50, .200)), ('#ffffff', '#d6d2dc', '#9a93a8', '#5c5668'), '#5a7a8a', _brushed, dict(skin='skinv', cloth='kitcoral', shorts='kitnight', trim='kitaur', sock='kitcoral', boot='bootw', long=1, glove='kitpearl', kit=1),
    no='1', ink='kitpearl', beard='#b9b4c2', bulk=1.1, brow=1.5, browcol='#8a8496', line=([0, .5, .85, 1.05, 1.30, 1.6, 2.2, PI], [.62, .60, .54, .34, .04, -.02, -.24, -.40]))
add('kid', dict(H=1.90, heads=7.7, mass=.94, sw=.101, limb=1.0, chest=1.0, waist=.92, neck=1.0, hips=.98), dict(a=[(-1.0, .14), (-.96, .22), (-.86, .36), (-.72, .49), (-.56, .585), (-.36, .645), (-.12, .69), (.12, .71), (.35, .715), (.6, .685), (.8, .555), (.93, .345), (1.0, .05)], nose=(.115, -.07, -.40, -.465, .160)), ('#ffb8d4', '#f0567f', '#a52c62', '#541636'), '#3f8f7c', _spiky, dict(skin='skink', cloth='kitmint', shorts='kitnight', trim='kitlime', sock='kitmint', boot='bootw', long=1, glove='kitlime', kit=1),
    no='1', ink='kitnight', fade=True, brow=.9, browcol='#8a2450', line=([0, .5, .85, 1.05, 1.30, 1.6, 2.2, PI], [.58, .57, .52, .40, .33, .30, .08, -.15]))
SPECS = dict(ronaldo=LEG, messi=dict(LEG, boot='kitaur'), haaland=dict(GEN, boot='kitlime', snug=.86), mbappe=dict(GEN, boot='kitaur'), vet={}, kid={}); SEED = dict(ronaldo=7, haaland=11, mbappe=5, messi=13, vet=17, kid=19)


def who(n): return rn.Fig(n, spec=dict(SPECS[n]) or None, seed=SEED[n])


# ---- funnier faces: wide = shock, peek = -1 / 1 opens only that eye
def _wide(cel, H_, e, s, ink, *a, **k):
    if H_.facing(.325 * e, 0.) < .08: return
    t = np.linspace(0, 2 * PI, 26)[:-1]; P_ = H_.P(np.c_[.325 * e + .165 * np.cos(t), .012 + .128 * np.sin(t)], .010); cel.fill(P_, '#fffaf2'); q = H_.P(np.c_[(.325 + .0) * e + .036 * np.cos(t) + _wide.look[0] * .06, .008 + .042 * np.sin(t) + _wide.look[1] * .05], .012); cel.fill(q, ink); cel.line(P_, max(1.1, s * .034), ink, taper=(0, 0), closed=True)


_marks1 = fh.face_marks
def _faces(cel, H_, char, s, li, lf, ink, skin, hi, pal, expr, sd):
    keep = fh.eye, fh.eye_sharp
    if expr.get('wide'): _wide.look = expr.get('look', (0, 0)); fh.eye = fh.eye_sharp = _wide
    elif expr.get('peek'):
        rn._shut.brow = rgb(WHO.get(char, {}).get('browcol', fh.HAIR[char][3])); pk = expr['peek']
        fh.eye, fh.eye_sharp = [lambda c, H2, e, *a, _f=q, **k: _f(c, H2, e, *a, **k) if e == pk else rn._shut(c, H2, e, *a, **k) for q in keep]
    try: _marks1(cel, H_, char, s, li, lf, ink, skin, hi, pal, expr, sd)
    finally: fh.eye, fh.eye_sharp = keep


fh.face_marks = _faces


# ---- far away a head is five shapes: outline, hair, face, beard, bun
_draw2 = fh.draw
def _small(char, hi, roi, D):
    x0, y0, x1, y1 = roi; s = hi['s']
    if s >= 7.5: return _draw2(char, hi, roi, D)
    H_ = hi['H'] = fh.posed(char, hi); c = Cel(x1 - x0, y1 - y0, x0, y0, ss=2); pal = D.pal; o = H_.P3(np.array([[0, .02, 0.]]))[0]; fw = H_.R @ np.array([0, 0, 1.]); t = np.linspace(0, 2 * PI, 22)[:-1]; el = lambda cx, cy, rx, ry: np.c_[o[0] + (cx + rx * np.cos(t)) * s, o[1] - (cy + ry * np.sin(t)) * s]
    sk = rgb(MATS[D.B.sp['skin']][1]) * pal.mul + pal.add; me = WHO.get(char, {}); hc = rgb(fh.HAIR[char][1]) if char in fh.HAIR else rgb('#3a2a28'); hc = hc * pal.mul + pal.add
    if me.get('bun'): q = H_.P3(np.array([[0, .83, -.88]]))[0]; c.fill(np.c_[q[0] + .42 * s * np.cos(t), q[1] + .42 * s * np.sin(t)], D.ink); c.fill(np.c_[q[0] + .30 * s * np.cos(t), q[1] + .30 * s * np.sin(t)], hc)
    c.fill(el(0, 0, .86, 1.16), D.ink); c.fill(el(0, 0, .72, 1.02), hc)
    if fw[2] > -.35: k = min(1., (fw[2] + .35) / .8); c.fill(el(fw[0] * .34, -.20, .60 * k, .74), sk); me.get('beard') and c.fill(el(fw[0] * .36, -.66, .52 * k, .36), rgb(me['beard']) * pal.mul + pal.add)
    return c.rgba()


fh.draw = _small


def test():
    """line-up in kits, faces, and the whole arena"""
    from multiprocessing import Pool
    with Pool(4) as p: R = p.map(_t, range(8))
    R = [cv2.resize(q, (960, 540), interpolation=cv2.INTER_AREA) for q in R]; comp.save('qa/duel/arena.jpg', np.vstack([np.hstack(R[i:i + 2]) for i in range(0, 8, 2)]), 90)


def _t(i):
    cv2.setNumThreads(1); t0 = time.time(); T = [('messi', -.9), ('ronaldo', 0.), ('vet', 1.0), ('haaland', 0), ('mbappe', 0), ('kid', 0)]
    if i < 2:
        L = (('vet', 'messi', 'ronaldo'), ('haaland', 'mbappe', 'kid'))[i]; cam = Camera3D((CX, -5.6, .75), (CX, 0, 1.02), 1700); s = Arena(cam, 9, .6, 4.); s.goal(0); s.goal(1)
        for k, n in enumerate(L): s.player(n, dict(vet=READY, kid=READY).get(n, pl.OWN.get(n)), CX + (k - 1) * 1.35, 0, 0, PI, dict(vet='firm', kid='grin').get(n, 'grin'))
    elif i < 5:
        L = (('vet', 'kid'), ('haaland', 'ronaldo'), ('messi', 'mbappe'))[i - 2]; cam = Camera3D((CX, -3.2, 1.62), (CX, 0, 1.60), 3000); s = Arena(cam, 9, .6, 6.); ex = [[dict(mood='shout', wide=1), dict(mood='shout', wide=1)], [dict(mood='calm', peek=1, look=(1, 0)), dict(mood='smile')], [dict(mood='grin'), dict(mood='shout', wide=1)]][i - 2]
        for k, n in enumerate(L): s.player(n, 'stand', CX + (k - .5) * .9, 0, 0, PI + (.3 if k == 0 else -.3), **ex[k])
    else:
        cam = [Camera3D((CX, -31, 15.), (CX, 1.5, 0), 1180), Camera3D((CX, -21, 5.), (CX, 1., 1.2), 1000), Camera3D((-13, -3.2, 1.7), (-PL, .4, 1.), 1500)][i - 5]; s = Arena(cam, 9, .5, 2.); s.goal(0); s.goal(1)
        for n, x, y, h in (('vet', -PL + .8, 0, E_), ('messi', CX - 1.2, 0, E_), ('ronaldo', CX - 5, 4, E_), ('mbappe', CX + 1.2, 0, W_), ('haaland', CX + 5, -4, W_), ('kid', -.8, 0, W_)): s.player(n, READY if n in ('vet', 'kid') else 'contra', x, y, 0, h)
        s.ball((CX, 0, .125), .5)
    im = s.render(); print(i, '%.1fs' % (time.time() - t0), flush=True); return comp.to8(comp.finish(np.asarray(im, np.float32), 0, bloom=.18, vig=.10, grain=.004, soft=.06), 0)


if __name__ == '__main__':
    from duel import arena as me, likeness
    st.sky('sunset'); me.test()
