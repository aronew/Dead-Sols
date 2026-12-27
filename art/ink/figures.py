"""Drawings that stand in a place: light one can see through, and signs, posters and people in flat paint (art/source/holo/NAME.json).

art/ink/place.py says where they stand. Here they become shapes for the game (game/src/figure.gd draws them), and light also gets a small
picture of its glow and of what a wet floor shows of it. All sizes are shares of a figure's height, as in its file.
"""
import json
import math
import os

import cv2
import numpy as np
import shapely
from shapely import STRtree
from shapely.geometry import MultiPolygon, Polygon

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TONES = ("deep", "mid", "light", "line", "ring", "halo", "dark")
FILL, LINE, RING, GLOW, FACE, EDGE, BEAM = range(7) # what a point belongs to, see game/src/holo.gdshaderinc
GRID = 1e-5                                         # finer than that no corner is told from another
UNDER = 0.003                                       # so far the tones go on under a thin line
STEPS = 8                                           # an edge gets so many corners where a bend begins, and becomes a curve there
FLOORS = 6                                          # so many lights a wet floor can show
PX, ROUND = 96, 0.32                                # the picture of the glow: pixels for the height of a figure, and how far it reaches
LIGHT = np.array((-.45, .55, -.7)) / np.linalg.norm((-.45, .55, -.7))


class Order:
    """In which order see-through things are drawn once a place has light in the air: from far to near, each light on a rung of its own, and
    between two of them the lines and the patches of light that stand there. Nearer than the last one everything is as in any other place."""
    RUNG = 6

    def __init__(self, figures, veils=()):
        """veils: how deep sheets of mist hang. They are treated like lights: what stands behind them is drawn before them."""
        self.at = sorted({round(d, 3) for d in [f["at"][1] for f in figures if f["colours"] and not f["front"]] + [d + 0.01 for d in veils]}, reverse=True)[-16:]
        self.given = {}

    def rank(self, y):
        """How many lights stand behind the depth y."""
        return sum(bool(d > y + 1e-4) for d in self.at)

    def far(self, y):
        return self.rank(y) < len(self.at)

    def rung(self, y, before=0):
        """The number the game sorts by. before: 0 for a light, 1 for lines and 2 for patches at this depth."""
        r = self.rank(y)
        return -self.RUNG * (len(self.at) - r) - before if r < len(self.at) else (0, 0, -1)[before]

    def note(self, name, y, before):
        """Remembers when a heap at this depth is drawn, for the head of place.bin."""
        if self.far(y):
            self.given[name] = self.rung(y, before)
        return name

    def name(self, kind, y, before):
        """The name of the heap for lines or patches at this depth."""
        return self.note(f"{kind}{self.rank(y)}", y, before) if self.far(y) else kind


class Heap:
    """Points and triangles that are drawn in one go, in the order they were added."""

    def __init__(self):
        self.pos, self.uv, self.more, self.tri, self.n = [], [], [], [], 0

    def add(self, pos, colour, kind, more, tri, page=0):
        """pos: x, up, towards the viewer. colour: a row of the palette times four, or -1 minus a tone. page: which pose, or which ring."""
        n = len(pos)
        self.pos.append(np.float32(pos))
        self.uv.append(np.tile(np.float32((colour, kind + 8 * page)), (n, 1)))
        self.more.append(np.broadcast_to(np.float32(more), (n, 4)))
        self.tri.append(np.int32(tri).ravel() + self.n)
        self.n += n

    def take(self, other, high, at, ids, fog):
        """All of another heap, in cells and in the rows of the palette."""
        for pos, uv, more, tri in zip(other.pos, other.uv, other.more, other.tri):
            self.pos.append(pos * np.float32(high) + np.float32(at))
            self.uv.append(np.float32((ids[int(-1 - uv[0, 0])], uv[0, 1] + min(fog, 1.0) * 0.99)) * np.ones_like(uv))
            self.more.append(more * np.float32((1, 1, high, 1)))
            self.tri.append(tri + self.n)
        self.n += other.n

    def parts(self, name):
        if not self.n:
            return []
        return [(f"{name}_pos", np.concatenate(self.pos)), (f"{name}_uv", np.concatenate(self.uv)), (f"{name}_c0", np.concatenate(self.more)), (f"{name}_idx", np.concatenate(self.tri))]


