"""STARTER: a short film to copy.  Ubers 19 gets past a Barcha defender, scores and celebrates.
  cp duel/starter.py duel/my_film.py            then change my_film.py and run it as duel.my_film
  python -m duel.starter look | render          add the word tall for an upright picture.  Everything is explained in football/MANUAL.md"""
from duel.studio import *

# ---- who plays (python -m duel.studio players shows everybody)
HERO   = cast('ubers', 19)
RIVAL  = cast('barcha', 10)
KEEPER = cast('barcha', 1)

# ---- the shot: from 14 metres, into the far top corner
SHOT = Shot(HERO, 'long_shot', at=(-14, 0), target=(2.6, 1.9))


@scene(2.5, sounds=[(0, 'running'), (36, 'grass_skid', .7)])
def dribble(f):
    x = lerp(f, (0, -26.0), (28, -22.0), (60, -15.0))             # the camera glides along with them
    cam = camera((x + .5, -6.0, 1.2), (x, 0, 1.1), 1.1)
    s = Arena(cam, f)
    s.goal(0)
    runner(s, HERO, f, [(0, -27.6, 0), (28, -22.8, 0), (40, -19.8, -.8), (60, -14.9, -.6)], ball=True)
    defender(s, RIVAL, f, [(0, -24.8, .2), (26, -21.6, .1), (40, -20.0, .4), (60, -16.2, .5)], beaten=26)
    im = speed_lines(s.render(), f)
    im = title(im, 'UBERS v BARCHA', f - 4, stay=26)
    return im


@scene(1.5, sounds=[(4, 'kick_windup'), (12, 'kick')])
def strike(f):
    t = f - 12                                                    # the ball is hit at frame 12
    s = Arena(camera((-12.9, -4.8, .8), (-13.8, 0, .95), 1.1), f)
    SHOT.player(s, t)
    SHOT.ball(s, t)
    im = flash(s.render(), s, SHOT.where(0), t)
    im = shake(im, f, t)
    return scoreboard(im, 'UBERS', 0, 'BARCHA', 0)


@scene(2.0, sounds=[(0, 'ball_flying'), (12, 'ball_in_net'), (12, 'crowd_goal_roar')])
def goal(f):
    t = f + SHOT.T - 11                                           # the ball crosses the line at frame 11
    s = Arena(camera((-9.5, 1.2, 1.2), (0, .8, 1.25), 1.15), f, jump=.8)
    SHOT.goal(s, t)
    SHOT.keeper(s, KEEPER, t)
    SHOT.ball(s, t)
    im = shake(s.render(), f, f - 12)
    im = title(im, 'GOAL!', f - 14)
    return scoreboard(im, 'UBERS', 1 if f >= 12 else 0, 'BARCHA', 0)


@scene(3.5, sounds=[(0, 'running', .6), (17, 'grass_skid'), (20, 'crowd_goal_roar', .8)])
def party(f):
    s = Arena(camera((-8, lerp(f, (0, -5.0), (84, -4.2)), .8), (-8, 0, .95), 1.2), f, jump=1)
    celebrate(s, HERO, f, 'knee_slide', at=(-8, 0))
    im = confetti(s.render(), f - 20)
    return scoreboard(im, 'UBERS', 1, 'BARCHA', 0)


go()
