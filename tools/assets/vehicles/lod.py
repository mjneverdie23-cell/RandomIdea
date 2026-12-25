"""Stage 2 (blender -b --factory-startup --python lod.py -- <id>...): levels of detail and baked ambient occlusion."""
import bpy, sys, numpy as np, math, random
from mathutils import Vector
from mathutils.bvhtree import BVHTree
D = '/home/user/assets-src/vehicles/work/'; ids = sys.argv[sys.argv.index('--') + 1:]
def mesh_from(V, N, UV, I, S):
    q = np.round(V * 3000).astype(np.int64); _, first, inv = np.unique(q, axis=0, return_index=True, return_inverse=True); inv = inv.reshape(-1); T = inv[I]
    ok = (T[:, 0] != T[:, 1]) & (T[:, 1] != T[:, 2]) & (T[:, 0] != T[:, 2]); I, T, S = I[ok], T[ok], S[ok]; m = bpy.data.meshes.new('m'); m.from_pydata(V[first].tolist(), [], T.tolist())
    n = int(S.max()) + 1
    for k in range(n): m.materials.append(bpy.data.materials.new(str(k)))
    m.polygons.foreach_set('material_index', S.astype(np.int32)); uv = m.uv_layers.new(name='uv')
    if len(m.polygons) == len(I): uv.data.foreach_set('uv', UV[I].reshape(-1, 2).astype(np.float32).ravel())
    return m
def dump(o, crease):
    dg = bpy.context.evaluated_depsgraph_get(); e = o.evaluated_get(dg); m = e.to_mesh(); m.use_auto_smooth = True; m.auto_smooth_angle = math.radians(crease); m.polygons.foreach_set('use_smooth', [True] * len(m.polygons)); m.calc_normals_split(); m.calc_loop_triangles()
    n = len(m.loop_triangles); L = np.empty(n * 3, np.int32); m.loop_triangles.foreach_get('loops', L); mi = np.empty(n, np.int32); m.loop_triangles.foreach_get('material_index', mi); vi = np.empty(len(m.loops), np.int32); m.loops.foreach_get('vertex_index', vi); no = np.empty(len(m.loops) * 3, np.float32); m.loops.foreach_get('normal', no); co = np.empty(len(m.vertices) * 3, np.float32); m.vertices.foreach_get('co', co); uv = np.empty(len(m.loops) * 2, np.float32); m.uv_layers[0].data.foreach_get('uv', uv)
    V = co.reshape(-1, 3)[vi[L]]; N = no.reshape(-1, 3)[L]; U = uv.reshape(-1, 2)[L]; S = mi; e.to_mesh_clear()
    fl = np.concatenate([np.round(V * 4000), np.round(N * 60), np.round(U * 4096), np.repeat(S, 3)[:, None]], 1).astype(np.int64); _, first, inv = np.unique(fl, axis=0, return_index=True, return_inverse=True); return V[first], N[first], U[first], inv.reshape(-1, 3), S
random.seed(1); DIRS = []
while len(DIRS) < 28:
    v = Vector([random.uniform(-1, 1) for _ in range(3)])
    if .1 < v.length < 1: DIRS.append(v.normalized())
def ao(V, N, tree, reach):
    out = np.ones(len(V), np.float32)
    for i, (p, n) in enumerate(zip(V, N)):
        n = Vector(n); p = Vector(p); o = p + n * .012; h = w = 0.
        for d in DIRS:
            c = d.dot(n)
            if c < 0: d = -d; c = -c
            w += c; r = tree.ray_cast(o, d, reach)
            if r[0] is not None: h += c * (1 - r[3] / reach) ** .5
            elif d.y < 0 and o.y / -d.y < reach: h += c * .75 * (1 - o.y / -d.y / reach) ** .5
        out[i] = 1 - h / w
    return out
for cid in ids:
    z = np.load(D + cid + '.npz'); V, N, UV, I, S, slots = z['V'].astype(np.float64), z['N'], z['UV'], z['I'], z['S'], z['slots']; res = {}; solid = slots[:, 7] < .5
    tree = BVHTree.FromPolygons(V.tolist(), I[solid[S]].tolist())
    for k, target in enumerate(z['lods']):
        if k == 0 and len(I) <= target: a = (V, N, UV, I, S)
        else:
            m = mesh_from(V, N, UV, I, S); o = bpy.data.objects.new('o', m); bpy.context.scene.collection.objects.link(o); d = o.modifiers.new('d', 'DECIMATE'); d.ratio = min(1, target / len(I)); d.use_collapse_triangulate = True; a = dump(o, 38 if k == 0 else 45); bpy.data.objects.remove(o)
        occ = ao(a[0], a[1], tree, .7 if k < 2 else 1.0); res.update({f'V{k}': a[0], f'N{k}': a[1], f'U{k}': a[2], f'I{k}': a[3], f'S{k}': a[4], f'A{k}': occ}); print(cid, k, 'tris', len(a[3]), 'verts', len(a[0]))
    np.savez(D + cid + '_lod.npz', slots=slots, wheels=z['wheels'], n=len(z['lods']), **res)
