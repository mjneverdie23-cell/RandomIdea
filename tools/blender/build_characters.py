"""Builds the five playable dinosaurs and the first-person arms.

    blender-python build_characters.py <project>/assets/models/characters [name ...]

Every dinosaur shares one skeleton layout (see `skeleton`), scaled to its class hitbox,
so scripts/render/dinosaur_model.gd can pose all of them with the same code. They have
no baked animation: walking, aiming and falling are solved at runtime.

Vertex colour: R = baked occlusion, G = pale belly, B = accent colour.
"""
import math
import sys
from contextlib import contextmanager
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import bpy
from kit import TAU, Model, Vector, export, reset, smooth_path, smooth_radii

OUT = Path(sys.argv[1])
ONLY = set(sys.argv[2:])
HIDE = "hide"


def skeleton(h, hip_w, shoulder_w, tail=1.0, arm=1.0):
    """name -> (head, tail, parent). Heights are fractions of the hitbox height `h`."""
    s = h / 1.85
    b = {
        "hips": ((0, -0.05, 0.505 * h), (0, 0, 0.62 * h), None),
        "chest": ((0, 0.0, 0.62 * h), (0, 0.02, 0.79 * h), "hips"),
        "neck": ((0, 0.02, 0.79 * h), (0, 0.05, 0.885 * h), "chest"),
        "head": ((0, 0.05, 0.885 * h), (0, 0.40, 0.885 * h), "neck"),
        "jaw": ((0, 0.08, 0.862 * h), (0, 0.38, 0.845 * h), "head"),
        "tail1": ((0, -0.18 * s, 0.485 * h), (0, -0.46 * s * tail, 0.435 * h), "hips"),
        "tail2": ((0, -0.46 * s * tail, 0.435 * h), (0, -0.74 * s * tail, 0.40 * h), "tail1"),
        "tail3": ((0, -0.74 * s * tail, 0.40 * h), (0, -1.04 * s * tail, 0.40 * h), "tail2"),
    }
    for side, sx in (("L", -1), ("R", 1)):
        hx, ax = sx * hip_w, sx * shoulder_w
        elbow = (ax + sx * 0.08 * s, -0.05 * s, 0.735 * h - 0.27 * s * arm)
        b |= {
            f"thigh{side}": ((hx, -0.04, 0.49 * h), (hx * 1.22, 0.13 * s, 0.305 * h), "hips"),
            f"shin{side}": ((hx * 1.22, 0.13 * s, 0.305 * h), (hx * 1.18, -0.12 * s, 0.150 * h), f"thigh{side}"),
            f"foot{side}": ((hx * 1.18, -0.12 * s, 0.150 * h), (hx * 1.18, 0.04 * s, 0.03 * h), f"shin{side}"),
            f"arm{side}": ((ax, 0.0, 0.735 * h), elbow, "chest"),
            f"fore{side}": (elbow, (elbow[0] - sx * 0.02, elbow[1] + 0.26 * s * arm, elbow[2] - 0.04), f"arm{side}"),
            f"hand{side}": ((elbow[0] - sx * 0.02, elbow[1] + 0.26 * s * arm, elbow[2] - 0.04), (elbow[0] - sx * 0.03, elbow[1] + 0.36 * s * arm, elbow[2] - 0.04), f"fore{side}"),
        }
    return b


def skin_vertices(me):
    slots = {i for i, m in enumerate(me.materials) if m.name in (HIDE, "membrane")}
    return {v for p in me.polygons if p.material_index in slots for v in p.vertices}


