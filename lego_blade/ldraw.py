"""Reads LDraw parts: triangles and edge lines (LDU, y down), stud positions, top outline and height. Results are cached."""
import os, re, pickle, numpy as np
from functools import lru_cache
from shapely.geometry import Polygon, MultiPoint
from shapely.ops import unary_union
LIB = '/usr/share/ldraw/'
@lru_cache(None)
def find(n):
    n = n.replace('\\', '/').lower()
    for d in ('parts/', 'p/', 'p/48/' if 0 else 'p/', 'models/'):
        f = LIB + d + n
        if os.path.exists(f): return f
    raise FileNotFoundError(n)
@lru_cache(None)
def flat(n):
    """(tris [k,3,3], colours, lines [m,2,3], studs [(x,y,z,up)]) of a file, subfiles resolved; colour 16 = own colour"""
    T, C, L, S = [], [], [], []
    for l in open(find(n), errors='replace'):
        w = l.split()
        if not w or w[0] == '0': continue
        if w[0] in '34':
            p = np.array(w[2:2 + 3 * int(w[0])], float).reshape(-1, 3); T.append(p[[0, 1, 2]]); C.append(int(w[1], 0))
            if w[0] == '4': T.append(p[[0, 2, 3]]); C.append(int(w[1], 0))
        elif w[0] == '2': L.append(np.array(w[2:8], float).reshape(2, 3))
        elif w[0] == '1':
            v = np.array(w[2:14], float); t, M = v[:3], v[3:].reshape(3, 3); f = ' '.join(w[14:]); c = int(w[1], 0)
            t2, c2, l2, s2 = flat(f)
            if len(t2): T += list(t2 @ M.T + t); C += [c if x == 16 else x for x in c2]
            if len(l2): L += list(l2 @ M.T + t)
            b = os.path.basename(f.replace('\\', '/')).lower()
            if re.fullmatch(r'stud(2|2a|10|13|15|17|17a|6|6a|26)?\.dat', b): S.append((*t, *(M @ [0, -1, 0])))
            elif not b.startswith('stud'): S += [(*(M @ np.array(s[:3]) + t), *(M @ np.array(s[3:]))) for s in s2]
    return np.array(T).reshape(-1, 3, 3), C, np.array(L).reshape(-1, 2, 3), S
CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out', 'parts.pkl'); _c = pickle.load(open(CACHE, 'rb')) if os.path.exists(CACHE) else {}
def info(n):
    """dict: outline (shapely, x-z plane, studs left out), y0 (top without studs), y1 (bottom), studs up, title"""
    if n not in _c:
        T, C, L, S = flat(n + '.dat'); st = np.array([s for s in S if s[4] < -.9]).reshape(-1, 6); P = T.copy()
        top = 0 if len(st) == 0 else None; v = T.reshape(-1, 3); y0 = v[:, 1].min(); y1 = v[:, 1].max()
        if len(st) and abs(st[:, 1].min() - 4 - y0) < .6: y0 = st[:, 1].min()
        tr = [Polygon(t[:, [0, 2]]) for t in T if t[:, 1].max() > y0 - .1 or not len(st)]; tr = [p.buffer(.01) for p in tr if p.area > .01]
        o = unary_union(tr).buffer(-.01).simplify(.05)
        _c[n] = dict(outline=o, y0=float(y0), y1=float(y1), studs=[tuple(np.round(s[:3], 3)) for s in st], title=open(find(n + '.dat'), errors='replace').readline()[2:].strip())
        os.makedirs(os.path.dirname(CACHE), exist_ok=True); pickle.dump(_c, open(CACHE, 'wb'))
    return _c[n]
