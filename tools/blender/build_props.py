"""Builds the Jurassic map props and foliage.

    blender-python build_props.py <project>/assets/models [name ...]

Collidable props fill the exact size used in scripts/maps/jurassic_basin_map.gd, with
their base at the origin, so what a player sees is what stops a bullet.
"""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from kit import TAU, Model, Vector, arc, export, noise, reset, smooth_path, smooth_radii

OUT = Path(sys.argv[1])
ONLY = set(sys.argv[2:])
REG = {}


def prop(folder="props", **finish):
    def wrap(fn):
        REG[fn.__name__] = (folder, finish, fn)
        return fn
    return wrap


def rope(m, a, b, sag=0.0, r=0.035):
    m.tube(arc(a, b, -sag, 5), r, "rope", seg=6, uv_repeat=0.3)


def loop_rope(m, y, w, h, z0=0.0, r=0.04, pad=0.02):
    """A lashing around a box-shaped bundle, in the XZ plane at depth y."""
    x, z = w / 2 + pad, h + pad
    pts = [(-x, y, z0), (-x, y, z), (x, y, z), (x, y, z0)]
    for a, b in zip(pts, pts[1:]):
        m.tube([a, b], r, "rope", seg=6, uv_repeat=0.3)


# ------------------------------------------------------------------- cover ----
@prop(floor=True)
def boulder_large():
    m = Model("boulder_large", 2.0)
    m.rock((3, 3, 2.2), seed=3, tris=620, boxy=0.72)
    return m.rock((0.9, 0.8, 0.5), at=(1.15, 1.25, 0), seed=14, tris=90, detail=3)


@prop(floor=True)
def boulder_medium():
    return Model("boulder_medium", 2.0).rock((2.5, 2.5, 2.2), seed=8, tris=520, boxy=0.75)


@prop(floor=True)
def boulder_small():
    return Model("boulder_small", 2.0).rock((2, 2, 2), seed=21, tris=420, boxy=0.75)


@prop(floor=True)
def slab_low():
    m = Model("slab_low", 2.0)
    m.rock((3, 3, 0.62), seed=31, tris=260, boxy=0.9, flat_top=True)
    return m.rock((2.75, 2.7, 0.42), at=(0.05, -0.05, 0.58), seed=32, tris=240, boxy=0.92, flat_top=True)


def lashed_crate(name, w, d, h, seed):
    """Split-log crate tied with vine rope: the dinosaurs' own supply boxes."""
    m, rng = Model(name, 1.2), random.Random(seed)
    rows = max(3, round(h / 0.36))
    r = h / rows / 2
    for i in range(rows):
        z = r + i * 2 * r
        for side in (-1, 1):
            j = rng.uniform(-0.03, 0.03)
            m.tube([(side * (w / 2 - r), -d / 2 + 0.02, z), (side * (w / 2 - r), j, z), (side * (w / 2 - r), d / 2 - 0.02, z)], r * 1.02, "bark", 8, 0.9, noise_amp=0.10, seed=rng.random() * 9)
            m.tube([(-w / 2 + r * 1.7, side * (d / 2 - r), z), (0, side * (d / 2 - r) + j, z), (w / 2 - r * 1.7, side * (d / 2 - r), z)], r * 0.98, "bark", 8, 0.9, noise_amp=0.10, seed=rng.random() * 9)
    planks = max(5, round(w / 0.34))
    for i in range(planks):
        pw = (w - 0.12) / planks
        x = -w / 2 + 0.06 + pw * (i + 0.5)
        m.box((pw * 0.94, d - 0.1 - rng.uniform(0, 0.10), 0.09), (x, rng.uniform(-0.02, 0.02), h - 0.045 - rng.uniform(0, 0.012)), "wood", 0.016)
    for y in (-d * 0.3, d * 0.3):
        loop_rope(m, y, w, h, r=0.045)
    for sx in (-1, 1):
        for sy in (-1, 1):
            m.tube([(sx * (w / 2 - r * 0.4), sy * (d / 2 - r * 0.4), 0), (sx * (w / 2 - r * 0.4), sy * (d / 2 - r * 0.4), h - 0.02)], r * 0.75, "wood", 7, 0.8)
    return m


@prop(floor=True)
def crate_big():
    return lashed_crate("crate_big", 2.5, 2.5, 2.2, 5)


@prop(floor=True)
def crate_low():
    return lashed_crate("crate_low", 2.5, 2.5, 1.0, 6)


@prop(floor=True)
def log_low():
    """Fallen, half-buried trunk. Long axis is Y (Godot Z); 3 x 1 x 6 collider."""
    m = Model("log_low", 1.5)
    path = [(0.05 * math.sin(i), -3 + i, 0.18 + 0.03 * math.sin(i * 2)) for i in range(7)]
    m.tube(path, [1.36, 1.44, 1.42, 1.38, 1.40, 1.36, 1.30], "bark", 14, 1.6, noise_amp=0.10, flatten=0.56)
    for y, a, l in ((-1.6, 0.5, 0.5), (1.4, 2.6, 0.45), (0.2, 0.9, 0.35)):
        d = Vector((math.cos(a), 0.25, math.sin(a) * 0.55))
        b = Vector((d.x * 1.2, y, 0.25 + d.z * 0.8))
        m.tube([b, b + d * l], [0.16, 0.10], "bark", 7, 0.6)
    for i in range(6):
        a, y = random.Random(i).uniform(0.6, 2.5), -2.5 + i * 0.95
        m.ball((0.42, 0.36, 0.09), (math.cos(a) * 1.22, y, 0.22 + math.sin(a) * 0.72), "wood", 1, (0, math.degrees(math.pi / 2 - a) * 0.6, i * 40))
    return m


