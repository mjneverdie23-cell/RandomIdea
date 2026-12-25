"""Generates every tileable PBR texture and foliage card used by the game.

    python make_textures.py <project>/assets/textures [only-this-one ...]

Pure numpy + Pillow: no source images, so there is nothing to license. Each surface
writes three maps: <name>_albedo, <name>_normal (OpenGL/Godot convention) and
<name>_orm (R = ambient occlusion, G = roughness, B = metallic).
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

OUT = Path(sys.argv[1])
ONLY = set(sys.argv[2:])
QUALITY = 88


# ------------------------------------------------------------------ noise ----
def perlin(n, fx, fy, seed):
    """Tileable gradient noise, fx by fy lattice cells across an n by n image."""
    rng = np.random.default_rng(seed)
    a = rng.uniform(0, 2 * np.pi, (fy, fx))
    gx, gy = np.cos(a), np.sin(a)
    x = np.arange(n) * fx / n
    y = np.arange(n) * fy / n
    X, Y = np.meshgrid(x, y)
    x0, y0 = np.floor(X).astype(int), np.floor(Y).astype(int)
    tx, ty = X - x0, Y - y0
    s = lambda t: t * t * t * (t * (t * 6 - 15) + 10)

    def corner(ix, iy):
        i, j = (y0 + iy) % fy, (x0 + ix) % fx
        return gx[i, j] * (tx - ix) + gy[i, j] * (ty - iy)

    u, v = s(tx), s(ty)
    top = corner(0, 0) * (1 - u) + corner(1, 0) * u
    bottom = corner(0, 1) * (1 - u) + corner(1, 1) * u
    return (top * (1 - v) + bottom * v) * 1.5


def fbm(n, freq, octaves, seed, gain=0.5, stretch=(1, 1), ridged=False):
    total, amp, norm = np.zeros((n, n)), 1.0, 0.0
    for o in range(octaves):
        f = 2 ** o
        layer = perlin(n, freq * stretch[0] * f, freq * stretch[1] * f, seed + o * 17)
        if ridged:
            layer = 1 - 2 * np.abs(layer)
        total += layer * amp
        norm += amp
        amp *= gain
    return total / norm


def worley(n, cx, cy, seed, jitter=0.9):
    """Tileable cellular noise. Returns (F1, F2, cell id) with distances in cell units."""
    rng = np.random.default_rng(seed)
    px = rng.uniform(0.5 - jitter / 2, 0.5 + jitter / 2, (cy, cx))
    py = rng.uniform(0.5 - jitter / 2, 0.5 + jitter / 2, (cy, cx))
    X, Y = np.meshgrid(np.arange(n) * cx / n, np.arange(n) * cy / n)
    ix, iy = np.floor(X).astype(int), np.floor(Y).astype(int)
    f1, f2, ids = np.full((n, n), 9.0), np.full((n, n), 9.0), np.zeros((n, n), int)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            jx, jy = (ix + dx) % cx, (iy + dy) % cy
            d = np.hypot(ix + dx + px[jy, jx] - X, iy + dy + py[jy, jx] - Y)
            closer = d < f1
            f2 = np.where(closer, f1, np.minimum(f2, d))
            ids = np.where(closer, jy * cx + jx, ids)
            f1 = np.where(closer, d, f1)
    return f1, f2, ids


def warp(img, dx, dy):
    n = img.shape[0]
    Y, X = np.mgrid[0:n, 0:n]
    return img[(Y + dy).astype(int) % n, (X + dx).astype(int) % n]


def norm01(a):
    return (a - a.min()) / (a.max() - a.min() + 1e-9)


def smooth(a, lo, hi):
    t = np.clip((a - lo) / (hi - lo), 0, 1)
    return t * t * (3 - 2 * t)


def ramp(t, stops):
    t = np.clip(t, 0, 1)
    xs = [s[0] for s in stops]
    return np.stack([np.interp(t, xs, [s[1][c] for s in stops]) for c in range(3)], -1)


def mix(a, b, t):
    return a + (b - a) * t[..., None]


def blur(a, radius):
    """Wrap-around gaussian, so blurred maps still tile."""
    n = a.shape[0]
    f = np.fft.fftfreq(n)
    g = np.exp(-2 * (np.pi * radius) ** 2 * (f[:, None] ** 2 + f[None, :] ** 2))
    return np.real(np.fft.ifft2(np.fft.fft2(a) * g))


# ------------------------------------------------------------------ output ----
def save_surface(name, albedo, height, rough, strength, metal=0.0, ao_strength=1.0):
    n = height.shape[0]
    dx = (np.roll(height, -1, 1) - np.roll(height, 1, 1)) * strength * n / 512
    dy = (np.roll(height, -1, 0) - np.roll(height, 1, 0)) * strength * n / 512
    normal = np.stack([-dx, dy, np.ones_like(dx)], -1)
    normal /= np.linalg.norm(normal, axis=-1, keepdims=True)
    # Cavity-style occlusion: how far a texel sits below its neighbourhood.
    cavity = np.clip((blur(height, n / 64) - height) * 2.2 * ao_strength, 0, 0.75)
    ao = 1 - cavity
    orm = np.stack([ao, np.clip(rough, 0.04, 1), np.broadcast_to(metal, rough.shape)], -1)
    for suffix, data in (("albedo", np.clip(albedo, 0, 255) / 255), ("normal", normal * 0.5 + 0.5), ("orm", orm)):
        Image.fromarray((np.clip(data, 0, 1) * 255).astype(np.uint8)).save(
            OUT / f"{name}_{suffix}.webp", quality=QUALITY, method=5)
    print("surface", name, n)


SURFACES = {}


def surface(fn):
    SURFACES[fn.__name__] = fn
    return fn


# ---------------------------------------------------------------- surfaces ----
@surface
def rock():
    """Weathered sediment: broken strata and spalled faces, cracks only here and there."""
    n = 1024
    wx, wy = fbm(n, 3, 5, 1) * 90, fbm(n, 3, 5, 2) * 60
    Y = np.mgrid[0:n, 0:n][0]
    base = warp(fbm(n, 5, 8, 3, 0.58), wx, wy)
    ridge = warp(fbm(n, 4, 7, 4, 0.52, ridged=True), wx, wy)
    # Strata: thin beds of random hardness, bent by the same warp.
    beds = np.random.default_rng(5).uniform(0, 1, 26)
    pos = ((Y + wy * 0.9 + fbm(n, 4, 4, 6) * 22) % n) / n * 26
    i, f = np.floor(pos).astype(int) % 26, pos % 1
    strata = beds[i] * (1 - smooth(f, 0.78, 1)) + beds[(i + 1) % 26] * smooth(f, 0.78, 1)
    f1, f2, ids = worley(n, 6, 9, 7)
    spall = warp(np.random.default_rng(9).uniform(-1, 1, 54)[ids], wx * 1.3, wy * 1.3)
    crack = 1 - warp(smooth(f2 - f1, 0.0, 0.05), wx * 1.3, wy * 1.3)
    crack *= smooth(warp(fbm(n, 4, 4, 13), wx, wy), 0.02, 0.35)
    h = norm01(0.62 * base + 0.30 * ridge + 0.26 * strata + 0.07 * blur(spall, 2.5)) - 0.30 * crack
    tone = norm01(h + 0.30 * fbm(n, 3, 5, 10) + 0.22 * strata)
    color = ramp(tone, [(0, (62, 56, 50)), (0.35, (106, 96, 84)), (0.65, (144, 131, 114)), (1, (184, 171, 151))])
    ochre = smooth(warp(fbm(n, 3, 5, 11), wx, wy), 0.05, 0.5)
    color = mix(color, color * np.array([1.10, 0.95, 0.79]), ochre * 0.6)
    lichen = smooth(fbm(n, 6, 6, 12), 0.22, 0.42) * smooth(h, 0.35, 0.7)
    color = mix(color, np.array([138, 142, 116.0]), lichen * 0.30)
    save_surface("rock", color, h, 0.95 - 0.14 * h, 6.5)


@surface
def dirt():
    n = 1024
    base = fbm(n, 5, 8, 21, 0.6)
    fine = fbm(n, 40, 4, 29, 0.6)
    f1, _, ids = worley(n, 44, 44, 22)
    rng = np.random.default_rng(23)
    # Most cells hold no stone at all; the rest are chipped, never round.
    size = np.where(rng.random(44 * 44) < 0.30, rng.uniform(0.14, 0.44, 44 * 44), 0)[ids]
    f1 = f1 * (1 + 0.9 * fbm(n, 60, 3, 28))
    pebble = np.where(f1 < size, np.sqrt(np.clip(1 - (f1 / (size + 1e-6)) ** 2, 0, 1)), 0)
    h = norm01(base) * 0.55 + 0.10 * fine + pebble * 0.30 * (size + 0.25)
    color = ramp(norm01(base + 0.35 * fine + 0.5 * fbm(n, 2, 4, 26)), [(0, (74, 56, 40)), (0.5, (112, 88, 63)), (1, (148, 121, 90))])
    shade = rng.uniform(0.72, 1.08, 44 * 44)[ids][..., None] * np.array([124, 108, 90.0])
    color = mix(color, shade, smooth(pebble, 0.05, 0.6) * 0.62)
    save_surface("dirt", color, h, 0.97 - 0.10 * pebble, 4.5)


@surface
def moss():
    n = 1024
    base = fbm(n, 6, 8, 31, 0.6)
    tuft1, _, _ = worley(n, 90, 90, 32)
    tuft2, _, _ = worley(n, 34, 34, 33)
    h = norm01(base) * 0.45 + (1 - np.clip(tuft1, 0, 1)) * 0.3 + (1 - np.clip(tuft2, 0, 1)) * 0.28
    color = ramp(norm01(h + 0.4 * fbm(n, 3, 5, 34)), [(0, (30, 36, 16)), (0.4, (62, 74, 30)), (0.75, (96, 108, 44)), (1, (138, 142, 70))])
    # Fallen leaves and needles, drawn wrapped so the litter tiles.
    img = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    rng = np.random.default_rng(35)
    palette = [(120, 86, 44), (142, 104, 52), (92, 64, 36), (150, 126, 66), (84, 72, 38)]
    for _ in range(900):
        x, y, a, l = rng.uniform(0, n), rng.uniform(0, n), rng.uniform(0, np.pi), rng.uniform(5, 17)
        w = l * rng.uniform(0.16, 0.38)
        c = palette[rng.integers(len(palette))]
        d, p = np.array([np.cos(a), np.sin(a)]), np.array([-np.sin(a), np.cos(a)])
        for ox in (-n, 0, n):
            for oy in (-n, 0, n):
                o = np.array([x + ox, y + oy])
                if -20 < o[0] < n + 20 and -20 < o[1] < n + 20:
                    draw.polygon([tuple(o - d * l), tuple(o + p * w), tuple(o + d * l), tuple(o - p * w)], fill=c + (255,))
    litter = np.asarray(img, float)
    m = litter[..., 3] / 255
    color = mix(color, litter[..., :3] * (0.8 + 0.4 * norm01(base)[..., None]), m * 0.8)
    save_surface("moss", color, h + m * 0.08, 0.97 - 0.05 * h, 3.4)


@surface
def bark():
    """Long interlocking ridges with deep vertical furrows."""
    n = 1024
    wx, wy = fbm(n, 4, 5, 41) * 60, fbm(n, 3, 4, 47) * 90
    furrow = warp(fbm(n, 1, 5, 42, 0.55, stretch=(9, 2), ridged=True), wx, wy)
    plates = warp(fbm(n, 1, 6, 48, 0.55, stretch=(5, 7)), wx, wy)
    grain = warp(fbm(n, 1, 6, 43, 0.62, stretch=(30, 4)), wx * 0.6, wy * 0)
    h = norm01(0.62 * smooth(-furrow, -0.75, 0.25) + 0.30 * plates + 0.16 * grain)
    color = ramp(h + 0.16 * fbm(n, 3, 5, 45), [(0, (44, 33, 25)), (0.35, (82, 64, 49)), (0.75, (122, 100, 79)), (1, (152, 131, 107))])
    green = smooth(fbm(n, 3, 5, 46), 0.12, 0.45)
    color = mix(color, np.array([92, 100, 58.0]), green * 0.35)
    save_surface("bark", color, h, 0.95 - 0.1 * h, 5.0)


@surface
def wood():
    n = 1024
    wx = fbm(n, 2, 4, 51, stretch=(1, 1)) * 13
    grain = warp(fbm(n, 1, 7, 52, 0.62, stretch=(34, 2)), wx, wx * 0)
    rings = np.sin((np.mgrid[0:n, 0:n][1] + warp(fbm(n, 2, 4, 53), wx, wx) * 120) * 2 * np.pi * 24 / n)
    checks = smooth(warp(fbm(n, 1, 6, 54, 0.6, stretch=(22, 2)), wx, wx * 0), 0.34, 0.46)
    h = norm01(0.6 * grain + 0.14 * rings) - 0.5 * checks
    color = ramp(norm01(grain + 0.28 * rings + 0.5 * fbm(n, 2, 4, 55)), [(0, (72, 50, 32)), (0.45, (122, 90, 58)), (1, (172, 138, 96))])
    color = mix(color, np.array([38, 27, 19.0]), checks * 0.85)
    save_surface("wood", color, h, 0.86 - 0.12 * norm01(grain), 2.6)


@surface
def bone():
    n = 512
    base = fbm(n, 4, 7, 61, 0.55)
    f1, f2, _ = worley(n, 7, 9, 62)
    wx = fbm(n, 5, 4, 63) * 34
    crack = 1 - warp(smooth(f2 - f1, 0.0, 0.035), wx, wx)
    crack *= smooth(fbm(n, 4, 4, 66), 0.08, 0.35)  # only a few sutures, not a mosaic
    grain = fbm(n, 1, 6, 67, 0.6, stretch=(16, 3))
    pores, _, _ = worley(n, 60, 60, 64)
    pits = smooth(0.2 - pores, 0, 0.12)
    h = norm01(base) * 0.4 + 0.5 + 0.16 * grain - 0.35 * crack - 0.2 * pits
    color = ramp(norm01(base + 0.35 * grain + 0.4 * fbm(n, 2, 4, 65)), [(0, (146, 122, 88)), (0.45, (196, 176, 138)), (1, (228, 214, 182))])
    color = mix(color, np.array([84, 64, 44.0]), np.clip(crack * 0.6 + pits * 0.4, 0, 1))
    save_surface("bone", color, h, 0.72 + 0.15 * norm01(base), 2.6)


@surface
def scales():
    """Greyscale so each dinosaur can tint it."""
    n = 1024
    f1, f2, ids = worley(n, 46, 46, 71, 0.62)
    edge = smooth(f2 - f1, 0.02, 0.26)
    dome = np.clip(1 - f1 * 1.1, 0, 1) ** 0.6
    wrinkle = fbm(n, 5, 6, 72, 0.55, ridged=True)
    h = edge * (0.45 + 0.4 * dome) + 0.16 * norm01(wrinkle)
    tone = 128 + 46 * (edge - 0.55) + 30 * np.random.default_rng(73).uniform(-1, 1, 46 * 46)[ids] * edge + 44 * fbm(n, 3, 6, 74)
    save_surface("scales", np.repeat(np.clip(tone + 26, 20, 240)[..., None], 3, -1), h, 0.72 - 0.2 * edge * dome, 3.4)


@surface
def metal():
    """Greyscale parkerised gunmetal with edge wear and hairline scratches."""
    n = 512
    img = Image.new("L", (n, n), 0)
    draw = ImageDraw.Draw(img)
    rng = np.random.default_rng(81)
    for _ in range(150):
        x, y, a, l = rng.uniform(0, n), rng.uniform(0, n), rng.normal(0.2, 0.5), rng.uniform(8, 70)
        for ox in (-n, 0, n):
            for oy in (-n, 0, n):
                draw.line([(x + ox, y + oy), (x + ox + np.cos(a) * l, y + oy + np.sin(a) * l)], fill=int(rng.uniform(40, 190)))
    scratch = np.asarray(img, float) / 255
    fine = fbm(n, 48, 3, 82)
    blotch = fbm(n, 3, 6, 83)
    tone = 142 + 16 * fine + 22 * blotch + 70 * scratch
    save_surface("metal", np.repeat(tone[..., None], 3, -1), 0.5 + 0.05 * fine - 0.1 * scratch,
                 0.46 + 0.14 * norm01(blotch) - 0.12 * scratch, 1.2, metal=0.9)


@surface
def polymer():
    n = 512
    f1, _, _ = worley(n, 90, 90, 91)
    fine = fbm(n, 40, 3, 92)
    h = 0.5 + 0.12 * (1 - np.clip(f1, 0, 1)) + 0.04 * fine
    tone = 140 + 10 * fine + 16 * fbm(n, 3, 5, 93)
    save_surface("polymer", np.repeat(tone[..., None], 3, -1), h, 0.66 + 0.1 * norm01(fine), 1.6)


# ----------------------------------------------------------------- foliage ----
def finish_card(name, img, size):
    """Downsample, then bleed colour under the transparent area so mips do not halo."""
    img = img.resize(size, Image.LANCZOS)
    a = np.asarray(img, float)
    alpha = a[..., 3:] / 255
    premultiplied = Image.fromarray(np.concatenate([a[..., :3] * alpha, a[..., 3:]], -1).astype(np.uint8), "RGBA")
    filled = np.zeros_like(a[..., :3]) + (a[..., :3] * alpha).sum((0, 1)) / alpha.sum()
    for r in (48, 16, 6, 2):
        b = np.asarray(premultiplied.filter(ImageFilter.GaussianBlur(r)), float)
        w = b[..., 3:] / 255
        filled = np.where(w > 0.08, b[..., :3] / np.maximum(w, 0.08), filled)
    out = np.concatenate([np.where(alpha > 0.98, a[..., :3], filled), a[..., 3:]], -1)
    Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), "RGBA").save(OUT / f"{name}.webp", quality=90, method=5)
    print("card", name, size)


def leaf(draw, base, angle, length, width, color, rib=True, tip=0.55):
    d, p = np.array([np.sin(angle), -np.cos(angle)]), np.array([np.cos(angle), np.sin(angle)])
    pts = []
    for t in np.linspace(0, 1, 9):
        w = width * np.sin(np.pi * t ** tip) ** 0.8
        pts.append(base + d * length * t + p * w)
    for t in np.linspace(1, 0, 9):
        w = width * np.sin(np.pi * t ** tip) ** 0.8
        pts.append(base + d * length * t - p * w)
    draw.polygon([tuple(q) for q in pts], fill=tuple(int(c) for c in color) + (255,))
    if rib:
        lighter = tuple(int(min(255, c * 1.25 + 10)) for c in color) + (255,)
        draw.line([tuple(base), tuple(base + d * length * 0.92)], fill=lighter, width=max(1, int(width * 0.16)))


def green(rng, base, spread=14):
    j = rng.normal(0, spread)
    return np.clip(np.array(base, float) + np.array([j * 0.8, j, j * 0.4]), 0, 255)


def card_fern():
    W, H = 1024, 2048
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    rng = np.random.default_rng(101)
    cx = W / 2
    count = 34
    for i in range(count):
        t = i / (count - 1)
        y = H * (0.94 - 0.90 * t)
        length = W * 0.47 * (np.sin(np.pi * (0.16 + 0.84 * t) ** 0.8) ** 0.75 + 0.03)
        for side in (-1, 1):
            a = side * (1.36 - 0.55 * t)
            dirv = np.array([np.sin(a), -np.cos(a)])
            steps = max(4, int(length / 22))
            for k in range(steps):
                s = (k + 0.5) / steps
                p = np.array([cx, y]) + dirv * length * s
                ll = (length / steps) * 1.9 * (1.05 - s) + 7
                c = green(rng, (58 + 44 * t, 96 + 40 * t, 34 + 12 * t))
                for ss in (-1, 1):
                    leaf(d, p, a + ss * 1.05, ll, ll * 0.27, c, rib=False)
            d.line([(cx, y), tuple(np.array([cx, y]) + dirv * length)], fill=(96, 120, 52, 255), width=5)
    d.line([(cx, H * 0.995), (cx, H * 0.05)], fill=(104, 92, 48, 255), width=14)
    finish_card("fern_card", img, (512, 1024))


def card_cycad():
    W, H = 1024, 2048
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    rng = np.random.default_rng(102)
    cx = W / 2
    for i in range(46):
        t = i / 45
        y = H * (0.90 - 0.86 * t)
        length = W * 0.48 * np.sin(np.pi * (0.10 + 0.86 * t)) ** 0.55
        for side in (-1, 1):
            leaf(d, np.array([cx, y]), side * (1.18 - 0.7 * t), length, 13 + 5 * np.sin(np.pi * t), green(rng, (52, 88 + 22 * t, 44)), tip=0.8)
    d.line([(cx, H * 0.998), (cx, H * 0.05)], fill=(142, 126, 70, 255), width=16)
    finish_card("cycad_card", img, (512, 1024))


def card_grass():
    W, H = 2048, 1024
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    rng = np.random.default_rng(103)
    for _ in range(150):
        x, l, bend = rng.uniform(W * 0.05, W * 0.95), rng.uniform(H * 0.35, H * 0.95), rng.normal(0, 0.28)
        w, c = rng.uniform(6, 13), green(rng, (92, 116, 46) if rng.random() < 0.8 else (150, 138, 74), 16)
        left, right = [], []
        for t in np.linspace(0, 1, 10):
            px, py = x + bend * l * t * t, H - l * t
            ww = w * (1 - t) ** 0.7
            left.append((px - ww, py))
            right.append((px + ww, py))
        d.polygon(left + right[::-1], fill=tuple(int(v) for v in c * rng.uniform(0.7, 1.1)) + (255,))
    finish_card("grass_card", img, (1024, 512))


def card_leaves():
    """A twig of broad ginkgo-like leaves, for bushes and tree canopies."""
    W, H = 1536, 1536
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    rng = np.random.default_rng(104)
    root = np.array([W / 2, H * 0.98])
    for b in range(9):
        a = -1.15 + 2.3 * b / 8 + rng.normal(0, 0.06)
        L = H * rng.uniform(0.62, 0.92) * (1 - 0.22 * abs(a))
        dirv = np.array([np.sin(a), -np.cos(a)])
        d.line([tuple(root), tuple(root + dirv * L)], fill=(84, 66, 42, 255), width=9)
        for k in range(15):
            s = 0.22 + 0.78 * k / 14
            p = root + dirv * L * s
            aa = a + rng.choice([-1, 1]) * rng.uniform(0.4, 1.2)
            l = rng.uniform(92, 168) * (1.15 - 0.4 * s)
            leaf(d, p, aa, l, l * 0.36, green(rng, (72, 104, 38), 20) * rng.uniform(0.72, 1.15), tip=0.75)
    finish_card("leaves_card", img, (768, 768))


def card_needles():
    """Spiky araucaria (monkey-puzzle) branch - the signature Jurassic conifer."""
    W, H = 1024, 2048
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    rng = np.random.default_rng(105)

    def branch(p, a, L, w):
        dirv = np.array([np.sin(a), -np.cos(a)])
        d.line([tuple(p), tuple(p + dirv * L)], fill=(76, 60, 38, 255), width=int(w))
        for k in range(int(L / 9)):
            s = k / (L / 9)
            for side in (-1, 1):
                l = (52 * (1 - 0.45 * s) + 14) * rng.uniform(0.8, 1.15)
                leaf(d, p + dirv * L * s, a + side * rng.uniform(0.5, 0.95), l, l * 0.15, green(rng, (46, 78, 42), 12), rib=False, tip=0.6)

    branch(np.array([W / 2, H * 0.99]), 0, H * 0.94, 15)
    for i in range(9):
        t = 0.12 + 0.8 * i / 8
        for side in (-1, 1):
            branch(np.array([W / 2, H * (0.99 - 0.94 * t)]), side * (1.0 - 0.32 * t), W * 0.55 * (1 - t * 0.72), 9)
    finish_card("needles_card", img, (512, 1024))


def noise_map():
    """R, G, B: soft tileable noise at three scales. Shaders use it to break up blends."""
    data = np.stack([norm01(fbm(512, 4, 6, 201)), norm01(fbm(512, 9, 5, 202)), norm01(fbm(512, 3, 7, 203, 0.62))], -1)
    Image.fromarray((data * 255).astype(np.uint8)).save(OUT / "noise.webp", quality=92)
    print("noise")


def site_paint():
    """Hand-daubed ochre ring and letter marking each bomb site on the ground."""
    n = 1024
    wear = fbm(n, 9, 6, 111, 0.6)
    strokes = {"a": [((0.36, 0.70), (0.50, 0.29)), ((0.50, 0.29), (0.64, 0.70)), ((0.42, 0.56), (0.58, 0.56))],
               "b": [((0.40, 0.29), (0.40, 0.71)), ((0.40, 0.30), (0.56, 0.33)), ((0.56, 0.33), (0.57, 0.45)), ((0.57, 0.45), (0.40, 0.49)),
                     ((0.40, 0.49), (0.60, 0.54)), ((0.60, 0.54), (0.60, 0.66)), ((0.60, 0.66), (0.40, 0.71))]}
    for letter, lines in strokes.items():
        img = Image.new("L", (n, n), 0)
        d = ImageDraw.Draw(img)
        rng = np.random.default_rng(112)
        for k in range(26):
            r = n * (0.415 + rng.normal(0, 0.007))
            a = rng.uniform(0, 360)
            d.arc((n / 2 - r, n / 2 - r, n / 2 + r, n / 2 + r), a, a + rng.uniform(60, 170), fill=255, width=int(rng.uniform(8, 26)))
        for (x0, y0), (x1, y1) in lines:
            for k in range(7):
                j = rng.normal(0, 0.007, 4)
                d.line([(n * (x0 + j[0]), n * (y0 + j[1])), (n * (x1 + j[2]), n * (y1 + j[3]))], fill=255, width=int(rng.uniform(16, 34)))
        mask = np.asarray(img.filter(ImageFilter.GaussianBlur(3)), float) / 255
        alpha = smooth(mask - 0.55 * norm01(-wear), 0.05, 0.4) * 0.9
        color = np.broadcast_to(np.array([232, 196, 120.0]) if letter == "a" else np.array([226, 214, 190.0]), (n, n, 3))
        out = np.concatenate([color * (0.85 + 0.3 * norm01(wear)[..., None]), alpha[..., None] * 255], -1)
        Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), "RGBA").resize((512, 512), Image.LANCZOS).save(OUT / f"site_{letter}.webp", quality=88)
    print("site paint")


CARDS = {"noise": noise_map, "site_paint": site_paint, "fern": card_fern, "cycad": card_cycad, "grass": card_grass, "leaves": card_leaves, "needles": card_needles}

if __name__ == "__main__":
    from concurrent.futures import ProcessPoolExecutor
    OUT.mkdir(parents=True, exist_ok=True)
    jobs = [f for k, f in {**SURFACES, **CARDS}.items() if not ONLY or k in ONLY]
    with ProcessPoolExecutor(4) as pool:
        for job in [pool.submit(f) for f in jobs]:
            job.result()
