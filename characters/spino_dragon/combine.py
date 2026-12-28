"""combine.py OUT.glb [OUT.npz]: joins the parts from Sculta (out/), paints every point (paint.py) and writes one GLB; the .npz is for studio.py."""
import sys, os, json, importlib.util, numpy as np, paint; from concurrent.futures import ProcessPoolExecutor as Pool
os.chdir(paint.HERE); q = importlib.util.spec_from_file_location('joiner', '../../dinosaurs/spinosaurus/combine.py'); J = importlib.util.module_from_spec(q); q.loader.exec_module(J)
def job(a): name, v, f, m = a; return name, v, f, paint.paint(v, f, m, name), paint.normals(v, f), m
if __name__ == '__main__':
    P = []; [P.append((f'{n}_{"left" if "left" in p else "right"}' if m == 'web' else n, v, f, m)) for p, n, v, f, m in J.parts()]; ex = Pool(4); D = list(ex.map(job, P, chunksize=4)); group = {}
    for n, v, f, c, k, m in D: group.setdefault({'tooth': 'teeth', 'claw': 'claws', 'plate': 'plates', 'horn': 'tail_spikes'}.get(m, n), []).append((v, f, c, k, m))
    items = []
    for n, G in group.items(): k = np.cumsum([0] + [len(g[0]) for g in G]); items.append((n, np.concatenate([g[0] for g in G]), np.concatenate([g[1] + a for g, a in zip(G, k)]), np.concatenate([g[2] for g in G]), np.concatenate([g[3] for g in G]), G[0][4]))
    J.write(sys.argv[1], items); A = np.concatenate([i[1] for i in items]); print(f'{len(P)} closed parts, {sum(len(i[2]) for i in items):,} triangles, {np.ptp(A, 0).round(1)} mm')
    if len(sys.argv) > 2: np.savez(sys.argv[2], **{k: a for n, v, f, c, m, mat in items for k, a in ((n + '|v', v.astype('f4')), (n + '|f', f.astype('i4')), (n + '|c', c.astype('f4')), (n + '|n', m.astype('f4')), (n + '|m', json.dumps([mat, {}])))})