@prop(floor=True)
def log_pile():
    """6 x 4 footprint, 2.4 high: three trunks lashed into a wall."""
    m, rng = Model("log_pile", 1.5), random.Random(4)
    for y, z, r in ((-1.32, 0.66, 0.67), (0.0, 0.62, 0.62), (1.32, 0.66, 0.67), (-0.66, 1.72, 0.66), (0.68, 1.70, 0.68)):
        j = [rng.uniform(-0.03, 0.03) for _ in range(5)]
        m.tube([(-3 + 1.5 * i, y + j[i], z) for i in range(5)], [r, r * 0.97, r, r * 0.98, r * 0.95], "bark", 12, 1.6, noise_amp=0.09, seed=rng.random() * 20)
        for sx in (-1, 1):
            m.cyl(r * 0.86, 0.05, (sx * 2.99, y, z), "wood", axis="x", seg=12)
    for x in (-1.9, 1.9):
        pts = [(x, -2.02, 0.1), (x, -1.9, 1.1), (x, -1.1, 2.36), (x, 1.1, 2.40), (x, 1.92, 1.1), (x, 2.02, 0.1)]
        m.tube(pts, 0.06, "rope", 6, 0.3)
    return m


@prop(floor=True)
def palisade():
    """2 x 6 footprint, 2.6 high wall of sharpened trunks (long axis Y)."""
    m, rng = Model("palisade", 1.4), random.Random(11)
    for row, x in ((0, -0.52), (1, 0.50)):
        n = 9
        for i in range(n):
            y = -3 + 6 / n * (i + 0.5)
            r = 0.36 + rng.uniform(-0.02, 0.03)
            h = 2.6 - rng.uniform(0.0, 0.3) - (0.35 if row and i % 2 else 0)
            lean = rng.uniform(-0.05, 0.05)
            m.tube([(x, y, -0.05), (x + lean * 0.5, y, h * 0.5), (x + lean, y, h - 0.42), (x + lean, y, h)], [r * 1.06, r, r * 0.94, 0.05], "bark", 9, 1.2, noise_amp=0.10, seed=rng.random() * 30)
    for z in (0.75, 1.75):
        for x in (-0.93, 0.92):
            m.tube([(x, -2.95, z), (x, 0, z + 0.05), (x, 2.95, z)], 0.09, "wood", 7, 0.8)
        for y in (-2.2, 0, 2.2):
            m.tube([(-0.96, y, z), (-0.9, y + 0.1, z + 0.12), (0.9, y + 0.1, z + 0.12), (0.96, y, z)], 0.045, "rope", 6, 0.3)
    return m


@prop(floor=True)
def barricade():
    """4 x 2 footprint, 1.8 high: stacked logs behind crossed stakes (long axis X)."""
    m, rng = Model("barricade", 1.4), random.Random(9)
    for i, z in enumerate((0.38, 1.02, 1.52)):
        r = (0.40, 0.33, 0.26)[i]
        for y in ((-0.42, 0.42) if i == 0 else (0.0,)):
            m.tube([(-1.98, y, z), (0, y + rng.uniform(-0.05, 0.05), z), (1.98, y, z)], r, "bark", 10, 1.2, noise_amp=0.1, seed=rng.random() * 9)
    for x in (-1.5, -0.5, 0.5, 1.5):
        for s in (-1, 1):
            m.tube([(x + s * 0.06, s * 0.95, 0), (x, 0, 1.2), (x - s * 0.04, -s * 0.42, 1.74), (x - s * 0.05, -s * 0.5, 1.8)], [0.11, 0.10, 0.08, 0.01], "wood", 7, 0.7)
        m.ball((0.30, 0.34, 0.30), (x, 0, 1.22), "rope", 1)
    return m


@prop(floor=True)
def petrified_stump():
    """Radius 1, height 1.8 fossilised trunk with an agate core."""
    m, seg = Model("petrified_stump", 1.5), 16
    path = [(0, 0, 0), (0.02, 0, 0.35), (0.0, 0.02, 0.9), (-0.02, 0, 1.45), (0, 0, 1.72)]
    m.tube(path, [1.0, 0.88, 0.80, 0.80, 0.82], "bark", seg, 1.6, noise_amp=0.16, seed=3)
    m.cyl(0.72, 0.10, (0, 0, 1.74), "wood", "z", seg=seg)
    m.cyl(0.40, 0.05, (0.02, 0, 1.785), "amber", "z", seg=10)
    for i in range(6):
        a = TAU * i / 6 + 0.3
        d = Vector((math.cos(a), math.sin(a), 0))
        m.tube([d * 0.55 + Vector((0, 0, 0.55)), d * 0.86 + Vector((0, 0, 0.16)), d * 1.0 + Vector((0, 0, 0.0))], [0.26, 0.20, 0.08], "bark", 7, 0.9)
    return m


