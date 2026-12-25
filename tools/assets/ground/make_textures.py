"""Packs 16 CC0 ambientCG scans into two 4x4 atlases for src/ground (512 px per layer).
albedo.webp = colour; relief.webp = grey, three stacked atlases: normal x, normal y (GL), height.
Source folder: ambientCG 1K JPG sets, e.g. from https://huggingface.co/datasets/nyuuzyou/ambientcg
Run: python -I tools/assets/ground/make_textures.py <folder with Id_1K-JPG_Color.jpg ...>"""
import sys, os
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
SRC, OUT, S = sys.argv[1], os.path.join(os.path.dirname(__file__), '../../../public/textures/ground'), 512
# name, brightness, saturation, tint
L = [('Asphalt015', .62, .5, (1, 1, 1.01)), ('PavingStones070', .8, .45, (1, 1, 1.02)), ('PavingStones006', .95, .6, (1, 1, 1)), ('Gravel002', .85, .8, (1, .99, .96)),
     ('Ground044', .95, .9, (1, 1, 1)), ('Grass004', .95, .95, (1, 1, .9)), ('Ground047', .95, .9, (1, 1, 1)), ('Rock028', 1.25, .6, (1, 1, 1)),
     ('Ground027', .8, .8, (1, 1, 1)), ('Gravel020', .8, .8, (1, .98, .95)), ('Planks006', .95, .8, (1, 1, 1)), ('Concrete031', 1.35, .7, (1, 1, 1)),
     ('Bricks076B', 1.2, .55, (1, 1, 1.02)), ('Bricks044', .95, .6, (1, 1, 1)), ('Moss003', .6, .8, (1, 1, .9)), ('Asphalt026B', 1.15, .5, (1, 1, 1))]
def load(n, m, mode):
    p = f'{SRC}/{n}_1K-JPG_{m}.jpg'
    return np.asarray(Image.open(p).convert(mode).resize((S, S), Image.LANCZOS), np.float32) / 255
def flat(a, sig, k):      # remove large blotches so the tile does not show
    lo = ndi.gaussian_filter(a, (sig, sig) + (0,) * (a.ndim - 2), mode='wrap'); return a - k * (lo - a.mean((0, 1)))
alb = np.zeros((4 * S, 4 * S, 3)); rel = np.zeros((12 * S, 4 * S))
for i, (n, b, s, t) in enumerate(L):
    r, c = divmod(i, 4); q = np.s_[r * S:r * S + S, c * S:c * S + S]
    a = flat(load(n, 'Color', 'RGB'), 60, .75); g = a.mean(2, keepdims=True); a = np.clip((g + (a - g) * s) * b * np.array(t), 0, 1); alb[q] = a
    N = load(n, 'NormalGL', 'RGB'); h = load(n, 'Displacement', 'L'); h = flat(h, 60, .8); lo, hi = np.percentile(h, [1, 99]); h = np.clip((h - lo) / max(hi - lo, .02), 0, 1)
    for k, v in enumerate((N[..., 0], N[..., 1], h)): rel[k * 4 * S + r * S:k * 4 * S + r * S + S, c * S:c * S + S] = v
    print(i, n, (a.mean((0, 1)) * 255).round(), 'normal spread', N[..., 0].std().round(3))
Image.fromarray((alb * 255).astype(np.uint8)).save(f'{OUT}/albedo.webp', quality=80, method=6)
Image.fromarray((rel * 255).astype(np.uint8)).save(f'{OUT}/relief.webp', quality=72, method=6)
