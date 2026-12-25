"""Runs the .sculta files with numpy: whole grids at once, so a part takes seconds. For previews and for the colour masks.
Sculta formulas are almost Python: only macros with default values and the long point loops (over i and j) need translating.
load(files) -> dict of all macros and parts; parts are Mesh objects."""
import re, numpy as np
from functools import reduce

def _match(s, i):                                                       # index of the bracket that closes s[i]
    d = 0
    for k in range(i, len(s)):
        d += s[k] in '([{'; d -= s[k] in ')]}'
        if d == 0: return k
def _args(s):
    out, d, a = [], 0, 0
    for k, c in enumerate(s):
        d += c in '([{'; d -= c in ')]}'
        if c == ',' and d == 0: out.append(s[a:k]); a = k + 1
    return [t.strip() for t in out + [s[a:]] if t.strip()]
def _loops(s):                                                          # [E for j in range(N)] -> _line(lambda j: E, N, axis)
    while (m := re.search(r'\bfor (i|j) in range\(', s)):
        d, a = 0, m.start()
        while True:
            a -= 1; d += s[a] in ')]'; d -= s[a] in '(['
            if d < 0: break
        z = _match(s, a); n = s[m.end():_match(s, m.end() - 1)]
        s = f'{s[:a]}_line(lambda {m[1]}: {s[a + 1:m.start()]}, {n}, {"ij".index(m[1])}){s[z + 1:]}'
    return s
def translate(text):
    out, buf, d = [], '', 0
    lines = [re.sub(r'#.*', '', l).rstrip() for l in text.splitlines()]; st = []
    for l in lines:
        if not l.strip(): continue
        if d == 0 and not l.lstrip().startswith('|'): st.append(l.strip())
        else: st[-1] += ' ' + l.strip()
        d = sum(st[-1].count(c) for c in '([') - sum(st[-1].count(c) for c in ')]')
    for l in st:
        if l.startswith('def '):
            a = l.index('('); z = _match(l, a); ps = [p.split('=', 1) for p in _args(l[a + 1:z])]
            out += [l[:a + 1] + ', '.join(p[0].strip() + ('=None' if len(p) > 1 else '') for p in ps) + '):']
            out += [f'    if {p[0].strip()} is None: {p[0].strip()} = {_loops(p[1])}' for p in ps if len(p) > 1] + ['    return ' + _loops(l[l.index('=', z) + 1:].strip())]
        else: out += [_loops(l)]
    return '\n'.join(out)

U = np.uint64
def _mix(x):
    x = x + U(0x9E3779B97F4A7C15); x = (x ^ (x >> U(30))) * U(0xBF58476D1CE4E5B9); x = (x ^ (x >> U(27))) * U(0x94D049BB133111EB); return x ^ (x >> U(31))
def rand(i, seed=0):
    b = lambda v: (np.asarray(v, np.float64) + 0.0).view(U) if np.ndim(v) else np.array([v + 0.0], np.float64).view(U)
    with np.errstate(over='ignore'): r = (_mix(b(i) ^ _mix(b(seed))) >> U(11)).astype(np.float64) / 2.0**53
    return r if np.ndim(i) else float(r[0])

class Mesh:
    def __init__(s, v, f): s.v, s.f, s.mat = v, f, None
    def __or__(s, op): return op(s)
def _line(fn, n, ax): return fn(np.arange(n)[:, None] if ax == 0 else np.arange(n)[None])
def _grid(px, py, pz, cap, wrap=True):
    px, py, pz = np.broadcast_arrays(*[np.asarray(t, float) for t in (px, py, pz)]); n, m = px.shape; v = np.stack([px, py, pz], -1).reshape(-1, 3)
    k = np.arange(m if wrap else m - 1)[None]; a = (np.arange(n - 1)[:, None] * m + k).ravel(); b = (np.arange(n - 1)[:, None] * m + (k + 1) % m).ravel(); q = np.stack([a, b, b + m, a + m], -1)
    f = np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]])
    if cap: r = np.arange(1, m - 1); f = np.concatenate([f, np.stack([0 * r, r + 1, r], -1), (n - 1) * m + np.stack([0 * r, r, r + 1], -1)])
    t = v[f]; vol = np.einsum('ij,ij', t[:, 0], np.cross(t[:, 1], t[:, 2]))
    return Mesh(v, f if vol > 0 else f[:, ::-1])
