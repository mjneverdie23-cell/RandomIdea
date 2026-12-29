"""What every squad shares: drawing heads, character sheets and team pictures of a team module (duel.barcha, duel.ubers).
A team module has NUM (names -> number as printed), OUT (folder), RIM (two rim colours), SKY (two background colours) and player(name)."""
import os, importlib, functools
import numpy as np, cv2
from duel import ace as ac
from duel.munchen import rn, comp, rgb, PI
from jj import figure


class _SquadDraw(figure._Draw):
    """kits printed in one piece: where one colour of the shirt meets the next there is no seam, so no pen line (a kit asks for it with `printed`)"""
    def runs(s, c, cls, li, ci, Nn, clean=None):
        if li >= 900 and getattr(s.B, 'printed', None):
            ok = [s.mn.index(q) for q in s.B.printed if q in s.mn]; torso = s.lname.index('torso') if 'torso' in s.lname else -1; H_, W_ = s.lab.shape; sd = []
            for off in (1.6, -1.6): z = (c - [s.box[0], s.box[1]]) * s.g + Nn * off; u, v = np.clip(z[:, 0].astype(int), 0, W_ - 1), np.clip(z[:, 1].astype(int), 0, H_ - 1); sd.append(np.isin(s.mat[v, u], ok) & (s.lab[v, u] == torso))
            cls = np.where(sd[0] & sd[1], 0, cls)
        return super().runs(c, cls, li, ci, Nn, clean)

    def panels(s):
        """the shirt again, in its main cloth from edge to edge, then the other colours on top; they run on sideways only, so a hoop never grows into the next one"""
        if not getattr(s.B, 'printed', None): return super().panels()
        c = s.cel; r = max(31, int(s.g * 50) | 1); mine = set()
        for i, (raw, cl) in s.lpoly.items():
            if not cl: continue
            m = s.lab == i; mat = s.mat
            if s.lname[i] != 'torso':
                v, n_ = np.unique(mat[m], return_counts=True)
                if not len(v) or s.mn[v[n_.argmax()]] not in s.B.printed: continue
                main = s.mn[v[n_.argmax()]]                                                       # a sleeve: whatever most of it is made of
            else: main = s.B.sp['cloth']
            mine.add(i)
            ms = [q for q in np.unique(mat[m])]; keep = c.ctx; keep.save(); c._path([q[0] for q in cl]); keep.set_fill_rule(0); keep.clip(); full = [q[0] for q in cl]
            if main in [s.mn[q] for q in ms]: c.fill(full, s.pal(main)[1]); s.tones(full, main, s.Sp, *s._hd)
            for q in sorted(ms, key=lambda q: s.mn[q] not in s.B.printed):
                mm = m & (mat == q)
                if s.mn[q] == main or mm.sum() < 4: continue
                P_ = s.polys(((cv2.dilate(mm.astype(np.uint8), np.ones((1, r) if s.mn[q] in s.B.printed else (3, 3), np.uint8)) > 0) & (~m | mm)).astype(np.uint8), min_area=3.)
                if not P_: continue
                keep.save(); c._path(P_); keep.set_fill_rule(1); keep.clip(); c._path(P_); c._src(s.pal(s.mn[q])[1], 1.); keep.fill(); s.tones(P_, s.mn[q], s.Sp, *s._hd); keep.restore()
            keep.restore()
        with_ = s.lpoly; s.lpoly = {i: v for i, v in with_.items() if i not in mine}
        try: super().panels()                                                                  # sleeves as before
        finally: s.lpoly = with_


figure._Draw = _SquadDraw


def _job(a): m, n, k, kw = a; cv2.setNumThreads(1); return rn.shot(importlib.import_module(m).player(n), *k, **kw)
def _sheet(a): m, n = a; cv2.setNumThreads(1); M = importlib.import_module(m); rn.sheet(M.player(n), fname(M, n), 'stand', ('calm', 'angry'), M.RIM, face=(4700, .085)); return n
def _one(a): m, n = a; cv2.setNumThreads(1); F = importlib.import_module(m).player(n); return [[rn.shot(F, 'stand', h, 1.04, 6., 2350, w=460, hh=1080, bg=b) for b in ('#000000', '#ffffff')] for h in (PI * .95, 0.)]
def _pool(f, J):
    from multiprocessing import Pool
    from duel import squad as me
    with Pool(4) as p: return p.map(getattr(me, f), J, chunksize=1)


def fname(M, n): return '%s/number%s_sheet.png' % (M.OUT, M.NUM[n].zfill(2))
def order(M): return sorted(M.NUM, key=lambda n: (int(M.NUM[n]), len(M.NUM[n])))                 # 5 before 005
def heads(M, *names):
    """four sides of each head, for checking"""
    names = names or tuple(M.NUM); T = (PI, PI * .80, PI * .5, 0.); A = _pool('_job', [(M.__name__, n, ('stand', h, 1.70, 3., 3000), dict(w=560, hh=1080)) for n in names for h in T]); rows = [np.hstack([im[130:790] for im in A[i * 4:i * 4 + 4]]) for i in range(len(names))]
    comp.save('qa/duel/heads_%s.jpg' % names[0], cv2.resize(comp.to8(np.vstack(rows), 0), None, fx=.75, fy=.75, interpolation=cv2.INTER_AREA), 92)


def body(M, n):
    """four sides of the kit, for checking"""
    comp.save('qa/duel/kit_%s.jpg' % n, comp.to8(np.hstack(_pool('_job', [(M.__name__, n, ('stand', h), dict(w=560)) for h in (PI, PI * .84, PI * .5, 0.)])), 0), 93)


def sheets(M, *names): os.makedirs(M.OUT, exist_ok=True); print('made', _pool('_sheet', [(M.__name__, n) for n in names or M.NUM]))


def team(M):
    """the whole squad, front and back, in rising order of number"""
    sq = order(M); G = -(-len(sq) // 2); A = [[(b, np.clip(1 - (w - b).mean(-1, keepdims=True), 0, 1)) for b, w in q] for q in _pool('_one', [(M.__name__, n) for n in sq])]; os.makedirs(M.OUT, exist_ok=True); st = (3840 - 460) / (G - 1.); y = np.linspace(0, 1, 2160)[:, None, None]
    for k, (name, bg) in enumerate((('team', rgb(M.SKY[0]) * (1 - y) + rgb(M.SKY[1]) * y), ('team_backs', rgb('#d8d2dc') + 0 * y))):
        im = np.broadcast_to(bg, (2160, 3840, 3)).astype(np.float32).copy()
        for i, q in enumerate(A): c, a = q[k]; x, yy = int(round((i % G) * st)), 1080 * (i // G); im[yy:yy + 1080, x:x + 460] = c + im[yy:yy + 1080, x:x + 460] * (1 - a)
        comp.save(M.OUT + '/%s.png' % name, comp.to8(im if not k else cv2.resize(im, (1920, 1080), interpolation=cv2.INTER_AREA), 0))


def main(name, argv): M = importlib.import_module(name); globals()[argv[1]](M, *argv[2:])
