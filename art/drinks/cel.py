"""A small drawing board for props: exact shapes, flat colour, one even ink line around them. art/drinks/draw.py draws the glasses with it.

A Picture is a pile of shapes, the last one on top. part() lays down a thing with a line around it, on() a tone inside one, line() a stroke.
Turned is a thing from the lathe, seen a little from above: glass, foot, cup. Its tones and stripes run round it as they should.
"""
import contextlib
import math

import cv2
import numpy as np
from shapely import affinity
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

INK = "#0c0f11"
SIDE = 336                                             # the picture is so wide and so high
FINE = 8                                               # and is drawn so many times finer
FROM_ABOVE = 0.19                                      # how round a rim looks: its half depth by its half width


def smooth(points, closed=False, n=14):
    """A soft curve through these points. A point with a third value is a corner."""
    pts = [np.array(p[:2], float) for p in points]
    hard = [len(p) > 2 for p in points]
    m = len(pts)
    out = []
    for i in range(m if closed else m - 1):
        p1, p2 = pts[i], pts[(i + 1) % m]
        p0 = pts[(i - 1) % m] if (closed or i > 0) and not hard[i] else p1 - (p2 - p1)
        p3 = pts[(i + 2) % m] if (closed or i + 2 < m) and not hard[(i + 1) % m] else p2 + (p2 - p1)
        d = [max(math.dist(a, b), 1e-6) ** 0.5 for a, b in ((p0, p1), (p1, p2), (p2, p3))]
        t = np.linspace(0, 1, n, endpoint=False)[:, None]
        m1 = (p1 - p0) / d[0] - (p2 - p0) / (d[0] + d[1]) + (p2 - p1) / d[1]
        m2 = (p2 - p1) / d[1] - (p3 - p1) / (d[1] + d[2]) + (p3 - p2) / d[2]
        m1, m2 = m1 * d[1], m2 * d[1]
        out.append((2 * t ** 3 - 3 * t ** 2 + 1) * p1 + (t ** 3 - 2 * t ** 2 + t) * m1 + (-2 * t ** 3 + 3 * t ** 2) * p2 + (t ** 3 - t ** 2) * m2)
    if not closed:
        out.append(pts[-1][None])
    return np.vstack(out)


def blob(*points):
    return Polygon(smooth(points, True)).buffer(0)


def flat(*points):
    return Polygon(points).buffer(0)


def oval(x, y, rx, ry=None, lean=0):
    e = affinity.scale(Point(x, y).buffer(1, 48), rx, rx if ry is None else ry)
    return affinity.rotate(e, lean, (x, y)) if lean else e


def rod(points, w, end="round"):
    return LineString(points).buffer(w / 2, cap_style=end, join_style="round")


def rounded(shape, r):
    """The same shape with softer corners, inside and outside."""
    return shape.buffer(-r).buffer(2 * r).buffer(-r)


def ribbon(points, widths):
    """A band along these points that grows and gets thin again."""
    c = np.asarray(points, float)
    w = np.interp(np.linspace(0, 1, len(c)), np.linspace(0, 1, len(widths)), widths)
    dots = [oval(x, y, q / 2) for (x, y), q in zip(c, w)]
    return unary_union([unary_union([a, b]).convex_hull for a, b in zip(dots, dots[1:])])


def arc(x, y, rx, ry, a, b, n=40):
    t = np.radians(np.linspace(a, b, n))
    return np.column_stack([x + rx * np.cos(t), y + ry * np.sin(t)])


class Turned:
    """rows: (height, half width) from the top down; a third value is a corner."""
    def __init__(self, x, rows, k=FROM_ABOVE):
        self.x, self.k = x, k
        c = smooth(rows)
        self.ys, self.rs = np.maximum.accumulate(c[:, 0]) + np.arange(len(c)) * 1e-7, np.maximum(c[:, 1], 0.2)
        self.top, self.foot = rows[0][0], rows[-1][0]

    def r(self, y):
        return np.interp(y, self.ys, self.rs)

    def thinner(self, by):
        t = object.__new__(Turned)
        t.x, t.k, t.ys, t.rs, t.top, t.foot = self.x, self.k, self.ys, np.maximum(self.rs - by, 0.2), self.top, self.foot
        return t

    def ring(self, y, by=0.0):
        r = float(self.r(y)) - by
        return oval(self.x, y, r, r * self.k)

    def shape(self, a=None, b=None):
        a, b = self.top if a is None else a, self.foot if b is None else b
        ys = np.unique(np.concatenate([np.linspace(a, b, 70), self.ys[(self.ys > a) & (self.ys < b)]]))
        rings = [self.ring(y) for y in ys]
        return unary_union([unary_union([p, q]).convex_hull for p, q in zip(rings, rings[1:])])

    def at(self, u, y):
        r = self.r(y)
        return self.x + u * r, y + self.k * r * math.sqrt(max(1 - u * u, 0))

    def front(self, a, b, u, v, slope=0.0):
        """A piece of its near side: between two heights, and from u to v across it (-1 left edge, 1 right edge)."""
        us, ys = np.linspace(u, v, 40), np.linspace(a, b, 60)
        s = lambda q: slope * q
        edge = [self.at(q, a + s(q)) for q in us] + [self.at(v, y + s(v)) for y in ys] + [self.at(q, b + s(q)) for q in us[::-1]] + [self.at(u, y + s(u)) for y in ys[::-1]]
        return Polygon(edge).buffer(0)

    def opening(self):
        """All that is over its mouth: what comes out of a glass is seen there."""
        return unary_union([box(-SIDE, -SIDE, 2 * SIDE, self.top), self.ring(self.top)])

    def rim(self, y, u=-1.0, v=1.0, back=False):
        us = np.linspace(u, v, 60)
        p = [self.at(q, y) for q in us]
        return [(a, 2 * y - b) for a, b in p] if back else p


