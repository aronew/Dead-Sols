#!/usr/bin/env python3
"""globe.py [OUT.json]: the amber globe of the white towers. Longitude 0 looks at us, longitude grows to the right, latitude upwards.
The ball is a body of flat facets, STEP degrees each. Patches of its skin have one of the kit's tones. The net is cut into the skin as thin strips, always one tone
lighter than the patch it runs over, and stays away from the charts. The charts are cut out of the skin exactly and stand a little above it. So no two faces ever lie
over each other on one side of the ball, and the order in which they are drawn does not matter."""
import json, math, sys
from shapely.geometry import box, Polygon, LineString
from shapely.ops import unary_union
from shapely import set_precision, make_valid
STEP, FIRST, UP, SPIN, NET = 6, -40, 1.009, 64, .5             # degrees per facet; a meridian of the net; how far the charts stand off; seconds a turn; width of the net's strips in degrees
D, M, L_, W = TONES = ["deep", "mid", "light", "line"]
def ball(lon, lat, up=1.0):
    a, b = math.radians(lon), math.radians(lat); r = .5 * up
    return (r * math.cos(b) * math.sin(a), -r * math.cos(b) * math.cos(a), .5 + r * math.sin(b))
def on_facet(p, cell, up=1.0):
    """a point given as (lon, lat) put into the flat facet of its cell"""
    a0, a1, b0, b1 = cell; u, v = (p[0] - a0) / (a1 - a0), (p[1] - b0) / (b1 - b0); A, B, C, Q = ball(a0, b0, up), ball(a1, b0, up), ball(a1, b1, up), ball(a0, b1, up)
    return tuple(round((1 - v) * ((1 - u) * A[i] + u * B[i]) + v * ((1 - u) * Q[i] + u * C[i]), 5) + 0.0 for i in range(3))
def parts(g, least=2e-3):
    if g.is_empty: return []
    if isinstance(g, Polygon): return [g] if g.area > least else []
    return [q for p in getattr(g, "geoms", []) for q in parts(p, least)]
def turn(a, b, c): return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
def corners(g):
    """the corners of a ring, those on a straight edge left out"""
    p = list(g.exterior.coords)[:-1]; p = p if g.exterior.is_ccw else p[::-1]; return [p[i] for i in range(len(p)) if abs(turn(p[i - 1], p[i], p[(i + 1) % len(p)])) > 1e-6]
def fans(g):
    """the shape in pieces, each of which a fan of triangles from its first corner fills"""
    a, b, c, d = g.bounds; both = lambda x, y: [parts(g.intersection(box(a - 1, b - 1, x, d + 1))) + parts(g.intersection(box(x, b - 1, c + 1, d + 1))), parts(g.intersection(box(a - 1, b - 1, c + 1, y))) + parts(g.intersection(box(a - 1, y, c + 1, d + 1)))]
    if g.interiors: m = g.interiors[0].centroid; return [q for p in both(m.x, m.y)[0] for q in fans(p)]
    p = corners(g); n = len(p); best = None
    for s in range(n):
        q = p[s:] + p[:s]; t = [turn(q[0], q[i], q[i + 1]) for i in range(1, n - 1)]
        if min(t) > 1e-7 and (best is None or min(t) > best[0]): best = (min(t), q)
    if best: return [best[1]]
    tries = [w for i in range(n) if turn(p[i - 1], p[i], p[(i + 1) % n]) < -1e-7 for w in both(*p[i]) if len(w) > 1]
    if not tries: return [p]
    return [q for w in max(tries, key=lambda w: (-len(w), min(q.area for q in w))) for q in fans(w)]
# ---------------------------------------------------------------- shapes for charts, all in degrees of longitude and latitude
def block(a0, a1, b0, b1): return box(a0, b0, a1, b1)
def upright(lon, x0, x1, low, high, n=3.0):
    """a bar that stands straight and is equally wide from foot to head: x0 and x1 in degrees beside the middle `lon` of its chart, measured at the equator"""
    k = max(1, math.ceil((high - low) / n)); at = lambda x, la: (lon + math.degrees(math.asin(math.sin(math.radians(x)) / math.cos(math.radians(la)))), la); la = [low + (high - low) * i / k for i in range(k + 1)]
    return Polygon([at(x0, q) for q in la] + [at(x1, q) for q in la[::-1]])
