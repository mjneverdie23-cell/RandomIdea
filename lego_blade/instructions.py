"""Step pictures (4 processes) and the instruction booklet as HTML; make_pdf.js prints it."""
import pickle, json, os, subprocess, collections, math, numpy as np, sys
from finish import Q, rotm; import build as B; from ldraw import info
D = pickle.load(open('out/steps.pkl', 'rb')); P = D['P']; M, G = pickle.load(open('out/model.pkl', 'rb')); os.makedirs('out/steps', exist_ok=True); I2 = np.eye(3)
def mid(q): i = info(q['p']); b = i['outline'].bounds; return q['R'] @ np.array([(b[0] + b[2]) / 2, (i['y0'] + i['y1']) / 2, (b[1] + b[3]) / 2]) + q['t']
def view(new, ang, el, lo, W, H, step, margin=1.5):
    pts = []
    for q in new:
        i = info(q['p']); b = i['outline'].bounds
        for x in b[::2]:
            for z in b[1::2]:
                for y in (i['y0'], i['y1']): pts.append(q['R'] @ np.array([x, y, z]) + q['t'])
    p = np.array(pts) / 20 * [1, -1, -1]; a, e = math.radians(ang), math.radians(el); R = np.array([math.cos(a), 0, -math.sin(a)]); V = np.array([math.sin(a) * math.cos(e), math.sin(e), math.cos(a) * math.cos(e)]); U = np.cross(V, R)
    u, v = p @ R, p @ U; h = max(lo, (v.max() - v.min()) * margin + 2, ((u.max() - u.min()) * margin + 2) * H / W); c = R * (u.max() + u.min()) / 2 + U * (v.max() + v.min()) / 2 + V * (p @ V).mean()
    return dict(ang=ang, el=el, at=[round(float(x), 3) for x in c], h=round(float(h), 2), W=W, H=H, N=6, step=step, lines=1, bg=0xffffff)
jobs = {}; pages = []; scene = lambda n, ps: (pickle.dump(ps, open(f'out/{n}.pkl', 'wb')), subprocess.run([sys.executable, 'view/scene.py', f'out/{n}.pkl', f'out/{n}.json'], check=True, stdout=subprocess.DEVNULL), jobs.setdefault(n, []))
def run(n, title, note, steps, ang, el, lo, W=760, H=560, extra=()):
    allp = [q for c in steps for q in c[1]] if n[:4] in ('feat', 'spik', 'fina') else None
    ps = [dict(q, step=0) for q in extra]; out = []
    for k, c in enumerate(steps, 1): ps += [dict(q, step=k) for q in c[1]]
    scene(n, ps)
    for k, c in enumerate(steps, 1): jobs[n].append(f'out/steps/{n}_{k:02d}.png=' + json.dumps(view(allp or c[1], ang, el, lo, W, H, k, 1.08 if allp else 1.5))); out.append(dict(img=f'steps/{n}_{k:02d}.png', title=c[0], lots=None if c[0].startswith('attach') else collections.Counter((q['p'], q['c']) for q in c[1]).most_common()))
    pages.append(dict(id=n, title=title, note=note, steps=out))
def local(gn):
    a, x, y = G[gn]; R_, o = rotm(a), np.array([20 * x, 0, -20 * y]); return [[dict(P[i], R=Q @ R_.T @ Q.T @ P[i]['R'], t=Q @ (R_.T @ (Q.T @ P[i]['t'] - o))) for i in s] for s in D['sub'][gn]]
run('stand', 'Part 1 · Stand', 'Push the four 4×12 and four 4×4 plates across the joint of the two big plates. The column has side studs every fifth brick: they all face the front.', [(t, [P[i] for i in c]) for _, t, c in D['stand']], -28, 24, 14)
for n, t, note in (('feather1', 'Part 2 · Long feather, build 2', 'The bare end of the black 1×8 plate slides under the spearhead later.'), ('feather3', 'Part 2 · Short feather, build 1', ''), ('spike2', 'Part 2 · Ring spike, build 3', 'Starts on a 2×2 turntable, so every spike can point outwards.')): run(n, t, note, [(f'step {k + 1}', s) for k, s in enumerate(local(n))], -18, 38, 8)
run('blade', 'Part 3 · Blade', 'Build flat on a table, studs up. Layer 1 lies loose until layer 2 locks it together, so slide the pieces close. New pieces have an orange outline.', [(t, [P[i] for i in c]) for _, t, c in D['blade']], -10, 16, 17)
run('final', 'Part 4 · Join blade and stand', 'Lay the blade on its front on something soft and press the column on: its side studs go into the back of the handle and core.', [('the stand', [q for q in P if q['g'] == 'stand']), ('press the blade onto the side studs', [q for q in P if q['g'] != 'stand'])], -30, 14, 60, 760, 900)
lots = sorted({(q['p'], q['c']) for q in P}); ps = []
for k, (p, c) in enumerate(lots):
    i = info(p); b = i['outline'].bounds; o = np.array([(b[0] + b[2]) / 2, (i['y0'] + i['y1']) / 2, (b[1] + b[3]) / 2]); ps.append(dict(p=p, c=c, R=I2, t=np.array([k * 2000., 0, 0]) - o, step=0, g='x')); s = max(b[2] - b[0], (b[3] - b[1]), i['y1'] - i['y0']) / 20
    jobs.setdefault('lots', []).append(f'out/steps/lot_{p}_{c}.png=' + json.dumps(dict(ang=-32, el=32, at=[k * 100, 0, 0], h=round(max(2.0, s * .95 + .5), 2), W=220, H=150, N=6, lines=1, bg=0xffffff)))
scene('lots', ps); json.dump(dict(pages=pages, lots=[[p, c, sum((q['p'], q['c']) == (p, c) for q in P), ' '.join(info(p)['title'].split())] for p, c in lots], total=len(P)), open('out/booklet.json', 'w'))
only = sys.argv[1:]; jobs = {n: j for n, j in jobs.items() if not only or n in only}; run_ = []                                                                                    # spread the pictures over 4 browsers
B_ = jobs.get('blade', []); rest = [n for n in jobs if n != 'blade']
def go(cmds): return subprocess.Popen(['bash', '-c', ' && '.join(cmds)])
for k in range(3 if B_ else 0): json.dump(B_[k::3], open(f'out/j_blade{k}.json', 'w')); run_.append(go([f'node view/shot.js out/blade.json @out/j_blade{k}.json']))
for n in rest: json.dump(jobs[n], open(f'out/j_{n}.json', 'w'))
run_.append(go([f'node view/shot.js out/{n}.json @out/j_{n}.json' for n in rest])); [r.wait() for r in run_]; print({n: len(j) for n, j in jobs.items()})
