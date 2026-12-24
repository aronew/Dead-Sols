#!/usr/bin/env python3
"""figure.py FILE.json OUT.png [--colours coral|cyan|green|amber|flat|FILE.json] [--on "#1d3a5f"|PICTURE.png] [--high 1200] [--turn 0] [--time 0] [--pose 0]

Draws a figure (DISTRICTS.md, section 4) and checks it: rings closed the wrong way, shapes over each other, gaps, too many points.
--colours FILE.json: {"deep": ["#rrggbb", alpha], "mid": …, "light": …, "line": …}. --on PICTURE.png: laid over it, the figure as high as the picture.
--time: seconds, for its bends. --turn: degrees, for a solid."""
import argparse, json, math
import cv2, numpy as np, shapely
from shapely.geometry import Polygon
SETS = {"coral": {"deep": ["#b04f58", .55], "mid": ["#e4715f", .68], "light": ["#f98f73", .80], "line": ["#ffc9a6", .95]},
        "cyan": {"deep": ["#1f7f92", .50], "mid": ["#3fb4c4", .62], "light": ["#76dbe4", .75], "line": ["#c8fbf6", .95]},
        "green": {"deep": ["#2f7d63", .50], "mid": ["#58b685", .60], "light": ["#8be0a4", .75], "line": ["#d2ffd5", .95]},
        "amber": {"deep": ["#b47c4e", .55], "mid": ["#dba263", .68], "light": ["#f6c67c", .82], "line": ["#fff0c2", .95]},
        "flat": {"deep": ["#2b2f3a", 1], "mid": ["#6d6f78", 1], "light": ["#cfc7b6", 1], "line": ["#15171c", 1]}}
ORDER = ["deep", "mid", "light", "line"]
rgb = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.float32)

def bend(p, bends, t):
    p = np.asarray(p, float).copy()
    for b in bends:
        at, way = np.array(b["at"], float), np.array(b["way"], float); way /= np.hypot(*way)
        d = np.clip((p - at) @ way / b["long"], 0, None); d = np.minimum(d, 1) ** 2 * (3 - 2 * np.minimum(d, 1))
        a = np.radians(b["degrees"]) * d * math.sin(2 * math.pi * (t / b["seconds"] + b.get("late", 0)))
        q = p - at; p = at + np.stack([q[:, 0] * np.cos(a) - q[:, 1] * np.sin(a), q[:, 0] * np.sin(a) + q[:, 1] * np.cos(a)], 1)
    return p

def flat_shapes(f, pose, t):
    tones = f["poses"][pose % len(f["poses"])]["tones"] if "poses" in f else f["tones"]
    return {k: [[bend(r, f.get("bends", []), t) for r in s] for s in v] for k, v in tones.items()}

