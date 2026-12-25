"""Just enough glTF reading and writing for the rig. Everything outside is Z up."""
import json, struct
import numpy as np
CT = {5121: np.uint8, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
NC = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}
zup = lambda a: np.stack([a[:, 0], -a[:, 2], a[:, 1]], 1)
yup = lambda a: np.stack([a[:, 0], a[:, 2], -a[:, 1]], 1)

def load(path):
    b = open(path, "rb").read(); n = struct.unpack("<I", b[12:16])[0]
    return json.loads(b[20:20 + n]), b[28 + n:]

def acc(j, buf, i):
    a = j["accessors"][i]; v = j["bufferViews"][a["bufferView"]]; k = NC[a["type"]]; t = np.dtype(CT[a["componentType"]])
    o = v.get("byteOffset", 0) + a.get("byteOffset", 0); st = v.get("byteStride", 0)
    if st and st != k * t.itemsize:
        r = np.frombuffer(buf, np.uint8, st * (a["count"] - 1) + k * t.itemsize, o)
        return np.stack([np.frombuffer(r[s * st:s * st + k * t.itemsize].tobytes(), t) for s in range(a["count"])])
    return np.frombuffer(buf, t, a["count"] * k, o).reshape(a["count"], k)

def local(n):
    if "matrix" in n: return np.array(n["matrix"], float).reshape(4, 4).T
    M = np.eye(4); x, y, z, w = n.get("rotation", (0, 0, 0, 1))
    M[:3, :3] = np.array([[1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)], [2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w)], [2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)]]) @ np.diag(n.get("scale", (1, 1, 1)))
    M[:3, 3] = n.get("translation", (0, 0, 0)); return M

def worlds(j):
    W = {}
    def go(i, P):
        W[i] = P @ local(j["nodes"][i])
        for c in j["nodes"][i].get("children", []): go(c, W[i])
    for r in j["scenes"][j.get("scene", 0)]["nodes"]: go(r, np.eye(4))
    return W

def read_parts(path):
    """name -> (positions, normals, triangles, material dict)"""
    j, buf = load(path); W = worlds(j); out = {}
    for i, n in enumerate(j["nodes"]):
        if "mesh" not in n: continue
        for pi, p in enumerate(j["meshes"][n["mesh"]]["primitives"]):
            M = W[i]; A = p["attributes"]
            P = acc(j, buf, A["POSITION"]) @ M[:3, :3].T + M[:3, 3]
            N = acc(j, buf, A["NORMAL"]) @ M[:3, :3].T
            out[n["name"] + (f"#{pi}" if pi else "")] = (zup(P), zup(N), acc(j, buf, p["indices"]).reshape(-1, 3).astype(np.uint32), j["materials"][p["material"]])
    return out

class Writer:
    def __init__(s):
        s.b = bytearray(); s.j = {"asset": {"version": "2.0"}, "scene": 0, "scenes": [{"nodes": []}], "nodes": [], "meshes": [], "materials": [], "accessors": [], "bufferViews": []}; s.m = {}
    def acc(s, a, kind, target=None, mm=False):
        a = np.ascontiguousarray(a); s.b += b"\0" * (-len(s.b) % 4)
        v = {"buffer": 0, "byteOffset": len(s.b), "byteLength": a.nbytes}
        if target: v["target"] = target
        s.j["bufferViews"].append(v); s.b += a.tobytes()
        d = {"bufferView": len(s.j["bufferViews"]) - 1, "componentType": {np.dtype(t): c for c, t in CT.items()}[a.dtype], "count": len(a), "type": kind}
        if mm: f = a.reshape(len(a), -1); d["min"], d["max"] = f.min(0).tolist(), f.max(0).tolist()
        s.j["accessors"].append(d); return len(s.j["accessors"]) - 1
    def mat(s, m):
        k = json.dumps(m, sort_keys=True)
        if k not in s.m: s.m[k] = len(s.j["materials"]); s.j["materials"].append(m)
        return s.m[k]
    def mesh(s, name, P, N, F, m, J=None, W=None):
        at = {"POSITION": s.acc(yup(P).astype(np.float32), "VEC3", 34962, True), "NORMAL": s.acc(yup(N).astype(np.float32), "VEC3", 34962)}
        if J is not None: at["JOINTS_0"] = s.acc(J.astype(np.uint16), "VEC4", 34962); at["WEIGHTS_0"] = s.acc(W.astype(np.float32), "VEC4", 34962)
        s.j["meshes"].append({"name": name, "primitives": [{"attributes": at, "indices": s.acc(F.astype(np.uint32).reshape(-1), "SCALAR", 34963), "material": s.mat(m)}]})
        s.j["nodes"].append({"name": name, "mesh": len(s.j["meshes"]) - 1}); return len(s.j["nodes"]) - 1
    def save(s, path):
        s.b += b"\0" * (-len(s.b) % 4); s.j["buffers"] = [{"byteLength": len(s.b)}]
        t = json.dumps(s.j, separators=(",", ":")).encode(); t += b" " * (-len(t) % 4)
        open(path, "wb").write(struct.pack("<4sII", b"glTF", 2, 28 + len(t) + len(s.b)) + struct.pack("<I4s", len(t), b"JSON") + t + struct.pack("<I4s", len(s.b), b"BIN\0") + bytes(s.b))

def write_static(path, parts):
    w = Writer()
    for n, p in parts.items(): w.j["scenes"][0]["nodes"].append(w.mesh(n, *p))
    w.save(path)

def read_skins(path):
    """name -> (rest positions, joint indices, weights, joint names)"""
    j, buf = load(path); W = worlds(j); out = {}
    for i, n in enumerate(j["nodes"]):
        if "skin" not in n: continue
        p = j["meshes"][n["mesh"]]["primitives"][0]["attributes"]
        out[n["name"]] = (zup(acc(j, buf, p["POSITION"])), acc(j, buf, p["JOINTS_0"]).astype(int), acc(j, buf, p["WEIGHTS_0"]).astype(float), [j["nodes"][k]["name"] for k in j["skins"][n["skin"]]["joints"]])
    return out
