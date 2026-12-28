"""Two team-mates for number 11, in the same kit.
  fifty()          number 50: broad and muscular, a big spiky orange-blond mane
  twentythree()    number 23: number 11's slim build, a smooth ice-blue bob
python -m duel.mates faces | sheet NAME | team"""
import os, sys, math
os.environ.setdefault('NUMBA_NUM_THREADS', '1'); os.environ.setdefault('OMP_NUM_THREADS', '1')
import numpy as np, cv2
from duel import ace as ac
from duel.ace import *
from duel.ace import _A

KIT = dict(skin='skina', cloth='aceblk', shorts='aceshort', trim='acecream', sock='aceblk', boot='acered', snug=.94)
LINE = ([0, .5, .85, 1.05, 1.30, 1.6, 2.2, PI], [.62, .60, .54, .40, .20, .05, -.16, -.34])
_q = np.random.default_rng(50)

# ---- number 50
add('m50', dict(H=1.86, heads=7.5, mass=1.04, sw=.107, limb=1.09, chest=1.06, waist=.95, neck=1.0, hips=1.0), dict(a=[(-1.0, .15), (-.96, .24), (-.86, .39), (-.72, .52), (-.56, .61), (-.36, .665), (-.12, .69), (.12, .71), (.35, .72), (.6, .69), (.8, .55), (.93, .34), (1.0, .05)], nose=(.110, -.06, -.41, -.47, .16), ear=(.715, .10, -.32, -.10)),
    ('#ffdf9a', '#e8a653', '#b8703a', '#4a2418'), '#a8602c', lambda r: [], KIT, no='50', ink='acecream', cheek=0, brow=.95, browcol='#8a4f26', line=LINE)
ac.KITS['m50'] = '50'; ac.MUSCLE.add('m50')
_ring = lambda n, y, ln, w, up, off=0., lean=.0: [(t, y + .05 * _q.normal(), ln * _q.uniform(.62, 1.30), w * _q.uniform(.75, 1.25), up + .08 * _q.normal(), lean * math.sin(t) + .34 * _q.normal()) for t in (np.arange(n) + off) / n * 2 * PI - PI]
ac.STYLE['m50'] = dict(Y0=.50, TOP=1.56, AX=1.09, FR=1.07, BK=1.18, TUCK=.34, FLECK=1.10, RIM=False, STRANDS=(),
    HEM=([0, .55, .95, 1.25, 1.60, 2.1, PI], [.46, .46, .40, .26, .06, -.18, -.30]),
    FRINGE=[(-1.25, .34, -1.34, -.02, 0), (-1.02, .36, -.96, -.16, .03), (-.80, .28, -.80, .10, .02), (-.58, .32, -.50, .02, .04), (-.36, .24, -.34, .16, .02), (-.14, .34, -.06, -.06, .04), (.12, .24, .12, .15, 0), (.34, .32, .28, .00, -.03), (.58, .26, .56, .14, -.02), (.80, .34, .74, -.04, -.03), (1.04, .30, 1.04, -.14, 0), (1.27, .34, 1.36, .02, 0)],
    REST=[(sg * t, .36, sg * (t + d), e, 0) for sg in (-1, 1) for t, d, e in ((1.46, .05, -.20), (1.70, -.05, -.10), (1.96, .06, -.34), (2.24, -.05, -.24), (2.52, .05, -.46), (2.82, -.04, -.36))] + [(PI, .4, PI - .05, -.52, 0)],
    UPPER=[(sg * t, .36, sg * (t + d), e, 0) for sg in (-1, 1) for t, d, e in ((.30, -.08, .62), (.78, .06, .52), (1.30, -.05, .34), (1.80, .05, .22), (2.30, -.05, .12), (2.80, .05, .04))],
    PARTS=[(t, y, y - .20 - .06 * k, b) for k, (t, y, b) in enumerate(((-.62, 1.22, -.14), (-.52, 1.12, .10), (.10, 1.36, .16), (.24, 1.26, -.10), (.80, 1.10, .12))) ] + [(t, 1.15 + .1 * math.sin(t * 9), .88, .10 * math.cos(t * 7)) for t in (-2.9, -2.3, -1.7, -1.2, 1.3, 1.8, 2.4, 3.0)],
    SPIKES=_ring(14, .24, .34, .34, -.46, .2) + _ring(15, .52, .42, .38, -.08, .5) + _ring(15, .82, .46, .40, .20, .1) + _ring(14, 1.10, .48, .42, .44, .4) + _ring(12, 1.32, .46, .42, .64, .0) + _ring(8, 1.47, .40, .42, .84, .3))

