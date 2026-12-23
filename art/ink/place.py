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

import cv2
import mapbox_earcut
import numpy as np
import shapely
from shapely import STRtree
from shapely.geometry import Polygon, box

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, f"{ROOT}/art")
from hours import bake  # noqa: E402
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
    """One surface: returns [(tone, 3D points, triangles)], tone 0 lit, 1 shade, 2 underside."""
    r = D["surfaces"][k]
    n, d, B, ob = r["n"], r["d"], r["B"], r["ob"]
    o = n * d
    back = lambda p, lift: (o + np.c_[p, ] @ B.T) + n * lift
    area = r["poly"]
    dark = 2 if n[2] < -0.6 else 1
    walk = (ob["floor"] == 1 and n[2] > 0.99) or ob["floor"] == 2
    front = nearer(o, B) if walk else None
    out = []

    def add(tone, g, lift):
        # The strip of floor in front of the hero is cut off on its own: feet have to be drawn over it. Of a platform you can
        # jump up through, that is true for every part.
        for near, h in ((1, g.intersection(front)), (0, g.difference(front))) if front is not None else ((0, g),):
            for p in polys(h):
                pts, tri = triangles(p)
                if len(tri):
                    out.append((tone, back(pts, lift).astype(np.float32), tri.astype(np.int32), near))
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
    hits = []
    if D["tree"] is not None:
        lo = (o + np.asarray(area.exterior.coords if area.geom_type == "Polygon" else area.envelope.exterior.coords) @ B.T) @ SUN
        for q in D["tree"].query(seen):
            if D["near"][q] > lo.max() or D["far"][q] < lo.min() - REACH:
                continue
            c = cut(D["casters"][q], n, d)
            if c is not None:
                g = Polygon(c @ VIEW2)
                if g.area > 1e-5:
                    hits.append(g if g.is_valid else g.buffer(0))
    if not hits:
        add(0, area, 0.0)
        return out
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
        return out
    add(1, area, 0.0)
    add(0, litp, 0.004)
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
        g = ps[0] if len(ps) == 1 else shapely.union_all(np.array(ps), grid_size=1e-5)
        if not g.is_valid:
            g = g.buffer(0)
        if g.is_empty:
            continue
        if not obs[owner[i]]["draw"] or not here[owner[i]]:
            continue
        light = names[mat[i]] in unlit
        surfaces.append(dict(n=n, d=d, B=B, poly=g, ob=dict(obs[owner[i]], sun=0 if light else obs[owner[i]]["sun"]), smooth=bool(smooth[i]), owner=int(owner[i]),
                             mat=rows.index(names[mat[i]]), light=light))
    cast = [i for i in np.nonzero(good)[0] if here[owner[i]] and obs[owner[i]]["cast"] and obs[owner[i]]["sun"] and N[i] @ SUN < -0.01 and names[mat[i]] not in painted]
    casters = [loops[i] for i in cast]
    shapes = np.array([Polygon(p @ VIEW2) for p in casters], dtype=object) if casters else []
    D.update(surfaces=surfaces, casters=casters, tree=STRtree(shapes) if casters else None,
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
    fills = {"solid": ([], []), "wet": ([], []), "sky": ([], [])}
    turns = [o for o, ob in enumerate(obs) if ob["turn"] and here[o]]                    # what goes round like a wheel is kept apart
    hub = {o: np.array((obs[o]["turn"][0], obs[o]["turn"][1], obs[o]["turn"][2])) for o in turns}
    wheel = {o: f"wheel{i}" for i, o in enumerate(turns)}
    fills.update({k: ([], []) for k in wheel.values()})
    for r, parts in zip(surfaces, res):
        for tone, pts, tri, near in parts:
            t = 0 if r["light"] else tone
            o = r["owner"]
            if o in hub:
                pts = pts - hub[o]
            P, A = fills[wheel[o] if o in hub else "sky" if r["mat"] in sky else "wet" if r["mat"] in wet and r["n"][2] > 0.99 else "solid"]
            P.append(pts[tri[:, ::-1].ravel()])              # the game wants them clockwise
            A.append(np.tile(np.float32((r["mat"] * 4 + t, r["ob"]["fog"] + 2 * near)), (tri.size, 1)))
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
        bits = [(p, q)]
        if o in hub:
            lines[wheel[o] + "_ink"].append((*(p - hub[o]), *(q - hub[o]), *n1, *n2, kind, weight * ob["line"], row * 4 + 3, ob["fog"]))
            continue
        if ob["floor"] != 1 and p[1] * q[1] < -1e-6:     # crosses the plane the hero runs in
            c = p + (q - p) * (p[1] / (p[1] - q[1]))
            bits = [(p, c), (c, q)]
        for a0, b0 in bits:
            side = "front" if not ob["floor"] and a0[1] + b0[1] < -1e-6 else "back"
            near = 2 if ob["floor"] == 2 and a0[1] + b0[1] < -1e-6 else 0
            lines[side].append((*a0, *b0, *n1, *n2, kind, weight * ob["line"], row * 4 + 3, ob["fog"] + near))
    # materials that are not in the palette: this place gets a picture of its colours of its own
    if info["extra"]:
        bake(pal, f"game/art/{into}/palette.bin", info["extra"])
    head, body = dict(rows=rows, own=info["extra"], parts=[], turns=[obs[o]["turn"] for o in turns], **says), []

    def put(name, arr):
        b = arr.astype("<f4").tobytes()
        head["parts"].append([name, sum(map(len, body)), len(b)])
        body.append(b)
    nt = nl = 0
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
    raw = b"".join(body)
    h = json.dumps(head).encode()
    out = f"game/art/{into}/place.bin"
    packed = zlib.compress(raw, 9)
    with open(out + ".new", "wb") as f:
        f.write(b"PLC1" + np.uint32([len(h), len(raw)]).tobytes() + h + packed)
    os.replace(out + ".new", out)
    if fills["wet"][0]:
        mirror(f"game/art/{into}/mirror.png", fills["solid"], says["mirror"], far_city(says["palette"]))
    print(f"{out}: {nt} triangles, {nl} lines, {os.path.getsize(out) / 1e6:.2f} MB")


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
            ob["turn"] = [wide - ob["turn"][0], *ob["turn"][1:3], -ob["turn"][3]]
    says["roofs"] = [[wide - r[1], wide - r[0], *r[2:]] for r in says["roofs"]]
    if "mirror" in says:
        m = says["mirror"]
        says["mirror"] = [wide - m[1], wide - m[0], *m[2:]]
    if "clock" in says:
        says["clock"][0] = wide - says["clock"][0]
    return V


def far_city(area):
    """The triangles of the finished city, if it has the same colours."""
    f = "game/art/city/place.bin"
    if not os.path.exists(f):
        return None
    b = open(f, "rb").read()
    n = int.from_bytes(b[4:8], "little")
    head = json.loads(b[12:12 + n])
    if head["palette"] != area:
        return None
    raw = zlib.decompress(b[12 + n:])
    part = {k: np.frombuffer(raw[a:a + m], "<f4") for k, a, m in head["parts"]}
    pos = part["solid_pos"].reshape(-1, 3, 3)
    return np.stack([pos[..., 0], -pos[..., 2], pos[..., 1]], -1), part["solid_uv"].reshape(-1, 2)[::3]


def mirror(path, fill, box_, behind):
    """The view straight at the wall behind the platform. Red is the row of the palette, green the tone, blue the fog."""
    x0, x1, z0, z1, k, _ = box_
    pos, uv = np.concatenate(fill[0]).reshape(-1, 3, 3), np.concatenate(fill[1])[::3]
    if behind:                                           # the far city stands behind every room
        pos, uv = np.concatenate([pos, behind[0]]), np.concatenate([uv, behind[1]])
    keep = (pos[:, :, 1].min(1) > 1.0) & (np.ptp(pos[:, :, 0], 1) > 1e-4) & (np.ptp(pos[:, :, 2], 1) > 1e-4)
    pos, uv = pos[keep], uv[keep]
    img = np.full((round((z1 - z0) * k), round((x1 - x0) * k), 3), 255, np.uint8)            # 255: open sky
    xy = np.round(np.stack([(pos[:, :, 0] - x0) * k, (z1 - pos[:, :, 2]) * k], 2) * 16).astype(np.int32)
    for i in np.argsort(-pos[:, :, 1].mean(1), kind="stable"):
        r, t = divmod(int(uv[i, 0]), 4)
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
