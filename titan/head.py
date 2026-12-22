"""Where the head sits: its axes and centre, matched to the picture."""
import numpy as np
from math import sin, cos, radians
import body as B
Rx = lambda a: np.array([[1, 0, 0], [0, cos(a), -sin(a)], [0, sin(a), cos(a)]])
Ry = lambda a: np.array([[cos(a), 0, sin(a)], [0, 1, 0], [-sin(a), 0, cos(a)]])
Rz = lambda a: np.array([[cos(a), -sin(a), 0], [sin(a), cos(a), 0], [0, 0, 1]])
M = np.stack([B.RIGHT, B.UP, -B.FWD], 1) @ Rz(radians(16)) @ Ry(radians(-28)) @ Rx(radians(18)); C0 = B.at(700, 105, 18.6)
w = lambda p: C0 + np.asarray(p, float) @ M.T
def plane_points(Q, p0, n):
    """Picture points dropped onto a plane in the head's frame."""
    p0, n = w(p0), M @ B.unit(np.array(n, float)); r = (Q[:, :1] - B.W / 2) / B.F * B.RIGHT + (B.H / 2 - Q[:, 1:]) / B.F * B.UP + B.FWD; return B.EYE + r * (((p0 - B.EYE) @ n) / (r @ n))[:, None]
