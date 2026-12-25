"""Stage 1: downloaded GLB -> cleaned triangle soup with material slots and one shared atlas (run with -I).
usage: convert.py <id>...   reads raw/<key>.glb, writes work/<id>.npz and work/atlas.png; then lod.py (Blender) and pack.py."""
import sys, json, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import glb
from PIL import Image
from cars import CARS, TILES
D = '/home/user/assets-src/vehicles/'; os.makedirs(D + 'work', exist_ok=True)
CH = dict(none=0, head=1, tail=2, brake=3, left=4, right=5, blueA=6, blueB=7, reverse=8, sign=9, cabin=10)
AW, AH, TS = 2048, 1024, 512
def tile_xy(name): i = list(TILES).index(name); return (i % 4) * TS, (i // 4) * TS
def atlas():
    im = Image.new('RGB', (AW, AH), (255, 255, 255))
    for n, (key, mi, mode) in TILES.items():
        parts, mats, img = glb.read(D + f'raw/{key}.glb'); t = img(mats[mi]['tex']).convert('RGB')
        if mode == 'paint':   # neutralise the paint so the instance colour can tint it
            a = np.asarray(t).astype(float); l = a.max(2); p = np.percentile(l[l > 150], 60); a = np.where(l[..., None] > 110, np.clip(a / p * 255, 0, 255), a); t = Image.fromarray(a.astype(np.uint8))
        im.paste(t.resize((TS - 4, TS - 4), Image.LANCZOS), (tile_xy(n)[0] + 2, tile_xy(n)[1] + 2))
    im.paste((255, 255, 255), (AW - 16, AH - 16, AW, AH)); im.save(D + 'work/atlas.png')
WHITE = ((AW - 8) / AW, (AH - 8) / AH)
def comps(tri_v):
    """connected components of triangles by welded position"""
    q = np.round(tri_v.reshape(-1, 3) * 2000).astype(np.int64); _, inv = np.unique(q, axis=0, return_inverse=True); inv = inv.reshape(-1, 3); par = np.arange(inv.max() + 1)
    def find(a):
        while par[a] != a: par[a] = par[par[a]]; a = par[a]
        return a
    for a, b, c in inv:
        ra, rb = find(a), find(b); par[rb] = ra; rc = find(c); par[rc] = find(a)
    r = np.array([find(a) for a in inv[:, 0]]); return np.unique(r, return_inverse=True)[1]
def hexrgb(h): h = int(h, 16) if isinstance(h, str) else h; return np.array([(h >> 16 & 255), (h >> 8 & 255), (h & 255)]) / 255
def lin(c): c = np.asarray(c, float); return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
def srgb(c): c = np.asarray(c, float); return np.where(c <= .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-9) ** (1 / 2.4) - .055)
def run(cid):
    C = CARS[cid]; parts, mats, img = glb.read(D + f"raw/{C['key']}.glb"); W, H, L = C['size']; imgs = {}
    rot = {'-z': np.eye(3), '+z': np.diag([-1., 1, -1]), '-x': np.array([[0, 0, -1.], [0, 1, 0], [1, 0, 0]]), '+x': np.array([[0, 0, 1.], [0, 1, 0], [-1, 0, 0]])}[C['nose']]
    TV, TN, TU, TM = [], [], [], []
    for p in parts:
        if C['mats'].get(p['mat']) == 'drop': continue
        TV.append((p['v'] @ rot.T)[p['i']]); TN.append((p['n'] @ rot.T)[p['i']]); TU.append(p['uv'][p['i']]); TM.append(np.full(len(p['i']), p['mat']))
    V, N, U, M = map(np.concatenate, (TV, TN, TU, TM)); c0 = comps(V); ex = np.zeros(c0.max() + 1); a0 = np.full((len(ex), 3), 1e18); b0 = -a0
    for k in range(3): np.minimum.at(a0, c0, V[:, k]); np.maximum.at(b0, c0, V[:, k])
    big = ((b0 - a0).max(1) > .004 * (V.max() - V.min()))[c0]; V, N, U, M = V[big], N[big], U[big], M[big]; body = V.reshape(-1, 3)
    lo, hi = body.min(0), body.max(0); s = L / (hi[2] - lo[2]); sx = s * C.get('wide', 1); V = (V - [(lo[0] + hi[0]) / 2, lo[1], (lo[2] + hi[2]) / 2]) * [sx, s * C.get('tall', 1), s]
    # wheels: round components that touch the ground
    cid_ = comps(V); nc = cid_.max() + 1; bl = np.full((nc, 3), 1e9); bh = -bl
    for k in range(3): np.minimum.at(bl, cid_, V[:, k]); np.maximum.at(bh, cid_, V[:, k])
    sz = bh - bl; ce = (bl + bh) / 2; tyre = (bl[:, 1] < .06) & (np.abs(sz[:, 1] - sz[:, 2]) < .1 * sz[:, 1]) & (sz[:, 1] > .45) & (sz[:, 1] < 1.2) & (sz[:, 0] < .7)
    if C.get('wheels'): W4 = [tuple(w) for w in C['wheels']]
    else:
        W4 = []
        for i in np.where(tyre)[0]:
            c = (ce[i][0], ce[i][2], sz[i][1] / 2, sz[i][0])
            if not any(abs(c[0] - w[0]) < .3 and abs(c[1] - w[1]) < .3 for w in W4): W4.append(c)
    print(cid, 'size', (V.reshape(-1, 3).max(0) - V.reshape(-1, 3).min(0)).round(2), 'wheels', [tuple(np.round(w, 2)) for w in W4])
    keep = np.ones(len(V), bool); kc = np.ones(nc, bool)
    for x, z, r, w in W4:
        ins = (np.maximum(np.abs(bl[:, 1] - r), np.abs(bh[:, 1] - r)) < r * 1.12) & (np.maximum(np.abs(bl[:, 2] - z), np.abs(bh[:, 2] - z)) < r * 1.12) & (np.sign(ce[:, 0]) == np.sign(x)) & (np.minimum(np.abs(bl[:, 0]), np.abs(bh[:, 0])) > abs(x) - .45); kc &= ~ins
    for b in C.get('cut', []):   # boxes [x0,y0,z0,x1,y1,z1]: components fully inside are removed (badges, exhaust clutter)
        b = np.array(b, float); kc &= ~((bl >= b[:3]).all(1) & (bh <= b[3:]).all(1))
    keep &= kc[cid_]; cent = V.mean(1)
    for b in C.get('cuttri', []): b = np.array(b, float); keep &= ~((cent >= b[:3]).all(1) & (cent <= b[3:]).all(1))
    # material slots
    slots, key2 = [], {}
    def slot(c, paint=0, rough=.5, metal=0, ch=0, glass=0):
        k = (tuple(np.round(c, 3)), paint, rough, metal, ch, glass)
        if k not in key2: key2[k] = len(slots); slots.append(k)
        return key2[k]
    S = np.zeros(len(V), int); UV = np.tile(np.array(WHITE), (len(V), 3, 1))
    def sample(mi, u):
        t = mats[mi]['tex']
        if t is None: return np.tile(srgb(mats[mi]['f'][:3]), (len(u), 1))
        if t not in imgs: imgs[t] = np.asarray(img(t).convert('RGB').resize((512, 512))).astype(float) / 255
        a = imgs[t]; acc = 0
        for w in ([1/3, 1/3, 1/3], [.6, .2, .2], [.2, .6, .2], [.2, .2, .6]):
            q = (u * np.array(w)[None, :, None]).sum(1) % 1; acc = acc + a[np.minimum(511, (q[:, 1] * 512).astype(int)), np.minimum(511, (q[:, 0] * 512).astype(int))]
        return acc / 4
    for mi in np.unique(M):
        ix = np.where((M == mi) & keep)[0]
        if not len(ix): continue
        role, *a = C['mats'].get(int(mi), 'auto').split(':'); u = U[ix]; c = cent[ix]; col = sample(int(mi), u)
        def tile(name):
            x, y = tile_xy(name); q = u - np.floor(u.mean(1, keepdims=True)); q = np.clip(q, 0, 1); UV[ix] = np.stack([(x + 2 + q[..., 0] * (TS - 4)) / AW, (y + 2 + q[..., 1] * (TS - 4)) / AH], -1)
        if role == 'paint':
            S[ix] = slot((1, 1, 1), 1, .38, .12)
            if a: S[ix[c[:, 2] > float(a[0])]] = slot(lin((.93, .94, .94)), 0, .5)   # cargo box stays white
        elif role == 'glass':
            S[ix] = slot(lin((.06, .085, .1)), 0, .06, 0, 0, 1); H1 = V[..., 1].max(); far = (c[:, 1] < .56 * H1) & ((c[:, 2] < -.3 * L) | (c[:, 2] > .4 * L)); keep[ix[far]] = False
        elif role == 'flat': S[ix] = slot(lin(hexrgb(a[0])), 0, float(a[1]) if len(a) > 1 else .6, float(a[2]) if len(a) > 2 else 0, CH[a[3]] if len(a) > 3 else 0)
        elif role == 'tex': tile(a[0]); S[ix] = slot((1, 1, 1), 0, .75)
        elif role == 'texpaint':  # painted where the atlas is bright, bare elsewhere
            tile(a[0]); br = (col.max(1) > .5) & (col.max(1) - col.min(1) < .2); S[ix[br]] = slot((1, 1, 1), 1, .38, .12); red = (col[:, 0] > .25) & (col[:, 0] > col[:, 1] * 2); S[ix[~br]] = slot((1, 1, 1), 0, .6); S[ix[red]] = slot((1, 1, 1), 0, .2, 0, CH['tail'])
        elif role == 'lights':
            if a and a[0]: tile(a[0]); base = np.ones((len(ix), 3))
            else: base = lin(np.round(col * 12) / 12)
            red = (col[:, 0] > col[:, 1] * 1.9) & (col[:, 0] > .12); org = (col[:, 0] > col[:, 1] * 1.25) & (col[:, 1] > col[:, 2] * 1.6) & ~red & (col[:, 0] > .3)
            for t in range(len(ix)):
                z, x = c[t][2], c[t][0]; ch = 'none'
                if z < 0: ch = ('left' if x < 0 else 'right') if org[t] or red[t] else 'head' if col[t].max() > .28 else 'none'
                else: ch = 'brake' if red[t] and abs(x) < W * .2 else 'tail' if red[t] else ('left' if x < 0 else 'right') if org[t] else 'reverse' if col[t].max() > .3 else 'none'
                S[ix[t]] = slot(tuple(np.round(base[t], 2)), 0, .15, 0, CH[ch])
        else:   # auto: one flat colour per triangle; bright neutral ones can become paint
            q = np.round(col * 6) / 6; sat = col.max(1) - col.min(1)
            for t in range(len(ix)):
                if a and a[0] == 'paint' and (np.abs(col[t] - hexrgb(a[1])).max() < .16): S[ix[t]] = slot((1, 1, 1), 1, .38, .12)
                elif a and a[0] == 'paint' and len(a) > 2 and np.abs(col[t] - hexrgb(a[2])).max() < .28 and col[t][2] >= col[t][0]: S[ix[t]] = slot(lin((.06, .085, .1)), 0, .06, 0, 0, 1)
                elif sat[t] < .12: S[ix[t]] = slot(tuple(lin(np.full(3, round(q[t].mean() * 6) / 6))), 0, .6)
                else: S[ix[t]] = slot(tuple(lin(q[t])), 0, .6)
    for f in C.get('extra', []): V, N, UV, S, keep = f(V, N, UV, S, keep, slot, lin, CH)
    V, N, UV, S = V[keep], N[keep], UV[keep], S[keep]
    # weld exact duplicates into an indexed mesh
    fl = np.concatenate([np.round(V.reshape(-1, 3) * 4000), np.round(N.reshape(-1, 3) * 60), np.round(UV.reshape(-1, 2) * 4096), np.repeat(S, 3)[:, None]], 1).astype(np.int64); _, first, inv = np.unique(fl, axis=0, return_index=True, return_inverse=True); inv = inv.reshape(-1, 3)
    ok = (inv[:, 0] != inv[:, 1]) & (inv[:, 1] != inv[:, 2]) & (inv[:, 0] != inv[:, 2]); inv, S = inv[ok], S[ok]
    np.savez(D + f'work/{cid}.npz', V=V.reshape(-1, 3)[first], N=N.reshape(-1, 3)[first], UV=UV.reshape(-1, 2)[first], I=inv, S=S, slots=np.array([[*k[0], *k[1:]] for k in slots]), lods=np.array(C.get('lods', [14000, 2600, 420])), wheels=np.array(W4))
    print('  tris', len(inv), 'verts', len(first), 'slots', len(slots))
if __name__ == '__main__':
    ids = sys.argv[1:] or list(CARS)
    if not os.path.exists(D + 'work/atlas.png') or 'atlas' in ids: atlas()
    for i in ids:
        if i != 'atlas': run(i)
