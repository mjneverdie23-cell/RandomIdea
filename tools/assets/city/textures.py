"""Procedural facade and roof textures for src/city (original work, CC0). Run: python tools/assets/city/textures.py
Writes strips of 512 px layers, row 0 = bottom of the layer:
  walls.webp  R brightness (128 = 1.0), G/B tangent normal xy;  wallsa.webp  tint mask (0 = own grey, 255 = building colour)
  windows.webp R brightness, G glass mask, B tint mask;         windowsa.webp coverage
Layer order must match src/city/config.ts."""
import os
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
S, SS = 512, 1024
OUT = os.path.join(os.path.dirname(__file__), '../../../public/textures/city')
R = np.random.default_rng(7)

def noise(freq, oct=3, seed=0, aniso=(1, 1)):
    """Tileable value noise in -1..1; freq = features per tile."""
    r = np.random.default_rng(seed); out = np.zeros((SS, SS)); a = 1; t = 0
    for o in range(oct):
        fy, fx = max(1, int(freq * aniso[0] * 2**o)), max(1, int(freq * aniso[1] * 2**o))
        if fy > SS or fx > SS: break
        g = r.random((fy, fx)) * 2 - 1
        yy, xx = np.meshgrid(np.arange(SS) / SS * fy, np.arange(SS) / SS * fx, indexing='ij')
        out += a * ndi.map_coordinates(g, [yy, xx], order=1, mode='grid-wrap'); t += a; a *= .5
    return out / t
yy, xx = np.meshgrid((np.arange(SS) + .5) / SS, (np.arange(SS) + .5) / SS, indexing='ij')   # y up, 0..1
def down(a): return a.reshape(S, 2, S, 2).mean((1, 3))
walls, wmask = [], []
def wall(h, lum, tile, tint=None, strength=1.):
    px = tile / SS; hh = ndi.gaussian_filter(h, 1, mode='wrap')
    nx = -(np.roll(hh, -1, 1) - np.roll(hh, 1, 1)) / (2 * px) * strength; ny = -(np.roll(hh, -1, 0) - np.roll(hh, 1, 0)) / (2 * px) * strength
    l = 1 / np.sqrt(1 + nx**2 + ny**2); f = lambda v: np.clip(down(v) * 255, 0, 255).astype(np.uint8)
    walls.append(np.dstack([f(lum * .5), f(nx * l * .5 + .5), f(ny * l * .5 + .5)])); wmask.append(f(np.ones((SS, SS)) if tint is None else tint))

SRC = '/home/user/assets-src/ground/acg/img/'                                 # ambientCG scans, CC0 (see docs/credits/city.md)
def scan(id, size, boards=0, sat=False, gain=1., nk=1.):
    """Photo scan -> layer: brightness relative to its mean, OpenGL normals; boards = roll each board sideways to hide repeats."""
    import glob
    c = Image.open(glob.glob(f'{SRC}{id}_*_Color.jpg')[0]).convert('RGB'); n = Image.open(glob.glob(f'{SRC}{id}_*_NormalGL.jpg')[0]).convert('RGB')
    f = lambda im: np.flipud(np.asarray(im.resize((SS, int(SS * im.size[1] / im.size[0])), Image.LANCZOS), float) / 255)
    c, n = f(c), f(n); k = SS // c.shape[0]; c, n = np.tile(c, (k, 1, 1)), np.tile(n, (k, 1, 1)); lum = c.mean(2); hi = ndi.gaussian_filter(lum, SS / 5, mode='wrap'); lum = lum / (.35 * lum.mean() + .65 * hi)
    if boards:
        r = np.random.default_rng(3); e = np.round(np.linspace(0, SS, boards + 1)).astype(int)
        for a, b in zip(e[:-1], e[1:]): q = r.integers(SS); lum[a:b] = np.roll(lum[a:b], q, 1) * (.97 + .06 * r.random()); n[a:b] = np.roll(n[a:b], q, 1)
    t = np.ones((SS, SS))
    if sat: sa = c.max(2) - c.min(2); t = np.clip((sa - np.percentile(sa, 4)) / (np.median(sa) - np.percentile(sa, 4)) * 1.2, .1, 1)
    f = lambda v: np.clip(down(v) * 255, 0, 255).astype(np.uint8); lum = 1 + (lum - 1) * gain; nn = .5 + (n - .5) * nk
    walls.append(np.dstack([f(lum * .5), f(nn[..., 0]), f(nn[..., 1])])); wmask.append(f(t))
