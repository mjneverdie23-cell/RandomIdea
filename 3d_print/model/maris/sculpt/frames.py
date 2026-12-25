"""The pose: where every part sits. Hips at (7.6, 0, 42). The right side is drawn as a left one and mirrored."""
import numpy as np
from trimesh.transformations import rotation_matrix as Rm, translation_matrix as T
from lib import SIZE as Q
X, Y, Z = [1, 0, 0], [0, 1, 0], [0, 0, 1]; r = lambda a, ax: Rm(np.radians(a), ax); I = np.eye(4); S = np.diag([-1, 1, 1, 1.])
ARMS = dict(R=(18, 6, 60, 5), L=(17, -6, 24, 12))                                              # out, forward, bend, twist
LEGS = dict(R=(9, 1, 16), L=(9, 1, 20)); LEAN, BLADE = (0, -.2, 1.), 90                         # out, forward, foot turned out; lean of the sword
HEAD = T([0, .5, Q['NKZ']]) @ r(-7, Z) @ r(1, X) @ r(2, Y)
def arm(s):                                                                                    # shoulder, elbow and wrist
    o, f, b, t = ARMS[s]; A = T([9.6, 0, Q['SHZ']]) @ r(-o, Y) @ r(-f, X) @ T([11.4, 0, 0]); E = A @ T([0, 0, -Q['UAL']]) @ r(t, Z) @ r(-b, X); W = E @ T([0, 0, -Q['FAL']])
    if s == 'R':                                                                               # the wrist turns until the sword stands as wanted
        y = W[:3, :3] @ [0, -1., 0]; u = np.array(LEAN) / np.linalg.norm(LEAN); v = np.cross(y, u); R = np.eye(4); R[:3, :3] = Rm(np.arctan2(np.linalg.norm(v), y @ u), v)[:3, :3] @ W[:3, :3]; R[:3, 3] = W[:3, 3]; return A, E, R
    return A, E, W @ r(-4, X) @ r(-6, Y)
def leg(s):                                                                                    # hip and boot
    o, f, y = LEGS[s]; H = T([7.6, 0, 42]) @ r(-o, Y) @ r(-f, X); B = np.eye(4); B[:3, 3] = (H @ T([0, 0, -Q['THL']]))[:3, 3]; return H, B @ r(y, Z)
FLOOR = leg('L')[1][2, 3] - Q['SHL']                                                           # height of the soles
def sword():
    H = S @ arm('R')[2]; c = (H @ [-3.9, -.3, -11.3, 1])[:3]; a = H[:3, :3] @ [0, -1., 0]; a *= np.sign(a[2]); k = (c[2] - FLOOR + 1.6) / a[2]; x = H[:3, :3] @ [-1., 0, 0]; x -= (x @ a) * a; x /= np.linalg.norm(x); M = np.eye(4); M[:3, 0] = x; M[:3, 1] = np.cross(a, x); M[:3, 2] = a; M = M @ r(BLADE, Z); M[:3, 3] = c - a * k; return M, k
if __name__ == '__main__': print('floor', round(FLOOR, 2), '| hand holds the sword', round(sword()[1], 1), 'mm above its tip: SWL should be', round(sword()[1] - 55.5, 1))
