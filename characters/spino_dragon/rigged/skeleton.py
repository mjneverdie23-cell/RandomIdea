"""skeleton.py: the bones of the Spinosaurus dragon and how strongly each point of the light model follows them. All in mm, z up, the head looks to -x."""
import os, sys, json, re, numpy as np, scipy.sparse as sp; from scipy.sparse.linalg import splu; from scipy.spatial import cKDTree
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE + '/..'); sys.path.insert(0, HERE + '/..'); import make
from make import unit, bez, F1, F2, F3, F4, ARM, HAND, FLANK, FRONT, TB
SIDES = (('left', -1), ('right', 1)); KNUCKLES = (.40, .72); N0 = np.array([.2838, -.5390, .7930])       # normal of the right wing
SKULL = dict(re.findall(r'^(\w+) = (-?[\d.]+)$', open('../../dinosaurs/spinosaurus/skull.sculta').read() + open('../../dinosaurs/spinosaurus/lib.sculta').read(), re.M))
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
def spine(x): t, b, c = TB(x); return np.array([x, c, b + .62 * (t - b)])
def head_point(x, z):                                                     # a point of the skull tables in the world, as world() in skull.sculta
    a, b, J = np.radians(float(SKULL['HP'])), np.radians(float(SKULL['HY'])), [float(SKULL[k]) for k in ('JX', 'JY', 'JZ')]; X = np.cos(a) * x + np.sin(a) * z; return np.array([np.cos(b) * X + J[0], np.sin(b) * X + J[1], np.cos(a) * z - np.sin(a) * x + J[2]])
LIMB = {}                                                                # K, A, F of the four limbs: knee, ankle, foot
for n, f in (('leg_left', '05_leg_left'), ('leg_right', '06_leg_right'), ('arm_left', '07_arm_left'), ('arm_right', '08_arm_right')):
    g = {k: float(v) for k, v in re.findall(r'^([KAFH][XYZ]0?) = (-?[\d.]+)$', open(f'../../dinosaurs/spinosaurus/{f}.sculta').read(), re.M)}; m = np.array([1, -1 if 'left' in n else 1, 1]); LIMB[n] = [np.array(p) * m for p in ((g['HX'], g['HY0'], g['HZ']), (g['KX'], g['KY'], g['KZ']), (g['AX'], g['AY'], g['AZ']), (g['FX'], g['FY'], g['FZ']))]
class Rig:
    def __init__(s): s.name, s.parent, s.at, s.end = [], [], [], []; s.i = {}
    def bone(s, n, parent, at, end): s.i[n] = len(s.name); s.name.append(n); s.parent.append(-1 if parent is None else s.i[parent]); s.at.append(np.array(at, float)); s.end.append(np.array(end, float)); return n
    def chain(s, names, parent, P):
        for n, a, b in zip(names, P[:-1], P[1:]): parent = s.bone(n, parent, a, b)
        return names
def follow(P, line, soft=.5):                                            # weights of points along a chain: one column per piece of the line, soft at the joints
    L = np.array(line, float); a, d = L[:-1], np.diff(L, axis=0); l = np.linalg.norm(d, axis=1); t = np.einsum('pkc,kc->pk', P[:, None] - a, d) / l ** 2; q = np.clip(t, 0, 1); D = np.linalg.norm(P[:, None] - a - q[..., None] * d, axis=2); k = D.argmin(1); r = np.arange(len(P)); t = np.where((k == 0) & (t[r, k] < 0) | (k == len(l) - 1) & (t[r, k] > 1), t[r, k], q[r, k]); s = np.r_[0, np.cumsum(l)]; u = s[k] + t * l[k]; return along(u, s, soft)
def along(u, s, soft=.5):
    W = np.ones((len(u), len(s) - 1)); l = np.diff(s)
    for j in range(1, len(s) - 1): h = soft * min(l[j - 1], l[j]); w = ss(s[j] - h, s[j] + h, u); W[:, j:] *= w[:, None]; W[:, j - 1] *= 1 - w
    return W / W.sum(1, keepdims=True)
