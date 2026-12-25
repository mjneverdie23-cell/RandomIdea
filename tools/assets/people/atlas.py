"""Rocketbox TGA textures -> one 1024 atlas per person (body left 640x1024, head 384x640, hair cards 384x384 with alpha).  python atlas.py Name:player ..."""
import sys, glob, numpy as np, os
from PIL import Image, ImageFilter
A = '/home/user/microsoft/microsoft-rocketbox/Assets/Avatars/'; OUT = '/home/user/RandomIdea/public/models/people/'
def load(d, k):
    f = [x for x in glob.glob(d + '/Textures/*') if k in x.lower() and x.lower().endswith(('.tga', '.png'))]; return Image.open(f[0]) if f else None
for a in sys.argv[1:]:
    name, *opt = a.split(':'); d = A + ('Adults/' if '_Adult_' in name else 'Professions/') + name; S = 2048 if 'player' in opt else 1024; q = S // 1024; im = Image.new('RGBA', (S, S), (0, 0, 0, 255))
    b, h, o = (load(d, k + '_color') for k in ('body', 'head', 'opacity'))
    im.paste(b.convert('RGB').resize((640 * q, 1024 * q), Image.LANCZOS), (0, 0)); im.paste(h.convert('RGB').resize((384 * q, 640 * q), Image.LANCZOS), (640 * q, 0))
    if o:
        o = o.convert('RGBA'); c = np.asarray(o.resize((384 * q, 384 * q), Image.LANCZOS)).copy(); al = Image.fromarray(c[..., 3]); rgb = Image.fromarray(c[..., :3]); m = c[..., 3:4] / 255.
        bl = np.asarray(Image.fromarray((c[..., :3] * m).astype(np.uint8)).filter(ImageFilter.GaussianBlur(8 * q))).astype(float); bw = np.asarray(al.filter(ImageFilter.GaussianBlur(8 * q))).astype(float)[..., None] / 255 + 1e-3; c[..., :3] = np.where(m > .35, c[..., :3], np.clip(bl / bw, 0, 255)); im.paste(Image.fromarray(c), (640 * q, 640 * q))
    b1 = np.asarray(b.convert('RGB').resize((64, 64))).astype(float); print(name, b.size, h.size, o and o.size, 'body mean', b1.mean((0, 1)).round())
    im.save(f'{OUT}{name}.webp', quality=88 if S == 2048 else 87, alpha_quality=75, method=5); print(os.path.getsize(f'{OUT}{name}.webp') // 1024, 'KB')
