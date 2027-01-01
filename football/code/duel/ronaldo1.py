"""RONALDO in the dark: a looping upright Short.  The voice decides the timing (out/ronaldo1/voice.json).
  python -m duel.ronaldo1 words | look [FROM TO STEP] | big SEC SEC ... | still SEC | render | patch FROM TO         -> out/ronaldo1
Take 1: you in goal with the light switch; the cross; black; light.  Take 2: the night camera's replay, frozen in the air, back to the kick and along the path he worked out.  Take 3 is the run-up to the first picture."""
from duel.looper import *
from duel.faces import feel
from duel.goal import siu_move, SIU
SCRIPT = [(0.05, "You can't *stop *Ronaldo by turning *off the *lights."), (3.36, "They tested it in *2011."), (5.59, "You're the *goalkeeper."), (6.93, "Someone *crosses the ball to him."), (8.93, "And just as it's *kicked, everything goes *black."), (12.01, "You can't see the *ball."), (13.34, "You can't see the *goal."), (14.68, "You can't even see your own *hand."), (17.18, "Then the *lights come back *on."), (18.69, "And the ball is *in the *net."), (22.31, "He used his *shoulder."), (23.9, "How did he do that in the *dark?"), (25.45, "He only saw the man *kicking."), (27.23, "That was *enough."), (28.35, "His *brain did the rest."), (30.21, "Don't *believe it?"), (31.22, "Turn them *off *again.")]
F_ = Film('ronaldo1', SCRIPT, 32.31); said, at, N = F_.said, F_.at, F_.N

# you wear a goalkeeper's gloves in this film
from duel.kimmich import PersonBody
_hand = PersonBody.hand
def _gloved(self, s): keep = self.sp['skin']; self.sp['skin'] = 'kitwhite'; _hand(self, s); self.sp['skin'] = keep
PersonBody.hand = _gloved

# ------------------------------------------------------------------ when
OFF0 = at('off'); ALL0 = at('lights', 0, .10); ON0 = at('they') - 1; YEAR = at('2011'); YOU_ = at("you're"); CRO = at('someone'); KICK = at('kicked', 0, .27); DK = KICK + 1; EYES = at('ball', 1, -.55); GOAL_ = at('goal'); HAND = at('hand'); ON = at('back', 0, .05); NET_ = at('net')
CUT = at('he', 0) - 4; SHO = at('shoulder'); HOW = at('how'); SAW = at('he', 2) - 3; KICK2 = at('kicking'); ENO = at('enough'); BRA = at('brain'); SO = at("don't") - 5; BEL = at('believe'); AG = at('again'); LP = N - SO

# ------------------------------------------------------------------ who and where.  The goal is at x = 0; he attacks along +x
FM = {}
def fig(n):
    if n not in FM: FM[n] = dict(you=person, ron=lambda: who('ronaldo'), man=lambda: rn.Fig('crowd', spec=dict(kit=1, cloth='kitwhite', shorts='dblk', sock='kitwhite', trim='dblk', skin='skinl', boot='dblk', haircol=['#6b5a4a', '#3b2d25', '#201812', '#0c0806']), body=dict(H=1.80, heads=7.4, sw=.100), seed=4))[n]()
    return FM[n]


XY, YY = -.80, -.34; XS_, YS_ = -2.20, .76; XL, YL = -1.55, .78; BOX = V(XY - .42, YY + .60, 1.10)                     # you; where he waits at the switch scene; where he lands his Siuuu; the switch box
T = 30; C0 = (-9.4, -9.6); MAN = move('long_shot', C0, h=-1.02, left=False, goal=(8., 2.), T=T, arc=3.)
AIR = [(-14, 0, 'io'), (-9, P(READYUP, root=(0, 0, -.16), pel=(24, 0, 0), wst=(12, 0, 0), hL=(.34, -.62, -.36), hR=(.34, -.62, -.36), gL='fist', gR='fist'), 'out')]
CHEST = P(B0, root=(0, 0, .02), pel=(-8, 0, 22), wst=(-8, 0, 12), cst=(-6, 6, 26), nck=(0, -8, -8), hed=(2, -12, -12), hL=(.72, -.10, .10), hR=(.58, -.52, -.36), eL=(.8, -.6, .2), eR=(.8, -.6, .2), gL='open', gR='open', fL=(.10, .10, .18), fR=(.09, -.30, .34), kL=(.2, 1, .1), kR=(.2, 1, -.4), tL=(6, -50, 0), tR=(6, -80, 0))
HD = move('header', (-5.2, .9), h=E_ - .10, goal=(2.3, 1.35), T=11); HD.keys = [HD.keys[0], HD.keys[1], (-3, P(CHEST, cst=(-14, 4, 12), hL=(.66, .20, .34), hR=(.62, -.10, .20)), 'in'), (0, CHEST, 'out'), (5, P(CHEST, cst=(4, 4, 20), nck=(0, 0, -6), hed=(4, 0, -10)), 'io'), *HD.keys[-2:]]; HD.__dict__['jump'] = (-9, 9, .62)
def man(q):
    """the man who crosses: waits, then runs up"""
    k = MAN.at(max(q, -28.)); return k if q > -22 else (mix_pose(idle(STAND_, q), k[0], sm(-28, -22, q)), *k[1:])


