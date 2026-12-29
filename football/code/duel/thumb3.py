"""the thumbnails for OLD GEN v NEW GEN:  python -m duel.thumb3 up|wide"""
import sys
import jj
IS_WIDE = 'wide' in sys.argv[1:]; jj.SIZE = (1920, 1080) if IS_WIDE else (1080, 1920)
from duel.short3 import *

GOLD_A, GOLD_B, VIO_A, VIO_B = GOLD, '#f8cb58', '#4327a0', '#5836bd'
PAL = lambda n: dict(mul='#fff6ea', shmul='#cdb0cc')

def half(im, Q, a, b, draw=None):
    """one team's half: its colour, slanted stripes, then its powers; returns the picture and the half's mask"""
    c = Cel(W, H); c.fill(Q, a); c.clip(Q)
    for i in range(-14, 26): x = i * 150; c.fill(np.array([(x, 0), (x + 66, 0), (x - .16 * H, H), (x - .16 * H - 66, H)], float), b)
    if draw: draw(c)
    c.unclip(); m = Cel(W, H); m.fill(Q, '#ffffff'); return comp.over(im, c.layer()), m.layer()[..., 3:]

def fig(n, pose, h, mood, z0, foc, cx, cy, rim='#fff0c0', **ex):
    cam = Camera3D((0, -3.2, z0), (0, 0, z0), foc, cx=cx, cy=cy); F = who(n); F.pose(pose).place(0, 0, 0, h)
    return F.draw(cam, 0, light=(-.5, .7, .45), rim=dict(dir=(.5, .5, -.55), col=rim, thr=.55, amt=0.), pal=PAL(n), expr=dict(mood=mood, **ex))

def ice(c, x0, x1, base, hh, n, sd=5):
    for j in range(n): x = x0 + (x1 - x0) * (j + .5) / n + 26 * h1(sd, j); h = hh * (.55 + .6 * h1(sd + 1, j)); w = 44 + 34 * h1(sd + 2, j); l = (h1(sd + 3, j) - .5) * 180; t = np.array([x + l, base - h]); b0, b1, m0, m1 = np.array([x - w, base]), np.array([x + w, base]), np.array([x - w * 1.15 + l * .6, base - h * .62]), np.array([x + w * 1.1 + l * .6, base - h * .55]); q = np.array([b0, m0, t, m1, b1], float); c.fill(q, '#6cc6ee'); c.fill(np.array([b0, m0, t, np.array([x + w * .2, base])], float), '#e4fbff'); kit.outline(c, q, 5, '#17456e', closed=True, press=.1)

ARMS = P(POSES['contra'], pel=(4, 0, 0), cst=(-4, 0, 0), nck=(0, 0, 0), hed=(0, 0, 0), hL=(.34, .10, -.47), eL=(1, -.55, 0), gL='fist', hR=(.34, .10, -.47), eR=(1, -.55, 0), gR='fist')
DOWN = P(POSES['contra'], pel=(4, 0, 0), cst=(-6, 0, 0), nck=(0, 0, 0), hed=(2, 0, 0), hL=(.10, .10, -.74), hR=(.10, .10, -.74), eL=(1, -.5, 0), eR=(1, -.5, 0), gL='fist', gR='fist')                # arms down, so that every shirt can be seen
HIPR = P(DOWN, hR=(.34, .10, -.47), eR=(1, -.55, 0)); HIPL = P(DOWN, hL=(.34, .10, -.47), eL=(1, -.55, 0))
ROAR = P(ARMS, hL=(.42, .30, .50), hR=(.42, .30, .50), eL=(1, -.2, -.6), eR=(1, -.2, -.6), gL='fist', gR='fist')

def seam(im, a, b): c = Cel(W, H); c.line(np.array([a, b], float), 46, INK_, taper=(0, 0)); c.line(np.array([a, b], float), 20, '#fffdf4', taper=(0, 0)); return comp.over(im, c.layer())