# ---------------------------------------------------------------- reading
def read(name):
    f = json.load(open(f"{ROOT}/art/source/holo/{name}.json"))
    f["solid"] = f.get("kind", "flat") == "solid"
    f["pages"] = [] if f["solid"] else [p["tones"] for p in f["poses"]] if "poses" in f else [f["tones"]]
    if len(f.get("bends", [])) > 4:
        raise SystemExit(f"{name}: four bends at most")
    return f


def mirrored(f):
    """The same drawing seen in a mirror."""
    turn = lambda p: [-p[0], *p[1:]]
    f = dict(f, pages=[{t: [[[turn(p) for p in ring] for ring in s] for s in v] for t, v in page.items()} for page in f["pages"]])
    f["bends"] = [dict(b, at=turn(b["at"]), way=turn(b["way"]), degrees=-b["degrees"]) for b in f.get("bends", [])]
    f["rings"] = [dict(r, tilt=-r.get("tilt", 0)) for r in f.get("rings", [])]
    if f["solid"]:
        f["points"], f["spin"], f["angle"] = [turn(p) for p in f["points"]], -f.get("spin", 0), -f.get("angle", 0)
    return f


def across(f):
    """From where to where it reaches, sideways, as it is drawn."""
    x = [p[0] for p in f["points"]] if f["solid"] else [p[0] for page in f["pages"] for v in page.values() for s in v for p in s[0]]
    return min(x), max(x)


# ---------------------------------------------------------------- flat drawings
def region(shapes):
    ps = [Polygon(s[0], s[1:]) for s in shapes if len(s[0]) > 2]
    return MultiPolygon(polys(shapely.union_all(np.array([p if p.is_valid else p.buffer(0) for p in ps]), grid_size=GRID))) if ps else MultiPolygon()


def polys(g):
    return [p for p in shapely.get_parts(g) if p.geom_type == "Polygon" and p.area > 1e-8]


def cut(how, a, b):
    """union, difference or intersection of two regions, without the loose lines and points where they only touch."""
    return MultiPolygon(polys(how(a, b, grid_size=GRID)))


def fitted(page):
    """The tones and the lines of one drawing, so that they fit. Under a thin line the tones beside it go on: its edge is soft, and
    without them the night would show there as a dark seam."""
    line, taken, out = region(page.get("line", [])), MultiPolygon(), {}
    for t in ("light", "mid", "deep", "dark"):
        g = region(page.get(t, []))
        if not line.is_empty and not g.is_empty:
            g = cut(shapely.union, g, cut(shapely.intersection, g.buffer(UNDER, join_style="mitre", mitre_limit=2.0), line))
        out[t] = cut(shapely.difference, g, taken)
        taken = cut(shapely.union, taken, out[t])
    return out, line


def bowed(ring, bends):
    """More corners where a bend begins. Neighbours get the same ones, because they only depend on where the edge runs."""
    for b in bends:
        way = np.array(b["way"], float)
        d = (ring - np.array(b["at"], float)) @ (way / np.hypot(*way)) / b["long"] * STEPS
        out = []
        for p, q, u, v in zip(ring, np.roll(ring, -1, 0), d, np.roll(d, -1)):
            out.append(p)
            on = [k for k in range(max(0, math.ceil(min(u, v) + 1e-3)), min(STEPS, math.floor(max(u, v) - 1e-3)) + 1)]
            out += [p + (q - p) * ((k - u) / (v - u)) for k in (on if v > u else on[::-1])]
        ring = np.array(out)
    return ring


def shared(tones):
    """Every corner of one shape that lies on the edge of another becomes a corner there too. So nothing opens between them, however it bends."""
    every = np.unique(np.concatenate([shapely.get_coordinates(g) for g in tones.values()] or [np.zeros((0, 2))]), axis=0)
    tree = STRtree(shapely.points(every))

    def ring(r):
        a = np.asarray(r.coords)[:-1]
        d = np.roll(a, -1, 0) - a
        i, j = tree.query(shapely.linestrings(np.stack([a, a + d], 1)), predicate="dwithin", distance=1.5 * GRID)
        t = ((every[j] - a[i]) * d[i]).sum(1) / (d[i] ** 2).sum(1)
        far = np.minimum(np.hypot(*(every[j] - a[i]).T), np.hypot(*(every[j] - a[i] - d[i]).T)) > 0.5 * GRID
        i, j, t = i[far], j[far], t[far]
        at = np.concatenate([np.arange(len(a)), i + np.clip(t, 1e-9, 1 - 1e-9)])
        return np.concatenate([a, every[j]])[np.argsort(at, kind="stable")]
    return {t: [[ring(r) for r in (p.exterior, *p.interiors)] for p in polys(g)] for t, g in tones.items()}


