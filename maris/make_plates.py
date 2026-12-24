"""Fuses the coloured parts into solid print objects, lays them out on plates (180 x 180 mm is enough) and writes one 3MF per plate, one STL per object and the assembled coloured model.
Every plate needs at most four colours. The colour of each triangle is stored three ways: standard 3MF colour groups, Bambu Studio / OrcaSlicer painting, PrusaSlicer painting."""
import os, sys, zipfile, io, contextlib, numpy as np, trimesh, manifold3d as mf
from trimesh.transformations import rotation_matrix as Rm
from check import load
import pose
RGB = {'skin': 'F0C8A8', 'umber': '4A2E20', 'rose': 'C4736B', 'white': 'F2F0EA', 'blue': '2F7FC1', 'blonde': 'E3BE6E', 'navy': '27426B', 'silver': 'B4B8BD', 'coral': 'D9483B', 'wood': '8A5A36'}
X, Y, Z = [1, 0, 0], [0, 1, 0], [0, 0, 1]; r = lambda a, ax: Rm(np.radians(a), ax); MIR = np.diag([-1, 1, 1, 1.])
def pick(n, *b): return [q for q in load(n) if not b or q[0] in b]
def mirror(ps):
    o = []
    for n, m, c in ps: w = m.copy(); w.apply_transform(MIR); w.invert() if w.volume < 0 else 0; o.append((n, w, c))
    return o
