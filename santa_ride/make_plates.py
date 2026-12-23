"""Fuses the coloured parts into solid print objects, lays them out on plates and writes one 3MF per plate, one STL per object
and the assembled coloured model. No shape is changed here: all geometry comes from the Sculta files. Run ./build.sh.

Every plate needs at most four colours. Each triangle keeps the colour of the part it came from, stored three ways:
standard 3MF colour groups, Bambu Studio / OrcaSlicer painting, PrusaSlicer painting.
"""
import os, zipfile, numpy as np, trimesh, manifold3d as mf
from trimesh.transformations import rotation_matrix as Rm, translation_matrix as Tm
O = 'out/'; RGB = {'red': 'C1121F', 'white': 'F5F5F0', 'green': '0F6B35', 'brown': '7A4A24', 'gold': 'E0A21E', 'black': '1A1A1A', 'skin': 'E0A478', 'ice': '8FC3EA'}
RT, ZTOP, ZRIDE, TURN, DC, Z = 75, 14.4, 15.0, np.radians(40), 112.3, [0, 0, 1]

def load(n):
    s = trimesh.load(O + n + '.glb'); out = []
    for node in s.graph.nodes_geometry:
        M, g = s.graph[node]; m = s.geometry[g]
        v = trimesh.transform_points(m.vertices, M) * 1000; v = np.c_[v[:, 0], -v[:, 2], v[:, 1]]      # metres Y up -> mm Z up
        w = trimesh.Trimesh(v, m.faces, process=True); w.merge_vertices(digits_vertex=5)
        out.append((node, w, m.visual.material.name))
    return out
P = {n[:2]: load(n[:-4]) for n in sorted(os.listdir(O)) if n.endswith('.glb') and n[:2].isdigit()}
def pick(k, pre): return [p for p in P[k] if p[0].startswith(pre)]