def triangles(rings):
    """Triangles between the corners of a shape, all of them used: [corners, triangles]."""
    p = Polygon(rings[0], rings[1:])
    if not p.is_valid:
        p = p.buffer(0)
    t = shapely.get_coordinates(shapely.constrained_delaunay_triangles(p)).reshape(-1, 4, 2)[:, :3]
    pts, idx = np.unique(t.reshape(-1, 2), axis=0, return_inverse=True)
    return pts, idx.reshape(-1, 3)


def pen(p, bends):
    """A narrow shape of the drawing, ready to be kept as wide as a pixel at any size: its corners, which way is outwards there, half of how
    wide it is there, the triangles inside, and a strip round it on which its edge fades (the second half of the corners)."""
    p = shapely.geometry.polygon.orient(p)
    rings = [bowed(np.asarray(r.coords)[:-1], bends) for r in (p.exterior, *p.interiors)]
    pts = np.concatenate(rings)
    start = np.cumsum([0] + [len(r) for r in rings])
    after = np.concatenate([np.roll(np.arange(a, b), -1) for a, b in zip(start, start[1:])])
    before = np.argsort(after)
    d = pts[after] - pts
    n = np.stack([d[:, 1], -d[:, 0]], 1) / np.maximum(np.hypot(*d.T), 1e-12)[:, None]
    out = n + n[before]                                 # a corner moves so that both its edges move by the same
    out /= np.maximum(1 + (n * n[before]).sum(1), 0.25)[:, None]
    # how wide it is: from the middle of every edge straight through to the other side
    mid, wide = pts + d / 2, np.full(len(pts), 1.0)
    for k in range(0, len(pts), 256):
        m, w = mid[k:k + 256, None], -n[k:k + 256, None]
        c = w[..., 0] * d[None, :, 1] - w[..., 1] * d[None, :, 0]
        q = pts[None] - m
        with np.errstate(divide="ignore", invalid="ignore"):
            t = (q[..., 0] * d[None, :, 1] - q[..., 1] * d[None, :, 0]) / c
            s = (q[..., 0] * w[..., 1] - q[..., 1] * w[..., 0]) / c
        t[~((s >= 0) & (s <= 1) & (t > 1e-6))] = 1.0
        wide[k:k + 256] = t.min(1)
    half = np.minimum(wide, wide[before]) / 2
    inside, tri = triangles(rings)
    index = {tuple(q): i for i, q in enumerate(pts)}
    i = np.array([index.get(tuple(q), -1) for q in inside])
    if (i < 0).any():                                   # buffer(0) moved a corner: take the nearest
        i = np.array([k if k >= 0 else int(np.argmin(((pts - q) ** 2).sum(1))) for k, q in zip(i, inside)])
    m, a = len(pts), np.arange(len(pts))
    strip = np.stack([a, after, after + m, a, after + m, a + m], 1).reshape(-1, 3)
    return pts, out, half, i[tri], strip


def flat(f, light, paint, over, clear=()):
    """Its tones, and its lines over them. Paint covers what is behind it and goes into a heap of its own, light is all one heap.
    clear: the tones of paint one can see through, such as steam."""
    stand = lambda p: np.stack([p[:, 0], p[:, 1], np.zeros(len(p))], 1)
    bends = f.get("bends", [])
    for page, drawing in enumerate(f["pages"]):
        tones, line = fitted(drawing)
        if not light:                                   # paint covers what is behind it, so it is all there under the lines too
            tones = {"line": line, **{t: cut(shapely.difference, g, line) for t, g in tones.items()}}
        for t, shapes in shared(tones).items():
            for rings in shapes:
                pts, tri = triangles([bowed(r, bends) for r in rings])
                (over if light or t in clear else paint).add(stand(pts), -1 - TONES.index(t), FILL, (0, 0, 0, 0), tri, page)
        for p in polys(line):
            pts, out, half, tri, strip = pen(p, bends)
            more = np.c_[out, half, np.zeros(len(pts))]
            over.add(np.concatenate([stand(pts)] * 2), -1 - TONES.index("line"), LINE, np.concatenate([more, more + (0, 0, 0, 1)]), np.concatenate([tri, strip]), page)


