"""LOOPER: the frame of a looping upright Short: word times, camera tracks, takes with whip turns between them, a hand that reaches for something, pointers and signs (from haaland1 and haaland2).
A film makes one Film, its Tracks and a picture(f), and calls film.run(picture).   Used by duel.ronaldo1 and duel.messi1."""
import sys, os
if 'tall' not in sys.argv: sys.argv.append('tall')
import json
from duel.haaland1 import *
from duel import haaland1 as h1, haaland2 as h2
from duel.haaland2 import arrow, smear, NIGHT
from duel.kimmich import person
from duel.match import move, FACE, GUARD
from duel.short3 import gk, pop
from duel.moves import READYUP, B0
from duel.goal import READY, dust
from jj.fig_pose import P, mirror, seq, Skel, sprint, walk, idle, mix_pose
RED, INK_, YEL, BLUE, E_, W_, PI, sm = h2.RED, h1.INK_, h1.YEL, '#2f8cff', h1.E_, h1.W_, math.pi, h1.sm
hit_ = h2.hit_


class Film:
    """script: [(second, 'text with *key words')]; once out/<name>/voice.json is there, the voice decides the timing"""
    def __init__(s, name, script, end):
        s.DIR = f'out/{name}'; p = f'{s.DIR}/voice.json'
        if os.path.exists(p): d = json.load(open(p)); s.WORDS, s.END = [tuple(w) for w in d['words']], d['end']
        else:
            s.WORDS, s.END = [], end
            for (t, q), nx in zip(script, [q[0] for q in script[1:]] + [end - .1]):
                ws = q.split(); L = np.array([len(w.strip('*.,?:')) + 2.5 + 3 * (w[-1] in '.,?:') for w in ws]); c = np.r_[0, np.cumsum(L)] / L.sum() * min(nx - t - .15, .042 * L.sum()); s.WORDS += [(t + a, t + b, w.lstrip('*'), w[0] == '*') for w, a, b in zip(ws, c[:-1], c[1:])]
        s.N = int(round(s.END * 24)); h1.WORDS, h1.END = s.WORDS, s.END + 1; h1.CHUNKS = h1._chunks(); n = sum(map(len, h1.CHUNKS)); h1.CHUNKS += [list(s.WORDS[n:])] if n < len(s.WORDS) else []; s.cuts = []

    def said(s, w, k=0): return [a for a, _b, q, _c in s.WORDS if q.strip('.,?:').lower() == w][k]
    def at(s, w, k=0, d=0.): return int(round((s.said(w, k) + d) * 24))

    def takes(s, *T):
        """T = (first picture, Track, shift): the clock of a take is f - shift; a whip turn hides the step from one to the next unless it is listed as 'cut'"""
        s.T = T; s.cuts = [t[0] for t in T[1:] if len(t) < 4]

    def where(s, f): i = max(0, sum(f >= t[0] for t in s.T) - 1); return i, f - s.T[i][2]

    def look(s, f):
        i, g = s.where(f); yaw = 0.
        for c in s.cuts:
            e = f - c
            if -5 < e < 0: yaw = -math.radians(40) * ((e + 5) / 5.) ** 2
            if 0 <= e < 6: yaw = math.radians(40) * (1 - e / 6.) ** 2
        return s.T[i][1].cam(g, yaw)

    def smear(s, im, f, cam):
        for c in s.cuts:
            e = f - c
            if -5 <= e < 7: a, b = s.look(max(f - .5, c) if e >= 0 else f - .5)[0], s.look(f + .5 if e >= 0 else min(f + .5, c - .01))[0]; P_ = cam.eye + cam.R[2] * 16; im = smear(im, (px(b, P_) - px(a, P_)) * 1.1)
        return im

    def pan(s, S, f):
        """motion blur of the ground and stands"""
        if not any(-1 <= f - t[0] < 1 for t in s.T) and .5 < f < s.N - .5: h1.look = s.look; pan(S, f)

    def run(s, picture, marks=()):
        def _pic(f):
            cv2.setNumThreads(1)
            try: return f, comp.to8(comp.finish(np.asarray(picture(f), f32), f, bloom=.20, vig=.11, grain=.004, soft=.07), f)
            except Exception: import traceback; return f, traceback.format_exc()
        if 'words' in sys.argv: print('\n'.join(f'{q[0]:6.2f} {q[1]:6.2f} {q[2]}' for q in s.WORDS)); print({k: round(v / 24., 2) for k, v in marks}, 'length', s.END); return
        os.makedirs(s.DIR, exist_ok=True); global PIC; PIC = _pic; h2._pic, h2.DIR, h2.END, h2.N = pic, s.DIR, s.END, s.N; h2.main()


PIC = None
def pic(f): return PIC(f)


