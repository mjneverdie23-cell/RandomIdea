"""Each player's own goal celebration, drawn on twos (12 pictures a second).
  python -m duel.celebrate poses | sheet NAME | render NAME      -> out/celebrate_NAME.mp4 / .gif"""
import os, sys, math, time, subprocess
from duel.goal import *                                       # the pitch, dust, bursts, easing (and the thread settings)
from jj.fig_body import Body
from duel.players import haaland, mbappe, messi, ALL
Body.HAND['mudra'] = ([(42, 62, 34), (6, 12, 6), (10, 16, 8), (16, 22, 12)], 5, ((.30, .28, -.12), (.27, .42, -.24), (.17, .52, -.31)))
X0 = -30.; DUR = dict(haaland=84, mbappe=84, messi=78)
# ---- key poses
LOTUS = P(lead='root', root=(0, 0, -.455), pel=(-2, 0, 0), wst=(2, 0, 0), cst=(-2, 0, 0), nck=(3, 0, 0), hed=(1, 0, 0), hL=(.22, .62, -.50), hR=(.22, .62, -.50), eL=(1, -.35, -.5), eR=(1, -.35, -.5), gL='mudra', gR='mudra', wL=(120, -20, 0), wR=(120, -20, 0), fL=(-.085, .150, .045), fR=(-.060, .205, .060), kL=(1, .42, .10), kR=(1, .42, .10), tL=(70, 0, 0), tR=(70, 0, 0))
SITTING = P(lead='root', root=(0, -.04, -.30), pel=(22, 0, 0), wst=(14, 0, 0), cst=(8, 0, 0), nck=(-4, 0, 0), hed=(0, 0, 0), hL=(.40, .30, -.62), hR=(.40, .30, -.62), eL=(1, -.6, 0), eR=(1, -.6, 0), gL='open', gR='open', fL=(.03, .12, .043), fR=(.05, .17, .043), kL=(.9, .8, .1), kR=(.9, .8, .1), tL=(30, 0, 0), tR=(30, 0, 0))
ARMS = dict(hL=(-.20, .26, -.30), hR=(-.20, .33, -.22), eL=(1, .20, -.45), eR=(1, .20, -.45), gL='flat', gR='flat')
KNEES = P(POSES['knees'], root=(0, -.02, -.262), pel=(-14, 0, 0), wst=(-2, 0, 0), cst=(-6, 0, 0), nck=(2, 0, 0), hed=(-2, 0, 0), cL=(0, 0), cR=(0, 0), hL=(.62, .18, -.30), hR=(.62, .18, -.30), eL=(.5, -1, 0), eR=(.5, -1, 0), gL='splay', gR='splay', fL=(.12, -.235, .050), fR=(.12, -.235, .050), kL=(.40, 1, -.35), kR=(.40, 1, -.35), tL=(4, -158, 6), tR=(4, -158, 6))
KFOLD = P(KNEES, pel=(-8, 0, 0), cst=(-8, 0, 0), hed=(-6, 0, 0), **ARMS)
PROUD = P(POSES['contra'], pel=(0, 0, 0), wst=(-2, 0, 0), cst=(-7, 0, 0), nck=(0, 0, 0), hed=(-5, 0, 0), fL=(.125, .02, .043), fR=(.125, -.02, .043), **ARMS); RISE = P(KFOLD, root=(0, .02, -.16), pel=(10, 0, 0), wst=(8, 0, 0), fL=(.12, .10, .043), fR=(.10, -.16, .07), kL=(.3, 1, 0), kR=(.3, 1, -.3), tL=(8, 0, 0), tR=(4, -50, 20))
SKYPT = P(POSES['contra'], pel=(-2, 0, 0), wst=(-3, 0, 0), cst=(-5, 0, 0), nck=(-7, 0, 0), hed=(-9, 0, 0), hL=(.24, .20, .90), hR=(.24, .20, .90), eL=(1, .1, -.2), eR=(1, .1, -.2), gL='point', gR='point', wL=(0, 0, 0), wR=(0, 0, 0), fL=(.075, .03, .043), fR=(.075, -.03, .043))
KISS = P(POSES['contra'], pel=(2, 0, 0), wst=(3, 0, 0), cst=(2, 0, 0), nck=(4, 0, 0), hed=(4, 0, 0), hL=(.22, .42, -.40), hR=(.22, .42, -.40), eL=(1, -.5, -.6), eR=(1, -.5, -.6), gL='relax', gR='relax', fL=(.075, .05, .043), fR=(.065, -.04, .043))


def poses():
    from duel.ronaldo import shot
    g = [shot(haaland(snug=.8), LOTUS, PI, .55, w=640, expr=dict(mood='calm', shut=1)), shot(haaland(), LOTUS, PI * .8, .55, w=640, expr=dict(mood='calm', shut=1)), shot(mbappe(), KNEES, PI * .9, w=560, expr=dict(mood='shout')), shot(mbappe(), KFOLD, PI, w=560), shot(mbappe(), PROUD, PI, w=560, expr=dict(mood='smile')), shot(messi(), SKYPT, PI, 1.05, w=560, expr=dict(mood='smile')), shot(messi(), SKYPT, PI * .8, 1.05, w=560, expr=dict(mood='smile', shut=1))]
    comp.save('qa/duel/cel_poses.jpg', cv2.resize(comp.to8(np.hstack(g), 0), None, fx=.6, fy=.6, interpolation=cv2.INTER_AREA), 90)


