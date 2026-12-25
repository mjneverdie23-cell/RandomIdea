"""Photographic render of the Sculta-built knight, using Blender's Cycles.

All geometry comes from the .glb files Sculta exports. This script only adds
lights, a camera and surface materials (weave, leather grain, worn steel), which
Sculta's own renderer does not have.

  python render.py --out out/hero.png --cam hero file.glb [file.glb ...]
"""
import argparse, math, sys
import bpy
from mathutils import Vector

CAMS = {  # eye, target (metres, Z up, knight faces -Y), focal length, aspect
    "hero":   ((-0.75, -4.8, 1.30), (0.03, 0.0, 0.885), 73, (4, 5)),
    "front":  ((0.0, -5.2, 1.05), (0.03, 0.0, 0.885), 78, (4, 5)),
    "left":   ((4.6, -2.2, 1.25), (0.05, 0.0, 0.885), 73, (4, 5)),
    "right":  ((-5.0, -0.9, 1.25), (0.0, 0.0, 0.885), 73, (4, 5)),
    "back":   ((1.6, 4.8, 1.35), (0.0, 0.0, 0.885), 73, (4, 5)),
    "helm":   ((-0.75, -1.75, 1.72), (0.0, 0.0, 1.62), 85, (1, 1)),
    "hand":   ((-0.95, -1.75, 1.35), (-0.17, -0.25, 1.02), 95, (1, 1)),
    "feet":   ((-0.35, -1.7, 0.55), (-0.02, -0.12, 0.12), 80, (5, 4)),
    "chest":  ((-0.6, -2.2, 1.45), (0.0, 0.0, 1.28), 85, (1, 1)),
    "fist":   ((-0.30, -1.15, 1.12), (-0.15, -0.31, 0.97), 90, (1, 1)),
    "buckle": ((-0.25, -1.3, 1.15), (-0.01, -0.14, 1.02), 90, (1, 1)),
    "grip":   ((-0.45, -0.95, 1.62), (0.17, -0.13, 1.12), 58, (1, 1)),
    "heel":   ((2.0, 0.25, 0.30), (0.05, -0.05, 0.10), 75, (5, 4)),
    "hip":    ((2.7, -1.1, 0.95), (0.20, 0.0, 0.72), 60, (4, 5)),
    "test":   ((1.3, -2.0, 0.9), (0.25, 0, 0.18), 50, (4, 3)),
}

ap = argparse.ArgumentParser()
ap.add_argument("glb", nargs="+")
ap.add_argument("--out", required=True)
ap.add_argument("--cam", default="hero", choices=CAMS)
ap.add_argument("--px", type=int, default=900, help="long side in pixels")
ap.add_argument("--spp", type=int, default=48)
ap.add_argument("--clay", action="store_true", help="one grey material, to judge form")
a = ap.parse_args()

bpy.ops.wm.read_factory_settings(use_empty=True)
for g in a.glb:
    bpy.ops.import_scene.gltf(filepath=g)
sc = bpy.context.scene

