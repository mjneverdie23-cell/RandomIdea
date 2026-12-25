"""Writes concept.sculta from the traced outlines (shape.py). Millimetres, 1 stud = 8 mm, blade lying flat, Z up."""
import math, numpy as np, shape as h
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union
K = 8 / h.U; X0, Y0 = 560, 860
def pts(ring): return '[' + ', '.join(f'({(x - X0) * K:.2f}, {(Y0 - y) * K:.2f})' for x, y in ring) + ']'
out = ['# Draven-style axe: concept model for the brick build. Made by make_concept.py from the traced outlines in shape.py.', 'units("mm")']
COL = {'silver': '0.78, 0.80, 0.82', 'black': '0.012, 0.011, 0.014', 'dark': '0.075, 0.06, 0.075', 'mid': '0.17, 0.14, 0.17', 'light': '0.36, 0.33, 0.36'}
def part(name, g, z0, z1, col, bevel=0):
    gs = [p for p in (g.geoms if isinstance(g, MultiPolygon) else [g]) if p.area > 60]; ps = []
    for p in gs:
        p = p.simplify(0.6); ho = ', holes=[' + ', '.join(pts(list(r.coords)[:-1]) for r in p.interiors) + ']' if p.interiors else ''
        ps.append(f'extrude2d({pts(list(p.exterior.coords)[:-1])}, {z0}, {z1}{ho})' + (f' | bevel("top_rim", {bevel})' if bevel else ''))
    m = 'metallic=0.7, roughness=0.32' if col in ('silver', 'light') else 'metallic=0.35, roughness=0.42'
    out.append(f'{name} = ' + (ps[0] if len(ps) == 1 else 'union([' + ', '.join(ps) + '])') + f' | mat("{col}", color=({COL[col]}), {m})')
P = lambda q: Polygon(q).buffer(0)
O, C, SH, ST = P(h.outline), P(h.core), P(h.shaft), P(h.strap); steel = O.difference(unary_union([SH, ST]).buffer(2)); 
part('edge_low', steel, 0, 5, 'silver'); part('edge_high', steel.buffer(-11), 5, 8.4, 'silver', 2.8)
part('core', C.buffer(2), 0, 13, 'black', 1.2); part('core_line', C.buffer(4).difference(C.buffer(-5)).difference(unary_union([SH, ST]).buffer(3)), 0, 13.6, 'silver')
ln = unary_union([LineString(l).buffer(4.6, cap_style=2, join_style=2) for l in h.lines]).intersection(C.buffer(-8)); part('inlay', ln, 10, 14.2, 'light')
notch = unary_union([P([(515, y), (541, y), (541, y + 26), (515, y + 26)]) for y in range(846, 1180, 52)])
part('shaft', SH.difference(notch).buffer(0), 0, 17, 'mid', 1.6); part('shaft_ridge', P([(560, 770), (580, 770), (652, 985), (700, 1050), (640, 1110), (610, 1110)]), 14, 19, 'light', 1)
part('strap', ST, 0, 17, 'dark', 1.4); part('strap_band', P(h.band), 14, 19, 'light', 1)
part('hubs', unary_union([P(q) for q in h.hubs]), 3, 23, 'dark', 1)
part('spear_rim', unary_union([P(q) for q in h.spears]), 14, 24, 'silver', 2); part('spear_in', unary_union([P(q).buffer(-13, join_style=2) for q in h.spears]), 20, 25.4, 'dark', .6)
part('feathers', unary_union([P(q) for q in h.feathers]), 7, 12, 'mid', 1.6)
veins = [LineString([(352, 474), (245, 525), (60, 655)]), LineString([(392, 600), (280, 665), (130, 780)]), LineString([(446, 728), (390, 790), (290, 868)])]; part('veins', unary_union([v.buffer(3.2, cap_style=2) for v in veins]), 10, 13, 'light')
c = Point(*h.RING['c']); wedge = P([h.RING['c']] + [(h.RING['c'][0] + 400 * math.cos(math.radians(a)), h.RING['c'][1] + 400 * math.sin(math.radians(a))) for a in np.linspace(*h.RING['gap'], 12)])
an = lambda a, b: c.buffer(b, 48).difference(c.buffer(a, 48)).difference(wedge)
part('ring_outer', an(136, 190), 0, 13, 'dark', 1.4); part('ring_line', an(126, 142), 0, 14.4, 'silver', 1); part('ring_inner', an(104, 128), 0, 12, 'mid', 1)
part('spikes', unary_union([P(q) for q in h.spikes]), 2, 10, 'silver', 2.4); part('spikes_in', unary_union([P(q).buffer(-15, join_style=2) for q in h.spikes]), 8, 11.4, 'dark', .5)
out.append(f'grip = union([cyl(9.6, 62, segs=40, axis="y") | scale(1, 1, 0.8)] + [cyl(11, 3, segs=40, axis="y") | scale(1, 1, 0.8) | move(0, -24 + 12 * k, 0) for k in range(5)]) | move({(625 - X0) * K:.2f}, {(Y0 - 1430) * K:.2f}, 7) | mat("dark", color=({COL["dark"]}), metallic=0.35, roughness=0.42)')
open('concept.sculta', 'w').write('\n'.join(out) + '\n')
