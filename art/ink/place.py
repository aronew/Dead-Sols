"""Turns the shapes of a place into what the game draws: flat colour, hard sun shadows, thin ink.

  python3 art/ink/place.py station          reads build/raw/station/place.npz, writes place.bin and, for wet floors, mirror.png in game/art/station
  python3 art/ink/place.py yard --flip      the same place the other way round, in game/art/yard_flip, with shadows of its own

Shadows are cut as exact shapes, not pixels: every sunlit surface is seen from the sun, whatever stands in the way is
subtracted from it, and both halves become polygons. They stay razor sharp at any size of screen.
"""
import argparse
import json
import os
import sys
import zlib
from concurrent.futures import ProcessPoolExecutor

import random

import cv2
import mapbox_earcut
import numpy as np
import shapely
from shapely import STRtree
from shapely.geometry import Polygon, box

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, f"{ROOT}/art")
from hours import bake  # noqa: E402
import figures  # noqa: E402
SUN = np.array((-0.80, 0.95, -0.92))                # the way the light travels: left, into the picture, down
SUN /= np.linalg.norm(SUN)
LAMP = np.array((0.15, 0.55, -1.0))                 # indoors: from the ceiling
LAMP /= np.linalg.norm(LAMP)
EPS = 0.03                                          # things closer to a surface than this are painted on it
REACH = 16.0                                        # longest shadow, in cells
TINY = 0.0004
CREASE = np.cos(np.radians(28))

U = np.cross(SUN, (0, 0, 1.0)); U /= np.linalg.norm(U)
W = np.cross(U, SUN)
VIEW2 = np.stack([U, W], 1)                          # 3D to the plane the sun looks at


def basis(n):
    a = np.cross(n, (0, 0, 1.0) if abs(n[2]) < 0.9 else (1.0, 0, 0)); a /= np.linalg.norm(a)
    return np.stack([a, np.cross(n, a)], 1)


def polys(g):
    if g.is_empty:
        return []
    return [p for p in (g.geoms if hasattr(g, "geoms") else [g]) if p.geom_type == "Polygon" and p.area > TINY]


def triangles(p):
    rings = [np.asarray(r.coords)[:-1] for r in [p.exterior, *p.interiors]]
    pts = np.concatenate(rings)
    ends = np.cumsum([len(r) for r in rings]).astype(np.uint32)
    return pts, mapbox_earcut.triangulate_float64(pts, ends).reshape(-1, 3)


def cut(poly, n, d):
    """The part of a 3D polygon on the sunny side of a plane."""
    s = poly @ n - d
    if (s > EPS).all():
        return poly
    if (s <= EPS).all():
        return None
    out = []
    for i in range(len(poly)):
        a, b, sa, sb = poly[i], poly[(i + 1) % len(poly)], s[i] - EPS, s[(i + 1) % len(poly)] - EPS
        if sa > 0:
            out.append(a)
        if (sa > 0) != (sb > 0):
            out.append(a + (b - a) * (sa / (sa - sb)))
    return np.array(out) if len(out) > 2 else None


D = {}


def nearer(o, B):
    """The half of a surface's own plane that lies in front of the hero, or None when all of it is on one side."""
    g = B[1]
    k = float(np.hypot(*g))
    if k < 1e-6:
        return box(-1e4, -1e4, 1e4, 1e4) if o[1] < -1e-6 else None
    g = g / k
    p, t = -o[1] / k * g, np.array((-g[1], g[0])) * 1e4
    return Polygon([p + t, p - t, p - t - g * 1e4, p + t - g * 1e4])