def build():
    C = make.cages('lowpoly/spino_dragon_low.sculta'); Z = np.load('../../tools/retopology/out/spino_dragon_layout.npz'); patches = [n for n, _ in json.loads(str(Z['patches']))]; V, F, _ = C['skin']; F = np.array(F); I = Z['I0']; R = Rig()
    where = lambda n: np.unique(F[I == patches.index(n)]); mid = lambda n: V[where(n)].mean(0)
    # ---- bones
    hinge = head_point(float(SKULL['GX']), float(SKULL['GZ'])); nose = V[where('snout')].mean(0); chin = V[where('chin')].mean(0); X = [9, -8, -24, -40, -56, -69, -82]; body = [spine(x) for x in X] + [head_point(-1, 2)]; tail = [spine(x) for x in (9, 26, 42, 58, 74, 90, 106, 122, 138, 158)]
    R.bone('root', None, (9, 0, 0), (9, 0, 20)); R.bone('pelvis', 'root', body[0], body[1]); front = R.chain(['spine_1', 'spine_2', 'chest', 'neck_1', 'neck_2', 'neck_3'], 'pelvis', body[1:]); R.bone('head', 'neck_3', body[-1], nose); R.bone('jaw', 'head', hinge, chin); T = C['tongue_01'][0]; o = T[:, 0]; back, tip = T[o > np.quantile(o, .85)].mean(0), T[o < np.quantile(o, .1)].mean(0); m = T[abs(o - np.median(o)) < 3].mean(0); tongue = [back, m, tip]; R.chain(['tongue_1', 'tongue_2'], 'jaw', tongue); tails = R.chain([f'tail_{k}' for k in range(1, 9)], 'pelvis', tail[1:])
    lines = {}
    for s, sg in SIDES:
        H, K, A, Fo = LIMB['leg_' + s]; R.chain([f'thigh_{s}', f'shin_{s}', f'foot_{s}'], 'pelvis', [H, K, A, Fo])
        for k in (1, 2, 3, 4): r = [Fo * .45 + .55 * V[where(f'leg {s} toe_{k}')][np.argsort(np.linalg.norm(V[where(f'leg {s} toe_{k}')] - Fo, axis=1))[:8]].mean(0), mid(f'leg {s} toe_{k}'), mid(f'leg {s} toe_{k} tip')]; R.chain([f'toe_{k}_{s}', f'toe_{k}_tip_{s}'], f'foot_{s}', r); lines[f'leg {s} toe_{k}'] = r
        H, K, A, Fo = LIMB['arm_' + s]; R.chain([f'upperarm_{s}', f'forearm_{s}', f'hand_{s}'], 'chest', [H, K, A, Fo])
        for k in (1, 2, 3): v = V[where(f'arm {s} finger_{k}')]; r = [v[np.argsort(np.linalg.norm(v - Fo, axis=1))[:8]].mean(0), v.mean(0), mid(f'arm {s} finger_{k} tip')]; R.chain([f'finger_{k}_{s}', f'finger_{k}_tip_{s}'], f'hand_{s}', r); lines[f'arm {s} finger_{k}'] = r
        m = np.array([1, sg, 1.]); P = [np.array(p) * m for p in ((-37, 13, 73), (-13.4, 43, 89.7), HAND[0][0], HAND[2][0])]; R.chain([f'wingarm_{s}', f'wingforearm_{s}', f'winghand_{s}'], 'chest', P); lines['wing ' + s] = P
        for k, c in enumerate((F1, F2, F3, F4), 1): R.chain([f'wing_{k}{q}_{s}' for q in 'abc'], f'winghand_{s}', [q * m for q in bez(c, [0, *KNUCKLES, 1])])
    # ---- weights of the skin: every region follows its own bones, then the borders are smoothed along the skin
    nb = lambda: len(R.name); W = np.zeros((len(V), nb())); soft = np.full(len(V), 6.5); bi = ['tail_%d' % k for k in range(8, 0, -1)] + ['pelvis'] + front + ['head']; line = tail[:0:-1] + body[1:] + [nose]; cols = [R.i[n] for n in bi]
    def body_weights(P): return follow(P, line, .5)
    def put(v, names, w, s): W[v] = 0; W[np.ix_(v, [R.i[n] for n in names])] = w; soft[v] = s
    W[:, cols] = body_weights(V); sail = np.unique(np.concatenate([where('sail'), where('sail edge')])); low = V[sail].copy(); low[:, 2] = [spine(x)[2] for x in low[:, 0]]; W[np.ix_(sail, cols)] = body_weights(low)
    ax = unit(chin - hinge)
    for n in ('jaw', 'chin'): v = where(n); w = ss(-1., 9., (V[v] - hinge) @ ax); W[v] *= (1 - w)[:, None]; W[v, R.i['jaw']] = w; soft[v] = 2.2
    for n in ('upper head', 'snout', 'eye right', 'eye right back', 'eye left', 'eye left back'): soft[where(n)] = 2.
    for s, sg in SIDES:
        for limb, names, digits, tol in (('leg', ('thigh', 'shin', 'foot'), [f'toe_{k}' for k in (1, 2, 3, 4)], 4.5), ('arm', ('upperarm', 'forearm', 'hand'), [f'finger_{k}' for k in (1, 2, 3)], 3.2)):
            ns = [f'{n}_{s}' for n in names]; v = where(f'{limb} {s}'); put(v, ns, follow(V[v], LIMB[f'{limb}_{s}'], .42), tol)
            for p in ('foot', 'webs'): put(where(f'{limb} {s} {p}'), ns[2:], 1, 1.6)
            for d in digits:
                for p in ('', ' tip'): v = where(f'{limb} {s} {d}{p}'); put(v, [f'{d}_{s}', f'{d}_tip_{s}'], follow(V[v], lines[f'{limb} {s} {d}'], .3), 1.1)
        m = np.array([1, sg, 1.]); o = 0 if s == 'left' else 7; arm = lines['wing ' + s]; fan = {k: [f'wing_{k}{q}_{s}' for q in 'abc'] for k in (1, 2, 3, 4)}
        v = where(f'wing {o}'); far = v[(V[v] - np.array(HAND[3][0]) * m) @ unit(np.array(HAND[3][0]) * m - np.array(HAND[1][0]) * m) > -1.]; put(v, [f'wingarm_{s}', f'wingforearm_{s}', f'winghand_{s}'], follow(V[v], arm, .30), 2.6); fingers = [(far, 1)]
        for q, k in ((1, 4), (3, 3), (5, 2)): fingers.append((np.union1d(where(f'wing {o + q}'), where(f'wing {o + q + 1}')), k))
        for v, k in fingers: u = curve(V[v], (F1, F2, F3, F4)[k - 1], m); put(v, fan[k], along(u, np.array([0, *KNUCKLES, 1]), .18), 1.2)
    a, b = F.ravel(), np.roll(F, -1, 1).ravel(); E = np.unique(np.sort(np.stack([a, b], 1), 1), axis=0); d = np.linalg.norm(V[E[:, 0]] - V[E[:, 1]], axis=1); k = np.minimum(soft[E[:, 0]], soft[E[:, 1]]) ** 2 / np.maximum(d, .2) ** 2; n = len(V); G = sp.coo_matrix((np.r_[k, k], (np.r_[E[:, 0], E[:, 1]], np.r_[E[:, 1], E[:, 0]])), (n, n)).tocsr(); L = sp.diags(np.asarray(G.sum(1)).ravel()) - G; W = np.maximum(splu((sp.identity(n) + .25 * L).tocsc()).solve(W), 0)
    # ---- the other parts
    out = {'skin': W}; tree = cKDTree(V); lower = np.isin(np.arange(len(V)), np.r_[where('jaw'), where('chin')]); bodyc = np.zeros(nb()); bodyc[cols] = 1
    def rigid(n, w): out[n] = np.repeat((w.ravel() / w.sum())[None], len(C[n][0]), 0)
    one = lambda b: np.eye(nb())[R.i[b]]
    for n, (v, f, _) in C.items():
        if n.startswith(('plate', 'spike')): foot = v[np.argsort(tree.query(v)[0])[:8]].mean(0); rigid(n, body_weights(np.array([foot])) @ np.eye(nb())[cols])
        elif n.startswith('teeth'): rigid(n, one('jaw' if lower[tree.query(v)[1]].mean() > .5 else 'head'))
        elif n.startswith('eye'): rigid(n, one('head'))
        elif n.startswith('wing_claw'): rigid(n, one('winghand_' + n.split('_')[-1]))
        elif n.startswith('claws'): c = [b for b in R.name if re.match(r'(toe|finger)_\d_tip', b)]; rigid(n, one(min(c, key=lambda b: np.linalg.norm(v - R.end[R.i[b]], axis=1).min())))
        elif n.startswith('tongue'): w = follow(v, tongue, .45); out[n] = np.zeros((len(v), nb())); out[n][:, [R.i['tongue_1'], R.i['tongue_2']]] = w
    webs = skins(C, R, out, body_weights, cols, lines); m = unit((nose + chin) / 2 - hinge); g = hinge + 20 * m; R.bone('mouth_fire', 'head', g, g + 16 * unit(m + (0, 0, -.07))); n = len(R.name);   # mouth_fire moves no points, it marks where fire leaves the mouth and which way
    return C, R, {k: np.pad(w, ((0, 0), (0, n - w.shape[1]))) for k, w in out.items()}, webs
