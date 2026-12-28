"""check.py: are plates, spikes, claws and teeth rooted in the skin, and do the wing skins stay clear of plates and sail? Reads out/ (build.sh)."""
import os, numpy as np, trimesh, importlib.util; from scipy.spatial import cKDTree
os.chdir(os.path.dirname(os.path.abspath(__file__))); q = importlib.util.spec_from_file_location('joiner', '../../dinosaurs/spinosaurus/combine.py'); import sys; sys.path.append('../../dinosaurs/spinosaurus'); J = importlib.util.module_from_spec(q); q.loader.exec_module(J)
P = {(n if m != 'web' else p + n): (trimesh.Trimesh(v, f, process=False), m) for p, n, v, f, m in J.parts()}; skin = P['skin'][0]; loose = []; share = {}
for n, (m, mat) in P.items():
    assert m.is_watertight, n
    if n == 'skin' or mat == 'web': continue
    s = skin.contains(m.vertices[::3]).mean(); share.setdefault(mat, []).append(s); loose += [n] * int(s < .03)
print(len(P), 'closed parts; share of the points inside the skin:', {k: f'{min(v):.0%} to {max(v):.0%}' for k, v in share.items()}, '| loose:', loose or 'none')
W = np.concatenate([m.vertices for m, k in P.values() if k == 'web']); pl = cKDTree(np.concatenate([m.vertices for m, k in P.values() if k == 'plate'])); v = skin.vertices; sail = cKDTree(v[(abs(v[:, 1]) < 5) & (v[:, 2] > 88) & (abs(v[:, 0]) < 55)]); print('smallest gap wing skin to plates %.1f mm, to the sail %.1f mm' % (pl.query(W)[0].min(), sail.query(W)[0].min()))
print('size', np.ptp(np.concatenate([m.vertices for m, _ in P.values()]), 0).round(0), 'mm, lowest point %.1f mm' % min(m.vertices[:, 2].min() for m, _ in P.values()))