def surface(k):
    """One surface: returns [(tone, 3D points, triangles, whether it lies before the hero, whether it goes away with a cover)], tone 0 lit, 1 shade, 2 underside."""
    r = D["surfaces"][k]
    n, d, B, ob = r["n"], r["d"], r["B"], r["ob"]
    o = n * d
    back = lambda p, lift: (o + np.c_[p, ] @ B.T) + n * lift
    area = r["poly"]
    dark = 2 if n[2] < -0.6 else 1
    # and so are slopes, rims and the low upright sides of steps, and the ends of a wall that floors run up to
    walk = ob["floor"] == 2 or (ob.get("tuck") and abs(n[0]) > 0.9) or (ob["floor"] == 1 and (n[2] > 0.5 or (abs(n[0]) > 0.9 and np.ptp((o + shapely.get_coordinates(r["poly"]) @ B.T)[:, 2]) < 0.6)))
    front = nearer(o, B) if walk else None
    out = []

    def add(tone, g, lift, goes=False):
        # The strip of floor in front of the hero is cut off on its own: feet have to be drawn over it. Of a platform you can
        # jump up through, that is true for every part.
        for near, h in ((1, g.intersection(front)), (0, g.difference(front))) if front is not None else ((0, g),):
            for p in polys(h):
                pts, tri = triangles(p)
                if len(tri):
                    out.append((tone, back(pts, lift).astype(np.float32), tri.astype(np.int32), near, goes))
    if not ob["sun"]:
        add(0 if -(n @ LAMP) > 0.30 or n[1] < -0.9 else dark, area, 0.0)
        return out
    face = -(n @ SUN)
    if face < (0.12 if r["smooth"] else 0.03):
        add(dark, area, 0.0)
        return out
    # what stands between this surface and the sun, seen from the sun
    to2 = lambda p: (o + p @ B.T) @ VIEW2
    seen = shapely.transform(area, to2)
    if not seen.is_valid:
        seen = seen.buffer(0)
    hits, veil = [], []                                  # veil: the shadows of a cover (cover=1), which go away with it. On the cover itself they are like all others
    if D["tree"] is not None:
        lo = (o + np.asarray(area.exterior.coords if area.geom_type == "Polygon" else area.envelope.exterior.coords) @ B.T) @ SUN
        for q in D["tree"].query(seen):
            if D["near"][q] > lo.max() or D["far"][q] < lo.min() - REACH:
                continue
            c = cut(D["casters"][q], n, d)
            if c is not None:
                g = Polygon(c @ VIEW2)
                if g.area > 1e-5:
                    (veil if D["goes"][q] and not ob.get("cover") else hits).append(g if g.is_valid else g.buffer(0))

    def veiled(lit):
        """What of this light, as the sun sees it, lies in the shadow of a cover: patches of shade over it, a heap of their own."""
        if veil:
            M, c0 = np.linalg.inv((B.T @ VIEW2)), o @ VIEW2
            dim = [p for p in polys(lit.intersection(shapely.union_all(np.array(veil), grid_size=1e-4), grid_size=1e-4)) if p.area > 0.004]
            for p in dim:
                add(1, shapely.transform(p, lambda q: (q - c0) @ M), 0.005, True)
        return out
    if not hits:
        add(0, area, 0.0)
        return veiled(seen)
    shadow = shapely.union_all(np.array(hits), grid_size=1e-4)
    lit = seen.difference(shadow, grid_size=1e-4)
    if lit.is_empty or lit.area < 0.002 * seen.area:
        add(1, area, 0.0)
        return out
    # tidy: no crumbs of light smaller than a pencil dot
    lit = shapely.union_all([p for p in polys(lit) if p.area > 0.004]) if seen.area > 0.05 else lit
    # back from the sun's view onto the surface
    M = np.linalg.inv((B.T @ VIEW2))
    c0 = o @ VIEW2
    litp = shapely.transform(lit, lambda p: (p - c0) @ M)
    if lit.area > 0.998 * seen.area:
        add(0, area, 0.0)
        return veiled(lit)
    add(1, area, 0.0)
    add(0, litp, 0.004)
    return veiled(lit)


def flat(r):
    """A level surface as a polygon in x and y, with its height."""
    o, B = r["n"] * r["d"], r["B"]
    return shapely.transform(r["poly"], lambda p: (o + p @ B.T)[:, :2]), r["d"] * r["n"][2]


def sheltered(height, roofs, r):
    """What the roofs above this height keep dry, with a wavering edge."""
    out = []
    for x0, x1, top, y0, y1, leaks in roofs:
        if leaks or not height + 0.5 < top < height + 16:
            continue
        wave = lambda: r.uniform(-0.13, 0.13)
        x0, x1 = max(x0, -20), min(x1, 120)
        n = max(2, int((x1 - x0) / 0.35))
        front = [(x0 + (x1 - x0) * i / n, y0 + 0.2 + wave()) for i in range(n + 1)]
        right = [(x1 - 0.1 + wave(), y0 + 0.2 + (y1 - y0) * i / 12) for i in range(1, 12)]
        left = [(x0 + 0.1 + wave(), y1 - (y1 - y0 - 0.2) * i / 12) for i in range(1, 12)]
        out.append(Polygon(front + right + [(x1, y1), (x0, y1)] + left).buffer(0))
    return shapely.union_all(np.array(out)) if out else Polygon()


def above(t, height):
    """The parts of these triangles that lie above a height, and the lines in which they cross it."""
    s = t[:, :, 2] - height
    s[np.abs(s) < 1e-5] = 0
    whole = (s >= 0).all(1)
    P, cuts = [t[whole]], [q[d == 0] for q, d in zip(t[whole], s[whole]) if (d == 0).sum() == 2]
    for q, d in zip(t[~whole], s[~whole]):
        if (d <= 0).all():
            continue
        p, c = [], []
        for a, b in ((0, 1), (1, 2), (2, 0)):
            if d[a] >= 0:
                p.append(q[a])
            if d[a] == 0:
                c.append(q[a])
            if d[a] * d[b] < 0:
                p.append(q[a] + (q[b] - q[a]) * (d[a] / (d[a] - d[b]))); c.append(p[-1])
        P.append(np.array([[p[0], p[i], p[i + 1]] for i in range(1, len(p) - 1)]))
        if len(c) == 2:
            cuts.append(c)
    return np.concatenate(P), cuts


def joined(cuts, n):
    """The same lines, all of them on one plane with this normal, with those that touch made into one."""
    along = np.cross(n, (0, 0, 1.0))
    along /= max(np.linalg.norm(along), 1e-9)
    out = []
    for a, b in sorted((sorted(c, key=lambda p: p @ along) for c in cuts), key=lambda c: c[0] @ along):
        if out and a @ along < out[-1][1] @ along + 1e-3:
            if b @ along > out[-1][1] @ along:
                out[-1][1] = b
        else:
            out.append([a, b])
    return out


