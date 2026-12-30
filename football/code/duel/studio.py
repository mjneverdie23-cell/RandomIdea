"""STUDIO: the simple way to make a football animation with these players.  The manual is football/MANUAL.md; duel/starter.py is a film to copy.

A film is a file with one function per scene.  f is the frame, counted from 0 in every scene, 24 a second:

    from duel.studio import *

    @scene(2.5)                                         # seconds
    def run_up(f):
        s = Arena(camera((-14, -6, 1.3), (-12, 0, 1.0)), f)
        runner(s, cast('ubers', 19), f, [(0, -16, 0), (60, -8, 0)], ball=True)
        return s.render()

    go()

  python -m duel.studio players | moves        what there is to choose from
  python -m duel.FILM list | look [SCENE ...] | still SCENE FRAME | render [SCENE ...]          add the word tall for an upright picture

The pitch, in metres: the goal under attack is at x = 0, the other at x = -44; y = 0 is the middle, y is negative towards the usual camera; z is up."""
import os, sys
TALL = 'tall' in sys.argv
if TALL:                                                        # before anything of the engine is loaded: every module takes its picture size from here
    os.environ.setdefault('NUMBA_CACHE_DIR', os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'cache', 'numba_short'))
    import jj; jj.W, jj.H = 1080, 1920
import math, time, subprocess, multiprocessing
from duel import ace as _ace
if not os.path.exists(_ace.FONT): sys.exit('The lettering font is missing. Install it with:  sudo apt install -y fonts-inter')
from duel.match import *
from duel import match as _mt, defend as _df, arena as _ar, mates, nine, snow, munchen, pxg, city, barcha, ubers, roster, manager, faces, likeness
from duel.faces import EMOTIONS, EYES, MOUTHS, BROWS, MARKS, blink, talk, feel
from duel.celebrate import RISE
from duel.moves import ball_a
from scipy.interpolate import PchipInterpolator

CAMERA, AWAY, GOALWARD, BACKWARD = PI, 0., E_, W_                # directions to face
FF = '.mm/env/bin/ffmpeg'
SOUND_DIRS = [os.path.join(ROOT, '..', '..', 'sounds'), os.path.join(ROOT, 'out', 'sounds')]


# ------------------------------------------------------------------ the players
STARS = dict(ronaldo='ronaldo', messi='messi', haaland='haaland', mbappe='mbappe', keeper_old='vet', keeper_young='kid', manager='manager')
_nums = lambda M, **extra: dict({v: k for k, v in M.NUM.items()}, **{k.strip('n'): v for k, v in extra.items()})
TEAMS = dict(munchen=_nums(munchen, n11='ace', n23='m23', n50='m50'), pxg=_nums(pxg, n99='m9'), city=_nums(city, n11='m11'), barcha=_nums(barcha), ubers=_nums(ubers))


def cast(team, number=None):
    """cast('ubers', 19), cast('ubers', 'Barou') or cast('messi') -> the player's name in the code"""
    if team in STARS: return STARS[team]
    if team not in TEAMS: raise SystemExit(f'No team or star called {team!r}. There are: ' + ', '.join([*TEAMS, *STARS]))
    by_name = roster.find(team, number)
    if by_name: return by_name
    if number is None or not str(number).isdigit(): raise SystemExit(f'{team} has no player called {number!r}. There are: ' + ', '.join(n for n, _ in roster.TEAM[team].values()))
    if str(number) not in TEAMS[team] and str(number) != '00': number = str(int(number))        # 07 is 7
    if str(number) not in TEAMS[team]: raise SystemExit(f'{team} has no number {number}. There are: ' + ', '.join(sorted(TEAMS[team], key=int)))
    return TEAMS[team][str(number)]


def national_kits():
    """Ronaldo, Messi, Haaland and Mbappe in the shirts of their countries, for the whole film"""
    from duel import national; national.wear()


