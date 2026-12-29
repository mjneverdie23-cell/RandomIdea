"""bake.py ANIMAL [size]: takes the light model from Sculta (out/ANIMAL_low.obj), unrolls it along its own rows and columns and stores colour and fine
relief of the detailed model in two textures. Writes into lowpoly/ of the animal: ANIMAL_low.glb (ready to use), ANIMAL_low.obj + .mtl (four-sided faces) and the textures."""
import sys, os, io, json, struct, numpy as np; from PIL import Image; from scipy.spatial import cKDTree; from scipy.ndimage import distance_transform_edt
from cage import normals, unit; from fit import Target; from retopo import detailed, home, HERE
MORE = dict(eye=2.2, tooth=1.2, mouth=1.2, web=.8, scute=1.)              # finer texture than the body for these materials
OUT = dict(spino_dragon=dict(ski=1.8, web=1.2, pla=.6))                 # mm outside the light model where the look at the detailed one starts, where its relief is high
def obj(path):
    O, V, n = {}, [], 0
    for l in open(path):
        if l.startswith('o '): cur = O[l[2:].strip()] = ([], [])
        elif l.startswith('v '): V.append([float(x) for x in l.split()[1:4]])
        elif l.startswith('f '): cur[0].append([int(x.split('/')[0]) - 1 for x in l.split()[1:]])
    V = np.array(V); out = {}
    for k, (f, _) in O.items(): f = np.array(f); u, q = np.unique(f, return_inverse=True); assert f.shape[1] == 4; out[k] = V[u], q.reshape(f.shape)
    return out
def lengths(V, F, RC, ax):
    """Knots of the rows (ax 0) or columns (ax 1) of a chart and their mean distances in mm."""
    k = np.unique(RC[..., ax].round(4)); a, b = RC, np.roll(RC, -1, 1); L = np.linalg.norm(V[F] - V[np.roll(F, -1, 1)], axis=2); da, do = abs(a - b)[..., ax], abs(a - b)[..., 1 - ax]; m = (da > .2) & (do < .6); lo, hi, w = np.minimum(a, b)[..., ax][m], np.maximum(a, b)[..., ax][m], (L / np.maximum(da, .01))[m]; d = []
    for s, e in zip(k[:-1], k[1:]): q = (lo < s + 1e-3) & (hi > e - 1e-3); d.append((e - s) * w[q].mean() if q.any() else .5)
    return k, np.r_[0, np.cumsum(d)]
