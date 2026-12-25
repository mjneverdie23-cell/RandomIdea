"""Blender: Rocketbox FBX -> npz with two mesh LODs, reduced skeleton and atlas UVs.  blender -b --python avatars.py -- Male_Adult_17 ..."""
import bpy, sys, re, os, numpy as np
from mathutils import Matrix
A = '/home/user/microsoft/microsoft-rocketbox/Assets/Avatars/'; OUT = '/home/user/assets-src/people/npz/'
KEEP = ['Pelvis', 'Spine', 'Spine1', 'Spine2', 'Neck', 'Head', 'L Clavicle', 'L UpperArm', 'L Forearm', 'L Hand', 'L Finger1', 'R Clavicle', 'R UpperArm', 'R Forearm', 'R Hand', 'R Finger1', 'L Thigh', 'L Calf', 'L Foot', 'L Toe0', 'R Thigh', 'R Calf', 'R Foot', 'R Toe0']
G = Matrix(((-1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))      # Blender (face -y, z up) -> game (face -z, y up)
strip = lambda n: re.sub(r'^Bip\d+ ', '', n)
def target(b):
    n = strip(b.name)
    if re.match(r'^[LR] Finger[234]', n): return n[0] + ' Finger1'
    while b and strip(b.name) not in KEEP: b = b.parent
    return strip(b.name) if b else 'Pelvis'
# atlas: body left 640x1024, head right-top 384x640, opacity right-bottom 384x384 (of 1024), v down
CELL = {'body': (0, 0, .625, 1), 'head': (.625, 0, .375, .625), 'opacity': (.625, .625, .375, .375)}
def part(name): return 'opacity' if 'opac' in name.lower() else 'head' if 'head' in name.lower() else 'body'
def extract(o, vg2bone, mats):
    me = o.data; me.calc_loop_triangles(); me.calc_normals_split(); uvl = me.uv_layers.active.data; W = o.matrix_world; N = (G.to_3x3() @ W.to_3x3()).inverted().transposed()
    P = np.array([(G @ (W @ v.co))[:] for v in me.vertices], np.float32); J = np.zeros((len(P), 4), np.uint8); Wt = np.zeros((len(P), 4), np.float32)
    for v in me.vertices:
        acc = {}
        for g in v.groups:
            b = vg2bone.get(g.group)
            if b is not None and g.weight > 0: acc[b] = acc.get(b, 0) + g.weight
        top = sorted(acc.items(), key=lambda t: -t[1])[:4] or [(0, 1)]; s = sum(t[1] for t in top)
        for k, (b, w) in enumerate(top): J[v.index, k] = b; Wt[v.index, k] = w / s
    keys = {}; V = []; I = []
    for t in me.loop_triangles:
        c = CELL[mats[t.material_index]]; us = [uvl[l].uv[:] for l in t.loops]; fu = np.floor(sum(u[0] for u in us) / 3); fv = np.floor(sum(u[1] for u in us) / 3)
        for l, vi, (u, v) in zip(t.loops, t.vertices, us):
            u = min(max(u - fu, .002), .998); v = min(max(v - fv, .002), .998); n = (N @ me.loops[l].normal).normalized(); q = (vi, round((c[0] + u * c[2]) * 8192), round((c[1] + (1 - v) * c[3]) * 8192), round(n.x * 12), round(n.y * 12), round(n.z * 12))
            i = keys.get(q)
            if i is None: i = keys[q] = len(V); V.append((vi, q[1] / 8192, q[2] / 8192, n.x, n.y, n.z))
            I.append(i)
    V = np.array(V); vi = V[:, 0].astype(int); return P[vi], V[:, 3:6].astype(np.float32), V[:, 1:3].astype(np.float32), J[vi], Wt[vi], np.array(I, np.uint32)
def tris(o): return sum(len(p.vertices) - 2 for p in o.data.polygons)
for name in sys.argv[sys.argv.index('--') + 1:]:
    bpy.ops.wm.read_factory_settings(use_empty=True); d = A + ('Adults/' if '_Adult_' in name else 'Professions/') + name
    bpy.ops.import_scene.fbx(filepath=f'{d}/Export/{name}.fbx'); arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE'); ms = [o for o in bpy.data.objects if o.type == 'MESH']
    bones = {strip(b.name): b for b in arm.data.bones}; W = arm.matrix_world; rest = np.zeros((len(KEEP), 4, 4)); parent = []
    for i, k in enumerate(KEEP):
        m = G @ W @ bones[k].matrix_local; r = m.to_quaternion().to_matrix().to_4x4(); r.translation = m.translation; rest[i] = np.array(r); p = bones[k].parent; parent.append(KEEP.index(strip(p.name)) if p and strip(p.name) in KEEP else -1)
    lods = [[], []]
    for o in ms:
        names = [part(m.name) for m in o.data.materials]; vg = {g.index: KEEP.index(target(arm.data.bones[g.name])) for g in o.vertex_groups if g.name in arm.data.bones}; T = sum(tris(m) for m in ms)
        for lod, want in ((0, 6800), (1, 1350)):
            c = o.copy(); c.data = o.data.copy(); bpy.context.collection.objects.link(c); c.modifiers.clear(); bpy.context.view_layer.objects.active = c
            if T > want * 1.05: m = c.modifiers.new('d', 'DECIMATE'); m.ratio = want / T; m.use_collapse_triangulate = True; bpy.ops.object.modifier_apply(modifier='d')
            lods[lod].append(extract(c, vg, names))
    out = {'rest': rest, 'parent': np.array(parent)}
    for l, L in enumerate(lods):
        off = 0; idx = []
        for x in L: idx.append(x[5] + off); off += len(x[0])
        for k, n in enumerate('PNUJW'): out[f'{n}{l}'] = np.concatenate([x[k] for x in L])
        out[f'I{l}'] = np.concatenate(idx)
    np.savez(OUT + name + '.npz', **out); P = out['P0']; print('AVATAR', name, 'tris', len(out['I0']) // 3, len(out['I1']) // 3, 'verts', len(P), len(out['P1']), 'y', P[:, 1].min().round(3), P[:, 1].max().round(3), 'z', P[:, 2].min().round(2), P[:, 2].max().round(2), 'parents', parent if name.endswith('17') else '')
