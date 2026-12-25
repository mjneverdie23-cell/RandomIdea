"""The stage: a tidal flat, a skin of still water under a very large sky.  Everything that stands on it is mirrored.
Sc(cam, f).add(layer, x, y) ... .render() -> RGB.  Also the two fighters and the sound rings."""
import numpy as np, cv2, math, os
from jj import W, H, comp, world_sky
from jj.paint import rgb, f32
from jj.ink import Cel, spl
from jj.figure import Fig, P, MATS, POSES, mix_pose, seq
from jj.cam import Camera3D
from . import paper as pp
from .paper import V, unit

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
MATS['rust'] = ('#f08a52', '#c4532c', '#7c2a1e', '#451512'); MATS['moss'] = ('#9db08a', '#4f6a52', '#2a3f38', '#14211f')
SKW, SKH = 3200, 1300
_sky = {}


def sky(kind):
    if kind not in _sky:
        p = f'{ROOT}/cache/duel_sky_{kind}_1.npy'
        if not os.path.exists(p):
            im = world_sky.sky_plate(kind, SKW, SKH, hz=SKH, seed=5).img.astype(np.float16); t = p + '.%d.npy' % os.getpid(); np.save(t, im); os.replace(t, p)
        _sky[kind] = np.load(p).astype(f32)
    return _sky[kind]


def corin(): return Fig('crowd', spec=dict(hem=.27, cloth='moss', collar='stand', bottom='slim', legcut=.06, shoe='dress', haircol=['#d8894a', '#9a4a22', '#5a2614', '#2a100a']), body=dict(H=1.88, heads=7.6, sw=.099), seed=2)


def tamsin(): return Fig('crowdf', spec=dict(cloth='rust', top='jacket', hem=.43, bottom='baggy', legcut=.12, shoe='ankle', collar='stand', haircol=['#7fa0a8', '#33505c', '#1a2c36', '#0c161c']), body=dict(H=1.66), seed=5)


LOOK = dict(
    sunset=dict(pal=dict(mul='#fbe3d6', shmul='#c9a6cc'), rim=dict(dir=(.5, .5, -.55), col='#ffc074', thr=.5, amt=.85), light=(-.5, .7, .45), sun=(-.35, -.55, .75), lit=(1., .965, .92), shade=(.70, .53, .68), deep='#4a3560', fade=(rgb('#f2a98a').astype(float), 14, 120)),
    night=dict(pal=dict(mul='#9aa6d6', shmul='#5a5aa0'), rim=dict(dir=(-.6, .6, -.45), col='#ffb050', thr=.62, amt=.9), light=(-.55, .7, .40), sun=(.45, -.4, .8), lit=(.60, .64, .92), shade=(.30, .29, .58), deep='#0c1030', fade=(rgb('#2c2658').astype(float), 24, 160)))