class Dino:
    def __init__(self, name, h, hip_w, shoulder_w, bulk, tail=1.0, arm=1.0):
        self.name, self.h, self.s, self.bulk = name, h, h / 1.85, bulk
        self.hip_w, self.shoulder_w = hip_w, shoulder_w
        self.bones = skeleton(h, hip_w, shoulder_w, tail, arm)
        self.m = Model(name, 0.42)
        self.groups = []  # (first vertex, last vertex, bones, accent)

    @contextmanager
    def on(self, *bones, accent=0.0):
        """Geometry added inside the block follows these bones."""
        start = len(self.m.bm.verts)
        yield self.m
        self.groups.append((start, len(self.m.bm.verts), bones, accent))

    def at(self, bone, end=0):
        return Vector(self.bones[bone][end])

    def tube(self, points, radii, mat=HIDE, seg=12, per=2, **kw):
        self.m.tube(smooth_path(points, per), smooth_radii(radii, per), mat, seg, 0.42, **kw)

    def claw(self, base, tip, r, mat="claw"):
        base, tip = Vector(base), Vector(tip)
        mid = base.lerp(tip, 0.55) + Vector((0, 0, r * 0.9))
        self.m.tube([base, mid, tip], [r, r * 0.66, r * 0.08], mat, 6, 0.2)

    # ------------------------------------------------------------ anatomy ----
    def body(self, girth=(1, 1, 1), neck=0.105, tail_end=0.02, tail_root=0.16):
        """One continuous skin from the tail tip up to the base of the skull."""
        b, k, s = self.bulk, self.at, self.s
        hips, chest, nk, hd = k("hips"), k("chest"), k("neck"), k("head")
        t1, t2, t3, tip = k("tail1"), k("tail2"), k("tail3"), k("tail3", 1)
        pts = [tip, t3, t2, t1 + Vector((0, 0.02, 0)), hips + Vector((0, 0.03, 0.03)), hips.lerp(chest, 0.72) + Vector((0, 0.03, 0)),
               chest + Vector((0, 0.01, 0.10 * s)), chest.lerp(nk, 0.70), nk + Vector((0, 0, 0.01)), nk.lerp(hd, 0.6), hd + Vector((0, 0.01, 0.0))]
        rad = [tail_end, 0.055 * b, 0.095 * b, tail_root * b, 0.215 * b * girth[0], 0.222 * b * girth[1], 0.232 * b * girth[2], 0.180 * b, neck * 1.18, neck, neck]
        with self.on("tail3", "tail2", "tail1", "hips", "chest", "neck", "head"):
            self.tube(pts, rad, seg=14, per=3)

    def legs(self, thick=1.0, toes=3, sickle=False):
        s, h = self.s, self.h
        self.thick = thick
        for side, sx in (("L", -1), ("R", 1)):
            hip, knee, ankle, ball = (self.at(n + side) for n in ("thigh", "shin", "foot", "foot"))
            ball = self.at("foot" + side, 1)
            with self.on("hips", "thigh" + side, "shin" + side, "foot" + side):
                self.tube([hip + Vector((-sx * 0.02, -0.02, 0.05 * s)), hip.lerp(knee, 0.45) + Vector((sx * 0.01, 0.0, 0)), knee, knee.lerp(ankle, 0.38) + Vector((0, -0.015, 0)), ankle, ankle.lerp(ball, 0.5), ball],
                          [0.125 * thick, 0.138 * thick, 0.084 * thick, 0.084 * thick, 0.044 * thick, 0.042 * thick, 0.052 * thick], seg=10)
            with self.on("foot" + side):
                for i in range(toes):
                    a = (i - (toes - 1) / 2) * 0.42
                    d = Vector((math.sin(a), math.cos(a), 0))
                    end = ball + d * 0.15 * s * (1.0 if i == toes // 2 else 0.86)
                    end.z = 0.020
                    self.m.tube([ball + Vector((0, 0, -0.005)), ball.lerp(end, 0.55) + Vector((0, 0, 0.018)), end], [0.040 * thick, 0.031 * thick, 0.021 * thick], HIDE, 7, 0.42)
                    self.claw(end + d * -0.005, end + d * 0.065 * s + Vector((0, 0, -0.016)), 0.017 * thick)
                if sickle:
                    self.claw(ball + Vector((-sx * 0.045, 0.02, 0.03)), ball + Vector((-sx * 0.055, 0.115, 0.055)), 0.022)

    def arms(self, thick=1.0, fingers=3):
        s = self.s
        for side, sx in (("L", -1), ("R", 1)):
            shoulder, elbow, wrist, tip = self.at("arm" + side), self.at("fore" + side), self.at("hand" + side), self.at("hand" + side, 1)
            with self.on("chest", "arm" + side, "fore" + side, "hand" + side):
                self.tube([shoulder + Vector((-sx * 0.06, 0, 0.01)), shoulder + Vector((sx * 0.015, 0, -0.02)), shoulder.lerp(elbow, 0.55), elbow, elbow.lerp(wrist, 0.40), wrist, wrist.lerp(tip, 0.5)],
                          [0.080 * thick, 0.088 * thick, 0.068 * thick, 0.050 * thick, 0.055 * thick, 0.034 * thick, 0.042 * thick], seg=9)
            with self.on("hand" + side):
                palm = wrist.lerp(tip, 0.55)
                for i in range(fingers):
                    up = (i - (fingers - 1) / 2) * 0.030
                    a = palm + Vector((sx * 0.012, 0.03, up))
                    b = palm + Vector((sx * 0.004, 0.085, up * 1.2))
                    c = palm + Vector((-sx * 0.045, 0.092, up * 1.2))
                    self.m.tube([a, b, c], [0.018 * thick, 0.016 * thick, 0.012 * thick], HIDE, 6, 0.42)
                    self.claw(c, c + Vector((-sx * 0.038, -0.012, 0)), 0.012 * thick)

    def eyes(self, x, y, z, r=0.022, brow=True):
        for sx in (-1, 1):
            self.m.ball((r * 1.2, r * 2.0, r * 2.0), (sx * x, y, z), "eye", 2)
            self.m.ball((r * 0.9, r * 0.55, r * 1.5), (sx * (x + r * 0.32), y + r * 0.12, z), "pupil", 1)
            if brow:
                self.tube([(sx * (x - 0.012), y - r * 2.0, z + r * 0.8), (sx * (x + 0.006), y, z + r * 1.25), (sx * (x - 0.010), y + r * 2.2, z + r * 0.6)], [r * 0.35, r * 0.62, r * 0.3], seg=6)

    def teeth(self, y0, y1, x0, x1, z, count, size, down=True):
        for sx in (-1, 1):
            for i in range(count):
                t = i / max(1, count - 1)
                p = Vector((sx * (x0 + (x1 - x0) * t), y0 + (y1 - y0) * t, z))
                n = size * (0.75 + 0.5 * math.sin(i * 2.1 + 1))
                self.m.cyl(size * 0.30, n, p + Vector((0, 0, (-n if down else n) * 0.45)), "bone", "z", 0.001 if not down else None, 5) if not down else \
                    self.m.tube([p, p + Vector((0, 0, -n))], [size * 0.30, 0.001], "bone", 5, 0.2)

    # --------------------------------------------------------------- gear ----
    def vest(self, low=0.60, high=0.755, pad=0.016, mat="team_cloth"):
        """Team-coloured vest: the one thing that must read at any distance."""
        b, h, k = self.bulk, self.h, self.at
        mid = k("chest")
        z0, z1 = low * h, high * h
        prof = [(z0 - mid.z, 0.222 * b + pad), (z0 - mid.z + 0.012, 0.228 * b + pad + 0.006), ((z0 + z1) / 2 - mid.z, 0.238 * b + pad), (z1 - mid.z - 0.03, 0.222 * b + pad), (z1 - mid.z, 0.190 * b + pad), (z1 - mid.z - 0.004, 0.176 * b)]
        with self.on("hips", "chest"):
            self.m.lathe(prof, (0, 0.012, mid.z), mat, "z", 20)
            for sx in (-1, 1):  # straps over the shoulders
                self.m.tube(smooth_path([(sx * 0.105 * b, 0.20 * b, z1 - 0.05), (sx * 0.125 * b, 0.13 * b, z1 + 0.045), (sx * 0.125 * b, -0.05, z1 + 0.060), (sx * 0.105 * b, -0.17 * b, z1 - 0.03)], 3), 0.020, "webbing", 6, 0.2, flatten=0.5)

    def belt(self, z=0.555, pouches=5):
        b, h = self.bulk, self.h
        r = 0.226 * b
        with self.on("hips"):
            self.m.lathe([(-0.026, r + 0.004), (-0.024, r + 0.016), (0.024, r + 0.016), (0.026, r + 0.004)], (0, 0.0, z * h), "webbing", "z", 20)
            self.m.box((0.055, 0.016, 0.044), (0, r + 0.018, z * h), "steel", 0.004)
            for i in range(pouches):
                a = math.radians(-125 + 250 * i / max(1, pouches - 1))
                if abs(a) < 0.25:
                    continue
                self.m.box((0.082, 0.046, 0.098), (math.sin(a) * (r + 0.034), math.cos(a) * (r + 0.034), z * h - 0.018), "tan" if i % 2 else "olive", 0.010, rot=(0, 0, -math.degrees(a)))

    def pads(self, mat="team_cloth", size=1.0, rim="metal"):
        for side, sx in (("L", -1), ("R", 1)):
            p = self.at("arm" + side)
            with self.on("arm" + side):
                self.m.ball((0.200 * size, 0.215 * size, 0.170 * size), p + Vector((sx * 0.030, 0, -0.002)), mat, 2)
                self.m.ball((0.150 * size, 0.225 * size, 0.055 * size), p + Vector((sx * 0.050, 0, -0.050)), rim, 1)

    def greaves(self, mat="metal"):
        for side in "LR":
            a, b = self.at("shin" + side), self.at("foot" + side)
            with self.on("shin" + side):
                self.m.tube([a.lerp(b, 0.16), a.lerp(b, 0.36), a.lerp(b, 0.72)], [0.106 * self.thick, 0.108 * self.thick, 0.074 * self.thick], mat, 9, 0.2, caps=False)
            with self.on("thigh" + side):
                c, d = self.at("thigh" + side), self.at("shin" + side)
                self.m.tube([c.lerp(d, 0.48), c.lerp(d, 0.62)], [0.150 * self.thick, 0.136 * self.thick], "team_cloth", 10, 0.2, caps=False)

    def collar(self, r, z=0.812, mat="team_cloth"):
        with self.on("neck", "chest"):
            self.m.lathe([(-0.030, r * 1.25), (0.0, r * 1.34), (0.030, r * 1.15), (0.032, r * 0.9)], (0, 0.028, z * self.h), mat, "z", 14)
            self.m.tube([(0, 0.028 - r * 1.2, z * self.h), (0.03, -0.02 - r * 1.5, z * self.h - 0.07), (0.02, -0.02 - r * 1.7, z * self.h - 0.16)], [0.030, 0.036, 0.006], mat, 5, 0.2, flatten=0.35)

    # ------------------------------------------------------------- export ----
    def finish(self):
        me_obj = self.m.to_object(sharp=50, ao=0.7, ao_distance=0.22)
        me = me_obj.data
        layer = me.color_attributes["Color"]
        skin = skin_vertices(me)
        for start, end, bones, accent in self.groups:
            down = Vector((0, 0, -1)) if set(bones) <= {"head", "jaw"} else Vector((0, 0.72, -0.60))
            if "tail1" in bones:
                down = Vector((0, 0.70, -0.70))
            for i in range(start, end):
                if i not in skin:
                    continue  # gear uses plain grey occlusion
                v = me.vertices[i]
                belly = max(0.0, min(1.0, (v.normal.dot(down) - 0.15) / 0.55))
                layer.data[i].color = (layer.data[i].color[0], belly, accent, 1)

        arm_data = bpy.data.armatures.new("rig")
        rig = bpy.data.objects.new(self.name, arm_data)
        bpy.context.scene.collection.objects.link(rig)
        bpy.context.view_layer.objects.active = rig
        bpy.ops.object.mode_set(mode="EDIT")
        for name, (head, tail, parent) in self.bones.items():
            eb = arm_data.edit_bones.new(name)
            eb.head, eb.tail = head, tail
            if parent:
                eb.parent = arm_data.edit_bones[parent]
        bpy.ops.object.mode_set(mode="OBJECT")
        groups = {name: me_obj.vertex_groups.new(name=name) for name in self.bones}
        for start, end, bones, _ in self.groups:
            for i in range(start, end):
                co = me.vertices[i].co
                near = []
                for name in bones:
                    a, b = Vector(self.bones[name][0]), Vector(self.bones[name][1])
                    t = max(0.0, min(1.0, (co - a).dot(b - a) / (b - a).length_squared))
                    near.append((1.0 / ((co - a.lerp(b, t)).length + 0.012) ** 5, name))
                near = sorted(near, reverse=True)[:3]
                total = sum(w for w, _ in near)
                for w, name in near:
                    if w / total > 0.02:
                        groups[name].add([i], w / total, "REPLACE")
        me_obj.name = "skin"
        me_obj.parent = rig
        mod = me_obj.modifiers.new("Armature", "ARMATURE")
        mod.object = rig
        return export([rig, me_obj], OUT / f"{self.name}.glb", animations=True)


# -------------------------------------------------------------------- species --
def raptor():
    """Velociraptor: lean, feathered, needle-toothed."""
    d = Dino("dino_raptor", 1.65, 0.125, 0.185, 0.86, tail=1.12, arm=1.08)
    d.body(neck=0.082, tail_end=0.014, tail_root=0.13)
    d.legs(0.88, sickle=True)
    d.arms(0.86)
    x, z = d.at("head"), d.at("head").z
    with d.on("head"):
        d.tube([(0, -0.06, z + 0.005), (0, 0.04, z + 0.022), (0, 0.14, z + 0.020), (0, 0.25, z + 0.004), (0, 0.35, z - 0.006), (0, 0.41, z - 0.010)], [0.070, 0.086, 0.074, 0.048, 0.037, 0.022], seg=12, flatten=0.92)
        d.eyes(0.066, 0.125, z + 0.044, 0.020)
        d.teeth(0.20, 0.385, 0.040, 0.020, z - 0.028, 8, 0.024)
        for sx in (-1, 1):
            d.m.ball((0.010, 0.018, 0.010), (sx * 0.024, 0.375, z + 0.012), "pupil", 1)
    with d.on("jaw"):
        d.tube([(0, 0.03, z - 0.050), (0, 0.15, z - 0.052), (0, 0.28, z - 0.046), (0, 0.385, z - 0.036)], [0.050, 0.046, 0.030, 0.016], seg=9, flatten=0.55)
    with d.on("head", "neck", accent=1.0):
        for i in range(7):  # feather crest
            t = i / 6
            base = Vector((0, 0.07 - 0.15 * t, z + 0.095 - 0.05 * t * t))
            for sx in (-0.4, 0.4):
                d.m.tube([base, base + Vector((sx * 0.05, -0.05, 0.055)), base + Vector((sx * 0.09, -0.135, 0.055 - 0.02 * t))], [0.013, 0.024, 0.003], HIDE, 5, 0.42, flatten=0.35)
    for side, sx in (("L", -1), ("R", 1)):  # arm quills
        a, b = d.at("fore" + side), d.at("hand" + side)
        with d.on("fore" + side, accent=1.0):
            for i in range(6):
                p = a.lerp(b, i / 6) + Vector((sx * 0.030, -0.012, -0.012))
                d.m.tube([p, p + Vector((sx * 0.055, -0.07, -0.055)), p + Vector((sx * 0.065, -0.17, -0.12))], [0.014, 0.030, 0.004], HIDE, 5, 0.42, flatten=0.30)
    with d.on("tail3", accent=1.0):
        tip = d.at("tail3", 1)
        for i in range(6):
            p = d.at("tail3").lerp(tip, 0.35 + 0.13 * i)
            for sx in (-1, 1):
                d.m.tube([p, p + Vector((sx * 0.07, -0.09, 0.012)), p + Vector((sx * 0.095, -0.22, 0.0))], [0.014, 0.034, 0.004], HIDE, 5, 0.42, flatten=0.30)
    d.vest(0.605, 0.745)
    d.belt(pouches=4)
    d.collar(0.088)
    d.greaves("webbing")
    return d


def para():
    """Parasaurolophus: duck bill, sweeping crest, ranger kit."""
    d = Dino("dino_para", 1.85, 0.145, 0.215, 1.0)
    d.body(neck=0.100)
    d.legs(1.0)
    d.arms(1.0)
    z = d.at("head").z
    with d.on("head"):
        d.tube([(0, -0.07, z), (0, 0.04, z + 0.020), (0, 0.15, z + 0.012), (0, 0.27, z - 0.012), (0, 0.36, z - 0.026)], [0.085, 0.104, 0.088, 0.062, 0.050], seg=12)
        d.m.ball((0.165, 0.16, 0.056), (0, 0.385, z - 0.034), "beak", 2)
        d.eyes(0.083, 0.115, z + 0.042, 0.021)
        for sx in (-1, 1):
            d.m.ball((0.014, 0.030, 0.014), (sx * 0.036, 0.345, z + 0.012), "pupil", 1)
    with d.on("jaw"):
        d.tube([(0, 0.02, z - 0.060), (0, 0.16, z - 0.070), (0, 0.29, z - 0.070)], [0.060, 0.056, 0.040], seg=9, flatten=0.6)
        d.m.ball((0.130, 0.14, 0.036), (0, 0.360, z - 0.074), "beak", 2)
    with d.on("head", accent=1.0):
        d.tube([(0, 0.20, z + 0.050), (0, 0.09, z + 0.105), (0, -0.08, z + 0.165), (0, -0.25, z + 0.185), (0, -0.39, z + 0.150)], [0.028, 0.050, 0.056, 0.050, 0.030], seg=10, flatten=1.25)
    d.vest()
    d.belt()
    d.collar(0.108)
    d.pads("team_cloth", 0.88)
    d.greaves("webbing")
    with d.on("chest"):  # radio pack
        c = d.at("chest")
        d.m.box((0.20, 0.10, 0.22), (0, -0.285, c.z + 0.10), "olive", 0.014)
        d.m.box((0.11, 0.035, 0.12), (0.02, -0.345, c.z + 0.08), "tan", 0.010)
        d.m.tube([(-0.075, -0.285, c.z + 0.20), (-0.085, -0.30, c.z + 0.42), (-0.12, -0.36, c.z + 0.60)], [0.007, 0.005, 0.003], "metal", 5, 0.2)
    return d


def rex():
    """Tyrannosaurus: mostly head."""
    d = Dino("dino_rex", 1.90, 0.165, 0.235, 1.14, arm=0.94)
    d.body(girth=(1.02, 1.0, 1.0), neck=0.140, tail_root=0.17)
    d.legs(1.18)
    d.arms(0.96, fingers=2)
    z = d.at("head").z
    with d.on("head"):
        d.tube([(0, -0.12, z + 0.01), (0, 0.00, z + 0.040), (0, 0.13, z + 0.045), (0, 0.26, z + 0.030), (0, 0.38, z + 0.018), (0, 0.46, z + 0.004)], [0.125, 0.155, 0.142, 0.112, 0.094, 0.060], seg=14, flatten=0.92)
        d.eyes(0.112, 0.165, z + 0.090, 0.022)
        d.teeth(0.17, 0.445, 0.098, 0.044, z - 0.040, 9, 0.040)
        for sx in (-1, 1):  # brow horns and cheek bulk
            d.tube([(sx * 0.080, 0.05, z + 0.150), (sx * 0.095, 0.13, z + 0.168), (sx * 0.075, 0.22, z + 0.130)], [0.020, 0.032, 0.012], seg=7)
            d.m.ball((0.085, 0.20, 0.16), (sx * 0.105, 0.03, z - 0.010), HIDE, 2)
            d.m.ball((0.014, 0.026, 0.016), (sx * 0.046, 0.43, z + 0.040), "pupil", 1)
        for i in range(5):  # nasal bumps
            d.m.ball((0.050, 0.046, 0.030), (0, 0.22 + 0.045 * i, z + 0.142 - 0.017 * i), HIDE, 1)
    with d.on("jaw"):
        d.tube([(0, 0.00, z - 0.085), (0, 0.13, z - 0.100), (0, 0.28, z - 0.096), (0, 0.42, z - 0.080)], [0.105, 0.102, 0.082, 0.045], seg=11, flatten=0.55)
        d.m.ball((0.115, 0.30, 0.030), (0, 0.26, z - 0.058), "mouth", 2)
        d.teeth(0.20, 0.42, 0.074, 0.034, z - 0.066, 7, 0.032, down=False)
    d.vest(0.60, 0.752, 0.018)
    d.belt(pouches=6)
    d.collar(0.142)
    d.pads("metal", 1.06, "team_cloth")
    d.greaves()
    with d.on("chest"):  # bandolier
        c, r = d.at("chest"), 0.262 * d.bulk
        path = [(math.cos(a) * r, math.sin(a) * r, c.z + 0.09 + math.cos(a) * 0.13) for a in [TAU * i / 18 for i in range(19)]]
        d.m.tube(path, 0.026, "webbing", 6, 0.2, flatten=0.6)
        for i in range(1, 9):
            p = Vector(path[i])
            d.m.cyl(0.012, 0.070, p * 1.0 + Vector((p.x * 0.07, p.y * 0.07, 0)), "brass", "z", seg=7)
    return d


def ankylo():
    """Ankylosaurus: a wall with a club on the end."""
    d = Dino("dino_ankylo", 1.95, 0.175, 0.255, 1.24, tail=0.92, arm=0.98)
    d.body(girth=(1.05, 1.04, 1.02), neck=0.132, tail_end=0.045, tail_root=0.17)
    d.legs(1.28, toes=4)
    d.arms(1.16)
    z = d.at("head").z
    with d.on("head"):
        d.tube([(0, -0.09, z), (0, 0.03, z + 0.016), (0, 0.16, z + 0.006), (0, 0.27, z - 0.018), (0, 0.33, z - 0.035)], [0.120, 0.146, 0.132, 0.100, 0.066], seg=12, flatten=0.76)
        d.m.ball((0.13, 0.11, 0.080), (0, 0.335, z - 0.040), "beak", 2)
        d.eyes(0.120, 0.150, z + 0.030, 0.019)
        for sx in (-1, 1):
            d.claw((sx * 0.105, -0.03, z + 0.055), (sx * 0.215, -0.13, z + 0.095), 0.040, "bone")
            d.claw((sx * 0.110, 0.02, z - 0.055), (sx * 0.205, -0.05, z - 0.095), 0.034, "bone")
        for i in range(3):
            for j in range(-1, 2):
                d.m.rock((0.078, 0.080, 0.036), (j * 0.076, 0.02 + i * 0.080, z + 0.098 - 0.014 * i - 0.018 * abs(j)), i * 5 + j, "plate", 0.4, 7, 0.05, 40, detail=2)
    with d.on("jaw"):
        d.tube([(0, 0.01, z - 0.070), (0, 0.14, z - 0.085), (0, 0.28, z - 0.082)], [0.095, 0.092, 0.050], seg=10, flatten=0.5)
    # Rows of keeled plates down the back, following the spine.
    b = d.bulk
    rows = [("chest", 0.70, 0.225, 0.145), ("chest", 0.78, 0.205, 0.130), ("chest", 0.60, 0.232, 0.150), ("hips", 0.525, 0.220, 0.145)]
    for n, (bone, zf, r, size) in enumerate(rows):
        with d.on(bone):
            for i in range(-2, 3):
                a = math.pi + i * 0.50
                p = Vector((math.sin(a) * r * b, math.cos(a) * r * b, zf * d.h))
                out = Vector((math.sin(a), math.cos(a), 0.35)).normalized()
                d.m.ball((size * 0.92, size * 0.92, size * 0.60), p, "plate", 1, rot=(0, 0, n * 20))
                d.claw(p + out * 0.028, p + out * (0.105 if abs(i) < 2 else 0.135), 0.036, "bone")
    for i, t in enumerate((0.15, 0.55, 0.95)):
        with d.on("tail1", "tail2"):
            p = d.at("tail1").lerp(d.at("tail2", 1), t)
            for sx in (-1, 1):
                d.claw(p + Vector((sx * 0.09, 0, 0.055)), p + Vector((sx * 0.215 * (1 - 0.3 * t), -0.05, 0.10)), 0.036 * (1 - 0.3 * t), "bone")
    with d.on("tail3"):
        tip = d.at("tail3", 1)
        for sx in (-1, 1):
            d.m.rock((0.17, 0.24, 0.16), tip + Vector((sx * 0.075, -0.02, -0.09)), 4 + sx, "plate", 0.3, 9, 0.05, 90, detail=3)
        d.m.rock((0.12, 0.16, 0.13), tip + Vector((0, -0.13, -0.075)), 8, "plate", 0.3, 9, 0.05, 70, detail=3)
    d.vest(0.60, 0.735, 0.022)
    d.belt(pouches=5)
    d.pads("plate", 1.16, "team_cloth")
    d.collar(0.136, 0.808)
    d.greaves()
    return d


def ptera():
    """Pteranodon: beak, blade crest, wings folded along the arms."""
    d = Dino("dino_ptera", 1.80, 0.125, 0.195, 0.86, tail=0.55, arm=1.06)
    d.body(neck=0.078, tail_end=0.016, tail_root=0.12)
    d.legs(0.82)
    d.arms(0.86)
    z = d.at("head").z
    with d.on("head"):
        d.tube([(0, -0.07, z + 0.002), (0, 0.03, z + 0.014), (0, 0.12, z + 0.010)], [0.070, 0.082, 0.062], seg=11)
        d.eyes(0.062, 0.075, z + 0.036, 0.021)
        d.m.tube(smooth_path([(0, 0.10, z + 0.012), (0, 0.25, z + 0.004), (0, 0.42, z - 0.012), (0, 0.60, z - 0.022)]), smooth_radii([0.058, 0.038, 0.022, 0.003]), "beak", 8, 0.3, flatten=1.15)
    with d.on("jaw"):
        d.m.tube(smooth_path([(0, 0.05, z - 0.042), (0, 0.24, z - 0.044), (0, 0.42, z - 0.038), (0, 0.55, z - 0.032)]), smooth_radii([0.044, 0.028, 0.015, 0.003]), "beak", 7, 0.3, flatten=0.8)
    with d.on("head", accent=1.0):
        d.tube([(0, 0.11, z + 0.060), (0, 0.00, z + 0.095), (0, -0.16, z + 0.150), (0, -0.34, z + 0.215), (0, -0.46, z + 0.250)], [0.016, 0.050, 0.060, 0.040, 0.006], seg=8, flatten=1.0)
    for v in range(d.groups[-1][0], d.groups[-1][1]):  # flatten the crest into a blade
        d.m.bm.verts.ensure_lookup_table()
        d.m.bm.verts[v].co.x *= 0.30
    for side, sx in (("L", -1), ("R", 1)):  # wing membrane from the arm to the hip
        sh, el, wr = d.at("arm" + side), d.at("fore" + side), d.at("hand" + side)
        with d.on("arm" + side, "fore" + side, "hips", "chest"):
            tip = Vector((sx * 0.30, -0.62, 0.46 * d.h))
            hip = d.at("hips") + Vector((sx * 0.15, -0.12, 0.02))
            for a, b2, c in ((sh, el, hip), (el, wr + Vector((0, -0.05, 0)), tip), (el, tip, hip)):
                steps = 4
                grid = [[(Vector(a).lerp(c, i / steps)).lerp(Vector(b2).lerp(c, i / steps), j / steps) + Vector((sx * 0.02 * math.sin(math.pi * j / steps), 0, -0.05 * math.sin(math.pi * i / steps))) for j in range(steps + 1)] for i in range(steps + 1)]
                import bmesh
                part = bmesh.new()
                vs = [[part.verts.new(p) for p in row] for row in grid]
                for i in range(steps):
                    for j in range(steps):
                        try:
                            part.faces.new([vs[i][j], vs[i][j + 1], vs[i + 1][j + 1], vs[i + 1][j]])
                        except ValueError:
                            pass
                bmesh.ops.remove_doubles(part, verts=part.verts[:], dist=1e-5)
                d.m.merge(part, "membrane")
            d.m.tube([wr, (wr + tip) / 2 + Vector((sx * 0.06, -0.05, 0.05)), tip], [0.022, 0.016, 0.005], HIDE, 7, 0.42)
    d.vest(0.61, 0.745, 0.014)
    d.belt(pouches=3)
    d.collar(0.084)
    d.greaves("webbing")
    return d


# ---------------------------------------------------------- first-person arms --
def arm(name, side):
    """Forearm and hand gripping something at the origin; `side` is +1 for the right."""
    m = Model(name, 0.42)

    def claw(base, tip, r):
        base, tip = Vector(base), Vector(tip)
        m.tube([base, base.lerp(tip, 0.55) + Vector((0, 0.002, 0.004)), tip], [r, r * 0.70, r * 0.08], "claw", 7, 0.2)

    if side > 0:  # wrapped round a pistol grip
        wrist = Vector((0.026, -0.062, -0.020))
        elbow = Vector((0.150, -0.440, -0.270))
        m.ball((0.046, 0.066, 0.094), (0.016, -0.030, -0.012), HIDE, 2)
        for i, z in enumerate((-0.012, -0.040)):
            m.tube(smooth_path([(0.026, -0.018, z), (0.027, 0.022, z), (0.004, 0.036, z), (-0.020, 0.022, z)]), smooth_radii([0.0150, 0.0145, 0.0130, 0.0105]), HIDE, 8, 0.42)
            claw((-0.020, 0.022, z), (-0.030, -0.012, z), 0.0095)
        m.tube(smooth_path([(0.024, -0.016, 0.016), (0.026, 0.026, 0.024), (0.014, 0.052, 0.022)]), smooth_radii([0.0150, 0.0135, 0.0105]), HIDE, 8, 0.42)
        claw((0.014, 0.052, 0.022), (0.000, 0.074, 0.018), 0.0092)
        m.tube(smooth_path([(0.004, -0.044, 0.020), (-0.020, -0.034, 0.034), (-0.027, -0.004, 0.036)]), smooth_radii([0.0165, 0.0145, 0.0110]), HIDE, 8, 0.42)
        claw((-0.027, -0.004, 0.036), (-0.026, 0.028, 0.032), 0.0095)
    else:  # cradling a fore-end from below
        wrist = Vector((-0.020, -0.058, -0.046))
        elbow = Vector((-0.190, -0.400, -0.300))
        m.ball((0.066, 0.088, 0.042), (-0.004, -0.004, -0.030), HIDE, 2)
        for i, y in enumerate((-0.010, 0.026)):
            m.tube(smooth_path([(0.010, y, -0.036), (0.034, y + 0.004, -0.018), (0.034, y + 0.006, 0.012)]), smooth_radii([0.0155, 0.0140, 0.0110]), HIDE, 8, 0.42)
            claw((0.034, y + 0.006, 0.012), (0.022, y + 0.010, 0.040), 0.0095)
        m.tube(smooth_path([(-0.022, -0.012, -0.036), (-0.040, 0.004, -0.012), (-0.036, 0.020, 0.012)]), smooth_radii([0.0165, 0.0145, 0.0115]), HIDE, 8, 0.42)
        claw((-0.036, 0.020, 0.012), (-0.026, 0.034, 0.036), 0.0095)
    d = elbow - wrist
    m.tube(smooth_path([wrist - d.normalized() * 0.02, wrist + d * 0.12, wrist + d * 0.42, wrist + d * 0.75, elbow]), smooth_radii([0.029, 0.031, 0.047, 0.055, 0.060]), HIDE, 12, 0.42, noise_amp=0.04)
    m.tube([wrist + d * t for t in (0.16, 0.18, 0.30, 0.32)], [0.040, 0.0435, 0.0475, 0.045], "team_cloth", 12, 0.2)
    m.tube([wrist + d * t for t in (0.36, 0.40)], [0.0500, 0.0515], "webbing", 12, 0.2)
    me = m.to_object(sharp=50, ao=0.6, ao_distance=0.06)
    layer = me.data.color_attributes["Color"]
    skin = skin_vertices(me.data)
    for i, v in enumerate(me.data.vertices):
        if i not in skin:
            continue
        layer.data[i].color = (layer.data[i].color[0], max(0.0, min(1.0, (-v.normal.z - 0.2) / 0.6)), 0, 1)
    return export([me], OUT / f"{name}.glb")


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for fn in (raptor, para, rex, ankylo, ptera):
        if ONLY and "dino_" + fn.__name__ not in ONLY:
            continue
        reset()
        fn().finish()
    for name, side in (("arm_right", 1), ("arm_left", -1)):
        if not ONLY or name in ONLY:
            reset()
            arm(name, side)
