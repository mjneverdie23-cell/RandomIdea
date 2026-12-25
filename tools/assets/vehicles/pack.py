"""Stage 3: write quantised, meshopt-compressed GLBs (via gltf-transform) and the shared atlas into public/. usage: pack.py [ids]"""
import sys, os, json, struct, subprocess, numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cars import CARS
D = '/home/user/assets-src/vehicles/work/'; OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../public/models/vehicles/'); TEX = OUT + '../../textures/vehicles/'; os.makedirs(OUT, exist_ok=True); os.makedirs(TEX, exist_ok=True); CLI = '/home/user/assets-src/vehicles/node/node_modules/.bin/gltf-transform'
def write(cid):
    z = np.load(D + cid + '_lod.npz'); slots = z['slots']; j = dict(asset=dict(version='2.0'), scene=0, scenes=[dict(nodes=[0])], nodes=[dict(name=cid, children=[], extras=dict(wheels=np.round(z['wheels'], 3).tolist()))], meshes=[], accessors=[], bufferViews=[], buffers=[]); blob = b''
    def add(a, typ, ct, norm=False, target=34962, mm=False):
        nonlocal blob
        if len(blob) % 4: blob += b'\0' * (4 - len(blob) % 4)
        b = a.tobytes(); j['bufferViews'].append(dict(buffer=0, byteOffset=len(blob), byteLength=len(b), target=target)); blob += b; c = dict(bufferView=len(j['bufferViews']) - 1, componentType=ct, count=len(a), type=typ)
        if norm: c['normalized'] = True
        if mm: c['min'] = a.min(0).tolist(); c['max'] = a.max(0).tolist()
        j['accessors'].append(c); return len(j['accessors']) - 1
    for k in range(int(z['n'])):
        V, N, U, I, S, A = (z[f'{q}{k}'] for q in 'VNUISA')
        for glass in (0, 1):
            sel = (slots[S][:, 7] > .5) == bool(glass)
            if k and glass: continue
            if k: sel[:] = True
            if not sel.any(): continue
            i, s = I[sel], S[sel]; vs = np.full(len(V), -1); vs[i.reshape(-1)] = np.repeat(s, 3); used = np.unique(i); re = np.full(len(V), -1); re[used] = np.arange(len(used)); q = slots[vs[used]]; ao = (.25 + .75 * A[used])[:, None]; paint = q[:, 3:4]; ao = np.where(paint > 0, .35 + .65 * A[used][:, None], ao); ao = np.where(q[:, 6:7] > 0, 1, ao)
            col = np.clip(q[:, :3] * ao, 0, 1); rgba = np.concatenate([np.round(col * 65535), np.full((len(col), 1), 65535)], 1).astype(np.uint16); surf = np.round(np.stack([q[:, 3], q[:, 4], q[:, 5], q[:, 6] / 16], 1) * 255).astype(np.uint8)
            at = dict(POSITION=add(V[used].astype(np.float32), 'VEC3', 5126, mm=True), NORMAL=add(N[used].astype(np.float32), 'VEC3', 5126), COLOR_0=add(rgba, 'VEC4', 5123, True), _SURF=add(surf, 'VEC4', 5121, True), TEXCOORD_0=add(U[used].astype(np.float32), 'VEC2', 5126)); ia = add(re[i].reshape(-1).astype(np.uint32), 'SCALAR', 5125, target=34963)
            j['meshes'].append(dict(primitives=[dict(attributes=at, indices=ia)])); j['nodes'].append(dict(name=f"{'glass' if glass else 'solid'}{k}", mesh=len(j['meshes']) - 1)); j['nodes'][0]['children'].append(len(j['nodes']) - 1)
    j['buffers'] = [dict(byteLength=len(blob))]; js = json.dumps(j).encode(); js += b' ' * (-len(js) % 4); blob += b'\0' * (-len(blob) % 4); tmp = D + cid + '.glb'
    open(tmp, 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(js) + len(blob)) + struct.pack('<II', len(js), 0x4E4F534A) + js + struct.pack('<II', len(blob), 0x004E4942) + blob)
    subprocess.run([CLI, 'meshopt', tmp, OUT + cid + '.glb', '--level', 'high', '--quantize-position', '14', '--quantize-normal', '10', '--quantize-texcoord', '12', '--quantize-color', '8'], check=True, stdout=subprocess.DEVNULL); print(cid, os.path.getsize(OUT + cid + '.glb') // 1024, 'KB')
for c in sys.argv[1:] or [c for c in CARS if os.path.exists(D + c + '_lod.npz')]: write(c)
Image.open(D + 'atlas.png').save(TEX + 'atlas.webp', quality=82, method=6); print('atlas', os.path.getsize(TEX + 'atlas.webp') // 1024, 'KB')
