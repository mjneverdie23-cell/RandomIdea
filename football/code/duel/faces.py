"""Faces: anime eyes, mouths, brows, comic symbols and whole emotions for every character.
  In a film:  s.player(WHO, 'stand', x, y, 0, CAMERA, mood='laugh')                          a whole emotion (EMOTIONS)
              s.player(..., mood='smile', eyes='heart', mouth='cat', brows='worried', marks='blush sweat')   or put one together
              s.player(..., mood='firm', blink=blink(f), talk=talk(f, 'pasu wo dase'))          blinking and talking
              s.player(..., **feel(f, (0, 'calm'), (20, 'surprised'), (44, 'laugh')))           from one emotion to the next
  python -m duel.faces eyes | mouths | brows | marks | emotions [WHO] | cast | change | reel
Everything is a number (NEUTRAL below), so that any face can turn into any other.  The seven old moods look as they always did until you add eyes, mouth, brows, marks, blink or talk."""
import os, sys, math, copy
os.environ.setdefault('NUMBA_NUM_THREADS', '1'); os.environ.setdefault('OMP_NUM_THREADS', '1')
import numpy as np, cv2
from duel import munchen as mu, pxg, city, barcha, ubers, manager
from duel.munchen import *
from jj import fig_head as fh

# ------------------------------------------------------------------ one face in numbers
NEUTRAL = dict(
    # eyes.  up / lo: how far the lids open (1 = at rest)   press, slope: a straight upper lid at this height (.2 = out of the way) and its tilt (+ angry, - sad)
    up=1.15, lo=1.05, press=.20, slope=0., tilt=.010, wide=1., close=0., arc=-1., iris=1., pupil=.46, light=1., lookx=0., looky=0., lash=1., flick=.5, wet=0., bag=0., cheek=0.,
    left=0., right=0.,                                                                         # extra closing of one eye: left / right in the picture
    # brows.  inner end, middle, outer end up or down; near = towards the nose; thick; one = lifts only the right one
    bin=0., bmid=0., bout=0., near=0., thick=1., one=0., crease=0.,
    # mouth.  w half width, smile: corners up / down, hu / hd: opening above / below, n: 1 pointed .. 4 square, teeth / low: rows of teeth, grit: 1 = clenched, tongue, out: tongue out
    w=.150, smile=0., skew=0., cx=0., dy=0., hu=0., hd=0., n=2., teeth=0., low=0., grit=0., tongue=0., out=0., fang=0., wave=0., cat=0., fold=0., jaw=0., lip=1., press_m=0.)

EYES = dict(
    # shapes: who somebody is
    normal={}, upturned=dict(tilt=.036, press=.050, slope=.022, lo=.85, flick=1.), droopy=dict(tilt=-.026, up=1.25, press=.066, slope=-.020, lo=1.15, flick=.7),
    round=dict(wide=.86, up=1.95, lo=1.75, iris=1.32, light=1.2), narrow=dict(up=.62, lo=.55, iris=.95, flick=.8), three_white=dict(up=1.05, lo=1.55, iris=.66, looky=.55, pupil=.5, light=.3), cat=dict(tilt=.030, up=1.35, lo=1.1, kind='slit', iris=1.12, flick=1.), fox=dict(close=1., arc=.42, tilt=.030, flick=.9),
    # states: what is happening
    wide=dict(up=2.35, lo=2.1, iris=.82, light=.8), pinprick=dict(up=2.5, lo=2.3, iris=.34, light=0., pupil=.9), half=dict(press=.016, lo=1.0), flat=dict(press=.010, slope=0., lo=.92, light=.25), glare=dict(press=.024, slope=.034, lo=.80, iris=.90, light=.4), sad=dict(press=.050, slope=-.032, lo=1.05, wet=.25, light=1.2),
    closed=dict(close=1., arc=-1.), happy=dict(close=1., arc=2.1), squeezed=dict(kind='squeeze'), wink=dict(right=1., arc=1.9), dead=dict(press=.040, slope=-.006, iris=1.12, light=0., kind='dull'), blank=dict(up=1.9, lo=1.6, kind='blank'),
    wet=dict(up=1.75, lo=1.45, iris=1.32, wet=1., light=1.5), heart=dict(up=2.2, lo=1.7, iris=1.35, kind='heart'), star=dict(up=2.2, lo=1.7, iris=1.35, kind='star'), dizzy=dict(up=1.9, lo=1.8, kind='spiral'), dollar=dict(up=2.1, lo=1.6, iris=1.3, kind='money'), flow=dict(press=.044, slope=.022, lo=1.0, iris=1.12, kind='flow'), hunter=dict(up=1.55, lo=1.35, press=.074, slope=.040, iris=.72, kind='slit', light=.3))

BROWS = dict(level={}, raised=dict(bin=.082, bmid=.062, bout=.035), angry=dict(bin=-.062, bmid=-.012, bout=.022, near=.016, crease=.5), furious=dict(bin=-.100, bmid=-.012, bout=.050, near=.030, thick=1.2, crease=1.), sad=dict(bin=.066, bmid=.006, bout=-.046), worried=dict(bin=.050, bmid=.026, bout=-.018, near=.012, crease=.35),
             one_up=dict(bin=-.016, bmid=-.012, one=1.), low=dict(bin=-.040, bmid=-.046, bout=-.026, near=.012), pressed=dict(bin=-.034, bmid=-.022, bout=-.012, near=.032, crease=.8), round=dict(bin=.072, bmid=.046, bout=0.), shocked=dict(bin=.128, bmid=.104, bout=.052, thick=.85))

MOUTHS = dict(
    line={}, small=dict(w=.070), smile=dict(w=.165, smile=.052), smirk=dict(w=.150, smile=.024, skew=.036, cx=.030), frown=dict(w=.145, smile=-.046), pout=dict(w=.060, smile=-.030, hu=.012, hd=.016, n=2., lip=1.6), tight=dict(w=.170, smile=-.012, lip=1.4), wavy=dict(w=.170, wave=.016), cat=dict(w=.135, cat=.040, smile=.012), side=dict(w=.080, cx=.085, smile=-.018, skew=.020),
    happy=dict(w=.180, smile=.052, hd=.130, n=2., teeth=.26, tongue=.8), laugh=dict(w=.225, smile=.066, hu=.012, hd=.200, n=2.2, teeth=.22, tongue=.9, fold=.5, jaw=.05), grin=dict(w=.235, smile=.070, hu=.014, hd=.082, n=2., grit=1., fold=.5), fang_grin=dict(w=.215, smile=.062, skew=.012, hd=.090, n=2., teeth=.30, fang=1., fold=.4), evil=dict(w=.285, smile=.105, hu=.016, hd=.092, n=2.2, grit=1., fold=1.),
    gasp=dict(w=.066, hu=.050, hd=.070, n=2.), small_o=dict(w=.038, hu=.026, hd=.034, n=2.), agape=dict(w=.112, hu=.050, hd=.165, n=2.4, teeth=.13, tongue=.6, jaw=.08), shout=dict(w=.190, smile=-.012, hu=.075, hd=.170, n=3., teeth=.22, low=.10, tongue=.7, fold=.5, jaw=.06), scream=dict(w=.225, smile=-.030, hu=.100, hd=.205, n=3.2, teeth=.17, low=.10, tongue=.85, fold=1., jaw=.12),
    grit=dict(w=.200, smile=-.020, hu=.048, hd=.052, n=3.6, grit=1., fold=.5), snarl=dict(w=.215, smile=-.034, skew=.012, hu=.070, hd=.074, n=3.2, teeth=.34, low=.30, fang=1., fold=1.), sob=dict(w=.170, smile=-.072, hu=.050, hd=.120, n=2.6, teeth=.18, tongue=.7, wave=.006, fold=.4, jaw=.05), tremble=dict(w=.145, smile=-.034, hu=.020, hd=.034, n=2.6, wave=.013, teeth=.5),
    tongue=dict(w=.150, smile=.045, hd=.040, n=2., out=1.), whistle=dict(w=.030, hu=.022, hd=.022, n=2., lip=1.8, cx=.02),
    # speaking
    shut=dict(w=.110), half=dict(w=.110, hu=.016, hd=.034, n=2.4, teeth=.3), a=dict(w=.125, hu=.040, hd=.125, n=2.4, teeth=.18, tongue=.7, jaw=.05), i=dict(w=.175, smile=.014, hu=.022, hd=.036, n=3., grit=1.), u=dict(w=.048, hu=.026, hd=.032, n=2., lip=1.5), e=dict(w=.160, smile=.010, hu=.026, hd=.066, n=2.8, teeth=.34, tongue=.5), o=dict(w=.076, hu=.052, hd=.082, n=2.2, jaw=.04))

