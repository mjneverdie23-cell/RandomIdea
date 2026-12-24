"""set.pkl -> scene.json for the picture page: part meshes, edge lines and every placed part"""
import sys, os, json, base64, pickle; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import numpy as np; from ldraw import flat
src, dst = sys.argv[1], sys.argv[2]; P = pickle.load(open(src, 'rb')); names = sorted({q['p'] for q in P}); parts = []
b = lambda a: base64.b64encode(np.asarray(a, '<f4').tobytes()).decode()
for n in names:
    T, C, L, S = flat(n + '.dat'); v = T.reshape(-1, 3); lo, hi = v.min(0), v.max(0); c = (lo + hi) / 2; k = 1 - .5 / np.maximum(hi - lo, 1)            # tiny gap between parts
    parts.append(dict(v=b(((T - c) * k + c)), e=b(((L - c) * k + c))))
P = sorted(P, key=lambda q: q.get('step', 0))
json.dump(dict(names=names, parts=parts, inst=[[names.index(q['p']), q['c'], q.get('step', 0)] + [round(float(x), 4) for x in np.c_[q['R'], q['t']].ravel()] for q in P]), open(dst, 'w')); print(len(P), 'parts', os.path.getsize(dst) // 1000, 'kB')
