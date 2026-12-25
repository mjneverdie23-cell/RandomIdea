"""A cage: one skin of four-sided faces that may branch. Tubes run along the body; a limb, a toe or an eye starts from a hole cut in a tube.
Every patch remembers its own rows and columns, which later become its flat place in the texture."""
import numpy as np
unit = lambda v: v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)

class Patch:
    def __init__(s, ids, name, px): s.ids, s.name, s.px = ids, name, px; s.faces, s.rc = [], []     # ids[row, column]; rc = row and column of each corner

class Cage:
    def __init__(s): s.V = np.zeros((0, 3)); s.room = np.zeros(0); s.ease = np.zeros(0); s.patches = []
    def add(s, P, room=2., ease=.5):
        """New points. room = how far outside the detailed skin may lie; ease = how freely a point slides along the skin (0 = stays)."""
        P = np.asarray(P, float); k = len(s.V); n = P[..., 0].size; s.V = np.r_[s.V, P.reshape(-1, 3)]
        s.room = np.r_[s.room, np.broadcast_to(room, P.shape[:-1]).ravel()]; s.ease = np.r_[s.ease, np.broadcast_to(ease, P.shape[:-1]).ravel()]; return (k + np.arange(n)).reshape(P.shape[:-1])
    def grid(s, ids, name, wrap=False, px=1., skip=None):
        ids = np.asarray(ids); ids = np.c_[ids, ids[:, 0]] if wrap else ids; p = Patch(ids, name, px); R, C = ids.shape
        for r in range(R - 1):
            for c in range(C - 1):
                p.faces.append([ids[r, c], ids[r, c + 1], ids[r + 1, c + 1], ids[r + 1, c]]); p.rc.append([(r, c), (r, c + 1), (r + 1, c + 1), (r + 1, c)])
        s.patches.append(p); return p
    def hole(s, p, r0, r1, c0, c1):
        """Removes the faces between rows r0..r1 and columns c0..c1 of patch p; returns the points round the hole, starting at (r0, c0) along the columns."""
        w = p.ids.shape[1] - 1; keep = [not (r0 <= q[0][0] < r1 and any(c0 <= q[0][1] + k * w < c1 for k in (-1, 0, 1))) for q in p.rc]
        assert keep.count(False) == (r1 - r0) * (c1 - c0), (p.name, keep.count(False), r1 - r0, c1 - c0)
        p.faces = [f for f, k in zip(p.faces, keep) if k]; p.rc = [q for q, k in zip(p.rc, keep) if k]; at = lambda r, c: p.ids[r, c if 0 <= c <= w else c % w]
        return np.array([at(r0, c) for c in range(c0, c1)] + [at(r, c1) for r in range(r0, r1)] + [at(r1, c) for c in range(c1, c0, -1)] + [at(r, c0) for r in range(r1, r0, -1)])
    def match(s, loop, P):
        """The loop, turned (and reversed if need be) so that its points lie nearest to the ring P."""
        L = s.V[loop]; L = L - L.mean(0); Q = P - P.mean(0); K = len(loop); best = min(((np.linalg.norm(L[(d * np.arange(K) + k) % K] - Q, axis=1).sum(), k, d) for k in range(K) for d in (1, -1)))
        return loop[(best[2] * np.arange(K) + best[1]) % K]
    def tube(s, loop, rings, name, px=1., **k):
        ids = s.add(np.asarray(rings), **k); ids = np.vstack([loop, ids]) if loop is not None else ids; return s.grid(ids, name, True, px)
    def cap(s, loop, w, name, bulge=(0, 0, 0), px=1., **k):
        """Closes a loop of 2(w + h) points with w x h faces. loop[0] is a corner and loop[0..w] the first side."""
        K = len(loop); h = K // 2 - w; L = s.V[loop]; g = np.zeros((h + 1, w + 1), int); g[0] = loop[:w + 1]; g[:, w] = loop[w:w + h + 1]; g[h] = loop[w + h:2 * w + h + 1][::-1]; g[:, 0] = np.r_[loop[2 * w + h:], loop[0]][::-1]
        G = s.V[g]; u = np.linspace(0, 1, w + 1)[None, :, None]; v = np.linspace(0, 1, h + 1)[:, None, None]
        T = (1 - v) * G[:1] + v * G[-1:] + (1 - u) * G[:, :1] + u * G[:, -1:] - ((1 - u) * (1 - v) * G[0, 0] + u * (1 - v) * G[0, -1] + (1 - u) * v * G[-1, 0] + u * v * G[-1, -1]) + 16 * u * (1 - u) * v * (1 - v) * np.asarray(bulge, float)
        if h > 1 and w > 1: g[1:-1, 1:-1] = s.add(T[1:-1, 1:-1], **k)
        return s.grid(g, name, False, px)
    def halve(s, loop, P, name, px=1., **k):
        """Goes from K columns to K / 2 with four-sided faces only: of every four faces three close up into one."""
        K = len(loop); B = s.add(P, **k); A = s.V[loop]; m = []
        i = np.arange(0, K, 4); C = s.add(np.stack([.5 * A[i + 1] + .5 * (.67 * s.V[B[i // 2]] + .33 * s.V[B[i // 2 + 1]]), .5 * A[i + 2] + .5 * (.33 * s.V[B[i // 2]] + .67 * s.V[B[i // 2 + 1]])], 1), **k)
        p = Patch(None, name, px); p.half = (np.r_[loop, loop[0]], np.r_[B, B[0]])
        for q in range(K // 4):
            a = [loop[(4 * q + j) % K] for j in range(5)]; b = [B[(2 * q + j) % (K // 2)] for j in range(3)]; c, d = C[q]; o = 4 * q
            for f, r in (((a[0], a[1], c, b[0]), ((0, 0), (0, 1), (.5, 1), (1, 0))), ((a[1], a[2], d, c), ((0, 1), (0, 2), (.5, 2), (.5, 1))), ((a[2], a[3], b[1], d), ((0, 2), (0, 3), (1, 3), (.5, 2))), ((c, d, b[1], b[0]), ((.5, 1), (.5, 2), (1, 3), (1, 0))), ((a[3], a[4], b[2], b[1]), ((0, 3), (0, 4), (1, 4), (1, 3)))):
                p.faces.append(list(f)); p.rc.append([(x, y + o) for x, y in r])
        s.patches.append(p); return B
    def done(s):
        """Points, faces (all wound the same way, outwards), and per face its patch and its corners' rows and columns."""
        F = np.array([f for p in s.patches for f in p.faces]); I = np.concatenate([np.full(len(p.faces), i) for i, p in enumerate(s.patches)]); RC = np.array([q for p in s.patches for q in p.rc], float)
        flip = orient(F); F[flip] = F[flip][:, ::-1]; RC[flip] = RC[flip][:, ::-1]; return F, I, RC

def edges(F): return np.stack([F, np.roll(F, -1, 1)], -1).reshape(-1, 2)
def orient(F):
    """Which faces must be turned over so that neighbours agree (outwards is settled later by the volume). Also proves the skin is closed: every edge has exactly two faces."""
    from collections import deque
    E = edges(F); own = {}
    for i, (a, b) in enumerate(E): own.setdefault((min(a, b), max(a, b)), []).append((i // F.shape[1], a < b))
    bad = [e for e, l in own.items() if len(l) != 2]; assert not bad, f'{len(bad)} edges without two faces, e.g. {bad[:4]}'
    nb = [[] for _ in F]
    for (f, x), (g, y) in own.values(): nb[f].append((g, x == y)); nb[g].append((f, x == y))
    flip = np.full(len(F), -1)
    for st in range(len(F)):
        if flip[st] >= 0: continue
        flip[st] = 0; q = deque([st])
        while q:
            f = q.popleft()
            for g, same in nb[f]:
                w = flip[f] ^ same
                if flip[g] < 0: flip[g] = w; q.append(g)
                else: assert flip[g] == w, 'skin cannot be wound one way'
    return flip.astype(bool)
def volume(V, F): t = V[F]; return (np.einsum('ij,ij', t[:, 0], np.cross(t[:, 1], t[:, 2])) + np.einsum('ij,ij', t[:, 0], np.cross(t[:, 2], t[:, 3]))) / 6
def normals(V, F): n = np.cross(V[F[:, 2]] - V[F[:, 0]], V[F[:, 3]] - V[F[:, 1]]); N = np.zeros_like(V); [np.add.at(N, F[:, k], n) for k in range(4)]; return unit(N)
