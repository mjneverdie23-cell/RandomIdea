"""Small modelling kit on top of Blender's bpy, shared by every asset script.

Conventions
  * Blender axes: +X right, +Y forward, +Z up. The glTF exporter turns that into
    Godot's +X right, -Z forward, +Y up, so a gun modelled along +Y points forward.
  * Material names are the contract with the game: `scripts/render/material_library.gd`
    swaps each name for the real shared material. No textures are embedded in a GLB.
  * Vertex colour holds baked ambient occlusion.
"""
import math
import random

import bpy  # must come first: it registers bmesh and mathutils
import bmesh
from mathutils import Euler, Matrix, Vector, noise
from mathutils.bvhtree import BVHTree

TAU = math.tau
# Flat preview colours so a GLB is still readable when opened on its own.
PREVIEW = {
    "rock": (0.42, 0.38, 0.33), "bark": (0.27, 0.20, 0.15), "wood": (0.48, 0.35, 0.22), "bone": (0.78, 0.70, 0.55),
    "amber": (0.95, 0.52, 0.08), "rope": (0.45, 0.36, 0.22), "moss": (0.25, 0.32, 0.12), "eggshell": (0.80, 0.76, 0.66),
    "metal": (0.16, 0.17, 0.18), "steel": (0.55, 0.56, 0.58), "polymer": (0.07, 0.07, 0.08), "tan": (0.52, 0.43, 0.30),
    "olive": (0.25, 0.28, 0.17), "walnut": (0.33, 0.18, 0.09), "glass": (0.1, 0.25, 0.35), "brass": (0.75, 0.55, 0.22),
}


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def material(name):
    mat = bpy.data.materials.get(name)
    if mat is None:
        mat = bpy.data.materials.new(name)
        mat.use_nodes = True
        bsdf = next((n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if bsdf:
            bsdf.inputs["Base Color"].default_value = (*PREVIEW.get(name, (0.5, 0.5, 0.5)), 1)
            bsdf.inputs["Roughness"].default_value = 0.7
    return mat


class Model:
    """Accumulates parts into one mesh, then finishes and exports it."""

    def __init__(self, name, uv_scale=1.0):
        self.name = name
        self.uv_scale = uv_scale  # metres covered by one texture repeat
        self.bm = bmesh.new()
        self.uv = self.bm.loops.layers.uv.new("UVMap")
        self.mats = []

    def _slot(self, mat):
        if mat not in self.mats:
            self.mats.append(mat)
        return self.mats.index(mat)

    # ---------------------------------------------------------- plumbing ----
    def merge(self, part, mat, matrix=None, keep_uv=False):
        """Copies a bmesh part in, applying `matrix`, and cube-projects its UVs."""
        if matrix is not None:
            part.transform(matrix)
        slot = self._slot(mat)
        part.normal_update()
        src_uv = part.loops.layers.uv.active
        verts = [self.bm.verts.new(v.co) for v in part.verts]
        part.verts.index_update()
        for f in part.faces:
            try:
                nf = self.bm.faces.new([verts[v.index] for v in f.verts])
            except ValueError:
                continue
            nf.material_index = slot
            nf.smooth = True
            n = f.normal
            axis = max(range(3), key=lambda i: abs(n[i]))
            for loop, old in zip(nf.loops, f.loops):
                if keep_uv and src_uv:
                    loop[self.uv].uv = old[src_uv].uv
                else:
                    c = loop.vert.co / self.uv_scale
                    loop[self.uv].uv = [(c.y, c.z), (c.x, c.z), (c.x, c.y)][axis]
        part.free()
        return self

    # -------------------------------------------------------- primitives ----
    def box(self, size, at=(0, 0, 0), mat="metal", bevel=0.0, rot=(0, 0, 0), segments=1, taper=None):
        """`size` is full extents. `taper` = (x, z) scale applied to the +Y end."""
        b = bmesh.new()
        bmesh.ops.create_cube(b, size=1)
        for v in b.verts:
            if taper and v.co.y > 0:
                v.co.x *= taper[0]
                v.co.z *= taper[1]
            v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
        if bevel:
            bmesh.ops.bevel(b, geom=b.edges[:], offset=min(bevel, min(size) * 0.45), segments=segments, affect="EDGES", profile=0.5)
        return self.merge(b, mat, Matrix.Translation(at) @ Euler([math.radians(a) for a in rot]).to_matrix().to_4x4())

    def cyl(self, r, length, at=(0, 0, 0), mat="metal", axis="y", r2=None, seg=12, bevel=0.0, rot=(0, 0, 0)):
        """Cylinder or cone centred on `at`; r2 is the radius at the + end."""
        b = bmesh.new()
        bmesh.ops.create_cone(b, cap_ends=True, segments=seg, radius1=r, radius2=r if r2 is None else r2, depth=length)
        if bevel:
            caps = [e for e in b.edges if abs(e.verts[0].co.z - e.verts[1].co.z) < 1e-6]
            bmesh.ops.bevel(b, geom=caps, offset=bevel, segments=1, affect="EDGES")
        turn = {"z": Matrix(), "y": Matrix.Rotation(-math.pi / 2, 4, "X"), "x": Matrix.Rotation(math.pi / 2, 4, "Y")}[axis]
        return self.merge(b, mat, Matrix.Translation(at) @ Euler([math.radians(a) for a in rot]).to_matrix().to_4x4() @ turn)

    def ring(self, r, width, thickness, at=(0, 0, 0), mat="metal", axis="y", seg=16):
        """Open tube section: scope rims, trigger guards, muzzle rings."""
        path = [(-width / 2, r), (width / 2, r), (width / 2, r - thickness), (-width / 2, r - thickness)]
        return self.lathe([(a, b) for a, b in path] + [path[0]], at, mat, axis, seg)

    def lathe(self, profile, at=(0, 0, 0), mat="metal", axis="y", seg=16):
        """Spins (position along axis, radius) points around the axis."""
        b = bmesh.new()
        rings = []
        for s in range(seg):
            a = TAU * s / seg
            rings.append([b.verts.new((math.cos(a) * r, math.sin(a) * r, p)) for p, r in profile])
        for s in range(seg):
            n = (s + 1) % seg
            for i in range(len(profile) - 1):
                b.faces.new([rings[s][i], rings[n][i], rings[n][i + 1], rings[s][i + 1]])
        bmesh.ops.remove_doubles(b, verts=b.verts[:], dist=1e-6)
        bmesh.ops.recalc_face_normals(b, faces=b.faces[:])
        turn = {"z": Matrix(), "y": Matrix.Rotation(-math.pi / 2, 4, "X"), "x": Matrix.Rotation(math.pi / 2, 4, "Y")}[axis]
        return self.merge(b, mat, Matrix.Translation(at) @ turn)

    def extrude(self, outline, width, at=(0, 0, 0), mat="metal", bevel=0.0, segments=1):
        """Side silhouette in (forward y, up z), extruded across X. The gun workhorse."""
        b = bmesh.new()
        left = [b.verts.new((-width / 2, y, z)) for y, z in outline]
        right = [b.verts.new((width / 2, y, z)) for y, z in outline]
        b.faces.new(left)
        b.faces.new(right[::-1])
        for i in range(len(outline)):
            j = (i + 1) % len(outline)
            b.faces.new([left[j], left[i], right[i], right[j]])
        bmesh.ops.recalc_face_normals(b, faces=b.faces[:])
        if bevel:
            bmesh.ops.bevel(b, geom=b.edges[:], offset=bevel, segments=segments, affect="EDGES", clamp_overlap=True)
        bmesh.ops.triangulate(b, faces=[f for f in b.faces if len(f.verts) > 4])
        return self.merge(b, mat, Matrix.Translation(at))

    def tube(self, path, radii, mat="wood", seg=10, uv_repeat=1.0, caps=True, noise_amp=0.0, seed=0, flatten=1.0):
        """Organic tube along a 3D path; UVs run along its length (logs, ribs, tails)."""
        b = bmesh.new()
        uv = b.loops.layers.uv.new("UVMap")
        pts = [Vector(p) for p in path]
        radii = radii if hasattr(radii, "__len__") else [radii] * len(pts)
        rings, lengths, side = [], [0.0], None
        for i in range(1, len(pts)):
            lengths.append(lengths[-1] + (pts[i] - pts[i - 1]).length)
        for i, p in enumerate(pts):
            t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
            if side is None:
                side = t.cross(Vector((0, 0, 1)))
                side = side.normalized() if side.length > 0.05 else Vector((1, 0, 0))
            # Parallel transport: carry the frame along so the tube never twists.
            side = (side - t * side.dot(t)).normalized()
            other = side.cross(t).normalized()
            ring = []
            for s in range(seg):
                a = TAU * s / seg
                d = side * math.cos(a) + other * math.sin(a) * flatten
                wob = 1 + noise_amp * noise.noise(Vector((math.cos(a) * 1.3, math.sin(a) * 1.3, lengths[i] * 1.1 + seed * 7.3)))
                ring.append(b.verts.new(p + d * radii[i] * wob))
            rings.append(ring)
        around = max(1, round(TAU * max(radii) / (uv_repeat * 1.0)))
        for i in range(len(rings) - 1):
            for s in range(seg):
                n = (s + 1) % seg
                f = b.faces.new([rings[i][s], rings[i][n], rings[i + 1][n], rings[i + 1][s]])
                for loop, (u, v) in zip(f.loops, [(s, i), (s + 1, i), (s + 1, i + 1), (s, i + 1)]):
                    loop[uv].uv = (u / seg * around, lengths[v] / uv_repeat)
        if caps:
            for ring, flip in ((rings[0], True), (rings[-1], False)):
                f = b.faces.new(ring[::-1] if flip else ring)
                for k, loop in enumerate(f.loops):
                    a = TAU * k / seg
                    loop[uv].uv = (0.5 + 0.2 * math.cos(a), 0.5 + 0.2 * math.sin(a))
        bmesh.ops.recalc_face_normals(b, faces=b.faces[:])
        return self.merge(b, mat, keep_uv=True)

    def ball(self, size, at=(0, 0, 0), mat="metal", detail=2, rot=(0, 0, 0)):
        b = bmesh.new()
        bmesh.ops.create_icosphere(b, subdivisions=detail, radius=0.5)
        m = Matrix.Translation(at) @ Euler([math.radians(a) for a in rot]).to_matrix().to_4x4() @ Matrix.Diagonal((*size, 1))
        return self.merge(b, mat, m)

    def rock(self, size, at=(0, 0, 0), seed=0, mat="rock", boxy=0.55, facets=16, rough=0.10, tris=500, flat_top=False, detail=4, rot_z=0.0):
        """Chiselled boulder that fills its bounding box exactly, base on z = 0."""
        rng = random.Random(seed)
        b = bmesh.new()
        bmesh.ops.create_icosphere(b, subdivisions=detail, radius=1.0)
        planes = []
        for _ in range(facets):
            z, a = rng.uniform(-0.6, 0.95), rng.uniform(0, TAU)
            h = math.sqrt(1 - z * z)
            planes.append((Vector((h * math.cos(a), h * math.sin(a), z)), rng.uniform(0.70, 0.97)))
        off = Vector((seed * 3.1, seed * 1.7, seed * 0.9))
        for v in b.verts:
            d = v.co.normalized()
            cube = d / max(abs(d.x), abs(d.y), abs(d.z))
            p = d.lerp(cube, boxy)
            for n, dist in planes:
                over = p.dot(n) - dist * (1 + 0.42 * boxy)
                if over > 0:
                    p -= n * over
            p += d * rough * (noise.fractal(p * 1.7 + off, 0.9, 2.1, 5) + 0.5 * noise.noise(p * 6 + off))
            v.co = p
        if len(b.faces) > tris:
            # Collapse to budget through the decimate modifier (keeps silhouettes well).
            me = bpy.data.meshes.new("tmp")
            b.to_mesh(me)
            b.free()
            ob = bpy.data.objects.new("tmp", me)
            bpy.context.scene.collection.objects.link(ob)
            mod = ob.modifiers.new("d", "DECIMATE")
            mod.ratio = tris / len(me.polygons)
            ev = ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
            b = bmesh.new()
            b.from_mesh(ev.to_mesh())
            bpy.data.objects.remove(ob)
        if flat_top:
            top = max(v.co.z for v in b.verts)
            for v in b.verts:
                if v.co.z > top * 0.52:
                    v.co.z = top * 0.52
        lo = Vector([min(v.co[i] for v in b.verts) for i in range(3)])
        hi = Vector([max(v.co[i] for v in b.verts) for i in range(3)])
        for v in b.verts:
            v.co = Vector([((v.co[i] - lo[i]) / (hi[i] - lo[i]) - (0.5 if i < 2 else 0.0)) * size[i] for i in range(3)])
        return self.merge(b, mat, Matrix.Translation(at) @ Matrix.Rotation(rot_z, 4, "Z"))

    def card(self, points, widths, mat, normal_hint=Vector((0, 0, 1)), v0=0.0, v1=1.0, u=(0, 1), droop=0.0):
        """Bent foliage strip through `points`, texture V running from root to tip."""
        b = bmesh.new()
        uv = b.loops.layers.uv.new("UVMap")
        pts = [Vector(p) for p in points]
        rows = []
        for i, p in enumerate(pts):
            t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
            side = t.cross(normal_hint)
            side = side.normalized() if side.length > 0.02 else Vector((1, 0, 0))
            lower = side.cross(t).normalized() * droop * widths[i]
            rows.append([b.verts.new(p - side * widths[i] - lower), b.verts.new(p), b.verts.new(p + side * widths[i] - lower)])
        for i in range(len(rows) - 1):
            va, vb = (v0 + (v1 - v0) * k / (len(rows) - 1) for k in (i, i + 1))
            for c in range(2):
                f = b.faces.new([rows[i][c], rows[i][c + 1], rows[i + 1][c + 1], rows[i + 1][c]])
                ua, ub = u[0] + (u[1] - u[0]) * c / 2, u[0] + (u[1] - u[0]) * (c + 1) / 2
                for loop, st in zip(f.loops, [(ua, va), (ub, va), (ub, vb), (ua, vb)]):
                    loop[uv].uv = st
        return self.merge(b, mat, keep_uv=True)

    # ---------------------------------------------------------- finishing ----
    def to_object(self, sharp=38, ao=0.75, ao_distance=None, floor=False, ao_power=1.0):
        me = bpy.data.meshes.new(self.name)
        self.bm.normal_update()
        self.bm.to_mesh(me)
        for m in self.mats:
            me.materials.append(material(m))
        me.set_sharp_from_angle(angle=math.radians(sharp))
        if ao:
            bake_ao(me, ao, ao_distance, floor, ao_power)
        ob = bpy.data.objects.new(self.name, me)
        bpy.context.scene.collection.objects.link(ob)
        self.bm.free()
        return ob


def bake_ao(me, strength=0.75, distance=None, floor=False, power=1.0, rays=40):
    """Vertex ambient occlusion by hemisphere ray casting."""
    verts = [v.co.copy() for v in me.vertices]
    size = max((max(v[i] for v in verts) - min(v[i] for v in verts)) for i in range(3))
    distance = distance or size * 0.4
    tree = BVHTree.FromPolygons(verts, [tuple(p.vertices) for p in me.polygons])
    rng = random.Random(1)
    dirs = []
    while len(dirs) < rays:
        d = Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1)))
        if d.length > 1e-3:
            dirs.append(d.normalized())
    layer = me.color_attributes.new("Color", "BYTE_COLOR", "POINT")
    for i, v in enumerate(me.vertices):
        n, hit, total = v.normal, 0.0, 0.0
        origin = v.co + n * distance * 0.012
        for d in dirs:
            c = d.dot(n)
            if c <= 0.05:
                continue
            total += c
            loc = tree.ray_cast(origin, d, distance)
            if loc[0] is not None:
                hit += c * (1 - loc[3] / distance)
            elif floor and d.z < 0 and origin.z / -d.z < distance:
                hit += c * (1 - origin.z / -d.z / distance)
        a = (1 - strength * hit / max(total, 1e-6)) ** power
        layer.data[i].color = (a, a, a, 1)


