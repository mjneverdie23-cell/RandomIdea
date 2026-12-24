"""Where the centre of mass of the standing figure is, and how far she can lean before she falls over (all parts solid, same plastic)."""
import io, contextlib, numpy as np, pose
with contextlib.redirect_stdout(io.StringIO()): z0 = pose.build()
m, c, st = 0, np.zeros(3), None
for n, bs, M in pose.obj:
    for _, b, _ in bs:
        w = pose.world(b, M); m += w.volume; c += w.volume * w.center_mass; st = M[:3, 3] if n == 'stand' else st
c /= m; off = np.hypot(*(c - st)[:2]); h = c[2] - z0 + 4.2; print(f'centre of mass {off:.1f} mm beside the middle of the stand, {h:.0f} mm high; falls beyond {np.degrees(np.arctan2(36 - off, h)):.0f} degrees')