def _f(eyes='normal', brows='level', mouth='line', marks='', **k): return dict(eyes=eyes, brows=brows, mouth=mouth, marks=marks, **k)
EMOTIONS = dict(
    # the seven old names, for when they are mixed with something new
    calm=_f(), firm=_f(brows='pressed', mouth='tight', press=.046, slope=.012), smile=_f(mouth='smile', cheek=.3, bmid=.012), grin=_f('normal', 'angry', 'grin', bin=-.030, press=.048, slope=.016, cheek=.4), shout=_f('normal', 'angry', 'shout', up=1.45), rage=_f('glare', 'furious', 'grit', lo=1.), sad=_f('sad', 'sad', 'frown'),
    # happy
    happy=_f('happy', 'round', 'happy', cheek=.6), laugh=_f('happy', 'raised', 'laugh', cheek=1.), tears_of_joy=_f('happy', 'worried', 'laugh', 'joytears', cheek=1.), excited=_f('star', 'raised', 'happy', 'blush sparkle', hd=.16), proud=_f('closed', 'raised', 'smirk', 'sparkle'), relieved=_f('closed', 'worried', 'smile', 'puff', crease=0.), playful=_f('wink', 'raised', 'tongue', bin=.02), in_love=_f('heart', 'worried', 'happy', 'blush hearts', crease=0.), smitten=_f('wet', 'worried', 'wavy', 'blush', crease=0.),
    # sure of themselves
    confident=_f('normal', 'one_up', 'smirk', press=.042, slope=.014), smug=_f('half', 'raised', 'smirk', lookx=.25), cocky=_f('half', 'one_up', 'fang_grin', slope=.010), determined=_f('glare', 'angry', 'tight', press=.052, slope=.026, light=1., iris=1.), focused=_f('narrow', 'pressed', 'line', lo=.75, up=.9), flow=_f('flow', 'angry', 'line', 'flame'), hungry=_f('hunter', 'angry', 'evil', 'flame', crease=.2), evil=_f('three_white', 'furious', 'evil', 'shade', crease=.3),
    # angry
    annoyed=_f('flat', 'pressed', 'side', 'vein', bin=-.045), angry=_f('glare', 'angry', 'frown', 'vein'), furious=_f('three_white', 'furious', 'snarl', 'vein bigvein', press=.060, slope=.045, looky=.25), battle_cry=_f('wide', 'furious', 'scream', press=.085, slope=.050, up=2., iris=.80), straining=_f('squeezed', 'furious', 'grit', 'sweat'), cold=_f('flat', 'low', 'line', 'shade', slope=.010), disgusted=_f('narrow', 'pressed', 'tremble', 'gloom', bin=-.050, press=.030, slope=.012, skew=.022, nosewrinkle=1.),
    # surprised and afraid
    surprised=_f('wide', 'shocked', 'gasp'), shocked=_f('pinprick', 'shocked', 'agape', 'gloom'), stunned=_f('blank', 'shocked', 'agape', 'shocklines', hd=.13), scared=_f('pinprick', 'worried', 'tremble', 'gloom sweat', iris=.5, wave=.014, bin=.085, hu=.035, hd=.050, w=.17, grit=1.), panic=_f('blank', 'worried', 'scream', 'sweat bigsweat', bin=.09, wave=.012, hd=.16, jaw=.10, w=.2), nervous=_f('normal', 'worried', 'wavy', 'sweat', lookx=.8, iris=.85), confused=_f('normal', 'one_up', 'small_o', 'question', lookx=.35, looky=.3, up=1.35), awkward=_f('fox', 'worried', 'half', 'bigsweat', arc=.9, smile=.03, w=.13, tilt=0.),
    # shy
    embarrassed=_f('wide', 'worried', 'wavy', 'blush steam', up=1.8, lo=1.6, lookx=.6, looky=-.2), shy=_f('sad', 'worried', 'small', 'blush', lookx=.75, looky=-.55, wet=.4), pouting=_f('half', 'pressed', 'pout', 'blush', lookx=-.7, press=.034),
    # sad and hurt
    disappointed=_f('half', 'sad', 'frown', 'gloom', looky=-.7, press=.030, slope=-.022), teary=_f('wet', 'sad', 'tremble', 'welltears'), crying=_f('sad', 'sad', 'sob', 'tears', wet=.8), sobbing=_f('squeezed', 'sad', 'sob', 'fountain', w=.2, hd=.17), despair=_f('dead', 'sad', 'agape', 'gloom shade', hd=.10, jaw=.04, w=.09), empty=_f('dead', 'level', 'line', bin=.012), hurt=_f('squeezed', 'worried', 'grit', 'scuff', kind='wince', bin=.03, crease=1.), knocked_out=_f('dizzy', 'worried', 'wavy', 'scuff'),
    # everyday
    bored=_f('flat', 'low', 'line', bin=0., bmid=0., lookx=.5), tired=_f('half', 'sad', 'half', 'gasps', bag=1., press=.020, slope=-.012, bin=.03), sleepy=_f('closed', 'round', 'small_o', 'bubble'), deadpan=_f('flat', 'level', 'line', kind='dot'), thinking=_f('normal', 'pressed', 'side', lookx=.7, looky=.7), sceptical=_f('flat', 'one_up', 'side', lookx=-.6), greedy=_f('dollar', 'raised', 'grin', 'drool'), winded=_f('normal', 'worried', 'agape', 'sweat gasps', press=.040, hd=.12, jaw=.05))
MARKS = ('blush', 'sweat', 'bigsweat', 'vein', 'bigvein', 'gloom', 'shade', 'tears', 'welltears', 'joytears', 'fountain', 'sparkle', 'hearts', 'question', 'exclaim', 'steam', 'puff', 'gasps', 'bubble', 'drool', 'flame', 'shocklines', 'scuff', 'nosewrinkle')


# ------------------------------------------------------------------ putting a face together
def _marks_of(m): return {q: 1. for q in m.split()} if isinstance(m, str) else dict(m) if isinstance(m, dict) else {q: 1. for q in m}
def _pick(T, n, what):
    if n not in T: raise ValueError(f'There is no {what} called {n!r}. There are: ' + ', '.join(T))
    return T[n]


def face(mood='calm', eyes=None, brows=None, mouth=None, marks=None, blink=0., talk=None, look=None, **k):
    """-> all numbers of one face (+ kind, marks)"""
    e = dict(_pick(EMOTIONS, mood, 'emotion')) if isinstance(mood, str) else None
    if e is None: F = dict(mood); F['marks'] = dict(F['marks'])
    else:
        F = dict(NEUTRAL, kind='normal'); parts = [(EYES, eyes or e.pop('eyes'), 'eyes'), (BROWS, brows or e.pop('brows'), 'brows'), (MOUTHS, mouth or e.pop('mouth'), 'mouth')]; M = _marks_of(e.pop('marks')); own = {q: v for q, v in e.items() if q not in ('eyes', 'brows', 'mouth')}
        if 'nosewrinkle' in own: M['nosewrinkle'] = own.pop('nosewrinkle')
        for T, n, w in parts: F.update(_pick(T, n, w))
        mk = set(MOUTHS['line']) | {'w', 'smile', 'skew', 'cx', 'dy', 'hu', 'hd', 'n', 'teeth', 'low', 'grit', 'tongue', 'out', 'fang', 'wave', 'cat', 'fold', 'jaw', 'lip'}; bk = {'bin', 'bmid', 'bout', 'near', 'thick', 'one', 'crease'}
        F.update({q: v for q, v in own.items() if not (mouth and q in mk or brows and q in bk or eyes and q not in mk | bk)}); F['marks'] = M
    if e is None:
        for T, n, w in ((EYES, eyes, 'eyes'), (BROWS, brows, 'brows'), (MOUTHS, mouth, 'mouth')): n and F.update(_pick(T, n, w))
    if marks is not None: F['marks'].update(_marks_of(marks))
    if look: F['lookx'] += look[0]; F['looky'] += look[1]
    if talk:
        keep = F['smile'], F['skew']; F.update({q: NEUTRAL[q] for q in ('w', 'smile', 'cx', 'hu', 'hd', 'n', 'teeth', 'low', 'grit', 'tongue', 'fang', 'wave', 'cat', 'jaw', 'out')}); F.update(_pick(MOUTHS, talk, 'mouth')); F['smile'] += keep[0] * .55; F['skew'] = keep[1] * .5
    F.update({q: v for q, v in k.items() if q in NEUTRAL or q == 'kind'})
    if blink and F['close'] < 1 and F['kind'] not in ('squeeze', 'wince'): F['close'] = max(F['close'], float(blink)); F['arc'] = F['arc'] * (1 - blink) + -.8 * blink if F['arc'] > 0 else F['arc']
    return F