STAND_ = P(POSES['contra'], pel=(4, 0, 0), cst=(2, 0, 0), hL=(.30, .10, -.90), hR=(.30, .10, -.90))
_S = {}
def spots():
    """where foot, shoulder and ball meet"""
    if not _S: k = Skel(fig('ron').body, *HD.at(0)); _S['sho'] = k.sh['R'] + V(.08, -.10, .15); _S['man'] = MAN.touch(fig('man').body)
    return _S


def ball(q):
    """q = pictures from the moment the ball meets his shoulder; the cross leaves at -T"""
    s = spots(); a, b = s['man'], s['sho']; g = V(1.25, 1.90, 1.15)
    if q <= -T: return a.copy()
    if q < 0: u = (q + T) / T; p = a + (b - a) * u; p[2] += 3.1 * 4 * u * (1 - u); p[0] += -1.1 * 4 * u * (1 - u); return p
    if q < 11: u = q / 11.; p = b + (g - b) * u; p[2] += .25 * 4 * u * (1 - u); return p
    t = q - 11; return V(1.55 - .35 * (1 - math.exp(-t * .12)), 1.90 - .02 * min(t, 14), .13 + 1.02 * abs(math.cos(min(t, 26) * .24)) * math.exp(-t * .10) * (t < 26))


