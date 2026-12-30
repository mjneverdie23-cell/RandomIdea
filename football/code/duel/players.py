"""More footballers in the duel's style, beside duel.ronaldo:  haaland()  mbappe()  messi()  -> Fig.
Plain kits of our own colours: a number, no badge, sponsor or maker's mark.
  python -m duel.players test | faces | sheet NAME | lineup"""
import os, sys, math
os.environ.setdefault('NUMBA_NUM_THREADS', '1'); os.environ.setdefault('OMP_NUM_THREADS', '1')
import numpy as np, cv2
from jj import W, H, comp, kit, fig_head as fh, fig_pose as fp
from jj.fig_body import MATS, SPEC
from jj.figure import Fig, P, POSES
from jj.paint import rgb
from jj.ink import Cel
from jj.cam import Camera3D
from duel import ronaldo as rn
from duel.ronaldo import WHO, shot, ronaldo, POWER, KICK
PI = math.pi; C = fh.C
MATS.update(skinh=('#ffe9d6', '#f6cdb0', '#c98d7a', '#7a4a42'), skinm=('#d09a6c', '#a56b46', '#6d3f2e', '#36201c'), skinl=('#fde0c0', '#edbd96', '#b57c64', '#6c4238'),
            kitsky=('#c4e6fb', '#7fc0ea', '#4a7fb8', '#27466f'), kitink=('#4a4a5e', '#23232f', '#14141c', '#0a0a10'), kitdeep=('#4f68b4', '#27408c', '#16234f', '#0c1430'), bootg=('#d9ffb0', '#a6e04a', '#5f9434', '#33521f'), booty=('#fff0a0', '#f5cf3c', '#b0862a', '#5f4516'), bootp=('#ffc0d8', '#f0709c', '#a63c70', '#5a1f40'))
_base = dict(top='jacket', hem=.455, collar='low', bottom='straight', legcut=.05, shoe='dress', cuff=None)


def add(name, body, prop, hair, iris, gen, spec, **who):
    SPEC[name] = dict(_base, hair=name, **spec); fp.CHAR_BODY[name] = body; fh.PROP[name] = prop; fh.HAIR[name] = hair; fh.IRIS[name] = iris; fh.GEN[name] = gen; WHO[name] = who


# ---- Erling Haaland: very tall, heavy shoulders, long jaw, fair hair pulled back and tied
def _tied(r): return []


BUN = np.array([0, .83, -.88]); _AX = np.array([.70, .76, .86]); _C0 = np.array([0, .24, 0])