@prop(floor=True)
def amber_cluster():
    """Radius 1, height 1.8 amber crystals bursting through a rock base."""
    m, rng = Model("amber_cluster", 1.5), random.Random(12)
    m.rock((1.9, 1.9, 0.62), seed=41, tris=200)
    for i in range(11):
        a, tilt = TAU * i / 11 + rng.uniform(-0.2, 0.2), (0.0 if i == 0 else rng.uniform(0.12, 0.42))
        h = 1.66 if i == 0 else rng.uniform(0.6, 1.25)
        r = 0.27 if i == 0 else rng.uniform(0.12, 0.2)
        base = Vector((math.cos(a), math.sin(a), 0)) * (0 if i == 0 else rng.uniform(0.28, 0.5)) + Vector((0, 0, 0.12))
        d = Vector((math.cos(a) * math.sin(tilt), math.sin(a) * math.sin(tilt), math.cos(tilt)))
        m.tube([base, base + d * h * 0.78, base + d * h], [r, r * 0.88, 0.015], "amber", 6, 1.0)
    return m


# --------------------------------------------------------------- structures ----
def stone_platform(name, w, d, h, seed):
    """Dry-stone terrace with a dead-flat top at exactly `h`."""
    m, rng = Model(name, 2.0), random.Random(seed)
    m.box((w - 0.5, d - 0.5, h - 0.06), (0, 0, (h - 0.06) / 2), "rock")
    courses = 2 if h < 1.4 else 3
    ch = (h - 0.2) / courses
    for side, length, depth in ((0, w, d), (1, d, w)):
        for sgn in (-1, 1):
            for c in range(courses):
                pos = -length / 2
                while pos < length / 2 - 0.25:
                    bw = min(rng.uniform(0.8, 1.5), length / 2 - pos)
                    if length / 2 - pos - bw < 0.4:
                        bw = length / 2 - pos
                    centre, inset = pos + bw / 2, depth / 2 - 0.30
                    at = (centre, sgn * inset, c * ch) if side == 0 else (sgn * inset, centre, c * ch)
                    size = (bw * 0.98, 0.6, ch * 1.02) if side == 0 else (0.6, bw * 0.98, ch * 1.02)
                    m.rock(size, at, rng.randrange(9999), tris=44, boxy=0.95, facets=5, rough=0.05, detail=2)
                    pos += bw
    nx, ny = round(w / 1.7), round(d / 1.7)
    for i in range(nx):
        for j in range(ny):
            sx, sy = w / nx, d / ny
            m.box((sx * 0.965, sy * 0.965, 0.24), (-w / 2 + sx * (i + 0.5), -d / 2 + sy * (j + 0.5), h - 0.12), "rock", 0.045, (0, 0, rng.uniform(-0.8, 0.8)))
    return m


@prop(floor=True)
def stone_platform_a():
    return stone_platform("stone_platform_a", 10, 7, 1.2, 7)


@prop(floor=True)
def stone_platform_b():
    return stone_platform("stone_platform_b", 8, 4, 1.6, 8)


@prop(ao=0.5)
def stone_ramp():
    """Unit ramp slab (6 wide, 0.5 thick, 3.4 long), centred; the game tilts it."""
    m, rng = Model("stone_ramp", 2.0), random.Random(3)
    for i in range(5):
        for j in range(4):
            m.box((1.46, 0.655, 0.49 - rng.uniform(0, 0.03)), (-2.25 + 1.5 * j + rng.uniform(-0.03, 0.03), -1.36 + 0.68 * i, -0.005), "rock", 0.05, (0, 0, rng.uniform(-1, 1)))
    return m


@prop(floor=True)
def gate_stone():
    """3 x 1.5 footprint, 4 high megalith post."""
    m = Model("gate_stone", 2.0)
    m.rock((3, 1.5, 1.7), seed=51, tris=280, boxy=0.92, facets=8, rough=0.06)
    m.rock((2.8, 1.42, 1.35), (0.04, 0, 1.6), seed=52, tris=240, boxy=0.92, facets=8, rough=0.06)
    m.rock((2.95, 1.5, 1.15), (-0.02, 0, 2.85), seed=53, tris=240, boxy=0.92, facets=8, rough=0.06)
    for x in (-1.0, 0.0, 1.0):
        m.box((0.10, 0.06, 0.55), (x, -0.70, 2.2), "bone", 0.02, (0, 12 * x, 0))
    return m