def running_water(floors, slopes, corners, roofs, edges, wide, r, spouts=(), still=()):
    """Where water runs off an edge, and where the rain hits the ground. Every one is a small upright sheet the game draws on
    (runs.gdshader): what it is (0 drops that fall one by one, 1 a thin string, 2 the rain on the floor, 3 where such a drop lands,
    4 where a string lands), a point, how far it falls, when, and which. Down a slope the water stays on it. A place that has spouts
    has its strings there, and from the edges of its floors only drops fall. still: from x, to x, from height, to height, where nothing drips,
    because a room lies open to the viewer below this edge."""
    out = []
    high = lambda n, d, x, y: (d - x * n[0] - y * n[1]) / n[2]

    def ground(x, y, z):
        here = shapely.Point(x, y)
        there = [h for g, h, _, _ in floors if g.contains(here)] + [high(n, d, x, y) for g, n, d, _, _ in slopes if g.contains(here)]
        return max((h for h in there if h < z - 0.4), default=None)

    def away(o, x, h, way):
        """Does the floor of part o go on downwards beyond x?"""
        for g, n, d, p, _ in slopes:
            x0, y0, x1, _ = g.bounds
            if p == o and abs((x0 if way > 0 else x1) - x) < 0.05 and n[0] * way > 0.05 and abs(high(n, d, x, y0) - h) < 0.05:
                return True
        return False

    def fall(kind, x, y, z, over=None):
        g = ground(x, y + 0.16, z)
        long = z - g if g is not None else 7.0
        when, which = r.random(), r.random()
        if any(a < x < b and c < z < d for a, b, c, d in still):
            return
        out.append((kind, x, y, z, long, when, which))
        if g is not None:
            out.append((3 if kind == 0 else 4, x, y, g, long, when, which))

    def edge(a, b, top, low, near, strings):
        """Along the line from a to b in x and y."""
        a, b = np.array(a, float), np.array(b, float)
        long = np.hypot(*(b - a))
        t = r.uniform(0.05, near)
        while t < long - 0.05:
            x, y = a + (b - a) * t / long
            if r.random() < strings:
                fall(1, x, y, top)
            else:
                fall(0, x, y, low)
            t += r.uniform(0.45, 1.55) * near
    for g, h, o, wet in floors:
        if not wet:
            continue
        open_ = g.difference(sheltered(h, [[*q[:5], 0] for q in roofs], r))
        for p in polys(open_):
            ring = np.array(shapely.geometry.polygon.orient(p).exterior.coords)
            for a, b in zip(ring, ring[1:]):
                if b[0] - a[0] > 0.4 and abs(b[1] - a[1]) < 0.02 and a[1] < 0.0 and not (away(o, a[0], h, -1) and away(o, b[0], h, 1)):     # an edge that faces the viewer
                    c = corners[o]
                    c = c[(c[:, 0] > a[0] - 0.3) & (c[:, 0] < b[0] + 0.3) & (c[:, 2] > h - 1.3) & (c[:, 2] < h + 0.02)]
                    if len(c):
                        y = c[:, 1].min()
                        edge((a[0], y - 0.03), (b[0], y - 0.03), h - 0.02, c[c[:, 1] < y + 0.06, 2].min(), 1.15 if ground(a[0] + 0.2, y + 0.16, h) is not None else 2.3, 0.0 if spouts else 0.13)
            # the rain on the floor: a third of it along the front edge, where it shows best
            x0, y0, x1, y1 = p.bounds
            y1 = min(y1, 3.2)
            for _ in range(round((x1 - x0) * max(y1 - y0, 0) * 0.62)):
                x, y = r.uniform(x0, x1), y0 + 0.02 if r.random() < 0.34 else r.uniform(y0, y1)
                if -4 < x < wide + 4 and p.contains(shapely.Point(x, max(y, y0 + 0.03))):
                    out.append((2, x, y, h, 0.0, r.random(), r.random()))
    for g, n, d, o, wet in slopes:
        open_ = g.difference(sheltered(high(n, d, *g.centroid.coords[0]), [[*q[:5], 0] for q in roofs], r)) if wet else None
        for p in polys(open_) if wet else []:
            x0, y0, x1, y1 = p.bounds
            y1 = min(y1, 3.2)
            for _ in range(round((x1 - x0) * max(y1 - y0, 0) * 0.5)):
                x, y = r.uniform(x0, x1), y0 + 0.02 if r.random() < 0.34 else r.uniform(y0, y1)
                if -4 < x < wide + 4 and p.contains(shapely.Point(x, max(y, y0 + 0.03))):
                    out.append((2, x, y, high(n, d, x, y), 0.0, r.random(), r.random()))
    for a, b in edges:
        edge(a[:2], b[:2], a[2], a[2], 0.72, 0.26)
    for x, y, z in spouts:
        for k in (-0.035, 0.03):                         # two strings side by side
            fall(1, x + k, y + k, z)
    for x0, x1, top, y0, y1, leaks in roofs:
        for _ in range(leaks):
            fall(0, r.uniform(max(x0, -4), min(x1, wide + 4)), r.uniform(-1.1, 2.6), top - 0.8)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("name")
    ap.add_argument("--flip", action="store_true")
    ap.add_argument("--workers", type=int, default=min(8, os.cpu_count() or 4))
    a = ap.parse_args()
    os.chdir(ROOT)
    z = np.load(f"build/raw/{a.name}/place.npz")
    info = json.loads(str(z["info"]))
    V, L, S, mat, smooth, owner = z["V"].astype(np.float64), z["L"], z["start"], z["mat"], z["smooth"], z["owner"]
    obs, names = info["objects"], info["materials"]
    says = info["says"]
    into = a.name + ("_flip" if a.flip else "")
    if a.flip:
        if "wide" not in says:
            return
        os.makedirs(f"game/art/{into}", exist_ok=True)
        V = turn_round(V, owner, L, S, obs, says)
    pal = json.load(open(f"game/art/{says['palette']}/palette.json"))
    rows = list(pal["colours"]) + list(info["extra"])
    r_ = random.Random(into)
    air = [q[:4] for q in says.pop("air", []) if len(q) < 5 or q[4] != (1 if a.flip else 2)]
    info["figures"] = [f for f in info.get("figures", []) if f.get("when", 0) != (1 if a.flip else 2)]
    # mist, glows, clouds: soft, and drawn by a shader of their own (mist.gdshader)
    order = figures.Order(info.get("figures", []), [*says.get("veils", ()), *(q[1][2] for q in air if q[0] != "shine")])       # light in the air is drawn between the lines behind it and those before it
    # boards, stone and steel are wet where somebody walks on them, but not on tables or window sills, and not under a roof
    soaks = set(pal.get("soaks", [])) if "mirror" in says else set()
    painted = set(pal.get("painted_on", []))           # stains, stripes: patches without an outline
    unlit = set(pal.get("lights", []))

    loops = [V[L[S[i]:S[i + 1]]] for i in range(len(mat))]
    if a.flip:                                         # seen in a mirror, a shape runs the other way round
        loops = [p if obs[o]["reads"] else p[::-1] for p, o in zip(loops, owner)]
    here = [ob["when"] != (1 if a.flip else 2) for ob in obs]
    N = np.zeros((len(loops), 3))
    for i, p in enumerate(loops):
        q = np.roll(p, -1, 0)
        N[i] = np.cross(p, q).sum(0)
    size = np.linalg.norm(N, axis=1)
    good = size > 1e-9
    N[good] /= size[good, None]

    # faces that lie in one plane, belong to one part and have one colour are one surface
    groups = {}
    for i in np.nonzero(good)[0]:
        n = N[i]
        d = float(loops[i][0] @ n)
        key = (owner[i], mat[i], i) if smooth[i] else (owner[i], mat[i], *np.round(n, 3), round(d, 3))
        groups.setdefault(key, []).append(i)
    surfaces = []
    for ids in groups.values():
        i = ids[0]
        n, B = N[i], basis(N[i])
        d = float(np.mean([p @ n for p in np.concatenate([loops[j] for j in ids])]))
        ps = [Polygon(loops[j] @ B) for j in ids]
        try:
            g = ps[0] if len(ps) == 1 else shapely.union_all(np.array(ps), grid_size=1e-5)
        except shapely.errors.GEOSException:               # a face whose outline crosses itself
            print(f"crossed outline in '{obs[owner[i]].get('name', owner[i])}', {names[mat[i]]}", flush=True)
            g = shapely.union_all(np.array([p if p.is_valid else p.buffer(0) for p in ps]))
        if not g.is_valid:
            g = g.buffer(0)
        if g.is_empty:
            continue
        if not obs[owner[i]]["draw"] or not here[owner[i]]:
            continue
        light = names[mat[i]] in unlit
        one = dict(n=n, d=d, B=B, poly=g, ob=dict(obs[owner[i]], sun=0 if light else obs[owner[i]]["sun"]), smooth=bool(smooth[i]), owner=int(owner[i]),
                   mat=rows.index(names[mat[i]]), light=light, soaked=False)
        if n[2] > 0.85 and obs[owner[i]]["floor"] and names[mat[i]] in soaks and not obs[owner[i]]["turn"]:
            level = lambda p: np.c_[p, (d - p @ n[:2]) / n[2]] @ B                    # from x and y onto the surface, level or slanted
            dry = shapely.transform(sheltered(float((n * d)[2] + shapely.get_coordinates(g).mean(0) @ B.T[:, 2]) if n[2] < 0.99 else d, says["roofs"], r_), level)
            for part, soaked in ((g.difference(dry), True), (g.intersection(dry), False)):
                if part.area > 0.01:
                    surfaces.append(dict(one, poly=part, soaked=soaked))
            continue
        surfaces.append(one)
    cast = [i for i in np.nonzero(good)[0] if here[owner[i]] and obs[owner[i]]["cast"] and obs[owner[i]]["sun"] and obs[owner[i]].get("only") != "water" and N[i] @ SUN < -0.01 and names[mat[i]] not in painted]
    casters = [loops[i] for i in cast]
    shapes = np.array([Polygon(p @ VIEW2) for p in casters], dtype=object) if casters else []
    D.update(surfaces=surfaces, casters=casters, goes=[bool(obs[owner[i]].get("cover")) for i in cast], tree=STRtree(shapes) if casters else None,
             near=np.array([(p @ SUN).min() for p in casters]), far=np.array([(p @ SUN).max() for p in casters]))
    print(f"{len(surfaces)} surfaces, {len(casters)} faces in the sun", flush=True)
    if a.workers > 1:
        import multiprocessing as mp
        with ProcessPoolExecutor(a.workers, mp_context=mp.get_context("fork")) as ex:
            res = list(ex.map(surface, range(len(surfaces)), chunksize=32))
    else:
        res = [surface(k) for k in range(len(surfaces))]

    # ---- fills. A colour is a row of the palette; every row has four entries: lit, shade, underside, line.
    game = lambda p: np.stack([p[:, 0], p[:, 2], -p[:, 1]], 1).astype(np.float32)          # x, up, towards the viewer
    wet = {rows.index(k) for k in pal.get("wet", [])}
    sky = {rows.index(k) for k, c in pal["colours"].items() if len(c[0]) == 9}           # see-through at some hours: clouds, the moon
    fills = {"solid": ([], []), "wet": ([], []), "sky": ([], []), "air_solid": ([], [])}
    turns = [o for o, ob in enumerate(obs) if ob["turn"] and here[o]]                    # what goes round like a wheel is kept apart
    hub = {o: np.array((obs[o]["turn"][0], obs[o]["turn"][1], obs[o]["turn"][2])) for o in turns}
    wheel = {o: f"wheel{i}" for i, o in enumerate(turns)}
    fills.update({k: ([], []) for k in wheel.values()})
    lit = {o: wheel[o] + "_sky" for o in turns if obs[o]["turn"][6:] and obs[o]["turn"][6] < 0}      # the light in the cabin of a lift goes along with it
    fills.update({k: ([], []) for k in lit.values()})
    fills.update({"cover_solid": ([], []), "cover_wet": ([], []), "cover_sky": ([], [])} if any(ob.get("cover") for ob in obs) else {})      # what hides a secret place goes away as one (Place.uncover)
    under = ([], [])                                     # and what open water shows of it
    pool, deep, shore = says.get("pool"), ([], []), []   # open water, what it shows (all but the small things and the floors), and where it ends
    still = bool(pool) and says.get("calm", 1) < 1        # calm water shows everything that is there, lines too: then only what is not in both needs a heap of its own
    for r, parts in zip(surfaces, res):
        wide = 0.0
        if pool and r["owner"] not in hub:
            g = r["poly"]
            c = r["n"] * r["d"] + np.array(g.centroid.coords[0]) @ r["B"].T
            wide = 2 * g.area / max(g.length, 1e-6) * 16 / (16 + max(c[1], 0)) * (r["n"][2] < 0.99)
            if r["light"] or r["smooth"]:                # a lantern, a boat: round things are made of many small pieces
                wide *= 4
        for tone, pts, tri, near, goes in parts:
            goes = goes or bool(r["ob"].get("cover"))
            t = 0 if r["light"] else tone
            o = r["owner"]
            only = r["ob"].get("only", "")
            if o in hub:
                pts = pts - hub[o]
            elif pool:
                cut, cuts = above(pts[tri], pool[2])
                pts, tri = cut.reshape(-1, 3), np.arange(3 * len(cut)).reshape(-1, 3)
                shore += [(*q, r["ob"]["fog"], goes) for q in joined(cuts, r["n"]) if r["n"][2] < 0.9 and only != "water" and (not still or r["ob"]["line"] > 0)]
                if only != "air" and (only or not still and wide > 0.05) and len(cut) and not (only and r["mat"] in sky):
                    into_ = under if goes else deep
                    into_[0].append(pts[tri[:, ::-1].ravel()]); into_[1].append(np.tile(np.float32((r["mat"] * 4 + t, r["ob"]["fog"])), (tri.size, 1)))
            if only == "water" and o not in hub and r["mat"] not in sky:
                continue
            whose = "" if o in hub else "pool_" if only == "water" else "air_" if only and still else ""      # seen in the water, or above it, and not in both
            patch = whose + "sky"
            if order.at and r["mat"] in sky and len(pts):
                patch = order.name(patch, pts[:, 1].mean(), 2)
            fills.setdefault(patch, ([], []))
            if goes:
                if r["mat"] in sky and not r["ob"].get("cover"):        # a shadow on light one can see through
                    continue
                wets = r["soaked"] or r["mat"] in wet and r["n"][2] > (0.85 if r["ob"]["floor"] else 0.99)
                P, A = fills["cover_sky" if r["mat"] in sky else "cover_wet" if wets else "cover_solid"]
                P.append(pts[tri[:, ::-1].ravel()])          # 8: only a shadow, without an edge of ink when it goes
                A.append(np.tile(np.float32((r["mat"] * 4 + t, r["ob"]["fog"] + 2 * near + (4 if wets and r["soaked"] else 0 if r["ob"].get("cover") else 8))), (tri.size, 1)))
                continue
            P, A = fills[lit[o] if o in lit and r["mat"] in sky else wheel[o] if o in hub else patch if r["mat"] in sky else "wet" if r["soaked"] or r["mat"] in wet and r["n"][2] > (0.85 if r["ob"]["floor"] else 0.99) else "air_solid" if whose else "solid"]
            P.append(pts[tri[:, ::-1].ravel()])              # the game wants them clockwise
            A.append(np.tile(np.float32((r["mat"] * 4 + t, r["ob"]["fog"] + 2 * near + 4 * bool(r["soaked"] or r["ob"].get("clean") and P is fills.get("solid", (None,))[0]))), (tri.size, 1)))
    # ---- lines. Those in front of the hero are kept apart, they are drawn after the characters.
    E, EF, EW, EO = z["E"], z["EF"], z["EW"], z["EO"]
    first = {o: rows.index(names[mat[np.nonzero(owner == o)[0][0]]]) for o in np.unique(owner)}
    lines = {"back": [], "front": [], **{k + "_ink": [] for k in wheel.values()}}
    for (va, vb), (f, g), w, o in zip(E, EF, EW, EO):
        ob = obs[o]
        p, q = V[va], V[vb]
        if np.linalg.norm(p - q) < 1e-5 or ob["line"] <= 0 or not ob["draw"] or not here[o]:
            continue
        if f < 0:                                        # an edge without a face
            kind, n1, n2, weight = 2, (0, 0, 0), (0, 0, 0), w
            row = first.get(o, rows.index("ink") if "ink" in rows else 0)
        else:
            if names[mat[f]] in painted and (g < 0 or names[mat[g]] in painted):
                continue
            row = rows.index(names[mat[f]])
            n1 = N[f]
            n2 = N[g] if g >= 0 else -N[f]
            weight = w or 1.0
            kind = 0
            if g < 0:
                n2 = n1
                if names[mat[f]].endswith("_flake"):
                    weight *= 0.45
            elif N[f] @ N[g] > CREASE:
                if not (smooth[f] and smooth[g]):
                    continue
                kind = 1
        if o in hub:
            lines[wheel[o] + "_ink"].append((*(p - hub[o]), *(q - hub[o]), *n1, *n2, kind, weight * ob["line"], row * 4 + 3, ob["fog"]))
            continue
        if pool:                                         # what is under water does not show
            if max(p[2], q[2]) <= pool[2] + 1e-5:
                continue
            if min(p[2], q[2]) < pool[2]:
                c = p + (q - p) * ((pool[2] - p[2]) / (q[2] - p[2]))
                p, q = (p, c) if p[2] > q[2] else (c, q)
        if ob["floor"] != 1 and p[1] * q[1] < -1e-6:     # crosses the plane the hero runs in
            c = p + (q - p) * (p[1] / (p[1] - q[1]))
            bits = [(p, c), (c, q)]
        else:
            bits = [(p, q)]
        for a0, b0 in bits:
            side = "front" if not ob["floor"] and a0[1] + b0[1] < -1e-6 else "back"
            near = 2 if ob["floor"] == 2 and a0[1] + b0[1] < -1e-6 else 0
            only = ob.get("only", "")
            side = "pool_back" if only == "water" else "air_" + side if only and still else side
            if ob.get("cover"):
                side = "cover_" + side
            elif order.at and side.endswith("back"):
                side = order.name(side, (a0[1] + b0[1]) / 2, 1)
            lines.setdefault(side, []).append((*a0, *b0, *n1, *n2, kind, weight * ob["line"], row * 4 + 3, ob["fog"] + near))
    for p, q, fog, goes in shore:                        # a thin pale line runs round everything that stands in open water
        if np.linalg.norm(p - q) > 0.02:
            lines.setdefault("cover_back", []) if goes else None
            lines["cover_back" if goes else "back"].append((*p, *q, 0, 0, 0, 0, 0, 0, 2, 0.9, rows.index("mist_a") * 4, fog + 2 * (p[1] + q[1] < -1e-6)))
    for o, k in wheel.items() if order.at else ():       # what turns or travels far behind a light is drawn before it, lines and all
        order.note(k + "_ink", np.mean([p[:, 1].mean() for p, q in zip(loops, owner) if q == o] or [0.0]), 1)
    # materials that are not in the palette: this place gets a picture of its colours of its own
    if info["extra"]:
        bake(pal, f"game/art/{into}/palette.bin", info["extra"])
    head, body = dict(rows=rows, own=info["extra"], parts=[], turns=[obs[o]["turn"] for o in turns], **says), []
    if any(obs[o].get("only") for o in turns):
        head["turns_only"] = [obs[o].get("only", "") for o in turns]

    def put(name, arr):
        b = arr.astype("<i4" if name.endswith("_idx") else "<f4").tobytes()
        head["parts"].append([name, sum(map(len, body)), len(b)])
        body.append(b)
    nt = nl = 0
    glow, dry, lights = None, [], []
    if info.get("figures"):
        drawn, more, glow, dry, lights = figures.build(info["figures"], says, rows, order, a.flip, sky)
        head.update(more, order=order.given)
        if glow is not None:
            cv2.imwrite(f"game/art/{into}/glow.png", glow)
    if order.at and not info.get("figures"):
        head["order"] = order.given
    if pool:
        fills["pool"] = deep
        if under[0]:
            fills["cover_pool"] = under
    for kind, (P, A) in fills.items():
        if P:
            put(f"{kind}_pos", game(np.concatenate(P))); put(f"{kind}_uv", np.concatenate(A))
            nt += sum(map(len, P)) // 3
    for layer in lines:
        if lines[layer]:
            e = np.array(lines[layer], np.float64)
            p, q, n1, n2 = (game(e[:, k:k + 3]) for k in (0, 3, 6, 9))
            kind, weight, row, fog = (e[:, k].astype(np.float32) for k in (12, 13, 14, 15))
            m = len(e); nl += m
            own = np.stack([p, p, q, q], 1).reshape(-1, 3)
            other = np.stack([q, q, p, p], 1).reshape(-1, 3)
            side = np.tile(np.float32((1, -1, -2, 2)), m)    # 2: the far end, where left and right swap
            put(f"{layer}_pos", own); put(f"{layer}_uv", np.repeat(np.stack([row, fog], 1), 4, 0))
            put(f"{layer}_c0", np.c_[other, side])
            put(f"{layer}_c1", np.c_[np.repeat(n1, 4, 0), np.repeat(weight, 4)])
            put(f"{layer}_c2", np.c_[np.repeat(n2, 4, 0), np.repeat(kind, 4)])
    for name, arrs in soft_air(air, rows, order, says.get("wide", 0) if a.flip else None, pool, still).items():
        for k, arr in arrs.items():
            put(f"{name}_{k}", arr)
        nt += len(arrs["pos"]) // 2
    if info.get("figures"):
        for name, arr in drawn:
            put(name, arr)
        print(f"{len(info['figures'])} figures, {sum(len(x) for n, x in drawn if n.endswith('_idx')) // 3} triangles")
    # ---- running water, in front of the hero and behind
    if "mirror" in says and says.get("drops", 1) + sum(q[5] for q in says["roofs"]):
        floors = [(*flat(r), r["owner"], r["soaked"] or r["mat"] in wet) for r in surfaces if r["ob"]["floor"] and r["n"][2] > 0.99 and not r["ob"]["turn"] and not r["ob"].get("cover")]
        slopes = [(flat(r)[0], r["n"], r["d"], r["owner"], r["soaked"] or r["mat"] in wet) for r in surfaces if r["ob"]["floor"] and 0.85 < r["n"][2] <= 0.99 and not r["ob"]["turn"]]
        corners = {o: np.concatenate([loops[i] for i in np.nonzero(owner == o)[0]]) for o in {f[2] for f in floors}}
        if pool:                                         # the rain falls into it as well
            floors.append((box(pool[0], -4.0, pool[1], 9.0), pool[2], -1, True)); corners[-1] = np.zeros((0, 3))
        runs = running_water(floors, slopes, corners, says["roofs"], says["edges"], says.get("wide", 72), r_, says.get("spouts", ()), says.get("still", ()))
        for layer, some in (("runs_back", [q for q in runs if q[2] >= 0]), ("runs_front", [q for q in runs if q[2] < 0])):
            if some:
                q = np.float32(some)
                m = len(q)
                put(f"{layer}_pos", np.repeat(np.stack([q[:, 1], q[:, 3], -q[:, 2]], 1), 4, 0))
                put(f"{layer}_uv", np.tile(np.float32(((-1, 0), (1, 0), (-1, 1), (1, 1))), (m, 1)))
                put(f"{layer}_c0", np.repeat(q[:, (0, 4, 5, 6)], 4, 0))
        print(f"{len(runs)} places where water runs or lands")
    raw = b"".join(body)
    h = json.dumps(head).encode()
    out = f"game/art/{into}/place.bin"
    packed = zlib.compress(raw, 9)
    with open(out + ".new", "wb") as f:
        f.write(b"PLC1" + np.uint32([len(h), len(raw)]).tobytes() + h + packed)
    os.replace(out + ".new", out)
    if fills["wet"][0]:
        solid = fills["solid"]
        if fills.get("cover_solid", ([],))[0]:           # and there the secret stays hidden
            solid = solid[0] + fills["cover_solid"][0], solid[1] + fills["cover_solid"][1]
        if dry:                                          # posters and signs show in it like every wall
            solid = solid[0] + [p for p, _ in dry], solid[1] + [q for _, q in dry]
        mirror(f"game/art/{into}/mirror.png", solid, says["mirror"], far_city(says["palette"]), lights, alike(pal))
    print(f"{out}: {nt} triangles, {nl} lines, {os.path.getsize(out) / 1e6:.2f} MB")