def ring(lon, lat, r0, r1, start=0, end=360, n=4.5):
    """part of a true ring on the ball round (lon, lat): angles in degrees, 0 up, clockwise as one sees it from outside"""
    def at(r, w):
        c, q, d = math.radians(lat), math.radians(w), math.radians(r); la = math.asin(math.sin(c) * math.cos(d) + math.cos(c) * math.sin(d) * math.cos(q))
        return (lon + math.degrees(math.atan2(math.sin(q) * math.sin(d) * math.cos(c), math.cos(d) - math.sin(c) * math.sin(la))), math.degrees(la))
    k = max(2, round((end - start) / n)); w = [start + (end - start) * i / k for i in range(k + 1)]
    return Polygon([at(r1, q) for q in w] + [at(r0, q) for q in w[::-1]])
def swoosh(rows, n=3.0):
    """a long band that swells and tapers: rows of (lon, middle latitude, thickness), smooth between them"""
    from scipy.interpolate import PchipInterpolator
    import numpy as np
    r = np.array(rows, float); x = np.linspace(r[0, 0], r[-1, 0], max(3, int((r[-1, 0] - r[0, 0]) / n) + 1)); m, t = PchipInterpolator(r[:, 0], r[:, 1])(x), np.maximum(PchipInterpolator(r[:, 0], r[:, 2])(x), 0) / 2
    p = [(float(a), float(b + c)) for a, b, c in zip(x, m, t)] + [(float(a), float(b - c)) for a, b, c in list(zip(x, m, t))[::-1]]; q = [p[0]]
    for a in p[1:]:
        if math.dist(a, q[-1]) > 1e-6: q.append(a)
    return Polygon(q if math.dist(q[0], q[-1]) > 1e-6 else q[:-1])
# ---------------------------------------------------------------- the body
def build(patches, charts, quiet, lines=(), step=STEP, first=FIRST, up=UP, spin=SPIN, net=NET):
    """patches: (from lon, to lon, from lat, to lat, tone), the last one that covers a facet counts. charts: (shape, tone). quiet: shapes in which the net does not show."""
    P, where, F, L = [], {}, [], []; west = first - 180; east = first + 180
    def index(q):
        if q not in where: where[q] = len(P); P.append(list(q))
        return where[q]
    def tone(a, b):
        t = None
        for a0, a1, b0, b1, w in patches:
            if b0 < b < b1 and any(a0 < a + s < a1 for s in (0, 360, -360)): t = w
        return t
    def home(g):
        """a shape that crosses the seam of the map, in two parts"""
        from shapely.affinity import translate
        return [q for s in (-360, 0, 360) for q in parts(translate(g, s).intersection(box(west, -90, east, 90)))]
    every = [(set_precision(q, 1e-6), t) for s, t in charts for q in home(s)]; cover = unary_union([s for s, _ in every]); calm = unary_union([q for s in quiet for q in home(s)] + [cover.buffer(.9, join_style=2)])
    h = net / 2; bands = [box(west + 30 * k - h, -90, west + 30 * k + h, 90) for k in range(13)] + [box(west, b - h, east, b + h) for b in (-60, -30, 0, 30, 60)]
    strips = set_precision(unary_union(bands).intersection(box(west, -90, east, 90)).difference(calm), 1e-6); front = []
    strips = unary_union([g for g in parts(strips, .3)])                    # no crumbs of the net
    for i in range(round(360 / step)):
        for j in range(round(180 / step)):
            a, b = west + i * step, -90 + j * step; cell = (a, a + step, b, b + step); c = box(a, b, a + step, b + step); w = tone(a + step / 2, b + step / 2)
            def put(shape, t, high, into):
                for g in parts(shape):
                    for f in fans(g):
                        for lat, end in ((b, -90), (b + step, 90)):      # at a pole all corners are one point
                            if lat == end: k = [i for i, p in enumerate(f) if abs(p[1] - end) < 1e-6]; f = [p for i, p in enumerate(f) if i not in k[1:]]
                        at = []
                        for p in f:
                            q = index(on_facet(p, cell, high))
                            if q not in at: at.append(q)
                        if len(at) > 2: into.append({"at": at, "tone": t})
            here = [(s, t) for s, t in every if s.intersects(c)]; line = strips.intersection(c); rest = c
            if here: rest = rest.difference(cover)
            if line.area > 1e-6: rest = rest.difference(strips)
            put(rest, w, 1.0, F)
            for g in parts(line):                                         # one tone lighter than the lightest patch it touches
                m = g.representative_point(); t = max(TONES.index(q) for q in (tone(m.x + x, m.y + y) for x, y in ((h, 0), (-h, 0), (0, h), (0, -h), (2 * h, 0), (-2 * h, 0), (0, 2 * h), (0, -2 * h))) if q); put(g, TONES[min(3, t + 1)], 1.0, F)
            for s, t in here: put(s.intersection(c), t, up, front)
    F += front
    for (x0, y0), (x1, y1) in lines:                          # lines that belong to a chart, as high above the skin as the charts
        n = max(1, round(max(abs(x1 - x0), abs(y1 - y0)) / step)); at = [index(tuple(round(v, 5) + 0.0 for v in ball(x0 + (x1 - x0) * k / n, y0 + (y1 - y0) * k / n, up))) for k in range(n + 1)]; L += [[i, j] for i, j in zip(at, at[1:])]
    return {"about": "", "kind": "solid", "points": P, "faces": F, "lines": L, "spin": spin}