# ---------------------------------------------------------------- solids
def solid(f, faces, over, under=None):
    """Its faces, and its edges as lines. under: there they are drawn once more, faintly, to be seen through the faces."""
    P = np.array(f["points"], float)
    game = lambda q: np.stack([q[:, 0], q[:, 2], -q[:, 1]], 1)
    out = rounded(P, f["faces"]) if f.get("rim") else None
    for face in f["faces"]:
        idx, tone = (face["at"], face.get("tone")) if isinstance(face, dict) else (face, None)
        q = P[idx]
        n = np.cross(q, np.roll(q, -1, 0)).sum(0)
        if np.linalg.norm(n) < 1e-9:
            continue
        n /= np.linalg.norm(n)
        a = np.cross(n, (0, 0, 1.0) if abs(n[2]) < 0.9 else (1.0, 0, 0))
        a /= np.linalg.norm(a)
        B = np.stack([a, np.cross(n, a)], 1)
        if len(q) == 3:
            pts, tri = game(q), np.array([[0, 1, 2]])
        else:
            o = n * (q @ n).mean()
            two, tri = triangles([(q - o) @ B])
            pts = game(o + two @ B.T)
        g = game(n[None])[0]
        colour = -1 - TONES.index(tone or "mid")
        more = np.tile(np.float32((*g, float((pts @ g).mean()))), (len(pts), 1))
        if tone and out is not None:                    # at every corner the way that is outwards there, not that of the whole face
            near = np.argmin(((pts[:, None] - game(q)[None]) ** 2).sum(2), 1)
            more[:, :3] = [out[tuple(np.round(q[k], 4))] for k in near]
        faces.add(pts, colour, FILL if tone else FACE, more, tri)
    for i, j in f.get("lines", []):
        a, b = game(P[[i, j]])
        ends = np.stack([a, a, b, b]), np.c_[np.stack([b, b, a, a]), (1, -1, -2, 2)]     # 2: the far end, where left and right swap
        for heap in (over, under) if under else (over,):
            heap.add(ends[0], -1 - TONES.index("line"), EDGE, ends[1], [[0, 1, 2], [1, 3, 2]], int(heap is under))


def rounded(P, faces):
    """Which way is outwards at every corner of a round body: between the faces that meet there."""
    out = {}
    for face in faces:
        q = P[face["at"] if isinstance(face, dict) else face]
        n = np.cross(q, np.roll(q, -1, 0)).sum(0)
        n *= np.sign(n @ (q.mean(0) - P.mean(0))) or 1
        for p in q:
            out[tuple(np.round(p, 4))] = out.get(tuple(np.round(p, 4)), 0) + np.array((n[0], n[2], -n[1]))
    return {k: n / max(np.linalg.norm(n), 1e-12) for k, n in out.items()}


def rings(f, front, heap):
    """The half of its rings that is in front, or the one behind. flat below 0: one looks up at it, so the upper half is the near one.
    thick: a broad band that runs out in points, so wide where it is widest. Without it a ring is a thin line."""
    for k, r in enumerate(f.get("rings", [])):
        n = 72
        a = np.pi * np.arange(n + 1) / n                # along the upper half
        near = (r.get("flat", 0.05) < 0) == front
        s = np.sin(a)
        x, z = r["wide"] / 2 * np.cos(a), abs(r.get("flat", 0.05)) / 2 * s * (1 if near else -1)
        if r.get("flat", 0.05) < 0 and not front:
            z = -abs(z)
        t = math.radians(r.get("tilt", 0))
        x, z = x * math.cos(t) - z * math.sin(t), x * math.sin(t) + z * math.cos(t) + r["z"]
        d = np.gradient(np.stack([x, z], 1), axis=0)
        d /= np.hypot(*d.T)[:, None]
        bright = 0.16 + 0.84 * s ** 1.2 if front else 0.16 - 0.05 * s
        half = 0.0014 * (0.35 + 0.65 * bright)
        if r.get("thick"):
            bright = 0.62 + 0.38 * s if front else 0.15 + 0 * s
            half = r["thick"] / 2 * np.clip(s / 0.55, 0, 1) ** 0.8 * (1.0 if front else 0.7)
        half = np.maximum(half, 1e-6)
        toward = r["wide"] / 2 * s * (1 if front else -1) if f["solid"] else np.zeros(n + 1)
        pos = np.repeat(np.stack([x, z, toward], 1), 2, 0)
        more = np.c_[np.repeat(np.stack([-d[:, 1], d[:, 0]], 1), 2, 0), np.stack([half, -half], 1).ravel(), np.repeat(bright, 2)]
        i = np.arange(n) * 2
        heap.add(pos, -1 - TONES.index("ring"), RING, more, np.stack([i, i + 1, i + 2, i + 1, i + 3, i + 2], 1), k)