def up():
    a, b = np.array([-40., 1010.]), np.array([W + 40., 850.]); T_ = np.array([(0, 0), (W, 0), b, a], float); B2 = np.array([a, b, (W, H), (0, H)], float); im = np.zeros((H, W, 3), f32)
    im, m = half(im, T_, GOLD_A, GOLD_B, lambda c: [flames(c, np.array([(-90, 1090 + o), (300, 1060 + o), (720, 1030 + o), (1170, 1010 + o)]), h, 1.1, sd, hot=True, lw=2.4) for o, h, sd in ((-40, 900, 3), (40, 640, 8))])
    im, mb = half(im, B2, VIO_A, VIO_B, lambda c: (ice(c, -60, 640, 1960, 1080, 7), [zap(c, (x, 780), (x - 60 + 40 * i, 1800), 17, 31 + i, .8) for i, x in enumerate((640, 800, 960, 1090))]))
    im = comp.over(im, fig('ronaldo', P(HIPR, hed=(2, 0, -8)), PI - .12, 'grin', 1.46, 2950, 340, 610) * m); im = comp.over(im, fig('messi', P(DOWN, hed=(2, 0, 8)), PI + .24, 'grin', 1.36, 3050, 770, 625) * m); im = seam(im, a, b)
    im = comp.over(im, fig('haaland', P(DOWN, hed=(16, 0, 0)), PI - .10, 'grin', 1.55, 2550, 310, 1400, look=(0, .4)) * mb); im = comp.over(im, fig('mbappe', HIPL, PI + .16, 'grin', 1.42, 2750, 790, 1410) * mb)
    im = word(im, 'WHO WINS?', W / 2, 122, 142, '#ffffff', low='#ffd35a'); im = word(im, 'OLD GEN', 50, 905, 150, PEARL, at='l', rot=8, low='#ffd35a'); im = word(im, 'NEW GEN', W / 2, 1790, 190, PEARL, rot=6, low=LON); return word(im, 'VS', 855, 935, 250, '#ffffff', rot=8, low='#ff8a5a')

def wide():
    a, b = np.array([1060., -40.]), np.array([860., H + 40.]); L_ = np.array([(0, 0), a, b, (0, H)], float); R_ = np.array([a, (W, 0), (W, H), b], float); im = np.zeros((H, W, 3), f32)
    im, m = half(im, L_, GOLD_A, GOLD_B, lambda c: [flames(c, np.array([(-90, H + 40 + o), (300, H + 10 + o), (700, H + 10 + o), (1060, H + 40 + o)]), h, 1.1, sd, hot=True, lw=2.4) for o, h, sd in ((-60, 1000, 3), (40, 700, 8))])
    im, mb = half(im, R_, VIO_A, VIO_B, lambda c: (ice(c, 860, 1460, H + 20, 900, 6), [zap(c, (x, -30), (x - 60 + 40 * i, H + 20), 17, 31 + i, .8) for i, x in enumerate((1380, 1560, 1740, 1880))]))
    im = comp.over(im, fig('ronaldo', P(HIPR, hed=(2, 0, -8)), PI - .22, 'grin', 1.40, 2800, 290, 480) * m); im = comp.over(im, fig('messi', P(DOWN, hed=(2, 0, 8)), PI + .24, 'grin', 1.32, 2850, 700, 520) * m)
    im = comp.over(im, fig('haaland', P(DOWN, hed=(16, 0, 0)), PI - .10, 'grin', 1.50, 2550, 1240, 490, look=(0, .4)) * mb); im = comp.over(im, fig('mbappe', HIPL, PI + .16, 'grin', 1.38, 2750, 1665, 520) * mb); im = seam(im, a, b)
    im = word(im, 'OLD GEN', 450, 945, 176, PEARL, rot=5, low='#ffd35a'); im = word(im, 'NEW GEN', 1425, 945, 176, PEARL, rot=5, low=LON); return word(im, 'VS', W / 2 + 22, 170, 215, '#ffffff', rot=5, low='#ff8a5a')

if __name__ == '__main__':
    dst = 'out/oldgen_vs_newgen_' + ('thumbnail_wide' if IS_WIDE else 'thumbnail'); im = wide() if IS_WIDE else up(); q = comp.to8(comp.finish(im, 0, bloom=.14, vig=.06, grain=0., soft=.0), 0); comp.save(dst + '.png', q); st_ = Image.fromarray(q); st_.save(dst + '.jpg', quality=93, subsampling=0)
    s_ = Image.new('RGB', (1000, 960), '#181818'); k = (960, 540) if IS_WIDE else (540, 960); s_.paste(st_.resize(k, Image.LANCZOS), (0, 0)); xy = [(0, 570), (400, 570)] if IS_WIDE else [(570, 30), (570, 430)]
    for (x, y), v in zip(xy, (360, 160)): s_.paste(st_.resize((v, v * H // W) if IS_WIDE else (v * W // H, v), Image.LANCZOS), (x, y))
    s_.save('qa/duel/thumb3_%s.png' % ('wide' if IS_WIDE else 'up')); print(dst, q.shape)
