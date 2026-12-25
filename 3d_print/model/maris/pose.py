"""Puts all parts in place and writes out/posed.glb for the pictures."""
import sys, os, numpy as np, trimesh
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sculpt'))
from check import load
from frames import S, I, T, HEAD, FLOOR, Rm, X, arm, leg, sword
SINK = .9                                                                                       # the boots stand this deep in the planks, so that everything is one piece
def build():
    """list of (name, mesh in place, colour)"""
    o = []
    def put(n, M, *names):
        for name, m, c in load(n):
            if names and name not in names: continue
            w = m.copy(); w.apply_transform(M); w.invert() if w.volume < 0 else 0; o.append((name, w, c))
    put('01_head', HEAD); put('03_hair', HEAD); eye = T([7.9, -14.4, 29.4]); e = ('white_', 'iris', 'ringd', 'pupil'); put('02_eyes', HEAD @ eye, *e, 'glint_L'); put('02_eyes', HEAD @ S @ eye, *e, 'glint_R'); put('04_torso', I); put('11_cape', I)
    for s, m in (('L', I), ('R', S)):
        A, E, W = arm(s); H, B = leg(s); put('05_arms', m @ A, 'sleeve_' + s, 'band', 'pauldron'); put('06_cuffs', m @ E); put('07_hands', m @ W, 'grip' if s == 'R' else 'open'); put('08_stripe', m @ H); put('09_boot', m @ B)
    put('10_sword', sword()[0]); put('12_stand', T([-1.5, -1.5, FLOOR + SINK])); return o
def glb(parts, path, colours=None):
    sc = trimesh.Scene()
    for k, (n, m, c) in enumerate(parts):
        w = trimesh.Trimesh(m.vertices, m.faces, process=False); w.apply_transform(Rm(-np.pi / 2, X)); w.apply_scale(.001); mat = trimesh.visual.material.PBRMaterial(name=c)
        if colours: rgb = [int(colours[c][j:j + 2], 16) / 255 for j in (0, 2, 4)]; mat = trimesh.visual.material.PBRMaterial(name=c, baseColorFactor=[int(round(255 * (x / 12.92 if x < .04045 else ((x + .055) / 1.055) ** 2.4))) for x in rgb] + [255], metallicFactor=.6 if c == 'silver' else 0., roughnessFactor=.35 if c == 'silver' else .55)
        w.visual = trimesh.visual.TextureVisuals(material=mat); sc.add_geometry(w, node_name=f'{n}_{k}', geom_name=f'{n}_{k}')
    sc.export(path)
if __name__ == '__main__': p = build(); glb(p, 'out/posed.glb'); z = [m.bounds[:, 2] for _, m, _ in p]; print('height', round(max(b[1] for b in z) - min(b[0] for b in z), 1), 'mm with the stand,', round(max(b[1] for b in z) - FLOOR, 1), 'mm without')
