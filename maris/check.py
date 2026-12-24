"""check.py NAME...: every coloured body in out/NAME.glb must be a closed solid; prints size and volume in mm"""
import sys, numpy as np, trimesh, manifold3d as mf
def load(n):
    s = trimesh.load(f'out/{n}.glb'); o = []
    for node in s.graph.nodes_geometry:
        M, g = s.graph[node]; m = s.geometry[g]; v = trimesh.transform_points(m.vertices, M) * 1000; w = trimesh.Trimesh(np.c_[v[:, 0], -v[:, 2], v[:, 1]], m.faces, process=True); w.merge_vertices(digits_vertex=5); o.append((node, w, m.visual.material.name))
    return o
if __name__ == '__main__':
    for n in sys.argv[1:]:
        for name, m, c in load(n):
            try: x = mf.Manifold(mf.Mesh(m.vertices.astype(np.float32), m.faces.astype(np.uint32))); ok = x.status() == mf.Error.NoError
            except Exception as e: print(f'{n}/{name}: NOT CLOSED ({e})'); continue
            d = sorted([round(q.volume(), 2) for q in x.decompose()], reverse=True) if ok else []
            print(f'{n}/{name:12s} {c:7s} {"closed" if ok else "NOT CLOSED " + str(x.status())}  tris {len(m.faces):6d}  size {np.round(m.extents, 1)}  z {m.bounds[0][2]:.1f}..{m.bounds[1][2]:.1f}  lumps {d[:6]}')
