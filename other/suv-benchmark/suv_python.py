"""Boxy off-road SUV (G-wagon style): plain-Python version.

Same geometry as suv.sculta, built with the usual Python stack:
manifold3d (CSG kernel), numpy, trimesh (GLB export + checks), Pillow + a small numpy z-buffer (preview render).
Z-up, X = forward, meters.

Usage: python suv_python.py OUT_DIR
"""
import sys
import time

T0 = time.perf_counter()
import numpy as np
import manifold3d as mf
import trimesh
from PIL import Image, ImageDraw

T_IMPORT = time.perf_counter()
M = mf.Manifold

WX, WY, WR = 1.425, 0.82, 0.40


# ---------- primitive helpers (Sculta has these built in) ----------
def box(sx, sy, sz, at=(0, 0, 0), z0=None):
    x, y, z = at
    if z0 is not None:
        z = z0 + sz / 2
    return M.cube((sx, sy, sz), center=True).translate((x, y, z))


def cyl(r, h, axis="z", at=(0, 0, 0), segs=32):
    c = M.cylinder(h, r, quality=segs, center=True)
    if axis == "x":
        c = c.rotate((0, 90, 0))
    elif axis == "y":
        c = c.rotate((90, 0, 0))
    return c.translate(at)


def pipe(ro, ri, h, axis="z", at=(0, 0, 0), segs=32):
    return cyl(ro, h, axis, at, segs) - cyl(ri, h + 0.01, axis, at, segs)


def rounded_box(sx, sy, sz, r, at=(0, 0, 0), z0=None, segs=3):
    """Box with rounded vertical edges = hull of 4 corner cylinders (Sculta: bevel(vertical, r))."""
    x, y, z = at
    if z0 is not None:
        z = z0 + sz / 2
    corners = [
        cyl(r, sz, "z", (x + sx_ * (sx / 2 - r), y + sy_ * (sy / 2 - r), z), segs=4 * segs)
        for sx_ in (-1, 1)
        for sy_ in (-1, 1)
    ]
    return M.batch_hull(corners)


def union(parts):
    return M.batch_boolean(parts, mf.OpType.Add)


def many(proto_fn, positions):
    return union([proto_fn(p) for p in positions])