def cell_rand(ix, iy, seed, n=64): return np.random.default_rng(seed).random((n, n))[iy.astype(int) % n, ix.astype(int) % n]
def boards(n, tile, seed, wear=.05, lip=.016):
    f = yy * n; i = np.floor(f); t = f - i                                    # t = 0 at the lower edge of a board
    off = np.random.default_rng(seed).random(n)[i.astype(int) % n]; joint = np.abs(((xx + off) % 1) - .5) < .0012
    h = lip * (1 - t); shadow = np.clip((t - .9) / .1, 0, 1)
    lum = 1 + .05 * (cell_rand(i * 0, i, seed + 1) - .5) + wear * noise(6, 4, seed + 2, (2, .5)) + .035 * noise(60, 2, seed + 3, (2, .08)) - .5 * shadow**2 - .25 * joint
    return h - .004 * joint, lum
# 0 horizontal cladding, 1 vertical cladding
scan('WoodSiding009', 2.4, 16)
f = xx * 12; i = np.floor(f); t = f - i; bat = (np.abs(t - .5) < .16).astype(float); e = np.clip(1 - np.abs(np.abs(t - .5) - .18) / .035, 0, 1) * (np.abs(t - .5) > .16)
wall(.02 * ndi.gaussian_filter(bat, 2), 1 + .05 * (cell_rand(i, i * 0, 5) - .5) + .05 * noise(5, 4, 6, (.5, 2)) + .03 * noise(60, 2, 7, (.08, 2)) - .42 * e, 2.4)
# 2 plaster
wall(.0016 * noise(90, 3, 11) + .004 * noise(8, 2, 12), 1 + .05 * noise(3, 5, 13) + .05 * noise(7, 4, 14, (.4, 1.6)) + .02 * noise(180, 2, 15), 4.)
# 3 brick
scan('Bricks025', 1.5, sat=True)
# 4 concrete panels 3 x 3 m
ed = np.minimum(np.minimum(xx, 1 - xx), np.minimum(yy, 1 - yy)) * 3; jt = np.clip((ed - .008) / .008, 0, 1)
wall(.012 * jt + .0012 * noise(120, 3, 31), .45 + .55 * jt + .05 * noise(3, 5, 32) + .05 * noise(9, 4, 33, (.3, 2)) + .04 * noise(200, 2, 34), 3.)
# 5 corrugated steel
c = np.cos(xx * 16 * 2 * np.pi); wall(.014 * np.tanh(c * 2.2), .96 + .06 * np.tanh(c * 2.2) + .03 * noise(4, 4, 41, (.4, 2)), 1.92)
# 6 rubble stone, 7 ashlar
scan('Bricks100', 3., gain=.8)
rows, cols = 5, 3; f = yy * rows; i = np.floor(f); t = f - i; g = xx * cols + .5 * (i % 2); j = np.floor(g); s = g - j
ed = np.minimum(np.minimum(t, 1 - t) * .6, np.minimum(s, 1 - s) * 1.); br = np.clip((ed - .006) / .012, 0, 1); v = cell_rand(j % cols, i, 61)
wall(.012 * br + .0025 * noise(70, 4, 62), .7 * (1 - br) + br * (.86 + .24 * v) + .08 * noise(40, 4, 63), 3.)
# 8 pantiles, 9 slate
scan('RoofingTiles012B', 3., gain=1.25, nk=1.5); scan('RoofingTiles003', 2.8, gain=.45)
# 10 roofing membrane, 11 standing seam metal, 12 old weathered planks
ed = np.abs((xx * 8) % 1 - .5); sm = np.clip((ed - .485) / .01, 0, 1); pud = np.clip(noise(3, 4, 91) * 2.2 - .5, 0, 1)
wall(.006 * sm + .001 * noise(160, 2, 92), 1 - .12 * sm - .22 * pud + .09 * noise(5, 5, 93) + .05 * noise(200, 2, 94), 8.)
ed = np.abs((xx * 6) % 1 - .5); sm = np.clip((ed - .46) / .02, 0, 1); wall(.03 * sm, 1 + .10 * sm + .07 * noise(4, 5, 95, (.5, 2)) - .25 * np.clip(1 - np.abs(ed - .45) / .012, 0, 1), 2.4)
h, l = boards(11, 2.4, 101, .16, .022); wall(h + .003 * noise(80, 3, 102, (2, .06)), l + .10 * noise(50, 3, 103, (2, .06)) + .08 * cell_rand(yy * 0, np.floor(yy * 11), 104) - .04, 2.4)

