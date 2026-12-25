"""Step pictures (4 browsers side by side), parts pictures, booklet data."""
import pickle, json, os, subprocess, collections, math, numpy as np, sys
sys.path.insert(0, '../dravens_blade'); from ldraw import info
D = pickle.load(open('out/steps.pkl', 'rb')); P = D['P']; os.makedirs('out/steps', exist_ok=True); V = '../dravens_blade/view/'
def view(new, ang, el, lo, W, H, step, margin=1.3):
    p = np.array([q['R'] @ np.array([x, y, z]) + q['t'] for q in new for i in [info(q['p'])] for x in i['outline'].bounds[::2] for z in i['outline'].bounds[1::2] for y in (i['y0'], i['y1'])]) / 20 * [1, -1, -1]
    a, e = math.radians(ang), math.radians(el); R = np.array([math.cos(a), 0, -math.sin(a)]); X = np.array([math.sin(a) * math.cos(e), math.sin(e), math.cos(a) * math.cos(e)]); U = np.cross(X, R); u, v = p @ R, p @ U
    h = max(lo, (v.max() - v.min()) * margin + 2, ((u.max() - u.min()) * margin + 2) * H / W); c = R * (u.max() + u.min()) / 2 + U * (v.max() + v.min()) / 2 + X * (p @ X).mean(); return dict(ang=ang, el=el, at=[round(float(x), 3) for x in c], h=round(float(h), 2), W=W, H=H, N=5, step=step, lines=1, bg=0xffffff)
ps = []; J = []; pages = collections.OrderedDict()
NOTE = dict(base='Lay the twenty 16×16 plates 5 by 4 on a flat table; the second layer locks them together. Build on a board you can carry: the finished base is 64 × 51 cm.', water='Mix the lighter tiles in as you like.', plaza='Leave the marked studs open: people and café tables go there at the end.', foyer='The columns stand free until the roof holds their heads.', walls='Walls and slopes grow together, one course at a time.', roof='The strip under the front edge is pressed on from below.', tower='', people='Every figure: plate, round 1×1, round tile. Put them where you like.')
for k, (id_, title, note, c) in enumerate(D['steps'], 1):
    ps += [dict(P[i], step=k) for i in c]; low = note == 'from below'; J.append((k, f'out/steps/s_{k:03d}.png=' + json.dumps(view([P[i] for i in c], -24, -16 if low else 44, 26, 760, 560, k)))); pages.setdefault(id_, dict(id=id_, title=title, note=NOTE[id_], steps=[]))['steps'].append(dict(img=f'steps/s_{k:03d}.png', title=note, lots=collections.Counter((P[i]['p'], P[i]['c']) for i in c).most_common()))
pickle.dump(ps, open('out/steps_scene.pkl', 'wb')); lots = sorted({(q['p'], q['c']) for q in P}, key=lambda r: (r[1], r[0])); L = []; lj = []
for k, (p, c) in enumerate(lots):
    i = info(p); b = i['outline'].bounds; s = max(b[2] - b[0], b[3] - b[1], i['y1'] - i['y0']) / 20; L.append(dict(p=p, c=c, R=np.eye(3), t=np.array([k * 2000., 0, 0]) - np.array([(b[0] + b[2]) / 2, (i['y0'] + i['y1']) / 2, (b[1] + b[3]) / 2]), step=0, g='x')); lj.append(f'out/steps/lot_{p}_{c}.png=' + json.dumps(dict(ang=-32, el=32, at=[k * 100, 0, 0], h=round(max(2.0, s * .95 + .5), 2), W=220, H=150, N=5, lines=1, bg=0xffffff)))
pickle.dump(L, open('out/lots.pkl', 'wb')); subprocess.run([sys.executable, V + 'scene.py', 'out/lots.pkl', 'out/lots.json'], check=True, stdout=subprocess.DEVNULL); import scene_light; scene_light.light(ps, 'out/steps_scene.json', False); scene_light.light(P, 'out/scene.json')
json.dump(dict(pages=list(pages.values()), lots=[[p, c, sum((q['p'], q['c']) == (p, c) for q in P), ' '.join(info(p)['title'].split())] for p, c in lots], total=len(P)), open('out/booklet.json', 'w'))
for k in range(3): json.dump([j for n, j in J if n % 3 == k], open(f'out/j{k}.json', 'w'))
json.dump(lj, open('out/jl.json', 'w'))
n = 72; g = [f'out/gif/{f:03d}.png=' + json.dumps(dict(ang=round(27 - 360 * f / n, 2), el=17, at=[40, 6, -32], h=65, W=960, H=540, N=5, persp=25, floor=0, bg=0xa8cdeb, fog=1.35)) for f in range(n)]
for k in range(4): json.dump(g[k::4], open(f'out/g{k}.json', 'w'))