# ------------------------------------------------------------------ camera and movement
def camera(place, look_at, zoom=1.):
    """place and look_at are (x, y, z) in metres; zoom 2 makes everything twice as big"""
    return Camera3D(place, look_at, 1500. * zoom)


def _walked(path):
    k = np.array(path, float); a, b = k[0, 0], k[-1, 0]; X, Y = (PchipInterpolator(k[:, 0], k[:, i]) for i in (1, 2)); P_ = lambda f: np.array([X(np.clip(f, a, b)), Y(np.clip(f, a, b))], float); return a, b, P_


def follow(path, f):
    """where somebody on this path is at frame f: x, y, direction, metres covered, metres a frame"""
    a, b, P_ = _walked(path); g = float(np.clip(f, a + 1, b - 1)); d = P_(g + 1) - P_(g - 1); q = P_(np.linspace(a, max(a, min(f, b)), 60).reshape(-1)).T; run_ = float(np.hypot(*np.diff(q, axis=0).T).sum()); x, y = P_(f); return float(x), float(y), math.atan2(-d[0], d[1]), run_, float(np.hypot(*d) / 2) if a <= f < b else 0.


def runner(s, who_, f, path, ball=False, mood='firm', **face):
    """runs along path = [(frame, x, y), ...]; fast = sprint, slow = walk, after the last point he stands.  ball=True: with the ball at his feet"""
    x, y, h, d, v = follow(path, f); pose = sprint(d / 3.1) if v > .10 else walk(d / 1.5) if v > .01 else idle('contra', f * 2, 1.2); s.player(who_, pose, x, y, 0, h, mood, **face)
    if ball: k = .55 + (.40 * abs(math.sin(d * 1.01)) if v > .01 else 0); s.ball((x - math.sin(h) * k + .10 * math.cos(h), y + math.cos(h) * k + .10 * math.sin(h), .125), d / .125)
    return x, y


def defender(s, who_, f, path, beaten=None, mood='firm'):
    """backs away in small steps, facing the attacker who comes along +x; at frame `beaten` he pokes at the ball, misses, turns and chases"""
    x, y, _h, d, v = follow(path, f); b = 9999 if beaten is None else beaten; back, chase = (lambda q: _df.jockey(q * .16)), (lambda q: sprint(q * .105))
    pose = back(f) if f < b else seq(f, [(b, back(b), 'in'), (b + 5, _df.POKE, 'hold'), (b + 8, _df.POKE, 'io'), (b + 13, _df.PLANT, 'io'), (b + 18, chase(b + 18), 'hold')]) if f < b + 18 else chase(f)
    h = W_ + lerp(f - b, (0, .45), (7, .05), (11, .25), (19, 2 * PI - PI + .22), (32, PI + .10)) if beaten is not None else W_ + .45
    s.player(who_, pose, x, y, 0, h, mood if f < b + 4 else 'rage'); dust(s, x, y, (f - b - 13) / 24., 20, 4, 1.2, 1.); return x, y


def slide_tackle(s, who_, f, hit, at, direction=W_, mood='rage'):
    """runs in and slides; at frame `hit` his foot is at the spot `at`"""
    t = f - hit; g = V(-math.sin(direction), math.cos(direction), 0); k = lerp(t, (-60, -14.), (-8, -2.4), (0, -.75), (8, .25), (16, .5)); x, y = at[0] + g[0] * k, at[1] + g[1] * k
    pose = sprint(k / 3.1) if t < -8 else seq(t, [(-8, sprint(-2.4 / 3.1), 'io'), (-3, _df.SLIDE, 'hold')]); s.player(who_, pose, x, y, 0, direction, mood)
    for j in (-2, 2, 6): dust(s, at[0] - g[0] * .5, at[1] - g[1] * .5, (t - j) / 24., 16, j + 9, g[0], .9)