wins, wcov = [], []
class Win:
    """Draw in metres, origin bottom-left. Channels: brightness, glass, tint, coverage."""
    def __init__(s, w, h): s.w, s.h = w, h; s.l = np.full((SS, SS), .92); s.g = np.zeros((SS, SS)); s.t = np.zeros((SS, SS)); s.c = np.ones((SS, SS)); s.X, s.Y = xx * w, yy * h
    def m(s, x0, y0, x1, y1): return (s.X >= x0) & (s.X < x1) & (s.Y >= y0) & (s.Y < y1)
    def edge(s, m, k=.62, up=True):
        """Dark line just outside a raised part, light top edge: cheap bevel."""
        o = ndi.binary_dilation(m, iterations=max(1, int(.012 / s.h * SS))) & ~m; s.l[o] *= k
    def rect(s, x0, y0, x1, y1, l=1., t=None, bevel=True):
        m = s.m(x0, y0, x1, y1); s.l[m] = l; s.g[m] = 0
        if t is not None: s.t[m] = t
        if bevel: s.edge(m)
    def glass(s, x0, y0, x1, y1, mask=None):
        m = s.m(x0, y0, x1, y1) if mask is None else mask; s.g[m] = 1; s.t[m] = 0
        dt = np.minimum(np.minimum(s.X - x0, x1 - s.X), y1 - s.Y)      # shade from the frame above and beside
        s.l[m] = np.clip(.45 + dt / .16, .45, 1)[m]
    def panes(s, x0, y0, x1, y1, nx, ny, fr=.05, bar=.03):
        """Sash with frame fr and nx x ny panes."""
        s.rect(x0, y0, x1, y1, .97); w = (x1 - x0 - 2 * fr - (nx - 1) * bar) / nx; h = (y1 - y0 - 2 * fr - (ny - 1) * bar) / ny
        for i in range(nx):
            for j in range(ny): a, b = x0 + fr + i * (w + bar), y0 + fr + j * (h + bar); s.glass(a, b, a + w, b + h)
    def done(s):
        s.l += .02 * noise(80, 2, len(wins)); f = lambda v: np.clip(down(v) * 255, 0, 255).astype(np.uint8)
        wins.append(np.dstack([f(s.l * .85), f(s.g), f(s.t)])); wcov.append(f(s.c))
def casing(w, h, b=.11, sill=.07, head=.05):
    W = Win(w, h); W.rect(0, sill, w, h, .93, bevel=False); W.rect(0, 0, w, sill, .99); W.rect(0, h - b - head, w, h, .97); W.rect(0, h - head, w, h, 1.03); return W
