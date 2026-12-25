"""Builds every weapon, in real-world metres.

    blender-python build_weapons.py <project>/assets/models/weapons [name ...]

Each gun borrows the silhouette of a real platform, simplified and reskinned. The
origin is the top of the pistol grip, +Y is the muzzle. A GLB contains:
  body    static mesh          mag     drops out during a reload
  action  slide/bolt/pump, kicks back when firing
  muzzle, eject, sight, foregrip   empty markers the game reads
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import bpy
from kit import Model, Vector, export, reset, smooth_path

OUT = Path(sys.argv[1])
ONLY = set(sys.argv[2:])
REG = {}


def gun(fn):
    REG[fn.__name__] = fn
    return fn


class Gun:
    def __init__(self, name):
        self.name = name
        self.parts = {}
        self.marks = {}

    def part(self, name):
        if name not in self.parts:
            self.parts[name] = Model(name, 0.22)
        return self.parts[name]

    # ---------------------------------------------------------- building blocks --
    def ext(self, outline, width, mat="metal", bevel=0.0025, part="body", x=0.0):
        self.part(part).extrude(outline, width, (x, 0, 0), mat, bevel)

    def box(self, y0, y1, z0, z1, width, mat="metal", bevel=0.002, part="body", x=0.0):
        self.part(part).box((width, y1 - y0, z1 - z0), (x, (y0 + y1) / 2, (z0 + z1) / 2), mat, bevel)

    def bar(self, r, y0, y1, z, mat="metal", x=0.0, r2=None, seg=12, part="body"):
        self.part(part).cyl(r, y1 - y0, (x, (y0 + y1) / 2, z), mat, "y", r2, seg)

    def ring(self, r, y0, y1, z, thickness, mat="metal", x=0.0, seg=14, part="body"):
        self.part(part).ring(r, y1 - y0, thickness, (x, (y0 + y1) / 2, z), mat, "y", seg)

    def pin(self, r, y, z, width, mat="steel", part="body"):
        self.part(part).cyl(r, width, (0, y, z), mat, "x", seg=8)

    def rail(self, y0, y1, z, width=0.021, mat="metal"):
        self.box(y0, y1, z, z + 0.004, width * 0.8, mat, 0)
        n = int((y1 - y0) / 0.011)
        for i in range(n):
            y = y0 + (i + 0.5) * (y1 - y0) / n
            self.box(y - 0.0028, y + 0.0028, z + 0.0035, z + 0.0085, width, mat, 0)

    def grip(self, mat="polymer", y=0.0, z=0.0, h=0.095, depth=0.044, rake=0.030, width=0.030, texture=True):
        o = [(y + depth * 0.42, z), (y + depth * 0.38 - rake * 0.35, z - h * 0.35), (y + depth * 0.36 - rake * 0.75, z - h * 0.72), (y + depth * 0.42 - rake, z - h),
             (y - depth * 0.62 - rake, z - h * 0.98), (y - depth * 0.52 - rake * 0.6, z - h * 0.5), (y - depth * 0.62 - rake * 0.1, z - h * 0.12), (y - depth * 0.58, z)]
        self.ext(o, width, mat, 0.006)
        if texture:
            for i in range(5):
                t = 0.25 + i * 0.13
                self.box(y - depth * 0.42 - rake * t, y + depth * 0.22 - rake * t, z - h * t - 0.0022, z - h * t + 0.0022, width + 0.002, mat, 0)

    def guard(self, y0=0.018, y1=0.075, z=0.0, drop=0.030, mat="metal", width=0.010):
        """Trigger guard plus trigger."""
        pts = [(0, y0, z + 0.002), (0, y0 + 0.003, z - drop * 0.8), (0, y0 + 0.012, z - drop), (0, y1 - 0.010, z - drop), (0, y1, z - drop * 0.7), (0, y1 + 0.002, z + 0.002)]
        self.part("body").tube(pts, 0.0030, mat, 6, 0.2, flatten=1.0)
        ty = y0 + (y1 - y0) * 0.45
        self.ext([(ty, z + 0.004), (ty + 0.007, z + 0.004), (ty + 0.009, z - drop * 0.45), (ty + 0.004, z - drop * 0.80), (ty + 0.001, z - drop * 0.78), (ty + 0.003, z - drop * 0.42)], 0.007, "steel", 0.0008)

    def mag(self, y0, y1, top, length, width=0.022, curve=0.0, mat="metal", lean=0.0, ribs=3, base=True, part="mag"):
        """Box magazine; `curve` bends it forward by that many metres at the bottom."""
        steps = 7
        front, back = [], []
        for i in range(steps):
            t = i / (steps - 1)
            shift = curve * t * t + lean * t
            z = top - length * t * (1 - 0.10 * abs(curve) / 0.06 * t if curve else 1)
            front.append((y1 + shift, z + curve * 0.30 * t))
            back.append((y0 + shift, z - curve * 0.22 * t))
        self.ext(front + back[::-1], width, mat, 0.002, part)
        for r in range(ribs):
            t = 0.35 + 0.5 * r / max(1, ribs)
            i = t * (steps - 1)
            a, f = int(i), i % 1
            fy, fz = front[a][0] + (front[a + 1][0] - front[a][0]) * f, front[a][1] + (front[a + 1][1] - front[a][1]) * f
            by, bz = back[a][0] + (back[a + 1][0] - back[a][0]) * f, back[a][1] + (back[a + 1][1] - back[a][1]) * f
            self.ext([(fy - 0.004, fz + 0.002), (fy - 0.004, fz - 0.002), (by + 0.004, bz - 0.002), (by + 0.004, bz + 0.002)], width + 0.003, mat, 0, part)
        if base:
            (fy, fz), (by, bz) = front[-1], back[-1]
            self.ext([(fy + 0.003, fz + 0.004), (fy + 0.003, fz - 0.007), (by - 0.003, bz - 0.007), (by - 0.003, bz + 0.004)], width + 0.005, "polymer", 0.0015, part)
        self.ext([(y1 - 0.004, top + 0.006), (y1 - 0.002, top), (y0 + 0.004, top), (y0 + 0.004, top + 0.006)], width * 0.5, "brass", 0, part)

    def irons(self, front, rear, z, height=0.018, rear_kind="notch", mat="metal", hood=False):
        self.box(front - 0.0025, front + 0.0025, z, z + height, 0.0026, mat, 0)
        self.box(front - 0.007, front + 0.007, z - 0.004, z + 0.005, 0.012, mat, 0.001)
        if hood:
            self.ring(0.0095, front - 0.006, front + 0.006, z + height * 0.72, 0.0018, mat)
        if rear_kind == "notch":
            for s in (-1, 1):
                self.box(rear - 0.003, rear + 0.003, z, z + height + 0.0005, 0.0045, mat, 0, x=s * 0.0052)
            self.box(rear - 0.003, rear + 0.003, z - 0.003, z + height * 0.55, 0.015, mat, 0)
        else:
            self.box(rear - 0.005, rear + 0.005, z - 0.004, z + 0.005, 0.016, mat, 0.001)
            self.ring(0.0078, rear - 0.002, rear + 0.002, z + height, 0.0022, mat)
        self.mark("sight", (0, rear, z + height))

    def dot(self, y, z, mat="metal"):
        """Open reflex sight; the reticle itself is drawn by the game."""
        self.box(y - 0.022, y + 0.018, z, z + 0.008, 0.024, mat, 0.002)
        for s in (-1, 1):
            self.box(y - 0.006, y + 0.012, z + 0.006, z + 0.040, 0.0028, mat, 0.0008, x=s * 0.0145)
        self.box(y - 0.006, y + 0.012, z + 0.038, z + 0.0415, 0.0318, mat, 0.001)
        self.box(y + 0.006, y + 0.0072, z + 0.008, z + 0.038, 0.027, "lens", 0)
        self.mark("sight", (0, y, z + 0.0235))

    def scope(self, y0, y1, z, r=0.0150, bell=0.026, eye=0.021, mat="metal", mounts=None):
        L = y1 - y0
        self.part("body").lathe([(-L / 2, eye * 0.86), (-L / 2, eye), (-L / 2 + L * 0.16, eye), (-L / 2 + L * 0.24, r), (L / 2 - L * 0.36, r), (L / 2 - L * 0.24, bell), (L / 2, bell), (L / 2, bell * 0.88), (L / 2 - 0.008, bell * 0.88)], (0, (y0 + y1) / 2, z), mat, "y", 18)
        self.bar(bell * 0.88, y1 - 0.010, y1 - 0.008, z, "glass", seg=18)
        self.bar(eye * 0.86, y0 + 0.004, y0 + 0.006, z, "glass", seg=18)
        mid = y0 + L * 0.47
        self.part("body").cyl(0.0095, 0.018, (0, mid, z + r + 0.007), mat, "z", seg=12)
        self.part("body").cyl(0.0095, 0.018, (r + 0.007, mid, z), mat, "x", seg=12)
        for m in mounts or (y0 + L * 0.32, y0 + L * 0.60):
            self.ring(r + 0.0045, m - 0.008, m + 0.008, z, 0.0045, mat)
            self.box(m - 0.008, m + 0.008, z - r - 0.016, z - r + 0.001, 0.018, mat, 0.001)
        self.mark("sight", (0, y0, z))

    def brake(self, y0, y1, z, r, mat="metal", slots=3):
        self.bar(r, y0, y1, z, mat, seg=10)
        for i in range(slots):
            y = y0 + (y1 - y0) * (i + 0.7) / (slots + 0.4)
            self.box(y - 0.0025, y + 0.0025, z - r * 0.4, z + r * 0.4, r * 2.12, "polymer", 0)
        self.mark("muzzle", (0, y1, z))

    def suppressor(self, y0, y1, z, r=0.0165):
        self.bar(r, y0, y1, z, "polymer", seg=16)
        for y in (y0 + 0.004, y1 - 0.004):
            self.bar(r + 0.0012, y - 0.003, y + 0.003, z, "metal", seg=16)
        self.mark("muzzle", (0, y1, z))

    def mark(self, name, at):
        self.marks[name] = at

    # ---------------------------------------------------------------- export ----
    def export(self):
        root = bpy.data.objects.new(self.name, None)
        bpy.context.scene.collection.objects.link(root)
        objects = [root]
        for name, model in self.parts.items():
            ob = model.to_object(sharp=32, ao=0.55, ao_distance=0.07)
            ob.name = name
            ob.parent = root
            objects.append(ob)
        for name, at in self.marks.items():
            ob = bpy.data.objects.new(name, None)
            ob.location = at
            ob.parent = root
            bpy.context.scene.collection.objects.link(ob)
            objects.append(ob)
        missing = {"muzzle", "eject", "sight", "foregrip"} - set(self.marks)
        assert not missing, f"{self.name} is missing {missing}"
        return export(objects, OUT / f"{self.name}.glb")


# ---------------------------------------------------------------- sidearms ----
def slide_pistol(name, length=0.186, height=0.030, width=0.026, frame="polymer", slide="metal", bore=0.021, grip_h=0.098, rake=0.028, serrations=6):
    """Shared chassis for modern semi-autos. Slide spans y -0.045 .. length - 0.045."""
    g = Gun(name)
    y0, y1 = -0.045, length - 0.045
    g.ext([(y0 + 0.004, 0.006), (y1 - 0.012, 0.006), (y1 - 0.004, 0.002), (y1 - 0.010, -0.012), (0.066, -0.013), (0.060, -0.004), (0.020, -0.002), (y0 + 0.012, -0.002)], width * 0.92, frame, 0.002)
    g.grip(frame, 0.0, 0.0, grip_h, 0.050, rake, width * 1.12)
    g.guard(0.020, 0.072, -0.002, 0.030, frame)
    g.ext([(y0, 0.006), (y0 + 0.002, 0.006 + height), (y1 - 0.004, 0.006 + height), (y1, 0.004 + height * 0.8), (y1, 0.006)], width, slide, 0.0028, "action")
    for i in range(serrations):
        y = y0 + 0.008 + i * 0.0048
        g.box(y, y + 0.0022, 0.009, 0.004 + height * 0.86, width + 0.0012, slide, 0, "action")
    g.box(0.018, 0.048, 0.006 + height * 0.52, 0.0068 + height, width * 0.62, "steel", 0.001, "action", x=width * 0.22)
    g.bar(0.0062, y1 - 0.02, y1 + 0.003, bore, "steel", part="body")
    g.mark("eject", (width * 0.5, 0.034, 0.006 + height * 0.8))
    g.mark("muzzle", (0, y1 + 0.004, bore))
    g.mark("foregrip", (0, 0.004, -0.052))
    z = 0.006 + height
    g.box(y1 - 0.016, y1 - 0.011, z, z + 0.0065, 0.0032, "steel", 0, "action")
    for s in (-1, 1):
        g.box(y0 + 0.006, y0 + 0.012, z, z + 0.0070, 0.0048, slide, 0, "action", x=s * 0.0062)
    g.mark("sight", (0, y0 + 0.009, z + 0.0065))
    return g


@gun
def pistol_scav():
    """Glock-pattern service pistol."""
    g = slide_pistol("pistol_scav")
    g.mag(-0.036, 0.008, -0.070, 0.036, 0.022, lean=-0.012, ribs=0, mat="polymer")
    g.box(0.066, 0.124, -0.012, -0.007, 0.020, "polymer", 0.001)
    return g


@gun
def pistol_warden():
    """1911-pattern .45: long steel slide, walnut grips, spur hammer."""
    g = slide_pistol("pistol_warden", 0.216, 0.026, 0.0235, "parkerized", "parkerized", 0.019, 0.102, 0.022, 8)
    for s in (-1, 1):
        g.ext([(0.012, -0.012), (0.004, -0.084), (-0.040, -0.082), (-0.028, -0.014)], 0.006, "walnut", 0.0018, x=s * 0.0135)
    g.ext([(-0.044, 0.010), (-0.058, 0.026), (-0.054, 0.032), (-0.040, 0.020)], 0.008, "steel", 0.001)
    g.ext([(-0.030, 0.000), (-0.062, 0.002), (-0.058, -0.010), (-0.030, -0.014)], 0.016, "parkerized", 0.002)
    g.mag(-0.034, 0.002, -0.076, 0.030, 0.016, lean=-0.008, ribs=0, mat="steel")
    return g


@gun
def pistol_hush():
    """USP-pattern tactical pistol with a long suppressor."""
    g = slide_pistol("pistol_hush", 0.192, 0.031, 0.027, "polymer", "metal", 0.022, 0.100, 0.024)
    g.suppressor(0.152, 0.318, 0.022, 0.0150)
    g.mag(-0.034, 0.010, -0.072, 0.036, 0.022, lean=-0.010, ribs=0, mat="polymer")
    g.box(0.070, 0.132, -0.013, -0.006, 0.022, "polymer", 0.001)
    return g


@gun
def pistol_talon():
    """Desert Eagle-pattern hand cannon: slab sides and a ribbed triangular barrel."""
    g = Gun("pistol_talon")
    g.ext([(-0.040, 0.008), (0.196, 0.008), (0.204, 0.000), (0.198, -0.014), (0.072, -0.016), (0.060, -0.004), (-0.030, -0.003)], 0.030, "steel", 0.003)
    g.grip("grip_wrap", 0.0, 0.0, 0.108, 0.060, 0.026, 0.036)
    g.guard(0.022, 0.080, -0.004, 0.034, "steel")
    g.ext([(0.066, 0.008), (0.066, 0.044), (0.206, 0.044), (0.214, 0.034), (0.214, 0.008)], 0.026, "steel", 0.005)
    g.rail(0.075, 0.200, 0.043, 0.012, "steel")
    g.ext([(-0.052, 0.008), (-0.050, 0.044), (0.064, 0.044), (0.064, 0.008)], 0.032, "steel", 0.004, "action")
    for i in range(6):
        g.box(-0.046 + i * 0.0055, -0.0435 + i * 0.0055, 0.012, 0.038, 0.0335, "steel", 0, "action")
    g.bar(0.0095, 0.206, 0.217, 0.026, "metal")
    g.ext([(-0.050, 0.014), (-0.066, 0.034), (-0.060, 0.040), (-0.046, 0.026)], 0.009, "metal", 0.001)
    g.mag(-0.042, 0.008, -0.080, 0.036, 0.026, lean=-0.012, ribs=0)
    g.box(0.195, 0.200, 0.050, 0.060, 0.004, "metal", 0)
    for s in (-1, 1):
        g.box(-0.046, -0.040, 0.043, 0.060, 0.006, "metal", 0, x=s * 0.0070)
    g.mark("sight", (0, -0.043, 0.060))
    g.mark("muzzle", (0, 0.219, 0.026))
    g.mark("eject", (0.017, 0.030, 0.040))
    g.mark("foregrip", (0, 0.004, -0.056))
    return g


@gun
def pistol_dart():
    """Beretta 93R-pattern machine pistol: folding foregrip and a long magazine."""
    g = slide_pistol("pistol_dart", 0.210, 0.030, 0.026, "metal", "metal", 0.021, 0.100, 0.026)
    g.brake(0.158, 0.196, 0.021, 0.0105)
    g.ext([(0.118, -0.010), (0.140, -0.010), (0.136, -0.072), (0.118, -0.072)], 0.020, "walnut", 0.004)
    for s in (-1, 1):
        g.ext([(0.010, -0.012), (0.000, -0.086), (-0.044, -0.084), (-0.030, -0.014)], 0.005, "walnut", 0.0016, x=s * 0.0150)
    g.mag(-0.036, 0.008, -0.070, 0.092, 0.020, lean=-0.026, ribs=2)
    g.mark("foregrip", (0, 0.128, -0.040))
    return g


@gun
def pistol_crest():
    """Large-frame .357 revolver with a full underlug and a walnut grip."""
    g = Gun("pistol_crest")
    g.ext([(-0.034, 0.000), (-0.040, 0.030), (-0.020, 0.046), (0.074, 0.046), (0.078, 0.010), (0.070, -0.006), (0.020, -0.004)], 0.020, "steel", 0.003)
    g.ext([(0.070, 0.022), (0.070, 0.046), (0.228, 0.046), (0.232, 0.040), (0.232, 0.010), (0.222, 0.004), (0.080, 0.004)], 0.018, "steel", 0.004)
    g.rail(0.085, 0.220, 0.045, 0.009, "steel")
    cyl = g.part("action")
    cyl.cyl(0.0205, 0.044, (0, 0.044, 0.022), "steel", "y", seg=18, bevel=0.002)
    for i in range(6):
        a = math.tau * i / 6 + 0.52
        cyl.cyl(0.0050, 0.046, (math.cos(a) * 0.0195, 0.047, 0.022 + math.sin(a) * 0.0195), "metal", "y", seg=6)
    g.ext([(-0.034, 0.024), (-0.056, 0.042), (-0.050, 0.050), (-0.028, 0.040)], 0.008, "metal", 0.001)
    g.ext([(0.012, 0.000), (0.010, -0.034), (0.002, -0.074), (0.004, -0.098), (-0.044, -0.098), (-0.046, -0.070), (-0.034, -0.036), (-0.040, 0.004), (-0.030, 0.014)], 0.030, "walnut", 0.007)
    g.guard(0.018, 0.074, -0.004, 0.032, "steel")
    g.box(0.216, 0.226, 0.050, 0.061, 0.0036, "metal", 0)
    for s in (-1, 1):
        g.box(-0.018, -0.010, 0.045, 0.061, 0.0050, "metal", 0, x=s * 0.0060)
    g.mark("sight", (0, -0.014, 0.0610))
    g.mark("muzzle", (0, 0.234, 0.032))
    g.mark("eject", (0.014, 0.030, 0.030))
    g.mark("foregrip", (0, 0.004, -0.055))
    return g


# -------------------------------------------------------------------- SMGs ----
@gun
def smg_swarm():
    """MP5-pattern: slim tube receiver, tropical handguard, banana magazine."""
    g = Gun("smg_swarm")
    g.ext([(-0.070, 0.006), (-0.074, 0.060), (0.150, 0.060), (0.156, 0.022), (0.150, 0.006)], 0.034, "metal", 0.006)
    g.bar(0.0125, 0.02, 0.300, 0.066, "metal")
    g.ext([(-0.050, 0.008), (0.078, 0.008), (0.078, -0.012), (0.018, -0.010), (-0.048, -0.004)], 0.032, "polymer", 0.003)
    g.grip("polymer", 0, -0.004, 0.092, 0.042, 0.024, 0.030)
    g.guard(0.018, 0.070, -0.010, 0.030, "polymer")
    g.ext([(0.150, 0.050), (0.156, 0.004), (0.178, -0.006), (0.296, 0.000), (0.306, 0.012), (0.306, 0.050)], 0.042, "polymer", 0.008)
    for i in range(5):
        g.box(0.186 + i * 0.022, 0.190 + i * 0.022, 0.004, 0.040, 0.0435, "metal", 0)
    g.bar(0.0085, 0.300, 0.352, 0.034, "metal")
    g.brake(0.352, 0.378, 0.034, 0.0105)
    g.mag(0.094, 0.132, 0.008, 0.180, 0.020, curve=0.034)
    g.ext([(0.090, 0.010), (0.138, 0.010), (0.136, -0.016), (0.092, -0.016)], 0.029, "metal", 0.002)
    g.bar(0.0050, 0.208, 0.262, 0.066, "steel", x=-0.018, part="action")
    g.part("action").cyl(0.006, 0.030, (-0.028, 0.250, 0.070), "polymer", "x", seg=8)
    for s in (-1, 1):
        g.bar(0.0055, -0.255, -0.070, 0.036, "metal", x=s * 0.016, seg=8)
    g.ext([(-0.248, 0.062), (-0.262, 0.060), (-0.268, -0.060), (-0.256, -0.066), (-0.246, -0.020)], 0.036, "polymer", 0.004)
    g.box(-0.056, -0.024, 0.056, 0.075, 0.018, "metal", 0.003)
    g.box(0.300, 0.324, 0.050, 0.075, 0.014, "metal", 0.003)
    g.irons(0.312, -0.040, 0.074, 0.018, "ring", hood=True)
    g.mark("eject", (0.019, 0.090, 0.046))
    g.mark("foregrip", (0, 0.232, 0.000))
    return g


@gun
def smg_needler():
    """UMP-pattern .45: square polymer receiver and a straight magazine."""
    g = Gun("smg_needler")
    g.ext([(-0.088, 0.004), (-0.092, 0.066), (0.232, 0.070), (0.246, 0.060), (0.248, 0.014), (0.230, 0.002)], 0.040, "polymer", 0.005)
    g.rail(-0.070, 0.225, 0.069)
    g.ext([(0.086, 0.006), (0.140, 0.006), (0.136, -0.034), (0.090, -0.034)], 0.034, "polymer", 0.003)
    g.grip("polymer", 0, 0.002, 0.096, 0.046, 0.026, 0.032)
    g.guard(0.020, 0.078, 0.002, 0.034, "polymer")
    g.mag(0.092, 0.130, -0.028, 0.150, 0.024, ribs=4, lean=0.004)
    g.bar(0.0095, 0.246, 0.330, 0.036, "metal")
    g.ring(0.0125, 0.318, 0.332, 0.036, 0.004, "steel")
    for i in range(4):
        g.box(0.154 + i * 0.020, 0.164 + i * 0.020, 0.020, 0.050, 0.0415, "metal", 0.001)
    g.box(0.150, 0.236, -0.006, 0.004, 0.022, "metal", 0.001)
    g.ext([(0.176, -0.004), (0.200, -0.004), (0.198, -0.074), (0.180, -0.074)], 0.024, "polymer", 0.005)
    g.ext([(-0.090, 0.052), (-0.090, 0.060), (-0.262, 0.060), (-0.270, 0.050), (-0.274, -0.052), (-0.262, -0.058), (-0.248, -0.010), (-0.236, 0.044)], 0.024, "polymer", 0.003)
    g.box(0.140, 0.158, 0.046, 0.054, 0.014, "steel", 0.001, "action", x=-0.026)
    g.dot(0.030, 0.0775)
    g.mark("muzzle", (0, 0.334, 0.036))
    g.mark("eject", (0.021, 0.100, 0.050))
    g.mark("foregrip", (0, 0.189, -0.040))
    return g


@gun
def smg_gecko():
    """MAC-10-pattern machine pistol: a steel brick with the magazine in its grip."""
    g = Gun("smg_gecko")
    g.box(-0.088, 0.168, 0.002, 0.058, 0.050, "parkerized", 0.004)
    g.box(-0.080, 0.110, -0.006, 0.004, 0.040, "parkerized", 0.002)
    g.box(-0.024, 0.024, -0.104, 0.000, 0.036, "parkerized", 0.004)
    for i in range(6):
        g.box(-0.020, 0.020, -0.094 + i * 0.013, -0.088 + i * 0.013, 0.0375, "polymer", 0)
    g.guard(0.026, 0.080, -0.004, 0.034, "parkerized")
    g.mag(-0.017, 0.017, -0.098, 0.105, 0.026, ribs=0)
    g.bar(0.0100, 0.168, 0.196, 0.032, "metal")
    g.suppressor(0.196, 0.360, 0.032, 0.0215)
    for i in range(7):
        g.bar(0.0225, 0.214 + i * 0.020, 0.224 + i * 0.020, 0.032, "grip_wrap", seg=14)
    g.part("action").cyl(0.0085, 0.022, (0, 0.050, 0.068), "steel", "z", seg=10)
    g.part("body").tube([(0, -0.088, 0.010), (0.014, -0.200, 0.010), (0.014, -0.262, 0.012), (0.014, -0.270, -0.030)], 0.0042, "steel", 6, 0.2)
    g.part("body").tube([(0, -0.088, 0.010), (-0.014, -0.200, 0.010), (-0.014, -0.262, 0.012), (-0.014, -0.270, -0.030)], 0.0042, "steel", 6, 0.2)
    g.box(-0.276, -0.264, -0.050, -0.026, 0.040, "steel", 0.002)
    g.irons(0.158, -0.078, 0.058, 0.018)
    g.mark("eject", (0.026, 0.050, 0.044))
    g.mark("foregrip", (0, 0.265, 0.010))
    return g


@gun
def smg_hornet():
    """P90-pattern bullpup PDW: thumbhole body with the magazine lying on top."""
    g = Gun("smg_hornet")
    body = [(-0.300, 0.056), (-0.302, -0.028), (-0.284, -0.040), (-0.170, -0.034), (-0.130, -0.070), (-0.070, -0.082), (-0.040, -0.074), (-0.036, -0.052), (-0.010, -0.082), (0.030, -0.096), (0.056, -0.080), (0.062, -0.052),
            (0.092, -0.078), (0.128, -0.082), (0.150, -0.060), (0.158, 0.000), (0.200, 0.020), (0.204, 0.050), (0.190, 0.058)]
    g.ext(body, 0.046, "polymer", 0.008)
    for y0, y1, z0, z1 in ((-0.116, -0.052, -0.052, -0.008), (0.036, 0.098, -0.046, -0.006)):
        g.box(y0, y1, z0, z1, 0.0468, "metal", 0.010)
    g.box(0.060, 0.066, -0.040, -0.016, 0.050, "steel", 0.001)
    g.box(-0.262, 0.120, 0.058, 0.078, 0.034, "olive", 0.004, "mag")
    for i in range(9):
        g.box(-0.236 + i * 0.036, -0.216 + i * 0.036, 0.060, 0.0790, 0.030, "brass", 0.002, "mag")
    g.ext([(0.020, 0.080), (0.020, 0.092), (0.150, 0.092), (0.200, 0.060), (0.196, 0.054), (0.130, 0.058), (0.128, 0.080)], 0.024, "metal", 0.002)
    g.rail(0.022, 0.128, 0.091)
    g.dot(0.080, 0.0995)
    g.bar(0.0090, 0.200, 0.246, 0.036, "metal")
    g.brake(0.246, 0.276, 0.036, 0.0110)
    g.box(0.128, 0.146, 0.034, 0.044, 0.012, "steel", 0.002, "action", x=-0.028)
    g.mark("eject", (0.0, -0.200, -0.036))
    g.mark("foregrip", (0, 0.120, -0.040))
    return g


# ------------------------------------------------------------------ rifles ----
def ar_lower(g, mat="metal"):
    g.ext([(-0.040, 0.034), (-0.044, 0.010), (-0.030, 0.000), (0.080, 0.000), (0.092, -0.030), (0.160, -0.030), (0.164, 0.034)], 0.030, mat, 0.003)
    g.grip("polymer", 0.0, 0.0, 0.100, 0.044, 0.034, 0.030)
    g.guard(0.020, 0.086, 0.000, 0.032, mat)


@gun
def rifle_ranger():
    """M4-pattern carbine: railed handguard, folded front post, collapsible stock."""
    g = Gun("rifle_ranger")
    ar_lower(g)
    g.ext([(-0.048, 0.034), (-0.048, 0.066), (-0.036, 0.074), (0.164, 0.074), (0.166, 0.034)], 0.032, "metal", 0.004)
    g.rail(-0.030, 0.405, 0.073)
    g.ext([(0.166, 0.030), (0.166, 0.072), (0.405, 0.072), (0.405, 0.030), (0.395, 0.024), (0.176, 0.024)], 0.044, "metal", 0.007)
    for i in range(7):
        for z in (0.036, 0.054):
            g.box(0.184 + i * 0.031, 0.202 + i * 0.031, z, z + 0.009, 0.0455, "polymer", 0.002)
    g.bar(0.0085, 0.400, 0.505, 0.050, "metal")
    g.bar(0.0115, 0.420, 0.446, 0.050, "metal")
    g.brake(0.505, 0.548, 0.050, 0.0110)
    g.bar(0.0145, -0.235, -0.046, 0.050, "metal")
    g.ext([(-0.138, 0.070), (-0.262, 0.074), (-0.272, 0.066), (-0.274, -0.044), (-0.258, -0.050), (-0.236, -0.030), (-0.186, 0.026), (-0.138, 0.032)], 0.034, "polymer", 0.005)
    g.box(-0.278, -0.268, -0.048, 0.070, 0.036, "polymer", 0.003)
    g.mag(0.098, 0.158, -0.022, 0.150, 0.022, curve=0.018, mat="polymer", ribs=4)
    g.ext([(0.250, 0.026), (0.278, 0.026), (0.272, -0.056), (0.252, -0.056)], 0.026, "polymer", 0.005)
    g.box(-0.056, -0.030, 0.066, 0.074, 0.040, "metal", 0.002, "action")
    g.box(0.052, 0.112, 0.046, 0.062, 0.004, "steel", 0.001, "action", x=0.0155)
    g.ext([(-0.022, 0.050), (-0.030, 0.062), (-0.018, 0.064)], 0.036, "metal", 0.001)
    g.dot(0.060, 0.0815)
    g.mark("eject", (0.018, 0.082, 0.054))
    g.mark("foregrip", (0, 0.265, 0.014))
    return g


@gun
def rifle_ridgeback():
    """AK-pattern rifle: birch furniture, gas tube, slant brake, steep curved magazine."""
    g = Gun("rifle_ridgeback")
    g.ext([(-0.078, 0.000), (-0.082, 0.036), (0.166, 0.040), (0.172, 0.006), (0.160, 0.000)], 0.032, "parkerized", 0.002)
    g.ext([(-0.080, 0.036), (-0.074, 0.058), (-0.050, 0.064), (0.100, 0.064), (0.110, 0.040)], 0.030, "parkerized", 0.006)
    for i in range(4):
        g.box(-0.040 + i * 0.034, -0.034 + i * 0.034, 0.040, 0.0655, 0.024, "parkerized", 0.001)
    g.grip("birch", 0.0, 0.0, 0.098, 0.042, 0.034, 0.030, False)
    g.guard(0.020, 0.080, 0.000, 0.032, "parkerized")
    g.ext([(0.110, 0.040), (0.108, 0.066), (0.150, 0.072), (0.164, 0.064), (0.164, 0.040)], 0.022, "parkerized", 0.002)
    g.ext([(0.172, 0.006), (0.172, 0.040), (0.330, 0.042), (0.334, 0.012), (0.300, 0.002), (0.200, 0.000)], 0.042, "birch", 0.009)
    g.ext([(0.176, 0.046), (0.176, 0.072), (0.322, 0.072), (0.326, 0.046)], 0.032, "birch", 0.008)
    g.bar(0.0095, 0.322, 0.420, 0.060, "parkerized")
    g.bar(0.0080, 0.330, 0.560, 0.030, "parkerized")
    g.ext([(0.402, 0.022), (0.402, 0.050), (0.424, 0.072), (0.432, 0.066), (0.430, 0.022)], 0.020, "parkerized", 0.002)
    g.ext([(0.496, 0.022), (0.500, 0.074), (0.520, 0.074), (0.522, 0.022)], 0.016, "parkerized", 0.002)
    g.ext([(0.556, 0.018), (0.556, 0.042), (0.586, 0.042), (0.598, 0.018)], 0.024, "parkerized", 0.004)
    g.bar(0.0030, 0.336, 0.556, 0.012, "steel", seg=6)
    g.mag(0.096, 0.158, -0.004, 0.190, 0.026, curve=0.072, ribs=4)
    g.ext([(-0.080, 0.034), (-0.080, 0.002), (-0.140, -0.012), (-0.300, -0.072), (-0.312, -0.066), (-0.310, 0.040), (-0.300, 0.044), (-0.150, 0.036)], 0.036, "birch", 0.009)
    g.box(-0.318, -0.306, -0.070, 0.042, 0.034, "steel", 0.002)
    g.box(0.020, 0.100, 0.044, 0.056, 0.006, "steel", 0.001, "action", x=0.0150)
    g.part("action").cyl(0.005, 0.030, (0.028, 0.090, 0.050), "steel", "x", seg=8)
    g.irons(0.510, 0.130, 0.072, 0.022, "notch", "parkerized", hood=True)
    g.mark("muzzle", (0, 0.600, 0.030))
    g.mark("eject", (0.018, 0.062, 0.050))
    g.mark("foregrip", (0, 0.250, 0.000))
    return g


@gun
def rifle_apex():
    """G36C-pattern carbine: smooth polymer shell, tall rail, translucent magazine."""
    g = Gun("rifle_apex")
    g.ext([(-0.078, 0.000), (-0.086, 0.050), (0.140, 0.060), (0.330, 0.054), (0.336, 0.018), (0.300, 0.004), (0.170, -0.004), (0.160, -0.028), (0.090, -0.028), (0.084, -0.002)], 0.042, "polymer", 0.007)
    g.grip("polymer", 0.0, 0.0, 0.096, 0.046, 0.028, 0.031)
    g.guard(0.020, 0.082, -0.002, 0.034, "polymer")
    g.ext([(-0.060, 0.054), (-0.060, 0.090), (-0.046, 0.094), (0.250, 0.094), (0.262, 0.056), (0.246, 0.056), (0.238, 0.080), (-0.044, 0.078), (-0.046, 0.054)], 0.022, "polymer", 0.002)
    g.rail(-0.052, 0.250, 0.0935)
    for i in range(5):
        g.box(0.196 + i * 0.026, 0.212 + i * 0.026, 0.018, 0.040, 0.0435, "metal", 0.003)
    g.bar(0.0085, 0.330, 0.400, 0.034, "metal")
    g.brake(0.400, 0.446, 0.034, 0.0120, slots=4)
    g.mag(0.096, 0.154, -0.022, 0.150, 0.024, curve=0.034, mat="tan", ribs=2)
    g.ext([(-0.084, 0.040), (-0.086, 0.052), (-0.260, 0.062), (-0.280, 0.056), (-0.286, -0.050), (-0.270, -0.058), (-0.254, -0.018), (-0.180, 0.018), (-0.150, 0.036)], 0.026, "polymer", 0.004)
    g.box(-0.284, -0.272, -0.056, 0.056, 0.032, "polymer", 0.003)
    g.box(0.150, 0.176, 0.064, 0.074, 0.018, "steel", 0.002, "action")
    g.ext([(0.230, 0.006), (0.254, 0.006), (0.246, -0.062), (0.226, -0.062)], 0.024, "polymer", 0.005)
    g.dot(0.060, 0.102)
    g.mark("eject", (0.022, 0.080, 0.042))
    g.mark("foregrip", (0, 0.240, -0.020))
    return g


@gun
def rifle_bulwark():
    """FAMAS-pattern burst bullpup: long carry handle over a stubby straight magazine."""
    g = Gun("rifle_bulwark")
    g.ext([(-0.330, 0.050), (-0.334, -0.050), (-0.318, -0.058), (-0.250, -0.044), (-0.200, -0.030), (-0.040, -0.012), (0.100, -0.006), (0.180, 0.000), (0.196, 0.020), (0.196, 0.050), (0.120, 0.058), (-0.200, 0.060)], 0.044, "polymer", 0.008)
    g.box(-0.340, -0.328, -0.058, 0.050, 0.040, "grip_wrap", 0.004)
    g.grip("polymer", 0.0, -0.006, 0.096, 0.044, 0.026, 0.030)
    g.guard(0.020, 0.100, -0.008, 0.036, "polymer")
    g.ext([(-0.110, 0.056), (-0.096, 0.112), (0.164, 0.112), (0.180, 0.056), (0.160, 0.056), (0.150, 0.096), (-0.080, 0.096), (-0.090, 0.056)], 0.022, "polymer", 0.003)
    g.box(-0.066, 0.140, 0.108, 0.116, 0.026, "polymer", 0.002)
    g.mag(-0.190, -0.128, -0.026, 0.130, 0.024, ribs=3, lean=0.004)
    g.bar(0.0090, 0.194, 0.330, 0.034, "metal")
    for i in range(4):
        g.bar(0.0130, 0.256 + i * 0.013, 0.262 + i * 0.013, 0.034, "metal")
    g.brake(0.326, 0.364, 0.034, 0.0115)
    for s in (-1, 1):
        g.bar(0.0038, 0.030, 0.190, 0.072, "steel", x=s * 0.024, seg=6)
    g.box(0.020, 0.044, 0.062, 0.076, 0.012, "steel", 0.002, "action")
    g.irons(0.130, -0.060, 0.116, 0.014)
    g.mark("eject", (0.022, -0.120, 0.030))
    g.mark("foregrip", (0, 0.140, 0.002))
    return g


@gun
def rifle_aviary():
    """AUG-pattern bullpup: olive shell, integral 1.5x scope, folding foregrip."""
    g = Gun("rifle_aviary")
    g.ext([(-0.330, 0.036), (-0.336, -0.064), (-0.322, -0.072), (-0.230, -0.050), (-0.150, -0.030), (-0.050, -0.012), (0.020, 0.000), (0.120, 0.004), (0.128, 0.030), (0.100, 0.044), (-0.100, 0.052), (-0.260, 0.050)], 0.044, "olive", 0.010)
    g.grip("olive", 0.0, 0.002, 0.092, 0.042, 0.022, 0.030)
    g.part("body").tube(smooth_path([(0, 0.012, -0.088), (0, 0.060, -0.094), (0, 0.108, -0.070), (0, 0.122, -0.020), (0, 0.116, 0.010)]), 0.0060, "olive", 8, 0.2)
    g.box(0.040, 0.050, -0.030, 0.004, 0.008, "steel", 0.001)
    g.ext([(0.096, 0.010), (0.096, 0.056), (0.206, 0.056), (0.214, 0.046), (0.214, 0.018), (0.204, 0.010)], 0.030, "metal", 0.004)
    g.bar(0.0085, 0.210, 0.400, 0.034, "metal")
    g.brake(0.396, 0.440, 0.034, 0.0110)
    g.part("body").tube([(0, 0.180, 0.012), (0, 0.186, -0.030), (0, 0.182, -0.084)], [0.013, 0.0125, 0.0135], "olive", 10, 0.2)
    g.ext([(-0.040, 0.046), (-0.030, 0.082), (0.000, 0.084), (0.010, 0.050)], 0.016, "metal", 0.002)
    g.ext([(0.080, 0.050), (0.084, 0.082), (0.112, 0.082), (0.130, 0.052)], 0.016, "metal", 0.002)
    g.scope(-0.050, 0.140, 0.096, 0.0150, 0.0205, 0.0180, mounts=(-0.012, 0.096))
    g.mag(-0.206, -0.140, -0.026, 0.150, 0.024, curve=0.030, mat="tan", ribs=4)
    g.box(0.130, 0.154, 0.040, 0.050, 0.014, "steel", 0.002, "action", x=-0.020)
    g.mark("eject", (0.022, -0.130, 0.028))
    g.mark("foregrip", (0, 0.184, -0.040))
    return g


@gun
def rifle_tricera():
    """FAL-pattern battle rifle: long slim barrel, walnut stock, twenty heavy rounds."""
    g = Gun("rifle_tricera")
    g.ext([(-0.086, 0.004), (-0.086, 0.052), (-0.070, 0.062), (0.170, 0.062), (0.180, 0.052), (0.180, 0.000), (0.086, -0.004), (0.020, 0.000)], 0.034, "metal", 0.003)
    g.grip("walnut", 0.0, 0.0, 0.098, 0.044, 0.030, 0.031, False)
    g.guard(0.020, 0.082, 0.000, 0.032, "metal")
    g.ext([(0.182, 0.004), (0.180, 0.052), (0.360, 0.050), (0.366, 0.014), (0.340, 0.004)], 0.040, "walnut", 0.008)
    for i in range(5):
        g.box(0.206 + i * 0.028, 0.222 + i * 0.028, 0.036, 0.044, 0.0415, "metal", 0.002)
    g.bar(0.0085, 0.180, 0.450, 0.058, "metal")
    g.bar(0.0095, 0.360, 0.590, 0.034, "metal")
    g.brake(0.590, 0.660, 0.034, 0.0120, slots=4)
    g.ext([(0.438, 0.026), (0.440, 0.082), (0.462, 0.082), (0.466, 0.026)], 0.018, "metal", 0.002)
    g.mag(0.098, 0.168, 0.004, 0.120, 0.028, ribs=2, lean=0.010)
    g.ext([(-0.086, 0.050), (-0.086, 0.006), (-0.130, -0.002), (-0.300, -0.066), (-0.316, -0.060), (-0.316, 0.036), (-0.306, 0.044)], 0.038, "walnut", 0.009)
    g.box(-0.324, -0.312, -0.066, 0.040, 0.036, "polymer", 0.003)
    for i in range(4):
        g.bar(0.0205, -0.215 - i * 0.011, -0.207 - i * 0.011, -0.002, "grip_wrap", seg=10)
    g.box(0.140, 0.166, 0.044, 0.054, 0.014, "steel", 0.002, "action", x=-0.022)
    g.part("body").tube([(0, 0.060, 0.064), (0, 0.070, 0.092), (0, 0.140, 0.092), (0, 0.150, 0.064)], 0.0040, "steel", 6, 0.2)
    g.box(-0.066, -0.034, 0.058, 0.077, 0.018, "metal", 0.003)
    g.irons(0.452, -0.050, 0.076, 0.018, "ring", hood=True)
    g.mark("eject", (0.019, 0.070, 0.050))
    g.mark("foregrip", (0, 0.270, 0.002))
    return g


# ----------------------------------------------------------------- snipers ----
def bipod(g, y, z, length=0.20, mat="metal"):
    g.box(y - 0.012, y + 0.012, z - 0.012, z + 0.004, 0.034, mat, 0.002)
    for s in (-1, 1):
        g.part("body").tube([(s * 0.014, y, z - 0.004), (s * 0.018, y + length * 0.55, z - 0.010), (s * 0.018, y + length, z - 0.012)], [0.0062, 0.0050, 0.0060], mat, 6, 0.2)


@gun
def sniper_longneck():
    """AWM-pattern magnum bolt gun: thumbhole stock, fluted barrel, huge scope."""
    g = Gun("sniper_longneck")
    g.ext([(-0.350, 0.040), (-0.356, -0.070), (-0.340, -0.078), (-0.230, -0.074), (-0.150, -0.050), (-0.080, -0.034), (-0.060, -0.080), (-0.044, -0.098), (-0.010, -0.092), (0.006, -0.040), (0.016, -0.008), (0.070, -0.012), (0.090, -0.020), (0.330, -0.008), (0.360, 0.008), (0.360, 0.026), (-0.040, 0.026), (-0.080, 0.014), (-0.130, 0.018), (-0.170, 0.050), (-0.330, 0.056)], 0.046, "olive", 0.009)
    g.box(-0.366, -0.350, -0.072, 0.046, 0.044, "polymer", 0.005)
    g.box(-0.300, -0.190, 0.052, 0.070, 0.036, "polymer", 0.006)
    g.guard(0.020, 0.078, -0.010, 0.030, "metal")
    g.box(-0.066, 0.170, 0.022, 0.056, 0.034, "metal", 0.005)
    g.rail(-0.050, 0.160, 0.055)
    g.bar(0.0135, 0.165, 0.420, 0.038, "metal", r2=0.0115, seg=10)
    g.bar(0.0115, 0.420, 0.760, 0.038, "metal", r2=0.0100, seg=10)
    g.brake(0.760, 0.840, 0.038, 0.0170, slots=3)
    g.scope(-0.090, 0.250, 0.098, 0.0160, 0.0300, 0.0225, mounts=(0.010, 0.120))
    g.mag(0.090, 0.160, -0.014, 0.060, 0.030, ribs=1)
    g.bar(0.0085, -0.110, -0.040, 0.040, "steel", part="action")
    g.part("action").tube([(0.010, -0.052, 0.040), (0.040, -0.050, 0.022), (0.054, -0.052, 0.006)], 0.0048, "steel", 7, 0.2)
    g.part("action").ball((0.020, 0.020, 0.020), (0.057, -0.052, 0.002), "polymer", 1)
    bipod(g, 0.340, -0.004, 0.22)
    g.mark("eject", (0.019, 0.060, 0.046))
    g.mark("foregrip", (0, 0.240, -0.018))
    return g


@gun
def sniper_skimmer():
    """Scout-pattern light bolt rifle: skeleton walnut stock and a pencil barrel."""
    g = Gun("sniper_skimmer")
    g.ext([(-0.312, 0.036), (-0.318, -0.062), (-0.302, -0.070), (-0.200, -0.040), (-0.110, -0.024), (-0.052, -0.050), (-0.040, -0.062), (-0.014, -0.056), (0.008, -0.012), (0.080, -0.010), (0.300, 0.000), (0.330, 0.014), (0.330, 0.024), (-0.040, 0.026), (-0.080, 0.016), (-0.130, 0.030)], 0.038, "walnut", 0.008)
    g.box(-0.256, -0.150, -0.022, 0.006, 0.0388, "polymer", 0.008)
    g.box(-0.326, -0.312, -0.066, 0.036, 0.036, "polymer", 0.004)
    g.guard(0.018, 0.074, -0.008, 0.028, "metal")
    g.box(-0.052, 0.140, 0.022, 0.048, 0.028, "metal", 0.006)
    g.bar(0.0100, 0.136, 0.640, 0.036, "metal", r2=0.0075)
    g.bar(0.0095, 0.636, 0.660, 0.036, "metal")
    g.scope(-0.080, 0.200, 0.084, 0.0130, 0.0230, 0.0195, mounts=(0.000, 0.098))
    g.mag(0.084, 0.142, -0.006, 0.050, 0.024, ribs=1, mat="polymer")
    g.bar(0.0075, -0.098, -0.036, 0.036, "steel", part="action")
    g.part("action").tube([(0.008, -0.046, 0.036), (0.034, -0.044, 0.020), (0.046, -0.046, 0.004)], 0.0042, "steel", 7, 0.2)
    g.part("action").ball((0.017, 0.017, 0.017), (0.048, -0.046, 0.001), "steel", 1)
    g.mark("muzzle", (0, 0.662, 0.036))
    g.mark("eject", (0.016, 0.056, 0.042))
    g.mark("foregrip", (0, 0.220, -0.006))
    return g


@gun
def sniper_horizon():
    """Dragunov-pattern marksman rifle: skeleton birch stock, slab magazine, PSO-style scope."""
    g = Gun("sniper_horizon")
    g.ext([(-0.090, 0.004), (-0.092, 0.040), (-0.074, 0.056), (0.150, 0.058), (0.176, 0.044), (0.180, 0.004)], 0.032, "parkerized", 0.004)
    g.ext([(-0.088, 0.038), (-0.090, 0.006), (-0.040, -0.004), (-0.028, -0.086), (-0.062, -0.094), (-0.086, -0.040), (-0.180, -0.064), (-0.320, -0.092), (-0.332, -0.084), (-0.330, 0.024), (-0.318, 0.030)], 0.034, "birch", 0.008)
    g.box(-0.290, -0.130, -0.034, 0.004, 0.0350, "parkerized", 0.010)
    g.box(-0.270, -0.160, 0.026, 0.044, 0.032, "grip_wrap", 0.006)
    g.guard(-0.010, 0.070, 0.004, 0.032, "parkerized")
    g.ext([(0.180, 0.006), (0.180, 0.060), (0.400, 0.054), (0.410, 0.014), (0.390, 0.006)], 0.042, "birch", 0.009)
    for i in range(5):
        g.box(0.214 + i * 0.034, 0.236 + i * 0.034, 0.028, 0.038, 0.0435, "parkerized", 0.003)
    g.bar(0.0090, 0.400, 0.500, 0.052, "parkerized")
    g.bar(0.0085, 0.400, 0.740, 0.030, "parkerized")
    g.brake(0.740, 0.800, 0.030, 0.0115, slots=4)
    g.ext([(0.690, 0.022), (0.694, 0.062), (0.710, 0.062), (0.714, 0.022)], 0.014, "parkerized", 0.002)
    g.scope(-0.070, 0.190, 0.106, 0.0140, 0.0220, 0.0195, mounts=(0.020, 0.080))
    g.ext([(0.010, 0.052), (0.014, 0.092), (0.086, 0.092), (0.092, 0.052)], 0.010, "parkerized", 0.002)
    g.mag(0.088, 0.160, 0.006, 0.105, 0.028, curve=0.012, ribs=3)
    g.box(0.020, 0.092, 0.042, 0.054, 0.006, "steel", 0.001, "action", x=0.0155)
    g.part("action").cyl(0.0048, 0.028, (0.028, 0.084, 0.048), "steel", "x", seg=8)
    g.mark("eject", (0.018, 0.060, 0.048))
    g.mark("foregrip", (0, 0.300, 0.004))
    return g


@gun
def sniper_quetzal():
    """Barrett-pattern .50: ribbed receiver tube, arrowhead brake, built-in bipod."""
    g = Gun("sniper_quetzal")
    g.ext([(-0.300, 0.006), (-0.300, 0.050), (-0.280, 0.062), (0.310, 0.062), (0.318, 0.050), (0.318, 0.004), (0.200, -0.004), (-0.280, -0.004)], 0.042, "tan", 0.005)
    for i in range(9):
        g.box(0.196 + i * 0.013, 0.202 + i * 0.013, 0.010, 0.054, 0.0435, "metal", 0)
    g.rail(-0.130, 0.290, 0.061)
    g.grip("polymer", 0.0, -0.004, 0.100, 0.048, 0.026, 0.033)
    g.guard(0.022, 0.084, -0.004, 0.034, "metal")
    g.box(-0.326, -0.300, -0.044, 0.062, 0.044, "grip_wrap", 0.008)
    g.ext([(-0.290, -0.002), (-0.200, -0.002), (-0.220, -0.060), (-0.262, -0.064)], 0.020, "tan", 0.004)
    g.bar(0.0160, 0.316, 0.420, 0.032, "metal")
    g.bar(0.0125, 0.420, 0.800, 0.032, "metal", seg=10)
    g.ext([(0.796, 0.018), (0.796, 0.046), (0.850, 0.050), (0.866, 0.044), (0.882, 0.050), (0.900, 0.040), (0.900, 0.024), (0.882, 0.014), (0.866, 0.020), (0.850, 0.014)], 0.054, "metal", 0.004)
    g.scope(-0.110, 0.230, 0.110, 0.0160, 0.0300, 0.0225, mounts=(-0.010, 0.110))
    g.mag(0.096, 0.180, -0.002, 0.120, 0.036, ribs=3, lean=0.004)
    g.box(0.060, 0.084, 0.030, 0.046, 0.022, "steel", 0.002, "action", x=0.026)
    bipod(g, 0.300, -0.004, 0.24)
    g.mark("muzzle", (0, 0.902, 0.032))
    g.mark("eject", (0.022, 0.110, 0.040))
    g.mark("foregrip", (0, 0.220, -0.010))
    return g


# ---------------------------------------------------------------- shotguns ----
@gun
def shotgun_maw():
    """870-pattern pump: walnut stock and a bone-inlaid sliding fore-end."""
    g = Gun("shotgun_maw")
    g.ext([(-0.070, 0.006), (-0.076, 0.030), (-0.050, 0.054), (0.140, 0.054), (0.150, 0.046), (0.150, 0.004), (0.020, -0.006)], 0.036, "metal", 0.005)
    g.guard(0.014, 0.072, -0.004, 0.030, "metal")
    g.ext([(-0.066, 0.034), (-0.062, 0.004), (-0.030, -0.018), (-0.044, -0.056), (-0.070, -0.052), (-0.110, -0.030), (-0.300, -0.086), (-0.316, -0.080), (-0.314, 0.020), (-0.302, 0.028), (-0.140, 0.026)], 0.036, "walnut", 0.009)
    g.box(-0.326, -0.312, -0.084, 0.024, 0.036, "polymer", 0.004)
    g.bar(0.0125, 0.146, 0.560, 0.040, "metal", seg=14)
    g.bar(0.0130, 0.146, 0.480, 0.013, "metal", seg=14)
    g.box(0.470, 0.488, 0.006, 0.050, 0.016, "metal", 0.002)
    pump = g.part("action")
    pump.cyl(0.0215, 0.150, (0, 0.285, 0.013), "walnut", "y", seg=14, bevel=0.004)
    for i in range(7):
        pump.cyl(0.0230, 0.007, (0, 0.226 + i * 0.0195, 0.013), "bone", "y", seg=14)
    for i in range(4):
        g.part("body").cyl(0.0085, 0.052, (0.024, 0.002 + i * 0.022, 0.026), "brass" if i % 2 else "grip_wrap", "z", seg=8)
    g.box(-0.012, 0.082, 0.016, 0.034, 0.004, "polymer", 0.001, x=0.019)
    g.box(0.540, 0.546, 0.052, 0.061, 0.004, "brass", 0)
    for s in (-1, 1):
        g.box(-0.034, -0.026, 0.053, 0.061, 0.005, "metal", 0, x=s * 0.006)
    g.mark("sight", (0, -0.030, 0.0610))
    g.mark("muzzle", (0, 0.562, 0.040))
    g.mark("eject", (0.019, 0.070, 0.040))
    g.mark("foregrip", (0, 0.285, -0.008))
    return g


@gun
def shotgun_fang():
    """Sawn-off side-by-side: two barrels, two hammers, no stock to speak of."""
    g = Gun("shotgun_fang")
    for s in (-1, 1):
        g.bar(0.0130, 0.060, 0.370, 0.032, "metal", x=s * 0.0140, seg=14)
        g.ring(0.0138, 0.360, 0.373, 0.032, 0.0035, "steel", x=s * 0.0140)
        g.ext([(-0.034, 0.034), (-0.052, 0.056), (-0.046, 0.062), (-0.022, 0.044)], 0.007, "steel", 0.001, x=s * 0.0125)
    g.box(0.060, 0.366, 0.040, 0.048, 0.008, "metal", 0.001)
    g.ext([(-0.040, 0.004), (-0.044, 0.034), (-0.024, 0.048), (0.064, 0.050), (0.066, 0.006), (0.020, 0.000)], 0.044, "steel", 0.004)
    g.ext([(0.066, 0.008), (0.066, 0.026), (0.236, 0.022), (0.250, 0.012), (0.232, 0.002), (0.090, 0.000)], 0.044, "walnut", 0.007)
    g.ext([(0.016, 0.004), (-0.006, -0.030), (-0.050, -0.094), (-0.078, -0.108), (-0.100, -0.092), (-0.090, -0.050), (-0.060, -0.006), (-0.038, 0.034)], 0.034, "walnut", 0.010)
    for i in range(4):
        g.box(-0.074 + i * 0.012, -0.066 + i * 0.012, -0.066 + i * 0.013, -0.056 + i * 0.013, 0.0365, "bone", 0.002)
    g.guard(0.018, 0.076, 0.002, 0.032, "steel")
    for s in (-1, 1):
        g.part("mag").cyl(0.0105, 0.050, (s * 0.0140, 0.068, 0.032), "brass", "y", seg=10)
    g.box(-0.010, 0.018, 0.048, 0.054, 0.012, "steel", 0.002, "action")
    g.part("body").ball((0.006, 0.006, 0.006), (0, 0.356, 0.051), "brass", 1)
    g.mark("sight", (0, -0.020, 0.0580))
    g.mark("muzzle", (0, 0.376, 0.032))
    g.mark("eject", (0, 0.050, 0.050))
    g.mark("foregrip", (0, 0.160, 0.000))
    return g


@gun
def shotgun_stampede():
    """SPAS/M4 Super-pattern combat auto: vented heat shield and a folding stock."""
    g = Gun("shotgun_stampede")
    g.ext([(-0.080, 0.002), (-0.086, 0.040), (-0.060, 0.058), (0.160, 0.058), (0.166, 0.004), (0.020, -0.004)], 0.040, "metal", 0.004)
    g.grip("polymer", 0.0, -0.002, 0.098, 0.046, 0.028, 0.032)
    g.guard(0.020, 0.080, -0.004, 0.034, "metal")
    g.bar(0.0125, 0.160, 0.530, 0.042, "metal", seg=14)
    g.bar(0.0135, 0.160, 0.500, 0.012, "metal", seg=14)
    g.ext([(0.166, 0.034), (0.166, 0.064), (0.420, 0.064), (0.424, 0.034)], 0.034, "metal", 0.008)
    for i in range(8):
        g.box(0.182 + i * 0.029, 0.198 + i * 0.029, 0.044, 0.0650, 0.0355, "polymer", 0.003)
    g.ext([(0.176, 0.030), (0.174, -0.006), (0.330, -0.008), (0.344, 0.004), (0.340, 0.030)], 0.044, "polymer", 0.009)
    for i in range(6):
        g.box(0.192 + i * 0.022, 0.198 + i * 0.022, -0.006, 0.026, 0.0460, "polymer", 0.001)
    g.brake(0.528, 0.562, 0.042, 0.0170, slots=2)
    for s in (-1, 1):
        g.part("body").tube([(s * 0.020, -0.074, 0.044), (s * 0.018, -0.180, 0.044), (s * 0.016, -0.284, 0.030)], 0.0048, "steel", 6, 0.2)
    g.ext([(-0.278, 0.048), (-0.292, 0.044), (-0.298, -0.060), (-0.284, -0.064)], 0.040, "metal", 0.004)
    g.box(0.060, 0.084, 0.026, 0.040, 0.020, "steel", 0.002, "action", x=0.026)
    g.rail(-0.050, 0.150, 0.057)
    g.irons(0.516, -0.030, 0.066, 0.014, "ring")
    g.mark("eject", (0.021, 0.080, 0.040))
    g.mark("foregrip", (0, 0.260, -0.008))
    return g


# -------------------------------------------------------------------- LMGs ----
@gun
def lmg_thunder():
    """M249-pattern light machine gun: soft ammo pouch, heat shield, bipod."""
    g = Gun("lmg_thunder")
    g.ext([(-0.090, 0.000), (-0.094, 0.050), (0.200, 0.054), (0.210, 0.004), (0.100, -0.010)], 0.046, "metal", 0.004)
    g.ext([(-0.050, 0.050), (-0.040, 0.078), (0.150, 0.080), (0.166, 0.054)], 0.042, "metal", 0.006)
    g.rail(-0.030, 0.140, 0.079)
    g.grip("polymer", 0.0, 0.000, 0.098, 0.046, 0.030, 0.032)
    g.guard(0.020, 0.080, -0.002, 0.034, "metal")
    g.ext([(0.206, 0.012), (0.206, 0.060), (0.380, 0.056), (0.386, 0.020), (0.360, 0.004), (0.230, 0.002)], 0.050, "polymer", 0.009)
    g.bar(0.0110, 0.380, 0.640, 0.040, "metal")
    for i in range(6):
        g.ring(0.0165, 0.400 + i * 0.026, 0.412 + i * 0.026, 0.040, 0.004, "metal")
    g.bar(0.0085, 0.380, 0.520, 0.014, "metal")
    g.brake(0.640, 0.690, 0.040, 0.0130, slots=4)
    g.part("body").tube(smooth_path([(0, 0.240, 0.062), (0.004, 0.262, 0.100), (0.004, 0.330, 0.104), (0, 0.360, 0.062)]), 0.0060, "polymer", 8, 0.2)
    m = g.part("mag")
    m.box((0.092, 0.120, 0.115), (-0.010, 0.120, -0.070), "olive", 0.014, segments=2)
    m.box((0.096, 0.030, 0.118), (-0.010, 0.120, -0.070), "grip_wrap", 0.006)
    for i in range(6):
        a = i / 5
        m.cyl(0.0052, 0.052, (-0.046 + 0.018 * a, 0.120, -0.010 + 0.062 * a), "brass", "y", seg=7)
    g.ext([(-0.092, 0.046), (-0.092, 0.010), (-0.170, -0.006), (-0.270, -0.070), (-0.312, -0.076), (-0.316, 0.050), (-0.300, 0.056)], 0.042, "polymer", 0.008)
    g.box(-0.326, -0.312, -0.076, 0.052, 0.040, "polymer", 0.004)
    g.box(0.050, 0.076, 0.020, 0.034, 0.020, "steel", 0.002, "action", x=0.030)
    bipod(g, 0.390, 0.006, 0.20)
    g.dot(0.050, 0.0875)
    g.mark("eject", (0.024, 0.090, 0.010))
    g.mark("foregrip", (0, 0.290, 0.000))
    return g


@gun
def lmg_brachio():
    """M60-pattern general-purpose machine gun: fat fore-end, long belt, carry handle."""
    g = Gun("lmg_brachio")
    g.ext([(-0.110, -0.002), (-0.112, 0.052), (0.180, 0.056), (0.190, 0.000), (0.100, -0.012)], 0.052, "parkerized", 0.004)
    g.ext([(-0.060, 0.052), (-0.050, 0.086), (0.150, 0.088), (0.176, 0.056)], 0.050, "parkerized", 0.007)
    g.grip("polymer", 0.0, -0.004, 0.100, 0.048, 0.026, 0.033)
    g.guard(0.022, 0.086, -0.006, 0.036, "parkerized")
    g.ext([(0.186, -0.012), (0.186, 0.060), (0.400, 0.052), (0.412, 0.024), (0.396, -0.006), (0.300, -0.016)], 0.062, "olive", 0.014)
    for i in range(6):
        g.box(0.206 + i * 0.030, 0.222 + i * 0.030, 0.026, 0.038, 0.0635, "parkerized", 0.003)
    g.bar(0.0130, 0.405, 0.700, 0.040, "parkerized")
    g.bar(0.0115, 0.405, 0.600, 0.012, "parkerized")
    g.ext([(0.590, 0.002), (0.590, 0.050), (0.612, 0.050), (0.612, 0.002)], 0.024, "parkerized", 0.003)
    g.brake(0.700, 0.760, 0.040, 0.0155, slots=4)
    g.ext([(-0.110, 0.050), (-0.110, 0.002), (-0.180, -0.012), (-0.330, -0.060), (-0.344, -0.054), (-0.344, 0.052), (-0.330, 0.058)], 0.046, "olive", 0.010)
    g.box(-0.354, -0.340, -0.058, 0.056, 0.044, "polymer", 0.004)
    g.part("body").tube(smooth_path([(0.026, 0.420, 0.052), (0.040, 0.440, 0.090), (0.040, 0.520, 0.094), (0.026, 0.540, 0.052)]), 0.0065, "polymer", 8, 0.2)
    m = g.part("mag")
    m.box((0.070, 0.110, 0.130), (-0.066, 0.100, -0.075), "olive", 0.008)
    m.box((0.074, 0.114, 0.012), (-0.066, 0.100, -0.014), "parkerized", 0.003)
    for i in range(11):
        t = i / 10
        m.cyl(0.0062, 0.062, (-0.066 + 0.050 * t, 0.100, -0.010 + 0.076 * math.sin(t * 1.9)), "brass", "y", seg=7)
    g.box(0.070, 0.098, 0.018, 0.034, 0.022, "steel", 0.002, "action", x=0.034)
    bipod(g, 0.600, 0.004, 0.16, "parkerized")
    g.irons(0.690, -0.030, 0.090, 0.020, "notch", "parkerized")
    g.mark("eject", (0.027, 0.080, 0.012))
    g.mark("foregrip", (0, 0.290, -0.016))
    return g


# ------------------------------------------------------------------- gear ----
@gun
def frag_egg():
    """The grenade: a leathery egg in a rope net with a bone pin."""
    g = Gun("frag_egg")
    m = g.part("body")
    m.ball((0.074, 0.074, 0.100), (0, 0, 0), "eggshell", 3)
    for i in range(5):
        a = math.tau * i / 5
        m.tube(smooth_path([(math.cos(a + t * 1.1) * 0.0385 * math.sin(math.pi * (0.10 + 0.8 * t)) ** 0.8, math.sin(a + t * 1.1) * 0.0385 * math.sin(math.pi * (0.10 + 0.8 * t)) ** 0.8, 0.050 - 0.100 * t) for t in (0, .25, .5, .75, 1)], 2), 0.0028, "rope", 5, 0.05)
    m.cyl(0.012, 0.022, (0, 0, 0.056), "metal", "z", seg=10)
    m.tube([(0, 0, 0.064), (0, 0.022, 0.058), (0, 0.040, 0.030), (0, 0.044, 0.000)], 0.0035, "steel", 6, 0.1)
    m.tube([(-0.024, 0, 0.062), (0.024, 0, 0.062)], [0.005, 0.0015], "bone", 6, 0.1)
    for n in ("muzzle", "eject", "sight", "foregrip"):
        g.mark(n, (0, 0, 0))
    return g


@gun
def amber_charge():
    """The bomb: amber cells lashed to a relic battery with a blinking lens."""
    g = Gun("amber_charge")
    m = g.part("body")
    m.box((0.42, 0.28, 0.07), (0, 0, 0.035), "metal", 0.010)
    m.box((0.36, 0.22, 0.03), (0, 0, 0.080), "polymer", 0.006)
    for x in (-0.13, 0.0, 0.13):
        m.cyl(0.046, 0.20, (x, -0.01, 0.125), "amber", "y", seg=8, bevel=0.008)
        for y in (-0.10, 0.08):
            m.cyl(0.050, 0.022, (x, y, 0.125), "metal", "y", seg=12)
    for y in (-0.045, 0.030):
        m.tube([(-0.215, y, 0.02), (-0.205, y, 0.14), (-0.13, y, 0.182), (0, y, 0.182), (0.13, y, 0.182), (0.205, y, 0.14), (0.215, y, 0.02)], 0.011, "rope", 7, 0.1)
    m.box((0.12, 0.06, 0.045), (0.11, 0.125, 0.085), "polymer", 0.006)
    m.tube(smooth_path([(-0.13, 0.11, 0.13), (-0.08, 0.15, 0.16), (0.02, 0.15, 0.13), (0.07, 0.13, 0.10)]), 0.006, "brass", 6, 0.1)
    for n in ("muzzle", "eject", "sight", "foregrip"):
        g.mark(n, (0.11, 0.125, 0.12))
    return g


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for name, fn in REG.items():
        if ONLY and name not in ONLY:
            continue
        reset()
        fn().export()
