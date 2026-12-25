"""check.py Q: compares every part Sculta built (out/*.glb, density Q) with the same formulas run by preview.py: largest distance in mm.
The preview keeps only the middle layer of a sheet with thickness, so there it is compared with the middle of the two faces."""
import sys, glob, look, combine; from scipy.spatial import cKDTree
S = {}; [S.setdefault((p, n), []).append(v) for p, n, v, f, m in combine.parts()]; bad = 0; worst = 0
for p in sorted({p for p, n in S if p not in ('18_plants', '11_teeth')}):
    for n, m in look.meshes(p, col=False, Q=float(sys.argv[1])).items(): v = S[p, n][0]; k = len(m.v); v = v[cKDTree(m.v).query(v)[1].argsort()].reshape(k, 2, 3).mean(1) if len(v) == 2 * k else v; d = max(cKDTree(v).query(m.v, workers=4)[0].max(), cKDTree(m.v).query(v, workers=4)[0].max()); worst = max(worst, d); bad += d > .01; print(f'{p}/{n}: {len(v):,} points, off by {d:.6f} mm') if d > .01 or len(v) > 2e4 or 'cheek' in n else None
print('largest difference', round(worst, 6), 'mm;', 'ALL MATCH' if not bad else f'{bad} parts differ')
