"""Two people for the Haaland Shorts: Joshua Kimmich (1.77 m, 6, light brown hair swept up and across) and a normal person in a hoodie, jeans and trainers.
  dressed('kimmich', 'bayern') -> Fig;  person() -> Fig;  python -m duel.kimmich sheet | faces"""
from duel.clubkits import *
from duel.likeness import *
import os, sys, math, functools, time, cv2, numpy as np
from duel import likeness as lk
from jj.fig_body import Body

# ---- Kimmich: a narrow face, high cheekbones, a straight nose, a thin mouth, short sides under a lifted front
REAL['kimmich'] = dict(
    head=dict(a=[(-1.0, .17), (-.96, .265), (-.86, .385), (-.72, .480), (-.56, .535), (-.36, .572), (-.12, .600), (.12, .608), (.35, .610), (.6, .588), (.8, .49), (.93, .32), (1., .05)], nose=(.125, -.03, -.44, -.50, .215), ear=(.585, .12, -.42, -.09), cheek=.042, socket=.048, p=2.25),
    warp=[(-1., -1.), (-.665, -.622), (-.500, -.425), (0, 0), (.35, .345), (1., .88)], flare=1.18,
    eye=dict(x=.268, w=.76, h=.80, lift=.0, slant=.0, press=.040, slope=.0, iris=.86, lash=.62, flick=.0), brow=[(.098, .100, .016), (.195, .124, .025), (.315, .142, .024), (.410, .130, .017), (.490, .088, .005)], socket=.62,
    nose=dict(bridge=.048, tip=.072, wing=.130, ball=.85), mouth=dict(w=1.10, lift=0., up=.018, lo=.034, corner=-.002, col='#c56f66', k=.48), hollow=.62, chin='round', folds=.5, stubble=.045, soft=True, ruddy=.18)
def hair_kimmich(r):
    """lifted off the forehead and laid to one side; the sides cut short"""
    front = [(t, .585 + .03 * math.cos(t * 1.4), .54 - .17 * abs(t + .05), .24) for t in np.linspace(-.92, .92, 10)]; mid = [(t, .80, .42, .28) for t in np.linspace(-1.15, 1.15, 7)]; top = [(t, .93, .26, .34) for t in np.linspace(0, 2 * PI, 9)[:-1]]
    return lk._spikes(front, r, (-.12, 1.12, .34), (-.20, -.06, -.14), .20, 2) + lk._spikes(mid, r, (-.16, 1., .0), (-.14, -.08, -.08), .22, 1) + lk._spikes(top, r, (-.16, .66, -.20), (-.08, -.08, -.06), .22, 1)


MATS.update(skinki=('#ffe4cb', '#f3c5a2', '#c0866c', '#744b3e'))
add('kimmich', dict(H=1.77, heads=7.4, mass=.96, sw=.099, limb=1.02, chest=.99, waist=.93, neck=1.02, hips=.98), REAL['kimmich']['head'], ('#e2bd90', '#a9794c', '#694730', '#33201a'), '#6b8fa6', hair_kimmich, dict(skin='skinki', cloth='byred', shorts='byred', trim='kitwhite', sock='byred', boot='bootw'),
    no='6', ink='kitwhite', fade=True, browcol='#7a5536', line=([0, .5, .78, .92, 1.10, 1.30, 1.6, 2.2, PI], [.590, .595, .610, .55, .40, .34, .30, .06, -.18]))
fh.HAIR['kimmich'] = ('#e2bd90', '#a9794c', '#694730', '#33201a'); fh._heads['kimmich'] = lk.RealHead(REAL['kimmich']); ar_.SPECS['kimmich'] = dict(club_spec('kimmich', 'bayern')); ar_.SEED['kimmich'] = 6; lk.NAMES['kimmich'] = 'Kimmich'

# ---- the normal person
MATS.update(hdy=('#ffc27a', '#ff8f2e', '#b8522a', '#5a2418'), hdy2=('#ffd9a8', '#ffa552', '#c4622e', '#5a2418'), jean=('#7fa3d8', '#4a6fae', '#2b4274', '#16213f'), snk=('#ffffff', '#f4f0ea', '#b9b4c4', '#6f6a80'), snks=('#ffffff', '#ffffff', '#c9c4d4', '#77728a'), skinpe=('#ffe6cf', '#f4c7a4', '#c18a72', '#744d42'))
class PersonBody(Body):
    """an ordinary hoodie, jeans, trainers; soft round the middle"""
    def _as(self, n0, m): self.c.mat[n0:] = [m.get(q, q) for q in self.c.mat[n0:]]
    def legs(self): keep = self.sp['cloth']; n0 = len(self.c.mat); self.sp['cloth'] = 'jean'; Body.legs(self); self.sp['cloth'] = keep; self._as(n0, dict(sock='snk'))
    def foot(self, s): n0 = len(self.c.mat); Body.foot(self, s); self._as(n0, dict(red='hdy', redshoe='snk', black='snk', white='snks', sock='snk', sole='snks', solew='snks', navy='snk'))
    def collar(self):
        n0 = len(self.c.mat); sk = self.sk; keep = sk.neck; sk.neck = keep - unit(sk.Rc[:, 2]) * .024 * self.H + sk.Rc[:, 1] * .004 * self.H      # the hood lies on the shoulders, below the chin
        try: Body.collar(self)
        finally: sk.neck = keep
        self._as(n0, dict(red='hdy2'))
    def torso(self):
        Body.torso(self); k = self.H / 1.73; sk = self.sk
        def pocket(t, p, q):                                                                   # the pouch on the belly
            d = q - sk.pel; z = d @ sk.Rp[:, 2] / k; x = np.abs(d @ sk.Rp[:, 0]) / k; return (d @ sk.Rp[:, 1] > 0) & (z > .015) & (z < .135) & (x < .115 - .45 * np.maximum(z - .055, 0))
        self.pocket = pocket
        for i in range(len(self.c.name)):
            if self.c.lab[i] == 'torso' and self.c.mat[i] == self.sp['cloth']: self.c.rule[i] = [(pocket, 'hdy2')] + list(self.c.rule[i] or [])


