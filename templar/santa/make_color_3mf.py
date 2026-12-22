"""Colours the one-piece print solid for multi-colour printers (Bambu Lab AMS and others).

The solid's shape is not changed. Every triangle gets the colour of the part it came from, found by looking
straight down on it: the first surface of the coloured model hit from just outside is the part it belongs to.
Colours are stored three ways: standard 3MF colour groups, Bambu Studio / OrcaSlicer painting, PrusaSlicer painting.
Run ./build.sh first.  Usage: python3 make_color_3mf.py
"""
import zipfile, numpy as np, trimesh

PART = {  # part name in santa_templar.glb -> colour in the 8-colour version
    'coat': 'red', 'sleeve_right': 'red', 'sleeve_left': 'red', 'trousers': 'red', 'cape': 'red', 'hat': 'red', 'gift_small': 'red',
    'cross_breast': 'white', 'cross_back': 'white', 'hat_brim': 'white', 'hat_pompom': 'white', 'snow': 'white', 'gift_small_ribbon': 'white',
    'boots': 'black', 'soles': 'black', 'belt': 'black', 'hand_right': 'black', 'hand_left': 'black', 'helm_inside': 'black',
    'buckle': 'gold', 'buckle_pin': 'gold', 'rope': 'gold', 'helm_cross_bar': 'gold', 'helm_cross_arms': 'gold', 'gift_big_ribbon': 'gold',
    'sack': 'brown', 'base': 'dark grey', 'gift_big': 'green'}
RGB8 = {'red': 'C1121F', 'white': 'F5F5F0', 'black': '1A1A1A', 'gold': 'D9A02B', 'silver': 'A9ADB3', 'brown': '7A4A24', 'dark grey': '55565A', 'green': '1F6B35'}
RGB4 = {'red': 'C1121F', 'white': 'F5F5F0', 'black': '1A1A1A', 'gold': 'C08A3A'}
TO4 = {'silver': 'black', 'dark grey': 'black', 'brown': 'gold', 'green': 'white'}

def colour_of(name):
    if name in PART: return PART[name]
    if name.startswith('fur_'): return 'white'
    if name.startswith('helm_') or name == 'coif': return 'silver'
    raise SystemExit(f'no colour set for part {name}')

solid = trimesh.load('out/santa_templar.stl'); solid.merge_vertices()
scene = trimesh.load('out/santa_templar.glb')
tris, label, names = [], [], []
for node in scene.graph.nodes_geometry:
    T, g = scene.graph[node]; m = scene.geometry[g]
    v = trimesh.transform_points(m.vertices, T) * 100               # metres, Y up -> print millimetres, Z up
    v = np.c_[v[:, 0], -v[:, 2], v[:, 1]]
    tris.append(v[m.faces]); label += [len(names)] * len(m.faces); names.append(node)
tris = np.concatenate(tris); label = np.array(label)
src = trimesh.Trimesh(tris.reshape(-1, 3), np.arange(len(tris) * 3).reshape(-1, 3), process=False)
c, n = solid.triangles_center, solid.face_normals
EPS = 0.004
hit = src.ray.intersects_first(c + n * EPS, -n)
p = src.triangles[np.maximum(hit, 0)]
gap = np.abs(np.einsum('ij,ij->i', p[:, 0] - c, src.face_normals[np.maximum(hit, 0)]))
bad = (hit < 0) | (gap > 0.02)
part = label[np.maximum(hit, 0)]
good = np.where(~bad)[0]
if bad.any():                                                       # slivers: take the colour of the nearest matched triangle
    from scipy.spatial import cKDTree
    part[bad] = part[good[cKDTree(c[good]).query(c[bad])[1]]]
print(f'{len(c)} triangles, {bad.sum()} matched by neighbour ({solid.area_faces[bad].sum() / solid.area * 100:.3f}% of the surface)')
face_colour = np.array([colour_of(x) for x in names])[part]

def paint(k):                                                       # slicer painting code for filament k, whole triangle
    return '4' if k == 1 else '8' if k == 2 else f'{k - 3:X}C'

def write(path, palette, colours):
    order = list(palette); idx = np.array([order.index(x) for x in colours])
    group = ''.join(f'<m:color color="#{palette[x]}FF"/>' for x in order)
    verts = '\n'.join('<vertex x="%.5f" y="%.5f" z="%.5f"/>' % tuple(v) for v in solid.vertices)
    code = [paint(i + 1) for i in range(len(order))]
    faces = '\n'.join(f'<triangle v1="{a}" v2="{b}" v3="{d}" pid="1" p1="{i}" paint_color="{code[i]}" slic3rpe:mmu_segmentation="{code[i]}"/>' for (a, b, d), i in zip(solid.faces, idx))
    model = f'''<?xml version="1.0" encoding="UTF-8"?>
<model unit="millimeter" xml:lang="en-US" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" xmlns:m="http://schemas.microsoft.com/3dmanufacturing/material/2015/02" xmlns:slic3rpe="http://schemas.slic3r.org/3mf/2017/06">
<metadata name="Title">Santa Templar</metadata>
<metadata name="LicenseTerms">CC BY-NC 4.0, non-commercial use only</metadata>
<metadata name="slic3rpe:Version3mf">1</metadata>
<metadata name="slic3rpe:MmPaintingVersion">1</metadata>
<resources><m:colorgroup id="1">{group}</m:colorgroup>
<object id="2" type="model" name="Santa Templar" pid="1" pindex="0"><mesh><vertices>
{verts}
</vertices><triangles>
{faces}
</triangles></mesh></object></resources>
<build><item objectid="2" transform="1 0 0 0 1 0 0 0 1 128 128 0"/></build>
</model>'''
    with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        z.writestr('[Content_Types].xml', '<?xml version="1.0" encoding="UTF-8"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>')
        z.writestr('_rels/.rels', '<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')
        z.writestr('3D/3dmodel.model', model)
    print(path, {x: f'{solid.area_faces[idx == i].sum() / solid.area * 100:.1f}%' for i, x in enumerate(order)})
    # the same coloured solid for the pictures: exactly what is in the print file
    rgb = np.array([[int(palette[x][k:k + 2], 16) for k in (0, 2, 4)] + [255] for x in order], np.uint8)[idx]
    view = trimesh.Trimesh(solid.vertices, solid.faces, process=False); view.visual.face_colors = rgb
    view.export(path.replace('release/print/', 'out/parts/').replace('.3mf', '.ply'))

write('release/print/santa_templar_8_colors.3mf', RGB8, face_colour)
write('release/print/santa_templar_4_colors.3mf', RGB4, np.array([TO4.get(x, x) for x in face_colour]))
