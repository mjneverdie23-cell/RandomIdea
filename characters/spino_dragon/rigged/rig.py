"""rig.py OUT.glb: puts skeleton, weights and motions into the light model (lowpoly/spino_dragon_low.glb). Everything else in the file stays as it is."""
import sys, json, struct, numpy as np; from scipy.spatial import cKDTree; from scipy.spatial.transform import Rotation; import skeleton, motion; from skeleton import unit, four
SRC = 'lowpoly/spino_dragon_low.glb'; UP = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0.]])            # z up to y up
def read(path): b = open(path, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; return json.loads(b[20:20 + n]), b[28 + n:]
def array(j, B, i): a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; n = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4, MAT4=16)[a['type']]; return np.frombuffer(B, {5121: 'u1', 5123: '<u2', 5125: '<u4', 5126: '<f4'}[a['componentType']], a['count'] * n, v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(-1, n)
def turned(R):                                                           # each bone at rest: its y axis runs along the bone, as Blender wants it
    out = []
    for a, e in zip(R.at, R.end): y = UP @ unit(e - a); x = np.cross(y, [0, 1, 0]) if abs(y[1]) < .95 else np.cross(y, [0, 0, 1.]); x = unit(x); out.append(np.stack([x, y, np.cross(x, y)], 1))
    return np.array(out)
def main(out, clips):
    C, R, W, webs = skeleton.build(); D = motion.Dragon(R, webs); j, B = read(SRC); B = bytearray(B[:j['buffers'][0]['byteLength']]); name = list(C); V = np.concatenate([C[n][0] for n in name]); A = np.concatenate([W[n] for n in name]); own = np.repeat(np.arange(len(name)), [len(C[n][0]) for n in name]); I4, W4 = four(A)
    def acc(a, ty, ct, **k):
        while len(B) % 4: B.append(0)
        j['bufferViews'].append(dict(buffer=0, byteOffset=len(B), byteLength=a.nbytes, **({'target': k.pop('target')} if 'target' in k else {}))); B.extend(a.tobytes()); j['accessors'].append(dict(bufferView=len(j['bufferViews']) - 1, componentType=ct, count=a.size if ty == 'SCALAR' else len(a), type=ty, **k)); return len(j['accessors']) - 1
    group = dict(plates='plate', tail_spikes='spike', claws=('claws', 'wing_claw'), teeth='teeth', tongue='tongue', skin='skin')
    for node in j['nodes']:
        p = j['meshes'][node['mesh']]['primitives'][0]; n = node['name']; key = next((v for k, v in group.items() if n.startswith(k)), n); k = np.isin(own, [i for i, x in enumerate(name) if x.startswith(key)]); k = np.where(k)[0]; v = array(j, B, p['attributes']['POSITION']) @ UP * 1000; d, q = cKDTree(V[k]).query(v); assert d.max() < .01, (n, d.max()); q = k[q]; p['attributes']['JOINTS_0'] = acc(I4[q].astype('u1'), 'VEC4', 5121, target=34962); p['attributes']['WEIGHTS_0'] = acc(W4[q].astype('<f4'), 'VEC4', 5126, target=34962); node['skin'] = 0
    rest = turned(R); J = D.J @ UP.T / 1000; first = len(j['nodes']); par = np.array(R.parent); quat = lambda M: Rotation.from_matrix(M).as_quat()
    lr = np.array([rest[p].T @ rest[b] if p >= 0 else rest[b] for b, p in enumerate(par)]); lt = np.array([rest[p].T @ (J[b] - J[p]) if p >= 0 else J[b] for b, p in enumerate(par)]); q0 = quat(lr)
    for b, n in enumerate(R.name): j['nodes'].append(dict(name=n, translation=lt[b].tolist(), rotation=q0[b].tolist(), **({'children': [first + int(c) for c in np.where(par == b)[0]]} if (par == b).any() else {})))
    ib = np.zeros((len(J), 4, 4)); ib[:, :3, :3] = rest.transpose(0, 2, 1); ib[:, :3, 3] = -np.einsum('bji,bj->bi', rest, J); ib[:, 3, 3] = 1; j['skins'] = [dict(name='dragon', joints=list(range(first, first + len(J))), skeleton=first, inverseBindMatrices=acc(ib.transpose(0, 2, 1).astype('<f4').reshape(-1, 16), 'MAT4', 5126))]
    j['scenes'][0]['nodes'].append(first); j['animations'] = []; helpers = {w['bone'] for w in webs}
    for c in clips:
        T, ch = motion.CLIPS[c](); Q, P = D.clip(T, ch); print(c, len(Q), 'frames, leg stretch', round(D.reach, 3)); Q, P = np.r_[Q, Q[:1]], np.r_[P, P[:1]]; time = acc((np.arange(len(Q)) / motion.FPS).astype('<f4'), 'SCALAR', 5126, min=[0.], max=[(len(Q) - 1) / motion.FPS]); wr = UP @ Q @ UP.T @ rest[None]; wp = P @ UP.T / 1000; S, H = [], []
        for b, n in enumerate(R.name):
            p = par[b]
            if p < 0: continue
            q = quat(np.einsum('tji,tjk->tik', wr[:, p], wr[:, b])); s = np.cumprod(np.r_[1, np.where((q[1:] * q[:-1]).sum(1) < 0, -1, 1)]); q = q * s[:, None]; x = np.einsum('tji,tj->ti', wr[:, p], wp[:, b] - wp[:, p])
            if Rotation.from_quat(q).inv().__mul__(Rotation.from_quat(q0[b])).magnitude().max() > 1e-5: S.append(dict(input=time, output=acc(q.astype('<f4'), 'VEC4', 5126), interpolation='LINEAR')); H.append(dict(sampler=len(S) - 1, target=dict(node=first + b, path='rotation')))
            if abs(x - lt[b]).max() > 1e-6: assert n in helpers or n == 'pelvis', n; S.append(dict(input=time, output=acc(x.astype('<f4'), 'VEC3', 5126), interpolation='LINEAR')); H.append(dict(sampler=len(S) - 1, target=dict(node=first + b, path='translation')))
        j['animations'].append(dict(name=c, samplers=S, channels=H))
    j['asset']['generator'] = 'Sculta + bake.py + rig.py'
    while len(B) % 4: B.append(0)
    j['buffers'][0]['byteLength'] = len(B); t = json.dumps(j, separators=(',', ':')).encode(); t += b' ' * (-len(t) % 4); open(out, 'wb').write(struct.pack('<4sIIII', b'glTF', 2, 28 + len(t) + len(B), len(t), 0x4E4F534A) + t + struct.pack('<II', len(B), 0x004E4942) + bytes(B))
    print(out, len(J), 'bones', round(len(t) / 1e6 + len(B) / 1e6, 1), 'MB')
if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2:] or list(motion.CLIPS))
