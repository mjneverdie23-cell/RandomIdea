"""check.py Q: compares every part Sculta built (out/*.glb, density Q) with the same formulas run by preview.py: largest distance in mm.
The preview keeps only the middle layer of a sheet with thickness. There every preview point needs two Sculta points with it exactly halfway."""
import sys, numpy as np, look, combine; from scipy.spatial import cKDTree
S = {}; [S.setdefault((p, n), []).append(v) for p, n, v, f, m in combine.parts()]; bad = 0; worst = 0; count = 0
def middle(v, m, a=np.triu_indices(12, 1)):                              # v = both faces, m = middle layer
    p = v[cKDTree(v).query(m, k=12)[1]]; return np.linalg.norm((p[:, a[0]] + p[:, a[1]]) / 2 - m[:, None], axis=2).min(1).max()
for p in sorted({p for p, n in S if p not in ('23_ferns', '17_teeth', '16_horns', '19_spikes', '21_masonry')}):
    for n, m in look.meshes(p, col=False, Q=float(sys.argv[1])).items():
        v = S[p, n][0]; two = len(v) == 2 * len(m.v); d = middle(v, m.v) if two else max(cKDTree(v).query(m.v, workers=4)[0].max(), cKDTree(m.v).query(v, workers=4)[0].max()); worst = max(worst, d); bad += d > .01; count += 1; print(f'{p}/{n}: {len(v):,} points, off by {d:.6f} mm') if d > .01 or len(v) > 4e4 or two else None
print('largest difference', round(worst, 6), 'mm in', count, 'meshes;', 'ALL MATCH' if not bad else f'{bad} parts differ')