# 0 old timber: two casements with transom lights
W = casing(1.25, 1.65); W.panes(.12, .09, .615, 1.06, 1, 1); W.panes(.635, .09, 1.13, 1.06, 1, 1); W.panes(.12, 1.10, .615, 1.48, 1, 1); W.panes(.635, 1.10, 1.13, 1.48, 1, 1); W.done()
# 1 small-paned sash 2 x (2x3)
W = casing(1.2, 1.5); W.panes(.12, .09, .59, 1.34, 2, 3, .045, .025); W.panes(.61, .09, 1.08, 1.34, 2, 3, .045, .025); W.done()
# 2 modern timber window
W = casing(1.5, 1.35, .08, .05, .02); W.panes(.1, .07, 1.02, 1.24, 1, 1, .05); W.panes(1.05, .07, 1.4, 1.24, 1, 1, .05); W.done()
# 3 townhouse: tall window, moulded surround and cornice
W = Win(1.5, 2.35); W.rect(0, 0, 1.5, 2.35, .9, bevel=False); W.rect(.0, .0, 1.5, .12, 1.02); W.rect(.1, .12, 1.4, 2.12, .97); W.rect(0, 2.2, 1.5, 2.35, 1.04); W.rect(.06, 2.12, 1.44, 2.2, .86)
W.panes(.24, .16, .74, 1.4, 1, 2, .05); W.panes(.76, .16, 1.26, 1.4, 1, 2, .05); W.panes(.24, 1.45, .74, 2.02, 1, 1, .05); W.panes(.76, 1.45, 1.26, 2.02, 1, 1, .05); W.done()
# 4 office ribbon, 5 curtain wall
W = Win(3., 1.7); W.l[:] = .3; W.glass(.05, .06, 1.96, 1.64); W.glass(2.02, .06, 2.95, 1.64); W.done()
W = Win(1.5, 3.4); W.l[:] = .35; W.glass(.03, .8, 1.47, 3.36); W.g[W.m(.03, .04, 1.47, .74)] = .75; W.l[W.m(.03, .04, 1.47, .74)] = .5; W.done()
# 6 gothic lancet with tracery
W = Win(1.6, 4.2); cx, r = .8, 1.45; sp = 2.75
def arch(k): return (np.hypot(W.X - (cx - (r - .8)) , np.maximum(W.Y - sp, 0)) < r - k) & (np.hypot(W.X - (cx + (r - .8)), np.maximum(W.Y - sp, 0)) < r - k) & (W.Y > k)
W.c = arch(0).astype(float); W.l[:] = .8; inn = arch(.17); W.edge(inn, .7); W.g[inn] = 1; W.l[inn] = .7
for a in (.8,): b = (np.abs(W.X - a) < .04) & inn; W.g[b] = 0; W.l[b] = .85
b = (np.abs(((W.Y) % .48) - .02) < .012) | (np.abs((W.X % .2)) < .008); b &= inn; W.g[b] = .3; W.l[b] = .3; q = np.abs(np.hypot(W.X - .8, W.Y - 3.15) - .3) < .035; W.g[q & inn] = 0; W.l[q & inn] = .85; W.done()
# 7 industrial steel grid
W = Win(2.4, 1.6); W.l[:] = .3
for i in range(6):
    for j in range(4): W.glass(.04 + i * .39, .04 + j * .385, .4 + i * .39, .395 + j * .385)
W.done()
# 8 panelled timber door with toplight, 1.3 x 2.55
W = Win(1.3, 2.55); W.rect(0, 0, 1.3, 2.55, .95, bevel=False); W.rect(.0, 2.45, 1.3, 2.55, 1.05); W.rect(.14, .03, 1.16, 2.1, .9, 1); W.panes(.14, 2.14, 1.16, 2.42, 3, 1, .04, .03)
for x in (.24, .69): W.rect(x, .18, x + .37, .82, 1.02, 1); W.glass(x + .02, 1.02, x + .35, 1.9)
W.rect(.2, .95, .24, 1.12, .35); W.done()
# 9 shopfront 3.2 x 2.9 (stall riser tinted), 10 glazed double door 2.0 x 2.7
W = Win(3.2, 2.9); W.t[:] = 1; W.l[:] = .85; W.rect(.08, .08, 3.12, .42, .95, 1); W.glass(.1, .5, 1.56, 2.25); W.glass(1.64, .5, 3.1, 2.25)
for i in range(4): W.glass(.1 + i * .755, 2.33, .83 + i * .755, 2.82)
W.done()
W = Win(2., 2.7); W.t[:] = 1; W.l[:] = .8; W.glass(.12, .28, .96, 2.05); W.glass(1.04, .28, 1.88, 2.05); W.glass(.12, 2.15, 1.88, 2.6)
for x in (.88, 1.08): W.rect(x, .95, x + .04, 1.35, 1.2, 0)
W.done()
# 11 garage door 2.5 x 2.2
W = Win(2.5, 2.2); W.t[:] = 1; W.rect(0, 0, .1, 2.2, 1, 0); W.rect(2.4, 0, 2.5, 2.2, 1, 0); W.rect(0, 2.1, 2.5, 2.2, 1, 0)
for j in range(4): W.rect(.1, .02 + j * .52, 2.4, .5 + j * .52, .93, 1)
for j in range(3):
    for i in range(4): W.rect(.2 + i * .55, .12 + j * .52, .65 + i * .55, .4 + j * .52, 1., 1)
