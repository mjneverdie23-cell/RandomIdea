"""Melts all coloured parts into ONE closed solid and writes it for printing: 3MF with up to 8 colours, 3MF with 4 colours, plain STL, and a coloured GLB for looking at.
The colour of each triangle is stored three ways: standard 3MF colour groups, Bambu Studio / OrcaSlicer painting, PrusaSlicer painting."""
import os, sys, zipfile, numpy as np, trimesh, manifold3d as mf
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
import pose
RGB = {'skin': 'F0C8A8', 'umber': '4A2E20', 'rose': 'C4736B', 'white': 'F2F0EA', 'blue': '2F7FC1', 'blonde': 'E3BE6E', 'navy': '27426B', 'silver': 'B4B8BD', 'coral': 'D9483B', 'wood': '8A5A36'}
EIGHT = {'wood': 'umber', 'rose': 'coral'}                                                     # two AMS units: planks brown, lips coral
def four(name, c):                                                                             # one AMS unit: skin, blonde (also gold), navy, brown
    if name.startswith('white_') or c in ('skin', 'rose'): return 'skin'
    return {'white': 'umber' if name in ('breeches', 'shirt') else 'blonde', 'silver': 'blonde', 'coral': 'blonde', 'blue': 'navy', 'wood': 'umber'}.get(c, c)
def fuse(parts, tol=.015):
    ids, sol = [], {}
    for i, (n, m, c) in enumerate(parts): x = mf.Manifold(mf.Mesh(m.vertices.astype(np.float32), m.faces.astype(np.uint32))).as_original(); sol[x.original_id()] = i; ids.append(x)
    s = mf.Manifold.batch_boolean(ids, mf.OpType.Add).simplify(tol); g = s.to_mesh(); f = g.tri_verts.astype(int); v = np.asarray(g.vert_properties)[:, :3].astype(float); who = np.empty(len(f), int)
    for a, b, i in zip(g.run_index[:-1], g.run_index[1:], g.run_original_id): who[a // 3:b // 3] = sol[i]
    k, lab = connected_components(coo_matrix((np.ones(3 * len(f)), (f.ravel(), np.roll(f, 1, 1).ravel())), shape=(len(v),) * 2)); lab = lab[f[:, 0]]; t = v[f]; vol = np.bincount(lab, np.einsum('ij,ij->i', t[:, 0], np.cross(t[:, 1], t[:, 2])) / 6, k); main = vol.argmax()
    print('one solid of %.1f cm3;' % (vol[main] / 1000), 'closed hollows inside, filled:', int((vol < 0).sum()), '(%.0f mm3);' % -vol[vol < 0].sum(), 'loose pieces:', [(round(vol[i], 2), parts[np.bincount(who[lab == i]).argmax()][0], t[lab == i].mean((0, 1)).round(1).tolist()) for i in np.argsort(-vol) if vol[i] > 0 and i != main][:12])
    keep = lab == main; f, who = f[keep], who[keep]; u, inv = np.unique(f, return_inverse=True); return v[u], inv.reshape(-1, 3), who
def flat(v, f):                                                                                # stand cut level underneath
    v = v.copy(); v[:, 2] -= v[:, 2].min(); v[:, :2] -= [-1.5, -1.5]; return v
paint = lambda k: '4' if k == 1 else '8' if k == 2 else f'{k - 3:X}C'
def write(path, title, v, f, col, at=(128, 128)):
    cols = sorted(set(col), key=list(RGB).index); idx = np.array([cols.index(c) for c in col]); P = [paint(i + 1) for i in range(len(cols))]
    vs = '\n'.join('<vertex x="%.3f" y="%.3f" z="%.3f"/>' % tuple(p) for p in v); fs = '\n'.join(f'<triangle v1="{a}" v2="{b}" v3="{c}" pid="1" p1="{k}" paint_color="{P[k]}" slic3rpe:mmu_segmentation="{P[k]}"/>' for (a, b, c), k in zip(f.tolist(), idx.tolist()))
    model = f'''<?xml version="1.0" encoding="UTF-8"?>
<model unit="millimeter" xml:lang="en-US" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" xmlns:m="http://schemas.microsoft.com/3dmanufacturing/material/2015/02" xmlns:slic3rpe="http://schemas.slic3r.org/3mf/2017/06">
<metadata name="Title">{title}</metadata>
<metadata name="slic3rpe:Version3mf">1</metadata>
<metadata name="slic3rpe:MmPaintingVersion">1</metadata>
<resources><m:colorgroup id="1">{''.join(f'<m:color color="#{RGB[c]}FF"/>' for c in cols)}</m:colorgroup>
<object id="2" type="model" name="Maris" pid="1" pindex="0"><mesh><vertices>
{vs}
</vertices><triangles>
{fs}
</triangles></mesh></object></resources>
<build><item objectid="2" transform="1 0 0 0 1 0 0 0 1 {at[0]} {at[1]} 0"/></build>
</model>'''
    with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        z.writestr('[Content_Types].xml', '<?xml version="1.0" encoding="UTF-8"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>')
        z.writestr('_rels/.rels', '<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>'); z.writestr('3D/3dmodel.model', model)
    z = v[f][:, :, 2]; L = np.arange(.1, v[:, 2].max(), .2); n = sum(((np.histogram(z.min(1)[idx == k], np.r_[-9, L, 999])[0].cumsum() - np.histogram(z.max(1)[idx == k], np.r_[-9, L, 999])[0].cumsum())[:len(L)] > 0).astype(int) for k in range(len(cols))); print(f'{path}: {len(cols)} colours {", ".join(cols)}; about {int((n - 1).clip(0).sum())} colour changes at 0.2 mm layers, {os.path.getsize(path) / 1e6:.0f} MB')
def split(v, f, col): return [(c, trimesh.Trimesh(v, f[col == c], process=False), c) for c in sorted(set(col), key=list(RGB).index)]
if __name__ == '__main__':
    parts = pose.build(); v, f, who = fuse(parts); m = trimesh.Trimesh(v, f, process=False); v = flat(v, f); m = trimesh.Trimesh(v, f, process=False); names = np.array([p[0] for p in parts]); c0 = np.array([p[2] for p in parts])
    com = m.center_mass; print('triangles', len(f), '| closed', m.is_watertight and m.is_winding_consistent, '| bodies', m.body_count, '| size', m.extents.round(1), '| centre of mass %.1f mm off the middle, %.0f mm high, falls beyond %.0f degrees' % (np.hypot(*com[:2]), com[2], np.degrees(np.arctan2(36 - np.hypot(*com[:2]), com[2])))); assert m.is_watertight and m.body_count == 1
    c8 = np.array([EIGHT.get(c, c) for c in c0])[who]; c4 = np.array([four(n, c) for n, c in zip(names, c0)])[who]; os.makedirs('release/print', exist_ok=True)
    m.export('release/print/maris_one_piece.stl'); write('release/print/maris_one_piece_8_colours.3mf', 'Maris Tidebreak', v, f, c8); write('release/print/maris_one_piece_4_colours.3mf', 'Maris Tidebreak', v, f, c4)
    pose.glb(split(v, f, c8), 'release/maris.glb', RGB); pose.glb(split(v, f, c8), 'out/print8.glb'); pose.glb(split(v, f, c4), 'out/print4.glb'); pose.glb(split(v, f, c0[who]), 'out/print10.glb')