# ================================================================ the design. The side of the picture:
PATCHES = [(-220, 140, -90, 90, D),
    (-118, -40, 12, 90, L_), (-118, -58, -48, -6, L_), (20, 98, 24, 90, L_), (38, 98, -30, 24, M), (62, 98, -90, -30, M), (-28, 8, -90, -54, L_), (-118, -28, -90, -54, M)]
def bars(lon, first, low, wide, gap, heads, double=()):
    out = []
    for i, h in enumerate(heads):
        a = first + i * (wide + gap)
        if i in double: out += [(upright(lon, a, a + wide * .56, low, h), W), (upright(lon, a + wide * .56 + .5, a + wide, low, h), W)]
        else: out.append((upright(lon, a, a + wide, low, h), W))
    return out
def front():
    c = []
    for b0, b1 in ((5.4, 10), (.4, 4.8), (-5, -.2)): c += [(block(-37.8, -25.2, b0, b1), W), (block(-24.6, -14.4, b0, b1), L_)]                  # the table
    c += bars(5, -4.2, -21.5, 3.3, 1.0, (-10.5, -2.3, -5.8, .7, 8.2, 16.5), (4, 5))
    c += [(block(9.1, 15.6, 14.4, 16.2), L_)]
    c += [(ring(-48, -33, 13.6, 17.5, 15, 88), W), (ring(-48, -33, 13.6, 17.5, 90.5, 128), W), (ring(-48, -33, 13.6, 17.5, 130.5, 196), W), (ring(-48, -33, 16, 17.5, 198.5, 372), W)]
    c += [(block(-7, 56, -36.3, -34.1), W), (block(57, 60, -36.3, -34.1), L_)]                                                                                  # the long bar, and three rows under it
    c += [(block(-7, 20.5, -40.8, -37.6), W), (block(21.1, 30, -40.8, -37.6), M), (block(-7, 20.5, -45.1, -41.9), W), (block(-7, 20.5, -50.4, -46.2), W), (block(21.1, 33.5, -50.4, -46.2), L_)]
    c += [(swoosh([(-134, 13, 0), (-110, 12, 3.4), (-80, 12, 5.6), (-60, 13.6, 5.2), (-42, 14.6, 4.6)]), W), (swoosh([(25, 26.2, 0), (32, 26.3, 1.3), (60, 26.3, 2.2), (90, 26.2, 1.8), (118, 26, 0)]), W)]
    return c
def quiet_front(): return [block(-39, -13.6, -6, 11), block(-1.5, 30, -23, 17.5), block(-8, 34.5, -51.4, -33)]
if __name__ == "__main__":
    f = build(PATCHES, front(), quiet_front(), [((-3, -22.3), (33, -22.3))]); print(len(f["points"]), "points", len(f["faces"]), "faces", len(f["lines"]), "lines")
    f["about"] = "The amber globe of the white towers: two depths of amber, a net every 30 degrees, charts a little above its skin. Longitude 0 is the picture's side."
    json.dump(f, open(sys.argv[1] if len(sys.argv) > 1 else "globe.json", "w"), separators=(",", ":"))