def column(f, front, heap):
    """The faint column of light it stands in, air and upright lines: [how wide, from which height, to which], in shares of its height."""
    if f.get("column"):
        wide, low, top = f["column"]
        x, d = wide / 2, (wide / 2 if front else -wide / 2) if f["solid"] else 0
        heap.add([(-x, low, d), (x, low, d), (-x, top, d), (x, top, d)], -1 - TONES.index("ring"), BEAM, [(-1, 0, x, top - low), (1, 0, x, top - low), (-1, 1, x, top - low), (1, 1, x, top - low)],
                 [[0, 1, 2], [1, 3, 2]], int(front))


# ---------------------------------------------------------------- its glow, and what a wet floor shows of it
def turned(P, a):
    c, s = math.cos(a), math.sin(a)
    return np.stack([P[:, 0] * c - P[:, 1] * s, P[:, 0] * s + P[:, 1] * c, P[:, 2]], 1)


def picture(f):
    """[from x, to x, from z, to z], and a picture of that part: how strong the glow is, and the tone of the figure there (0: none)."""
    if f["solid"]:
        P = np.array(f["points"], float)
        r = float(np.hypot(P[:, 0], P[:, 1]).max())
        x0, x1, top, low = -r, r, P[:, 2].max(), P[:, 2].min()
    else:
        pts = np.array([p for page in f["pages"] for v in page.values() for s in v for p in s[0]])
        x0, x1, low, top = pts[:, 0].min(), pts[:, 0].max(), pts[:, 1].min(), pts[:, 1].max()
    x0, x1, z0, z1 = x0 - ROUND, x1 + ROUND, low - ROUND / 2, top + ROUND
    w, h = math.ceil((x1 - x0) * PX), math.ceil((z1 - z0) * PX)
    x1, z1 = x0 + w / PX, z0 + h / PX
    at = lambda p: np.round(np.stack([(np.asarray(p)[:, 0] - x0) * PX - .5, (z1 - np.asarray(p)[:, -1]) * PX - .5], 1) * 16).astype(np.int32)
    tones = np.zeros((h, w), np.uint8)
    if f["solid"]:
        some = []
        for k in range(24 if f.get("spin") else 1):
            Q, m = turned(P, k / 24 * math.tau + math.radians(f.get("angle", 0))), np.zeros((h, w), np.uint8)
            faces = sorted((q["at"] if isinstance(q, dict) else q for q in f["faces"]), key=lambda q: -Q[q][:, 1].mean())
            for q in faces:
                n = np.cross(Q[q], np.roll(Q[q], -1, 0)).sum(0)
                v = -(n / (np.linalg.norm(n) + 1e-9) * (-1 if n[1] > 0 else 1)) @ LIGHT
                cv2.fillPoly(m, [at(Q[q])], 3 if v > .55 else 2 if v > .1 else 1, cv2.LINE_8, 4)
            some.append(m)
        tones = some[0]
    else:
        some = []
        for page in f["pages"]:
            m = np.zeros((h, w), np.uint8)
            for t, k in (("dark", 1), ("deep", 1), ("mid", 2), ("light", 3), ("line", 3)):
                for s in page.get(t, []):
                    cv2.fillPoly(m, [at(q) for q in s], k, cv2.LINE_8, 4)
            some.append(m)
        tones = some[0]
    there = np.mean([(m > 0).astype(np.float32) for m in some], 0)
    blur = lambda a, b, c: cv2.GaussianBlur(a, (0, 0), b * PX, sigmaY=c * PX, borderType=cv2.BORDER_CONSTANT)
    glow = 0.30 * blur(there, .022, .022) + 0.75 * blur(there, .12, .12)
    mist = f.get("mist", 1.1 if f.get("foot") else 0)  # round its foot it hangs like mist
    if mist:
        low = there * (np.arange(h)[:, None] > h - (max(f.get("foot", 0), 0.35) * 0.7 - z0) * PX)
        glow += mist * blur(low, .13, .06)
    return [x0, x1, z0, z1], np.stack([np.zeros((h, w), np.uint8), cv2.medianBlur(tones, 5) * 80, np.round(np.clip(glow, 0, 1) * 255).astype(np.uint8)], 2)