def solid_shapes(f, turn):
    P = np.array(f["points"], float); a = math.radians(turn); c, s = math.cos(a), math.sin(a)
    P = np.stack([P[:, 0] * c - P[:, 1] * s, P[:, 0] * s + P[:, 1] * c, P[:, 2]], 1); L = np.array((-.45, .55, -.7)); L /= np.linalg.norm(L)
    out = {k: [] for k in ORDER}; todo = []
    for face in f["faces"]:
        q = P[face]; n = np.cross(q, np.roll(q, -1, 0)).sum(0); n /= np.linalg.norm(n) + 1e-9
        if n[1] > 0: n = -n
        v = -(n @ L); todo.append((-q[:, 1].mean(), "light" if v > .55 else "mid" if v > .1 else "deep", q[:, (0, 2)]))
    todo.sort(key=lambda e: e[0]); return todo, [P[l][:, (0, 2)] for l in f.get("lines", [])]

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("file"); ap.add_argument("out")
    ap.add_argument("--colours", default="coral"); ap.add_argument("--on", default="#16283f"); ap.add_argument("--high", type=int, default=1200)
    ap.add_argument("--turn", type=float, default=0); ap.add_argument("--time", type=float, default=0); ap.add_argument("--pose", type=int, default=0)
    a = ap.parse_args(); f = json.load(open(a.file)); col = SETS.get(a.colours) or json.load(open(a.colours)); SS = 3
    if f.get("kind", "flat") == "flat":
        S = flat_shapes(f, a.pose, a.time); pts = np.concatenate([np.asarray(s[0]) for v in S.values() for s in v])
        polys, bad = {}, 0
        for k, v in S.items():
            ps = [Polygon(s[0], s[1:]) for s in v]; bad += sum(not p.is_valid for p in ps); polys[k] = shapely.union_all([p if p.is_valid else p.buffer(0) for p in ps]) if ps else Polygon()
        ks = list(polys); over = sum(polys[x].intersection(polys[y]).area for i, x in enumerate(ks) for y in ks[i + 1:]); inside = [sum(p.area for p in (g.geoms if hasattr(g, "geoms") else [g])) for g in polys.values()]
        whole = shapely.union_all(list(polys.values())); slits = sum(Polygon(r).area for g in (whole.geoms if hasattr(whole, "geoms") else [whole]) for r in g.interiors if Polygon(r).area < 1e-4)
        n = sum(len(r) for v in S.values() for s in v for r in s)
        print(f"{sum(len(v) for v in S.values())} shapes, {n} points; from x {pts[:,0].min():.3f} to {pts[:,0].max():.3f}, z {pts[:,1].min():.3f} to {pts[:,1].max():.3f}; broken shapes {bad}; over each other {over:.6f}; slits {slits:.6f}; areas " + ", ".join(f"{k} {x:.4f}" for k, x in zip(ks, inside)))
    else:
        todo, lines = solid_shapes(f, a.turn); pts = np.concatenate([q for _, _, q in todo]); print(len(f["points"]), "points,", len(f["faces"]), "faces,", len(f.get("lines", [])), "lines")
    H = a.high; m = 0.04; x0, x1 = pts[:, 0].min() - m, pts[:, 0].max() + m; z0, z1 = min(0, pts[:, 1].min()) - m, pts[:, 1].max() + m
    if a.on.startswith("#"):
        k = H / (z1 - z0); W = round((x1 - x0) * k); img = np.full((H, W, 3), rgb(a.on), np.float32)
    else:
        img = cv2.cvtColor(cv2.imread(a.on), cv2.COLOR_BGR2RGB).astype(np.float32); H, W = img.shape[:2]; k = float(H); z0, z1 = 0, 1; x0 = -W / H / 2
    to = lambda p: np.round(np.stack([(np.asarray(p)[:, 0] - x0) * k * SS, (z1 - np.asarray(p)[:, 1]) * k * SS], 1) * 16).astype(np.int32)
    def lay(rings, key):
        nonlocal img
        M = np.zeros((H * SS, W * SS), np.uint8); cv2.fillPoly(M, [to(r) for r in rings], 255, cv2.LINE_8, 4)
        v = cv2.resize(M, (W, H), interpolation=cv2.INTER_AREA).astype(np.float32)[..., None] / 255
        if f.get("foot"):
            z = z1 - (np.arange(H) + .5) / k; v = v * np.clip(z / f["foot"], 0, 1)[:, None, None] ** 0.8
        img = img + (rgb(col[key][0]) - img) * v * col[key][1]
    if f.get("kind", "flat") == "flat":
        for key in ORDER:
            for s in S.get(key, []): lay(s, key)
    else:
        for _, key, q in todo: lay([q], key)
        for l in lines:
            M = np.zeros((H * SS, W * SS), np.uint8); cv2.polylines(M, [to(l)], False, 255, max(1, round(.003 * k * SS)), cv2.LINE_8, 4)
            v = cv2.resize(M, (W, H), interpolation=cv2.INTER_AREA).astype(np.float32)[..., None] / 255; img = img + (rgb(col["line"][0]) - img) * v * col["line"][1]
    cv2.imwrite(a.out, cv2.cvtColor(np.clip(img, 0, 255).astype(np.uint8), cv2.COLOR_RGB2BGR)); print(a.out, W, "x", H)
if __name__ == "__main__":
    main()