def pack(S, W, pad):
    """Places the rectangles (w, h) on a square of W pixels from the bottom upwards; turned ones allowed. None = does not fit."""
    sky = [(0, 0, W)]; out = {}
    for i in sorted(range(len(S)), key=lambda i: -max(S[i])):
        best = None
        for turn in (False, True):
            w, h = (S[i][::-1] if turn else S[i]); w, h = w + pad, h + pad
            for a in range(len(sky)):
                x = sky[a][0]
                if x + w > W: break
                y, b = 0, a
                while b < len(sky) and sky[b][0] < x + w: y = max(y, sky[b][1]); b += 1
                if y + h <= W and (best is None or (y + h, x) < best[0]): best = ((y + h, x), x, y, w, h, turn)
        if best is None: return None
        _, x, y, w, h, turn = best; out[i] = (x + pad // 2, y + pad // 2, turn); new = []
        for sx, sy, sw in sky:
            if sx < x: new.append((sx, sy, min(sw, x - sx)))
            if sx + sw > x + w: q = max(sx, x + w); new.append((q, sy, sx + sw - q))
        new.append((x, y + h, w)); new.sort(); sky = []
        for s in new:
            if sky and sky[-1][1] == s[1]: sky[-1] = (sky[-1][0], s[1], sky[-1][2] + s[2])
            else: sky.append(s)
    return out
def bake(name, W=4096, pad=10):
    D = detailed(name); O = obj(f'{HERE}/out/{name}_low.obj'); Z = np.load(f'{HERE}/out/{name}_layout.npz'); rows, patches = json.loads(str(Z['rows'])), json.loads(str(Z['patches'])); G = []
    for i, r in enumerate(rows):                                          # charts: part, faces, rows/columns, scale
        V, F = O[r['name']]; RC = Z[f'RC{i}']; assert len(F) == len(RC), r; N = normals(V, F)
        for j in (range(len(patches)) if i == 0 else [0]):
            m = Z['I0'] == j if i == 0 else np.ones(len(F), bool); G.append(dict(row=i, F=F[m], RC=RC[m], V=V, N=N, px=patches[j][1] if i == 0 else MORE.get(r['mat'], 1.), m=np.where(m)[0]))
    for g in G: g['kr'], g['r'] = lengths(g['V'], g['F'], g['RC'], 0); g['kc'], g['c'] = lengths(g['V'], g['F'], g['RC'], 1)
    lo, hi = .5, 60.
    for _ in range(13):
        s = (lo * hi) ** .5; P = pack([(int(np.ceil(g['c'][-1] * s * g['px'])) + 1, int(np.ceil(g['r'][-1] * s * g['px'])) + 1) for g in G], W, pad); lo, hi = (s, hi) if P else (lo, s); best = (s, P) if P else best
    s, P = best; ti, tb, tg = np.full((W, W), -1, np.int32), np.zeros((W, W, 2), 'f4'), []; n = 0
    for i, g in enumerate(G):                                             # texture places of every corner in pixels, then every pixel's triangle
        x0, y0, turn = P[i]; u = np.interp(g['RC'][..., 1], g['kc'], g['c']) * s * g['px']; v = np.interp(g['RC'][..., 0], g['kr'], g['r']) * s * g['px']; g['uv'] = np.stack([v + x0 + .5, u + y0 + .5] if turn else [u + x0 + .5, v + y0 + .5], -1); T = np.concatenate([[0, 1, 2], [0, 2, 3]]).reshape(2, 3); g['n0'] = n
        for f, q in enumerate(g['uv']):
            for k in T:
                a, b, c = q[k]; l, h = np.floor(np.minimum(np.minimum(a, b), c) - .5).astype(int), np.ceil(np.maximum(np.maximum(a, b), c) + .5).astype(int); X, Y = np.meshgrid(np.arange(l[0], h[0]) + .5, np.arange(l[1], h[1]) + .5); d = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
                if abs(d) > 1e-9: w1 = ((X - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (Y - a[1])) / d; w2 = ((b[0] - a[0]) * (Y - a[1]) - (X - a[0]) * (b[1] - a[1])) / d; m = (w1 > -.02) & (w2 > -.02) & (w1 + w2 < 1.02); yy, xx = (Y[m] - .5).astype(int), (X[m] - .5).astype(int); ti[yy, xx] = n; tb[yy, xx] = np.stack([w1[m], w2[m]], 1)
                n += 1
        # direction of the texture on the surface, averaged per point of the chart
        V, F, uv = g['V'], g['F'], g['uv']; tan = np.zeros((len(V), 3)); sg = 0
        for k in T: e1, e2, d1, d2 = V[F[:, k[1]]] - V[F[:, k[0]]], V[F[:, k[2]]] - V[F[:, k[0]]], uv[:, k[1]] - uv[:, k[0]], uv[:, k[2]] - uv[:, k[0]]; det = d1[:, 0] * d2[:, 1] - d2[:, 0] * d1[:, 1]; t = unit((e1 * d2[:, 1:] - e2 * d1[:, 1:]) * np.sign(det)[:, None]); b_ = unit((e2 * d1[:, :1] - e1 * d2[:, :1]) * np.sign(det)[:, None]); [np.add.at(tan, F[:, q], t) for q in k]; sg += np.sign((np.cross(g['N'][F[:, k[0]]], t) * b_).sum(1)).sum()
        t = tan - g['N'] * (tan * g['N']).sum(1, keepdims=True); t = np.where(np.linalg.norm(t, axis=1, keepdims=True) > 1e-6, t, np.cross(g['N'], np.where(abs(g['N'][:, :1]) < .9, [[1., 0, 0]], [[0, 1., 0]]))); g['T'] = unit(t); g['w'] = 1. if sg > 0 else -1.          # +1: the bitangent is N x T in the direction of growing v (downwards in the picture)
    # every pixel: look from just outside straight down onto the detailed model
    y, x = np.where(ti >= 0); t = ti[y, x]; b = tb[y, x].astype(float); col, nrm = np.zeros((W, W, 3), 'f4'), np.zeros((W, W, 3), 'f4'); col[:] = .2; nrm[:] = (0, 0, 1); keep = json.loads(str(Z['keep'])); tg = {}; miss = 0
    owner = np.concatenate([np.full(2 * len(g['F']), i) for i, g in enumerate(G)]); part = [rows[g['row']]['part'] for g in G]; far = []
    TF = np.concatenate([np.stack([g['F'][:, [0, 1, 2]], g['F'][:, [0, 2, 3]]], 1).reshape(-1, 3) + o for g, o in zip(G, np.r_[0, np.cumsum([len(g['V']) for g in G])])]); AV, AN, AT = (np.concatenate([g[k] for g in G]) for k in 'VNT'); AW = np.array([g['w'] for g in G]); names = np.array(part)[owner[t]]
    for q in dict.fromkeys(part):
        M = [D[n] for n in keep] if q == 'skin' else [D[q]]; o = np.r_[0, np.cumsum([len(m['v']) for m in M])]; v, f, c, nn = np.concatenate([m['v'] for m in M]), np.concatenate([m['f'] + k for m, k in zip(M, o)]), np.concatenate([m['c'] for m in M]), np.concatenate([m['n'] for m in M]); tar = Target(v, f); tree = None; I = np.where(names == q)[0]; out = OUT.get(name, {}).get(q[:3], .7 if q == 'skin' else .35)
        for J in np.array_split(I, max(1, len(I) // 700000)):
            w = np.stack([1 - b[J].sum(1), b[J, 0], b[J, 1]], 1)[..., None]; k = TF[t[J]]; p, n_, tn = (AV[k] * w).sum(1), unit((AN[k] * w).sum(1)), (AT[k] * w).sum(1); tn = unit(tn - n_ * (tn * n_).sum(1, keepdims=True)); hit = np.full(len(J), -1); at = p.copy()
            for sgn, d0, reach in ((-1, out, out + 1.6), (1, 0, 2.), (-1, 0, 2.)):
                r = np.where(hit < 0)[0]
                if not len(r): break
                a, h = tar.hit(p[r] - sgn * n_[r] * d0 if d0 else p[r], sgn * n_[r]); ok = (a >= 0) & (h < reach); ok[ok] &= (tar.fn[a[ok]] * n_[r[ok]]).sum(1) > .15; hit[r[ok]] = a[ok]; at[r[ok]] = p[r[ok]] + n_[r[ok]] * (d0 - h[ok] if sgn < 0 else h[ok])[:, None]
            C, Q = np.zeros((len(J), 3)), np.zeros((len(J), 3)); r = hit >= 0; F3 = f[hit[r]]; A, B_, C_ = v[F3[:, 0]], v[F3[:, 1]], v[F3[:, 2]]; e1, e2, e = B_ - A, C_ - A, at[r] - A; d11, d12, d22, d31, d32 = (e1 * e1).sum(1), (e1 * e2).sum(1), (e2 * e2).sum(1), (e * e1).sum(1), (e * e2).sum(1); de = np.maximum(d11 * d22 - d12 * d12, 1e-18); u1, u2 = np.clip((d22 * d31 - d12 * d32) / de, 0, 1), np.clip((d11 * d32 - d12 * d31) / de, 0, 1); ww = np.stack([1 - u1 - u2, u1, u2], 1)[..., None]
            C[r] = (c[F3] * ww).sum(1); Q[r] = unit((nn[F3] * ww).sum(1)); far.append(abs(((at - p) * n_).sum(1))[r]) if q == 'skin' else None
            if (~r).any(): tree = tree or cKDTree(v); _, z = tree.query(p[~r], workers=1); C[~r] = c[z]; Q[~r] = n_[~r]; miss += (~r).sum()
            bt = np.cross(n_, tn) * AW[owner[t[J]]][:, None]; loc = np.stack([(Q * tn).sum(1), (Q * bt).sum(1), np.maximum((Q * n_).sum(1), .05)], 1); col[y[J], x[J]] = C; nrm[y[J], x[J]] = unit(loc)
    far = np.concatenate(far); rep = dict(texel_per_mm=round(float(s), 1), median_mm=round(float(np.median(far)), 3), p95_mm=round(float(np.quantile(far, .95)), 3), p99_mm=round(float(np.quantile(far, .99)), 3), no_hit=round(float(miss / len(t)), 4), filled=round(len(t) / W / W, 3))
    ix = distance_transform_edt(ti < 0, return_distances=False, return_indices=True); col, nrm = col[tuple(ix)], nrm[tuple(ix)]; sr = np.where(col < .0031308, col * 12.92, 1.055 * np.maximum(col, 0) ** (1 / 2.4) - .055); R = home(name) + '/lowpoly'; os.makedirs(R, exist_ok=True)
    nrm[..., 1] *= -1                                                     # glTF and Blender: green points up in the picture
    im = {}
    for k, a, ql in (('color', sr, 90), ('normal', nrm * .5 + .5, 92)): bio = io.BytesIO(); Image.fromarray(np.round(np.clip(a, 0, 1) * 255).astype('u1')).save(bio, 'JPEG', quality=ql, subsampling=0 if k == 'normal' else 2, optimize=True); im[k] = bio.getvalue(); open(f'{R}/{name}_{k}.jpg', 'wb').write(im[k])
    write(name, G, rows, D, im, W, R); tr = 2 * sum(len(g['F']) for g in G); rep |= dict(skin_faces=int((Z['I0'] >= 0).sum()), faces=tr // 2, triangles=tr, points=sum(len(O[r['name']][0]) for r in rows), parts=len(rows), detailed_triangles=sum(len(d['f']) for n, d in D.items() if d['mat'] in {r['mat'] for r in rows} | {'cheek', 'club'}), glb_mb=round(os.path.getsize(f'{R}/{name}_low.glb') / 1e6, 1)); json.dump(rep, open(f'{HERE}/out/{name}_report.json', 'w')); print(name, rep, flush=True)
def write(name, G, rows, D, im, W, R):
    B, BV, AC, ME, NO, MA, off = [], [], [], [], [], [], 0
    def blob(b, **k): nonlocal off; b += b'\0' * (-len(b) % 4); BV.append(dict(buffer=0, byteOffset=off, byteLength=len(b), **k)); B.append(b); off += len(b); return len(BV) - 1
    def acc(a, ty, ct, tar, **k): AC.append(dict(bufferView=blob(a.tobytes(), target=tar), componentType=ct, count=a.size if ty == 'SCALAR' else len(a), type=ty, **k)); return len(AC) - 1
    up = lambda a: np.stack([a[:, 0], a[:, 2], -a[:, 1]], 1); rough = {d['mat']: d['rough'] for d in D.values()}; group = {}
    for g in G: r = rows[g['row']]; group.setdefault((r['part'], r['mat']), []).append(g)
    mats = list(dict.fromkeys(m for _, m in group)); ims = [blob(im[k]) for k in ('color', 'normal')]
    for m in mats: MA.append(dict(name=m, pbrMetallicRoughness=dict(baseColorTexture=dict(index=0), metallicFactor=0, roughnessFactor=round(rough[m], 3)), normalTexture=dict(index=1)))
    ob = [f'# {name}: light version, four-sided faces. mm, z up', f'mtllib {name}_low.mtl']; nv = nt = 0; seen = {}; body = []
    for (part, m), L in group.items():
        P, N, T, U, X, o = [], [], [], [], [], 0
        for g in L:
            f = g['F'].ravel(); uv = g['uv'].reshape(-1, 2) / W; key = np.concatenate([f[:, None], np.round(uv * W * 64)], 1).astype(np.int64); _, a, q = np.unique(key, axis=0, return_index=True, return_inverse=True); q = q.ravel(); P.append(g['V'][f[a]]); N.append(g['N'][f[a]]); T.append(np.c_[up(g['T'][f[a]]), np.full(len(a), -g['w'])]); U.append(uv[a]); q = q.reshape(-1, 4); X.append(np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]], 1).reshape(-1, 3) + o); o += len(a)
            if g['row'] not in seen: seen[g['row']] = nv; nv += len(g['V']); ob += ['v %.3f %.3f %.3f' % tuple(p) for p in g['V']]; body.append(f'o {rows[g["row"]]["name"]}\nusemtl {m}')
            ob += ['vt %.6f %.6f' % (p[0], 1 - p[1]) for p in uv[a]]; body += ['f ' + ' '.join(f'{v + seen[g["row"]] + 1}/{t + nt + 1}' for v, t in zip(ff, qq)) for ff, qq in zip(g['F'], q)]; nt += len(a)
        p = (up(np.concatenate(P)) / 1000).astype('<f4'); x = np.concatenate(X).astype('<u2' if o < 65535 else '<u4')
        A = dict(POSITION=acc(p, 'VEC3', 5126, 34962, min=p.min(0).tolist(), max=p.max(0).tolist()), NORMAL=acc(up(np.concatenate(N)).astype('<f4'), 'VEC3', 5126, 34962), TANGENT=acc(np.concatenate(T).astype('<f4'), 'VEC4', 5126, 34962), TEXCOORD_0=acc(np.concatenate(U).astype('<f4'), 'VEC2', 5126, 34962))
        ME.append(dict(name=part, primitives=[dict(attributes=A, indices=acc(x.ravel(), 'SCALAR', 5123 if o < 65535 else 5125, 34963), material=mats.index(m))])); NO.append(dict(name=part, mesh=len(ME) - 1))
    js = json.dumps(dict(asset=dict(version='2.0', generator='Sculta + bake.py'), scene=0, scenes=[dict(nodes=list(range(len(NO))))], nodes=NO, meshes=ME, materials=MA, textures=[dict(source=0, sampler=0), dict(source=1, sampler=0)], samplers=[dict(magFilter=9729, minFilter=9987)], images=[dict(bufferView=i, mimeType='image/jpeg', name=f'{name}_{k}') for i, k in zip(ims, ('color', 'normal'))], accessors=AC, bufferViews=BV, buffers=[dict(byteLength=off)]), separators=(',', ':')).encode(); js += b' ' * (-len(js) % 4)
    open(f'{R}/{name}_low.glb', 'wb').write(struct.pack('<4sIIII', b'glTF', 2, 28 + len(js) + off, len(js), 0x4E4F534A) + js + struct.pack('<II', off, 0x004E4942) + b''.join(B))
    open(f'{R}/{name}_low.obj', 'w').write('\n'.join(ob + ['s 1'] + body) + '\n'); open(f'{R}/{name}_low.mtl', 'w').write(''.join(f'newmtl {m}\nKd 1 1 1\nPr {rough[m]:.2f}\nmap_Kd {name}_color.jpg\nnorm {name}_normal.jpg\n\n' for m in mats))
if __name__ == '__main__': bake(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 4096)