class Picture:
    def __init__(self, small=False):
        self.small = small
        self.outer, self.inner = (10.5, 6.4) if small else (4.3, 2.6)
        self.pile, self.solid = [], []
        self.how = [1, 0, 0, 1, 0, 0]

    @contextlib.contextmanager
    def turned(self, by, about, move=(0, 0), size=1.0):
        a = math.radians(by)
        c, s = math.cos(a) * size, math.sin(a) * size
        x, y = about
        was = self.how
        m = np.array([[c, -s, x - c * x + s * y + move[0]], [s, c, y - s * x - c * y + move[1]], [0, 0, 1]])
        o = np.array([[was[0], was[1], was[4]], [was[2], was[3], was[5]], [0, 0, 1]]) @ m
        self.how = [o[0, 0], o[0, 1], o[1, 0], o[1, 1], o[0, 2], o[1, 2]]
        yield
        self.how = was

    def _put(self, shape):
        return affinity.affine_transform(shape, self.how)

    def part(self, shape, colour, line=None):
        """A thing with its line around it. The line of the whole is a little stronger than that between two things."""
        g = self._put(shape)
        w = self.inner if line is None else line
        self.solid.append(g)
        if w:
            self.pile.append((g.buffer(w), INK))
        self.pile.append((g, colour))
        return shape

    def pale(self, shape, colour, ink):
        """A thing that is hardly there: its line is pale as well."""
        self.pile += [(self._put(shape).buffer(self.inner * 1.15), ink), (self._put(shape), colour)]

    def seen(self, shape, colour, window, line=1.0):
        """A thing with its line, as far as it is seen in this window: what stands in a glass."""
        if line:
            self.on(shape.buffer(self.inner * line), INK, window)
        self.on(shape, colour, window)

    def on(self, shape, colour, within=None):
        self.pile.append((self._put(shape if within is None else shape.intersection(within)), colour))

    def line(self, points, w=1.0, colour=INK, within=None):
        self.on(rod(points, self.inner * w), colour, within)

    def stand(self, x, y):
        """How far everything has to go so that it stands on this point, its middle over it."""
        a, _, b, low = unary_union([g for g, _ in self.pile]).bounds
        return x - (a + b) / 2, y - (low - self.inner)

    def paint(self, side=SIDE, by=(0, 0)):
        n = SIDE * FINE
        out = np.zeros((n, n, 3), np.float32)
        there = np.zeros((n, n), np.uint8)
        whole = unary_union(self.solid).buffer(self.outer)
        reach = []
        for g, colour in [(whole, INK)] + self.pile:
            if g.is_empty:
                continue
            g = affinity.translate(g, *by)
            m = _mask(g, n)
            out[m > 0] = [int(colour[i:i + 2], 16) for i in (1, 3, 5)]
            there |= m
            reach.append(g.bounds)
        return _shrunk(out, there, side), [f(r[i] for r in reach) for i, f in enumerate((min, min, max, max))]

    @staticmethod
    def flat(shapes, w, h):
        """Shapes that are finished, on a picture of this size."""
        n = max(w, h)
        out, there = np.zeros((n * FINE, n * FINE, 3), np.float32), np.zeros((n * FINE, n * FINE), np.uint8)
        for colour, g in shapes:
            m = _mask(g, n * FINE)
            out[m > 0] = [int(colour[i:i + 2], 16) for i in (1, 3, 5)]
            there |= m
        return _shrunk(out, there, n)[:h, :w]


def _shrunk(out, there, side):
    a = cv2.resize(there.astype(np.float32), (side, side), interpolation=cv2.INTER_AREA)
    c = cv2.resize(out * there[..., None], (side, side), interpolation=cv2.INTER_AREA)
    ink = [int(INK[i:i + 2], 16) for i in (1, 3, 5)]
    rgb = np.where(a[..., None] > 1e-3, c / np.maximum(a[..., None], 1e-3), ink)
    return np.dstack([rgb, a * 255]).round().clip(0, 255).astype(np.uint8)


def _mask(g, n):
    m = np.zeros((n, n), np.uint8)
    for p in getattr(g, "geoms", [g]):
        if p.geom_type != "Polygon" or p.is_empty:
            continue
        fix = lambda c: np.round((np.asarray(c.coords) * FINE - 0.5) * 16).astype(np.int32)
        one = np.zeros((n, n), np.uint8) if len(p.interiors) else m
        cv2.fillPoly(one, [fix(p.exterior)], 1, shift=4)
        for h in p.interiors:
            cv2.fillPoly(one, [fix(h)], 0, shift=4)
        if one is not m:
            m |= one
    return m


__all__ = ["INK", "SIDE", "Picture", "Turned", "affinity", "arc", "blob", "box", "flat", "oval", "ribbon", "rod", "rounded", "smooth", "unary_union"]
