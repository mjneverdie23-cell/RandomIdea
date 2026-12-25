"""npz meshes + atlases -> public/models/people/avatars.bin (deflated: json header, quantised vertex blocks)."""
import json, struct, zlib, numpy as np
from PIL import Image
from rig import KEEP, IX
S = '/home/user/assets-src/people/npz/'; O = '/home/user/RandomIdea/public/models/people/'
# id, sex, role, tint: which clothes may be recoloured (t top, l trousers)
L = [('Male_Adult_17', 'm', 'player', ''), ('Female_Adult_04', 'f', 'casual', 't'), ('Female_Adult_07', 'f', 'casual', 'l'), ('Female_Adult_09', 'f', 'casual', ''), ('Female_Adult_14', 'f', 'casual', 'l'), ('Female_Adult_15', 'f', 'casual', 't'), ('Female_Adult_06', 'f', 'casual', ''), ('Business_Female_02', 'f', 'elder', ''), ('Business_Female_01', 'f', 'business', ''), ('Male_Adult_02', 'm', 'casual', 'tl'), ('Male_Adult_03', 'm', 'elder', ''), ('Male_Adult_04', 'm', 'casual', 'l'), ('Male_Adult_05', 'm', 'elder', ''), ('Male_Adult_10', 'm', 'casual', 'tl'), ('Male_Adult_12', 'm', 'casual', ''), ('Male_Adult_18', 'm', 'rain', 't'), ('Business_Male_02', 'm', 'business', ''), ('Construction_Male_08', 'm', 'worker', ''), ('Delivery_Male_01', 'm', 'casual', 't'), ('Sports_Female_02', 'f', 'sport', ''), ('Sports_Male_04', 'm', 'sport', ''), ('Police_Male_03', 'm', 'police', ''), ('Security_Female_01', 'f', 'police', ''), ('Police_Female_01', 'f', 'armed', '')]
top = [IX[k] for k in ('Spine1', 'Spine2', 'L Clavicle', 'R Clavicle', 'L UpperArm', 'R UpperArm', 'L Forearm', 'R Forearm', 'Spine')]; legs = [IX[k] for k in ('L Thigh', 'R Thigh', 'L Calf', 'R Calf', 'Pelvis')]
head = {'bones': KEEP, 'avatars': []}; data = b''
for name, sex, role, tint in L:
    d = np.load(S + name + '.npz'); tex = np.asarray(Image.open(O + name + '.webp').convert('RGB')).astype(float); lum = lambda u: (tex[np.minimum((u[:, 1] * tex.shape[0]).astype(int), tex.shape[0] - 1), np.minimum((u[:, 0] * tex.shape[1]).astype(int), tex.shape[1] - 1)] / 255) ** 2.2 @ [.21, .72, .07]
    a = {'id': name, 'sex': sex, 'role': role, 'tint': tint, 'rest': [[round(float(v), 5) for v in m[:3].T.reshape(-1)] for m in d['rest']], 'parent': d['parent'].tolist(), 'h': round(float(d['P0'][:, 1].max()), 3), 'lods': []}; ref = [.1, .1]
    for l in (0, 1):
        P, N, U, J, W, I = (d[f'{k}{l}'] for k in 'PNUJWI'); body = U[:, 0] < .624; wt = sum((W * (J == b)).sum(1) for b in top); wl = sum((W * (J == b)).sum(1) for b in legs); y = P[:, 1]; m = np.where(body, np.where(wt >= wl, np.clip(wt * 1.6 - .5, 0, 1), -np.clip(wl * 1.6 - .5, 0, 1)), 0)
        if l == 0: lu = lum(U); ref = [round(float(lu[m > .8].mean()), 4) if (m > .8).any() else .1, round(float(lu[m < -.8].mean()), 4) if (m < -.8).any() else .1]
        w = np.round(W * 255); w[:, 0] += 255 - w.sum(1); n = len(P); blk = np.round(P * 8192).astype('<i2').tobytes() + np.round(np.concatenate([N, m[:, None]], 1) * 127).astype('i1').tobytes() + np.round((U * [1, -1] + [0, 1]).clip(0, 1) * 65535).astype('<u2').tobytes() + J.astype('u1').tobytes() + w.astype('u1').tobytes() + I.astype('<u2').tobytes(); blk += b'\0' * (-len(blk) % 4); assert n < 65536
        a['lods'].append({'o': len(data), 'n': n, 'i': len(I)}); data += blk
    a['lum'] = ref; head['avatars'].append(a)
h = json.dumps(head, separators=(',', ':')).encode(); h += b' ' * (-len(h) % 4); raw = struct.pack('<I', len(h)) + h + data; c = zlib.compressobj(9, zlib.DEFLATED, -15); z = c.compress(raw) + c.flush(); open(O + 'avatars.bin', 'wb').write(z); print(len(raw), len(z), [(a['id'], a['lum']) for a in head['avatars']][:6])