class Shot:
    """one attempt at goal: the player, the ball's whole flight and the keeper.  t is the frame counted from the touch: t = f - (frame of the touch).
    move: a name from `python -m duel.studio moves`; at: where the ball is struck; target: (side, height) in the goal: side +3 is the far post, -3 the near post seen from the usual camera, height up to 2.3
    left=True: with the left foot; saved=True: the keeper gets there"""
    def __init__(s, who_, name, at=None, target=None, left=None, saved=False):
        if name not in MOVES: raise SystemExit(f'No move called {name!r}. There are: ' + ', '.join(MOVES))
        m0 = MOVES[name]; at = tuple(m0.at0) if at is None else at; tg = m0.goal if target is None else target; m = s.m = move(name, at, left=left, goal=tg); d = np.array([-at[0], tg[1 - 1] * .6 - at[1]])
        if name not in ('tap_in', 'narrow_angle', 'corner_kick', 'backheel'): m.h = -math.atan2(d[0], d[1]) + (PI if m.back else 0) + m.slip * (-1 if m.left else 1)
        far = lambda p, g: math.hypot(p[0], g[0] - p[1]); m.T = max(6, round(m0.T * far(at, tg) / far(m0.at0, m0.goal))); s.who, s.saved, s.T, s.at, s.target = who_, saved, m.T, at, tg; s.c = m.touch(who(who_).body); s.net = V(1.45, tg[0] * 1.03, tg[1] * .93); s.aims = {}; s.gone = None

    def path(s, t):
        m = s.m
        if t <= m.T: return ball_a(m, min(t, m.T - 1e-3), s.c)
        u = (t - m.T) / 2.; return V(0, *s.target) * (1 - u) + s.net * u if u < 1 else V(s.net[0] - .02 * min(8, t - m.T - 2), s.net[1], max(.125, s.net[2] - .0085 * (t - m.T - 2) ** 2))

    def where(s, t):
        """the ball at t (a saved shot needs its keeper drawn first)"""
        if not s.saved or s.gone is None or t <= s.gone: return s.path(t)
        a = s.path(s.gone); q = t - s.gone; g = 1 if s.target[0] >= 0 else -1; z = a[2] + .10 * q - .0075 * q * q; return V(a[0] - .10 * q, a[1] + g * .16 * q, z if z > .125 else .125 + abs(.35 * math.sin(q * .35)) * math.exp(-q * .06))

    def player(s, sc, t, mood=None, **face):
        play(sc, s.m, s.who, t, mood or ('firm' if t < -3 else 'shout' if t < 14 else 'grin'), smear=True, **face)
        if s.m.inn[0] in ('still', 'roll'): dust(sc, s.c[0], s.c[1], t / 24., 20, 3, 1.4, 1.)

    def ball(s, sc, t): sc.ball(s.where(t), t * .55, front=.35 if -1 <= t < 4 else 0.)

    def goal(s, sc, t):
        """the goal; the net bulges when the ball arrives"""
        u = t - s.T - 1; sc.goal(0, (s.net[1], s.net[2]), .75 * math.sin(min(1, u / 2.) * PI / 2) * math.exp(-max(0, u - 3) * .10)) if u > 0 and not s.saved else sc.goal(0)

    def aim(s, keeper):
        """works out the dive: when he goes (he waits for a slow ball), how far, how high, and where he has to stand to get there"""
        if keeper not in s.aims:
            sd = 1 if s.target[0] >= 0 else -1; k = float(np.clip(s.T / 16., .55, 1.)); wait = max(0, s.T - 17); hi = s.target[1] > 1.1; x = -.9; body = who(keeper).body; ts = np.linspace(0, s.T, 400); f0 = float(ts[int(np.argmin([abs(s.path(q)[0] - x) for q in ts]))]); b = s.path(f0); y0 = 0.
            if s.saved and not hi: low = float(np.interp(b[2], [.14, .7, 1.1], [19.5, 17., 15.])); k = float(np.clip(f0 / low, .38, 1.)); wait = max(0., f0 - low * k)             # a low ball: he is down on the grass when it comes
            miss = 0. if s.saved else .28; a, _f, _e = _df.reach(body, x, y0, s.path, wait, sd, k, hi, miss)
            if s.saved:                                                                         # the fingers have to be at the ball: slide the start sideways by what is missing
                p, dy, z = _df.save((f0 - wait) / k, sd, a['dist'], a['up'], hi); K = Skel(body, p, x, dy, z, W_); y0 = float(np.clip(b[1] - K.wr['L' if sd > 0 else 'R'][1] - sd * .10, -2.8, 2.8))
            s.aims[keeper] = a, sd, k, hi, y0, f0, wait
        s.gone = s.aims[keeper][5] if s.saved else None; return s.aims[keeper]

    def keeper(s, sc, who_, t, **face):
        """small steps while he waits, then the dive"""
        a, sd, k, hi, y0, _f, wait = s.aim(who_); x = -.9; g = (t - wait) / k
        if g < -5: pose, y, z = _df.shuffle(t * .16, sd), y0 - sd * .35 * min(1., (-5 - g) / 14.), .015 * abs(math.sin(t * .5))
        else: pose, y, z = _df.save(g, sd, a['dist'], a['up'], hi); y += y0
        sc.player(who_, pose, x, y, z, W_, 'firm' if g < 3 else 'shout', **dict(dict(look=(0, .3)), **face)); dust(sc, x, y0 + sd * .1, (g - 7) / 24., 12, 5, 0, .8); dust(sc, x, y + sd * .5, (g - 20.5) / 24., 22, 6, 0, .9)