def mix(a, b, t):
    """the face between two faces"""
    a, b = (q if isinstance(q, dict) else face(q) for q in (a, b)); t = float(np.clip(t, 0, 1)); F = {q: a[q] + (b[q] - a[q]) * t for q in NEUTRAL}; F['kind'] = b['kind'] if t > .5 else a['kind']
    F['marks'] = {q: a['marks'].get(q, 0.) * (1 - t) + b['marks'].get(q, 0.) * t for q in {**a['marks'], **b['marks']}}; return F


# ------------------------------------------------------------------ movement
def blink(f, every=70, seed=0):
    """0 = open, 1 = shut.  Half shut, shut for three frames, half open; now and then twice in a row"""
    n, r = divmod(int(f) + 23 * seed, every); g = np.random.default_rng(n * 31 + seed); r -= int(g.integers(8, every - 18)); B = (.55, 1., 1., 1., .6, .2)
    if 0 <= r < 6: return B[r]
    if 8 <= r < 14 and g.random() < .25: return B[r - 8]
    return 0.


_V = dict(a='a', i='i', u='u', e='e', o='o', y='i', w='u', m='shut', b='shut', p='shut', n='half')
def talk(f, text=None, start=0, rate=3):
    """the mouth for frame f, or None when nobody speaks.  With text (vowels as in Japanese or Italian): three frames for each sound.  Without: open, half, shut in turn"""
    t = int(f) - start
    if t < 0: return None
    if text is None: return ('half', 'a', 'half', 'shut', 'e', 'half', 'o', 'shut')[(t // rate) % 8]
    q = []
    for w in text.lower():
        if w in 'aiueo': q.append(w)
        elif w in 'mbp': q.append('shut')
        elif w in ' ,-': q.append('half')
        elif w in '.!?': q += ['shut', 'shut']
    i = t // rate; return q[i] if i < len(q) else None


def feel(f, *steps, frames=5, blinks=True, **k):
    """the face at frame f of (frame, emotion), (frame, emotion), ...  Each change takes a few frames: eyes shut for a moment, then a little too far, then settled"""
    F = None
    for i, (t0, name) in enumerate(steps):
        G = face(name) if isinstance(name, str) else name
        if F is None: F = G; continue
        if f < t0: break
        q = (f - t0 + 1) / frames
        if q >= 1.6: F = G; continue
        t = 1.12 if 1 <= q < 1.35 else min(1., q); keep = F; F = mix(keep, G, min(t, 1.))
        if t > 1:
            for w in NEUTRAL: F[w] = G[w] + (G[w] - keep[w]) * .12 if w not in ('close', 'left', 'right', 'grit', 'iris') else G[w]
        if q < .75 and keep['close'] < .5 and G['close'] < .5: F['close'] = max(F['close'], .75 if q < .5 else .4)
    if blinks: k.setdefault('blink', blink(f))
    return dict(mood='calm', face=face(F, **k))


# ------------------------------------------------------------------ drawing
_U = np.linspace(-1, 1, 25); _TH = np.linspace(0, PI, 33); _A = np.linspace(0, 2 * PI, 25)[:-1]
_lidform = lambda u: np.maximum(1 - np.abs(u - .14 * (1 - u * u)) ** 2.3, 0) ** .72
def _smin(a, b, k=.010): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b * (1 - h) + a * h - k * h * (1 - h)
OWN = dict(round=(.168, .100), big=(.128, .088), huge=(.172, .118), stare=(.150, .092), wide=(.142, .098))          # players with eyes of their own: radius, iris


def glow(col, v):
    """the same colour as light"""
    col = np.asarray(col, float); q = (col - col.min()) / (np.ptp(col) + 1e-6); return np.clip((.22 + .78 * q) * v, 0, 1) if np.ptp(col) > .06 else np.array([.55, .78, 1.]) * v


def lids(F, e, own=None):
    """-> x outward, upper lid, lower lid, how shut"""
    c = min(1., F['close'] + (F['left'] if e < 0 else F['right'])); r = OWN.get(own)
    if r:
        R = r[0]; x = .325 + R * 1.08 * _U; q = np.sqrt(np.maximum(1 - _U ** 2, 0)); g = lambda v, n: float(np.interp(v / n, [.4, 1., 2.2], [.62, 1., 1.14])); up = -.015 + .92 * R * q * g(F['up'], 1.15); lo = -.015 - .92 * R * q * g(F['lo'], 1.05); up = np.where(np.abs(_U) > .999, up, _smin(up, -.015 + R * 13. * F['press'] + (F['slope'] * 1.8 + F['tilt'] - .010) * _U, .012)); up = np.maximum(up, lo + .002)
        shut = -.030 + F['arc'] * .040 * (1 - _U ** 2); return x, up * (1 - c) + shut * c, lo * (1 - c ** 2) + shut * c ** 2, c
    hw = .187 * F['wide']; ku, kl = .055, .045; x = .338 + hw * _U; P_ = _lidform(_U); t = F['tilt'] * _U - .006
    up = t + F['up'] * ku * P_; up = np.where(np.abs(_U) > .999, up, _smin(up, F['press'] + F['slope'] * _U)); lo = t - F['lo'] * kl * np.maximum(1 - np.abs(_U + .05) ** 2.6, 0) ** .8; up = np.maximum(up, lo + .002)
    shut = t - .020 * (F['arc'] < 0) + F['arc'] * .036 * (1 - _U ** 2); shut = shut - (.014 if F['arc'] > 0 else 0)
    return x, up * (1 - c) + shut * c, lo * (1 - c ** 2) + shut * c ** 2, c


def _heart(cx, cy, r): t = _A; return np.c_[cx + r * 1.05 * np.sin(t) ** 3, cy + r * (.8125 * np.cos(t) - .3125 * np.cos(2 * t) - .125 * np.cos(3 * t) - .0625 * np.cos(4 * t)) + r * .1]
def _starp(cx, cy, r, n=5, k=.46, a0=PI / 2): a = a0 + np.arange(2 * n) * PI / n; q = np.where(np.arange(2 * n) % 2, k, 1.) * r; return np.c_[cx + q * np.cos(a), cy + q * np.sin(a)]


def draw_eye(c, H, F, e, s, ink, iris, skin, li, lf, tone, own=None, liner=False, f=0):
    if H.facing(.33 * e, 0.) < .06: return
    P = lambda x, y, dz=.008: H.P(np.c_[e * np.asarray(x), y], dz); kind = F['kind']; thick = max(1.3, s * .040 * F['lash'] * (1.1 if own in OWN else 1.)); fine = max(.8, s * .016)
    if kind == 'squeeze' or kind == 'wince':
        if kind == 'wince' and e > 0: F = dict(F, kind='normal', press=.020, slope=.012, close=0.); kind = 'normal'
        else:
            c.line(P([.500, .360, .215], [.070, .020, .002]), thick * 1.15, ink, taper=(.25, .06)); c.line(P([.500, .360, .215], [-.066, -.020, .002]), thick * 1.0, ink, taper=(.3, .06))
            if s > 22: c.line(P([.235, .195, .180], [.050, .020, -.020]), fine, skin[3], taper=(.4, .4))
            return
    x, up, lo, shut = lids(F, e, own); gap = float((up - lo).max())
    if gap < .016 or shut > .93:
        y = (up + lo) / 2; arc = F['arc']; c.line(P(x, y), thick * 1.05, ink, taper=(.30, .12)); d = -1 if arc < 0 else 1
        if s > 16:
            for u, l in ((21, .035), (18, .030)): c.line(P([x[u], x[u] + l * .9], [y[u], y[u] - (.030 if arc < 0 else -.010) * (1 if u == 21 else .9)]), thick * .55, ink, taper=(.05, .7))
        if s > 26 and arc < 0: c.line(P(x[5:20], y[5:20] + .058 * (1 - _U[5:20] ** 2) + .012), fine * .8, skin[3], taper=(.5, .5))
        return
    if own == 'dot' and kind == 'normal':                                                      # a face with dots for eyes
        big = F['up'] > 1.6; o = P(.32 + .066 * np.cos(_A), -.01 + .078 * np.sin(_A)); y_ = lambda x: F['press'] * 1.6 - .012 + F['slope'] * 1.5 * (x - .33) / .19
        if big: W_ = P(.325 + .125 * np.cos(_A), -.012 + .125 * np.sin(_A)); c.fill(W_, tone('#fffdf8')); c.line(np.vstack([W_, W_[:1]]), max(1., s * .022), ink, taper=(0, 0)); o = P(.32 + F['lookx'] * e * .05 + .056 * F['iris'] * np.cos(_A), -.01 + F['looky'] * .05 + .064 * F['iris'] * np.sin(_A))
        else: o = o + (P(.32 + F['lookx'] * e * .035, np.array([F['looky'] * .03])) - P(.32, np.array([0.])))
        cut = F['press'] < .1 and not big; xx = np.array([.12, .54])
        if cut: c.clip(np.vstack([P(xx, y_(xx)), P(xx[::-1], np.array([-.3, -.3]))]))
        c.fill(o, ink); s > 18 and F['light'] > .1 and c.fill(P(.32 - .020 * e + F['lookx'] * e * .035 + .020 * np.cos(_A), .018 + F['looky'] * .03 + .022 * np.sin(_A)), '#ffffff')
        if cut: c.unclip(); xx = np.linspace(.235, .425, 9); c.line(P(xx, y_(xx)), thick, ink, taper=(.2, .2))
        return
    white = tone('#fffaf3' if own in OWN or F['up'] > 1.6 else '#f5f0ea'); ring = np.vstack([P(x, up), P(x[::-1], lo[::-1])])
    if s < 13:                                                                                 # far away: a lid and a dot
        c.fill(ring, white)
        if kind != 'blank': r = .050 * min(1.15, F['iris']); c.clip(ring); c.fill(P(.325 + r * np.cos(_A) + F['lookx'] * e * .06, r * 1.1 * np.sin(_A) + F['looky'] * .03), ink); c.unclip()
        c.line(P(x, up), max(1.1, li * 1.4), ink, taper=(.15, .1)); return
    if F['slope'] > .02 and F['press'] < .1: c.fill(P([.14, .24, .34, .22, .15], [.075, .085, .078, .028, .0]), skin[2], .8)          # a hard lid throws a shadow
    c.fill(ring, white)
    if F['up'] > 1.6 or own in OWN: c.line(np.vstack([ring, ring[:1]]), fine * 1.2, ink, taper=(0, 0))
    c.clip(ring); r = (.064 if own not in OWN else OWN[own][1]) * min(1.12 if own in OWN else 9., F['iris']); k_ = min(1.25, max(1., F['up'] / 1.5)) if own not in OWN else 1.; cx = (.328 if own not in OWN else .315) + F['lookx'] * e * .072; cy = (-.002 if own not in OWN else -.015) + F['looky'] * .042; O = lambda q, dx=0, dy=0, ky=1.08: P(cx + (dx + q * np.cos(_A)), cy + dy + q * ky * np.sin(_A), .010); L = lambda q: H.P(np.c_[e * cx + (q[:, 0] - cx), q[:, 1]], .010); r *= k_
    hx = lambda d: -d * e                                                                       # highlights sit on the same side in both eyes
    if kind == 'dot': c.fill(O(.024, ky=1.2), ink)
    elif kind == 'blank': pass
    elif kind == 'heart': c.fill(L(_heart(cx, cy - r * .06, r * 1.02)), tone('#d8234e')); s > 18 and c.fill(O(r * .20, hx(r * .42), r * .36), '#ffffff')
    elif kind == 'star': c.fill(O(r), iris * .55 + .45 * tone('#ffb02e')); c.fill(L(_starp(cx, cy, r * .98)), tone('#fff6b8')); s > 26 and c.fill(L(_starp(cx, cy, r * .52)), '#ffffff')
    elif kind == 'spiral': a = np.linspace(0, 5.2 * PI, 70); q = .006 * a; c.line(H.P(np.c_[e * .335 + q * np.cos(a + f * .35), q * np.sin(a + f * .35)], .010), max(1., s * .022), ink, taper=(.1, .1))
    elif kind == 'money': c.fill(O(r), tone('#e9b42c')); d = r * .52; t = np.linspace(-1, 1, 15); c.line(L(np.c_[cx + d * .75 * np.cos(PI * .25 + (t + 1) * PI * .75) * np.where(t < 0, 1, 1), cy + d * .55 + d * .5 * np.sin(PI * .25 + (t + 1) * PI * .62)]), 1e-3, ink) if 0 else c.line(L(np.array([(cx + d * .7, cy + d * .7), (cx, cy + d * .98), (cx - d * .7, cy + d * .55), (cx, cy), (cx + d * .7, cy - d * .55), (cx, cy - d * .98), (cx - d * .7, cy - d * .7)])), max(1., s * .020), ink, taper=(.05, .05)); c.line(L(np.array([(cx, cy + r * .85), (cx, cy - r * .85)])), max(1., s * .013), ink, taper=(0, 0))
    else:
        dull = kind == 'dull'; lamp = kind == 'flow'; base = iris if not dull else iris * .45 + .55 * tone('#4b4a52'); base = glow(iris, 1.) if lamp else base
        c.fill(O(r * 1.10), ink * .6 + iris * .4 if lamp else ink); c.fill(O(r * .94), base)
        if s > 20 and not dull: c.clip(O(r * .94)); c.fill(P(cx + r * 1.2 * _U, np.where(_U > -9, cy - r * .10 + .30 * r * _U ** 2, 0)).tolist() + P((cx + r * 1.2 * _U)[::-1], np.full(25, cy - r * 1.4)).tolist() if 0 else np.vstack([P(cx + r * 1.2 * _U, cy - r * .30 + .25 * r * _U ** 2, .010), P((cx + r * 1.2 * _U)[::-1], np.full(25, cy - r * 1.5), .010)]), np.clip(base * 1.0 + .22 * (1 - base), 0, 1)); c.unclip()          # light gathers low in the iris
        if s > 20 and not dull: c.clip(O(r * .94)); c.fill(P([cx - r * 1.2, cx + r * 1.2, cx + r * 1.2, cx - r * 1.2], [cy + r * 1.4, cy + r * 1.4, cy + r * .34, cy + r * .34], .010), base * .55); c.unclip()          # the lid's shadow on it
        if lamp: c.fill(O(r * .34), '#ffffff'); c.line(np.vstack([O(r * .72), O(r * .72)[:1]]), max(.8, s * .010), '#ffffff', taper=(0, 0), alpha=.8)
        elif kind == 'slit': c.fill(P(cx + r * .20 * np.cos(_A), cy + r * .92 * np.sin(_A), .011), ink)
        else: c.fill(O(r * F['pupil'] * 1.05), ink if not dull else ink * .8 + base * .2)
        g = F['light'] * min(1., k_ * F['iris'])
        if g > .08 and s > 15 and not lamp:
            c.fill(O(r * .30 * min(1.2, g), hx(r * .36), r * .40), '#ffffff')
            if s > 26: c.fill(O(r * .15 * min(1.3, g), hx(-r * .36), -r * .42), '#ffffff')
        if F['wet'] > .3 and s > 18: w_ = F['wet']; c.fill(O(r * .24 * w_, hx(-r * .30) + .004 * math.sin(f * .8), -r * .50), '#ffffff'); c.fill(O(r * .15 * w_, hx(r * .10), -r * .66), '#ffffff')
    if F['wet'] > .2: c.fill(np.vstack([P(x, lo + .020 * F['wet'] + .004 * np.sin(_U * 9 + f * .7)), P(x[::-1], lo[::-1] - .01)]), tone('#cfe9ff'), .85)
    if kind != 'blank' and own not in OWN: c.fill(np.vstack([P(x, up + .02), P(x[::-1], np.minimum(up, lo + (up - lo) * .84)[::-1])]), ink, .30)                                         # and on the white
    c.unclip()
    c.line(P(x, up + .004), thick * 1.12, ink, taper=(.32, .05), press=.15)
    fl = F['flick'] + (1. if liner else 0.)
    if fl > .2 and own not in OWN: c.line(P([x[-4], x[-1], x[-1] + .030 * fl], [up[-4] + .004, up[-1] + .004, up[-1] + .022 * fl]), thick * .85, ink, taper=(.05, .75))
    if s > 20: c.line(P(x[7:24], lo[7:24]), fine * 1.05, ink, taper=(.6, .1))
    if s > 24 and own not in OWN and F['press'] > .02: q = up + .034 + .012 * (F['up'] - 1); c.line(P(x[4:22], q[4:22]), fine * .8, skin[3], taper=(.5, .4))
    if F['bag'] > .1 and s > 14: c.line(P(x[4:20], lo[4:20] - .034), fine * 1.1, skin[3], taper=(.4, .4)); c.fill(np.vstack([P(x[3:21], lo[3:21] - .006), P(x[3:21][::-1], lo[3:21][::-1] - .040)]), skin[2], .7 * F['bag'])


def draw_brow(c, H, F, e, s, col, bw, li):
    if H.facing(.33 * e, .12) < .06: return
    o = F['one'] * (1 if e > 0 else 0); q = np.array([(.118 - F['near'], .121 + F['bin'] + o * .050), (.250 - F['near'] * .6, .162 + F['bin'] * .55 + F['bmid'] * .5 + o * .088), (.390, .190 + F['bmid'] + F['bout'] * .3 + o * .095), (.540, .146 + F['bout'] + o * .050)]); M = spl(q, n=7); M[:, 0] *= e
    if s < 13: c.line(H.P(M, .012), max(1.2, li * 1.2 * max(.7, bw)), col, taper=(.1, .5)); return
    n = len(M); t = np.linspace(0, 1, n); w = max(.34, bw) * F['thick'] * (.029 * np.interp(t, [0, .06, .35, .7, 1], [.72, 1., .95, .72, .04])); c.fill(H.P(np.vstack([M + np.c_[0 * w, w], (M - np.c_[0 * w, w])[::-1]]), .012), col)


def mouth_lines(F, f=0):
    u = -np.cos(_TH); p = np.maximum(1 - np.abs(u) ** F['n'], 0) ** (1 / F['n']); wob = F['wave'] * np.sin(u * 3.6 * PI + (f // 2) * 1.9) * (1 - u ** 8); c = -.665 + F['dy'] + F['smile'] * (np.abs(u) ** 1.9 - .30) + F['skew'] * u + wob - F['cat'] * (np.abs(np.sin(PI * u)) - .4) * (1 - .0 * u)
    if F['cat'] > .001: c = c + F['cat'] * np.exp(-(u / .16) ** 2) * .25
    return F['cx'] + F['w'] * u, c + F['hu'] * p, c - F['hd'] * p, p


def draw_mouth(c, H, F, s, ink, skin, li, lf, tone, f=0):
    near = 1 if H.facing(.3, -.6) > H.facing(-.3, -.6) else -1; turn = float(H.R[2, 2])
    if H.facing(.22 * near, -.60) < .10 or s < 8: return
    x, a, b, p = mouth_lines(F, f)
    if turn < .34: x = np.where(x * near < 0, x * max(0., (turn - .05) / .29), x * (1 + .55 * min(1., (.34 - turn) / .34)))               # from the side only the near half shows
    P = lambda x, y, dz=.004: H.P(np.c_[x, y], dz); h = F['hu'] + F['hd']; lw = max(1.1, li * 1.05) * F['lip'] ** .5 * (.75 if F['wave'] > .005 and h > .012 else 1.)
    if h < .012: c.line(P(x[1:-1], ((a + b) / 2)[1:-1]), lw, ink, taper=(.28, .28) if F['cat'] < .01 else (.1, .1))
    else:
        R_ = P(np.r_[x, x[::-1]], np.r_[a, b[::-1]]); tooth = tone('#f6efe6'); c.fill(R_, tone('#4a141c')); c.clip(R_)
        if F['tongue'] > .05 and s > 11: r = h * .50 * F['tongue']; c.fill(P(F['cx'] + F['w'] * .66 * np.cos(_A), b[16] + r * .16 + r * np.sin(_A)), tone('#c2525c')); s > 26 and c.line(P([F['cx'], F['cx']], [b[16] + r * .95, b[16] + r * .35]), lf * .8, tone('#8e3440'), taper=(.3, .6))
        if F['grit'] > .5 or F['teeth'] * h > .008:
            if F['grit'] > .5: c.fill(R_, tooth)
            else: d = np.minimum(F['teeth'] * h, (a - b) * .8); c.fill(P(np.r_[x, x[::-1]], np.r_[a + .01, (a - d)[::-1]]), tooth)
        if F['low'] * h > .008 and F['grit'] <= .5: d = np.minimum(F['low'] * h, (a - b) * .5); c.fill(P(np.r_[x, x[::-1]], np.r_[b - .01, (b + d)[::-1]]), tooth)
        if F['fang'] > .3 and s > 11:
            y0 = a - np.minimum(F['teeth'] * h, (a - b) * .8)
            for q in (-.56, .56):
                i = int(np.argmin(np.abs(-np.cos(_TH) - q))); l = h * .30 * F['fang']; w_ = F['w'] * .10; c.fill(P([x[i] - w_, x[i] + w_, x[i] + w_ * .1], [y0[i] + .006, y0[i] + .006, y0[i] - l]), tooth)
                if F['low'] > .1: y1 = b + np.minimum(F['low'] * h, (a - b) * .5); c.fill(P([x[i] * .86 - w_, x[i] * .86 + w_, x[i] * .86], [y1[i] - .006, y1[i] - .006, y1[i] + l * .8]), tooth)
        if F['grit'] > .5 and s > 13:
            m = a * .46 + b * .54; c.line(P(x[2:-2], m[2:-2]), lf * 1.1, ink, taper=(.08, .08))
            if s > 34:
                for q in np.linspace(-.72, .72, 7 if s > 60 else 5): i = np.interp(q, -np.cos(_TH), np.arange(33)); y_ = [np.interp(i, np.arange(33), a), np.interp(i, np.arange(33), b)]; c.line(P([F['cx'] + F['w'] * q] * 2, y_), lf * .55, tone('#a08c86'), taper=(.1, .1))
        c.unclip(); c.line(np.vstack([R_, R_[:2]]), lw * .95, ink, taper=(0, 0))
        if F['smile'] > .02 or F['smile'] < -.02 or F['grit'] > .5:                             # corners bite into the cheek
            for i, j in ((0, -1), (-1, 1)): c.line(P([x[i], x[i] + j * .018], [(a[i] + b[i]) / 2, (a[i] + b[i]) / 2 + np.sign(F['smile']) * .012]), lw, ink, taper=(.1, .6))
    if F['out'] > .3: r = .048 * F['out']; y0 = float((b[16])) + .006; T = np.array([(-1, .3), (-1.02, -.5), (-.75, -1.25), (0, -1.55), (.75, -1.25), (1.02, -.5), (1, .3)]) * [r, r] + [F['cx'] + .045, y0]; T = spl(T, n=5); c.fill(P(*T.T), tone('#e0707a')); c.line(P(*T.T), lw * .8, ink, taper=(.05, .05)); s > 16 and c.line(P([F['cx'] + .045] * 2, [y0 - .002, y0 - r * .9]), lf * .8, tone('#a83e4c'), taper=(.1, .5))
    if s > 22 and F['w'] > .05 and F.get('lipline', True): y = float(b.min()) - .062; F['out'] < .3 and y > -.955 and c.line(P([F['cx'] - .050, F['cx'] + .055], [y, y]), lf, ink, taper=(.5, .5))
    if F['fold'] > .1 and s > 15:
        for e in (-1, 1):
            if H.facing(.27 * e, -.5) > .08: q = F['w'] * .5 + .150; c.line(H.P(spl(np.array([(e * .185, -.405), (e * (q + .03), -.52), (e * (q + .045), -.665)]), n=5), .006), lf * (.8 + .5 * F['fold']), skin[3], taper=(.35, .5))


# ------------------------------------------------------------------ comic symbols.  The first lot lies on the skin, the second in the air round the head
def _drop(cx, cy, r, tail=2.1): t = np.linspace(0, 2 * PI, 29)[:-1]; k = np.maximum(np.sin(t), 0) ** 3; return np.c_[cx + r * np.cos(t) * (1 - .55 * k), cy + r * np.sin(t) * (1 + (tail - 1) * k)]


def _region(H, pts):
    """everything on the face above a curve given from left to right, in the picture"""
    q = spl(np.array(pts, float), n=6); q = q[[H.facing(x, y) > .03 for x, y in q]]
    if len(q) < 2: return None
    S = H.P(q); o = H.P3(np.array([(0., 0., .3), (0., 1., .3)])); u = (o[1] - o[0]) / (np.hypot(*(o[1] - o[0])) + 1e-6) * H.s * 1.6; w = np.array([-u[1], u[0]]) * .5; S = np.vstack([S[0] - w * np.sign((S[-1] - S[0]) @ w or 1) * (H.facing(*q[0]) < .3), S, S[-1] + w * np.sign((S[-1] - S[0]) @ w or 1) * (H.facing(*q[-1]) < .3)]); return np.vstack([S, S[-1] + u, S[0] + u])


def under_marks(c, H, M, s, skin, tone, f):
    if M.get('gloom'):
        k = M['gloom']; F_ = H.face(); c.clip(F_); b = tone('#5a6a9c')
        for y, al in ((.02, .16), (.14, .20), (.26, .24), (.40, .28)): R_ = _region(H, [(-.60, .50), (-.64, y + .10), (-.56, y - .01), (-.3, y), (0, y + .01), (.3, y), (.56, y - .01), (.64, y + .10), (.60, .50)]); R_ is not None and c.fill(R_, b, al * k)
        if s > 13:
            for i in range(9): x = -.50 + i * .125; y = .06 + .05 * ((i * 7) % 4) / 2; H.facing(x, .3) > .12 and c.line(H.P([(x, .62), (x, .30), (x, y)], .006), max(.8, s * .012), tone('#2c3558'), taper=(0, .6), alpha=.8 * k)
        c.unclip()
    if M.get('shade'): F_ = H.face(); c.clip(F_); R_ = _region(H, [(-.60, .50), (-.66, .10), (-.62, -.08), (-.42, -.15), (-.15, -.06), (0, -.10), (.15, -.06), (.42, -.15), (.62, -.08), (.66, .10), (.60, .50)]); R_ is not None and c.fill(R_, tone('#1d1626'), .62 * M['shade']); c.unclip()
    if M.get('blush'):
        k = M['blush']
        for e in (-1, 1):
            if H.facing(.40 * e, -.24) < .10: continue
            for r, al in ((1., .22), (.76, .24), (.5, .22)): c.fill(H.P(np.c_[.40 * e + .175 * r * np.cos(_A), -.235 + .088 * r * np.sin(_A)], .006), tone('#f0525e'), al * k)
            if s > 14:
                for q in (-.075, -.015, .045): c.line(H.P([(e * .40 + q + .020, -.195), (e * .40 + q - .012, -.275)], .008), max(.9, s * .014), tone('#c2303e'), taper=(.2, .3), alpha=.85 * k)
    if M.get('nosewrinkle') and s > 15:
        for y in (-.02, -.075): c.line(H.P(spl(np.array([(-.075, y - .02), (0, y + .012), (.075, y - .02)]), n=4), .02), max(.8, s * .013), skin[3], taper=(.4, .4))
        for e in (-1, 1): c.line(H.P(spl(np.array([(e * .11, -.33), (e * .19, -.40), (e * .22, -.50)]), n=4), .01), max(.8, s * .013), skin[3], taper=(.3, .5))
    if M.get('scuff'):
        for L in ([(.38, -.20), (.50, -.28)], [(.34, -.26), (.47, -.34)], [(-.50, -.33), (-.38, -.29)]): c.line(H.P(L, .008), max(1., s * .020), tone('#b23a3a'), taper=(.2, .5), alpha=M['scuff'])


def tear_marks(c, H, F, M, s, ink, tone, f):
    lw = max(.9, s * .016); wat, wl = tone('#bfe4ff'), tone('#3f6da8')
    def shape(P_, col, line=ink, k=1.): c.fill(P_, col, min(1., k)); c.line(np.vstack([P_, P_[:1]]), lw, line, taper=(0, 0), alpha=min(1., k))
    see = lambda x, y: H.facing(x, y) > .12
    if M.get('welltears'):
        for e in (-1, 1): see(.42 * e, -.1) and shape(H.P(_drop(e * .47, -.105, .034 * M['welltears'], 1.7), .012), wat, wl)
    if M.get('joytears'):
        for e in (-1, 1): see(.5 * e, 0) and shape(H.P(_drop(e * .56, -.03, .044 * M['joytears'], 1.8), .012), wat, wl)
    if M.get('tears'):
        for e in (-1, 1):
            if not see(.36 * e, -.2): continue
            y = np.linspace(-.055, -.90, 18); xx = .345 + .055 * np.sin((y + .05) * -2.2) - .10 * np.clip(-y - .55, 0, 1); w = (.020 + .010 * np.sin(y * 16 + f * .9)) * M['tears']; R_ = np.vstack([np.c_[e * (xx - w), y], np.c_[e * (xx + w), y][::-1]]); c.fill(H.P(R_, .012), wat, .92)
            if s > 15: c.line(H.P(np.c_[e * (xx - w), y], .012), lw * .8, wl, taper=(.1, .5)); c.line(H.P(np.c_[e * (xx + w), y], .012), lw * .8, wl, taper=(.1, .5))
            q = (f % 16) / 16.; c.fill(H.P(_drop(e * .345, -.12 - .62 * q, .022, 1.4), .014), '#ffffff', .9)


def over_marks(c, H, F, M, s, ink, tone, f):
    lw = max(.9, s * .016); wat, wl = tone('#bfe4ff'), tone('#3f6da8')
    def shape(P_, col, line=ink, k=1.): c.fill(P_, col, min(1., k)); c.line(np.vstack([P_, P_[:1]]), lw, line, taper=(0, 0), alpha=min(1., k))
    see = lambda x, y: H.facing(x, y) > .12; sd = 1 if H.facing(.5, 0) >= H.facing(-.5, 0) else -1
    if M.get('fountain'):
        for e in (-1, 1):
            if not see(.36 * e, -.05): continue
            u = np.linspace(0, 1, 16); w = .030 + .090 * u; x = e * (.50 + .62 * u); y = .02 + .30 * u - 1.05 * u ** 2 + .015 * np.sin(u * 14 - f * 1.3); o = H.P3(np.c_[e * .46, .0, .5][0][None]); Q = lambda x, y: np.c_[H.cx + (x * math.cos(-H.roll) - y * math.sin(-H.roll)) * H.s, H.cy - (x * math.sin(-H.roll) + y * math.cos(-H.roll)) * H.s]; off = H.P([(e * .46, .0)])[0] - Q(np.array([e * .50]), np.array([.02]))[0]
            R_ = np.vstack([Q(x, y + w * .5), Q(x, y - w * .5)[::-1]]) + off; shape(R_, wat, wl); s > 16 and c.line(Q(x[2:-2], y[2:-2]) + off, lw, '#ffffff', taper=(.3, .4))
    if M.get('sweat'):
        q = (f % 30) / 30.
        for x, y, r in ((.60, .06 - .06 * q, .034), (.52, -.40 - .05 * q, .027), (-.58, -.06 - .06 * q, .030)):
            if see(x, y): shape(H.P(_drop(x, y, r * M['sweat'], 1.9), .014), wat, wl)
    if M.get('drool'): i = F['cx'] + F['w'] * .72; shape(H.P(_drop(i, -.80 - .02 * math.sin(f * .3), .030, 3.2), .014), wat, wl)
    if M.get('bigvein') or M.get('vein'):
        def vein(P_, r):                                                                       # four bent strokes round a gap: skin pulled over a crossing vein
            for a in range(4): t = a * PI / 2 + .3; R2 = np.array([[math.cos(t), -math.sin(t)], [math.sin(t), math.cos(t)]]); q = spl(np.array([(.28, 1.), (.30, .52), (.52, .30), (1., .28)]), n=5) @ R2.T * r; c.line(P_ + q, max(2.2, r * .36), ink, taper=(.05, .05)); c.line(P_ + q, max(1.3, r * .23), tone('#e0303a'), taper=(.05, .05))
        o = H.P3(np.array([[sd * -.46, .66, .62]]))[0]; pulse = 1 + .10 * math.sin(f * .9); k = max(M.get('vein', 0), M.get('bigvein', 0)); vein(o, s * .115 * k * pulse)
        if M.get('bigvein'): vein(H.P3(np.array([[sd * .62, .98, .40]]))[0], s * .16 * M['bigvein'] * pulse)
    top = H.P3(np.array([[0, 0, 0.]]))[0]; T = lambda x, y: top + np.array([x, -y]) * s        # the air round the head: x right, y up, in the picture
    if M.get('bigsweat'): y = .52 - .10 * min(1., (f % 40) / 14.); P_ = T(0, 0) + _drop(.86 * sd, 0, .125 * M['bigsweat'], 2.3) * [s, -s] - [0, y * s]; shape(P_, wat, wl); c.line(T(.86 * sd - .06, y) + np.array([(0, 0), (.01, .06), (.05, .085)]) * s, lw * 1.4, '#ffffff', taper=(.2, .4))
    if M.get('steam') or M.get('puff') or M.get('gasps'):
        def cloud(P_, r, k, col='#ffffff'): Q = [P_ + r * np.array([x, y]) + r * q * np.c_[np.cos(_A), np.sin(_A)] for x, y, q in ((0, 0, .62), (.55, .12, .44), (-.52, .14, .42), (.12, -.36, .46))]; [c.line(np.vstack([q, q[:1]]), lw * 1.6, tone('#6b6072'), taper=(0, 0), alpha=k) for q in Q]; [c.fill(q, col, k) for q in Q]
        if M.get('steam'):
            for i, x in enumerate((-.95, .15, 1.)): q = ((f + i * 7) % 20) / 20.; cloud(T(x * (1 + .15 * q), 1.22 - .35 * abs(x) + .45 * q), s * (.10 + .11 * q), (1 - q ** 2) * M['steam'])
        o = H.P3(np.array([[F['cx'], -.70, .98]]))[0]; dx = float(np.clip((H.R @ np.array([0, 0, 1.]))[0], -1, 1)); dx = dx if abs(dx) > .25 else .55 * sd
        for n_, per in (('puff', 34), ('gasps', 16)):
            if M.get(n_): q = ((f + 5) % per) / per; q < .85 and cloud(o + np.array([dx * (.30 + .55 * q), .08 - .10 * q]) * s, s * (.07 + .09 * q), (1 - q) ** .7 * M[n_])
    if M.get('bubble'): r = (.13 + .06 * math.sin(f * .20)) * M['bubble']; o = H.P3(np.array([[.06 * sd, -.44, .92]]))[0] + np.array([sd * r * 1.25, r * .15]) * s; P_ = o + r * s * np.c_[np.cos(_A), np.sin(_A)]; c.fill(P_, wat, .72); c.line(np.vstack([P_, P_[:1]]), lw, wl, taper=(0, 0)); c.line(o + r * s * .66 * np.c_[np.cos(_A[13:17]), np.sin(_A[13:17])], lw * 1.5, '#ffffff', taper=(.3, .3))
    if M.get('sparkle'):
        for i, (x, y, r) in enumerate(((.98, .52, .15), (1.16, .20, .085), (-1.02, .30, .11))): q = .72 + .28 * math.sin(f * .5 + i * 2); P_ = T(x, y) + _starp(0, 0, r * s * q * M['sparkle'], 4, .20); c.line(np.vstack([P_, P_[:1]]), lw * 2.2, tone('#b8741a'), taper=(0, 0)); c.fill(P_, '#fff3a6')
    if M.get('hearts'):
        for i, (x, y, r) in enumerate(((.98, .30, .13), (-1.00, .55, .10), (1.12, .78, .08))): q = ((f + i * 9) % 30) / 30.; P_ = T(x + .04 * math.sin(f * .3 + i), y + .25 * q) + _heart(0, 0, r * s) * [1, -1]; shape(P_, tone('#f0496e'), ink, M['hearts'] * (1 - q ** 3))
    for n_, g in (('question', '?'), ('exclaim', '!')):
        if M.get(n_):
            o = T(1.00 * sd, .78 + .03 * math.sin(f * .4)); k = s * .24 * M[n_]; Z = spl(np.array([(-.42, -.42), (-.30, -.85), (.12, -.98), (.46, -.66), (.30, -.24), (.02, .02), (.0, .34)]), n=6) if g == '?' else np.array([(.06, -1.), (.03, -.3), (0, .30)]); d = o + k * np.array([0, .72]) + k * .17 * np.c_[np.cos(_A), np.sin(_A)]
            c.line(o + Z * k, k * .52, ink, taper=(0, 0)); c.line(np.vstack([d, d[:1]]), k * .24, ink, taper=(0, 0)); c.line(o + Z * k, k * .28, '#ffd23c', taper=(0, 0)); c.fill(d, '#ffd23c')
    if M.get('shocklines'):
        for i in range(11): a = PI * (.06 + .88 * i / 10); r0, r1 = 1.50 + .06 * (i % 2), 1.86 + .16 * ((i * 5) % 3); c.line(np.array([T(r0 * math.cos(a) * .84, r0 * math.sin(a)), T(r1 * math.cos(a) * .84, r1 * math.sin(a))]), max(1.4, s * .040), tone('#2a2440'), taper=(.05, .6), alpha=M['shocklines'])


def eye_flame(c, H, F, s, iris, f, k, own=None):
    """the fire that streams from the eyes of a player in the zone"""
    glow_ = glow(iris, .85); lit = glow(iris, 1.) * .65 + .35
    for e in (-1, 1):
        if H.facing(.33 * e, 0.) < .06: continue
        sd = e
        for j, (l, w, col, al) in enumerate(((.95, .125, glow_, .50), (.72, .080, lit, .75), (.46, .036, np.ones(3), .95))):
            u = np.linspace(0, 1, 16); x = e * .36 + sd * l * u * .95; y = .012 + .34 * l * u ** 1.5 + (.045 * u) * np.sin(u * 7 - f * .9 + j + e); w_ = w * (1 - u) ** .8 * (.75 + .25 * np.sin(u * 11 - f * 1.4)); o = H.P([(e * .36, .012)])[0]; Q = o + np.c_[(np.r_[x, x[::-1]] - e * .36), -(np.r_[y + w_, (y - w_)[::-1]] - .012)] * s; c.fill(Q, col, al * k)


# ------------------------------------------------------------------ the hooks: the old drawing does head, nose, beard and hair; the new one eyes, brows, mouth and symbols
KEYS = ('face', 'eyes', 'mouth', 'brows', 'marks', 'blink', 'talk'); OLD = ('calm', 'firm', 'smile', 'grin', 'shout', 'rage', 'sad'); _now = dict(F=None, f=0)
def wanted(x):
    """the numbers for this expression, or None for the old look"""
    x = x or {}
    if any(x.get(k) for k in ('shut', 'wide', 'dead', 'peek')) and not any(k in x for k in KEYS): return None
    m = x.get('mood', 'calm')
    if m in OLD and not any(k in x for k in KEYS): return None
    k = {q: v for q, v in x.items() if q in KEYS[1:] or q in NEUTRAL or q in ('look', 'kind')}; return face(x['face'] if x.get('face') else m, **k)


class _Mute:
    """the head as the old drawing sees it: with nowhere to put brows or a mouth"""
    def __init__(s, H): s.__dict__['H'] = H
    def __getattr__(s, n): return getattr(s.H, n)
    def facing(s, x, y): return -1. if (x == 0 and y == -.665) or (y == .18 and abs(abs(x) - .33) < 1e-6) else s.H.facing(x, y)


def _none(*a, **k): pass
_marksF = fh.face_marks
def _face_marks(cel, H_, char, s, li, lf, ink, skin, hi, pal, expr, sd):
    F = _now['F']
    if F is None: return _marksF(cel, H_, char, s, li, lf, ink, skin, hi, pal, expr, sd)
    keep = rn._shut; rn._shut = _none; f = _now['f']; me = WHO.get(char, {}); tone = lambda c: (rgb(c) if isinstance(c, str) else np.asarray(c, float)) * pal.mul + pal.add; M = F['marks']; ink_ = rgb(ink) if isinstance(ink, str) else np.asarray(ink, float); iris = np.asarray(tone(fh.IRIS[char]), float)
    try: _marksF(cel, _Mute(H_), char, s, li, lf, ink, skin, hi, pal, dict(shut=1, mood='none'), sd)
    finally: rn._shut = keep
    own = me.get('eyes'); own = own if own in OWN or own == 'dot' else None; under_marks(cel, H_, M, s, skin, tone, f)
    if F['cheek'] > .2 and s > 15:
        for e in (-1, 1): H_.facing(.36 * e, -.15) > .1 and cel.line(H_.P(spl(np.array([(e * .22, -.098), (e * .33, -.122), (e * .45, -.090)]), n=5), .006), lf * (.7 + .5 * F['cheek']), skin[3], taper=(.4, .4))
    if F['crease'] > .15 and s > 14:
        for e in (-1, 1): cel.line(H_.P([(e * .034, .175 + F['bin'] * .5), (e * .026, .10 + F['bin'] * .5), (e * .044, .035)], .012), lf * (.6 + .7 * F['crease']), skin[3], taper=(.35, .45))
    if M.get('shade'): skin = [q * .5 for q in skin]
    for e in (-1, 1): draw_eye(cel, H_, F, e, s, ink_, iris, skin, li, lf, tone, own, me.get('eyes') in ('liner', 'star'), f)
    if me.get('eyes') == 'star' and s > 13:
        for e in (-1, 1): H_.facing(.33 * e, .1) > .08 and cel.line(H_.P(spl(np.array([(e * .16, .078), (e * .27, .121), (e * .40, .133), (e * .55, .088)]), n=5), .012), s * .050, tone('#f0602c'), taper=(.3, .4), press=0)
    if own is None and me.get('eyes') == 'star' and F['close'] < .5 and F['kind'] in ('normal', 'flow') and s > 13:
        for e in (-1, 1): H_.facing(.33 * e, 0) > .1 and cel.fill(H_.P(_starp(e * (.328 + F['lookx'] * e * .072), F['looky'] * .042, .042, 4, .22), .012), '#ffffff')
    bw = me.get('brow', 1.); bc = np.asarray(tone(me.get('browcol', fh.HAIR[char][3]) if bw > .1 else fh.HAIR[char][3]), float)
    for e in (-1, 1): draw_brow(cel, H_, F, e, s, bc, bw if bw > .1 else .42, li)
    if own == 'dot' and s > 13:                                                                  # and white dabs high above them
        for e in (-1, 1):
            if H_.facing(.33 * e, .2) < .08: continue
            d = np.array([(.24, .235 + F['bin'] * .7), (.32, .285 + F['bmid'] * .6 + F['bin'] * .3), (.42, .27 + F['bmid'] * .5 + F['bout'] * .3), (.47, .235 + F['bout'] * .7)]) * [e, 1]; Z_ = H_.P(spl(d, n=5), .010); cel.line(Z_, s * .105, ink_, taper=(.25, .25), press=0); cel.line(Z_, s * .068, '#dfe5ee', taper=(.25, .25), press=0)
    draw_mouth(cel, H_, F, s, ink_, skin, li, lf, tone, f); tear_marks(cel, H_, F, M, s, ink_, tone, f)                       # tears run under the hair


def _jaw_drop(H, k):
    """the lower face pulled down: a mouth this wide needs a longer jaw"""
    H = copy.copy(H); P0 = H.P3
    def P3(Q): Q = np.array(Q, float); y = Q[..., 1]; Q[..., 1] = y - k * np.clip((-.50 - y) / .50, 0, 1) * np.where(Q[..., 2] > -.2, 1., .3); return P0(Q)
    H.P3 = P3; return H


_posed = fh.posed
def posed(char, hi):
    H = _posed(char, hi); F = _now['F']; return _jaw_drop(H, F['jaw']) if F is not None and F['jaw'] > .005 else H


_drawF = fh.draw
def _draw(char, hi, roi, D):
    F = wanted(D.expr) if char in fh.IRIS and char in fh.HAIR else None; keep = dict(_now); _now.update(F=F, f=D.fx['f'])
    try:
        L = _drawF(char, hi, roi, D); s = hi['s']
        if F is None or s < 7.5 or not F['marks']: return L
        H = fh.posed(char, hi); front = hi['R'][2, 2] > -.35; x0, y0, x1, y1 = roi; c = Cel(x1 - x0, y1 - y0, x0, y0, ss=2); pal = D.pal; tone = lambda q: (rgb(q) if isinstance(q, str) else np.asarray(q, float)) * pal.mul + pal.add
        if F['marks'].get('flame') and front: eye_flame(c, H, F, s, np.asarray(tone(fh.IRIS[char]), float), D.fx['f'], F['marks']['flame'])
        ink = rgb(D.ink) if isinstance(D.ink, str) else D.ink; M = F['marks'] if front else {q: v for q, v in F['marks'].items() if q in ('bigsweat', 'steam', 'question', 'exclaim', 'shocklines', 'sparkle')}; over_marks(c, H, F, M, s, ink, tone, D.fx['f']); G = c.rgba(); return G + L * (1 - G[..., 3:])
    finally: _now.clear(); _now.update(keep)


fh.face_marks, fh.posed, fh.draw = _face_marks, posed, _draw


# ------------------------------------------------------------------ pictures of it all
def shot(who='ace', h=PI, w=300, hh=330, foc=2700, f=8, bg='#efd9c2', dz=0., **x):
    from duel import arena; F = arena.who(who) if who in arena.SPECS else mt_.ALL[who](); z = F.body['H'] * .905 + dz; cam = Camera3D((0, -3., z), (0, 0, z), focal=foc, cx=w / 2, cy=hh / 2); cam.w, cam.h = w, hh; F.pose('stand').place(0, 0, 0, heading=h); L = F.draw(cam, f, light=(-.5, .7, .45), expr=x); return comp.over(np.zeros((hh, w, 3), np.float32) + rgb(bg), L)


def _job(a): cv2.setNumThreads(1); return shot(**a)
def _pool(J):
    from multiprocessing import Pool
    from duel import faces as me
    with Pool(4) as p: return p.map(me._job, J, chunksize=2)


def _label(im, t, size=.62):
    h, w = im.shape[:2]; im = np.ascontiguousarray(comp.to8(im, 0)); im[-34:] = (74, 42, 52)[::1]; (tw, th), _ = cv2.getTextSize(t, cv2.FONT_HERSHEY_DUPLEX, size, 1); cv2.putText(im, t, ((w - tw) // 2, h - 11), cv2.FONT_HERSHEY_DUPLEX, size, (246, 238, 226), 1, cv2.LINE_AA); return im


def board(items, dst, cols, who='ace', **k):
    """items: (label, expression)"""
    R = _pool([dict(dict(who=who, **k), **x) for _, x in items]); R = [_label(r, t.replace('_', ' ')) for r, (t, _) in zip(R, items)]; bl = np.full_like(R[0], 60); R += [bl] * (-len(R) % cols); g = 6; R = [cv2.copyMakeBorder(r, g, g, g, g, cv2.BORDER_CONSTANT, value=(52, 30, 38)) for r in R]; comp.save(dst, np.vstack([np.hstack(R[i:i + cols]) for i in range(0, len(R), cols)]), 93); print(dst)


Q = 'qa/duel/faces_%s.jpg'
def eyes(who='u13'): board([(n, dict(eyes=n)) for n in EYES], Q % 'eyes', 7, who, foc=5200, hh=250, w=340, dz=.040)
def mouths(who='c14'): board([(n, dict(mouth=n)) for n in MOUTHS], Q % 'mouths', 7, who, foc=3500, w=300, hh=280, dz=-.055)
def brows(who='u21'): board([(n, dict(brows=n)) for n in BROWS], Q % 'brows', 5, who, foc=3800, w=340, hh=290, dz=.03)
def marks(who='b06'): board([(n, dict(marks=n)) for n in MARKS], Q % 'marks', 6, who, foc=1900, hh=340, dz=.04)
def emotions(who='u21', h='1'): board([(n, dict(mood=n, blink=0)) for n in EMOTIONS], Q % ('emotions_' + who), 10, who, h=PI * float(h), foc=2050, w=270, hh=330, dz=.05)
CAST = 'm11 b03 p06 c14 f13 u23 b06 ace m9 p08 c07 manager f22 u08 b10 p03 u55 b76 f07 c08 m23 p20 c04 u10 f10 b04 c36 p59 u13 b00 f35 c05 b08 u06 m50 p04 b13 f08 u21 c30 p10 b02 u01 p98 f32 c09 b22 u17 f16 p33 c20 b99 u25 f04 p77 b05 u05 c02 f19 m9 b16'.split()
def cast(): board([(n, dict(mood=n, blink=0, who=CAST[i % len(CAST)], h=PI * (1, 1.14, .86)[i % 3])) for i, n in enumerate(EMOTIONS)], Q % 'cast', 10, foc=1950, w=270, hh=330, dz=.06)


def change():
    """blinking, talking and turning from one feeling to the next, frame by frame"""
    B = [i for i in range(400) if blink(i) == .55][0]; k = dict(foc=2050, w=230, hh=300, dz=.045)
    A = [(f'frame {i + 1}', dict(k, who='c14', mood='smile', blink=blink(B - 2 + i))) for i in range(10)]; T = 'pasu wo dase!'; A += [(str(talk(3 * i, T)), dict(k, who='manager', mood='calm', brows='angry', talk=talk(3 * i, T))) for i in range(10)]
    for w, S in (('b06', ((0, 'calm'), (12, 'shocked'))), ('u21', ((0, 'sad'), (12, 'laugh'))), ('p20', ((0, 'smile'), (12, 'flow')))): A += [(f'frame {i}', dict(k, who=w, f=10 + i, **feel(10 + i, *S, blinks=False))) for i in range(10)]
    board(A, Q % 'change', 10)


REEL = (('c14', 1.05, ((0, 'calm'), (40, 'surprised'), (72, 'laugh'), (124, 'smug'), (160, 'determined'))), ('b06', .95, ((0, 'bored'), (36, 'confused'), (72, 'annoyed'), (110, 'furious'), (152, 'battle_cry'))),
        ('u21', 1.05, ((0, 'smile'), (44, 'shocked'), (80, 'teary'), (112, 'sobbing'), (156, 'relieved'))), ('p20', .95, ((0, 'thinking'), (40, 'excited'), (84, 'determined'), (112, 'flow'), (152, 'hungry'))))
def _cell(a):
    cv2.setNumThreads(1); f, i = a; w, h, S = REEL[i]; now = [n for t, n in S if t <= f][-1]; talks = dict(mood='x', talk=talk(f, 'mada mada, kore kara da!', 6)) if i == 0 and f < 40 else {}; k = feel(f, *S, blinks=True); talks and k.update(talk=talks['talk'])
    im = shot(w, h * PI, 540, 540, 3300, f, ('#efd9c2', '#cfe0ea', '#e6dcc4', '#d8d3e8')[i], dz=.05, **k); return _label(im, now.replace('_', ' '), .9)


def reel(n='192', dst='qa/duel/faces_reel.mp4'):
    """four players, eight seconds, drawn on twos"""
    from multiprocessing import Pool
    from duel import faces as me; import subprocess
    J = [(f, i) for f in range(0, int(n), 2) for i in range(4)]
    with Pool(4) as p: R = p.map(me._cell, J, chunksize=8)
    P = subprocess.Popen(['.mm/env/bin/ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1080x1080', '-r', '12', '-i', '-', '-r', '24', '-c:v', 'libx264', '-crf', '17', '-pix_fmt', 'yuv420p', dst], stdin=subprocess.PIPE)
    for i in range(0, len(R), 4): P.stdin.write(np.vstack([np.hstack(R[i:i + 2]), np.hstack(R[i + 2:i + 4])]).tobytes())
    P.stdin.close(); P.wait(); print(dst)


if __name__ == '__main__':
    from duel import faces as me
    getattr(me, sys.argv[1])(*sys.argv[2:])