def export(objects, path, animations=False):
    bpy.ops.object.select_all(action="DESELECT")
    for ob in objects:
        ob.select_set(True)
    bpy.ops.export_scene.gltf(
        filepath=str(path), use_selection=True, export_format="GLB", export_yup=True, export_apply=not animations,
        export_vertex_color="ACTIVE", export_all_vertex_colors=False, export_animations=animations, export_skins=animations,
        export_animation_mode="ACTIONS", export_tangents=False, export_image_format="NONE", export_extras=False,
        export_cameras=False, export_lights=False, export_optimize_animation_size=True)
    tris = sum(len(p.vertices) - 2 for ob in objects if ob.type == "MESH" for p in ob.data.polygons)
    print(f"  {path.name:28s} {tris:6d} tris  {path.stat().st_size // 1024:5d} KB")
    return tris


def arc(start, end, lift, count, lift_axis=(0, 0, 1)):
    """Points along a parabola between two positions."""
    a, b, up = Vector(start), Vector(end), Vector(lift_axis)
    return [a.lerp(b, t) + up * lift * 4 * t * (1 - t) for t in [i / (count - 1) for i in range(count)]]


def smooth_path(points, per_segment=3):
    """Catmull-Rom through `points`, so bones and tails bend instead of kinking."""
    p = [Vector(q) for q in points]
    p = [p[0] * 2 - p[1]] + p + [p[-1] * 2 - p[-2]]
    out = []
    for i in range(1, len(p) - 2):
        a, b, c, d = p[i - 1:i + 3]
        for k in range(per_segment):
            t = k / per_segment
            out.append(0.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return out + [p[-2]]


def smooth_radii(radii, per_segment=3):
    out = []
    for a, b in zip(radii, radii[1:]):
        out += [a + (b - a) * k / per_segment for k in range(per_segment)]
    return out + [radii[-1]]