@prop(ao=0.55)
def tusk_arch():
    """Two mammoth-scale tusks crossing over the mid gate; decoration, 10 m span."""
    m = Model("tusk_arch", 1.5)
    for s in (-1, 1):
        pts, rad = [], []
        for i in range(12):
            t = i / 11
            pts.append((s * (5.1 - 5.7 * t ** 1.25), s * 0.22 * (0.5 - t), 3.6 + 2.9 * math.sin(math.pi * (0.10 + 0.62 * t)) + 0.35 * t))
            rad.append(0.36 * (1 - t) ** 0.55 + 0.03)
        m.tube(pts, rad, "bone", 10, 1.2, noise_amp=0.05)
        m.ball((0.95, 0.9, 0.7), (s * 5.1, 0, 3.9), "rope", 1)
    m.ball((0.62, 0.62, 0.58), (0, 0, 6.75), "rope", 1)
    for x, l in ((-2.6, 1.0), (-1.3, 0.7), (1.4, 0.85), (2.7, 1.1)):
        top = 6.3 - abs(x) * 0.16
        rope(m, (x, 0, top), (x, 0, top - l), 0, 0.022)
        m.tube([(x, 0, top - l), (x + 0.03, 0, top - l - 0.16), (x, 0, top - l - 0.34)], [0.07, 0.05, 0.004], "bone", 6, 0.4)
    return m


@prop(ao=0.4)
def tree_pillar():
    """Giant araucaria: radius 1.2 trunk players hide behind, canopy far overhead."""
    m, rng = Model("tree_pillar", 1.8), random.Random(6)
    H = 19.0
    path = [(0.12 * math.sin(i * 0.9), 0.12 * math.cos(i * 1.3), H * i / 12) for i in range(13)]
    m.tube(path, [1.18, 1.02, 0.94, 0.88, 0.82, 0.76, 0.70, 0.62, 0.54, 0.45, 0.34, 0.22, 0.08], "bark", 14, 2.4, noise_amp=0.08)
    for i in range(7):
        a = TAU * i / 7
        d = Vector((math.cos(a), math.sin(a), 0))
        m.tube([d * 0.72 + Vector((0, 0, 1.25)), d * 1.02 + Vector((0, 0, 0.5)), d * 1.32 + Vector((0, 0, -0.05))], [0.30, 0.28, 0.14], "bark", 8, 1.2)
    for k in range(7):
        z, reach = 9.2 + k * 1.45, 5.4 - k * 0.62
        for i in range(8 if k < 4 else 6):
            a = TAU * i / (8 if k < 4 else 6) + k * 0.5 + rng.uniform(-0.15, 0.15)
            d = Vector((math.cos(a), math.sin(a), 0))
            pts = [d * 0.2 + Vector((0, 0, z)), d * reach * 0.4 + Vector((0, 0, z + 0.45)), d * reach * 0.75 + Vector((0, 0, z + 0.25)), d * reach + Vector((0, 0, z - 0.35))]
            m.card(pts, [0.5, 1.25, 1.35, 0.9], "needles_card", droop=0.22)
    return m


# ---------------------------------------------------------------- landmarks ----
@prop(floor=True)
def rex_skull():
    """4 x 1.8 x 2.5 tyrannosaur skull lying on its jaw (snout towards +X)."""
    m = Model("rex_skull", 1.9)
    # Skull roof and snout, lofted from cross-sections (x, half width, bottom, top).
    secs = [(-1.95, 0.72, 0.62, 1.30), (-1.6, 1.12, 0.52, 1.72), (-1.1, 1.22, 0.55, 1.80), (-0.5, 0.92, 0.62, 1.74), (0.1, 0.66, 0.62, 1.56), (0.8, 0.58, 0.60, 1.40), (1.4, 0.52, 0.58, 1.26), (1.8, 0.40, 0.56, 1.04), (2.0, 0.20, 0.60, 0.84)]
    import bmesh
    b, rings, seg = bmesh.new(), [], 14
    for x, w, lo, hi in secs:
        mid, half = (lo + hi) / 2, (hi - lo) / 2
        ring = []
        for s in range(seg):
            a = TAU * s / seg
            cy, cz = math.cos(a), math.sin(a)
            sq = 1 / max(abs(cy), abs(cz)) ** 0.45
            ring.append(b.verts.new((x, cy * w * sq * (1.0 if cz < 0.3 else 0.86), mid + cz * half * sq)))
        rings.append(ring)
    for i in range(len(rings) - 1):
        for s in range(seg):
            n = (s + 1) % seg
            b.faces.new([rings[i][s], rings[i][n], rings[i + 1][n], rings[i + 1][s]])
    b.faces.new(rings[0])
    b.faces.new(rings[-1][::-1])
    bmesh.ops.recalc_face_normals(b, faces=b.faces[:])
    bmesh.ops.subdivide_edges(b, edges=b.edges[:], cuts=1, use_grid_fill=True, smooth=0.6)
    # Push in the eye socket, the antorbital window and the nostril on both sides.
    for v in b.verts:
        for cx, cz, rx, rz, depth in ((-0.95, 1.30, 0.34, 0.27, 0.42), (-0.10, 1.14, 0.38, 0.24, 0.34), (1.55, 1.02, 0.20, 0.12, 0.16)):
            q = ((v.co.x - cx) / rx) ** 2 + ((v.co.z - cz) / rz) ** 2
            if q < 1.0 and abs(v.co.y) > 0.18:
                v.co.y -= math.copysign(depth * (1 - q) ** 0.5, v.co.y)
        v.co += Vector((0, 0, 1)) * 0.03 * noise.noise(v.co * 3)
    m.merge(b, "bone")
    for s in (-1, 1):
        m.tube(smooth_path([(-1.75, s * 0.95, 0.52), (-0.8, s * 0.86, 0.14), (0.5, s * 0.56, 0.12), (1.5, s * 0.40, 0.16), (1.86, s * 0.12, 0.26)]), smooth_radii([0.24, 0.26, 0.19, 0.16, 0.12]), "bone", 9, 1.6)
        m.tube([(-0.72, s * 0.80, 1.60), (-0.95, s * 0.98, 1.74), (-1.2, s * 0.92, 1.70)], [0.08, 0.15, 0.08], "bone", 7, 0.6)
        for i in range(12):
            x = -0.35 + i * 0.19
            w = 0.66 - 0.20 * max(0, x) / 1.8
            l = 0.34 if i % 3 == 0 else 0.24
            m.tube([(x, s * w * 0.93, 0.66), (x - 0.02, s * w * 0.97, 0.66 - l * 0.6), (x - 0.06, s * w * 0.95, 0.66 - l)], [0.062, 0.045, 0.004], "eggshell", 6, 0.5)
            if i < 10:
                m.tube([(x + 0.08, s * (w * 0.84 - 0.08), 0.24), (x + 0.05, s * (w * 0.82 - 0.08), 0.46)], [0.048, 0.004], "eggshell", 5, 0.5)
    return m