def fuse(name, parts):
    ids, sol = {}, []
    for n, m, c in parts: x = mf.Manifold(mf.Mesh(m.vertices.astype(np.float32), m.faces.astype(np.uint32))).as_original(); ids[x.original_id()] = c; sol.append(x)
    s = mf.Manifold.batch_boolean(sol, mf.OpType.Add); P = sorted(s.decompose(), key=lambda q: -q.volume()); big = [q for q in P if q.volume() > .05]
    if len(big) > 1: print('  !', name, 'has', len(big), 'separate pieces:', [round(q.volume(), 2) for q in big])
    s = big[0].simplify(.02 if name == 'stand' else .012); g = s.to_mesh(); f = g.tri_verts.astype(int); col = np.empty(len(f), object)
    for a, b, i in zip(g.run_index[:-1], g.run_index[1:], g.run_original_id): col[a // 3:b // 3] = ids[i]
    v = np.asarray(g.vert_properties)[:, :3].astype(float); assert trimesh.Trimesh(v, f, process=False).is_watertight, name; return v, f, col
arm, fore, th, boot = pick('05_upper_arm'), pick('06_forearm'), pick('08_thigh'), pick('09_boot'); sword = pick('10_sword', 'blade', 'guard', 'leather', 'wire'); lie = r(-90, X)
OBJ = {'head': (pick('01_head'), None), 'eye_left': (pick('02_eyes', 'white_', 'iris', 'ringd', 'pupil', 'glint_L'), r(-90, X)), 'eye_right': (mirror(pick('02_eyes', 'white_', 'iris', 'ringd', 'pupil', 'glint_R')), r(-90, X)), 'hair_left': (pick('03_hair', 'hair_L'), r(-90, Y) @ r(4.66, Z)), 'hair_right': (pick('03_hair', 'hair_R'), r(90, Y) @ r(4.66, Z)), 'torso': (pick('04_torso'), None), 'cape': (pick('11_cape'), None),
    'upper_arm_left': (arm, None), 'upper_arm_right': (mirror(arm), None), 'forearm_left': (fore, None), 'forearm_right': (mirror(fore), None), 'hand_left_open': (pick('07_hands', 'open'), r(180, X)), 'hand_right_open': (mirror(pick('07_hands', 'open')), r(180, X)), 'hand_right_sword': (mirror(pick('07_hands', 'grip')), r(180, X)),
    'thigh_left': (th, None), 'thigh_right': (mirror(th), None), 'boot_left': (boot, None), 'boot_right': (mirror(boot), None), 'sword': (sword, r(90, X)), 'pommel': (pick('10_sword', 'pommel'), None), 'stand': (pick('13_stand'), None),
    'peg_medium': (pick('12_pegs', 'peg_m'), lie), 'peg_large': (pick('12_pegs', 'peg_l'), lie), 'peg_neck': (pick('12_pegs', 'peg_neck'), lie), 'peg_small': (pick('12_pegs', 'peg_s'), lie), 'pin': (pick('12_pegs', 'pin'), None)}
PLATES = [  # name, [(object, x, y, turn in degrees)] in millimetres; at least 12 mm apart, so that supports have room
    ('1_head_hands', [('head', 50, 110, 0), ('hand_right_sword', 105, 130, 0), ('hand_left_open', 132, 130, 0), ('hand_right_open', 159, 130, 0), ('peg_neck', 100, 80, 90), ('peg_small', 128, 80, 90), ('peg_small', 154, 80, 90)]),
    ('2_hair', [('hair_left', 45, 90, 90), ('hair_right', 135, 90, 90)]),
    ('3_torso', [('torso', 60, 95, 0)] + [('peg_medium', 112 + 26 * (i % 2), 70 + 22 * (i // 2), 90) for i in range(6)]),
    ('4_arms_cape', [('cape', 45, 90, 0), ('upper_arm_left', 110, 120, 0), ('upper_arm_right', 150, 120, 0), ('forearm_left', 110, 70, 0), ('forearm_right', 150, 70, 0)]),
    ('5_legs_eyes', [('thigh_left', 45, 115, 0), ('thigh_right', 80, 115, 0), ('eye_left', 115, 115, 0), ('eye_right', 145, 115, 0), ('peg_large', 60, 70, 0), ('peg_large', 95, 70, 0)]),
    ('6_boots_sword', [('boot_left', 45, 130, 0), ('boot_right', 85, 130, 0), ('sword', 85, 65, 90), ('pommel', 125, 130, 0), ('pin', 150, 130, 0), ('pin', 150, 110, 0)]),
    ('7_stand', [('stand', 90, 90, 0)])]
paint = lambda k: '4' if k == 1 else '8' if k == 2 else f'{k - 3:X}C'
S = {}
def placed(o, x, y, a):
    v, f, c = S[o]; T = OBJ[o][1]; v = trimesh.transform_points(v, T) if T is not None else v; q = np.radians(a); v = v @ np.array([[np.cos(q), -np.sin(q), 0], [np.sin(q), np.cos(q), 0], [0, 0, 1]]).T; lo, hi = v.min(0), v.max(0); return v - [(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2]], f, c
def write(name, items):
    cols = sorted({c for o, *_ in items for c in S[o][2]}, key=list(RGB).index); idx = {c: i for i, c in enumerate(cols)}; objs, build, seen, box = '', '', {}, []
    for o, x, y, a in items:
        v, f, c = placed(o, x, y, a); box.append((o, v[:, :2].min(0) + [x, y], v[:, :2].max(0) + [x, y]))
        if (o, a) not in seen:
            seen[(o, a)] = i = len(seen) + 2; vs = '\n'.join('<vertex x="%.4f" y="%.4f" z="%.4f"/>' % tuple(p) for p in v); fs = '\n'.join(f'<triangle v1="{p}" v2="{q}" v3="{r}" pid="1" p1="{idx[k]}" paint_color="{paint(idx[k] + 1)}" slic3rpe:mmu_segmentation="{paint(idx[k] + 1)}"/>' for (p, q, r), k in zip(f, c))
            objs += f'<object id="{i}" type="model" name="{o}" pid="1" pindex="0"><mesh><vertices>\n{vs}\n</vertices><triangles>\n{fs}\n</triangles></mesh></object>\n'
        build += f'<item objectid="{seen[(o, a)]}" transform="1 0 0 0 1 0 0 0 1 {x} {y} 0"/>'
    group = ''.join(f'<m:color color="#{RGB[c]}FF"/>' for c in cols)
    model = f'''<?xml version="1.0" encoding="UTF-8"?>
<model unit="millimeter" xml:lang="en-US" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" xmlns:m="http://schemas.microsoft.com/3dmanufacturing/material/2015/02" xmlns:slic3rpe="http://schemas.slic3r.org/3mf/2017/06">
<metadata name="Title">Maris Tidebreak - {name}</metadata>
<metadata name="slic3rpe:Version3mf">1</metadata>
<metadata name="slic3rpe:MmPaintingVersion">1</metadata>
<resources><m:colorgroup id="1">{group}</m:colorgroup>
{objs}</resources>
<build>{build}</build>
</model>'''
    with zipfile.ZipFile(f'release/print/plate_{name}.3mf', 'w', zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        z.writestr('[Content_Types].xml', '<?xml version="1.0" encoding="UTF-8"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>')
        z.writestr('_rels/.rels', '<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')
        z.writestr('3D/3dmodel.model', model)
    lo, hi = np.min([b[1] for b in box], 0), np.max([b[2] for b in box], 0); hit = [(p[0], q[0]) for i, p in enumerate(box) for q in box[i + 1:] if (np.minimum(p[2], q[2]) - np.maximum(p[1], q[1])).min() > -2]
    print(f'plate_{name}: colours {", ".join(cols)}; from {lo.round(0)} to {hi.round(0)}', 'TOO CLOSE ' + str(hit) if hit else ''); assert len(cols) <= 4 and lo.min() > 3 and hi.max() < 177
if __name__ == '__main__':
    for k, (p, _) in OBJ.items(): S[k] = fuse(k, p)
    for i in PLATES: write(*i)
    for o in S: v, f, _ = placed(o, 0, 0, 0); trimesh.Trimesh(v, f, process=False).export(f'release/print/stl/{o}.stl')
    with contextlib.redirect_stdout(io.StringIO()): z0 = pose.build()
    sc = trimesh.Scene(); k = 0
    for n, bs, M in pose.obj:
        for name, m, c in bs:
            w = pose.world(m, M); g = pose.man(w).simplify(.015).to_mesh(); w = trimesh.Trimesh(g.vert_properties[:, :3], g.tri_verts, process=False); w.apply_translation([0, 0, -z0]); w.apply_transform(Rm(-np.pi / 2, X)); w.apply_scale(.001); rgb = [int(RGB[c][j:j + 2], 16) / 255 for j in (0, 2, 4)]; lin = [x / 12.92 if x < .04045 else ((x + .055) / 1.055) ** 2.4 for x in rgb]; metal = c == 'silver'
            w.visual = trimesh.visual.TextureVisuals(material=trimesh.visual.material.PBRMaterial(name=c, baseColorFactor=[int(round(x * 255)) for x in lin] + [255], metallicFactor=.6 if metal else 0., roughnessFactor=.35 if metal else .55)); k += 1; sc.add_geometry(w, node_name=f'{n}_{name}_{k}', geom_name=f'{n}_{name}_{k}')
    sc.export('release/maris_assembled.glb'); print('assembled model:', k, 'coloured bodies,', sum(len(g.faces) for g in sc.geometry.values()), 'triangles')
