"""The knight's skeleton: joint positions read off the Sculta source, in metres.

Z is up, he faces -Y, and his right side is -X. BONES is an ordered list of
name -> (parent, head, tail). GROUPS says which parts BoneDry may bind to which
bones; RIGID lists the parts that simply ride on one bone.
"""
import numpy as np

def rot(x, y, z):
    """Sculta's rot(x,y,z) in degrees: about X, then Y, then Z."""
    a, b, c = np.radians([x, y, z])
    X = np.array([[1, 0, 0], [0, np.cos(a), -np.sin(a)], [0, np.sin(a), np.cos(a)]])
    Y = np.array([[np.cos(b), 0, np.sin(b)], [0, 1, 0], [-np.sin(b), 0, np.cos(b)]])
    Z = np.array([[np.cos(c), -np.sin(c), 0], [np.sin(c), np.cos(c), 0], [0, 0, 1]])
    return Z @ Y @ X

V = lambda *a: np.array(a, float)
HAND_R = (rot(22, 0, 9), V(-.174, -.240, 1.011))       # hand frame: fingers -y, palm -z, thumb +x
SWORD = (rot(-1.5, 2.5, 0), V(-.203, -.338, .003))     # sword frame: tip at 0, blade along +z to the guard

# finger(x, d, z, l1, l2, l3, r, w, a, b, c) as sculpted, in hand millimetres
FINGERS = {
    "index":  (31, 86, 1, 42, 26, 23, 10.6, .02, 20, 76, 116),
    "middle": (10.3, 91, 3.5, 46, 30, 24, 10.9, 0, 27, 86, 124),
    "ring":   (-10.5, 87, 2.5, 43, 28, 23, 10.4, -.02, 33, 93, 131),
    "little": (-29.5, 78, -1, 34, 22, 20, 9.2, -.05, 38, 99, 138),
}
THUMB = [V(23, -20, -9), V(41, -50, -18), V(47, -79, -31), V(42, -101, -45)]

def finger_points(f, angles=None):
    x, d, z, l1, l2, l3, r, w, *rest = f
    p = [V(x, -d, z - 1)]
    for l, a in zip((l1, l2, .8 * l3), np.radians(rest if angles is None else angles)):
        p.append(p[-1] + l * V(w, -np.cos(a), -np.sin(a)))
    return p

BONES = {}
def bone(name, parent, head, tail): BONES[name] = (parent, V(*head), V(*tail))

bone("root", None, (0, 0, 0), (0, 0, .1))
bone("hips", "root", (0, .005, .95), (0, .005, 1.06))
bone("spine", "hips", (0, .005, 1.06), (0, .005, 1.22))
bone("chest", "spine", (0, .005, 1.22), (0, .0, 1.45))
bone("neck", "chest", (0, 0, 1.47), (0, 0, 1.57))
bone("head", "neck", (0, 0, 1.57), (0, 0, 1.80))
E_R, S_R = V(-.2475, -.024, 1.178), V(-.178, 0, 1.42)
E_L, S_L = V(.267, -.032, 1.180), V(.178, 0, 1.42)
W_R, W_L = HAND_R[1], V(.1377, -.2071, 1.1346)
bone("clavicle_R", "chest", (-.03, .01, 1.44), S_R)
bone("upper_arm_R", "clavicle_R", S_R, E_R)
_p, _c = "upper_arm_R", 3                               # the forearm twists in three steps
for i in range(_c):
    n = "forearm_R" if i == 0 else f"forearm_R_twist{i}"
    bone(n, _p, E_R + (W_R - E_R) * i / _c, E_R + (W_R - E_R) * (i + 1) / _c); _p = n
hr = lambda p: HAND_R[0] @ (np.asarray(p) / 1000) + HAND_R[1]
bone("hand_R", _p, W_R, hr((0, -85, 0)))
for n, f in FINGERS.items():
    q, p = finger_points(f), "hand_R"
    for i in range(3):
        bone(f"{n}{i+1}_R", p, hr(q[i]), hr(q[i + 1])); p = f"{n}{i+1}_R"
for i in range(3):
    bone(f"thumb{i+1}_R", "hand_R" if i == 0 else f"thumb{i}_R", hr(THUMB[i]), hr(THUMB[i + 1]))
bone("clavicle_L", "chest", (.03, .01, 1.44), S_L)
bone("upper_arm_L", "clavicle_L", S_L, E_L)
bone("forearm_L", "upper_arm_L", E_L, W_L)
for s, k, hip, knee, ank, toe in (("R", -1, (-.10, .0, .92), (-.124, -.09, .50), (-.135, -.030, .10), (-.165, -.20, .03)),
                                  ("L", 1, (.10, .0, .92), (.113, .010, .50), (.120, .040, .10), (.165, -.12, .03))):
    bone(f"thigh_{s}", "hips", hip, knee); bone(f"shin_{s}", f"thigh_{s}", knee, ank); bone(f"foot_{s}", f"shin_{s}", ank, toe)
bone("sword", "root", SWORD[1] + SWORD[0] @ V(0, 0, .86), SWORD[1])

FOREARM = ["forearm_R", "forearm_R_twist1", "forearm_R_twist2"]
GROUPS = {   # parts -> bones BoneDry may use, voxel resolution
    "arm_right": (["arm_right"], ["upper_arm_R"] + FOREARM, 120),
    "arm_left": (["arm_left"], ["upper_arm_L", "forearm_L"], 120),
    "hand_right": (["hand_right"], ["hand_R"] + [b for b in BONES if b[:-3] in ("index", "middle", "ring", "little", "thumb")], 160),
    "leg_right": (["leg_right"], ["thigh_R", "shin_R", "foot_R"], 120),
    "leg_left": (["leg_left"], ["thigh_L", "shin_L", "foot_L"], 120),
    "torso": (["surcoat_body"], ["hips", "spine", "chest", "clavicle_R", "clavicle_L"], 96),
    "coif": (["coif"], ["chest", "neck", "head"], 64),
}