def soft_air(air, rows, order, wide, pool, still):
    """Sheets of mist, round glows and clouds as squares, those that are drawn together in one heap. wide: the place is turned round."""
    out = {}
    for kind, q, row, only in air:
        if kind == "shine":
            x, y, z, r, much, flat = q
            x = wide - x if wide is not None else x
            x0, x1, low, top = x - r, x + r, z - r * flat, z + r * flat
            c0, c1 = [(-1, -1, 0, 0), (1, -1, 0, 0), (-1, 1, 0, 0), (1, 1, 0, 0)], (0, 0, 0, 1)
        else:
            x0, x1, y, low, top, much, seed, cut = q
            foot, high = low, top
            if kind == "mist":                             # it hangs a little lower and higher than that
                low, top = low - min(2.2 * (top - low), 1.1), top + 0.5 * (top - low)
            if wide is not None:
                x0, x1 = wide - x1, wide - x0
            c0, c1 = [(0, x1 - x0, low, seed), (x1 - x0, 0, low, seed), (0, x1 - x0, top, seed), (x1 - x0, 0, top, seed)], (foot, high, cut, 0 if kind == "mist" else 2)
        name = order.name(("pool_" if only == "water" else "air_" if only == "air" or pool and not still and only else "") + "haze", y, 2)
        h = out.setdefault(name, dict(pos=[], uv=[], c0=[], c1=[]))
        h["pos"].append(np.float32([(x0, low, -y), (x1, low, -y), (x0, top, -y), (x1, top, -y)]))
        h["uv"].append(np.tile(np.float32((rows.index(row) * 4, much)), (4, 1))); h["c0"].append(np.float32(c0)); h["c1"].append(np.tile(np.float32(c1), (4, 1)))
    return {n: {k: np.concatenate(v) for k, v in h.items()} for n, h in out.items()}