# ---- number 23
add('m23', dict(H=1.77, heads=7.0, mass=.88, sw=.091, limb=.86, chest=.95, waist=.90, neck=.90, hips=.94, foot=.96), dict(a=_A, nose=(.085, -.08, -.39, -.45, .13), ear=(.70, .10, -.32, -.10)),
    ('#ffffff', '#bfe6fb', '#6f9dd0', '#1b2a44'), '#2f78c4', lambda r: [], KIT, no='23', ink='acecream', cheek=0, brow=.55, browcol='#4a86b4', line=LINE)
ac.KITS['m23'] = '23'
def _px(*q): return [((x - 80) / 54., (lambda v: v if v < .4 else .4 + (v - .4) * .95)((82.5 - y) / 54.)) for x, y in q]                    # pixels of the owner's drawing -> head units, eye line at 0


# every lock: left edge, right edge down to the tip, how blue its end gets (below 0: runs out to white); drawn in this order
_LOCKS = [
    (_px((37, 46), (36, 64), (39, 80), (46, 91)), _px((54, 40), (50, 54), (49, 68), (50, 84), (54, 99)), .95),
    (_px((52, 42), (49, 56), (51, 67)), _px((60, 40), (57, 53), (55, 65), (54, 75)), .55),
    (_px((57, 46), (57, 60)), _px((65, 32), (62, 48), (61, 62), (59, 73)), 1.),
    (_px((121, 38), (123, 54), (121, 72), (116, 86)), _px((103, 35), (109, 50), (111, 66), (111, 82), (108, 98)), .90),
    (_px((99, 44), (101, 55), (104, 64)), _px((108, 40), (110, 54), (110, 65), (108, 74)), .65),
    (_px((92, 40), (95, 53), (97, 63)), _px((102, 40), (102, 54), (101, 64), (99.5, 73)), .55),
    (_px((82, 30), (82, 50), (85, 66)), _px((92.5, 34), (94.5, 49), (93.5, 62), (90, 78)), 1.15),
    (_px((64, 30), (61, 45), (62, 58), (68, 72)), _px((71, 34), (69, 50), (74, 66), (82, 83)), .75),
    (_px((67, 28), (64.5, 44), (66, 57), (73, 72)), _px((71, 30), (70, 50), (76, 66), (85, 86)), -.80),
    (_px((70, 22), (68, 38), (71, 55), (78, 71)), _px((84.5, 26), (85.5, 46), (86, 62), (87, 76), (86.5, 88)), .22)]
ac.STYLE['m23'] = dict(Y0=.30, TOP=1.42, AX=.965, FR=.97, BK=1.08, TUCK=.24, SMOOTH=True, FLARE=-.05, RIM=False, STRANDS=(), PARTS=((-1.75, 1.15, .45, -.05), (1.80, 1.15, .45, .05), (2.45, 1.22, .35, .05), (-2.40, 1.22, .30, -.05), (3.05, 1.28, .40, .04)),
    HEM=([0, .55, .85, 1.10, 1.45, 2.1, PI], [.55, .55, .50, .20, -.02, -.22, -.30]), FRINGE=[], UPPER=[], TRACE=_LOCKS,
    REST=[(sg * t, w, sg * (t + d), e, .03 * sg) for sg in (-1, 1) for t, w, d, e in ((1.02, .40, -.10, -.22), (1.32, .46, -.12, -.34), (1.64, .48, -.12, -.30), (1.96, .50, -.10, -.38), (2.30, .50, -.06, -.44), (2.66, .50, -.05, -.50))] + [(PI, .56, PI - .05, -.54, 0)],
    LINES=((1.7, _px((78, 5), (72, 14), (69, 25), (68, 38), (70, 52))), (1.5, _px((78, 5), (88, 14), (95, 25), (100, 36), (103.5, 48))), (1.1, _px((66, 8), (54, 20), (44, 35))), (1.0, _px((104, 14), (115, 30), (121, 44)))),
    SPOTS=(_px((83, 25), (84.5, 33)), _px((76, 27), (76, 32)), _px((104, 24), (106.5, 30))))

