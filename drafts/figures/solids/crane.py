#!/usr/bin/env python3
"""crane.py [OUT.json]: the paper crane of the harbour as a folded body.

How it is thought: the reference picture is taken as a pure side view of an upright crane whose two halves are alike. Seen from the side both
raised wings lie over each other (the one big wing of the picture), and so do both sides of body, tail, neck and head; every line of the
picture gets a natural meaning. x and z of every corner are read from the picture (pixels of the crop work/crane4.png), only the depth
(how far a corner stands out to each side) is ours. Every face is exactly flat, and a fan of triangles from its first corner fills it."""
import json, sys, numpy as np
X0, FOOT, HIGH = 661.5, 1026.0, 954.0                                # the middle, the lowest and the height of the crane in the crop
P = {"H": (718, 545), "A": (55, 804), "Ht": (1117, 254), "Bk": (1268, 384), "Nf": (909, 1021), "Jr": (1103, 330),
     "T": (101, 72), "S": (362, 733), "B": (455, 776), "W": (677, 573), "F": (815, 760), "R": (396, 794), "Q": (827, 873), "K": (849, 1026),
     "L1": (683, 941), "L2": (470, 885), "Nb": (857, 928), "Rt": (1097, 285), "J": (1084, 319), "Hb": (1058, 276), "Ni": (868, 996)}
def meet(a, b, c, d):
    a, b, c, d = (np.array(P[p] if isinstance(p, str) else p, float) for p in (a, b, c, d)); return tuple(a + (b - a) * np.linalg.solve(np.stack([b - a, c - d], 1), c - a)[0])
P["P0"] = meet("Hb", (848.6, 659.7), "H", "F")                       # the back of the neck comes down on the front edge of the hump
P["G"] = meet("Hb", "P0", "H", (845, 655))                           # where the ridge of the hump runs into the neck
P["X"] = meet("K", (889, 962), "Nb", "Nf")                           # the notch between the two feet

def build(t=.62, n0=.1, k=.014, jaw=.012, bent=.022, spin=-48):
    xz = {n: np.array([(p[0] - X0) / HIGH, (FOOT - p[1]) / HIGH]) for n, p in P.items()}
    crease = lambda z: xz["Nb"] + (xz["Rt"] - xz["Nb"]) * (z - xz["Nb"][1]) / (xz["Rt"][1] - xz["Nb"][1])
    xz["Jc"] = crease(xz["J"][1])                                    # where the throat begins under the head
    D = {n: 0.0 for n in ("H", "G", "A", "Ht", "Bk", "Nf", "Jr", "Q", "Ni", "X")}   # corners in the middle plane
    def plane(names, corner):
        """how far a corner stands out if it lies in one plane with three others"""
        M = np.array([[*xz[n], 1] for n in names]); return float(np.array([*xz[corner], 1]) @ np.linalg.solve(M, [D[n] for n in names]))
    D["Nb"] = n0; D["Rt"] = plane(("Nb", "Nf", "Jr"), "Rt")          # the throat is flat
    slope = (D["Rt"] - n0) / (xz["Rt"][1] - xz["Nb"][1]); wide = lambda z: n0 + slope * (z - xz["Nb"][1])
    for n in ("Hb", "P0", "Jc"): D[n] = wide(xz[n][1])               # the sides of the neck stand upright, wide below and narrow above
    D["F"] = D["P0"] * np.hypot(*(xz["F"] - xz["H"])) / np.hypot(*(xz["P0"] - xz["H"]))   # P0 lies on the edge from H to F
    D["B"] = plane(("A", "Q", "F"), "B"); D["R"] = plane(("A", "Q", "F"), "R")
    D["W"] = plane(("H", "B", "F"), "W"); D["T"] = t; D["S"] = plane(("T", "B", "W"), "S") + bent      # the trailing strip of the wing is bent a little
    D["K"] = k; D["L1"] = plane(("A", "Q", "K"), "L1"); D["L2"] = plane(("A", "Q", "K"), "L2"); D["J"] = jaw
    half = [("wing", ["T", "B", "W"]), ("wing, strip", ["T", "S", "B"]), ("wing's root", ["S", "R", "B"]), ("hump", ["H", "W", "B", "F", "P0"]), ("hump, front", ["H", "P0", "G"], "mid"),
            ("side", ["Q", "F", "B", "R", "A"]), ("keel", ["Q", "A", "L2", "L1", "K"]), ("neck", ["Hb", "P0", "Nb", "Jc", "Rt"]), ("throat", ["Jc", "Nb", "Nf", "Jr"]),
            ("gusset", ["F", "K", "Nb"], "mid"), ("gusset", ["Nb", "K", "X"], "mid"), ("gusset", ["P0", "F", "Nb"], "light"), ("skull", ["Hb", "Rt", "Ht"]), ("beak", ["Ht", "Rt", "Bk"]), ("jaw", ["Rt", "J", "Bk"])]
    middle = [("foot", ["X", "Ni", "Nf"], "light"), ("head, top", ["Hb-", "Ht", "Hb+"])]
    folds = "T S,S R,S B,B W,W T,W H,H P0,P0 F,B F,H G,G P0,A R,R B,F Q,Q K,A L2,L2 L1,L1 K,A Q,Hb P0,Rt Jc,Jc Nb,Nf Jr,P0 Nb,Nb Nf,K Ni,Ni X,Ni Nf,Hb Ht,Ht Bk,Rt Ht,Rt Bk,J Bk"
    pts, index = [], {}
    def at(n, side):
        if n[-1] in "+-": n, side = n[:-1], 1 if n[-1] == "+" else -1
        key = (n, 0 if abs(D[n]) < 1e-9 else side)
        if key not in index: index[key] = len(pts); pts.append([round(float(xz[n][0]), 5), round(float(side * D[n]), 5), round(float(xz[n][1]), 5)])
        return index[key]
    faces, lines, names = [], [], []
    for part, sides in ((half, (-1, 1)), (middle, (1,))):
        for side in sides:
            for e in part: f = [at(n, side) for n in e[1]]; faces.append({"at": f, "tone": e[2]} if len(e) > 2 else f); names.append(e[0] + ("" if part is middle else " -" if side < 0 else " +"))
    for side in (-1, 1):
        for l in folds.split(","):
            i, j = sorted(at(n, side) for n in l.split())
            if i != j and [i, j] not in lines: lines.append([i, j])
    build.D, build.names = D, names
    return {"about": "the paper crane of light over the round house of the harbour (harbour.png), folded from flat faces", "kind": "solid", "points": pts, "faces": faces, "lines": lines, "spin": spin}
if __name__ == "__main__":
    f = build(); out = sys.argv[1] if len(sys.argv) > 1 else "crane.json"; json.dump(f, open(out, "w"), separators=(",", ":"), ensure_ascii=False)
    print({k: round(float(v), 3) for k, v in build.D.items() if v})
    from figure import solid_shapes, check_solid, normal, turned, at_of, LIGHT
    P3 = turned(f, 0); print("light on each face, seen from the side:", {n: round(float(-(m if m[1] <= 0 else -m) @ LIGHT), 2) for n, m in ((n, normal(P3[at_of(a)])) for n, a in zip(build.names, f["faces"]))})