_run = lambda f: sprint(f * .085)
CELEBRATIONS = dict(                                             # name -> (where he comes from: frame, metres; pose at frame f)
    siu=(None, lambda f: siu_move(f, 40, ((1.3, -3.7), (0, -1.7)))),                          # runs up with his back to `direction`, jumps, turns half way round and lands facing it
    meditate=([(0, 3.6), (22, .15), (28, 0)], lambda f: (_run(f) if f < 20 else seq(f, [(20, _run(20), 'io'), (26, SITTING, 'in'), (32, P(LOTUS, root=(0, 0, -.462), pel=(6, 0, 0), hed=(6, 0, 0)), 'out'), (38, LOTUS, 'hold')]), 0, 0)),
    knee_slide=([(0, 6.6), (12, 2.9), (16, 1.95), (22, .85), (28, .28), (34, .05), (40, 0)], lambda f: (_run(f) if f < 12 else seq(f, [(12, _run(12), 'in'), (17, KNEES, 'io'), (24, KNEES, 'io'), (32, KFOLD, 'hold'), (42, KFOLD, 'io'), (48, RISE, 'io'), (55, PROUD, 'hold')]), 0, 0)),
    sky=([(0, 3.3), (18, .35), (28, 0)], lambda f: (_run(f) if f < 18 else seq(f, [(18, _run(18), 'io'), (27, KISS, 'io'), (40, SKYPT, 'hold')]), 0, 0)),
    arms_folded=([(0, 3.3), (18, .35), (26, 0)], lambda f: (_run(f) if f < 18 else seq(f, [(18, _run(18), 'io'), (28, PROUD, 'hold')]), 0, 0)))


def celebrate(s, who_, f, name, at, direction=PI, mood=None, **face):
    """comes running to the spot `at` and celebrates; the names are in CELEBRATIONS"""
    if name not in CELEBRATIONS: raise SystemExit(f'No celebration called {name!r}. There are: ' + ', '.join(CELEBRATIONS))
    way, fn = CELEBRATIONS[name]; S_, C_ = math.sin(direction), math.cos(direction)
    if way: k = lerp(f, *way); pose, z, turn = fn(f); x, y = at[0] + S_ * k, at[1] - C_ * k
    else: pose, r, k, z, turn = fn(f); x, y, turn = at[0] - C_ * r + S_ * k, at[1] - S_ * r - C_ * k, turn + PI
    calm = name == 'meditate' and f >= 30
    s.player(who_, pose, x, y, z, direction + turn, mood or ('calm' if calm else 'grin' if f < 26 else 'shout' if name in ('siu', 'knee_slide') and f < 60 else 'smile'), **dict(dict(shut=1) if calm else {}, **face)); land = dict(siu=40, knee_slide=17, meditate=31).get(name)
    if land: [dust(s, x + o, y, (f - land) / 24., 22, 2 + i, 0, 1.) for i, o in enumerate((-.4, .4))]