# ---------------------------------------------------------------- materials
class Net:
    """Small helper for wiring shader nodes."""
    def __init__(self, mat):
        mat.use_nodes = True
        self.t = mat.node_tree
        self.t.nodes.clear()
        self.out = self.n("ShaderNodeOutputMaterial")
        self.b = self.n("ShaderNodeBsdfPrincipled")
        self.t.links.new(self.b.outputs[0], self.out.inputs[0])
        self.co = self.n("ShaderNodeNewGeometry").outputs["Position"]
    def n(self, kind, **kw):
        nd = self.t.nodes.new(kind)
        for k, v in kw.items(): setattr(nd, k, v)
        return nd
    def link(self, src, node, sock):
        self.t.links.new(src, node.inputs[sock]); return node
    def noise(self, scale, detail=6, rough=0.6, dist=0.0):
        nd = self.n("ShaderNodeTexNoise")
        nd.inputs["Scale"].default_value = scale
        nd.inputs["Detail"].default_value = detail
        nd.inputs["Roughness"].default_value = rough
        nd.inputs["Distortion"].default_value = dist
        self.link(self.co, nd, "Vector")
        return nd.outputs[0]
    def ramp(self, src, stops):
        nd = self.n("ShaderNodeValToRGB"); e = nd.color_ramp.elements
        while len(e) < len(stops): e.new(0.5)
        for el, (p, c) in zip(e, stops):
            el.position = p; el.color = (c, c, c, 1) if isinstance(c, (int, float)) else (*c, 1)
        self.link(src, nd, 0); return nd.outputs[0]
    def mix(self, fac, c1, c2, mode="MIX"):
        nd = self.n("ShaderNodeMix", data_type="RGBA", blend_type=mode)
        for s, v in ((0, fac), (6, c1), (7, c2)):
            if isinstance(v, bpy.types.NodeSocket): self.t.links.new(v, nd.inputs[s])
            elif isinstance(v, tuple): nd.inputs[s].default_value = (*v, 1)
            else: nd.inputs[s].default_value = v
        return nd.outputs[2]
    def math(self, op, x, y=0.0):
        nd = self.n("ShaderNodeMath", operation=op)
        for i, v in enumerate((x, y)):
            if isinstance(v, bpy.types.NodeSocket): self.t.links.new(v, nd.inputs[i])
            else: nd.inputs[i].default_value = v
        return nd.outputs[0]
    def bump(self, h, strength, dist, prev=None):
        nd = self.n("ShaderNodeBump")
        nd.inputs["Strength"].default_value = strength
        nd.inputs["Distance"].default_value = dist
        self.link(h, nd, "Height")
        if prev is not None: self.link(prev, nd, "Normal")
        return nd.outputs[0]
    def height(self):
        s = self.n("ShaderNodeSeparateXYZ"); self.link(self.co, s, 0); return s.outputs[2]
    def pointy(self):
        return self.n("ShaderNodeNewGeometry").outputs["Pointiness"]

def cloth(m, base, dirt=(0.16, 0.115, 0.07), weave=1.0, mud=True):
    n = Net(m)
    col = n.mix(n.ramp(n.noise(7, 8), [(0.35, 0.0), (0.72, 0.9)]), base, tuple(c * 0.66 for c in base))
    col = n.mix(n.ramp(n.pointy(), [(0.42, 0.75), (0.5, 0.0)]), col, tuple(c * 0.5 for c in base))
    if mud:  # travel dirt climbing from the hem, with a ragged edge
        h = n.math("ADD", n.height(), n.math("MULTIPLY", n.noise(9, 8, 0.7), -0.55))
        col = n.mix(n.ramp(h, [(0.0, 0.62), (0.40, 0.0)]), col, dirt)
    n.t.links.new(col, n.b.inputs["Base Color"])
    n.b.inputs["Roughness"].default_value = 0.93
    n.b.inputs["Sheen Weight"].default_value = 0.12
    n.b.inputs["Sheen Roughness"].default_value = 0.5
    s = n.n("ShaderNodeSeparateXYZ"); n.link(n.co, s, 0)
    th = 2 * math.pi / 0.0021
    warp = n.math("SINE", n.math("MULTIPLY", n.math("ADD", s.outputs[0], s.outputs[1]), th))
    weft = n.math("SINE", n.math("MULTIPLY", s.outputs[2], th))
    w = n.bump(n.math("MULTIPLY", warp, weft), 0.35 * weave, 0.0004)
    w = n.bump(n.noise(230, 4), 0.35, 0.0006, w)
    w = n.bump(n.noise(20, 5, 0.55, 0.9), 0.6, 0.012, w)
    w = n.bump(n.noise(6.5, 4, 0.5, 1.4), 0.5, 0.03, w)
    n.t.links.new(w, n.b.inputs["Normal"])

def steel(m, base=(0.36, 0.36, 0.37), rough=0.38, rust=0.5, scratch=1.0):
    n = Net(m)
    big = n.noise(11, 9, 0.65)
    col = n.mix(n.ramp(big, [(0.36, 0.0), (0.66, 0.9)]), base, tuple(c * 0.42 for c in base))
    rm = n.ramp(n.noise(38, 10, 0.72), [(0.53, 0.0), (0.70, rust)])
    col = n.mix(rm, col, (0.11, 0.050, 0.022))
    n.t.links.new(col, n.b.inputs["Base Color"])
    n.t.links.new(n.math("SUBTRACT", 1.0, n.math("MULTIPLY", rm, 0.8)), n.b.inputs["Metallic"])
    r = n.math("ADD", rough - 0.1, n.math("MULTIPLY", n.noise(26, 9, 0.7), 0.3))
    n.t.links.new(n.math("ADD", r, n.math("MULTIPLY", rm, 0.5)), n.b.inputs["Roughness"])
    b = n.bump(n.noise(16, 3, 0.4), 0.4, 0.005)
    b = n.bump(n.noise(320, 6, 0.75, 1.5), 0.10 * scratch, 0.0008, b)
    n.t.links.new(b, n.b.inputs["Normal"])

