"""Shared loader: MakeHuman hm08 base mesh + targets -> numpy arrays in Blender space (Z up, metres, facing -Y)."""
import numpy as np, os
MH = "/home/user/oz_dl/mh/makehuman/data"
MP = "/home/user/oz_dl/mpfb2/src/mpfb/data"
HEIGHT = 1.70
MACRO = [("universal-male-young-averagemuscle-minweight", 0.45), ("universal-male-young-maxmuscle-minweight", 0.20),
         ("universal-male-young-averagemuscle-averageweight", 0.20),
         ("asian-male-young", 0.45), ("caucasian-male-young", 0.35), ("african-male-young", 0.20)]
# hand-picked shape targets (slim neck, narrow shoulders, rounder young face) - applied before photo fitting
DETAIL = [("neck/neck-scale-horiz-decr", 0.25), ("torso/torso-scale-horiz-decr", 0.15),
          ("head/head-round", 0.3), ("head/head-fat-incr", 0.15), ("cheek/l-cheek-volume-incr", 0.4), ("cheek/r-cheek-volume-incr", 0.4),
          ("mouth/mouth-lowerlip-volume-incr", 0.5), ("mouth/mouth-upperlip-volume-incr", 0.3), ("nose/nose-scale-horiz-incr", 0.35),
          ("nose/nose-point-width-incr", 0.4), ("nose/nose-flaring-incr", 0.3), ("chin/chin-width-incr", 0.2), ("ears/l-ear-flap-incr", 0.2), ("ears/r-ear-flap-incr", 0.2)]


def load_obj(path):
    V, VT, F, FG = [], [], [], []
    grp = None
    for line in open(path):
        if line.startswith("v "):
            V.append([float(x) for x in line.split()[1:4]])
        elif line.startswith("vt "):
            VT.append([float(x) for x in line.split()[1:3]])
        elif line.startswith("g "):
            grp = line.split()[1]
        elif line.startswith("f "):
            F.append([tuple(int(i) - 1 if i else -1 for i in (p.split("/") + [""])[:2]) for p in line.split()[1:]])
            FG.append(grp)
    return np.array(V), VT, F, FG


def apply_target(V, path, w):
    if w == 0 or not os.path.exists(path):
        if w: print("missing target", path)
        return
    for line in open(path):
        if line[0] in "#\n":
            continue
        p = line.split()
        V[int(p[0])] += w * np.array([float(p[1]), float(p[2]), float(p[3])])


def to_blender(V):
    return np.stack([V[:, 0], -V[:, 2], V[:, 1]], 1) * 0.1


def load_base():
    V, VT, F, FG = load_obj(f"{MH}/3dobjs/base.obj")
    for n, w in MACRO:
        apply_target(V, f"{MH}/targets/macrodetails/{n}.target", w)
    for n, w in DETAIL:
        apply_target(V, f"{MH}/targets/{n}.target", w)
    P = to_blender(V)
    body_idx = sorted({i for f, g in zip(F, FG) if g == "body" for i, _ in f})
    bz = P[body_idx, 2]
    z0 = bz.min(); s = HEIGHT / (bz.max() - bz.min())
    P[:, 2] -= z0; P *= s
    groups = {}
    for f, g in zip(F, FG):
        groups.setdefault(g, set()).update(i for i, _ in f)
    return dict(P=P, VT=VT, F=F, FG=FG, groups=groups, body_idx=body_idx, z0=z0, s=s)


def fit_mhclo(path, P, ref_scale_P):
    """Fit a MakeHuman proxy (.mhclo) to deformed base verts P (blender space). Returns verts, uv-faces of the proxy obj."""
    lines = open(path).read().split("\n")
    scales = {}; refs = []; objf = None; inv = False
    for l in lines:
        t = l.split()
        if not t: continue
        if t[0] == "obj_file": objf = os.path.join(os.path.dirname(path), t[1])
        elif t[0] in ("x_scale", "y_scale", "z_scale"): scales[t[0]] = (int(t[1]), int(t[2]), float(t[3]))
        elif t[0] == "verts": inv = True; continue
        elif inv and len(t) == 9:
            refs.append(([int(x) for x in t[:3]], [float(x) for x in t[3:6]], [float(x) for x in t[6:9]]))
        elif inv and len(t) == 1:
            refs.append(([int(t[0])] * 3, [1, 0, 0], [0, 0, 0]))
    # scale factors measured in MH space (x, y, z) -> map to blender: bx=mx, by=-mz, bz=my
    Pm = np.stack([P[:, 0], P[:, 2], -P[:, 1]], 1)  # back to MH axes (metres)
    sx = abs(Pm[scales["x_scale"][0], 0] - Pm[scales["x_scale"][1], 0]) / (scales["x_scale"][2] * 0.1 * ref_scale_P)
    sy = abs(Pm[scales["y_scale"][0], 1] - Pm[scales["y_scale"][1], 1]) / (scales["y_scale"][2] * 0.1 * ref_scale_P)
    sz = abs(Pm[scales["z_scale"][0], 2] - Pm[scales["z_scale"][1], 2]) / (scales["z_scale"][2] * 0.1 * ref_scale_P)
    out = []
    for vi, w, o in refs:
        p = sum(w[k] * Pm[vi[k]] for k in range(3)) + np.array([o[0] * sx, o[1] * sy, o[2] * sz]) * 0.1 * ref_scale_P
        out.append(p)
    out = np.array(out)
    V2, VT2, F2, FG2 = load_obj(objf)
    return np.stack([out[:, 0], -out[:, 2], out[:, 1]], 1), VT2, F2