@prop(floor=True, ao=0.6)
def nest():
    """3.2 m woven nest, 1 m high, with a clutch of eggs."""
    m, rng = Model("nest", 1.2), random.Random(2)
    for i in range(64):
        a, z = rng.uniform(0, TAU), rng.uniform(0.05, 0.86)
        r = 1.52 - 0.34 * z + rng.uniform(-0.10, 0.08)
        span = rng.uniform(0.45, 0.85)
        pts = [(r * math.cos(a + span * t) * (1 + 0.03 * math.sin(t * 9 + i)), r * math.sin(a + span * t), z + 0.10 * math.sin(t * 5 + i)) for t in (0, 0.33, 0.66, 1)]
        m.tube(pts, [0.03, 0.055, 0.05, 0.02], "bark" if i % 3 else "wood", 5, 0.8)
    m.cyl(1.28, 0.34, (0, 0, 0.17), "moss", "z", r2=1.15, seg=18)
    for x, y, t, s in ((0, 0.1, 12, 1.0), (0.52, -0.18, -20, 0.95), (-0.50, -0.12, 24, 1.05), (0.12, 0.62, -14, 0.9), (-0.38, 0.52, 18, 0.92), (0.10, -0.58, 30, 0.96)):
        m.ball((0.44 * s, 0.44 * s, 0.62 * s), (x, y, 0.56), "eggshell", 2, (t, t * 0.7, 0))
    return m


@prop(ao=0.5)
def ribcage():
    """Sauropod ribs arching over a 12 m lane. Decoration: feet hug the cliffs."""
    m = Model("ribcage", 1.9)
    n = 9
    for i in range(n):
        y = -7 + 14 * i / (n - 1)
        k = 1 - 0.32 * abs(i - (n - 1) / 2) / ((n - 1) / 2)
        for s in (-1, 1):
            if (i, s) in ((2, 1), (6, -1)):
                continue  # broken ribs read as age
            pts = [(s * 0.25, y, 6.2 * k + 0.6), (s * 2.4 * k, y + 0.12, 6.35 * k + 0.4), (s * 4.5 * k, y + 0.25, 5.0 * k), (s * 5.45, y + 0.35, 2.9 * k), (s * 5.65, y + 0.4, 0.9), (s * 5.55, y + 0.4, -0.2)]
            m.tube(smooth_path(pts), smooth_radii([0.22, 0.24, 0.21, 0.17, 0.13, 0.09]), "bone", 8, 1.6, noise_amp=0.07, flatten=0.62, seed=i)
        m.ball((0.95, 1.05, 0.85), (0, y, 6.2 * k + 0.75), "bone", 1)
        m.tube([(0, y, 6.2 * k + 1.0), (0, y - 0.15, 6.2 * k + 1.95)], [0.20, 0.07], "bone", 6, 0.8, flatten=0.5)
    return m


@prop(floor=True)
def bones_scatter():
    m, rng = Model("bones_scatter", 0.8), random.Random(5)
    for i in range(7):
        a, x, y = rng.uniform(0, TAU), rng.uniform(-0.9, 0.9), rng.uniform(-0.9, 0.9)
        d, l = Vector((math.cos(a), math.sin(a), 0)), rng.uniform(0.35, 0.8)
        p = Vector((x, y, 0.06))
        m.tube([p - d * l / 2, p + Vector((0, 0, 0.02)), p + d * l / 2], [0.055, 0.035, 0.055], "bone", 6, 0.5)
        for s in (-1, 1):
            m.ball((0.15, 0.13, 0.11), p + d * s * l / 2, "bone", 1)
    return m


