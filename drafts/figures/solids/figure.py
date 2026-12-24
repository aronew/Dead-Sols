#!/usr/bin/env python3
"""figure.py FILE.json OUT.png [--colours coral|cyan|green|amber|flat|FILE.json] [--on "#1d3a5f"|PICTURE.png] [--high 1200] [--turn 0] [--time 0] [--pose 0] [--near] [--below 0]

Draws a figure (DISTRICTS.md, section 4) and checks it: rings closed the wrong way, shapes over each other, gaps, too many points.
--colours FILE.json: {"deep": ["#rrggbb", alpha], "mid": …, "light": …, "line": …}. --on PICTURE.png: laid over it, the figure as high as the picture.
--time: seconds, for its bends. --turn: degrees, for a solid.

Copy of SW/bin/figure.py with more for solids:
- a face may be {"at": [i, j, k, …], "tone": "deep|mid|light|line"} instead of a plain list: it keeps that tone however it stands to the light.
- a solid is checked: faces that are not flat, two faces in the same spot, points nobody uses.
- --near: only the nearest face counts in every spot, and what lies behind it is hidden (without: all faces show through each other).
- --below 15: seen from 15 degrees below, as the game's level camera sees what stands high over it."""
import argparse, json, math
import cv2, numpy as np, shapely
from shapely.geometry import Polygon
SETS = {"coral": {"deep": ["#b04f58", .55], "mid": ["#e4715f", .68], "light": ["#f98f73", .80], "line": ["#ffc9a6", .95]},
        "cyan": {"deep": ["#1f7f92", .50], "mid": ["#3fb4c4", .62], "light": ["#76dbe4", .75], "line": ["#c8fbf6", .95]},
        "green": {"deep": ["#2f7d63", .50], "mid": ["#58b685", .60], "light": ["#8be0a4", .75], "line": ["#d2ffd5", .95]},
        "amber": {"deep": ["#b47c4e", .55], "mid": ["#dba263", .68], "light": ["#f6c67c", .82], "line": ["#fff0c2", .95]},
        "flat": {"deep": ["#2b2f3a", 1], "mid": ["#6d6f78", 1], "light": ["#cfc7b6", 1], "line": ["#15171c", 1]}}
ORDER = ["deep", "mid", "light", "line"]
LIGHT = np.array((-.45, .55, -.7)) / np.linalg.norm((-.45, .55, -.7))
rgb = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.float32)
at_of = lambda face: face["at"] if isinstance(face, dict) else face
tone_of = lambda face: face.get("tone") if isinstance(face, dict) else None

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

def normal(q):
    n = np.cross(q - q.mean(0), np.roll(q, -1, 0) - q.mean(0)).sum(0)
    return n / (np.linalg.norm(n) + 1e-12)

def turned(f, turn, below=0.0):
    P = np.array(f["points"], float); a = math.radians(turn); c, s = math.cos(a), math.sin(a)
    P = np.stack([P[:, 0] * c - P[:, 1] * s, P[:, 0] * s + P[:, 1] * c, P[:, 2]], 1)
    if below:
        b = math.radians(below); m = (P[:, 2].max() + P[:, 2].min()) / 2; z = P[:, 2] - m
        P = np.stack([P[:, 0], P[:, 1] * math.cos(b) + z * math.sin(b), z * math.cos(b) - P[:, 1] * math.sin(b) + m], 1)
    return P

def solid_shapes(f, turn, below=0.0):
    P0, P = turned(f, turn), turned(f, turn, below); todo = []
    for face in f["faces"]:
        i = at_of(face); q = P[i]; n0, n = normal(P0[i]), normal(q)
        if n[1] > 0: n0 = -n0
        v = -(n0 @ LIGHT); key = tone_of(face) or ("light" if v > .55 else "mid" if v > .1 else "deep")
        todo.append((-q[:, 1].mean(), key, q[:, (0, 2)], q))
    todo.sort(key=lambda e: e[0]); return todo, [P[l] for l in f.get("lines", [])]

def fan_bad(q, n):
    """how much of a face a fan of triangles from its first corner would fill wrongly (0: nothing)"""
    a = [np.cross(q[i] - q[0], q[i + 1] - q[0]) @ n for i in range(1, len(q) - 1)]; return -sum(v for v in a if v < 0) / (abs(sum(a)) + 1e-12)