def packed(cells, wide=1024):
    """All these pictures on one sheet, and where each of them begins."""
    x = y = high = 0
    at = []
    for c in cells:
        h, w = c.shape[:2]
        if x + w > wide:
            x, y, high = 0, y + high, 0
        at.append((x, y))
        x, high = x + w, max(high, h)
    sheet = np.zeros((y + high, max(a + c.shape[1] for (a, _), c in zip(at, cells)), 3), np.uint8)
    for (a, b), c in zip(at, cells):
        sheet[b:b + c.shape[0], a:a + c.shape[1]] = c
    if max(sheet.shape) > 2048:
        raise SystemExit("too many different lights in one place for one picture of their glow")
    return sheet, at


# ---------------------------------------------------------------- all of a place
def shapes(f, light, glow, clear=()):
    """The heaps of one drawing, by name. glow: the part of it that its picture shows, and where in the sheet that is."""
    h = {k: Heap() for k in (("under", "faces", "over") if light and f["solid"] else ("over",) if light else ("faces", "over"))}
    if light:
        (x0, x1, z0, z1), (u0, v0, u1, v1) = glow
        deep = -abs(x1) if f["solid"] else 0            # behind all of it
        first = h["under"] if f["solid"] else h["over"]
        first.add([(x0, z0, deep), (x1, z0, deep), (x0, z1, deep), (x1, z1, deep)], -1 - TONES.index("halo"), GLOW, [(u0, v1, 0, 0), (u1, v1, 0, 0), (u0, v0, 0, 0), (u1, v0, 0, 0)], [[0, 1, 2], [1, 3, 2]])
        column(f, False, first)
        rings(f, False, first)
    if f["solid"]:
        solid(f, h["faces"], h["over"], h.get("under"))
    else:
        flat(f, light, h.get("faces"), h["over"], clear)
    if light:
        rings(f, True, h["over"])
        column(f, True, h["over"])
    return h