# ------------------------------------------------------------------ on top of the picture (these take a picture and give it back)
def title(im, text, t, y=None, size=None, colour='#ffffff', low=GOLD, stay=999):
    """big lettering that slams in at t = 0 and leaves after `stay` frames"""
    if not 0 <= t < stay + 6: return im
    size = size or (250 if not TALL else 190); size = min(size, int(size * W * .90 / _mt._word(text, size, 0)[0].shape[1])); k, a = slam(t); return word(im, text, W / 2, H * .24 if y is None else y, size, colour, k=k, a=a * (1 - ease((t - stay) / 6.)), low=low)


def scoreboard(im, a, na, b, nb, cols=(('#d3202f', '#ffffff'), ('#1a1a20', '#ffffff'))):
    """scoreboard(im, 'UBERS', 1, 'BARCHA', 0); cols: background and lettering of each team"""
    q = 1.25 if TALL else 1.; h, sz = 58 * q, int(36 * q); wd = lambda t: _mt._word(t, sz, 0)[0].shape[1] + 44 * q; w = [wd(a), 150 * q, wd(b)]; x = (W - sum(w)) / 2 if TALL else 64; y = 150 if TALL else 40; c = Cel(W, H); box = lambda x0, x1, col, g=0: c.fill(np.array([(x0 - g, y - g), (x1 + g, y - g), (x1 + g, y + h + g), (x0 - g, y + h + g)]), col)
    x1, x2, x3 = x + w[0], x + w[0] + w[1], x + sum(w); box(x, x3, INK_, 7); box(x, x1, cols[0][0]); box(x2, x3, cols[1][0]); im = comp.over(im, c.layer()); m = y + h / 2
    for t, px_, col in ((a, (x + x1) / 2, cols[0][1]), (b, (x2 + x3) / 2, cols[1][1]), (f'{na} – {nb}', (x1 + x2) / 2, PEARL)): im = word(im, t, px_, m, sz + (6 if '–' in t else 0), col, INK_, 0, drop=0)
    return im


def confetti(im, t, colours=(GOLD, '#fff6e6', '#f0584a')): return ce.bits(im, t, 110, 8, colours) if t >= 0 else im
def flash(im, s, point, t, size=330):
    """a burst of light at a place on the pitch, for the eight frames after t = 0"""
    if not 0 <= t < 8: return im
    q = px(s.cam, point); return burst(comp.glow(im, q[0], q[1], size, '#ffcf6a', .5 * math.exp(-t * .28)), q[0], q[1], size * .6, 60, '#fff6dc', 60 + int(t), 9, .85 * math.exp(-t * .28))
def shake(im, f, t, strength=10): return shot_move(im, f, strength * math.exp(-t * .3) if t >= 0 else 1.2, 1.04, seed=3)
def speed_lines(im, f, strength=.35): return speed(im, f, strength, 20)


# ------------------------------------------------------------------ the film
SCENES = []


def scene(seconds, sounds=()):
    """@scene(2.5, sounds=[(20, 'kick'), (38, 'ball_in_net', .8)]): how long, and (frame, sound, loudness) for every noise"""
    def keep(fn): SCENES.append((fn.__name__, 2 * round(seconds * 12), fn, sounds)); return fn
    return keep