@prop(floor=True)
def rocks_scatter():
    m, rng = Model("rocks_scatter", 1.2), random.Random(15)
    for i in range(8):
        s = rng.uniform(0.16, 0.5) * (1.2 if i < 2 else 0.8)
        m.rock((s * rng.uniform(1, 1.5), s * 1.1, s * 0.62), (rng.uniform(-1, 1), rng.uniform(-1, 1), -0.03), 60 + i, tris=36, detail=2, rot_z=rng.uniform(0, 3))
    return m


# ----------------------------------------------------------------- foliage ----
def fronds(m, count, length, lift, width, card, z=0.0, seed=0, segs=5, droop=0.18, curl=0.55, radius=0.05):
    rng = random.Random(seed)
    for i in range(count):
        a = TAU * i / count + rng.uniform(-0.22, 0.22)
        d, L, up = Vector((math.cos(a), math.sin(a), 0)), length * rng.uniform(0.78, 1.12), lift * rng.uniform(0.75, 1.2)
        pts, w = [], []
        for k in range(segs):
            t = k / (segs - 1)
            pts.append(d * (radius + L * t) + Vector((0, 0, z + up * math.sin(math.pi * min(1, t * (0.5 + curl))) * (1 - 0.15 * t))))
            w.append(width * (0.55 + 0.45 * math.sin(math.pi * min(1, 0.25 + t * 0.7))))
        m.card(pts, w, card, droop=droop)
    return m


@prop("foliage", ao=0.6)
def fern_a():
    return fronds(Model("fern_a"), 9, 1.05, 0.55, 0.30, "fern_card", seed=1)


@prop("foliage", ao=0.6)
def fern_b():
    m = fronds(Model("fern_b"), 8, 0.75, 0.62, 0.24, "fern_card", seed=2)
    return fronds(m, 5, 0.42, 0.72, 0.18, "fern_card", seed=3)


@prop("foliage", ao=0.6)
def cycad():
    m = Model("cycad", 1.0)
    m.tube([(0, 0, -0.05), (0.02, 0, 0.35), (0, 0.02, 0.72)], [0.30, 0.27, 0.22], "bark", 9, 0.7, noise_amp=0.2)
    fronds(m, 13, 1.75, 0.95, 0.34, "cycad_card", 0.68, 4, droop=0.3, radius=0.12)
    fronds(m, 7, 1.05, 1.25, 0.28, "cycad_card", 0.70, 5, droop=0.3, radius=0.08)
    return m.ball((0.24, 0.24, 0.42), (0, 0, 0.92), "wood", 1)


@prop("foliage", ao=0.5)
def tree_fern():
    m = Model("tree_fern", 1.0)
    m.tube([(0, 0, -0.1), (0.10, 0, 1.3), (0.05, 0.10, 2.7), (0.18, 0.12, 4.2)], [0.26, 0.19, 0.16, 0.15], "bark", 8, 0.9, noise_amp=0.15)
    return crown_fronds(m, (0.18, 0.12, 4.15))


def crown_fronds(m, at):
    """Fronds around an off-centre crown."""
    rng = random.Random(8)
    for ring, (count, L, up) in enumerate(((12, 2.5, 0.55), (8, 1.7, 1.05))):
        for i in range(count):
            a = TAU * i / count + rng.uniform(-0.2, 0.2) + ring * 0.3
            d = Vector((math.cos(a), math.sin(a), 0))
            pts = [Vector(at) + d * L * t + Vector((0, 0, up * math.sin(math.pi * t * 0.95) - 0.55 * L * 0.4 * t * t)) for t in (0.02, 0.25, 0.5, 0.75, 1.0)]
            m.card(pts, [0.24, 0.46, 0.50, 0.42, 0.18], "fern_card", droop=0.25)
    return m


@prop("foliage", ao=0.0)
def grass_a():
    m = Model("grass_a")
    for i in range(3):
        a = math.pi * i / 3 + 0.2
        d = Vector((math.cos(a), math.sin(a), 0)) * 0.55
        n = Vector((-math.sin(a), math.cos(a), 0))
        import bmesh
        b = bmesh.new()
        uv = b.loops.layers.uv.new("UVMap")
        lean = n * 0.10 * (1 if i % 2 else -1)
        vs = [b.verts.new(p) for p in (-d, d, d + Vector((0, 0, 0.52)) + lean, -d + Vector((0, 0, 0.52)) + lean)]
        f = b.faces.new(vs)
        for loop, st in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
            loop[uv].uv = st
        m.merge(b, "grass_card", keep_uv=True)
    return m


@prop("foliage", ao=0.5)
def bush():
    m, rng = Model("bush"), random.Random(19)
    for i in range(9):
        a, t = TAU * i / 9, rng.uniform(0.25, 0.75)
        d = Vector((math.cos(a) * t, math.sin(a) * t, 1 - t * 0.55)).normalized()
        base = Vector((math.cos(a) * 0.12, math.sin(a) * 0.12, 0))
        L = rng.uniform(1.0, 1.5)
        m.card([base, base + d * L * 0.5, base + d * L], [0.55, 0.62, 0.55], "leaves_card", Vector((-d.y, d.x, 0.35)), droop=0.1)
    return m