for i in range(4): W.glass(.2 + i * .55, 1.7, .65 + i * .55, 1.95)
W.done()
# 12 balcony door with window 2.4 x 2.15
W = casing(2.4, 2.15, .06, .03, .02); W.panes(.07, .05, .85, 2.06, 1, 1, .06); W.panes(.95, .75, 2.33, 2.06, 1, 1, .05); W.rect(.95, .05, 2.33, .72, .9); W.done()
# 13 loft hatch / warehouse shutters with planks, 14 round-arched window, 15 grille / louvre
W = Win(1.5, 2.1); W.t[:] = 1; W.rect(0, 0, .12, 2.1, 1.05, 0); W.rect(1.38, 0, 1.5, 2.1, 1.05, 0); W.rect(0, 1.98, 1.5, 2.1, 1.05, 0)
for i in range(8): W.rect(.12 + i * .1575, .02, .27 + i * .1575, 1.96, .85 + .1 * R.random(), 1)
W.rect(.735, .02, .765, 1.96, .3); W.rect(.14, .35, 1.36, .43, .35, 0); W.rect(.14, 1.5, 1.36, 1.58, .35, 0); W.done()
W = Win(1.4, 2.6); a = lambda k: (np.abs(W.X - .7) < .7 - k) & (W.Y > k) & ((W.Y < 1.9) | (np.hypot(W.X - .7, W.Y - 1.9) < .7 - k)); W.c = a(0).astype(float); W.l[:] = .97; g = a(.14); W.edge(g); W.g[g] = 1; W.l[g] = .8
b = g & ((np.abs(W.X - .7) < .03) | (np.abs((W.Y % .62) - .31) < .018) | (np.abs(np.hypot(W.X - .7, W.Y - 1.9) - .3) < .015) & (W.Y > 1.9)); W.g[b] = 0; W.l[b] = 1; W.done()
W = Win(1.2, 1.2); W.l[:] = .5
for i in range(10): W.rect(.06, .06 + i * .11, 1.14, .13 + i * .11, .8)
W.done()

for nm, a in (('walls', walls), ('windows', wins)): Image.fromarray(np.concatenate(a)).save(f'{OUT}/{nm}.webp', quality=95, method=6)
for nm, a in (('wallsa', wmask), ('windowsa', wcov)): Image.fromarray(np.concatenate(a)).save(f'{OUT}/{nm}.webp', quality=80, method=6)
print(len(walls), len(wins), {f: os.path.getsize(f'{OUT}/{f}') // 1024 for f in os.listdir(OUT)})
import sys
if len(sys.argv) > 1:
    sheet = lambda a, n: np.concatenate([np.concatenate([np.flipud(x)[::2, ::2] for x in a[i:i + n]] + [np.zeros((256, 256 * (n - len(a[i:i + n])), 3), np.uint8)], 1) for i in range(0, len(a), n)])
    Image.fromarray(np.concatenate([sheet(walls, 8), sheet(wins, 8)])).save(sys.argv[1])
