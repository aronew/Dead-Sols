"""save.py [OUT.json] : builds the figure and writes it in the format of DISTRICTS.md, section 4 (default woman.json)"""
import make, sys, os, json, numpy as np
from scipy.optimize import least_squares
H, X0, Z0 = make.HIGH, make.MIDDLE, make.FOOT; sx = lambda x: round((x - X0) / H, 4); sz = lambda y: round((Z0 - y) / H, 4)
# the rings of light, read from the picture (their near halves). The uppermost one crosses the forehead: left out. The next one is set 10 px lower, so that it never glides over the mouth
RINGS = {"2": (10, "948,190 1006,175.5 1025,171.5 1055,167.6 1098,163 1232,161.5 1345,175"), "3": (0, "927,293 990,274.5 1028,268 1080,262.5 1140,259 1200,259.3 1250,262 1345,275"),
         "4": (0, "870,395 900,389 950,378 1000,370.5 1050,365 1100,362 1150,361 1200,361.5 1250,363 1300,366.5 1350,372 1400,380 1429,387"),
         "5": (0, "895,493 920,489 950,483.5 1000,476 1050,471 1100,467 1200,463.5 1300,467 1350,470.5 1410,479 1429,483"), "6": (0, "890,595 940,585 1000,575 1050,569.5 1100,565 1200,560.3 1260,560")}
def rings(a=305.):
    out = []
    for n, (down, t) in RINGS.items():
        P = np.array([[float(v) for v in q.split(",")] for q in t.split()]); c = lambda x: np.sqrt(np.clip(1 - ((x - X0) / a) ** 2, 0, None)); use = np.abs(P[:, 0] - X0) < a * .97
        r = least_squares(lambda p: ((p[0] - p[1] * c(P[:, 0]) - p[2] * (P[:, 0] - X0)) - P[:, 1])[use], [400., 60., 0.], bounds=([0, 20, -.06], [900, 130, .06])); cy, b, k = r.x
        out.append({"z": sz(cy + down), "wide": round(2 * a / H, 4), "flat": round(-2 * b / H, 4), "tilt": round(float(np.degrees(np.arctan(k))), 2)})
    return out
BENDS = [{"what": "hairpin with its tags", "at": [sx(1032), sz(80)], "way": [-.962, .274], "long": .0147, "degrees": 2.5, "seconds": 5.5, "late": 0.0},
         {"what": "head, a slow nod", "at": [sx(1140), sz(215)], "way": [0, 1], "long": .28, "degrees": 1.0, "seconds": 11, "late": 0.2},
         {"what": "hand", "at": [sx(1312), sz(345)], "way": [1, .2], "long": .295, "degrees": 1.5, "seconds": 9, "late": 0.0}]
if __name__ == "__main__":
    T = make.tones(); f = {"about": "The coral woman of light with the open hand, from the reference picture of the harbour (harbour.png)", "kind": "flat", "tones": make.to_figure(T), "bends": BENDS, "rings": rings(), "foot": 0.22}
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(make.HERE, "woman.json"); json.dump(f, open(out, "w"), separators=(",", ":")); print(out, make.count(T), "points", os.path.getsize(out), "bytes"); [print(r) for r in f["rings"]]