@prop("foliage", ao=0.45)
def horsetail():
    """Calamites: segmented Jurassic reeds."""
    m, rng = Model("horsetail", 0.5), random.Random(23)
    for i in range(6):
        a, r, h = rng.uniform(0, TAU), rng.uniform(0, 0.32), rng.uniform(0.7, 1.5)
        x, y = math.cos(a) * r, math.sin(a) * r
        lx, ly = rng.uniform(-0.12, 0.12), rng.uniform(-0.12, 0.12)
        m.tube([(x, y, 0), (x + lx * 0.5, y + ly * 0.5, h / 2), (x + lx, y + ly, h)], [0.032, 0.028, 0.012], "moss", 5, 0.4)
        for k in range(1, 5):
            t = k / 5
            for j in range(4):
                b = TAU * j / 4 + k
                p = Vector((x + lx * t, y + ly * t, h * t))
                q = p + Vector((math.cos(b), math.sin(b), 0.7)) * 0.16 * (1.2 - t)
                m.tube([p, q], [0.009, 0.002], "moss", 3, 0.4, caps=False)
    return m


@prop("foliage", ao=0.35)
def conifer():
    """Background araucaria for cliff tops."""
    m, rng = Model("conifer", 1.5), random.Random(29)
    H = 13.0
    m.tube([(0, 0, -0.5), (0.1, 0, H * 0.5), (0, 0.1, H)], [0.42, 0.28, 0.05], "bark", 8, 2.0)
    for k in range(7):
        t = k / 6
        z, reach = H * (0.36 + 0.60 * t), 3.7 * (1 - t) ** 0.7 + 0.5
        for i in range(6):
            a = TAU * i / 6 + k * 0.55 + rng.uniform(-0.2, 0.2)
            d = Vector((math.cos(a), math.sin(a), 0))
            m.card([d * 0.1 + Vector((0, 0, z)), d * reach * 0.5 + Vector((0, 0, z + 0.32)), d * reach + Vector((0, 0, z - 0.2))], [0.35, 0.95 * (1.1 - 0.5 * t), 0.6], "needles_card", droop=0.25)
    return m


@prop("foliage", ao=0.35)
def ginkgo():
    m, rng = Model("ginkgo", 1.5), random.Random(37)
    m.tube([(0, 0, -0.5), (0.2, 0, 2.6), (0.05, 0.2, 5.4), (0.25, 0.1, 7.6)], [0.48, 0.32, 0.22, 0.08], "bark", 8, 1.6, noise_amp=0.1)
    for i in range(26):
        a, z = rng.uniform(0, TAU), rng.uniform(3.6, 8.2)
        r = 2.6 * math.sin(math.pi * min(1, (z - 3.0) / 6.0)) + 0.4
        d = Vector((math.cos(a), math.sin(a), rng.uniform(0.0, 0.7))).normalized()
        c = Vector((0.1, 0.1, z))
        m.card([c + d * r * 0.25, c + d * r * 0.75, c + d * r * 1.25], [0.8, 1.35, 1.2], "leaves_card", Vector((rng.uniform(-0.5, 0.5), rng.uniform(-0.5, 0.5), 1)), droop=0.2)
    return m


@prop("foliage", ao=0.0)
def vine():
    """Hangs down from the origin; the game clips it to cliff rims and arches."""
    m, rng = Model("vine", 0.6), random.Random(43)
    for i in range(3):
        x, l = -0.45 + i * 0.45, rng.uniform(2.4, 4.4)
        pts = [Vector((x + 0.10 * math.sin(k * 1.7 + i), 0.05 * math.cos(k * 2.1), -l * k / 5)) for k in range(6)]
        m.tube(pts, 0.022, "bark", 4, 0.5, caps=False)
        for k in range(int(l / 0.42)):
            z = -0.15 - k * 0.42
            a = rng.uniform(-0.9, 0.9)
            p = Vector((x, 0, z))
            q = p + Vector((math.sin(a) * 0.42, -0.16, -0.50))
            m.card([p, (p + q) / 2 + Vector((0, -0.08, 0)), q], [0.20, 0.30, 0.24], "leaves_card", Vector((0, -1, 0.2)), v0=0.35)
    return m


# ---------------------------------------------------------------- backdrop ----
@prop("backdrop", ao=0.5)
def sauropod():
    """Brachiosaur grazing beyond the cliffs, 21 m tall. Seen from the lanes, never reached."""
    m = Model("sauropod", 3.0)
    spine = [(0, -13.5, 3.0), (0, -9.5, 4.6), (0, -5.5, 6.8), (0, -2.8, 8.2), (0, 0.2, 9.0), (0, 2.6, 9.9), (0, 4.4, 11.6), (0, 5.8, 14.0), (0, 7.0, 16.8), (0, 8.0, 19.2), (0, 8.9, 20.4)]
    m.tube(smooth_path(spine), smooth_radii([0.10, 0.42, 1.05, 2.05, 2.45, 2.05, 1.35, 0.95, 0.74, 0.60, 0.52]), "hide_sauropod", 14, 3.0, noise_amp=0.05)
    m.tube([(0, 8.5, 20.5), (0, 9.2, 20.95), (0, 9.9, 20.6), (0, 10.7, 20.1)], [0.48, 0.66, 0.50, 0.26], "hide_sauropod", 10, 3.0)
    for x, y, top, r in ((1.35, 2.0, 8.4, 0.92), (-1.35, 2.7, 8.4, 0.92), (1.3, -2.6, 7.2, 1.05), (-1.3, -1.9, 7.2, 1.05)):
        m.tube([(x * 0.8, y, top), (x * 1.1, y + 0.15, top * 0.55), (x, y - 0.1, top * 0.28), (x, y, 0.4), (x, y + 0.1, -1.0)], [r * 1.25, r * 0.95, r * 0.70, r * 0.72, r * 0.85], "hide_sauropod", 10, 3.0)
    return m