def turn_round(V, owner, L, S, obs, says):
    """The place the other way round: what was on the left is on the right. Signs with writing only change their place."""
    wide = says["wide"]
    V = V.copy()
    at = {}
    for i, o in enumerate(owner):
        at.setdefault(int(o), []).append(L[S[i]:S[i + 1]])
    done = np.zeros(len(V), bool)
    for o, faces in at.items():
        if obs[o]["reads"]:
            k = np.unique(np.concatenate(faces))
            x = V[k, 0]
            V[k, 0] = x + wide - (x.min() + x.max())
            done[k] = True
    V[~done, 0] = wide - V[~done, 0]
    for ob in obs:
        if ob["turn"]:
            t = ob["turn"]
            ob["turn"] = [wide - t[0], *t[1:3], -t[3]] + ([-t[4], *t[5:]] if len(t) > 6 else t[4:])
    says["roofs"] = [[wide - r[1], wide - r[0], *r[2:]] for r in says["roofs"]]
    says["edges"] = [[[wide - q[0], *q[1:]] for q in e] for e in says["edges"]]
    if "spouts" in says:
        says["spouts"] = [[wide - q[0], *q[1:]] for q in says["spouts"]]
    if "still" in says:
        says["still"] = [[wide - q[1], wide - q[0], *q[2:]] for q in says["still"]]
    if "mirror" in says:
        m = says["mirror"]
        says["mirror"] = [wide - m[1], wide - m[0], *m[2:]]
    if "pool" in says:
        says["pool"] = [wide - says["pool"][1], wide - says["pool"][0], *says["pool"][2:]]
    if "clock" in says:
        says["clock"][0] = wide - says["clock"][0]
    return V