def check_solid(f, say=True):
    P = np.array(f["points"], float); bent, used, planes, wrong = 0.0, set(), [], 0
    for face in f["faces"]:
        i = at_of(face); q = P[i]; used |= set(i); n = normal(q); bent = max(bent, np.abs((q - q.mean(0)) @ n).max()); planes.append((n, q)); wrong += fan_bad(q, n) > 1e-3
    for l in f.get("lines", []): used |= set(l)
    twice = []; lo = np.array([q.min(0) for _, q in planes]) - 1e-6; hi = np.array([q.max(0) for _, q in planes]) + 1e-6; N = np.array([n for n, _ in planes])
    for a in range(len(planes)):
        n, q = planes[a]; near = np.nonzero((np.abs(N[a + 1:] @ n) > .9995) & (lo[a + 1:] <= hi[a]).all(1) & (hi[a + 1:] >= lo[a]).all(1))[0] + a + 1
        if not len(near): continue
        u = q[1] - q[0]; u = u / np.linalg.norm(u); w = np.cross(n, u); A = Polygon(np.stack([(q - q[0]) @ u, (q - q[0]) @ w], 1))
        for b in near:
            m, r = planes[b]
            if np.abs((r - q[0]) @ n).max() > 1e-3: continue
            B = Polygon(np.stack([(r - q[0]) @ u, (r - q[0]) @ w], 1))
            if A.is_valid and B.is_valid and A.intersection(B).area > .02 * min(A.area, B.area): twice.append((a, int(b)))
    r = np.hypot(P[:, 0], P[:, 1]).max()
    if say:
        print(f"{len(P)} points, {len(f['faces'])} faces, {len(f.get('lines', []))} lines; from x {P[:,0].min():.3f} to {P[:,0].max():.3f}, y {P[:,1].min():.3f} to {P[:,1].max():.3f}, z {P[:,2].min():.3f} to {P[:,2].max():.3f}; "
              f"farthest from its axis {r:.3f}; most bent face {bent:.5f}; two faces in the same spot {len(twice)}{' ' + str(twice[:6]) if twice else ''}; faces a fan from the first corner does not fill {wrong}; points nobody uses {len(P) - len(used)}")
    return twice

