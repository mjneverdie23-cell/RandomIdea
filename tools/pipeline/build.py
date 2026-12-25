"""Stage 2: turn the cached open data into compact game data in public/data (~1 min, no network)."""
import collections, json, math, struct, sys, time
import cv2, numpy as np, shapely, pyarrow.parquet as pq
from scipy import ndimage as ndi
from scipy.spatial import cKDTree
import scipy.sparse as sparse
from scipy.sparse import csgraph
from scipy.sparse.linalg import spsolve
from shapely import wkb, STRtree
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import substring
from rasterio.features import rasterize
from rasterio.transform import from_origin
from common import *

T0 = time.time()
def log(*a): print(f'[{time.time()-T0:5.1f}s]', *a, flush=True)
WORLD = box(-HALF, -HALF, HALF, HALF)
rng = np.random.default_rng(5)
def rows(n): return pq.read_table(f'{CACHE}/{n}.parquet').to_pylist()
def name(r): return (r.get('names') or {}).get('primary')
def geom(r): return project(wkb.loads(r['geometry']))
def polys(g):
    if g.is_empty: return []
    if g.geom_type == 'Polygon': return [g]
    return [p for p in getattr(g, 'geoms', []) if p.geom_type == 'Polygon']
def r1(v): return round(float(v), 1)
def r2(v): return round(float(v), 2)

# ------------------------------------------------------------------ elevation
def dem_sampler(nm):
    d = np.load(f'{CACHE}/{nm}.npz'); h, x0, y0, z = d['h'], int(d['x0']), int(d['y0']), int(d['z'])
    f = ndi.spline_filter(h, order=3, mode='nearest')
    def s(x, zz):
        lon, lat = to_lonlat(x, zz); n = 2 ** z
        px = ((lon + 180) / 360 * n - x0) * 256 - .5
        py = ((1 - np.arcsinh(np.tan(np.radians(lat))) / math.pi) / 2 * n - y0) * 256 - .5
        return ndi.map_coordinates(f, [py, px], order=3, prefilter=False, mode='nearest')
    return s
ax = np.linspace(-HALF, HALF, N); GX, GZ = np.meshgrid(ax, ax)     # H[iz, ix]
H = dem_sampler('dem_near')(GX.ravel(), GZ.ravel()).reshape(N, N).astype(np.float32)
H = ndi.gaussian_filter(H, .8); log('dem', H.min(), H.max())
def hs(x, z, A=None):
    A = H if A is None else A
    return ndi.map_coordinates(A, [(np.atleast_1d(z) + HALF) / STEP, (np.atleast_1d(x) + HALF) / STEP], order=1, mode='nearest')

# ------------------------------------------------------------------ water: signed distance field + lakes
sea, lakes = [], []
for r in rows('water'):
    if r['class'] in ('sea', 'bay', 'strait', 'cape', 'waterfall', 'swimming_pool', 'drain', 'ditch'): continue
    for p in polys(geom(r).intersection(box(-HALF - 200, -HALF - 200, HALF + 200, HALF + 200)).buffer(0)):
        if r['subtype'] == 'ocean': sea.append(p); continue
        if p.area < 60: continue
        b = np.array(p.exterior.coords); lvl = float(np.percentile(hs(b[:, 0], b[:, 1]), 25))
        if lvl < 1.4 or name(r) in ('Store Lungegårdsvannet', 'Store Lungegårdsvann'): sea.append(p)
        else: lakes.append(dict(n=name(r), lvl=lvl - .3, g=p))
piers = [q for r in rows('infrastructure') if r['class'] in ('pier', 'boardwalk') for g in [geom(r)] for q in polys(g if 'Polygon' in g.geom_type else g.buffer(1.4, cap_style='flat') if 'Line' in g.geom_type else Polygon())]
seaU = shapely.union_all(sea).difference(shapely.union_all(piers))     # piers are walkable land with quay walls
S2 = 1.0; M = int(2 * HALF / S2); tr = from_origin(-HALF, -HALF, S2, -S2)   # row = +z
def raster(shapes, res=S2, dtype=np.uint8, all_touched=False):
    m = int(2 * HALF / res)
    if not shapes: return np.zeros((m, m), dtype)
    return rasterize(shapes, out_shape=(m, m), transform=from_origin(-HALF, -HALF, res, -res), dtype=dtype, all_touched=all_touched)