class Sc:
    def __init__(s, cam, f, look='sunset', ox=0., skz=1., dark=0.):
        s.cam, s.f, s.look, s.ox, s.skz, s.dark = cam, f, look, ox, skz, dark; s.L = LOOK[look]; d = cam.R[2]; s.hz = cam.cy + cam.f * d[2] / math.hypot(d[0], d[1]); s.items = []; s.over = []

    def gy(s, x, y): return float(s.cam.project(np.array([[x, y, 0.]]))[0][0, 1])

    def add(s, layer, x=0., y=0., yg=None): s.items.append((layer, s.gy(x, y) if yg is None else yg)); return s

    def mesh(s, mesh, x, y, lw=3., roi=None, **k):
        c = Cel(W, H, 0, 0, ss=2 if roi is None else roi); pp.paint(c, mesh, s.cam, sun=k.pop('sun', s.L['sun']), lw=lw, lit=k.pop('lit', s.L['lit']), shade=k.pop('shade', s.L['shade']), fade=k.pop('fade', s.L['fade']), **k); return s.add(c.layer(), x, y)

    def _plate(s, Y, X):
        """sky colour for sample rows Y measured as height above the horizon (px)"""
        def g(kind): return cv2.remap(sky(kind), ((X - W / 2) / s.skz + SKW * .62 + s.ox).astype(f32), (SKH - 2 - Y / s.skz).astype(f32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)
        if s.look == 'night' and s.dark < 1: return g('sunset') * (1 - s.dark) + g('night') * s.dark
        return g(s.look)

    def render(s, glints=1., rip=1.):
        f = s.f; hz = s.hz; y, x = np.mgrid[0:H, 0:W].astype(f32); im = s._plate(np.maximum(hz - y, 0), x); y0 = int(np.clip(math.floor(hz), 0, H))
        if y0 < H:
            d = np.maximum(y[y0:] - hz, 1.); X = x[y0:]; z = 900. / (d + 6); t = f / 24.
            n = np.sin(z * 2.1 + 1.6 * np.sin(X / (1.7 * d + 60) + t * .9) + t * 2.2) + .6 * np.sin(z * 5.3 - X / (.8 * d + 40) + t * 3.1) + .5 * np.sin(d * .11 + 2.2 * np.sin(X / 210. - t) - t * 4.)
            dx = n * (1.2 + d * .020) * rip; dy = n * (.6 + d * .012) * rip
            R = s._plate(d + dy, X + dx); A = np.zeros((H, W, 4), f32)
            for lay, yg in s.items:
                if yg > H + 900 or yg < 0: continue
                fl = cv2.warpAffine(lay, np.float32([[1, 0, 0], [0, -1, 2 * yg]]), (W, H), flags=cv2.INTER_LINEAR); fl[:max(0, int(min(yg, H)))] = 0; A = fl + A * (1 - fl[..., 3:])
            a = cv2.remap(A, (X + dx).astype(f32), (y[y0:] + dy).astype(f32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); R = R * (1 - a[..., 3:]) + a[..., :3]
            k = np.clip(d / 620., 0, 1)[..., None] ** .8; dp = rgb(s.L['deep']); R = R * (.90 - .16 * k) * np.array([.97, .97, 1.], f32); R = R * (1 - .42 * k) + dp * .42 * k; im = im.astype(f32); im[y0:] = R
            if glints: s._glints(im, y0, glints)
        for lay, _ in s.items: im = comp.over(im, lay)
        for lay in s.over: im = comp.over(im, lay)
        return im

    def _glints(s, im, y0, amt):
        r = np.random.default_rng(4); c = Cel(W, H); hz = s.hz; cx = float(s.cam.eye[0]) * s.cam.R[0, 0] + float(s.cam.eye[1]) * s.cam.R[0, 1]; hi = '#ffe2b8' if s.look == 'sunset' or s.dark < .5 else '#8c95dc'; lo = s.L['deep']
        for i in range(120):
            z = 2.2 * 1.045 ** r.uniform(0, 96); wx = r.uniform(-14, 14) + r.normal(0, .3); span = W / 2 / s.cam.f * z * 1.4; per = 2 * span + 4; wx = ((wx - cx * 1. + per / 2) % per) - per / 2 + .05 * math.sin(s.f * .1 + i)
            px = W / 2 + wx * s.cam.f / z; py = hz + s.cam.eye[2] * s.cam.f / z
            if py > H + 5: continue
            L = r.uniform(.25, 1.1) * s.cam.f / z; w = min(1 + 9. / z, 5) * r.uniform(.5, 1.2); c.line(np.array([(px - L / 2, py), (px, py + w * .3), (px + L / 2, py - w * .1)]), w, hi if r.random() < .62 else lo, taper=(.5, .5), alpha=.5 * amt, seed=i)
        lay = c.layer(); lay[:y0] = 0; im[:] = comp.over(im, lay)

    # ---- things on the water
    def rings(s, x, y, t, n=3, r=1.6, amt=1., col=None):
        """ripples spreading from a point; t in seconds"""
        if t < 0: return s
        c = Cel(W, H)
        for i in range(n):
            u = t - i * .16
            if u <= 0: continue
            rr = r * (1 - math.exp(-1.7 * u)) * (1 - .18 * i); al = max(0., 1 - u / 1.5) * amt
            if al <= .03: continue
            a = np.linspace(0, 2 * math.pi, 60); q, z = s.cam.project(np.stack([x + rr * np.cos(a), y + rr * np.sin(a), 0 * a], -1))
            if z.min() < .3: continue
            w = np.clip(.045 * s.cam.f / max(z.mean(), .5), .8, 7) * (1 - .5 * u / 1.5); c.line(q, w, col or ('#ffeccd' if s.look == 'sunset' else '#b9c4ff'), taper=(.1, .1), alpha=.75 * al, seed=i); c.line(q + [0, w * 1.1], w * .7, s.L['deep'], taper=(.1, .1), alpha=.5 * al, seed=i + 9)
        s.water = getattr(s, 'water', []) + [c.layer()]; s.items.insert(0, (s.water[-1], -1)); return s

    def splash(s, x, y, t, size=1., n=26, seed=0, dirx=0.):
        """crown of water; t in seconds since the hit"""
        if t < 0 or t > 1.1: return s
        r = np.random.default_rng(seed); c = Cel(W, H); a_ = '#fff4e2' if s.look == 'sunset' else '#cfd8ff'; b_ = '#c793b0' if s.look == 'sunset' else '#5a64b0'; k_ = np.linspace(0, 6.283, 9)[:-1]
        for i in range(n):                                                                    # thrown tongues that thin out and break into drops
            a = r.uniform(0, 2 * math.pi); v = r.uniform(2.2, 6.2) * size ** .6 * r.uniform(.6, 1.); vr = r.uniform(.6, 2.2) * size ** .7; dx = dirx * r.uniform(.4, 1.); T = lambda u: (x + (math.cos(a) * vr * 1.2 + dx) * u, y + math.sin(a) * vr * u, max(0., v * u - 6.2 * u * u))
            if t > .06 and v * t - 6.2 * t * t <= 0: continue
            tail = min(t, .09 + .05 * r.random()); q, z = s.cam.project(np.array([T(t - tail * j / 6.) for j in range(7)]))
            if z.min() < .3: continue
            m = s.cam.f / z.mean(); w = r.uniform(.020, .050) * size ** .5 * m * max(.3, 1 - .9 * t); c.line(q + [w * .3, w * .4], w * 1.15, b_, taper=(.12, .85), press=.05, seed=i); c.line(q, w, a_, taper=(.12, .85), press=.05, seed=i)
            for j in range(2 if t > .1 else 0): g = q[0] + (q[0] - q[2]) * (.5 + .7 * j) + r.normal(0, w, 2); h = w * r.uniform(.22, .5); c.fill(np.c_[g[0] + np.cos(k_) * h, g[1] + np.sin(k_) * h * 1.2], a_)
        q, z = s.cam.project(np.array([(x, y, 0.)])); m = s.cam.f / max(z[0], .3); g = 1 - math.exp(-7 * t); al = max(0., 1 - t / .5)
        if al > 0:                                                                            # foam skirt
            a = np.linspace(0, 6.283, 40); j = 1 + .16 * np.sin(a * 7 + seed) + .10 * np.sin(a * 13 + 2 * seed); rx = m * .75 * size * g; ry = rx * max(.10, s.cam.eye[2] / max(z[0], 1.) * .8); up = -m * .38 * size * math.sin(min(1, t / .3) * math.pi) * np.maximum(0, np.sin(a)) * (1 + .5 * np.sin(a * 9 + seed)); c.fill(np.c_[q[0, 0] + np.cos(a) * rx * j, q[0, 1] - np.sin(a) * ry * j + up], a_, .85 * al)
        return s.add(c.layer(), x, y)

    # ---- fighters
    def fighter(s, F, who, f, pose=None, x=None, y=None, z=0., heading=0., expr=None, smear=None, bell=None, bellk=1.05, wind=None, pal=None, rim=None, ribbons=True, wt=1., under=True, bow=True):
        if pose is not None: F.pose(pose).place(x, y, z, heading)
        else: F.at(f)
        F.blow(*(wind or (.5, .1, 0))); L = s.L; pal = dict(L['pal'], **(pal or {})); lay = F.draw(s.cam, f, light=L['light'], rim=rim or L['rim'], pal=pal, expr=expr or dict(mood='firm'), weight=wt); sc = float(s.cam.scale(F.sk.pel)); lw = np.clip(sc * .008, 1., 5.); back = Cel(W, H); front = Cel(W, H); kw = dict(sun=L['sun'], lit=L['lit'], shade=L['shade'])
        if who == 'tamsin':
            if bow:
                h = F.sk.head if hasattr(F.sk, 'head') else F.sk.neck + V(0, 0, .2); d = V(-math.sin(F.heading), math.cos(F.heading), 0); o = np.asarray(h) - d * .10 + V(0, 0, .10); B = []
                for q in (-1, 1): B += [pp.tri((0, 0, 0), (q * .30, -.05, .20), (q * .24, -.03, -.02), c=pp.CREAM, b=pp.CREAM), pp.tri((0, 0, 0), (q * .24, -.03, -.02), (q * .17, -.05, -.22), c='#f3d9c0', b='#f3d9c0'), pp.tri((0, .0, .02), (q * .11, -.04, .32), (q * .20, -.05, .15), c=pp.RUST, b=pp.RUST)]
                pp.paint(back, pp.move(B, pp.rz(F.heading), o, .92), s.cam, lw=lw, **kw)
            if ribbons:
                d = V(-math.sin(F.heading), math.cos(F.heading), 0); w = np.asarray(wind or (.5, .1, 0), float); vel = np.zeros(3) if F.fn is None else (F.skel(f).pel - F.skel(f - 2).pel) * 5.
                for q in (0, 1):
                    p = np.asarray(F.sk.pel) - d * .11 + V(0, 0, .02 - .05 * q); g = unit(w * 1.3 - vel * .5 - d * .5 + V(0, 0, -.55)); R = [p]
                    for i in range(1, 9): R.append(R[-1] + (g + V(0, 0, .55 * math.sin(f * .42 - i * .8 + q * 1.4)) + np.cross(g, pp.UP) * .35 * math.sin(f * .3 - i * .6 + q)) * .125)
                    R = np.array(R); wd = np.linspace(.035, .055, 9)[:, None] * V(0, .25, 1.); M = [(np.array([R[i] - wd[i], R[i + 1] - wd[i + 1], R[i + 1] + wd[i + 1], R[i] + wd[i]]), pp.RUST if i == 6 else pp.CREAM, '#f0d2b8') for i in range(8)]; pp.paint(back, M, s.cam, lw=lw * .7, **kw)
            lay = comp_over4(back.layer(), lay)
        if bell is not None and who == 'corin':
            o = np.asarray(F.info['hands3']['R']); M = pp.bell(o, bell, bellk); pp.paint(front, M, s.cam, lw=lw, **dict(kw, shade=(.85, .72, .62), lit=(1., 1., 1.))); lay = comp_over4(lay, front.layer())
        if smear is not None: lay = comp_over4(smear, lay)
        return s.add(lay, F.x, F.y)


def comp_over4(a, b):
    """premultiplied b over a"""
    return b + a * (1 - b[..., 3:])


def ring3(cam, c, r, nrm=(0, 0, 1), w=.05, n=80, seed=0, gaps=.0, ticks=0, a0=0.):
    """polygons of one drawn sound ring in space (thick-thin, broken), with short tuning marks"""
    nrm = unit(np.asarray(nrm, float)); u = unit(np.cross(nrm, V(.31, .2, .93) if abs(nrm[2]) < .9 else V(1, 0, 0))); v = np.cross(nrm, u); rr = np.random.default_rng(seed); a = np.linspace(0, 2 * math.pi, n + 1); k = .55 + .45 * np.sin(a * 2 + rr.uniform(0, 6)) * np.sin(a * 3 + rr.uniform(0, 6)); out = []
    e = np.outer(np.cos(a + a0), u) + np.outer(np.sin(a + a0), v); I = c + e * r; O = c + e * (r + w * (.35 + k))[:, None] if np.ndim(k) else c + e * (r + w)
    qi, zi = cam.project(I); qo, zo = cam.project(O); ph = rr.uniform(0, 6)
    for i in range(n):
        if zi[i] < .3 or zi[i + 1] < .3 or (gaps and math.sin(a[i] * 5 + ph) < -1 + gaps * 2): continue
        out.append(np.array([qi[i], qi[i + 1], qo[i + 1], qo[i]]))
    for i in range(ticks):
        t = i * 2 * math.pi / ticks + a0; d = math.cos(t) * u + math.sin(t) * v; L = (.05 if i % 4 else .12) * r; s = np.cross(nrm, d) * w * .35; q, z = cam.project(np.array([c + d * (r - L) - s, c + d * (r - L) + s, c + d * r + s, c + d * r - s]))
        if z.min() > .3: out.append(q)
    return out


def light(im, polys, col='#ffc64a', core='#fff6d8', amt=1., reach=(5, 26)):
    """polygons of light over the picture: white-gold core, coloured bloom"""
    if not len(polys) or amt <= 0: return im
    c = Cel(W, H, ss=1); [c.fill(p, '#ffffff') for p in polys]; m = c.layer()[..., 3]; q = cv2.resize(m, (W // 4, H // 4), interpolation=cv2.INTER_AREA); g = sum(k * cv2.GaussianBlur(q, (0, 0), r) for k, r in ((1.1, reach[0] / 2.), (1.2, reach[1] / 2.))); g = cv2.resize(g, (W, H))[..., None]; col = rgb(col)
    im = 1 - (1 - np.clip(im, 0, 1.2)) * (1 - np.clip(col * g * amt, 0, .95)); a = (m * min(amt, 1.))[..., None]; return im * (1 - a) + rgb(core) * 1.08 * a


def lanterns(sc, P, on, k=1., f=0):
    """paper lanterns hanging from the antlers; on[i] 0..1 -> adds the mesh, returns halo centres"""
    M = []; hal = []
    for i, p in enumerate(P):
        o = on[i]; w = .10 * math.sin(f * .12 + i * 1.7); c = p + V(w * k, 0, -.42 * k); q = '#ffdf8e' if o > .5 else '#c9b8a8'; e = '#ff9a3c' if o > .5 else '#8a7a86'
        M += pp.loft([c + V(0, 0, .26) * k, c + V(0, 0, .13) * k, c - V(0, 0, .13) * k, c - V(0, 0, .26) * k], [.09 * k, .19 * k, .19 * k, .09 * k], [q, e, q, e, q, e], n=6); M.append((np.array([p, p + V(.02, 0, 0) * k, c + V(.02, 0, .26 * k), c + V(0, 0, .26 * k)]), pp.INK, pp.INK)); hal.append((c, o))
    return M, hal


def halo(im, cam, hal, amt=1., col='#ff9d3a'):
    for c, o in hal:
        if o <= .02: continue
        q, z = cam.project(c[None]); q = q[0]
        if z[0] < .5: continue
        r = .95 * cam.f / z[0]; im = comp.glow(im, q[0], q[1], r * 2.6, col, .50 * o * amt); im = comp.glow(im, q[0], q[1], r * .8, '#fff0b8', .75 * o * amt)
    return im