CAPS = False                                                            # flat ends of lofts sit inside other parts
def loft(s, **k): z, (x, y) = s; return _grid(x, y, z, CAPS)
def sheet(s, t=.02, closed=False):
    if isinstance(s, list): n = max(np.size(c) for p in s for c in p); s = [np.concatenate([np.broadcast_to(np.asarray(p[k], float), (n, 1)) for p in s], 1) for k in range(3)]
    m = _grid(*s, False, closed)
    if t == 0:                                                           # solid skin: each end is closed by a fan to its middle, as in the patched Sculta
        n = np.broadcast_shapes(*[np.shape(c) for c in s])[1]; k = len(m.v); m.v = np.r_[m.v, [m.v[:n].mean(0)], [m.v[-n:].mean(0)]]; r = np.arange(n); q = (r + 1) % n; c = np.concatenate([np.stack([0 * r + k, q, r], 1), np.stack([0 * r + k + 1, k - n + r, k - n + q], 1)]); w = m.v[c[0]]
        m.f = np.r_[m.f, c if (m.f[0] == [0, 1, n + 1]).all() else c[:, ::-1]]
    return m
def icosphere(r, n=1): import trimesh; m = trimesh.creation.icosphere(n, r); return Mesh(np.array(m.vertices), np.array(m.faces))
def inst(m, at, rot=None, scale=None, name='', group=''):
    v, f, R = [], [], globals()['rot']; rs = rot or [(0, 0, 0)] * len(at); ss = scale or [(1, 1, 1)] * len(at); ss = ss * len(at) if len(ss) == 1 else ss
    for k, (p, r, s) in enumerate(zip(at, rs, ss)): q = Mesh(m.v * s, m.f) | R(*r) | move(*p); v.append(q.v); f.append(q.f + k * len(m.v))
    o = Mesh(np.concatenate(v), np.concatenate(f)); o.mat = m.mat; return o
def _move(M, t=(0, 0, 0)):
    def op(m): m.v = m.v @ np.array(M, float).T + t; return m
    return op
def rot(x, y, z):
    x, y, z = np.radians([x, y, z]); c, s = np.cos, np.sin
    return _move(np.array([[c(z), -s(z), 0], [s(z), c(z), 0], [0, 0, 1]]) @ np.array([[c(y), 0, s(y)], [0, 1, 0], [-s(y), 0, c(y)]]) @ np.array([[1, 0, 0], [0, c(x), -s(x)], [0, s(x), c(x)]]))
def move(x, y, z): return _move(np.eye(3), (x, y, z))
def scale(x, y, z):
    def op(m): m.v = m.v * (x, y, z); m.f = m.f[:, ::-1] if x * y * z < 0 else m.f; return m
    return op
def mat(name, **k):
    def op(m): m.mat = (name, k); return m
    return op
def _same(*a, **k): return lambda m: m
E = dict(np=np, true=True, false=False, _line=_line, rand=rand, loft=loft, sheet=sheet, rot=rot, move=move, scale=scale, inst=inst, mat=mat, icosphere=icosphere, deg=np.degrees, smooth=_same, units=lambda u: None, pi=np.pi, sqrt=np.sqrt, sin=np.sin, cos=np.cos, tan=np.tan, atan2=np.arctan2, asin=np.arcsin, acos=np.arccos,
    abs=np.abs, floor=np.floor, round=np.round, pow=np.power, min=lambda *a: reduce(np.minimum, a), max=lambda *a: reduce(np.maximum, a), clamp=lambda x, a, b: np.minimum(np.maximum(x, a), b), sum=sum, len=len)
def load(files, **over):
    """over: numbers to change, e.g. Q=0.5 for half the density."""
    g = dict(E); t = '\n'.join(open(f).read() for f in files)
    for k, v in over.items(): t = re.sub(rf'(?m)^{k} = .*$', f'{k} = {v}', t)
    exec(translate(t), g); return g