def leather(m, base=(0.045, 0.021, 0.010), rough=0.5):
    n = Net(m)
    col = n.mix(n.ramp(n.noise(22, 8), [(0.38, 0.0), (0.72, 0.8)]), base, tuple(min(1, c * 2.0) for c in base))
    col = n.mix(n.ramp(n.pointy(), [(0.5, 0.0), (0.6, 0.6)]), col, tuple(min(1, c * 2.8) for c in base))
    n.t.links.new(col, n.b.inputs["Base Color"])
    n.t.links.new(n.math("ADD", rough - 0.12, n.math("MULTIPLY", n.noise(60, 6), 0.3)), n.b.inputs["Roughness"])
    v = n.n("ShaderNodeTexVoronoi", feature="DISTANCE_TO_EDGE"); v.inputs["Scale"].default_value = 420
    n.link(n.co, v, "Vector")
    b = n.bump(v.outputs["Distance"], 0.25, 0.0006)
    b = n.bump(n.noise(55, 6, 0.6, 1.2), 0.4, 0.0018, b)
    n.t.links.new(b, n.b.inputs["Normal"])

def paint(m, base, chip=(0.30, 0.20, 0.11)):
    n = Net(m)
    col = n.mix(n.ramp(n.noise(8, 8), [(0.35, 0.0), (0.75, 0.6)]), base, tuple(c * 0.6 for c in base))
    col = n.mix(n.ramp(n.noise(30, 12, 0.78, 1.0), [(0.60, 0.0), (0.64, 0.95)]), col, chip)
    n.t.links.new(col, n.b.inputs["Base Color"])
    n.b.inputs["Roughness"].default_value = 0.6
    b = n.bump(n.noise(30, 12, 0.78, 1.0), 0.3, 0.0015)
    b = n.bump(n.noise(6, 3), 0.3, 0.01, b)
    n.t.links.new(b, n.b.inputs["Normal"])

def stone(m, base=(0.17, 0.155, 0.135)):
    n = Net(m)
    col = n.mix(n.ramp(n.noise(6, 10, 0.7), [(0.3, 0.0), (0.75, 1.0)]), tuple(c * 0.55 for c in base), tuple(c * 1.5 for c in base))
    col = n.mix(n.ramp(n.noise(3.1, 8, 0.7), [(0.58, 0.0), (0.72, 0.6)]), col, (0.05, 0.06, 0.028))
    n.t.links.new(col, n.b.inputs["Base Color"])
    n.b.inputs["Roughness"].default_value = 0.9
    b = n.bump(n.noise(14, 12, 0.72), 0.7, 0.012)
    b = n.bump(n.noise(120, 6, 0.7), 0.4, 0.002, b)
    n.t.links.new(b, n.b.inputs["Normal"])

def plain(m, c, rough=0.9):
    n = Net(m); n.b.inputs["Base Color"].default_value = (*c, 1); n.b.inputs["Roughness"].default_value = rough