@prop("backdrop", ao=0.0)
def pterosaur():
    """Soaring silhouette, 7 m span; the wing beat is a vertex shader."""
    import bmesh
    m, b = Model("pterosaur", 1.0), bmesh.new()
    lead = [(0, 0.55), (0.9, 0.95), (1.8, 0.75), (2.8, 0.2), (3.5, -0.65)]
    trail = [(0, -0.75), (0.9, -0.42), (1.8, -0.36), (2.8, -0.42), (3.5, -0.72)]
    for s in (-1, 1):
        a = [b.verts.new((s * x, y, 0.02)) for x, y in lead]
        c = [b.verts.new((s * x, y, 0.0)) for x, y in trail]
        for i in range(4):
            b.faces.new([a[i], a[i + 1], c[i + 1], c[i]])
    m.merge(b, "ptero_wing")
    m.tube([(0, -0.95, 0), (0, -0.2, 0.02), (0, 0.55, 0.06), (0, 1.05, 0.16)], [0.03, 0.20, 0.19, 0.09], "ptero_wing", 7, 1.0)
    m.tube([(0, 0.95, 0.16), (0, 1.3, 0.16), (0, 2.15, 0.02)], [0.12, 0.13, 0.01], "ptero_wing", 6, 1.0)
    return m.tube([(0, 1.25, 0.22), (0, 0.85, 0.42), (0, 0.45, 0.56)], [0.10, 0.06, 0.01], "ptero_wing", 5, 1.0)


@prop("backdrop", ao=0.0, sharp=60)
def volcano():
    import bmesh
    m, b = Model("volcano", 40.0), bmesh.new()
    seg, rings = 56, []
    for i in range(18):
        t = i / 17
        r = 260 * (1 - t) ** 1.7 + 34
        z = 190 * t
        if i == 17:
            z -= 22
            r = 22
        ring = []
        for s in range(seg):
            a = TAU * s / seg
            gully = 1 + 0.16 * (1 - t * 0.55) * noise.noise(Vector((math.cos(a) * 4.2, math.sin(a) * 4.2, t * 1.6)))
            ring.append(b.verts.new((math.cos(a) * r * gully, math.sin(a) * r * gully, z + 9 * noise.noise(Vector((math.cos(a) * 3, math.sin(a) * 3, t * 5))))))
        rings.append(ring)
    for i in range(17):
        for s in range(seg):
            n = (s + 1) % seg
            b.faces.new([rings[i][s], rings[i][n], rings[i + 1][n], rings[i + 1][s]])
    return m.merge(b, "far_rock")


@prop("backdrop", ao=0.0, sharp=60)
def ridge():
    """One 60-degree arc of far mountains; the game repeats it around the horizon."""
    import bmesh
    m, b = Model("ridge", 40.0), bmesh.new()
    seg, rows = 42, []
    for j in range(7):
        t = j / 6
        row = []
        for i in range(seg + 1):
            a = (i / seg - 0.5) * math.radians(64)
            peak = 46 + 44 * noise.fractal(Vector((i * 0.16, 3.3, 0)), 0.8, 2.0, 4)
            fade = math.sin(math.pi * i / seg) ** 0.35
            h = max(4, peak) * (1 - abs(t - 0.55) / 0.55) ** 0.9 * fade if 0 < j < 6 else -6
            r = 330 + 120 * t + 14 * noise.noise(Vector((i * 0.4, j * 0.9, 1)))
            row.append(b.verts.new((math.sin(a) * r, math.cos(a) * r, h)))
        rows.append(row)
    for j in range(6):
        for i in range(seg):
            b.faces.new([rows[j][i], rows[j][i + 1], rows[j + 1][i + 1], rows[j + 1][i]])
    bmesh.ops.recalc_face_normals(b, faces=b.faces[:])
    if sum(f.normal.z for f in b.faces) < 0:
        bmesh.ops.reverse_faces(b, faces=b.faces[:])
    return m.merge(b, "far_rock")


if __name__ == "__main__":
    total = 0
    for name, (folder, finish, fn) in REG.items():
        if ONLY and name not in ONLY:
            continue
        reset()
        path = OUT / folder / f"{name}.glb"
        path.parent.mkdir(parents=True, exist_ok=True)
        total += export([fn().to_object(**finish)], path)
    print("total tris", total)