def _bun(char, hi, roi, D, L):
    """combed back from the whole hairline into a band, and wrapped into a bun; loose ends stick out of it"""
    x0, y0, x1, y1 = roi; H_ = hi['H']; s = hi['s']; pal = D.pal; hc = [rgb(c) for c in fh.HAIR[char]]; hl, hb, hs, hk = hc[0] * pal.litmul + pal.add, hc[1] * pal.mul + pal.add, hc[2] * pal.shmul + pal.add * .6, hc[3]
    lw = min(D.wo, max(1., s * .10)); ld = np.array([D.lc[0], -D.lc[1]]); ld = ld / (np.hypot(*ld) + 1e-6); on = lambda q: _C0 + (q - _C0) / np.linalg.norm((q - _C0) / _AX, axis=-1, keepdims=True); base = on(BUN)
    c = Cel(x1 - x0, y1 - y0, x0, y0, ss=2); line = fh.hairline(char)
    if s > 9:
        for i, t in enumerate(np.linspace(-PI, PI, 34)[:-1]):
            y = line(t) + (.05 if i % 2 else .11); r = float(np.interp(y, H_.yy, H_.A)); p0 = np.array([math.sin(t) * r, y, math.cos(t) * float(np.interp(y, H_.yy, H_.F if math.cos(t) > 0 else H_.B))]); u = np.linspace(0, 1 if i % 3 else .7, 22)[:, None]; Q = on(p0 * (1 - u) + base * u + [0, .35, 0] * u * (1 - u)) * 1.045
            n = (Q - _C0) / _AX ** 2; vis = ((n / np.linalg.norm(n, axis=1, keepdims=True)) @ H_.R.T)[:, 2] > .10
            for a, b in fh._runs(vis, 5): c.line(H_.P3(Q[a:b]), lw * (.62 if i % 2 else .42), hs if i % 3 else hk, taper=(.15, .5), press=.2)
        for t0, t1, y in ((-.95, .75, .80),):                                                   # one sheen across the comb
            t = np.linspace(t0, t1, 16); z = .025 * np.abs((t * 5) % 1. * 2 - 1); A, d = fh.surf(H_, t, y + z, .05); B, _ = fh.surf(H_, t, y - .075 - z, .05)
            if (d > .15).all() and s > 13: c.fill(np.vstack([A, B[::-1]]), hl, .55)
    head = c.rgba(); L = head * L[..., 3:] + L * (1 - head[..., 3:] * (L[..., 3:] > 0))
    g = Cel(x1 - x0, y1 - y0, x0, y0, ss=2); q, e = H_.P3(BUN), H_.P3(base); R = .335 * s; dn = q - e; dn = dn / (np.hypot(*dn) + 1e-6); nn = np.array([-dn[1], dn[0]])
    a = np.linspace(0, 2 * PI, 40)[:-1]; blob = np.c_[np.cos(a), np.sin(a)] * (R * (1 + .045 * np.sin(a * 3 + .6) + .03 * np.sin(a * 5)))[:, None] + q; Dv = H_.R @ np.array([0, .25, -1.]); dv = np.array([Dv[0], -Dv[1]])
    for k, (an, ln) in enumerate(((-.70, .55), (.15, .95), (.85, .60))):                       # ends that escaped the wrap
        ca, sa = math.cos(an), math.sin(an); v = dv + .55 * dn; v = v / (np.hypot(*v) + 1e-6); v = np.array([v[0] * ca - v[1] * sa, v[0] * sa + v[1] * ca]); m = np.array([-v[1], v[0]]); P_ = kit.spike(q + v * R * .55 - m * R * .30, q + v * (R + ln * R), q + v * R * .55 + m * R * .30, .12, .05, n=9); kit.outline(g, P_, lw * .9, D.ink, seed=k); g.fill(P_, hb if k != 1 else hs)
    band = np.array([e + nn * R * .62 - dn * .02 * s, e + nn * R * .52 + dn * .12 * s, e - nn * R * .52 + dn * .12 * s, e - nn * R * .62 - dn * .02 * s]); kit.outline(g, band, lw * .8, D.ink); g.fill(band, rgb('#27408c'))
    kit.outline(g, blob, lw * .92, D.ink, seed=5); g.fill(blob, hs); g.clip(blob); g.fill(blob + ld * R * .42, hb)
    for k, (r_, a0, a1) in enumerate(((.80, .3, 2.7), (.62, 2.2, 5.0), (.42, 4.2, 7.2), (.22, .5, 3.4))): t = np.linspace(a0, a1, 14); g.line(np.c_[np.cos(t), np.sin(t) * .86] * (R * r_ * np.linspace(1.08, .82, 14))[:, None] + q, lw * .55, hk, taper=(.3, .4))
    if s > 13: t = np.linspace(3.5, 4.6, 9); g.line(np.c_[np.cos(t), np.sin(t)] * R * .70 + q, R * .13, hl, taper=(.4, .4))
    g.unclip(); B = g.rgba(); return B + L * (1 - B[..., 3:]) if float(H_.depth(BUN)) > .05 else L + B * (1 - L[..., 3:])


_draw1 = fh.draw
fh.draw = lambda char, hi, roi, D: (lambda L: _bun(char, hi, roi, D, L) if WHO.get(char, {}).get('bun') else L)(_draw1(char, hi, roi, D))


add('haaland', dict(H=1.95, heads=7.9, mass=1.08, sw=.110, limb=1.12, chest=1.10, waist=.97, neck=1.04, hips=1.0),
    dict(a=[(-1.0, .20), (-.96, .30), (-.86, .43), (-.72, .54), (-.56, .605), (-.36, .635), (-.12, .655), (.12, .675), (.35, .685), (.6, .655), (.8, .53), (.93, .33), (1.0, .05)], nose=(.125, -.05, -.43, -.49, .185)),
    ('#fff3c4', '#edcd80', '#b98f4c', '#6a4a22'), '#6a93a8', _tied, dict(skin='skinh', cloth='kitsky', shorts='kitwhite', trim='kitdeep', sock='kitsky', boot='bootg'),
    no='9', ink='kitdeep', bun=True, clean=True, browcol='#a97c40', brow=.95, line=([0, .45, .80, 1.05, 1.30, 1.6, 2.2, PI], [.655, .64, .56, .40, .20, .10, -.16, -.30]))