def far_city(area):
    """The triangles of the finished city, if it has the same colours. An area may have a city of its own; if it has none, the station's
    stands behind it: its colours are rows of every palette, in the same order."""
    f = f"game/art/{area}_city/place.bin"
    if not os.path.exists(f):
        f = "game/art/city/place.bin"
    if not os.path.exists(f):
        return None
    b = open(f, "rb").read()
    n = int.from_bytes(b[4:8], "little")
    head = json.loads(b[12:12 + n])
    if head["palette"] not in (area, "station") or area == "plain":
        return None
    raw = zlib.decompress(b[12 + n:])
    part = {k: np.frombuffer(raw[a:a + m], "<f4") for k, a, m in head["parts"]}
    pos = part["solid_pos"].reshape(-1, 3, 3)
    return np.stack([pos[..., 0], -pos[..., 2], pos[..., 1]], -1), part["solid_uv"].reshape(-1, 2)[::3]


def alike(pal, room=255):
    """A picture has room for so many rows of the palette. For each row after them: the one among them that looks most like it."""
    see = np.float32([[int(c[i:i + 2], 16) for c in q[:3] for i in (1, 3, 5)] for q in pal["colours"].values()])
    clear = np.array([len(q[0]) > 7 for q in pal["colours"].values()])[:room]
    return [i if i < room else int(np.argmin(((see[:room] - see[i]) ** 2).sum(1) + clear * 1e9)) for i in range(len(see))]


