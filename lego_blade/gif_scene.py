import pickle, json, math, subprocess, sys
D = pickle.load(open('out/steps.pkl', 'rb')); o = []; k = 0
for s in D['stand'] + D['blade']:
    k += 1; o += [dict(D['P'][i], step=k) for i in s[2]]
pickle.dump(o, open('out/gif.pkl', 'wb')); subprocess.run([sys.executable, 'view/scene.py', 'out/gif.pkl', 'out/gif.json']); n = 48; j = []
for f in range(n + 24): t = min(1, (f + 1) / n); a = -34 + 68 * (f / (n + 23)); j.append(f'out/gif/{f:03d}.png=' + json.dumps(dict(ang=round(a, 2), el=10, at=[-3.5, 22.5, 0], h=71, W=520, H=660, N=6, persp=20, floor=-9.4, step=max(1, round(t * k)))))
for q in range(2): json.dump(j[q::2], open(f'out/j_gif{q}.json', 'w'))