def _tousled(r):
    """an ordinary mop: a fringe that falls both ways, a full crown, some ends that stand up"""
    o = [C(t, .66, L, .30, (dx, dy, .50), (b, -.10, -.14), .24, 0, 3) for t, L, dx, dy, b in ((-1.12, .56, -.34, -.80, .06), (-.78, .58, -.38, -.66, .10), (-.46, .50, -.34, -.52, .12), (-.16, .42, -.30, -.40, .10), (.10, .52, .36, -.46, -.10), (.40, .60, .42, -.56, -.12), (.74, .60, .42, -.68, -.10), (1.10, .56, .34, -.80, -.06))]
    o += lk._spikes([(t, .82, .34, .34) for t in np.linspace(-1.5, 1.5, 9)], r, (.10, .95, .10), (.14, -.26, .06), .30, 1) + lk._spikes([(t, .93, .26, .40) for t in np.linspace(0, 2 * PI, 10)[:-1]], r, (.14, .62, -.10), (.10, -.18, -.04), .30, 1)
    return o + [C(t, .36, .46, .36, (math.sin(t) * .24, -.86, math.cos(t) * .28), (0, 0, 0), .16, r.normal(0, .05), 0) for t in np.linspace(1.35, 2 * PI - 1.35, 11)]


add('person', dict(H=1.75, heads=7.1, mass=1.0, sw=.092, limb=.98, chest=.96, waist=1.04, neck=.92, hips=1.0), dict(a=[(-1.0, .20), (-.96, .30), (-.86, .44), (-.72, .565), (-.56, .645), (-.36, .695), (-.12, .725), (.12, .735), (.35, .74), (.6, .71), (.8, .58), (.93, .36), (1.0, .05)], nose=(.105, -.06, -.40, -.455, .150)),
    ('#a9775a', '#6b4433', '#3f2621', '#1d1110'), '#6b4a30', _tousled, dict(skin='skinpe', cloth='hdy', cuff=None), no='0', ink='hdy', cheek=0, brow=.95, browcol='#4a2f24', line=([0, .5, .85, 1.05, 1.30, 1.6, 2.2, PI], [.62, .60, .52, .36, .10, .02, -.24, -.42]))
SPEC['person'] = dict(top='jacket', hem=.485, collar='hood', bottom='straight', legcut=.075, shoe='hightop', skin='skinpe', cloth='hdy', cuff='hdy2', hair='person'); ar_.SPECS['person'] = {}; ar_.SEED['person'] = 23
_B2 = figure.Body; figure.Body = lambda char, *a, **k: (PersonBody if char == 'person' else _B2)(char, *a, **k)
def person(**sp): return rn.Fig('person', spec=sp or None, seed=23)


CAST = dict(person=lambda: person(), kimmich=lambda: dressed('kimmich', 'bayern'), city=lambda: dressed('haaland', 'city'), bvb=lambda: dressed('haaland', 'bvb'))
def _one(j):
    cv2.setNumThreads(1); j = dict(j); F = CAST[j.pop('n')](); return rn.shot(F, j.pop('pose', 'stand'), j.pop('h', PI), expr=dict(mood=j.pop('mood', 'calm')), **j)
def _all(J):
    from multiprocessing import get_context
    from duel import kimmich as me
    with get_context('fork').Pool(4) as p: return p.map(me._one, J, chunksize=1)


def sheet(*who):
    who = who or tuple(CAST); R = _all([dict(n=n, h=h, w=430, hh=1010, pose=q, mood=m, tz=.98) for n in who for h, q, m in ((PI * 1.06, 'contra', 'calm'), (PI * .5, 'stand', 'calm'), (.12, 'stand', 'calm'))]); comp.save('qa/duel/people.jpg', np.hstack(R) if len(R) < 7 else np.vstack([np.hstack(R[:6]), np.hstack(R[6:])]), 90)


def faces(*who):
    who = who or tuple(CAST); z = dict(person=1.60, kimmich=1.60, city=1.77, bvb=1.77); V = ((PI, 'calm'), (PI * 1.16, 'determined'), (PI * .82, 'shocked'), (PI * .5, 'calm'), (PI * 1.1, 'hurt')); R = _all([dict(n=n, h=h, mood=m, tz=z[n], dist=3., foc=4300, w=460, hh=960) for n in who for h, m in V]); R = [r[190:770] for r in R]
    comp.save('qa/duel/people_faces.jpg', np.vstack([np.hstack(R[i:i + 5]) for i in range(0, len(R), 5)]), 90)


if __name__ == '__main__':
    from duel import kimmich as me
    os.makedirs('qa/duel', exist_ok=True); t0 = time.time() if 'time' in globals() else 0; getattr(me, sys.argv[1])(*sys.argv[2:])