def _picture(a):
    cv2.setNumThreads(1); n, f = a; start = 0
    try:
        for name, N_, fn, _s in SCENES:
            if name == n: return a, comp.to8(comp.finish(np.asarray(fn(f), f32), start + f, bloom=.20, vig=.11, grain=.005, soft=.07), f)
            start += N_
    except (Exception, SystemExit):
        import traceback; return a, traceback.format_exc()


def _sound(dst, music, crowd, only=None):
    import soundfile as sf
    SR = 48000; total = sum(q[1] for q in SCENES) / 24.; mix = np.zeros((int(total * SR) + SR, 2)); have = {}
    for d in SOUND_DIRS[::-1]:
        if os.path.isdir(d): have.update({n[:-4]: os.path.join(d, n) for n in sorted(os.listdir(d)) if n.endswith('.wav')})
    def load(p):
        x, r = sf.read(p, always_2d=True); x = x[:, [0, -1]]; return x if r == SR else np.stack([np.interp(np.arange(int(len(x) * SR / r)) * r / SR, np.arange(len(x)), c) for c in x.T], 1)
    if crowd and 'crowd_murmur' in have:
        x = load(have['crowd_murmur']); n = len(x); lap = SR // 2; e = np.minimum(1, np.minimum(np.arange(n), n - 1 - np.arange(n)) / lap)[:, None]
        for a in range(-lap, len(mix), n - lap): q0, q1 = max(a, 0), min(a + n, len(mix)); mix[q0:q1] += (x * e)[q0 - a:q1 - a] * crowd
    start = 0
    for name, N_, _fn, sounds in SCENES:
        for f, n, *g in sounds:
            if n not in have: print(f'  scene {name}: no sound called {n!r}. There are: ' + ', '.join(sorted(have)) if have else '  no sounds found in ' + SOUND_DIRS[0]); continue
            x = load(have[n]); a = int((start + f) / 24. * SR); x = x[:len(mix) - a]; mix[a:a + len(x)] += x * (g[0] if g else 1.)
        start += N_
    if music:
        raw = subprocess.run([FF, '-v', 'error', '-i', music, '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'], stdout=subprocess.PIPE, check=True).stdout; x = np.frombuffer(raw, np.float32).reshape(-1, 2)[:len(mix)]; mix[:len(x)] += x * .5
    mix = mix[:int(total * SR)]; fade = SR // 4; mix[-fade:] *= np.linspace(1, 0, fade)[:, None]; mix *= .84 / max(1e-6, np.abs(mix).max(), .3); sf.write(dst, mix, SR)