class Track:
    """keys: (second, anchor, target offset, compass, height, distance, lens, tilt, focus, aperture).  Compass: 0 = the camera stands on the +x side and looks back, 90 = on the +y side.  anchors and focus: name -> function of the clock -> point"""
    def __init__(s, K, anchors, focus=None, seed=1, calm=1.):
        K = [list(k) for k in K]; s.A = anchors; s.F = dict(anchors, **(focus or {})); s.names = list(anchors); s.seed, s.calm = seed, calm
        for i in range(1, len(K)):
            if K[i][0] < K[i - 1][0] + .06: print(f'camera: move {i} at {K[i][0]:.2f} s pushed'); K[i][0] = K[i - 1][0] + .06
        s.K, s.t = K, np.array([k[0] * 24. for k in K]); s.c = Pchip(s.t, np.array([[*[k[1] == n for n in s.names], *k[2], k[3], k[4], math.log(k[5]), math.log(k[6]), k[7], k[9]] for k in K], float))

    def cam(s, g, yaw=0.):
        g_ = float(np.clip(g, s.t[0], s.t[-1])); v = s.c(g_); n = len(s.names); tg = sum(w * np.asarray(s.A[q](g), float) for w, q in zip(v[:n], s.names) if abs(w) > 1e-6); x, y, z, az, el, d, fo, roll, ap = v[n:]; j = lambda a, q: q * s.calm * (math.sin(g * .071 + a) + .6 * math.sin(g * .163 + 2 * a)); tg = tg + [x, y, z]
        az, el = math.radians(az + j(s.seed, .25)), math.radians(el + j(s.seed + 1, .18)); eye = tg + math.exp(d) * np.array([math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), math.sin(el)]); eye[2] = max(.12, eye[2])
        if yaw: w = tg - eye; c_, s_ = math.cos(yaw), math.sin(yaw); tg = eye + [w[0] * c_ - w[1] * s_, w[0] * s_ + w[1] * c_, w[2]]
        cam = Camera3D(eye, tg, math.exp(fo), roll=roll); i = int(np.clip(np.searchsorted(s.t, g_, 'right') - 1, 0, len(s.K) - 2)); e = sm(s.t[i], s.t[i + 1], g_); dist = lambda q: max(.5, float(cam.cam(np.asarray(s.F[q](g), float) + ([0, 0, 1.3] if q in s.A else [0, 0, 0]))[2])); return cam, 1 / ((1 - e) / dist(s.K[i][8]) + e / dist(s.K[i + 1][8])), ap


def reach(F, pose, x, y, z, h, **to):
    """bends the arms so that a wrist lies on a point of the world:  reach(F, pose, x, y, z, h, R=(..))"""
    c, s_ = math.cos(h), math.sin(h)
    for _ in range(5):
        k = Skel(F.body, pose, x, y, z, h); q = {}
        for a, p in to.items(): L = np.linalg.norm(k.el[a] - k.sh[a]) + np.linalg.norm(k.wr[a] - k.el[a]); d = (np.asarray(p, float) - k.sh[a]) / L; q['h' + a] = ((d[0] * c + d[1] * s_) * (1 if a == 'R' else -1), -d[0] * s_ + d[1] * c, d[2])
        pose = P(pose, **q)
    return pose


_sky1, _SK = h2.st.sky, {}
def _sky(kind):
    """the sky picture goes round the stadium and its two ends meet exactly where a camera looks along -x: paint the join over"""
    im = _sky1(kind); k = id(im)
    if k not in _SK:
        o = im.copy(); SW = im.shape[1]; fold = lambda u: (lambda v: np.where(v < SW, v, 2 * SW - 1 - v))(np.asarray(u, int) % (2 * SW)); t = np.arange(0, 760); uL, uR = int(SW * .62 + PI / 2 * 900), int(SW * .62 - 1.5 * PI * 900); w = np.clip((760 - t) / 380., 0, 1)[None, :, None]; a, b = fold(uR + t), fold(uL + t); o[:, a] = im[:, b] * w + im[:, a] * (1 - w); _SK[k] = (im, o.astype(im.dtype))
    return _SK[k][1]
h2.st.sky = _sky


def grade_night(s): s.im = (s.im * np.array([.50, .58, .82], f32) + np.array([.010, .012, .035], f32)).astype(f32)


def near(cam, x, y, r=.5): return math.hypot(cam.eye[0] - x, cam.eye[1] - y) > r


def bar(im, x0, y, w, h, u, col, back='#1d2446'):
    """a bar that fills up"""
    c = Cel(W, H); b = lambda a0, a1, e: np.array([(a0 - e, y - h / 2 - e), (a1 + e, y - h / 2 - e), (a1 + e, y + h / 2 + e), (a0 - e, y + h / 2 + e)]); c.fill(b(x0, x0 + w, 16), INK_); c.fill(b(x0, x0 + w, 8), '#ffffff'); c.fill(b(x0, x0 + w, 0), back)
    if u > .01: c.fill(b(x0, x0 + w * u, 0), col); c.fill(np.array([(x0, y - h / 2), (x0 + w * u, y - h / 2), (x0 + w * u, y - h / 2 + h * .28), (x0, y - h / 2 + h * .28)]), '#ffffff', .30)
    return comp.over(im, c.layer())