# ---------- model ----------
def build():
    parts = {}

    lower = rounded_box(4.5, 1.86, 0.70, 0.06, z0=0.50)
    cabin = rounded_box(3.0, 1.78, 0.74, 0.06, at=(-0.55, 0, 0), z0=1.18)
    arches = many(lambda p: cyl(0.47, 2.4, "y", p), [(WX, 0, WR), (-WX, 0, WR)])
    seams = many(
        lambda p: box(0.012, 0.06, 1.30, p),
        [(0.0, 0.93, 1.20), (0.0, -0.93, 1.20), (-0.95, 0.93, 1.20), (-0.95, -0.93, 1.20)],
    )
    side_win = [(0.42, 0.80), (-0.50, 0.85), (-1.45, 0.85)]  # (x, length)
    glass_cut = union(
        [box(0.10, 1.60, 0.56, (0.95, 0, 1.56)), box(0.10, 1.40, 0.50, (-2.05, 0, 1.58))]
        + [box(l, 0.10, 0.50, (x, s * 0.89, 1.58)) for x, l in side_win for s in (1, -1)]
    )
    parts["body"] = (lower + cabin) - arches - seams - glass_cut

    parts["glass"] = union(
        [box(0.02, 1.60, 0.56, (0.935, 0, 1.56)), box(0.02, 1.40, 0.50, (-2.035, 0, 1.58))]
        + [box(l, 0.02, 0.50, (x, s * 0.875, 1.58)) for x, l in side_win for s in (1, -1)]
    )

    flare = pipe(0.56, 0.45, 0.16, "y") ^ box(1.3, 0.3, 0.60, z0=0.0)
    parts["flares"] = many(
        lambda p: flare.translate(p), [(x, y, WR) for x in (WX, -WX) for y in (0.92, -0.92)]
    )

    parts["trim"] = union(
        [box(0.22, 1.96, 0.20, (2.30, 0, 0.60)), box(0.20, 1.96, 0.20, (-2.30, 0, 0.60))]
        + [box(1.80, 0.16, 0.05, (0, s * 0.99, 0.48)) for s in (1, -1)]
        + [box(0.12, 0.22, 0.14, (0.85, s * 1.0, 1.40)) for s in (1, -1)]
        + [box(2.40, 0.05, 0.06, (-0.6, s * 0.80, 1.94)) for s in (1, -1)]
    )

    slots = many(lambda p: box(0.04, 0.90, 0.025, p), [(2.28, 0, 0.84 + 0.055 * i) for i in range(6)])
    parts["grille"] = box(0.04, 1.00, 0.38, (2.26, 0, 0.98)) - slots

    parts["bezels"] = many(lambda p: pipe(0.13, 0.10, 0.06, "x", p), [(2.27, s * 0.66, 1.0) for s in (1, -1)])
    parts["lights"] = union(
        [cyl(0.105, 0.05, "x", (2.265, s * 0.66, 1.0)) for s in (1, -1)]
        + [box(0.10, 0.08, 0.06, (2.12, s * 0.82, 1.22)) for s in (1, -1)]
    )

    wheel_pos = [(x, y, WR) for x in (WX, -WX) for y in (WY, -WY)]
    parts["tyres"] = union([cyl(0.40, 0.30, "y", p) for p in wheel_pos] + [cyl(0.38, 0.26, "x", (-2.40, 0, 1.15))])
    holes = many(
        lambda p: cyl(0.05, 0.5, "y", p),
        [(0.16 * np.cos(2 * np.pi * i / 5), 0, 0.16 * np.sin(2 * np.pi * i / 5)) for i in range(5)],
    )
    rim = cyl(0.26, 0.32, "y") - holes
    parts["rims"] = many(lambda p: rim.translate(p), wheel_pos)
    return parts


# (srgb color, metallic, roughness) per part
MATS = {
    "body": ((0.36, 0.39, 0.30), 0.3, 0.45),
    "glass": ((0.15, 0.22, 0.28), 0.2, 0.05),
    "flares": ((0.03, 0.03, 0.03), 0.0, 0.8),
    "trim": ((0.03, 0.03, 0.03), 0.0, 0.8),
    "grille": ((0.02, 0.02, 0.02), 0.0, 0.6),
    "bezels": ((0.85, 0.86, 0.88), 1.0, 0.1),
    "lights": ((1.0, 0.97, 0.88), 0.0, 0.5),
    "tyres": ((0.05, 0.05, 0.05), 0.0, 0.9),
    "rims": ((0.70, 0.72, 0.75), 0.9, 0.25),
}


def to_trimesh(man):
    mesh = man.to_mesh()
    return trimesh.Trimesh(vertices=np.asarray(mesh.vert_properties)[:, :3], faces=np.asarray(mesh.tri_verts), process=False)


def export_glb(meshes, path):
    scene = trimesh.Scene()
    for name, tm in meshes.items():
        rgb, metal, rough = MATS[name]
        tm = tm.copy()
        tm.visual = trimesh.visual.TextureVisuals(
            material=trimesh.visual.material.PBRMaterial(
                name=name,
                baseColorFactor=[*(c**2.2 for c in rgb), 1.0],  # sRGB -> linear for glTF
                metallicFactor=metal,
                roughnessFactor=rough,
            )
        )
        scene.add_geometry(tm, node_name=name, geom_name=name)
    scene.export(path)


VIEWS = {"side": (0, -90), "front": (0, 0), "top": (90, -90), "iso": (28, -50)}
LIGHT = np.array([0.4, -0.5, 0.75]) / np.linalg.norm([0.4, -0.5, 0.75])