def curve(P, c, m): u = np.linspace(0, 1, 801); return u[cKDTree(bez(c, u) * m).query(P)[1]]
def hats(x, nodes):                                                      # soft weights of the points x between the nodes, one column per node
    x = np.clip(x, nodes[0], nodes[-1]); W = np.zeros((len(x), len(nodes)))
    for j, (a, b) in enumerate(zip(nodes[:-1], nodes[1:])): i = (x >= a) & ((x < b) | (j == len(nodes) - 2)); t = ss(a, b, x[i]); W[i, j] = 1 - t; W[i, j + 1] = t
    return W
NU, NV = (0, .3, .6, .85), (0, .40, .72, 1)                              # helper bones: along the fingers in skins 1-3, along the last finger in skin 4
def skins(C, R, out, body_weights, cols, lines):
    """Wing skins 1-3 hang between two fingers, 4 between last finger, arm and body, 5 between arm and neck. Their edges follow those bones; helper bones carry the middle.
    Returns for every helper bone its edges, so that motion.py can place it."""
    import paint; L = paint.L; webs = []; sides = []
    def side(s, sg):                                                      # a function, so that each side keeps its own bones
        L['S'] = sg; m = np.array([1, sg, 1.]); arm = lines['wing ' + s]; an = [f'wingarm_{s}', f'wingforearm_{s}', f'winghand_{s}']; fan = {k: [f'wing_{k}{q}_{s}' for q in 'abc'] for k in (1, 2, 3, 4)}; Fs = dict(zip((1, 2, 3, 4), (F1, F2, F3, F4))); AL = np.array(paint.L['ARMLINE'])[:, 1:] * m
        armline = lambda v: np.stack([np.interp(np.asarray(v) * 14, np.arange(15), AL[:, k]) for k in range(3)], 1); flank = lambda u: bez(FLANK, u) * m; front = lambda u: bez(FRONT, u) * m
        def grid(k, a, b): U, Q = np.meshgrid(np.linspace(*a, 90), np.linspace(*b, 90), indexing='ij'); P = np.stack(np.broadcast_arrays(*L[f'p{k}'](U, Q)), -1).reshape(-1, 3); return U.ravel(), Q.ravel(), P, cKDTree(P)
        def finger(k, u): return along(u, np.array([0, *KNUCKLES, 1]), .18), fan[k]
        edge = {k: (lambda u, k=k: bez(Fs[k], u) * m, lambda u, k=k: finger(k, u)) for k in Fs}; edge['arm'] = (armline, lambda v: (follow(armline(v), arm, .30), an)); edge['body'] = (flank, lambda u: (body_weights(flank(u)), [R.name[c] for c in cols])); edge['front'] = (front, lambda u: (body_weights(front(u)), [R.name[c] for c in cols])); edge['hand'] = (front, lambda u: (np.ones((len(u), 1)), an[2:]))
        plan = {}
        for k in (1, 2, 3):
            w = np.array(NU[1:]); u = np.array([brentish(lambda x, k=k: L['scallop'](x, .5, (.20, .22, .24)[k - 1]), y) for y in np.minimum(w, .80)]); at = np.stack(np.broadcast_arrays(*L[f'p{k}'](u, np.full(3, .5))), 1)
            for j in range(3): plan[k, j] = R.bone(f'web_{k}{"abc"[j]}_{s}', f'winghand_{s}', at[j], at[j] + unit(bez(Fs[k], [1])[0] + bez(Fs[k + 1], [1])[0] - bez(Fs[k], [0])[0] - bez(Fs[k + 1], [0])[0]) * m * 8); webs.append(dict(bone=plan[k, j], kind='fan', a=edge[k], b=edge[k + 1], u=min(w[j], .80), v=.5, size=(.45, 1, 1.1)[j]))
        for i, u in enumerate(NV[1:]):
            for j, v in enumerate((.33, .67)): at = np.array([float(x) for x in L['p4'](u, v)]); plan[4, i, j] = R.bone(f'web_4{"abc"[i]}{j + 1}_{s}', 'chest', at, at + (8, 0, 0)); webs.append(dict(bone=plan[4, i, j], kind='sail', a=edge[4], b=edge['body'], c=edge['arm'], u=u, v=v, size=(.8, 1.2, 1.2)[i]))
        for j, u in enumerate((.33, .67)): at = np.array([float(x) for x in L['p5'](u, 1.)]); plan[5, j] = R.bone(f'web_5{"ab"[j]}_{s}', 'chest', at, at + (-6, 0, 0)); webs.append(dict(bone=plan[5, j], kind='front', a=edge['front'], b=edge['arm'], h=edge['hand'], u=u, v=1., size=.35))
        sides.append((s, grid, edge, plan))
    for s, sg in SIDES: side(s, sg)
    nb = len(R.name)
    for s, grid, edge, plan in sides:
        L['S'] = -1 if s == 'left' else 1
        def add(W, h, e, x):                                            # share h of the points goes to the bones of the edge e at x
            w, names = edge[e][1](x)
            for c, n in enumerate(names): W[:, R.i[n]] += h * w[:, c]
        for k in (1, 2, 3, 4, 5):
            v3 = C[f'web_{k}_{s}'][0]; U, Q, P, T = grid(k, (.0, 1), (0, 1)); i = T.query(v3)[1]; u, v = U[i], Q[i]; W = np.zeros((len(v3), nb))
            if k < 4:
                w = L['scallop'](u, v, (.20, .22, .24)[k - 1]); hv = hats(v, (0, .5, 1)); hu = hats(w, NU); add(W, hv[:, 0], k, w); add(W, hv[:, 2], k + 1, w); W[:, R.i[f'winghand_{s}']] += hv[:, 1] * hu[:, 0]
                for j in range(3): W[:, R.i[plan[k, j]]] += hv[:, 1] * hu[:, j + 1]
            elif k == 4:
                hu, hv = hats(u, NV), hats(v, (0, .33, .67, 1)); add(W, hu[:, 0] * hv[:, :3].sum(1), 'arm', v); add(W, (1 - hu[:, 0]) * hv[:, 0], 4, u); add(W, hv[:, 3], 'body', u)
                for a in range(3):
                    for b in range(2): W[:, R.i[plan[4, a, b]]] += hu[:, a + 1] * hv[:, b + 1]
            else:
                hu = hats(u, (0, .33, .67, 1)); hv = ss(0, 1, v); add(W, 1 - hv, 'arm', u); W[:, R.i[f'winghand_{s}']] += hv * hu[:, 0]; add(W, hv * hu[:, 3], 'front', u); W[:, R.i[plan[5, 0]]] += hv * hu[:, 1]; W[:, R.i[plan[5, 1]]] += hv * hu[:, 2]
            out[f'web_{k}_{s}'] = W
    return webs
def brentish(f, y): x = np.linspace(0, 1, 2001); return x[np.argmin(abs(np.array([float(f(t)) for t in x]) - y))]
def four(W):                                                             # the four strongest bones of every point
    i = np.argsort(-W, 1)[:, :4]; w = np.take_along_axis(W, i, 1); i = np.where(w > 0, i, 0); return i, w / w.sum(1, keepdims=True)
if __name__ == '__main__':
    C, R, W, _ = build(); print(len(R.name), 'bones'); A = np.concatenate([W[n] for n in C]); s = np.sort(A, 1)[:, ::-1]; print('sum of weights', A.sum(1).min().round(6), A.sum(1).max().round(6), '| lost beyond four bones: worst', s[:, 4:].sum(1).max().round(3), 'mean', s[:, 4:].sum(1).mean().round(5)); print('teeth in the jaw', sum(W[n][0, R.i['jaw']] == 1 for n in W if n.startswith('teeth')))