# ---- Kylian Mbappe: lean sprinter, round skull, hair cut to the skin with a sharp line
def _buzz(r): return [C(t, y, .09, .20, (math.sin(t) * .5, .85, math.cos(t) * .5), (0, 0, 0), .3, 0, 1) for y, n, q in ((.80, 9, 0), (.95, 6, .3)) for t in np.linspace(0, 2 * PI, n + 1)[:-1] + q]


add('mbappe', dict(H=1.78, heads=7.5, mass=.98, sw=.103, limb=1.07, chest=1.02, waist=.92, neck=1.08, hips=1.0),
    dict(a=[(-1.0, .14), (-.96, .23), (-.86, .38), (-.72, .515), (-.56, .61), (-.36, .67), (-.12, .705), (.12, .72), (.35, .725), (.6, .695), (.8, .565), (.93, .35), (1.0, .05)], nose=(.150, -.08, -.40, -.465, .150)),
    ('#5a4a48', '#241b1e', '#141013', '#080607'), '#3a2218', _buzz, dict(skin='skinm', cloth='kitdeep', shorts='kitwhite', trim='kitred', sock='kitred', boot='booty'),
    no='10', ink='kitwhite', fade=True, cheek=0, brow=.85, line=([0, .5, .74, .86, 1.10, 1.35, 1.6, 2.2, PI], [.555, .555, .545, .40, .34, .32, .30, .10, -.12]))


# ---- Lionel Messi: compact, brown hair brushed across, a full reddish beard
def _brushed(r):
    """thick hair: a deep swept front, a full crown, weight over the ears and at the nape"""
    o = [C(t, y, L, w, (dx, dy, dz), (.10, -.20, -.10), .28, .09, 2) for t, y, L, w, dx, dy, dz in ((-1.02, .52, .44, .42, -.50, .50, .0), (-.72, .59, .56, .46, -.05, .85, .16), (-.38, .63, .66, .50, .32, .86, .20), (-.02, .64, .70, .52, .55, .76, .22), (.34, .63, .64, .50, .72, .56, .18), (.68, .59, .44, .46, .62, .30, .08), (1.00, .52, .30, .42, .36, -.10, -.05))]
    o += [C(t, .84, .40 + .06 * r.random(), .62, (math.sin(t) * .40 + .22, .62, math.cos(t) * .4 - .15), (.05, -.20, 0), .34, r.normal(0, .05), 1) for t in np.linspace(0, 2 * PI, 10)[:-1] + .2]
    o += [C(t, .46, .44 + .08 * r.random(), .52, (math.sin(t) * .26, -.80, math.cos(t) * .24), (0, -.02, 0), .26, r.normal(0, .05), 1) for t in np.linspace(1.55, 2 * PI - 1.55, 8)]
    return o + [C(t, .10, .34 + .08 * r.random(), .44, (math.sin(t) * .20, -.85, math.cos(t) * .22), (0, 0, 0), .18, r.normal(0, .05), 0) for t in np.linspace(1.8, 2 * PI - 1.8, 8)]


add('messi', dict(H=1.70, heads=7.1, mass=1.0, sw=.102, limb=1.05, chest=1.02, waist=.97, neck=1.05, hips=1.0),
    dict(a=[(-1.0, .17), (-.96, .27), (-.86, .41), (-.72, .53), (-.56, .61), (-.36, .66), (-.12, .69), (.12, .705), (.35, .71), (.6, .68), (.8, .55), (.93, .34), (1.0, .05)], nose=(.125, -.05, -.43, -.49, .185)),
    ('#a8765a', '#5e3a2c', '#38211c', '#1c100e'), '#6a4630', _brushed, dict(skin='skinl', cloth='kitsky', stripe='kitwhite', shorts='kitink', trim='kitwhite', sock='kitwhite', boot='bootp'),
    no='10', ink='kitink', beard='#7a4028', bulk=1., brow=1.15, line=([0, .5, .85, 1.05, 1.30, 1.6, 2.2, PI], [.57, .55, .47, .28, .02, -.02, -.24, -.40]))


