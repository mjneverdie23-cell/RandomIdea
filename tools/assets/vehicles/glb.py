"""Read a plain GLB into triangle soup per material (world space), and write our own GLB. Input files are untrusted: only numbers and images are read."""
import json, struct, io, numpy as np
from PIL import Image
CT = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
NC = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}
def read(path):
    b = open(path, 'rb').read(); n = struct.unpack_from('<I', b, 12)[0]; j = json.loads(b[20:20 + n]); bin_ = b[28 + n:]
    def acc(i):
        a = j['accessors'][i]; bv = j['bufferViews'][a['bufferView']]; t = np.dtype(CT[a['componentType']]); c = NC[a['type']]; o = bv.get('byteOffset', 0) + a.get('byteOffset', 0); st = bv.get('byteStride', 0) or t.itemsize * c
        raw = np.frombuffer(bin_, np.uint8, count=min(st * a['count'], len(bin_) - o), offset=o)
        if st == t.itemsize * c: r = raw[:st * a['count']].view(t).reshape(-1, c)
        else: r = np.stack([raw[k * t.itemsize:][:0].view(t) if False else np.lib.stride_tricks.as_strided(raw[k * t.itemsize:], (a['count'], t.itemsize), (st, 1)).copy().view(t)[:, 0] for k in range(c)], 1)
        r = r.astype(np.float64)
        return r / np.iinfo(t).max if a.get('normalized') else r
    def local(nd):
        if 'matrix' in nd: return np.array(nd['matrix'], float).reshape(4, 4).T
        m = np.eye(4); x, y, z, w = nd.get('rotation', [0, 0, 0, 1])
        m[:3, :3] = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]) * np.array(nd.get('scale', [1, 1, 1])); m[:3, 3] = nd.get('translation', [0, 0, 0]); return m
    parts = []
    def walk(i, M):
        nd = j['nodes'][i]; M = M @ local(nd)
        if 'mesh' in nd:
            for p in j['meshes'][nd['mesh']]['primitives']:
                if p.get('mode', 4) != 4: continue
                A = p['attributes']; v = acc(A['POSITION']) @ M[:3, :3].T + M[:3, 3]; N = np.linalg.inv(M[:3, :3]).T; no = acc(A['NORMAL']) @ N.T if 'NORMAL' in A else np.zeros_like(v); no /= np.linalg.norm(no, axis=1, keepdims=True) + 1e-12
                uv = acc(A['TEXCOORD_0'])[:, :2] if 'TEXCOORD_0' in A else np.zeros((len(v), 2)); ix = acc(p['indices'])[:, 0].astype(int).reshape(-1, 3) if 'indices' in p else np.arange(len(v)).reshape(-1, 3)
                if np.linalg.det(M[:3, :3]) < 0: ix = ix[:, ::-1]
                vc = acc(A['COLOR_0'])[:, :3] if 'COLOR_0' in A else None
                parts.append(dict(name=nd.get('name', ''), mat=p.get('material', -1), v=v, n=no, uv=uv, i=ix, vc=vc))
        for c in nd.get('children', []): walk(c, M)
    for r in j['scenes'][j.get('scene', 0)]['nodes']: walk(r, np.eye(4))
    mats = []
    for m in j.get('materials', []):
        g = m.get('pbrMetallicRoughness', {}); sg = m.get('extensions', {}).get('KHR_materials_pbrSpecularGlossiness', {}); t = g.get('baseColorTexture') or sg.get('diffuseTexture'); f = g.get('baseColorFactor') or sg.get('diffuseFactor') or [1, 1, 1, 1]
        mats.append(dict(name=m.get('name', ''), f=f, tex=j['textures'][t['index']]['source'] if t else None, mode=m.get('alphaMode', 'OPAQUE'), em=m.get('emissiveFactor', [0, 0, 0])))
    def image(i):
        im = j['images'][i]; bv = j['bufferViews'][im['bufferView']]; o = bv.get('byteOffset', 0); return Image.open(io.BytesIO(bin_[o:o + bv['byteLength']])).convert('RGBA')
    return parts, mats, image