def mirror(path, fill, box_, behind, lights=(), rows=()):
    """The view straight at the wall behind the platform. Red is the row of the palette, green the tone, blue the fog.
    lights: how deep light in the air stands. Green then also says which of them are hidden there: 4 for the first, 8 for the second …"""
    x0, x1, z0, z1, k = box_[:5]
    pos, uv = np.concatenate(fill[0]).reshape(-1, 3, 3), np.concatenate(fill[1])[::3]
    if behind:                                           # the far city stands behind every room
        pos, uv = np.concatenate([pos, behind[0]]), np.concatenate([uv, behind[1]])
    keep = (pos[:, :, 1].min(1) > 1.0) & (np.ptp(pos[:, :, 0], 1) > 1e-4) & (np.ptp(pos[:, :, 2], 1) > 1e-4)
    pos, uv = pos[keep], uv[keep]
    img = np.full((round((z1 - z0) * k), round((x1 - x0) * k), 3), 255, np.uint8)            # 255: open sky
    xy = np.round(np.stack([(pos[:, :, 0] - x0) * k, (z1 - pos[:, :, 2]) * k], 2) * 16).astype(np.int32)
    for i in np.argsort(-pos[:, :, 1].mean(1), kind="stable"):
        r, t = divmod(int(uv[i, 0]), 4)
        r = rows[r] if r < len(rows) else r
        t += sum(4 << k for k, d in enumerate(lights) if pos[i, :, 1].mean() < d)
        cv2.fillConvexPoly(img, xy[i], (round(uv[i, 1] % 2 * 100), t, r), cv2.LINE_8, 4)     # written blue, green, red
    cv2.imwrite(path, big_shapes(big_shapes(img)))


def big_shapes(img, wide=11, high=9):
    """Every spot takes the colour that most of its neighbours have. What is smaller than a hand is gone: a painter leaves it out
    of a reflection too, and torn into strokes it would only be noise."""
    img[..., 0] = np.where(img[..., 2] == 255, 255, img[..., 0] // 5 * 5)
    code = img[..., 0].astype(np.int32) << 16 | img[..., 1].astype(np.int32) << 8 | img[..., 2]
    best, most = code.copy(), np.zeros(code.shape, np.float32)
    for c in np.unique(code):
        n = cv2.boxFilter((code == c).astype(np.float32), -1, (wide, high), normalize=False, borderType=cv2.BORDER_REPLICATE)
        more = n > most + 0.5
        best[more], most[more] = c, n[more]
    return np.stack([best >> 16, best >> 8 & 255, best & 255], 2).astype(np.uint8)


if __name__ == "__main__":
    main()