def raster(meshes, view, size, ss=2):
    """Tiny orthographic z-buffer rasterizer (numpy) with flat Lambert shading, 2x supersampled."""
    e, a = np.radians(VIEWS[view])
    d = np.array([np.cos(e) * np.cos(a), np.cos(e) * np.sin(a), np.sin(e)])  # toward camera
    right = np.array([-np.sin(a), np.cos(a), 0.0])
    up = np.cross(d, right)
    tris = np.concatenate([m.triangles for m in meshes.values()])
    shade = np.concatenate([m.face_normals @ LIGHT for m in meshes.values()])
    base = np.concatenate([np.tile(MATS[k][0], (len(m.faces), 1)) for k, m in meshes.items()])
    cols = np.clip(base * (0.35 + 0.65 * np.clip(shade, 0, 1))[:, None], 0, 1)
    S = size * ss
    xy = np.stack([tris @ right, tris @ up], -1)
    z = tris @ d
    lo, hi = xy.reshape(-1, 2).min(0), xy.reshape(-1, 2).max(0)
    scale = 0.9 * S / (hi - lo).max()
    px = (xy - (lo + hi) / 2) * scale + S / 2
    px[..., 1] = S - px[..., 1]
    img = np.ones((S, S, 3)) * np.array([0.95, 0.96, 0.98])
    zbuf = np.full((S, S), -np.inf)
    for t in range(len(tris)):
        p, zz = px[t], z[t]
        x0, y0 = np.floor(p.min(0)).astype(int).clip(0, S - 1)
        x1, y1 = np.ceil(p.max(0)).astype(int).clip(0, S - 1)
        if x1 < x0 or y1 < y0:
            continue
        gx, gy = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
        (ax_, ay), (bx, by), (cx, cy) = p
        den = (by - cy) * (ax_ - cx) + (cx - bx) * (ay - cy)
        if abs(den) < 1e-12:
            continue
        w0 = ((by - cy) * (gx - cx) + (cx - bx) * (gy - cy)) / den
        w1 = ((cy - ay) * (gx - cx) + (ax_ - cx) * (gy - cy)) / den
        w2 = 1 - w0 - w1
        inside = (w0 >= 0) & (w1 >= 0) & (w2 >= 0)
        depth = w0 * zz[0] + w1 * zz[1] + w2 * zz[2]
        sub = zbuf[y0:y1 + 1, x0:x1 + 1]
        win = inside & (depth > sub)
        sub[win] = depth[win]
        img[y0:y1 + 1, x0:x1 + 1][win] = cols[t]
    im = Image.fromarray((img * 255).astype(np.uint8)).resize((size, size), Image.LANCZOS)
    ImageDraw.Draw(im).text((6, 4), view, fill=(0, 0, 0))
    return im


def render(meshes, quad_path, iso_path):
    quad = Image.new("RGB", (512, 512))
    for i, v in enumerate(VIEWS):
        quad.paste(raster(meshes, v, 256), ((i % 2) * 256, (i // 2) * 256))
    quad.save(quad_path)
    raster(meshes, "iso", 900).save(iso_path)


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "out"
    parts = build()
    meshes = {k: to_trimesh(v) for k, v in parts.items()}
    T_BUILD = time.perf_counter()
    for name, tm in meshes.items():
        print(f"- {name}: V={len(tm.vertices)} F={len(tm.faces)} watertight={tm.is_watertight} vol={tm.volume:.4f}")
    export_glb(meshes, f"{out}/suv_python.glb")
    T_EXPORT = time.perf_counter()
    render(meshes, f"{out}/suv_python.png", f"{out}/suv_python_iso.png")
    T_RENDER = time.perf_counter()
    print(
        f"timing_ms import={1e3*(T_IMPORT-T0):.1f} build={1e3*(T_BUILD-T_IMPORT):.1f} "
        f"export={1e3*(T_EXPORT-T_BUILD):.1f} render={1e3*(T_RENDER-T_EXPORT):.1f}"
    )