def draw(f, colours="coral", on="#16283f", high=1200, turn=0.0, time=0.0, pose=0, near=False, below=0.0, box=None, check=True, thick=.003, SS=3):
    """The picture (RGB, float) and how the figure lies in it: (x0, z1, pixels for 1)."""
    col = colours if isinstance(colours, dict) else SETS.get(colours) or json.load(open(colours))
    flat = f.get("kind", "flat") == "flat"
    if flat:
        S = flat_shapes(f, pose, time); pts = np.concatenate([np.asarray(s[0]) for v in S.values() for s in v])
        if check:
            polys, bad = {}, 0
            for k, v in S.items():
                ps = [Polygon(s[0], s[1:]) for s in v]; bad += sum(not p.is_valid for p in ps); polys[k] = shapely.union_all([p if p.is_valid else p.buffer(0) for p in ps]) if ps else Polygon()
            ks = list(polys); over = sum(polys[x].intersection(polys[y]).area for i, x in enumerate(ks) for y in ks[i + 1:]); inside = [sum(p.area for p in (g.geoms if hasattr(g, "geoms") else [g])) for g in polys.values()]
            whole = shapely.union_all(list(polys.values())); slits = sum(Polygon(r).area for g in (whole.geoms if hasattr(whole, "geoms") else [whole]) for r in g.interiors if Polygon(r).area < 1e-4)
            n = sum(len(r) for v in S.values() for s in v for r in s)
            print(f"{sum(len(v) for v in S.values())} shapes, {n} points; from x {pts[:,0].min():.3f} to {pts[:,0].max():.3f}, z {pts[:,1].min():.3f} to {pts[:,1].max():.3f}; broken shapes {bad}; over each other {over:.6f}; slits {slits:.6f}; areas " + ", ".join(f"{k} {x:.4f}" for k, x in zip(ks, inside)))
    else:
        todo, lines = solid_shapes(f, turn, below); pts = np.concatenate([q for _, _, q, _ in todo])
        if check: check_solid(f)
    H = high; m = 0.04; x0, x1 = pts[:, 0].min() - m, pts[:, 0].max() + m; z0, z1 = min(0, pts[:, 1].min()) - m, pts[:, 1].max() + m
    if box: x0, x1, z0, z1 = box
    if on.startswith("#"):
        k = H / (z1 - z0); W = round((x1 - x0) * k); img = np.full((H, W, 3), rgb(on), np.float32)
    else:
        img = cv2.cvtColor(cv2.imread(on), cv2.COLOR_BGR2RGB).astype(np.float32); H, W = img.shape[:2]; k = float(H); z0, z1 = 0, 1; x0 = -W / H / 2
    big = lambda p: np.stack([(np.asarray(p)[:, 0] - x0) * k * SS, (z1 - np.asarray(p)[:, 1]) * k * SS], 1)
    def lay(paint, corners, key):
        # paint(M, off): draws into the part of the picture that these corners cover
        nonlocal img
        c = big(corners); a = np.maximum(np.floor(c.min(0) / SS).astype(int) - 3, 0); b = np.minimum(np.ceil(c.max(0) / SS).astype(int) + 3, (W, H))
        if (b <= a).any(): return
        M = np.zeros(((b[1] - a[1]) * SS, (b[0] - a[0]) * SS), np.uint8); paint(M, a * SS)
        v = cv2.resize(M, (b[0] - a[0], b[1] - a[1]), interpolation=cv2.INTER_AREA).astype(np.float32)[..., None] / 255
        if f.get("foot"):
            z = z1 - (np.arange(a[1], b[1]) + .5) / k; v = v * np.clip(z / f["foot"], 0, 1)[:, None, None] ** 0.8
        part = img[a[1]:b[1], a[0]:b[0]]; img[a[1]:b[1], a[0]:b[0]] = part + (rgb(col[key][0]) - part) * v * col[key][1]
    fix = lambda p, off: np.round((big(p) - off) * 16).astype(np.int32)
    fill = lambda rings: lambda M, off: cv2.fillPoly(M, [fix(r, off) for r in rings], 255, cv2.LINE_8, 4)
    stroke = lambda l: lambda M, off: cv2.polylines(M, [fix(l, off)], False, 255, max(1, round(thick * k * SS)), cv2.LINE_8, 4)
    if flat:
        for key in ORDER:
            for s in S.get(key, []): lay(fill(s), s[0], key)
    elif not near:
        for _, key, q, _ in todo: lay(fill([q]), q, key)
        for l in lines: lay(stroke(l[:, (0, 2)]), l[:, (0, 2)], "line")
    else:
        deep = np.full((H * SS, W * SS), 1e9, np.float32); which = np.full((H * SS, W * SS), -1, np.int16); ks = [key for _, key, _, _ in todo]
        for j, (_, _, q, Q) in enumerate(todo):
            n = normal(Q)
            if abs(n[1]) < 1e-4: continue
            c = big(q); a = np.maximum(np.floor(c.min(0)).astype(int), 0); b = np.minimum(np.ceil(c.max(0)).astype(int) + 1, (W * SS, H * SS))
            if (b <= a).any(): continue
            M = np.zeros((b[1] - a[1], b[0] - a[0]), np.uint8); fill([q])(M, a)
            X, Z = np.meshgrid((np.arange(a[0], b[0]) + .5) / k / SS + x0, z1 - (np.arange(a[1], b[1]) + .5) / k / SS)
            y = Q[0, 1] - ((X - Q[0, 0]) * n[0] + (Z - Q[0, 2]) * n[2]) / n[1]
            D, w = deep[a[1]:b[1], a[0]:b[0]], which[a[1]:b[1], a[0]:b[0]]; new = (M > 0) & (y < D - 1e-6); D[new] = y[new]; w[new] = j
        for key in ORDER:
            M = np.where(np.isin(which, [j for j, t in enumerate(ks) if t == key]), 255, 0).astype(np.uint8)
            v = cv2.resize(M, (W, H), interpolation=cv2.INTER_AREA).astype(np.float32)[..., None] / 255; img = img + (rgb(col[key][0]) - img) * v * col[key][1]
        M = np.zeros((H * SS, W * SS), np.uint8)
        for l in lines:
            for p, q in zip(l[:-1], l[1:]):
                n = max(2, int(np.hypot(*(q - p)[[0, 2]]) * k)); t = np.linspace(0, 1, n + 1); s = p + (q - p) * t[:, None]; c = big(s[:, (0, 2)]).astype(int)
                ok = (c[:, 0] >= 0) & (c[:, 0] < W * SS) & (c[:, 1] >= 0) & (c[:, 1] < H * SS); seen = np.zeros(n + 1, bool); seen[ok] = s[ok, 1] < deep[c[ok, 1], c[ok, 0]] + .012
                for e in range(n):
                    if seen[e] and seen[e + 1]: cv2.polylines(M, [fix(s[[e, e + 1]][:, (0, 2)], 0)], False, 255, max(1, round(thick * k * SS)), cv2.LINE_8, 4)
        v = cv2.resize(M, (W, H), interpolation=cv2.INTER_AREA).astype(np.float32)[..., None] / 255; img = img + (rgb(col["line"][0]) - img) * v * col["line"][1]
    return np.clip(img, 0, 255), (x0, z1, k)

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("file"); ap.add_argument("out")
    ap.add_argument("--colours", default="coral"); ap.add_argument("--on", default="#16283f"); ap.add_argument("--high", type=int, default=1200)
    ap.add_argument("--turn", type=float, default=0); ap.add_argument("--time", type=float, default=0); ap.add_argument("--pose", type=int, default=0)
    ap.add_argument("--near", action="store_true"); ap.add_argument("--below", type=float, default=0)
    a = ap.parse_args(); f = json.load(open(a.file))
    img, _ = draw(f, a.colours, a.on, a.high, a.turn, a.time, a.pose, a.near, a.below)
    cv2.imwrite(a.out, cv2.cvtColor(img.astype(np.uint8), cv2.COLOR_RGB2BGR)); print(a.out, img.shape[1], "x", img.shape[0])
if __name__ == "__main__":
    main()
