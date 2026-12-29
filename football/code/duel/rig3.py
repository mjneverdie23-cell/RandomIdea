"""the rig motion of OLD GEN v NEW GEN as data:  python -m duel.rig3 [out.json]
Runs the film's 18 shots without drawing the players and writes down, for each picture, every player's place, heading, pose and joints, and the ball."""
import sys, json
from multiprocessing import Pool
from duel.short3 import *

REC = {}; r3 = lambda v: [round(float(q), 3) for q in np.ravel(v)]
def _val(v): return v if isinstance(v, (str, bool)) or v is None else r3(v) if np.ndim(v) else round(float(v), 3)
def _fighter(s, F, pose, x, y, z=0., h=0., mood='firm', look=(0, 0), smear=None, **ex):
    k = F.sk = Skel(F.body, pose, x, y, z, h); J = {n: r3(getattr(k, n)) for n in ('pel', 'chest', 'neck', 'head')}
    for a in ('sh', 'el', 'wr', 'hip', 'kn', 'an'): J.update({a + q: r3(getattr(k, a)[q]) for q in 'LR'})
    name = next((n for n in ('ronaldo', 'messi', 'haaland', 'mbappe', 'vet', 'kid') if F.char == n), F.char); REC['p'].append(dict(player=name, at=r3((x, y, z)), heading=round(float(h), 3), mood=mood, joints=J, pose={a: _val(b) for a, b in pose.items()} if isinstance(pose, dict) else pose)); s.items.append((99., np.zeros((H, W, 4), f32))); return F
def _ball(s, p, rot, r=.125, front=0.): REC['b'] = r3(p)
def _ghost(s, col, a=.5): REC['p'].pop()                                                       # an after-image is not a player

def one(a):
    n, f = a; REC.clear(); REC.update(p=[], b=None); globals()['s_' + n](f); return n, dict(frame=f, players=REC['p'], ball=REC['b'])

if __name__ == '__main__':
    Arena.fighter, Arena.ball, Arena.ghost = _fighter, _ball, _ghost; dst = sys.argv[1] if len(sys.argv) > 1 else 'out/oldgen_vs_newgen_motion.json'; out = {}
    with Pool(4) as p:
        for n, d in p.imap(one, [(q[0], f) for q in SHOTS for f in range(0, q[1], 2)], chunksize=6): out.setdefault(n, []).append(d)
    json.dump(dict(about='x runs towards the goal attacked (goal line at x = 0), y across the pitch, z up; metres and radians; one entry for every second frame at 24 frames a second', fps=24, step=2, shots=[dict(name=q[0], frames=q[1], start=START[q[0]], pictures=out[q[0]]) for q in SHOTS]), open(dst, 'w'), separators=(',', ':')); print(dst, sum(len(v) for v in out.values()))