def fuse(parts):
    """one solid; returns vertices, faces and the colour name of each face"""
    ids, solid = {}, None
    for n, m, c in parts:
        x = mf.Manifold(mf.Mesh(m.vertices.astype(np.float32), m.faces.astype(np.uint32)))
        assert x.status() == mf.Error.NoError, n
        x = x.as_original(); ids[x.original_id()] = c; solid = x if solid is None else solid + x
    big = [q for q in solid.decompose() if q.volume() > 0.05]                                     # drops specks smaller than a grain
    if len(big) != 1: print('  !', parts[0][0], 'has', len(big), 'separate pieces:', [round(q.volume(), 1) for q in big])
    if len(big) == 1: solid = big[0]
    g = solid.to_mesh(); f = g.tri_verts.astype(int); col = np.empty(len(f), object)
    for a, b, i in zip(g.run_index[:-1], g.run_index[1:], g.run_original_id): col[a // 3:b // 3] = ids[i]
    v = np.asarray(g.vert_properties)[:, :3].astype(float); t = trimesh.Trimesh(v, f, process=False); assert t.is_watertight, parts[0][0]
    return v, f, col

flip = Rm(np.pi, [1, 0, 0])
OBJ = {  # object: (parts, turn before printing)
    'base': (P['01'], None), 'deck_outer': (P['02'], None), 'deck_middle': (P['03'], None), 'ring_gear': (P['04'], None), 'crank_gear': (P['05'], None),
    'crank': (P['06'], None), 'harness': (P['21'], None), 'house': (P['10'], None), 'roof': (P['11'], None), 'chimney': (P['20'], flip),
    'sleigh': (P['07'], None), 'santa': (P['08'], None), 'sack': (P['09'], None), 'reindeer_pair': (P['12'], None), 'rudolph': (P['13'], None),
    'tree_large': (P['14'], None), 'tree_small': (P['15'], None), 'trunk': (P['16'], None), 'candy_cane': (P['17'], None), 'snowman': (P['18'], None),
    'gift_a': (pick('19', 'gift_a'), None), 'gift_b': (pick('19', 'gift_b'), None), 'gift_c': (pick('19', 'gift_c'), None)}
S = {k: fuse(p) for k, (p, _) in OBJ.items()} if __name__ == '__main__' else {}

PLATES = [  # name, [(object, x, y, turn in degrees)] in millimetres on a 256 x 256 bed
    ('1_base', [('base', 128, 128, 0)]),
    ('2_outer_deck', [('deck_outer', 128, 160, 0)]),
    ('3_middle_deck', [('deck_middle', 110, 140, 0)] + [('trunk', 200, 80 + 14 * i, 0) for i in range(4)]),
    ('4_gears', [('ring_gear', 128, 128, 0), ('crank_gear', 128, 128, 0), ('harness', 189, 189, 0)]),
    ('5_house', [('house', 80, 150, 0), ('roof', 160, 150, 0), ('crank', 80, 90, 0), ('chimney', 120, 90, 0)]),
    ('6_trees_gifts', [('tree_large', 80, 150, 0)] + [('tree_small', 112 + 28 * i, 150, 0) for i in range(3)] + [('candy_cane', 76 + 16 * i, 105, 0) for i in range(2)] +
        [(g, 112 + 16 * i, 122 - 16 * j, 0) for i, g in enumerate(['gift_a', 'gift_b', 'gift_c']) for j in range(2)]),
    ('7_sleigh_sack', [('sleigh', 100, 140, 0), ('sack', 160, 140, 0)]),
    ('8_santa_snowman', [('santa', 100, 140, 0), ('snowman', 150, 140, 0)]),
    ('9_reindeer', [('reindeer_pair', 70, 150, 0), ('reindeer_pair', 128, 150, 0), ('rudolph', 184, 150, 0)])]
paint = lambda k: '4' if k == 1 else '8' if k == 2 else f'{k - 3:X}C'

def placed(o, x, y, a):
    v, f, c = S[o]; T = OBJ[o][1]
    if T is not None: v = trimesh.transform_points(v, T)
    r = np.radians(a); v = v @ np.array([[np.cos(r), -np.sin(r), 0], [np.sin(r), np.cos(r), 0], [0, 0, 1]]).T
    lo, hi = v.min(0), v.max(0)
    return v - [(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2]], f, c

def write(name, items):
    cols = sorted({c for o, *_ in items for c in S[o][2]}, key=list(RGB).index); idx = {c: i for i, c in enumerate(cols)}
    objs, build, seen = '', '', {}
    for o, x, y, a in items:
        if (o, a) not in seen:
            seen[(o, a)] = i = len(seen) + 2; v, f, c = placed(o, x, y, a)
            vs = '\n'.join('<vertex x="%.4f" y="%.4f" z="%.4f"/>' % tuple(p) for p in v)
            fs = '\n'.join(f'<triangle v1="{p}" v2="{q}" v3="{r}" pid="1" p1="{idx[k]}" paint_color="{paint(idx[k] + 1)}" slic3rpe:mmu_segmentation="{paint(idx[k] + 1)}"/>' for (p, q, r), k in zip(f, c))
            objs += f'<object id="{i}" type="model" name="{o}" pid="1" pindex="0"><mesh><vertices>\n{vs}\n</vertices><triangles>\n{fs}\n</triangles></mesh></object>\n'
        build += f'<item objectid="{seen[(o, a)]}" transform="1 0 0 0 1 0 0 0 1 {x} {y} 0"/>'
    group = ''.join(f'<m:color color="#{RGB[c]}FF"/>' for c in cols)
    model = f'''<?xml version="1.0" encoding="UTF-8"?>
<model unit="millimeter" xml:lang="en-US" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" xmlns:m="http://schemas.microsoft.com/3dmanufacturing/material/2015/02" xmlns:slic3rpe="http://schemas.slic3r.org/3mf/2017/06">
<metadata name="Title">Santa Ride - {name}</metadata>
<metadata name="slic3rpe:Version3mf">1</metadata>
<metadata name="slic3rpe:MmPaintingVersion">1</metadata>
<resources><m:colorgroup id="1">{group}</m:colorgroup>
{objs}</resources>
<build>{build}</build>
</model>'''
    with zipfile.ZipFile(f'release/print/plate_{name}.3mf', 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        z.writestr('[Content_Types].xml', '<?xml version="1.0" encoding="UTF-8"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>')
        z.writestr('_rels/.rels', '<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')
        z.writestr('3D/3dmodel.model', model)
    b = [(o, placed(o, x, y, a)[0][:, :2] + [x, y]) for o, x, y, a in items]; al = np.vstack([p for _, p in b])
    hit = [(p[0], q[0]) for i, p in enumerate(b) for q in b[i + 1:] if name != '4_gears' and (np.minimum(p[1].max(0), q[1].max(0)) - np.maximum(p[1].min(0), q[1].min(0))).min() > -2]
    print(f'plate_{name}: colours {", ".join(cols)}; area {al.min(0).round(1)} to {al.max(0).round(1)}', 'TOO CLOSE ' + str(hit) if hit else '')
    assert len(cols) <= 4
os.makedirs('release/print/stl', exist_ok=True)
if __name__ == '__main__':
    for i in PLATES: write(*i)
    for o in S:
        v, f, _ = placed(o, 0, 0, 0); trimesh.Trimesh(v, f, process=False).export(f'release/print/stl/{o}.stl')

# assembled model, coloured, for looking at
def ride(a): return Rm(np.radians(90 + a), Z) @ Tm([0, -RT, ZRIDE])
def scene(x, y, z, r=0): return Rm(TURN, Z) @ Tm([x, y, z]) @ Rm(r, Z)
I = np.eye(4); lay = [(P[k], I, 'fixed') for k in ('01', '02', '03')] + [(P[k], scene(0, 4, ZTOP), 'fixed') for k in ('10', '11', '20')]
for i, (x, y) in enumerate([(-8, 47), (46, 9), (-47, 6), (33, 38)]): lay += [(P['14' if i == 0 else '15'], scene(x, y, 19.6, i), 'fixed'), (P['16'], scene(x, y, 12.4), 'fixed')]
lay += [(P['17'], scene(x, -33, 12.4, r) @ Rm(np.pi / 2, [1, 0, 0]), 'fixed') for x, r in [(-11, np.pi), (11, 0)]] + [(P['18'], scene(-29, -34, 13.6, np.radians(-12)), 'fixed')]
for g, ox, at in [('gift_a', 0, [(28, -29, 15), (-31, 39, 25)]), ('gift_b', 16, [(39, -24, -20), (-42, 30, -10)]), ('gift_c', 30, [(33, -40, 40), (-19, -47, 30)])]:
    lay += [(pick('19', g), scene(x, y, 13.6, np.radians(a)) @ Tm([-ox, 0, 0]), 'fixed') for x, y, a in at]
lay += [(P['04'], I, 'ring'), (P['21'], Tm([0, 0, ZRIDE]), 'ring')] + [(P[k], ride(a), 'ring') for k, a in [('07', 0), ('08', 0), ('09', 0), ('12', 34.5), ('12', 58.5), ('13', 82)]]
lay += [(P[k], Tm([DC, 0, 0]) @ Rm(np.pi / 28, Z), 'crank') for k in ('05', '06')]
def assembled():
    return [(n, m.copy().apply_transform(M), c, grp) for parts, M, grp in lay for n, m, c in parts]
if __name__ == '__main__':
    sc = trimesh.Scene()
    for i, (n, m, c, grp) in enumerate(assembled()):
        rgb = [int(RGB[c][k:k + 2], 16) / 255 for k in (0, 2, 4)]; lin = [x / 12.92 if x < .04045 else ((x + .055) / 1.055) ** 2.4 for x in rgb]
        m.visual = trimesh.visual.TextureVisuals(material=trimesh.visual.material.PBRMaterial(name=c, baseColorFactor=[int(round(x * 255)) for x in lin] + [255], metallicFactor=0.0, roughnessFactor=0.55))
        m.apply_transform(Rm(-np.pi / 2, [1, 0, 0])); m.apply_scale(0.001); sc.add_geometry(m, node_name=f'{n}_{i}', geom_name=f'{n}_{i}')
    sc.export('release/santa_ride_assembled.glb'); print('assembled model:', len(sc.geometry), 'parts')