def haaland(**sp): return Fig('haaland', spec=sp or None, seed=11)
def mbappe(**sp): return Fig('mbappe', spec=sp or None, seed=5)
def messi(**sp): return Fig('messi', spec=sp or None, seed=13)


ALL = dict(ronaldo=ronaldo, haaland=haaland, mbappe=mbappe, messi=messi); TMP = 'qa/'
# each one's own stance
ROAR = P(POSES['contra'], pel=(-4, 0, 0), cst=(-10, 0, 0), hed=(-4, 0, 0), hL=(.40, .30, .10), hR=(.40, .30, .10), eL=(1, -.2, -.6), eR=(1, -.2, -.6), gL='fist', gR='fist', fL=(.20, .03, .043), fR=(.20, -.03, .043))
FOLD = P(POSES['contra'], cst=(-5, 0, 0), hed=(-3, 0, 0), hL=(-.17, .25, -.28), hR=(-.17, .31, -.22), eL=(1, .25, -.5), eR=(1, .25, -.5), gL='flat', gR='flat', fL=(.13, .02, .043), fR=(.13, -.02, .043))
SKY = P(POSES['contra'], cst=(-9, 0, 0), nck=(-8, 0, 0), hed=(-10, 0, 0), hL=(.20, .22, .72), hR=(.20, .22, .72), eL=(1, .1, -.2), eR=(1, .1, -.2), gL='fist', gR='fist', fL=(.10, .03, .043), fR=(.10, -.03, .043))
OWN = dict(ronaldo=POWER, haaland=ROAR, mbappe=FOLD, messi=SKY)


def test():
    a = [[shot(F(), 'stand', PI, w=460), shot(F(), OWN[n], PI * .92, w=700, expr=dict(mood='shout' if n == 'haaland' else 'grin')), shot(F(), 'stand', 0., w=460), shot(F(), 'run_fly', PI * .62, w=760)] for n, F in ALL.items() if n != 'ronaldo']
    comp.save(TMP + 'p1.jpg', cv2.resize(comp.to8(np.vstack([np.hstack(q) for q in a]), 0), None, fx=.6, fy=.6, interpolation=cv2.INTER_AREA), 90)


def faces(*who):
    a = []
    for n, F in ((n, F) for n, F in ALL.items() if not who or n in who):
        z = 1.655 * fp.CHAR_BODY[n]['H'] / 1.87; a.append(np.hstack([shot(F(), 'stand', h, z, 3., 4600, w=460, hh=900, expr=dict(mood=m))[150:760] for h, m in ((PI, 'firm'), (PI * .85, 'grin'), (PI * 1.2, 'shout'), (PI * .5, 'calm'), (.5, 'calm'))]))
    comp.save(TMP + 'p2.jpg', cv2.resize(comp.to8(np.vstack(a), 0), None, fx=.75, fy=.75, interpolation=cv2.INTER_AREA), 90)


PANEL = dict(ronaldo=('#f0a98c', '#c793b0'), haaland=('#8fc4e0', '#f0d9a0'), mbappe=('#e8928c', '#9fb0dc'), messi=('#a9d4ea', '#f2c9a4'))


def sheet(n): rn.sheet(ALL[n](), f'out/{n}_sheet.png', OWN[n], ('shout' if n == 'haaland' else 'grin', 'firm'), PANEL[n])


def lineup():
    """the four of them on the pitch at sunset"""
    from duel.goal import Pitch
    cam = Camera3D((-30, -6.6, .66), (-30, 0, 1.10), 2300); s = Pitch(cam, 200, .9, 4.)
    for n, x, y, h, mood in (('messi', -31.95, .10, .10, 'grin'), ('ronaldo', -30.72, -.20, .06, 'firm'), ('haaland', -29.32, .15, -.06, 'shout'), ('mbappe', -28.02, -.10, -.10, 'grin')): s.fighter(ALL[n](**(dict(shorts='kitgreen') if n == 'ronaldo' else {})), OWN[n], x, y, 0, PI + h, mood)
    s.ball((-30.05, -.75, .125), .5); im = s.render()
    comp.save('out/players_lineup.png', comp.to8(comp.finish(np.asarray(im, np.float32), 0, bloom=.20, vig=.12, grain=.010, soft=.08), 0))


if __name__ == '__main__':
    from duel import players as me, likeness
    getattr(me, sys.argv[1])(*sys.argv[2:])
