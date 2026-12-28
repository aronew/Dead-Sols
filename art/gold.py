"""Draws the gold that enemies leave behind: game/art/gold/gold.png, and the sign for it beside the counter: game/art/gold/mark.png.

  python3 art/gold.py            writes both
  python3 art/gold.py try OUT    the same on a few grounds, small and large, to look at

A piece is a small plate of gold, half as long again as it is wide, with sharp corners and a small square hole, so that it can be strung on a cord. Five of them
on a cord are the large piece. Every drawing is worked out from the plate itself, turned in space: one ink line round it, one tone where the light falls, one where it does not, no more. The game never turns it smoothly,
it goes from one of these drawings to the next.

The picture is a sheet of square tiles, 144 pixels for a cell like every drawing of the game. The rows: the small piece, the large one. The columns: 0-5 it tumbles,
half a turn (the other half looks the same), 6-9 it lies on the floor, turned four ways, 10-13 the same four with the light on them, 14 it flies fast.
"""
import math
import os
import sys

import cv2
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "../game/art/gold/gold.png")
INK, LIGHT, SHADE, GLINT, CORD = "#12201d", "#efc34c", "#a66f29", "#fff4d2", "#33404a"
FINE = 144 / 83.08                     # pixels of the drawing for one pixel at 1080p
OVER = 8                               # drawn so many times larger, and then reduced
TILE = 56
LINE = 2.0                             # the ink, in pixels at 1080p
SUN = np.array([0.42, -0.60, 0.68])    # from the right, from above, from the front


def rgb(h):
    return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float)


def turned(rx, ry, rz):
    """About the upright axis first, then nodding, then in the picture."""
    def m(a, i, j):
        r = np.eye(3)
        r[i, i] = r[j, j] = math.cos(a)
        r[i, j], r[j, i] = -math.sin(a), math.sin(a)
        return r
    return m(rz, 0, 1) @ m(rx, 1, 2) @ m(ry, 0, 2)


def plate(long, wide):
    return [(long / 2, -wide / 2), (long / 2, wide / 2), (-long / 2, wide / 2), (-long / 2, -wide / 2)]


def ring(r, n=28):
    return [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n)) for i in range(n)]