SEED.update(m50=50, m23=24); SPECS.update(m50={}, m23={})
def fifty(**sp): return rn.Fig('m50', spec=sp or None, seed=50)
def twentythree(**sp): return rn.Fig('m23', spec=sp or None, seed=24)


ALL = dict(m50=fifty, m23=twentythree, ace=ace)
FISTS = P(POSES['contra'], pel=(-3, 0, 0), cst=(-8, 0, 0), hed=(-1, 0, 0), hL=(.20, .10, -.60), eL=(1, -.55, -.1), gL='fist', hR=(.20, .10, -.60), eR=(1, -.55, -.1), gR='fist', fL=(.17, .03, .043), fR=(.17, -.03, .043))
OWN = dict(m50=FISTS, m23=COOL, ace=COOL)
def _job(a): n, k, kw = a; cv2.setNumThreads(1); return rn.shot(ALL[n](), *k, **kw)


def faces():
    from multiprocessing import Pool
    from duel import mates as me
    J = [(n, ('stand', h, 1.655 * figure_h(n) / 1.87, 3., 4300), dict(w=520, hh=900, expr=dict(mood=m))) for n in ('m50', 'm23') for h, m in ((PI, 'calm'), (PI * 1.2, 'grin'), (PI * .5, 'calm'), (0., 'calm'))]
    J += [('m23', ('stand', h, 1.70, 3., 5200), dict(w=520, hh=900, expr=dict(mood='calm'))) for h in (PI, PI * .88, PI * 1.12, PI * .62)]
    with Pool(4) as p: R = p.map(me._job, J)
    comp.save('qa/duel/mates_faces.jpg', cv2.resize(comp.to8(np.vstack([np.hstack(R[i:i + 4]) for i in (0, 4, 8)]), 0), None, fx=.6, fy=.6, interpolation=cv2.INTER_AREA), 92)


def figure_h(n): return ALL[n]().body['H']


def sheet(n): rn.sheet(ALL[n](), dict(m50='out/number50_sheet.png', m23='out/number23_sheet.png')[n], OWN[n], ('calm', 'firm') if n == 'm50' else ('calm', 'firm'), ('#8fb4d0', '#e0b48c') if n == 'm50' else ('#e6b8a4', '#b4a8cc'), (5300, .05) if n == 'm50' else (6500, 0))


def team(dst='out/team_50_11_23.png'):
    """the three of them on the pitch"""
    cam = Camera3D((-12, -6.2, .72), (-12, 0, 1.02), 2650); s = Arena(cam, 30, .6, 4.2)
    for n, x, y, h, m in (('m50', -13.05, 0, .12, 'calm'), ('ace', -12, -.15, 0, 'calm'), ('m23', -10.98, 0, -.12, 'calm')): s.player(n, OWN[n], x, y, 0, PI + h, m)
    s.ball(np.array([-12.52, -.75, .115]), .5); im = s.render(); comp.save(dst, comp.to8(comp.finish(np.asarray(im, np.float32), 0, bloom=.18, vig=.10, grain=.010, soft=.06), 0))


if __name__ == '__main__':
    from duel import mates as me
    getattr(me, sys.argv[1])(*sys.argv[2:])