def bits(im, f, n=90, seed=8, cols=('#f0584a', '#fff6e6', '#7fc0ea', '#ffd05a')):
    """paper confetti, already falling"""
    c = Cel(W, H); r = np.random.default_rng(seed)
    for i in range(n):
        x0, v, a = r.uniform(-60, W + 60), r.uniform(4, 10), r.uniform(0, 6.28); y = (r.uniform(0, H + 60) + v * f * 1.5) % (H + 60) - 30; w = r.uniform(6, 14)
        if abs(x0 - W / 2) < 330: continue
        b = a + f * r.uniform(.08, .28); e = np.array([math.cos(b), math.sin(b)]) * w; g = np.array([-e[1], e[0]]) * .7 * math.cos(f * .25 + a); p = np.array([x0 + 24 * math.sin(f * .1 + a), y]); c.fill(np.array([p - e - g, p + e - g, p + e + g, p - e + g]), cols[i % len(cols)])
    return comp.over(im, c.layer())


def aura(s, x, y, z, R, t, col='#fff0b8'):
    """calm rings that widen and fade, on the grass"""
    c = Cel(W, H); a = np.linspace(0, 2 * PI, 90)
    for k in range(3):
        u = ((t / 34. + k / 3.) % 1.); q, d = s.cam.project(np.c_[x + np.cos(a) * R * (.35 + u), y + np.sin(a) * R * (.35 + u), np.full(90, z)])
        if d.min() > .3: c.line(q, 7 * (1 - u) + 1, col, taper=(0, 0), closed=True)
    return c.layer()


def cel_haaland(f):
    """jogs in, drops, folds his legs, shuts his eyes; the roar goes quiet around him"""
    y = float(np.interp(f, [0, 22, 28], [3.6, .15, 0])); k = ease((f - 26) / 26.); cam = Camera3D((X0 + .25 * (1 - k), -4.7 + .5 * k + .004 * f, 1.05 - .25 * k), (X0, 0, 1.10 - .50 * k), 1660 + 1000 * k); s = Pitch(cam, f, 1. - .75 * ease((f - 34) / 14.), 3.6); A = haaland(snug=.80); run = sprint((3.6 - y) / 2.9)
    pose = run if f < 20 else seq(f, [(20, run, 'io'), (26, SITTING, 'in'), (32, P(LOTUS, root=(0, 0, -.462), pel=(6, 0, 0), hed=(6, 0, 0)), 'out'), (38, LOTUS, 'hold')])
    if f > 38: b = math.sin((f - 38) * .16); pose = P(LOTUS, cst=(-2 - 1.6 * b, 0, 0), hed=(1 + 1.2 * b, 0, 0))
    t = f - 40
    s.fighter(A, pose, X0, y, 0, PI - .50 * ease((f - 20) / 12.), 'grin' if f < 26 else 'calm', **(dict(shut=1) if f >= 34 else {}))
    dust(s, X0, y - .1, (f - 31) / 24., 18, 4, 0, .7); im = s.render(aura(s, X0, 0, .02, 1.5, t) * min(1, t / 8.) if t > 0 else None)
    if t > 0: q = cam.project(V(X0, 0, .8)[None])[0][0]; im = comp.glow(im, q[0], q[1], 620, '#ffe2a0', .34 * min(1, t / 12.))
    return shot_move(bits(im, f, 60), f, 1.2, 1.03, seed=11)