water = raster([(p, 1) for p in polys(seaU)] + [(l['g'], 1) for l in lakes]).astype(bool)
edt = lambda m: cv2.distanceTransform(m.astype(np.uint8), cv2.DIST_L2, cv2.DIST_MASK_PRECISE)
sd = edt(~water) - edt(water)       # + on land
sd = np.where(sd > 0, sd - .5, sd + .5)
sd2 = sd.reshape(M // 2, 2, M // 2, 2).mean((1, 3))
write_bin('watersdf.bin', np.clip(np.round(sd2 * 4) + 128, 0, 255).astype(np.uint8).tobytes())   # 4096^2, 2 m/px, 0.25 m units
def sdf(x, z): return ndi.map_coordinates(sd, [(np.atleast_1d(z) + HALF) / S2 - .5, (np.atleast_1d(x) + HALF) / S2 - .5], order=1, mode='nearest')
log('water', len(sea), 'sea polys', len(lakes), 'lakes')
# terrain under/near water: land never below quay height, water cells copy the nearest land height so the shore edge is clean
seam = raster([(p, 1) for p in polys(seaU)], 4.0).astype(bool)
seaG = np.zeros((N, N), bool); seaG[:-1, :-1] = seam
H = np.maximum(H, 1.5)
idx = ndi.distance_transform_edt(seaG, return_distances=False, return_indices=True)
H = np.where(seaG, np.minimum(H[idx[0], idx[1]], 6), H)
for l in lakes:
    x0, z0, x1, z1 = l['g'].bounds
    i0, i1 = max(int((z0 + HALF) / STEP) - 1, 0), min(int((z1 + HALF) / STEP) + 2, N); j0, j1 = max(int((x0 + HALF) / STEP) - 1, 0), min(int((x1 + HALF) / STEP) + 2, N)
    if i0 >= i1 or j0 >= j1: continue
    sub = shapely.contains_xy(l['g'].buffer(3), GX[i0:i1, j0:j1], GZ[i0:i1, j0:j1])
    H[i0:i1, j0:j1] = np.where(sub, l['lvl'] + .3, np.maximum(H[i0:i1, j0:j1], l['lvl'] + .3))

# ------------------------------------------------------------------ road + rail network
CLS = ['motorway', 'trunk', 'primary', 'secondary', 'tertiary', 'unclassified', 'residential', 'living_street', 'service', 'pedestrian',
       'footway', 'cycleway', 'path', 'steps', 'track', 'light_rail', 'standard_gauge', 'funicular', 'tram']
WID = dict(motorway=9, trunk=8, primary=8, secondary=7, tertiary=6.5, unclassified=5.5, residential=5.5, living_street=5, service=4, pedestrian=5,
           footway=2.2, cycleway=2.6, path=1.4, steps=2.2, track=2.6, light_rail=3.2, standard_gauge=3.4, funicular=3, tram=3)
DRIVE = set(CLS[:9]); RAIL = set(CLS[15:])
SURF = ['paved', 'cobble', 'gravel', 'dirt', 'unpaved']
names, nameIx = [''], {'': 0}
def nid(s):
    s = s or ''
    if s not in nameIx: nameIx[s] = len(names); names.append(s)
    return nameIx[s]
def at_rules(rs, m, key=None, default=None):
    out = default
    for q in rs or []:
        b = q.get('between') or [0, 1]
        if b[0] <= m <= b[1]:
            if key == 'values': out = (out or set()) | set(q['values'])
            else: out = q[key]
    return out
nodes, nodeIx, edges, ferries = [], {}, [], []
def node(k, x, z):
    if k not in nodeIx: nodeIx[k] = len(nodes); nodes.append([x, z])
    return nodeIx[k]
for r in rows('segment'):
    g = geom(r)
    if r['subtype'] == 'water':
        ferries.append(dict(n=name(r), p=[[r1(a), r1(b)] for a, b in g.simplify(2).coords])); continue
    c = r['class']
    if r['subtype'] == 'rail' and c == 'unknown': continue
    if c in ('bridleway', None): continue
    if c == 'unknown': c = 'service'
    if c not in WID or not g.intersects(WORLD): continue
    L = g.length
    if L < .3: continue
    one = 0
    for a in r['access_restrictions'] or []:
        w = a.get('when') or {}
        if a['access_type'] == 'denied' and w.get('heading') and not w.get('mode') and not w.get('during') and not w.get('using'): one = 1 if w['heading'] == 'backward' else -1
    cons = sorted((q['at'], q['connector_id']) for q in r['connectors'] or [])
    if len(cons) < 2: continue
    for (a0, k0), (a1, k1) in zip(cons, cons[1:]):
        if a1 - a0 < 1e-7: continue
        s = substring(g, a0, a1, normalized=True)
        if s.geom_type != 'LineString' or s.length < .2 or not s.intersects(WORLD): continue
        s = s.simplify(.15); m = (a0 + a1) / 2; co = np.array(s.coords)
        fl = at_rules(r['road_flags'] or r['rail_flags'], m, 'values', set()); lv = at_rules(r['level_rules'], m, 'value', 0) or 0
        w = at_rules(r['width_rules'], m, 'value') or WID[c]
        if not (0.6 * WID[c] <= w <= 2.2 * WID[c]): w = WID[c]
        if one and c in DRIVE and c != 'motorway': w = max(3.6, w * .62)
        sf = at_rules(r['road_surface'], m, 'value') or 'paved'
        sf = {'paving_stones': 'cobble', 'gravel': 'gravel', 'dirt': 'dirt', 'unpaved': 'unpaved', 'metal': 'paved'}.get(sf, 'paved')
        sub = at_rules(r['subclass_rules'], m, 'value') or r['subclass']
        flag = (1 if 'is_bridge' in fl else 0) | (2 if 'is_tunnel' in fl else 0) | (4 if 'is_link' in fl else 0) | (8 if sub == 'sidewalk' else 0) | (16 if sub == 'crosswalk' else 0) | (32 if sub in ('parking_aisle', 'driveway') else 0) | (64 if 'is_covered' in fl or 'is_indoor' in fl else 0)
        if flag & 1 and flag & 2: flag &= ~2
        sp = next((q['max_speed']['value'] for q in r['speed_limits'] or [] if q.get('max_speed')), 0)
        edges.append(dict(a=node(k0, *co[0]), b=node(k1, *co[-1]), c=c, s=SURF.index(sf), w=float(w), o=one, f=flag, lv=lv, n=nid(name(r)), sp=sp, g=LineString(co)))
log('edges', len(edges), 'nodes', len(nodes), collections.Counter(e['f'] & 3 for e in edges))

nodes = np.array(nodes); nodeH = hs(nodes[:, 0], nodes[:, 1]).astype(float)
def densify(g, step):
    n = max(1, int(math.ceil(g.length / step))); d = np.linspace(0, g.length, n + 1)
    return shapely.get_coordinates(shapely.line_interpolate_point(g, d))
# flatten terrain across drivable roads, squares and rail
PX, PH, PR, PW = [], [], [], []
for e in edges:
    if e['f'] & 3 or not (e['c'] in DRIVE or e['c'] in RAIL or e['c'] in ('pedestrian', 'cycleway')): continue
    p = densify(e['g'], 3); h = hs(p[:, 0], p[:, 1])
    if len(h) > 4: h = ndi.gaussian_filter1d(h, 4, mode='nearest')
    PX.append(p); PH.append(h); PR.append(np.full(len(h), e['w'] / 2 + 1.2)); PW.append(np.full(len(h), 4. if CLS.index(e['c']) < 5 or e['c'] in RAIL else 1.5))
PX = np.vstack(PX); PH = np.concatenate(PH); PR = np.concatenate(PR); PW = np.concatenate(PW)
tree = cKDTree(PX); G = np.column_stack([GX.ravel(), GZ.ravel()])
d, ix = tree.query(G, k=8, distance_upper_bound=13, workers=-1); ok = d[:, 0] < 13; d, ix = d[ok], ix[ok]
bad = ~np.isfinite(d); ix[bad] = 0; w = np.where(bad, 0, np.exp(-(d / 3.5) ** 2) * PW[ix] + 1e-9)
rh = (w * PH[ix]).sum(1) / w.sum(1); rr = PR[ix[:, 0]]
t = np.clip((d[:, 0] - rr) / 7, 0, 1); al = 1 - t * t * (3 - 2 * t)
Hf = H.ravel().copy(); Hf[ok] = Hf[ok] * (1 - al) + rh * al; H = Hf.reshape(N, N).astype(np.float32); H = np.maximum(H, 1.3)
nodeH = hs(nodes[:, 0], nodes[:, 1]).astype(float); log('flattened')
# vertical profile of every edge
for e in edges:
    e['p'] = densify(e['g'], 6 if e['f'] & 3 else 8) if e['f'] & 3 or e['g'].length > 8 else np.array(e['g'].coords)
    if not e['f'] & 3:      # keep original corners too
        ds = np.unique(np.concatenate([np.linspace(0, e['g'].length, max(2, int(e['g'].length / 8) + 1)), [e['g'].project(Point(c)) for c in e['g'].coords]]).round(2))
        e['p'] = shapely.get_coordinates(shapely.line_interpolate_point(e['g'], ds))
    e['h'] = hs(e['p'][:, 0], e['p'][:, 1]).astype(float)
def span(bit):
    """Heights for bridge (1) / tunnel (2) chains: pinned at the ends, tight string over obstacles in between."""
    E = [i for i, e in enumerate(edges) if e['f'] & bit]; ground = set()
    for e in edges:
        if not e['f'] & bit: ground |= {e['a'], e['b']}
    ids, lo, hh, nb, pin = {}, [], [], [], []
    def var(k, h, p):
        if k not in ids: ids[k] = len(hh); hh.append(h); lo.append(-1e9); nb.append([]); pin.append(p)
        return ids[k]
    st = STRtree([e['g'] for e in edges]) if bit == 1 else None
    seq = {}
    for i in E:
        e = edges[i]; n = len(e['p']); vs = []
        for j in range(n):
            if j in (0, n - 1):
                k = e['a'] if j == 0 else e['b']; vs.append(var(('n', k), nodeH[k], k in ground))
            else: vs.append(var((i, j), e['h'][j], False))
        for u, v in zip(vs, vs[1:]): nb[u].append(v); nb[v].append(u)
        seq[i] = vs
        if bit == 1:
            wd = sdf(e['p'][:, 0], e['p'][:, 1])
            big = names[e['n']]; clr = 20. if big == 'Puddefjordsbroen' else 3.2
            for v, s_, q in zip(vs, wd, e['p']):
                if s_ < -6 and seaU.contains(Point(q)): lo[v] = max(lo[v], clr)
            for j in st.query(e['g'], predicate='crosses'):
                o = edges[j]
                if o['lv'] >= e['lv'] or o['f'] & 2: continue
                q = e['g'].intersection(o['g']).representative_point(); k = int(np.argmin(np.hypot(*(e['p'] - [q.x, q.y]).T)))
                need = float(hs(q.x, q.y)[0]) + (5.4 if o['c'] in DRIVE or o['c'] in RAIL else 2.9)
                for m in (k - 1, k, k + 1):
                    if 0 <= m < n: lo[vs[m]] = max(lo[vs[m]], need)
    hh = np.array(hh, float); lo = np.array(lo); pin = np.array(pin); n = len(hh)
    I = np.array([(i, j) for i, q in enumerate(nb) for j in q]).reshape(-1, 2)
    Adj = sparse.csr_matrix((np.ones(len(I)), (I[:, 0], I[:, 1])), (n, n)); _, comp = csgraph.connected_components(Adj)
    has = np.zeros(comp.max() + 1, bool); has[comp[pin]] = True; pin = pin | ~has[comp]          # isolated pieces stay on the ground
    Lap = sparse.diags(np.asarray(Adj.sum(1)).ravel()) - Adj
    if bit == 2:      # stay under the rock: 6 m cover, easing in over the first 60 m from a portal
        dist = np.full(n, 1e9); dist[pin] = 0
        for _ in range(12): dist = np.minimum(dist, np.asarray([min((dist[j] for j in q), default=1e9) for q in nb]) + 6)
        ub = hh - np.clip(dist / 60, 0, 1) * 8
    fix, val = pin.copy(), hh.copy()
    for it in range(25):                                    # active-set solve: string pulled tight over/under obstacles
        f = ~fix; h2 = val.copy()
        if f.any(): h2[f] = spsolve(Lap[f][:, f].tocsc() + 1e-9 * sparse.eye(int(f.sum())), -Lap[f][:, fix] @ val[fix])
        viol = f & ((h2 < lo - .02) if bit == 1 else (h2 > ub + .02))
        if not viol.any(): break
        fix |= viol; val[viol] = (lo if bit == 1 else ub)[viol]
    hh = h2; mean = sparse.diags(1 / np.maximum(1, np.asarray(Adj.sum(1)).ravel())) @ Adj
    for it in range(10): hh = np.where(pin, hh, .5 * hh + .5 * (mean @ hh))
    for i, vs in seq.items(): edges[i]['h'] = hh[vs]
span(1); span(2); log('bridges/tunnels')
order = {c: i for i, c in enumerate(CLS)}
def pack(sel):
    use = sorted({n for e in sel for n in (e['a'], e['b'])}); re = {n: i for i, n in enumerate(use)}
    return dict(classes=CLS, surfaces=SURF, names=names, nodes=[[r2(nodes[n][0]), r2(nodes[n][1])] for n in use],
        edges=[[re[e['a']], re[e['b']], order[e['c']], e['s'], r1(e['w']), e['o'], e['f'], e['lv'], e['n'], e['sp'], [v for q, h in zip(e['p'], e['h']) for v in (r1(q[0]), r2(h), r1(q[1]))]] for e in sel])
write_json('roads.bin', pack([e for e in edges if e['c'] not in RAIL]))
write_json('rails.bin', pack([e for e in edges if e['c'] in RAIL]))
write_json('ferries.bin', ferries)
# quantised terrain, horizontally delta coded
q = np.round(H * 50).astype(np.int32); dq = np.diff(q, axis=1, prepend=0); assert abs(dq).max() < 32768, abs(dq).max()
b = dq.astype('<i2').view(np.uint8).reshape(N, N, 2)
write_bin('terrain.bin', np.concatenate([b[..., 0].ravel(), b[..., 1].ravel()]).tobytes())   # low-byte plane then high-byte plane; units 2 cm
FN, FH = 501, 24000.; fa = np.linspace(-FH, FH, FN); fx, fz = np.meshgrid(fa, fa)
F = dem_sampler('dem_far')(fx.ravel(), fz.ravel()).reshape(FN, FN); F = np.where(F < 1.2, -20, F)
q = np.round(F * 4).astype(np.int32); write_bin('terrain_far.bin', np.diff(q, axis=1, prepend=0).astype('<i2').tobytes())   # 96 m grid, 0.25 m units

if '--roads-only' in sys.argv: log('stopped after roads'); sys.exit()      # quick iteration on terrain/roads/rail
# ------------------------------------------------------------------ buildings
STY = ['wood', 'townhouse', 'brick', 'apartment', 'office', 'industrial', 'shed', 'church', 'bryggen', 'civic', 'canopy']
ROOF = ['auto', 'flat', 'gabled', 'hipped', 'pyramidal', 'dome', 'skillion', 'gambrel', 'mansard', 'onion', 'round']
rf = {'half_hipped': 'hipped', 'half-hipped': 'hipped', 'saltbox': 'gabled', 'spherical': 'dome'}
def col(s):
    try: return int(s.lstrip('#')[:6], 16) if s and s.startswith('#') and len(s) >= 7 else -1
    except ValueError: return -1
B = []
partsOf = collections.defaultdict(list)
for r in rows('building_part'): partsOf[r['building_id']].append(r)
src = rows('building')
for r in src:
    if r['is_underground'] or (r['level'] or 0) < 0: continue
    ps = partsOf.get(r['id'], [])
    if ps and sum(shapely.area(geom(q)) for q in ps) > .55 * shapely.area(geom(r)):
        for q in ps: q['class'] = r['class']; q['subtype'] = r['subtype']; q['names'] = q.get('names') or r['names']; q['part'] = 1
        todo = ps
    else: todo = [r]
    for q in todo:
        for p in polys(geom(q).buffer(0)):
            c = p.centroid
            if abs(c.x) > HALF - 8 or abs(c.y) > HALF - 8 or p.area < 5: continue
            p = shapely.orient_polygons(p.simplify(.12)) if hasattr(shapely, 'orient_polygons') else p.simplify(.12)
            B.append((q, p, c))
cen = np.array([[c.x, c.y] for _, _, c in B]); area = np.array([p.area for _, p, _ in B])
raw = np.array([q['height'] if q['height'] else np.nan for q, _, _ in B], float); fl = np.array([q['num_floors'] or 0 for q, _, _ in B])
main = ~np.isnan(raw) & (area > 60); kt = cKDTree(cen[main]); kd, ki = kt.query(cen, k=5, workers=-1); nbh = np.median(raw[main][ki], axis=1)
dcore = np.hypot(cen[:, 0], cen[:, 1])
out, bnames, bn = [], [''], {'': 0}
for i, (q, p, c) in enumerate(B):
    cl = q['class']; A = area[i]; nmx = name(q); h = raw[i]; f = int(fl[i])
    near = nbh[i] if kd[i, 0] < 120 else 7.
    if cl in ('garage', 'garages', 'shed', 'hut', 'carport', 'kiosk', 'service', 'greenhouse') or (cl is None and A < 32): st = 'shed'
    elif cl == 'roof': st = 'canopy'
    elif cl in ('church', 'chapel', 'cathedral', 'religious'): st = 'church'
    elif cl in ('industrial', 'warehouse', 'hangar', 'manufacture', 'parking', 'transportation'): st = 'industrial'
    elif cl in ('office', 'commercial', 'hotel', 'hospital'): st = 'office' if A > 500 or dcore[i] > 1200 else 'townhouse'
    elif cl in ('university', 'school', 'civic', 'public', 'government', 'college', 'train_station', 'museum', 'kindergarten', 'fire_station'): st = 'civic'
    elif cl in ('house', 'detached', 'semidetached_house', 'terrace', 'bungalow', 'cabin', 'farm', 'residential'): st = 'wood'
    elif cl in ('apartments', 'dormitory'): st = 'wood' if A < 170 and near < 11 else 'townhouse' if A < 520 and dcore[i] < 2300 else 'apartment'
    elif cl in ('retail', 'supermarket'): st = 'townhouse' if A < 700 else 'office'
    else: st = 'wood' if A < 230 and near < 11 else 'townhouse' if dcore[i] < 1700 and A < 900 else 'office' if A > 1200 else 'wood' if A < 260 else 'apartment'
    if np.isnan(h):
        fh = 3.0 if st in ('wood', 'apartment') else 3.5
        if f: h = f * fh + (2.4 if st in ('wood', 'townhouse') else .6)
        else: h = {'shed': 2.8 if A < 60 else 3.6, 'canopy': 4., 'industrial': 8.5, 'church': 12., 'wood': min(max(near, 6.5), 10.5), 'townhouse': min(max(near, 11.), 19.), 'apartment': min(max(near, 9.), 20.), 'office': min(max(near, 9.), 24.), 'civic': min(max(near, 8.), 18.)}[st]
    if st == 'shed': h = min(h, 3.4 if A < 40 else 5 + .02 * A)          # tiny footprints next to tall things pick up wrong heights
    elif not q.get('part') and not f: h = min(h, max(7., 1.7 * math.sqrt(A)))
    h = min(max(h, 2.4), 75)
    if not f: f = max(1, int(round((h - (2 if st in ('wood', 'townhouse') else .5)) / (3.0 if st in ('wood', 'apartment') else 3.5))))
    ro = rf.get(q['roof_shape'], q['roof_shape'])
    if ro not in ROOF: ro = None
    if not ro:
        rect = A / max(p.minimum_rotated_rectangle.area, 1)
        if st in ('wood', 'church'): ro = 'gabled'
        elif st == 'townhouse': ro = 'hipped' if A < 650 and rect > .75 else 'mansard' if A < 700 else 'flat'
        elif st == 'shed': ro = 'gabled' if (A > 22 and i % 3) else 'flat'
        elif st == 'civic': ro = 'hipped' if A < 900 and rect > .7 else 'flat'
        else: ro = 'flat'
    ext = np.array(p.exterior.coords); g = hs(ext[:, 0], ext[:, 1]); base = float(np.median(g)); mn = float(q['min_height'] or 0)
    if nmx not in (None, '') and nmx not in bn: bn[nmx] = len(bnames); bnames.append(nmx)
    fc = col(q['facade_color']); rc = col(q['roof_color'])
    out.append((STY.index(st), ROOF.index(ro), f, h, mn, base, float(g.min()) - .6, float(q['roof_height'] or 0), fc, rc, bn.get(nmx or '', 0), [np.array(p.exterior.coords)[:-1]] + [np.array(k.coords)[:-1] for k in p.interiors if Polygon(k).area > 6]))
log('buildings', len(out), collections.Counter(STY[o[0]] for o in out), collections.Counter(ROOF[o[1]] for o in out))
buf = bytearray(struct.pack('<I', len(out)))
for s_, ro, f, h, mn, ba, bm, rh_, fc, rc, ni, rings in out:
    buf += struct.pack('<BBBBffffffiii', s_, ro, min(f, 255), len(rings), h, mn, ba, bm, rh_, 0., fc, rc, ni)
    for R in rings: buf += struct.pack('<I', len(R)) + np.asarray(R, '<f4').tobytes()
write_bin('buildings.bin', bytes(buf)); write_json('buildings_meta.bin', dict(styles=STY, roofs=ROOF, names=bnames))
foot = STRtree([p for _, p, _ in B]); footP = [p for _, p, _ in B]

# ------------------------------------------------------------------ ground areas, props, lines
AREA = {'park': 'park', 'grass': 'grass', 'garden': 'garden', 'pitch': 'pitch', 'playground': 'playground', 'pedestrian': 'plaza', 'plaza': 'plaza', 'cemetery': 'cemetery', 'grave_yard': 'cemetery',
        'farmland': 'grass', 'meadow': 'grass', 'recreation_ground': 'grass', 'flowerbed': 'flowerbed', 'track': 'pitch', 'marina': None, 'industrial': 'industrial', 'construction': 'gravel', 'brownfield': 'gravel', 'allotments': 'garden',
        'wood': 'forest', 'forest': 'forest', 'scrub': 'scrub', 'wetland': 'wetland', 'grassland': 'grass', 'fell': 'heath', 'bare_rock': 'rock', 'scree': 'rock', 'rock': 'rock', 'beach': 'sand', 'sand': 'sand', 'shrubbery': 'scrub', 'shrub': 'scrub',
        'parking': 'parking', 'platform': 'platform', 'pier': 'pier', 'residential': 'residential', 'commercial': 'industrial', 'retail': 'industrial', 'dog_park': 'park', 'school': 'schoolyard', 'kindergarten': 'schoolyard', 'schoolyard': 'schoolyard', 'boardwalk': 'pier'}
areas = []
for f_ in ('land_use', 'land', 'infrastructure'):
    for r in rows(f_):
        k = AREA.get(r['class'])
        if not k: continue
        for p in polys(geom(r).buffer(0).intersection(WORLD)):
            if p.area < 12: continue
            p = p.simplify(.25); st = dict(r['source_tags'] or [])
            areas.append(dict(k=k, n=name(r) or '', s=st.get('sport') or st.get('surface') or '', r=[[r1(v) for c in R.coords[:-1] for v in c] for R in [p.exterior, *p.interiors]]))
write_json('areas.bin', areas); log('areas', collections.Counter(a['k'] for a in areas))
PROP = {'street_lamp', 'bench', 'bus_stop', 'traffic_signals', 'bollard', 'waste_basket', 'recycling', 'artwork', 'bicycle_parking', 'bicycle_rental', 'fire_hydrant', 'post_box', 'vending_machine', 'block', 'power_tower', 'power_pole', 'viewpoint', 'information', 'charging_station', 'toilets', 'ferry_terminal', 'crossing', 'platform', 'railway_station', 'stop_position', 'gate', 'lift_gate', 'aerialway_station', 'communication_tower', 'fountain', 'flagpole', 'crane', 'mast', 'picnic_table', 'shelter', 'atm'}
props, lines = [], []
for r in rows('infrastructure'):
    g = geom(r)
    if g.geom_type == 'Point' or (r['class'] in PROP and r['class'] not in ('platform',)) or r['class'] == 'platform':
        if r['class'] not in PROP: continue
        c = g.centroid if g.geom_type != 'Point' else g
        if WORLD.contains(c):
            st = dict(r['source_tags'] or []); d_ = st.get('direction'); q = dict(k=r['class'], x=r1(c.x), y=r2(hs(c.x, c.y)[0]), z=r1(c.y))
            if name(r): q['n'] = name(r)
            if d_ and d_.replace('.', '').isdigit(): q['d'] = float(d_)
            for t_ in ('artwork_type', 'network', 'capacity', 'light_rail', 'tram', 'bus', 'train'):
                if st.get(t_): q[t_] = st[t_]
            props.append(q)
    elif g.geom_type == 'LineString' and r['class'] in ('fence', 'wall', 'hedge', 'retaining_wall', 'kerb', 'guard_rail', 'city_wall', 'power_line', 'aerialway_gondola', 'gondola', 'cable_car') and g.intersects(WORLD):
        lines.append(dict(k=r['class'], p=[r1(v) for c in g.simplify(.2).coords for v in c]))
write_json('props.bin', props); write_json('lines.bin', lines); log('props', len(props), 'lines', len(lines))

# ------------------------------------------------------------------ trees: mapped trees + canopy scan
TR = []
for r in rows('land'):
    if r['class'] == 'tree':
        g = geom(r)
        if g.geom_type == 'Point' and abs(g.x) < HALF and abs(g.y) < HALF:
            st = dict(r['source_tags'] or []); TR.append((g.x, g.y, 0., 2 if st.get('leaf_type') == 'needleleaved' else 1, 1))
    elif r['class'] == 'tree_row':
        for q in densify(geom(r), 8): TR.append((q[0], q[1], 0., 1, 1))
c = np.load(f'{CACHE}/canopy.npz'); ch, ct = c['h'], c['t']
from pyproj import Transformer
tm = Transformer.from_crs(CRS, 'EPSG:3857', always_xy=True); K = 4096; cs = 2 * HALF / K
cc = -HALF + (np.arange(K) + .5) * cs; CX, CZ = np.meshgrid(cc, cc); mx_, my_ = tm.transform(CX.ravel(), -CZ.ravel())
can = ndi.map_coordinates(ndi.gaussian_filter(ch.astype(np.float32), 1.5), [(my_ - ct[5]) / ct[4] - .5, (mx_ - ct[2]) / ct[0] - .5], order=1, mode='constant').reshape(K, K); log('canopy >3m share', float((can > 3).mean()))
blk = raster([(p.buffer(1.8), 1) for p in footP] + [(e['g'].buffer(e['w'] / 2 + (1.2 if e['c'] in DRIVE or e['c'] in RAIL else .3)), 1) for e in edges if not e['f'] & 2], cs).astype(bool)
wat = sd2 < 1.5
pk = (can == ndi.maximum_filter(can, 3)) & (can > 2.6) & ~blk & ~wat
zi, xi = np.nonzero(pk); hv = can[zi, xi]; px = cc[xi] + rng.uniform(-.9, .9, len(xi)); pz = cc[zi] + rng.uniform(-.9, .9, len(zi))
o = np.argsort(-hv + rng.uniform(0, 3, len(hv))); keep = np.zeros(len(o), bool); occ = {}
rad = np.clip(2.6 + hv * .16, 3, 6.5)      # greedy spacing by crown radius
for i in o:
    gx, gz = int(px[i] // 6.5), int(pz[i] // 6.5); good = True
    for a in (gx - 1, gx, gx + 1):
        for b_ in (gz - 1, gz, gz + 1):
            for j in occ.get((a, b_), ()):
                if (px[j] - px[i]) ** 2 + (pz[j] - pz[i]) ** 2 < rad[i] ** 2: good = False; break
            if not good: break
        if not good: break
    if good: keep[i] = True; occ.setdefault((gx, gz), []).append(i)
px, pz, hv = px[keep], pz[keep], hv[keep]
wood = {'needleleaved': 2, 'broadleaved': 1}; leaf = []
for r in rows('land'):
    if r['class'] in ('wood', 'forest'):
        k = wood.get(dict(r['source_tags'] or []).get('leaf_type'))
        if k:
            for p in polys(geom(r).intersection(WORLD)): leaf.append((p, k))
lf = raster(leaf, 4.0); nz = ndi.gaussian_filter(rng.normal(size=(512, 512)), 5); nz /= nz.std(); el = hs(px, pz); n_ = nz[((pz + HALF) / 16).astype(int) % 512, ((px + HALF) / 16).astype(int) % 512]
kind = lf[((pz + HALF) / 4).astype(int).clip(0, 2047), ((px + HALF) / 4).astype(int).clip(0, 2047)]
conif = n_ + (el - 90) / 90 + rng.normal(0, .5, len(px)) > .1; kind = np.where(kind == 0, np.where(conif, 2, 1), kind)
kind = np.where((kind == 1) & (rng.random(len(px)) < np.clip((el - 60) / 250, .12, .7)), 3, kind)     # 3 = birch
kind = np.where((kind == 2) & (rng.random(len(px)) < .35), 4, kind)                                    # 4 = pine
mt = cKDTree(np.array([t_[:2] for t_ in TR])); dd, _ = mt.query(np.column_stack([px, pz]), workers=-1); g_ = dd > 5
arr = [(x, z, max(h * 1.25 + 1, 3.5), k, 0) for x, z, h, k in zip(px[g_], pz[g_], hv[g_], kind[g_])] + [(x, z, float(np.clip(can[int((z + HALF) / cs) % K, int((x + HALF) / cs) % K] * 1.2 + 2, 6, 16)), k, 1) for x, z, _, k, _ in TR]
A_ = np.array(arr); log('trees', len(A_), collections.Counter(A_[:, 3].astype(int).tolist()))
o = np.lexsort((A_[:, 0], np.floor(A_[:, 1] / 64), np.floor(A_[:, 0] / 256), np.floor(A_[:, 1] / 256))); A_ = A_[o]
ux = np.clip((A_[:, 0] + HALF) * 8, 0, 65535).astype('<u2'); uz = np.clip((A_[:, 1] + HALF) * 8, 0, 65535).astype('<u2')
write_bin('trees.bin', struct.pack('<I', len(A_)) + ux.tobytes() + uz.tobytes() + np.clip(A_[:, 2] * 8, 0, 255).astype(np.uint8).tobytes() + (A_[:, 3].astype(np.uint8) | (A_[:, 4].astype(np.uint8) << 7)).tobytes())
# coarse canopy cover for tinting distant hills (512^2, 16 m)
write_bin('canopy.bin', np.clip(can.reshape(512, 8, 512, 8).mean((1, 3)) * 16, 0, 255).astype(np.uint8).tobytes())

# ------------------------------------------------------------------ surface raster (physics, footsteps, far ground colour)
SF = ['water', 'asphalt', 'cobble', 'paved', 'gravel', 'dirt', 'grass', 'garden', 'pitch', 'forest', 'rock', 'sand', 'ballast', 'scrub', 'deck', 'wetland']
fp = raster([(p, 1) for p in footP], 2.0).astype(np.float32); dens = cv2.GaussianBlur(fp, (0, 0), 14)
yy = (np.arange(4096) * 2 - HALF + 1); hh2 = hs(*[v.ravel() for v in np.meshgrid(yy, yy)]).reshape(4096, 4096)
sur = np.full((4096, 4096), 6, np.uint8); sur[(hh2 > 260)] = 10; sur[can.reshape(4096, 4096) > 3] = 9
sur[(dens > .27) | ((sd2 < 45) & (hh2 < 3.2) & (dens > .02))] = 3
AS = dict(park=6, grass=6, garden=7, pitch=8, playground=11, plaza=3, cemetery=6, industrial=1, gravel=4, forest=9, scrub=13, wetland=15, heath=10, rock=10, sand=11, parking=1, platform=3, pier=14, flowerbed=7, schoolyard=3)
PRI = ['industrial', 'forest', 'scrub', 'heath', 'wetland', 'rock', 'schoolyard', 'park', 'cemetery', 'grass', 'garden', 'gravel', 'sand', 'pitch', 'playground', 'plaza', 'parking', 'flowerbed', 'platform', 'pier']
def paint(shapes):
    global sur
    if shapes: rasterize(shapes, out=sur, transform=from_origin(-HALF, -HALF, 2, -2))
paint([(Polygon(np.reshape(a['r'][0], (-1, 2)), [np.reshape(q, (-1, 2)) for q in a['r'][1:]]), AS[a['k']]) for a in sorted((a for a in areas if a['k'] in AS), key=lambda a: PRI.index(a['k']))])
def rsurf(e):
    if e['c'] in RAIL: return 12 if e['c'] == 'standard_gauge' else 3
    if e['s'] == 1: return 2
    if e['s'] in (2, 4): return 4
    if e['s'] == 3 or e['c'] in ('path', 'track'): return 5
    return 3 if e['c'] in ('pedestrian', 'steps') or e['f'] & 8 else 1
paint([(e['g'].buffer(e['w'] / 2 + .3), rsurf(e)) for e in sorted(edges, key=lambda e: (e['c'] in DRIVE, -order[e['c']])) if not e['f'] & 3])
sur[water.reshape(4096, 2, 4096, 2).mean((1, 3)) > .5] = 0
write_bin('surface.bin', sur.tobytes())
# ------------------------------------------------------------------ places + water outlines + meta
PUB = ('museum', 'landmark', 'park', 'church', 'hospital', 'university', 'school', 'theat', 'station', 'stadium', 'library', 'aquarium', 'monument', 'harbor', 'ferry', 'viewpoint', 'government', 'police')
pois = []
for r in rows('place'):
    if (r['confidence'] or 0) < .7: continue
    g = geom(r); cat = ((r.get('categories') or {}).get('primary') or (r.get('taxonomy') or {}).get('primary') or '')
    if not cat or not WORLD.contains(g): continue
    q = dict(c=cat, x=r1(g.x), z=r1(g.y))
    if any(k in cat for k in PUB): q['n'] = name(r)
    pois.append(q)
write_json('pois.bin', pois); log('pois', len(pois))
def rings(p): p = p.simplify(.3); return [[r1(v) for c in R.coords[:-1] for v in c] for R in [p.exterior, *p.interiors]]
write_json('water.bin', dict(sea=[rings(p) for p in polys(seaU.intersection(WORLD.buffer(150)))], lakes=[dict(n=l['n'] or '', y=r2(l['lvl']), r=rings(l['g'])) for l in lakes if l['g'].intersects(WORLD)]))
json.dump(dict(lat0=LAT0, lon0=LON0, half=HALF, terrain=dict(n=N, step=STEP, unit=.02), far=dict(n=FN, half=FH, unit=.25), sdf=dict(n=4096, res=2, unit=.25, zero=128), surfaces=SF, crs=CRS,
    attribution=['Map data © OpenStreetMap contributors (ODbL), via Overture Maps Foundation', 'Buildings: OpenStreetMap, Microsoft ML Buildings (ODbL)', 'Places: Overture Maps Foundation (CDLA-Permissive-2.0)', 'Elevation: © Kartverket (CC BY 4.0) via Tilezen/Mapzen Terrain Tiles on AWS', 'Tree canopy height: Meta & World Resources Institute (CC BY 4.0)']), open(f'{OUT}/meta.json', 'w'), ensure_ascii=False, indent=1)
log('done')