RED, WHITE = (0.21, 0.010, 0.012), (0.56, 0.505, 0.405)
LOOK = {
    "wool_white": lambda m: cloth(m, WHITE), "wool_mantle": lambda m: cloth(m, (0.60, 0.545, 0.445)),
    "wool_red": lambda m: cloth(m, RED, weave=1.0),
    "mail": lambda m: steel(m, (0.36, 0.355, 0.35), 0.36, 0.55), "steel": lambda m: steel(m, rust=0.55),
    "blade": lambda m: steel(m, (0.56, 0.56, 0.57), 0.25, 0.18, 1.5),
    "brass": lambda m: steel(m, (0.46, 0.29, 0.10), 0.34, 0.25),
    "leather": leather, "leather_dark": lambda m: leather(m, (0.035, 0.018, 0.010)),
    "leather_glove": lambda m: leather(m, (0.075, 0.038, 0.019), 0.6),
    "paint_white": lambda m: paint(m, (0.62, 0.58, 0.49)), "paint_red": lambda m: paint(m, (0.27, 0.012, 0.012)),
    "wood": lambda m: leather(m, (0.12, 0.065, 0.03), 0.75), "padding": lambda m: plain(m, (0.035, 0.028, 0.02)),
    "dark": lambda m: plain(m, (0.004, 0.004, 0.004)), "stone": stone, "stone_bed": lambda m: stone(m, (0.06, 0.05, 0.04)),
    "cord": lambda m: cloth(m, (0.34, 0.24, 0.11), mud=False),
}
for m in bpy.data.materials:
    key = m.name.split(".")[0]
    if a.clay:
        plain(m, (0.42, 0.40, 0.38), 0.6)
    elif key in LOOK:
        LOOK[key](m)
    else:
        print("no look for material", m.name)

# ---------------------------------------------------------------- studio
# Seamless studio sweep: floor curving up into a wall, so there is no horizon line.
prof = [(-12, -0.10), (5.2, -0.10)] + [(5.2 + 2.5 * math.sin(t * math.pi / 32), 2.4 - 2.5 * math.cos(t * math.pi / 32)) for t in range(1, 17)] + [(7.7, 14)]
th = math.atan2(CAMS[a.cam][0][0], -CAMS[a.cam][0][1])  # the sweep always stands behind the knight as seen from the camera
vs = [(s * 14 * math.cos(th) - y * math.sin(th), s * 14 * math.sin(th) + y * math.cos(th), z) for y, z in prof for s in (-1, 1)]
me = bpy.data.meshes.new("sweep"); me.from_pydata(vs, [], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(prof) - 1)])
me.shade_smooth()
fl = bpy.data.objects.new("sweep", me); sc.collection.objects.link(fl); bpy.context.view_layer.objects.active = fl
fl = bpy.context.object; fm = bpy.data.materials.new("floor"); fl.data.materials.append(fm)
plain(fm, (0.07, 0.066, 0.062), 0.9)
def area(loc, tgt, size, watts, col):
    d = bpy.data.lights.new("a", "AREA"); d.energy = watts; d.size = size; d.color = col; d.spread = math.radians(95)
    o = bpy.data.objects.new("a", d); sc.collection.objects.link(o); o.location = loc
    o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
area((-3.4, -3.6, 3.9), (0, 0, 1.1), 1.5, 165, (1.0, 0.93, 0.84))   # key
area((4.2, -3.0, 1.9), (0, 0, 1.0), 3.0, 34, (0.72, 0.82, 1.0))     # fill
area((2.6, 3.8, 3.2), (0, 0, 1.2), 1.4, 190, (0.80, 0.88, 1.0))     # rim
area((-3.4, 3.0, 2.2), (0, 0, 1.1), 1.2, 75, (1.0, 0.86, 0.70))    # second rim
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
bg = w.node_tree.nodes["Background"]; bg.inputs[0].default_value = (0.055, 0.058, 0.066, 1); bg.inputs[1].default_value = 1.0

eye, tgt, lens, asp = CAMS[a.cam]
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam
cam.location = eye; cam.data.lens = lens; cam.data.sensor_width = 36
cam.rotation_euler = (Vector(tgt) - Vector(eye)).to_track_quat("-Z", "Y").to_euler()

r = sc.render
r.engine = "CYCLES"
k = a.px / max(asp)
r.resolution_x, r.resolution_y = int(asp[0] * k), int(asp[1] * k)
sc.cycles.device = "CPU"; sc.cycles.samples = a.spp; sc.cycles.use_denoising = True
sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.04
sc.cycles.max_bounces = 6
sc.view_settings.view_transform = "AgX"
try: sc.view_settings.look = "AgX - Medium High Contrast"
except TypeError: pass
sc.view_settings.exposure = 0.35
r.filepath = a.out if a.out.startswith("/") else __import__("os").path.abspath(a.out)
bpy.ops.render.render(write_still=True)
