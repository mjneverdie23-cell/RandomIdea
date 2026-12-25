"""combine.py OUT.glb [OUT.npz]: joins the parts from Sculta (folder $O, normally out), paints every point (paint.py) and writes one GLB; the .npz is for studio.py."""
import sys, os, glob, json, struct, numpy as np, trimesh, paint, preview
O = os.environ.get('O', 'out')
def parts():                                                             # name, points in mm (z up), triangles, material
    for p in sorted(glob.glob(O + '/[0-9]*.glb')):
        S = trimesh.load(p, process=False)
        for node in S.graph.nodes_geometry:
            M, g = S.graph[node]; m = S.geometry[g]; v = trimesh.transform_points(m.vertices, M) * 1000; v = np.stack([v[:, 0], -v[:, 2], v[:, 1]], 1); f = np.asarray(m.faces)
            k, i = np.unique(np.round(v * 2e4).astype(np.int64), axis=0, return_inverse=True); i = i.ravel(); w = np.zeros((len(k), 3)); w[i] = v; f = i[f]; f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 2] != f[:, 0])]
            if np.linalg.det(M[:3, :3]) < 0: f = f[:, ::-1]
            yield os.path.basename(p)[:-4], node, w, f, m.visual.material.name.split('.')[0]
def write(path, items):                                                  # items: name, v, f, rgba, normals. Points in metres, y up
    B, V, A, M, N, off = [], [], [], [], [], 0
    def add(a, target, ct, ty, **k):
        nonlocal off
        b = a.tobytes(); b += b'\0' * (-len(b) % 4); V.append(dict(buffer=0, byteOffset=off, byteLength=len(b), target=target, **({'byteStride': a.strides[0]} if target == 34962 else {}))); B.append(b); off += len(b); A.append(dict(bufferView=len(V) - 1, componentType=ct, count=len(a) if a.ndim > 1 else a.size, type=ty, **k)); return len(A) - 1
    mats, ids = [], {}
    for name, v, f, c, n, mat in items:
        up = lambda a: np.stack([a[:, 0], a[:, 2], -a[:, 1]], 1); p = (up(v) / 1000).astype('<f4'); q = np.zeros((len(v), 4), 'i1'); q[:, :3] = np.round(up(n) * 127); col = np.full((len(v), 4), 65535, '<u2'); col[:, :3] = np.round(np.clip(c[:, :3], 0, 1) * 65535)
        if mat not in ids: ids[mat] = len(mats); mats.append(dict(name=mat, doubleSided=mat == 'fern', pbrMetallicRoughness=dict(metallicFactor=0, roughnessFactor=float(np.median(c[:, 3])))))
        P = dict(POSITION=add(p, 34962, 5126, 'VEC3', min=p.min(0).tolist(), max=p.max(0).tolist()), NORMAL=add(q, 34962, 5120, 'VEC3', normalized=True), COLOR_0=add(col, 34962, 5123, 'VEC4', normalized=True))
        M.append(dict(name=name, primitives=[dict(attributes=P, indices=add(f.astype('<u4').ravel(), 34963, 5125, 'SCALAR'), material=ids[mat])])); N.append(dict(name=name, mesh=len(M) - 1))
    js = json.dumps(dict(asset=dict(version='2.0', generator='Sculta + combine.py'), extensionsUsed=['KHR_mesh_quantization'], extensionsRequired=['KHR_mesh_quantization'], scene=0, scenes=[dict(nodes=list(range(len(N))))], nodes=N, meshes=M, materials=mats, accessors=A, bufferViews=V, buffers=[dict(byteLength=off)]), separators=(',', ':')).encode(); js += b' ' * (-len(js) % 4); b = b''.join(B)
    open(path, 'wb').write(struct.pack('<4sIII4s', b'glTF', 2, 28 + len(js) + len(b), len(js), b'JSON') + js + struct.pack('<I4s', len(b), b'BIN\0') + b)
def shading(v, f, name):                                                 # neck, trunk and tail dip under each other at the ends: normals as if they did not
    if name not in ('neck', 'shoulder', 'hip', 'tail'): return paint.normals(v, f)
    x, y, z = v.T; G = preview.load(['lib.sculta', 'trunk.sculta']); t, b = G['spl'](G['TOP'], 12, x), G['spl'](G['BOT'], 12, x); r = np.stack([0 * x, y - G['swing'](x), z - b - .43 * (t - b)], 1)
    e = x - x.min() if name == 'tail' else np.minimum(x - x.min(), x.max() - x); return paint.normals(v + (.9 * G['ss'](1.5, 0, e) / np.maximum(np.linalg.norm(r, axis=1), 1e-6))[:, None] * r, f)
if __name__ == '__main__':
    group = {}
    for p, node, v, f, mat in parts(): group.setdefault((p, mat) if mat in ('fern', 'stone', 'tooth', 'claw') else (p, mat, node), []).append((node, v, f))
    items, tris = [], 0
    for key, L in group.items():
        k = np.cumsum([0] + [len(v) for _, v, _ in L]); v = np.concatenate([v for _, v, _ in L]); f = np.concatenate([f + a for (_, _, f), a in zip(L, k)]); name = {'fern': 'ferns', 'stone': 'stones', 'tooth': 'teeth', 'claw': 'claws'}.get(key[1]) or (key[0][3:] if key[2] == 'leg' else key[2] + key[0][key[0].rindex('_'):] if key[2][-1].isdigit() else key[2]); assert name not in [i[0] for i in items]
        items.append((name, v, f, paint.paint(v, f, key[1], key[0] + name), shading(v, f, name), key[1])); tris += len(f)
    write(sys.argv[1], items); A = np.concatenate([i[1] for i in items if i[5] not in ('mud', 'fern', 'stone', 'water')]); print(f'{len(items)} parts, {tris:,} triangles, animal {np.ptp(A, 0).round(1)} mm, {sum(len(i[1]) for i in items):,} points')
    if len(sys.argv) > 2:
        d = {}
        for name, v, f, c, n, mat in items: d |= {name + '|v': v.astype('f4'), name + '|f': f.astype('i4'), name + '|c': c.astype('f4'), name + '|n': n.astype('f4'), name + '|m': json.dumps([mat, {}])}
        np.savez(sys.argv[2], **d)
