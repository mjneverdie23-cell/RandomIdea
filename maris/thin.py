"""Looks for walls that are too thin to print: random points on each print object, straight through to the opposite wall.   thin.py [limit in mm] [names...]"""
import sys, glob, os, numpy as np, trimesh
from concurrent.futures import ProcessPoolExecutor
LIM = float(sys.argv[1]) if len(sys.argv) > 1 else .4
def run(f, N=8000):
    m = trimesh.load(f); p, k = trimesh.sample.sample_surface(m, N, seed=0); n = m.face_normals[k]; o = p - n * .004; d = np.full(N, np.inf); t = np.zeros(N, int)
    loc, ir, it = m.ray.intersects_location(o, -n); q = np.linalg.norm(loc - o[ir], axis=1); s = np.argsort(-q); d[ir[s]] = q[s]; t[ir[s]] = it[s]
    w = (d < LIM) & ((m.face_normals[t] * n).sum(1) < -.8); c, cnt = np.unique(np.floor(p[w] / 5).astype(int) * 5, axis=0, return_counts=True); s = np.argsort(-cnt)[:4]
    return f"{os.path.basename(f)[:-4]:18s} {m.area * w.mean():6.1f} mm2 thinner than {LIM} mm" + ''.join(f'; {m.area * cnt[i] / N:.1f} at {tuple(map(int, c[i]))} ({np.median(d[w][(np.floor(p[w] / 5).astype(int) * 5 == c[i]).all(1)]):.2f})' for i in s)
if __name__ == '__main__':
    F = [f'release/print/stl/{n}.stl' for n in sys.argv[2:]] or sorted(glob.glob('release/print/stl/*.stl'))
    with ProcessPoolExecutor(4) as ex: print('\n'.join(ex.map(run, F)))