def go(crowd=.5, music=None):
    """the last line of a film.  crowd: loudness of the stands, 0 = none; music: a sound file of your own"""
    spec = sys.modules['__main__'].__spec__; name = (spec.name if spec else 'film').split('.')[-1] + ('_tall' if TALL else ''); a = [q for q in sys.argv[1:] if q != 'tall']; mode, a = (a[0], a[1:]) if a else ('list', []); DIR = f'out/{name}'; LEN = {q[0]: q[1] for q in SCENES}; t0 = time.time()
    if len(LEN) < len(SCENES): sys.exit('Two scenes have the same name; every scene needs its own.')
    for q in a[:1] if mode == 'still' else a:
        if q not in LEN: sys.exit(f'No scene called {q!r}. There are: ' + ', '.join(LEN))
    if mode == 'list':
        for n, N_ in LEN.items(): print(f'{n:16s} {N_:4d} frames  {N_ / 24.:.1f} s')
        print(f'{"together":16s} {sum(LEN.values()):4d} frames  {sum(LEN.values()) / 24.:.1f} s'); return
    if mode not in ('look', 'still', 'render'): sys.exit('Say one of: list, look, still, render')
    os.makedirs(DIR, exist_ok=True); st.sky('sunset'); bad = 0; names = a or list(LEN)
    if mode == 'still':
        if len(a) < 2: sys.exit('Say which scene and which frame, for example:  still goal 30')
        _q, im = _picture((a[0], int(a[1])))
        if isinstance(im, str): sys.exit(im)
        dst = f'{DIR}/{a[0]}_{a[1]}.png'; cv2.imwrite(dst, im[..., ::-1]); print(f'{ROOT}/{dst}'); return
    with multiprocessing.get_context('fork').Pool(min(8, os.cpu_count() or 1)) as pool:
        if mode == 'look':
            J = [(n, f) for n in names for f in range(0, LEN[n], 10)]; ims = []; w, h, cols = (270, 480, 8) if TALL else (640, 360, 4)
            for (n, f), im in pool.imap(_picture, J):
                if isinstance(im, str): bad += 1; print(f'--- {n}, frame {f}\n{im}'); im = np.zeros((H, W, 3), np.uint8)
                q = cv2.resize(im, (w, h), interpolation=cv2.INTER_AREA); [cv2.putText(q, f'{n} {f}', (8, h - 10), 0, .5, c, t, cv2.LINE_AA) for c, t in (((0, 0, 0), 3), ((255, 255, 0), 1))]; ims.append(q)
            while len(ims) % cols: ims.append(ims[0] * 0)
            dst = f'{DIR}/look.jpg'; comp.save(dst, np.vstack([np.hstack(ims[i:i + cols]) for i in range(0, len(ims), cols)]), 88)
        else:
            for n in names:
                pr = subprocess.Popen([FF, '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '12', '-i', '-', '-r', '24', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '10', '-pix_fmt', 'yuv444p', f'{DIR}/{n}.mkv'], stdin=subprocess.PIPE)
                for q, im in pool.imap(_picture, [(n, f) for f in range(0, LEN[n], 2)]):
                    if isinstance(im, str): bad += 1; print(f'--- {n}, frame {q[1]}\n{im}'); im = np.zeros((H, W, 3), np.uint8)
                    pr.stdin.write(im.tobytes())
                pr.stdin.close(); pr.wait(); print(f'{n} drawn, {time.time() - t0:.0f} s', flush=True)
            miss = [n for n in LEN if not os.path.exists(f'{DIR}/{n}.mkv')]
            if miss: print('Not joined yet, still to render: ' + ', '.join(miss)); return
            _sound(f'{DIR}/sound.wav', music, crowd); open(f'{DIR}/list.txt', 'w').write(''.join(f"file '{n}.mkv'\n" for n in LEN)); dst = f'{DIR}/{name}.mp4'
            subprocess.run([FF, '-y', '-v', 'error', '-f', 'concat', '-i', f'{DIR}/list.txt', '-i', f'{DIR}/sound.wav', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', '-t', f'{sum(LEN.values()) / 24.:.3f}', dst], check=True)
    print(f'{bad} pictures failed' if bad else 'All pictures drawn', f'in {time.time() - t0:.0f} s:  {ROOT}/{dst}')


if __name__ == '__main__':
    if sys.argv[1:2] == ['players']:
        for t_, d_ in TEAMS.items():
            print(f"\ncast('{t_}', NUMBER) or cast('{t_}', 'NAME')")
            for q_ in sorted(d_, key=int): print(f'  {q_:>3}  {roster.NAMES[d_[q_]][0]:<13} {roster.NAMES[d_[q_]][1]}')
        print()
        for t_ in STARS: print(f"cast('{t_}')")
    elif sys.argv[1:2] == ['moves']:
        print('Shots:        ' + ', '.join(MOVES)); print('Celebrations: ' + ', '.join(CELEBRATIONS)); print('Poses:        ' + ', '.join(POSES))
    elif sys.argv[1:2] == ['faces']:
        for t_, d_ in (('mood', EMOTIONS), ('eyes', EYES), ('mouth', MOUTHS), ('brows', BROWS), ('marks', MARKS)): print(f'{t_}=\n  ' + ', '.join(d_) + '\n')
    else: print(__doc__)