def lit(g):
    """how bright the two lamp masts and everything else are"""
    if g < 0: return 1., 1., 1.
    st_ = lambda a: 1. if g < a else 0.
    if g < ON0: return st_(OFF0 + 3), st_((OFF0 + ALL0) // 2 + 2), .25 * st_(ALL0) + .30 * st_(OFF0 + 3) + .45 * st_((OFF0 + ALL0) // 2 + 2)
    k = g - ON0
    if k < 14: return float(k >= 3 and k != 5), float(k >= 7 and k != 9), .5 * (k >= 3 and k != 5) + .5 * (k >= 7 and k != 9)
    if g < DK: return 1., 1., 1.
    if g < ON: return 0., 0., 0.
    k = g - ON; return float(k >= 1 and k != 3), float(k >= 5 and k != 7), .5 * (k >= 1 and k != 3) + .5 * (k >= 5 and k != 7)


LEV = lambda g: 1 - sm(OFF0 - 1, OFF0 + 3, g) * (1 - sm(ON0 - 1, ON0 + 3, g))                     # the lever: 1 up, 0 down
def knob(g): a = (LEV(g) - .5) * 2 * 1.02; return BOX + V(.09 + .24 * math.cos(a), 0, .26 * math.sin(a))


STAND = P(POSES['contra'], pel=(0, 0, 0), cst=(-2, 0, 0), hL=(.24, .02, -.95), hR=(.24, .02, -.95), fL=(.130, .02, .043), fR=(.130, -.02, .043))
KEEP_ = P(READY, root=(0, 0, -.07)); SEE = P(STAND, cst=(4, 0, 0), hR=(.0, .62, .34), eR=(1, -.3, -.5), gR='splay', hL=(.34, .20, -.70), gL='open', nck=(2, 0, 0))
def you(g):
    """you: hand on the lever, then the keeper, then the hand you can't see, then a look round"""
    F = fig('you'); z = .010 * math.sin(g * .11); hold = sm(-LP + 8, -LP + 20, g) if g < 0 else 1 - sm(ON0 + 5, ON0 + 14, g); k = sm(ON0 + 10, ON0 + 24, g); p = idle(mix_pose(STAND, KEEP_, k * (1 - sm(DK + 8, DK + 22, g))), g)
    if k > 0 and g < DK: p = P(p, root=(.012 * math.sin(g * 1.9) * k, 0, -.07 * k))
    if hold > 0: w = Skel(F.body, p, XY, YY, 0, W_).wr['R']; p = P(reach(F, p, XY, YY, 0, W_, R=w * (1 - hold) + (knob(g) + [.05, 0, 0]) * hold), gR='fist')
    if g > DK:
        u = sm(HAND - 12, HAND - 2, g); v = sm(NET_ - 10, NET_ + 1, g); a = .55 * sm(GOAL_ - 9, GOAL_ - 1, g) * (1 - sm(HAND - 14, HAND - 5, g)); wv = .07 * math.sin(g * .55) * u * (g < ON)
        p = mix_pose(p, P(SEE, hR=(.34 + wv, .56, .30)), u * (1 - v)); p = P(p, hed=(0, 0, -52 * a + 8 * math.sin(g * .22) * (1 - u) * (g < ON)), nck=(2, 0, -26 * a))
        if v > 0: p = mix_pose(p, P(STAND, cst=(4, 0, 34), nck=(4, 0, 30), hed=(4, 0, 44), wst=(0, 0, 18), hL=(.42, .30, -.40), hR=(.42, .30, -.40), gL='splay', gR='splay'), v)
    return p, XY, YY, 0., W_


def you_face(g):
    if g < OFF0: return dict(mood='calm')
    if g < YOU_: return dict(mood='calm')
    if g < DK: return dict(mood='nervous')
    if g < NET_ - 12: return dict(mood='scared' if g < ON else 'surprised')
    return dict(mood='shocked')


# ---- what he does while you hold the switch: arms crossed, a shrug, "go on then", a finger that says no, a laugh, a look at the lamps
ARMS = dict(hL=(-.20, .26, -.30), hR=(-.20, .33, -.22), eL=(1, .20, -.45), eR=(1, .20, -.45), gL='flat', gR='flat'); HANG = lambda k: {'h' + k: (.13, .05, -.97), 'e' + k: (.5, -1, 0), 'g' + k: 'relax'}
CROSS = P(POSES['contra'], pel=(0, 0, 0), wst=(-2, 0, 0), cst=(-6, 0, 0), nck=(0, 0, 0), hed=(-3, 0, 0), fL=(.150, .03, .043), fR=(.150, -.03, .043), **ARMS); COCK = P(CROSS, pel=(0, 0, 5), cst=(-7, 0, 6), nck=(0, 5, -4), hed=(-4, 9, -7))
SHRUG = P(CROSS, cst=(-3, 0, 0), hL=(.34, .40, -.34), hR=(.34, .40, -.34), eL=(.1, -.5, -1), eR=(.1, -.5, -1), gL='open', gR='open', wL=(0, -60, 0), wR=(0, -60, 0), cL=(8, 0), cR=(8, 0), hed=(0, 12, 0))
COME = P(CROSS, cst=(-6, 0, -6), hL=(.34, .52, -.16), eL=(.5, -.5, -1), gL='open', hed=(-4, -8, 4), hR=(-.16, .26, -.34), eR=(1, .1, -.45), gR='flat')
WAG = lambda g: P(CROSS, cst=(-4, 0, 8), hR=(.36 + .10 * math.sin(g * 1.05), .36, .26), eR=(.8, -.2, -1), gR='point', hed=(0, 6 + 4 * math.sin(g * 1.05), -6 + 7 * math.sin(g * 1.05)), **HANG('L'))
LAUGH = lambda g: P(CROSS, pel=(-4, 0, 0), wst=(-6, 0, 0), cst=(-11 + 2.5 * math.sin(g * 1.6), 0, 0), nck=(-6, 0, 0), hed=(-11, 4, 0), cL=(3 * math.sin(g * 1.6), 0), cR=(3 * math.sin(g * 1.6), 0), **ARMS)
LAMPS = P(CROSS, cst=(-9, 0, 0), nck=(-9, 0, 0), hed=(-13, 0, 12))
_b = lambda w, k=0: at(w, k) - N                                                                 # a word of the last scene on the clock of the first
SHOW = lambda g: [(-LP, CROSS, 'hold'), (_b('believe') - 5, CROSS, 'out'), (_b('believe'), SHRUG, 'hold'), (_b('turn') - 5, SHRUG, 'out'), (_b('turn') + 1, P(COME, gL='fist' if math.sin(g * .9) > .2 else 'open'), 'hold'), (-9, COME, 'io'), (-2, COCK, 'hold'), (5, COCK, 'out'), (11, WAG(g), 'hold'), (at('ronaldo') + 6, WAG(g), 'out'), (at('ronaldo') + 12, LAUGH(g), 'hold'), (OFF0 + 1, LAUGH(g), 'out'), (OFF0 + 6, LAMPS, 'hold'), (ALL0 + 6, LAMPS, 'io'), (ALL0 + 14, CROSS, 'hold'), (ALL0 + 99, CROSS)]
def ron(g): return idle(seq(g, SHOW(g)), g), XS_, YS_, 0., E_ - .06
def ron_face(g): return feel(g, (-LP, 'bored'), (_b('believe') - 4, 'sceptical'), (_b('turn') - 4, 'playful'), (-9, 'smug'), (7, 'cocky'), (at('ronaldo') + 7, 'laugh'), (OFF0 + 3, 'surprised'), (ALL0 - 1, 'evil'), blinks=False)


RG = (.30, .78)
def ron2(g):
    """in the dark he stands behind you, and then the grin comes past you"""
    u = sm(at('then') + 2, ON + 3, g) ** 1.4; return P(idle(CROSS, g), hed=(-4, 0, 6), nck=(0, 0, 6)), RG[0] - 2.5 * u, RG[1] + .55 * u, 0., W_ - .16


LND = NET_ + 13; SIU0 = ON - 6                                                                    # both feet on the ground again
def ron3(g):
    """the Siuuu: he runs away from us, jumps, half a turn, and lands facing us"""
    q, x, y, z, h = siu_move(g - SIU0, LND - SIU0, ((-1.9, -4.2), (-.25, -1.9))); return q, XL + y, YL - x, z, h + E_


# ------------------------------------------------------------------ the clock of the replay: pictures from the contact
def rq(g): return float(np.interp(g, [CUT, SHO - 2, SHO + 4, SAW, SAW + 15, ENO + 2, ENO + 6, SO - 12, SO + 8], [-17, -1.5, 0, 0, -T - 1.2, -T + .0, -T + 1.0, -1.5, 0]))
def colour(g): return sm(SAW + 9, SAW + 15, g) * (1 - sm(ENO + 1, ENO + 3, g))                  # until the kick the lamps were on

# ------------------------------------------------------------------ the camera
t_ = lambda f: f / 24.
YOUP = lambda g: V(XY, YY, 0); MANP = lambda g: V(man(min(g - KICK, 8))[1], man(min(g - KICK, 8))[2], 0); BNET = lambda g: V(1.3, 2.2, 0); RONP = lambda g: V(XS_, YS_, 0)
K1 = [(t_(-LP) - .1, 'Y', (-.60, .46, 1.34), -1, 3, 3.3, 1640, .00, 'S', .003), (t_(-LP) + 1.1, 'Y', (-.62, .48, 1.34), -1, 3, 3.15, 1660, .00, 'S', .003),
      (0., 'Y', (-.66, .50, 1.34), 0, 3, 2.95, 1700, .00, 'S', .003),                            # the first picture: your hand on the switch, he looks at you
      (said('off'), 'Y', (-.80, .62, 1.38), 1, 2.5, 2.75, 1760, .00, 'S', .003),
      (t_(ALL0) + .2, 'S', (.00, .00, 1.50), 2, 1, 4.2, 2300, .00, 'S', .003),                    # dark: his eyes
      (t_(ON0) + .05, 'S', (.00, .00, 1.50), 3, 1, 3.8, 2300, .00, 'S', .003),
      (t_(YEAR) - .1, 'Y', (-.10, .10, 1.24), -74, 4, 2.9, 1560, .00, 'Y', .002),                  # round you to the front
      (t_(YOU_) + .30, 'Y', (.05, .10, 1.18), -170, 2, 4.6, 1560, .00, 'Y', .002),
      (said('goalkeeper') + .45, 'Y', (.05, .10, 1.20), -178, 2, 4.2, 1560, .00, 'Y', .002),
      (said('crosses') - .05, 'C', (.40, .10, 1.10), -302, 1, 6.2, 1560, .02, 'C', .003),           # out to the wing
      (said('just'), 'C', (.30, .10, 1.06), -314, -2, 5.0, 1600, .03, 'C', .003),
      (t_(KICK), 'C', (.10, .20, .90), -324, -3, 4.1, 1640, .04, 'C', .004), (t_(KICK) + .4, 'C', (.10, .20, .90), -325, -3, 4.0, 1640, .04, 'C', .004)]
DARK = DK + 9
K2 = [(t_(DARK) - .1, 'Y', (.00, .00, 1.44), 176, 1, 2.9, 1640, .00, 'Y', .002), (t_(GOAL_) - .3, 'Y', (.00, .00, 1.44), 172, 1, 2.6, 1640, .02, 'Y', .002),
      (t_(HAND) - .2, 'Y', (.00, .24, 1.40), 182, 2, 2.6, 1660, -.02, 'Y', .002), (t_(ON) - .1, 'Y', (.10, .34, 1.42), 184, 3, 2.9, 1640, .00, 'Y', .002),
      (t_(ON) + .50, 'L', (.55, -.20, 1.12), 180, 5, 5.3, 1560, .00, 'Y', .0015), (t_(LND) - .55, 'L', (.25, -.10, 1.22), 172, 3, 5.0, 1560, .00, 'L', .0015), (t_(LND) - .25, 'L', (.10, -.10, 1.42), 171, 1, 4.9, 1560, .00, 'L', .0015),
      (t_(LND) + .10, 'L', (.00, -.12, 1.10), 171, 1, 4.0, 1620, .00, 'L', .0015), (t_(LND) + .7, 'L', (.00, -.12, 1.12), 172, 1, 3.7, 1640, .00, 'L', .0015), (t_(CUT) + .3, 'L', (.00, -.12, 1.14), 174, 1, 3.5, 1640, .00, 'L', .0015)]
RR = lambda g: V(HD.at(rq(g))[1], HD.at(rq(g))[2], 0); RC = lambda g: V(*spots()['man'][:2], 0); RB = lambda g: ball(rq(g))
K3 = [(t_(CUT) - .05, 'R', (.30, .00, 1.35), 40, -3, 5.0, 1560, .00, 'R', .002), (t_(SHO) - .05, 'R', (.10, -.10, 1.72), 32, -7, 3.9, 1640, -.02, 'R', .002),
      (t_(SHO) + .45, 'R', (.05, -.14, 1.84), 26, -6, 2.9, 1660, -.03, 'R', .002), (t_(HOW) + .5, 'R', (.05, -.10, 1.72), 40, -10, 3.2, 1620, .03, 'R', .002),
      (t_(SAW) - .05, 'R', (.05, -.06, 1.70), 54, -5, 3.0, 1640, .00, 'R', .002),                  # round him while he hangs in the air
      (t_(SAW) + .62, 'C', (.15, .15, 1.00), 50, -2, 5.2, 1600, .02, 'C', .002),                  # back to the kick
      (t_(ENO) + .05, 'C', (.10, .25, .96), 42, -3, 4.3, 1640, .03, 'C', .002),
      (t_(ENO) + .40, 'B', (-.10, .10, -.20), 250, 6, 5.0, 1560, .00, 'B', .0012),                # along the path
      (t_(BRA) - .10, 'B', (.20, .40, -.70), 222, 2, 5.4, 1560, .00, 'B', .0012),
      (t_(BRA) + .42, 'R', (.10, .00, 1.72), 196, -3, 3.5, 1640, .00, 'R', .0015), (t_(SO) + .1, 'R', (.05, .00, 1.84), 186, -4, 2.9, 1660, .00, 'R', .0015), (t_(SO) + .5, 'R', (.05, .00, 1.84), 186, -4, 2.9, 1660, .00, 'R', .0015)]
TR1, TR2 = Track(K1, dict(Y=YOUP, C=MANP, S=RONP)), Track(K2, dict(Y=YOUP, L=lambda g: V(XL, YL, 0)), seed=2); TR3 = Track(K3, dict(R=RR, C=RC, B=RB), seed=3)
F_.takes((-999, TR1, 0), (DARK, TR2, 0, 'cut'), (CUT, TR3, 0), (SO, TR1, N)); look = F_.look


# ------------------------------------------------------------------ things
def switch(s, g):
    """a big switch on a post: box, slot, red knob"""
    cam = s.cam
    if float(cam.cam(BOX)[2]) < .5: return
    c = Cel(W, H); M = []; q4 = lambda a, b, c_, d, col: M.append((np.array([a, b, c_, d], float), col, col)); bx = lambda x0, x1, y0, y1, z0, z1, top, side, front: [q4((x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1), front), q4((x0, y0, z0), (x0, y1, z0), (x0, y1, z1), (x0, y0, z1), side), q4((x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1), side), q4((x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1), side), q4((x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1), top)]
    x, y, z = BOX; bx(x - .04, x + .03, y - .04, y + .04, 0, z - .2, '#8f8aa0', '#5d5a78', '#b9b4c8'); bx(x - .07, x + .07, y - .17, y + .17, z - .30, z + .30, '#ffe680', '#c79a10', '#ffd21a'); lw = float(np.clip(cam.scale(BOX) * .010, 1., 7)); pp.paint(c, M, cam, sun=(.6, -.3, .7), lw=lw, lit=(1., 1., 1.), shade=(.72, .66, .80))
    if cam.eye[0] > x:
        pr = lambda L: cam.project(np.array([(x + .075, y + a, z + b) for a, b in L]))[0]; c.fill(pr([(-.045, -.20), (.045, -.20), (.045, .20), (-.045, .20)]), INK_); c.fill(pr([(-.028, -.185), (.028, -.185), (.028, .185), (-.028, .185)]), '#3a3a55')
        for txt, zz in (('ON', .245), ('OFF', -.245)): c.fill([pr([(a / 1000., zz - b / 1000.) for a, b in q]) for q in h2._text(txt, -70, 70, -36, 36)], INK_, evenodd=True)
    k = knob(g); a = cam.project(np.array([BOX + V(.05, 0, 0), k]))[0]; sc = float(cam.scale(k)); c.line(a, sc * .060, INK_, taper=(0, 0), press=0); c.line(a, sc * .040, '#d8d4e6', taper=(0, 0), press=0); t = np.linspace(0, 2 * PI, 24); o = np.c_[np.cos(t), np.sin(t)]; c.fill(a[1] + o * sc * .066, INK_); c.fill(a[1] + o * sc * .054, RED); c.fill(a[1] + o * sc * .018 - [sc * .018, sc * .02], '#ffb0a8')
    s.items.append((float(cam.cam(BOX)[2]) + .02, c.layer())); s.seg(V(x, y, 0), V(x, y, z), .08)


def masts(s, lv):
    """two lamp masts at the far end"""
    cam = s.cam; out_ = []
    for sg, on in zip((-1, 1), lv):
        b, tp = V(-52, sg * 10.5 + 1.5, 0), V(-52, sg * 10.5 + 1.5, 15.5)
        if float(cam.cam(tp)[2]) < 5: continue
        q = cam.project(np.array([b, tp]))[0]; sc = float(cam.scale(tp)); c = Cel(W, H); c.line(q, sc * .5 + 5, INK_, taper=(0, 0), press=0); c.line(q, sc * .5, '#4a4a68', taper=(0, 0), press=0); pr = lambda y, z: cam.project(np.array([V(-51.9, sg * 10.5 + 1.5 + y, 15.5 + z)]))[0][0]; c.fill(np.array([pr(-3.1, -.9), pr(3.1, -.9), pr(3.1, 2.7), pr(-3.1, 2.7)]), INK_); c.fill(np.array([pr(-2.9, -.7), pr(2.9, -.7), pr(2.9, 2.5), pr(-2.9, 2.5)]), '#2b2b45'); t = np.linspace(0, 2 * PI, 18)
        for i in range(5):
            for j in range(3): o = pr(-2.3 + i * 1.15, -.2 + j * 1.1); c.fill(np.c_[o[0] + np.cos(t) * sc * .44, o[1] + np.sin(t) * sc * .44], '#fffbe0' if on else '#55557a')
        s.im = comp.over(s.im.astype(f32), c.layer()); on and out_.append(pr(0, .9))
    return out_


def eyes(im, cam, F, body, a, look_=(0, 0), mood='fear', grin=False, k=2.1, blink=0., wink=0.):
    """only the eyes are left in the dark"""
    sk = Skel(F.body, *body); h = sk.Rh; p = sk.head + h @ np.array([0, sk.u * .80, sk.u * .12])
    if a <= .02 or float(cam.cam(p)[2]) < .4 or (h @ np.array([0, 1., 0])) @ (cam.eye - p) < .1: return im
    sc = float(cam.scale(p)) * k; ex = px(cam, p + h @ np.array([.03, 0, 0])) - px(cam, p - h @ np.array([.03, 0, 0])); ex = ex / .06 / float(cam.scale(p)); o = px(cam, p); c = Cel(W, H); t = np.linspace(0, 2 * PI, 40); up = np.array([-ex[1], ex[0]]); up = np.array([0., -1.])
    for sg in (-1, 1):
        if sg == 1: blink = max(blink, wink)
        m = o + ex * sg * sc * .034; rw, rh = sc * .0255 * max(.35, np.hypot(*ex)), sc * (.031 if mood == 'fear' else .021) * (1 - .93 * blink); y = np.sin(t); q = np.c_[m[0] + rw * np.cos(t), m[1] + rh * y]
        if mood != 'fear': cut_ = m[1] - rh * .25 + (q[:, 0] - m[0]) * (.30 * sg * (1 if ex[0] > 0 else -1)) * 0 - .0; q[:, 1] = np.maximum(q[:, 1], cut_ + (-(q[:, 0] - o[0]) * sg * (1 if ex[0] > 0 else -1)) * .0)
        c.fill(q, '#fdfdff')
        if blink < .6: r = sc * (.0085 if mood == 'fear' else .0120); c.fill(np.c_[m[0] + look_[0] * rw * .5 + r * np.cos(t), m[1] + look_[1] * rh * .45 + r * np.sin(t) + (rh * .2 if mood != 'fear' else 0)], '#05060f')
    if grin: w = sc * .040; yy = o[1] + sc * .088; u = np.linspace(-1, 1, 20); T_ = np.c_[o[0] + u * w, yy - sc * .006 + (u ** 2) * -sc * .012]; B_ = np.c_[o[0] + u * w, yy + sc * .020 * (1 - u ** 2) - (u ** 2) * sc * .012]; c.fill(np.r_[T_, B_[::-1]], '#fdfdff'); [c.line(np.array([[o[0] + v * w, yy - sc * .016], [o[0] + v * w, yy + sc * .02]]), 2.2, '#0a0c1c', taper=(0, 0)) for v in (-.6, -.3, 0, .3, .6)]
    return comp.over(comp.glow(im, o[0], o[1], sc * .16, '#a8b8ff', .22 * a), c.layer() * a)


def night_cam(im, f, a):
    """the picture of a night camera"""
    if a <= 0: return im
    l = (im @ np.array([.3, .59, .11], f32))[..., None]; l = np.clip(l * 1.25 + .03, 0, 1.15); r = np.random.default_rng(f); n = cv2.resize(r.standard_normal((H // 3, W // 3)).astype(f32), (W, H), interpolation=cv2.INTER_NEAREST)[..., None] * .035; g = (l ** 1.15) * np.array([.34, 1., .46], f32) + np.array([.0, .035, .01], f32) + n * np.array([.4, 1., .5], f32); g *= (1 - .10 * (np.arange(H) % 6 < 2))[:, None, None]; y, x = np.mgrid[0:H, 0:W].astype(f32); g *= np.clip(1.28 - .55 * (((x - W / 2) / (W * .62)) ** 2 + ((y - H / 2) / (H * .60)) ** 2), .25, 1)[..., None]; return (im * (1 - a) + g.astype(f32) * a).astype(f32)


def hud(im, g, a):
    c = Cel(W, H); x0, y0, x1, y1, L = 60, 150, W - 60, 1480, 90
    for x, y, sx, sy in ((x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)): [c.line(np.array(q, float), 9, '#eafff0', taper=(0, 0), press=0) for q in ([(x, y), (x + sx * L, y)], [(x, y), (x, y + sy * L)])]
    if g % 24 < 15: t = np.linspace(0, 2 * PI, 24); c.fill(np.c_[112 + 17 * np.cos(t), 208 + 17 * np.sin(t)], RED)
    im = comp.over(im, c.layer() * .9); return word(im, 'NIGHT CAMERA' if a > .5 else 'LIGHTS STILL ON', 146, 208, 54, '#eafff0', '#0b2014', 6, at='l')


def dots(s, u0, u1, a=1., hot=0.):
    """the path he worked out, drawn in the air"""
    cam = s.cam; c = Cel(W, H)
    for i in range(34):
        u = i / 33.
        if not u0 <= u <= u1: continue
        p = ball(-T + u * (T - .01)); z = float(cam.cam(p)[2])
        if z < .5: continue
        q = px(cam, p); r = float(np.clip(cam.scale(p) * .050, 4, 26)); t = np.linspace(0, 2 * PI, 18); c.fill(np.c_[q[0] + (r + 4) * np.cos(t), q[1] + (r + 4) * np.sin(t)], INK_); c.fill(np.c_[q[0] + r * np.cos(t), q[1] + r * np.sin(t)], YEL)
    s.top = c.layer() * a


BEHIND = HAND + 12
def ghosts(im, g, cam):
    """chalk outlines of the things that are there, but that nobody can see"""
    c = Cel(W, H); wob = lambda Q, k: Q + 2.5 * np.c_[np.sin(np.arange(len(Q)) * 1.7 + k), np.cos(np.arange(len(Q)) * 2.3 + k)]
    def dash(Q, n=3, w=9):
        Q = wob(np.asarray(Q, float), g // 3)
        for a in range(0, len(Q) - 1, n * 2): c.line(Q[a:a + n + 1], w, '#dfe6ff', taper=(0, 0), press=0)
    if at('ball', 1) <= g < GOAL_ - 8: t = np.linspace(0, 2 * PI, 49); o = np.array(BALLQ); dash(np.c_[o[0] + 74 * np.cos(t), o[1] + 74 * np.sin(t)])
    if GOAL_ <= g < HAND - 12: q = lambda y, z: px(cam, V(0, y, z)); pts = [q(-3.66, 0), q(-3.66, 2.44), q(3.66, 2.44), q(3.66, 0)]; L = [(a, b, 12) for a, b in zip(pts, pts[1:])] + [(q(y, 0), q(y, 2.44), 4) for y in np.arange(-3., 3.3, .6)] + [(q(-3.66, z), q(3.66, z), 4) for z in (.6, 1.2, 1.8)]; [dash(np.array([a + (b - a) * u for u in np.linspace(0, 1, 50)]), 2, w) for a, b, w in L]
    if HAND - 2 <= g < ON: o = px(cam, Skel(fig('you').body, *you(g)).wr['R'] + [0, 0, .09]); k = float(cam.scale(V(XY, YY, 1.5))) * .0165; B = np.array([(-5, 9), (-6, 2), (-10, -2), (-11, -5), (-9, -6), (-6, -3), (-6, -12), (-4.6, -13), (-3.4, -12), (-3, -5), (-2.2, -14), (-.6, -15), (.6, -14), (.6, -5), (1.6, -13), (3.2, -14), (4.2, -12.6), (3.8, -4.6), (5.2, -10), (6.8, -10.4), (7.6, -9), (6.4, 0), (5, 5), (5, 9)], float); Q = spl(B * k, True, n=4); dash(o + np.vstack([Q, Q[:1]]), 5, 8)
    return comp.over(im, c.layer() * .85)


BALLQ = (225., 800.)
# ------------------------------------------------------------------ one picture
def picture(f):
    i, g = F_.where(f); p = int(math.floor(g / 2.) * 2); cam, zf, ap = look(f); NIGHT[0] = True; s = Arena(cam, p, .12 + .8 * hit_(g, ON + 8, 1., .015) * (i == 1), .6); grade_night(s); s.top = None; return F_.smear(captions(take2(s, cam, f, g, p, zf, ap) if i == 2 else take1(s, cam, f, g, p, zf, ap, i), f), f, cam)


def take1(s, cam, f, g, p, zf, ap, i):
    a, b, l = lit(g); gl = masts(s, (a, b)); q = g - ON; s.goal(0, (1.90, 1.15), 0); yp = you(p); F = fig('you')
    if near(cam, XY, YY): s.fighter(F, *yp, **you_face(p))
    i != 1 and switch(s, g); rp = ron(p); ronon = g < at('tested')
    if ronon: s.fighter(fig('ron'), *rp, **ron_face(p))
    if i == 1:
        r3 = ron3(p) if g >= ON else ron2(p); near(cam, r3[1], r3[2]) and s.fighter(fig('ron'), *r3, **(feel(g, (ON, 'grin'), (LND - 2, 'battle_cry'), (LND + 20, 'shout'), (LND + 30, 'laugh'), blinks=False) if g >= ON else dict(mood='grin')))
        for o, sd in ((-.3, 2), (.3, 5)): dust(s, XL - .1, YL + o, (g - LND) / 24., 22, sd, 0, 1.)
    if YOU_ < g < DARK + 2: m = man(min(p - KICK, 8)); near(cam, m[1], m[2]) and s.fighter(fig('man'), *m, mood='determined'); s.ball(ball(-T + max(0, g - KICK)), g * .3, front=.3 if g >= KICK - 1 else 0.)
    if g >= ON - 2: s.ball(ball(12 + max(0, (g - ON)) * .9), g * .25 if g < ON + 26 else 9.)
    s_ = ap; lens(s, zf, s_); F_.pan(s, f); im = s.render()
    for o in gl: im = comp.glow(im, o[0], o[1], 420, '#eaf0ff', .55)
    fl = .030; im = im * (fl + (1 - fl) * l) * (np.array([1, 1, 1], f32) * l + np.array([.55, .75, 1.5], f32) * (1 - l)); d = 1 - l
    if d > .5:
        bl = float(g % 46 in (20, 21, 22))
        if ronon: im = eyes(im, cam, fig('ron'), rp, sm(.80, 1., d), (.0, .1), 'calm', True, 2.4, wink=sm(ALL0 + 9, ALL0 + 11, g) * (1 - sm(ALL0 + 17, ALL0 + 19, g)))
        elif i == 1: u = sm(GOAL_ - 9, GOAL_ - 1, g) * (1 - sm(HAND - 14, HAND - 5, g)); v = sm(HAND - 10, HAND, g); im = eyes(im, cam, F, yp, d, (.9 * math.sin(g * .30) * (1 - u) * (1 - v) , .0 * v), 'fear', False, 2.3, bl); im = eyes(im, cam, fig('ron'), ron2(p), d * sm(BEHIND, BEHIND + 4, g), (.0, .1), 'calm', True, 2.3); im = ghosts(im, g, cam)
    if i == 3 or g < 0: pass
    if YEAR <= g < CRO - 4: im = pop(im, '2011', W / 2, 300, 250, g - YEAR, YEL, -4, fade=YOU_ + 3 - YEAR)
    t = g - YOU_ - 8
    if t >= 0 and g < CRO - 3: o = px(cam, V(XY, YY, 1.84)); im = arrow(im, o + [-190, -250], o + [-24, -34], t, 'YOU', BLUE, -.20, 128, dy=-56)
    t = g - at('crosses') - 2
    if t >= 0 and g < KICK - 3: m = man(min(g - KICK, 8)); o = px(cam, V(m[1], m[2], 1.86)); im = arrow(im, o + [60, -300], o + [14, -30], t, 'THE CROSS', RED, .18, 112, dy=-56)
    if 0 <= g - KICK < 1: o = px(cam, ball(-T)); im = burst(im, o[0], o[1], 220, 80, '#fff6da', 3, 11, .9)
    if i == 1 and g < ON:                                                                          # what you can't see
        for txt, t0, t1, xy, to in (('BALL?', at('ball', 1), GOAL_ - 8, (300, 480), (235, 710)), ('GOAL?', GOAL_, HAND - 14, (W / 2, 330), None), ('HAND?', HAND, ON - 2, (300, 470), None)):
            if t0 <= g < t1: im = arrow(im, np.array(xy, float), np.array(to, float) if to else px(cam, Skel(fig('you').body, *yp).wr['R'] + [0, 0, .24]) + [0, -40] if txt == 'HAND?' else px(cam, V(0, YY - .1, 2.44)) + [0, -14], g - t0, txt, RED, -.15, 128, dy=-58)
    t = g - at('in', 1) + 2
    if i == 1 and 0 <= t and g < LND - 1: o = px(cam, ball(12 + (g - ON) * .9)); im = arrow(im, np.array([max(185., o[0] - 20), o[1] - 330]), o + [-4, -52], t, 'GOAL', RED, -.10, 108, dy=-54)
    t = g - LND
    if i == 1 and t >= 0: o = px(cam, V(XL, YL, .1)); im = burst(im, W / 2, 1000, 560, 70, '#fff6da', g // 2, 9, .8 * math.exp(-t * .05)); im = pop(im, 'SIUUU!', W / 2, 330, 268 + 8 * math.sin(t * 1.9) * math.exp(-t * .05), t, YEL, -4)
    if i == 1 and 0 <= g - ON < 9: im = im + (1 - im) * .5 * math.exp(-(g - ON) * .4) * l
    return shot_move(im, f, .6 + hit_(g, OFF0, 8) * (g < ON0) + hit_(g, ALL0, 7) * (g < ON0) + hit_(g, ON, 9) + hit_(g, LND, 16) * (i == 1) + hit_(g, KICK, 8), 1.03, seed=4)


def take2(s, cam, f, g, p, zf, ap):
    q = rq(g); col = colour(g); a = 1 - col; s.goal(0); hp = HD.at(q if abs(q - round(q)) < .01 else math.floor(q * 2) / 2.); m = man(min(q + T, 8)); hot = sm(BRA - 2, BRA + 8, g)
    near(cam, hp[1], hp[2]) and s.fighter(fig('ron'), *hp, mood='determined')
    near(cam, m[1], m[2]) and q < -T + 14 and s.fighter(fig('man'), *m, mood='determined')
    b = ball(q); s.ball(b, q * .5, front=.45 if abs(q) < 2 else .25 if q < -T + 2 else 0.)
    if g > ENO: dots(s, 0., sm(ENO + 1, BRA + 2, g) * 1.02)
    lens(s, zf, ap); F_.pan(s, f); im = s.render()
    if s.top is not None: im = comp.over(im.astype(f32), s.top)
    im = night_cam(im, f, a)
    if s.top is not None: im = comp.over(im.astype(f32), s.top * .9)
    im = hud(im, g, a); sk = Skel(fig('ron').body, *hp); hd = px(cam, sk.head + [0, 0, .10])
    if 0 <= g - SHO < 9: o = px(cam, b); im = burst(im, o[0], o[1], 230, 80, '#f0fff0', 3, 12, .9 * (1 - (g - SHO) / 9.))
    t = g - SHO - 3
    if t >= 0 and g < SAW - 4: o = px(cam, sk.sh['R'] + [0, 0, .05]); im = arrow(im, np.array([390., 400.]), o + [-62, -66], t, 'SHOULDER', RED, -.20, 120, dy=-58)
    t = g - SAW - 15
    if t >= 0 and g < ENO + 3: o = px(cam, ball(-T)); im = arrow(im, np.array([280., 690.]), o + [-70, -46], t, 'THE KICK', RED, -.16, 108, dy=-54)
    if hot > 0: z = float(cam.scale(sk.head)); im = comp.glow(im, hd[0], hd[1], z * .42, '#ffe45e', (.50 + .15 * math.sin(g * .7)) * hot); t = g - BRA - 6; im = arrow(im, np.array([W / 2 + 250., 420.]), hd + [z * .10, -z * .16], t, 'BRAIN', YEL, .18, 132, dy=-60) if t >= 0 else im
    e = g - CUT
    if e < 7: r = np.random.default_rng(f); y = r.integers(0, H - 90, 9); im = im.copy(); [im.__setitem__(slice(k, k + 60), np.roll(im[k:k + 60], int(r.integers(-160, 160)), 1)) for k in y]
    return shot_move(im, f, .8 + hit_(g, SHO, 10), 1.03, seed=5)


if __name__ == '__main__':
    from duel import ronaldo1 as me
    me.F_.run(me.picture, [(k, getattr(me, k)) for k in 'OFF0 ALL0 ON0 YEAR YOU_ CRO KICK EYES GOAL_ HAND ON NET_ CUT SHO HOW SAW KICK2 ENO BRA SO BEL AG N'.split()])