def cel_mbappe(f):
    """full speed, a slide on both knees with the arms coming across, then up and still"""
    y = float(np.interp(f, [0, 12, 16, 22, 28, 34, 40], [6.6, 2.9, 1.95, .85, .28, .05, 0])); k = ease((f - 42) / 12.); cam = Camera3D((X0 - .95 + .55 * k, -4.3 - .5 * k + .004 * f, .52 + .30 * k), (X0, 0, .80 + .36 * k), 1820 + 520 * k); s = Pitch(cam, f, 1., 3.6); A = mbappe(); run = sprint((6.6 - y) / 3.0)
    pose = run if f < 12 else seq(f, [(12, run, 'in'), (17, KNEES, 'io'), (24, KNEES, 'io'), (32, KFOLD, 'hold'), (42, KFOLD, 'io'), (48, RISE, 'io'), (55, PROUD, 'hold')])
    if f > 55: b = math.sin((f - 55) * .20); pose = P(PROUD, cst=(-7 - 1.4 * b, 0, 0), hed=(-5 + 2.4 * b, 0, -5 * ease((f - 60) / 10.)))
    s.fighter(A, pose, X0, y, 0, PI + .16 * k, 'shout' if f < 26 else 'firm' if f < 55 else 'smile')
    for j in range(16, 36, 3): dust(s, X0 + .1 * math.sin(j), float(np.interp(j, [12, 16, 22, 28, 34], [2.9, 1.95, .85, .28, .05])) + .1, (f - j) / 24., 13, j, 0, .9)
    im = s.render()
    if f < 32: q = cam.project(V(X0, y, .9)[None])[0][0]; im = burst(im, q[0], q[1], 640, 46, '#fff6dc', f // 2, 6, .6 * (1 - ease((f - 24) / 8.)))
    if 32 <= f < 40: q = cam.project(V(X0, 0, .85)[None])[0][0]; im = burst(im, q[0], q[1], 420, 56, '#fff6dc', f, 8, .8 * (1 - (f - 32) / 8.))
    return shot_move(bits(im, f, 80, 5, ('#f0584a', '#fff6e6', '#27408c', '#ffd05a')), f, 5 * math.exp(-max(0, f - 16) * .2) if f >= 16 else 2, 1.03, seed=12)


def cel_messi(f):
    """slows to a walk, stops, looks up and points both fingers at the sky"""
    y = float(np.interp(f, [0, 18, 28], [3.3, .35, 0])); k = ease((f - 26) / 22.); cam = Camera3D((X0 + .7 - .3 * k, -4.6 + .45 * k, 1.0 - .10 * k), (X0, 0, 1.02 + .42 * k), 1720 + 560 * k); s = Pitch(cam, f, 1., 3.6); A = messi(); run = sprint((3.3 - y) / 2.5)
    pose = run if f < 18 else seq(f, [(18, run, 'io'), (27, KISS, 'io'), (40, SKYPT, 'hold')])
    if f > 40: b = math.sin((f - 40) * .17); pose = P(SKYPT, cst=(-5 - 1.2 * b, 0, 0), hL=(.24, .20, .90 + .015 * b), hR=(.24, .20, .90 + .015 * b))
    t = f - 34; u = None
    if t > 0:                                                                               # soft light from above, behind him
        c = Cel(W, H); q = cam.project(V(X0, 1.5, 3.4)[None])[0][0]
        for i, a in enumerate(np.linspace(-.62, .62, 9)): a += .02 * math.sin(f * .1 + i); d = lambda z: np.array([math.sin(a + z), math.cos(a + z)]); o = np.array([q[0], q[1] - 420]); c.fill(np.array([o + d(-.022) * 60, o + d(.022) * 60, o + d(.022) * 1500, o + d(-.022) * 1500]), '#fff0c0')
        u = cv2.GaussianBlur(c.layer(), (0, 0), 7) * .30 * min(1, t / 14.)
    s.fighter(A, pose, X0, y, 0, PI, 'grin' if f < 22 else 'smile', **(dict(shut=1) if 50 <= f < 66 else {})); im = s.render(u)
    if t > 0: q = cam.project(V(X0, 0, 2.)[None])[0][0]; im = comp.glow(im, q[0], q[1], 640, '#ffe2a0', .30 * min(1, t / 14.))
    return shot_move(bits(im, f, 70, 9, ('#7fc0ea', '#fff6e6', '#ffd05a')), f, 1.4, 1.03, seed=13)


CEL = dict(haaland=cel_haaland, mbappe=cel_mbappe, messi=cel_messi)


def job(a):
    cv2.setNumThreads(1); n, f = a
    try: return f, comp.to8(comp.finish(np.asarray(CEL[n](f), np.float32), f, bloom=.20, vig=.12, grain=.006, soft=.08), f)
    except Exception:
        import traceback; return f, traceback.format_exc()


if __name__ == '__main__':
    from multiprocessing import Pool
    from duel import likeness
    st.sky('sunset'); mode, a = sys.argv[1], sys.argv[2:]; FF = '.mm/env/bin/ffmpeg'
    if mode == 'poses': poses(); sys.exit()
    n = a[0]; t0 = time.time(); step = 6 if mode == 'sheet' else 2; ims = []
    with Pool(4) as p:
        for f, im in p.imap(job, [(n, f) for f in range(0, DUR[n], step)]):
            if isinstance(im, str): print(n, f, im[-600:]); im = np.zeros((H, W, 3), np.uint8)
            ims.append(im)
    if mode == 'sheet':
        q = [cv2.resize(i, (480, 270), interpolation=cv2.INTER_AREA) for i in ims]
        while len(q) % 4: q.append(q[0] * 0)
        comp.save(f'qa/duel/cel_{n}.jpg', np.vstack([np.hstack(q[i:i + 4]) for i in range(0, len(q), 4)]), 88)
    else:
        pr = subprocess.Popen([FF, '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '12', '-i', '-', '-r', '24', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '17', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', f'out/celebrate_{n}.mp4'], stdin=subprocess.PIPE)
        for im in ims: pr.stdin.write(im.tobytes())
        pr.stdin.close(); pr.wait()
    print(n, mode, len(ims), 'pictures', '%.0fs' % (time.time() - t0))