def build(figures, says, rows, order, flip, through=()):
    """What goes into place.bin, what its head says about it, the picture of the glow, and flat paint that stands still, for the wet floor.
    through: the rows of the palette one can see through."""
    num = lambda *v: [round(float(q), 5) for q in v]
    heads, known, still, lines, dry = [], {}, Heap(), {}, []
    for fig in figures:
        f, light, (x, y, z), goes = read(fig["figure"]), bool(fig["colours"]), fig["at"], list(fig["goes"])
        if not fig.get("rings", 1):
            f["rings"] = []
        if fig.get("column") is not None:
            f["column"] = fig["column"] if fig["column"][0] > 0 else None
        f["spin"], f["angle"] = f.get("spin", 0) if fig.get("spin") is None else fig["spin"], fig.get("angle", 0)
        turn = flip and not fig["reads"]
        if flip:                                        # with writing on it, it only changes its place
            x = says["wide"] - x - (0 if turn else sum(across(f)) * fig["high"])
            goes = [-goes[0], *goes[1:]] if goes else []
            fig = dict(fig, near=[says["wide"] - q for q in fig["near"][::-1]]) if fig.get("near") else fig
            fig = dict(fig, starts=[says["wide"] - fig["starts"][1], says["wide"] - fig["starts"][0], *fig["starts"][2:]]) if fig.get("starts") else fig
        f = mirrored(f) if turn else f
        ids, wears = [0] * len(TONES), {t: f"{fig['colours']}_{t}" for t in TONES} if light else fig["rows"]
        for i, t in enumerate(TONES):
            r = wears.get(t)
            if t == "dark" and r not in rows:           # not every colour has it
                r = wears.get("deep")
            ids[i] = rows.index(r) * 4 if r else 0
        clear = () if light else tuple(t for t in TONES if t in fig["rows"] and ids[TONES.index(t)] // 4 in through)
        many = len(f["pages"]) if len(f["pages"]) > 1 else 0
        if not (light or f["solid"] or goes or f.get("bends") or many or fig.get("only")):      # paint that never moves is one shape for the whole place
            h = shapes(f, light, None, clear)
            for heap, to in ((h["faces"], still), (h["over"], lines.setdefault(order.rung(y, 1) or -1, Heap()))):
                to.take(heap, fig["high"], (x, z, -y), ids, fig["fog"])
            pos = np.concatenate(h["faces"].pos or [np.zeros((0, 3))]) * fig["high"] + (x, z, -y)
            for uv, tri in zip(h["faces"].uv, h["faces"].tri):
                dry.append((pos[tri] * (1, 1, -1) @ np.array([[1, 0, 0], [0, 0, 1], [0, 1, 0]]), np.tile(np.float32((ids[int(-1 - uv[0, 0])], fig["fog"])), (len(tri), 1))))
            continue
        mesh = known.setdefault((fig["figure"], turn, light, clear, len(f.get("rings", [])), tuple(f.get("column") or ()), f["angle"], bool(f["spin"])), [len(known), f])[0]
        one = dict(mesh=mesh, light=int(light), solid=int(f["solid"]), at=num(x, z, -y), high=num(fig["high"])[0], ids=ids)
        for k, v in dict(fog=num(fig["fog"])[0], front=fig["front"], goes=num(*goes), foot=num(f.get("foot", 0))[0] if light else 0, net=f.get("net", 0.115 if f["solid"] else 0.0215) if light else 0, rim=f.get("rim", 0) if light and f["solid"] else 0, spin=f["spin"] if f["solid"] else 0,
                         angle=round(math.radians(f["angle"]), 5) if f["solid"] else 0,
                         poses=many, beat=f.get("beat", 6) if many else 0, only=fig.get("only"), near=fig.get("near"), soft=fig.get("soft"), starts=fig.get("starts"),
                         bends=[num(*b["at"], *(np.array(b["way"]) / np.hypot(*b["way"])), b["long"], math.radians(b["degrees"]), b["seconds"], b.get("late", 0)) for b in f.get("bends", [])]).items():
            if v:
                one[k] = v
        one["order"] = (12 if fig["front"] else order.rung(y)) if light else order.rung(y, 1) or -1
        heads.append(one)
    # the glow of every light on one sheet
    glows, sheet = {}, None
    lit = {}
    for (name, turn, light, *_), (k, f) in known.items():
        if light:
            lit.setdefault((name, turn, f["angle"], bool(f["spin"])), []).append((k, f))
    if lit:
        pics = [picture(some[0][1]) for some in lit.values()]
        sheet, at = packed([c for _, c in pics])
        for some, (box, c), (a, b) in zip(lit.values(), pics, at):
            for k, _ in some:
                glows[k] = box, (a / sheet.shape[1], b / sheet.shape[0], (a + c.shape[1]) / sheet.shape[1], (b + c.shape[0]) / sheet.shape[0])
    parts = still.parts("still")
    for (name, turn, light, clear, *_), (k, f) in known.items():
        for kind, h in shapes(f, light, glows.get(k), clear).items():
            parts += h.parts(f"fig{k}_{kind}")
    for rung, h in lines.items():
        parts += h.parts(f"still{rung}")
    # the largest lights in the picture are those that a wet floor shows
    big = sorted((h for h in heads if h["light"] and not h.get("front") and h.get("only") != "water"), key=lambda h: -h["high"] / (16 - h["at"][2]))[:FLOORS]
    head = dict(figures=heads, still=[r for r in sorted(lines) if lines[r].n], lights=[[heads.index(h), *(num(*glows[h["mesh"]][0])), *(num(*glows[h["mesh"]][1]))] for h in big])
    return parts, head, sheet, dry, [-h["at"][2] for h in big]