class Tile:
    fine, line, tile = FINE, LINE, TILE

    def __init__(self):
        self.n = self.tile * OVER
        self.rgb = np.zeros((self.n, self.n, 3))
        self.body = np.zeros((self.n, self.n), np.uint8)
        self.under = None                                       # the shadow of one that lies on the floor

    def mask(self, pts):
        m = np.zeros((self.n, self.n), np.uint8)
        p = np.array([[self.n / 2 + x * self.fine * OVER, self.n / 2 + y * self.fine * OVER] for x, y in pts])
        cv2.fillPoly(m, [np.round(p * 16).astype(np.int32)], 255, cv2.LINE_8, 4)
        return m > 0

    def put(self, pts, colour, inside=None):
        m = self.mask(pts)
        if inside is not None:
            m &= inside
        self.rgb[m] = rgb(colour)
        self.body[m] = 255

    def around(self):
        """The ink: as wide on every side, and as sharp at the corners as the plate itself."""
        r = self.line * self.fine * OVER
        y, x = np.nonzero(self.body)
        h = cv2.convexHull(np.stack([x, y], 1).astype(np.int32))
        h = cv2.approxPolyDP(h, 0.35 * self.fine * OVER, True)[:, 0].astype(float)
        if cv2.contourArea(h.astype(np.float32), True) < 0:         # so that the outside is always on the same hand
            h = h[::-1]
        p = []
        for i in range(len(h)):
            a, b = h[i] - h[i - 1], h[(i + 1) % len(h)] - h[i]
            na, nb = (np.array([v[1], -v[0]]) / np.linalg.norm(v) for v in (a, b))
            m = (na + nb) / (1 + na @ nb)
            if np.linalg.norm(m) > 1.42:                        # a point that is too thin is cut
                p += [h[i] + r * (na + a / np.linalg.norm(a) * 0.6), h[i] + r * (nb - b / np.linalg.norm(b) * 0.6)]
            else:
                p.append(h[i] + r * m)
        out = np.zeros_like(self.body)
        cv2.fillPoly(out, [np.round(np.array(p) * 16).astype(np.int32)], 255, cv2.LINE_8, 4)
        return out

    def done(self):
        out = self.around() > 0
        full = np.zeros((self.n, self.n, 4))
        full[..., :3] = rgb(INK)
        if self.under is not None:
            full[self.mask(self.under), 3] = 105.0
        full[out, 3] = 255.0
        full[self.body > 0, :3] = self.rgb[self.body > 0]
        full[..., :3] *= full[..., 3:] / 255
        s = cv2.resize(full, (self.n // OVER, self.n // OVER), interpolation=cv2.INTER_AREA)
        a = s[..., 3:] / 255
        s[..., :3] = np.where(a > 0, s[..., :3] / np.maximum(a, 1e-6), rgb(INK))
        return np.clip(np.round(s), 0, 255).astype(np.uint8)


def flat(turn, pts, z):
    return [tuple((turn @ np.array([x, y, z]))[:2]) for x, y in pts]


def slab(tile, turn, side, thick, at=0.0, tone=None, hole=0.0, face=LIGHT, edge=SHADE, lit=0.62):
    """One plate: its rim first, then the face that looks at us."""
    pts = side
    front = 1.0 if (turn @ np.array([0, 0, 1.0]))[2] >= 0 else -1.0
    near, far = at + front * thick / 2, at - front * thick / 2
    for i in range(len(pts)):
        a, b = pts[i], pts[(i + 1) % len(pts)]
        n = turn @ np.array([b[1] - a[1], a[0] - b[0], 0.0])
        n /= np.linalg.norm(n)
        if n[2] <= 0:
            continue
        q = flat(turn, [a, b], near) + flat(turn, [b, a], far)
        tile.put(q, face if n @ SUN > lit else edge)
    n = turn @ np.array([0, 0, front])
    tile.put(flat(turn, pts, near), tone or (face if n @ SUN > 0.40 else edge))
    if hole:
        whole = tile.mask(flat(turn, pts, near))
        tile.put(flat(turn, plate(hole, hole), near), INK, whole)
    return near


SMALL = dict(long=17.4, wide=11.6, thick=3.0, hole=3.2)       # pixels at 1080p
STACK = dict(long=17.4, wide=11.6, thick=2.1, hole=3.2)
GAP = 0.7                               # between two of them


def small(turn, tone=None):
    t = Tile()
    slab(t, turn, plate(SMALL["long"], SMALL["wide"]), SMALL["thick"], tone=tone, hole=SMALL["hole"])
    return t


def bundle(turn, tone=None):
    """Five on a cord: from the far one to the near one, with a line between every two."""
    t = Tile()
    front = 1.0 if (turn @ np.array([0, 0, 1.0]))[2] >= 0 else -1.0
    step = STACK["thick"] + GAP
    side = plate(STACK["long"], STACK["wide"])
    for i in range(5):
        z = front * (i - 2) * step
        if i:
            slab(t, turn, side, GAP, at=z - front * step / 2, tone=INK, face=INK, edge=INK)
        slab(t, turn, side, STACK["thick"], at=z, tone=tone if i == 4 else None, hole=STACK["hole"] if i == 4 else 0.0, lit=0.20)
    cord(t, turn, front)
    return t


def cord(tile, turn, front):
    """It comes out of the hole, goes over the edge and down the side."""
    w, h, z = 0.75, STACK["wide"] / 2, front * (2 * (STACK["thick"] + GAP) + STACK["thick"] / 2)
    whole = tile.body > 0
    for s in (-1, 1):
        tile.put(flat(turn, [(-w, 0), (w, 0), (w, s * h), (-w, s * h)], z), CORD, whole)
        if (turn @ np.array([0, s, 0.0]))[2] > 0:
            tile.put(flat(turn, [(-w, s * h), (w, s * h)], z) + flat(turn, [(w, s * h), (-w, s * h)], -z), CORD, whole)


def lies(turn, thing, wide, low):
    """On the floor: with a flat dark shadow under it, a little to the left of it, as the light comes from the right."""
    t = thing(turn)
    t.under = [(wide * x - 1.8, low + 2.6 * y) for x, y in ring(1.0)]
    return t


def lit(turn, thing, part):
    """The light runs over the face that looks up: half of it is as pale as a blade."""
    t = thing(turn)
    front = 1.0 if (turn @ np.array([0, 0, 1.0]))[2] >= 0 else -1.0
    s, z = (SMALL, SMALL["thick"] / 2) if thing is small else (STACK, STACK["thick"] / 2 + 2 * (STACK["thick"] + GAP))
    face = t.mask(flat(turn, plate(s["long"], s["wide"]), front * z)) & ~t.mask(flat(turn, plate(s["hole"], s["hole"]), front * z))
    c = part * s["long"]
    t.put(flat(turn, [(-20, -20), (c + 7, -20), (c - 7, 20), (-20, 20)], front * z), GLINT, face)
    if thing is bundle:
        cord(t, turn, front)
    return t


def sheet():
    rad = math.radians
    rows = []
    for thing in (small, bundle):
        row = []
        for i in range(6):                                       # it tumbles about a slanted axis
            row.append(thing(turned(rad(30 * i - 18), rad(20 + 4 * i), rad(-14 + 9 * i))))
        on, under = [turned(rad(54), 0, 0) @ turned(0, 0, rad(a)) for a in (8, 30, 52, 74)], (11.5, 6.6)
        if thing is bundle:                                      # that one is a small pile
            on, under = [turned(rad(60), 0, 0) @ turned(0, 0, rad(a)) for a in (14, 34, 148, 166)], (12.2, 8.2)
        row += [lies(t, thing, *under) for t in on]
        for t in on:
            row.append(lit(t, thing, 0.1))
            row[-1].under = row[-5].under
        row.append(thing(turned(rad(38), 0, 0)))
        rows.append(np.concatenate([t.done() for t in row], 1))
    return np.concatenate(rows, 0)


def mark():
    """The sign for gold beside the counter and before a price: one plate, larger, with the line of the lamps and cards there."""
    Tile.fine, Tile.line, Tile.tile = 5.5, 1.9, 128
    t = small(turned(math.radians(24), math.radians(-24), math.radians(-12)))
    Tile.fine, Tile.line, Tile.tile = FINE, LINE, TILE
    return t.done()


def look(s, out):
    """Large and as large as it is seen, on a wet floor, a wall at sunset and the night; below the sign, large and as in the corner."""
    m = mark()
    wide = 2 * s.shape[1]
    grounds = ("#5a6660", "#f6d6a0", "#24302f")
    all_ = np.concatenate([np.zeros((2 * s.shape[0] + 100, wide, 3)) + rgb(g) for g in grounds], 0)

    def lay(im, x, y, w):
        im = cv2.resize(im.astype(float), (w, round(im.shape[0] * w / im.shape[1])), interpolation=cv2.INTER_AREA if w < im.shape[1] else cv2.INTER_CUBIC)
        a = np.clip(im[..., 3:] / 255, 0, 1)
        at = all_[y:y + im.shape[0], x:x + w]
        at[:] = at * (1 - a) + np.clip(im[..., :3], 0, 255) * a
    for i in range(3):
        y = i * (2 * s.shape[0] + 100)
        lay(s, 0, y, wide)
        lay(s, 0, y + 2 * s.shape[0] + 12, round(s.shape[1] / FINE))
        for x, w in ((700, 40), (780, 48), (860, 34), (940, 100)):
            lay(m, x, y + 2 * s.shape[0], w)
    cv2.imwrite(out, cv2.cvtColor(all_.astype(np.uint8), cv2.COLOR_RGB2BGR))


if __name__ == "__main__":
    s = sheet()
    assert not mark()[[0, -1], :, 3].any() and not mark()[:, [0, -1], 3].any() and not s[0, :, 3].any() and not s[-1, :, 3].any() and not s[TILE - 1:TILE + 1, :, 3].any() and not s[:, ::TILE, 3].any() and not s[:, TILE - 1::TILE, 3].any(), "a drawing is cut off at the edge of its tile"
    if len(sys.argv) > 2:
        look(s, sys.argv[2])
    else:
        os.makedirs(os.path.dirname(OUT), exist_ok=True)
        cv2.imwrite(OUT, cv2.cvtColor(s, cv2.COLOR_RGBA2BGRA))
        cv2.imwrite(OUT.replace("gold.png", "mark.png"), cv2.cvtColor(mark(), cv2.COLOR_RGBA2BGRA))
