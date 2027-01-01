"""Draws the sols, the plans and what stands in Momo's shop: game/art/sols/.

  python3 art/sols.py            writes all of them
  python3 art/sols.py try OUT    the same on a few grounds, small and large, to look at

A sol is a tiny eclipsed sun: a black disc, round it a thin rim of white light that is a little warm, and a soft halo. An ink line lies outside of the rim, so that it also
stands before a pale sky.
sol.png is a row of four square tiles, 144 pixels for a cell like every drawing of the game: the halo glows a little more and a little less. mark.png is the sign beside the number,
and sun.png the large one behind what Momo has built.
roll.png is a plan, a sheet of paper that is rolled up and tied with a cord, 144 pixels for a cell; roll_mark.png the same as a sign.
post.png and peg.png are the rack in the station, 144 pixels for a cell.
jar.png and jar_front.png are one of the jars in Momo's shop, twice as large as it is seen: what is behind the light in it, and what is before it.
flask, gold_200, gold_500: pictures of things that have no drawing of their own yet, twice as large as they are seen.
"""
import math
import os
import sys

import cv2
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "../game/art/sols")
INK, BLACK, HOT, WARM = "#12201d", "#0b0f10", "#fffdf6", "#ffe7c2"
FINE = 144 / 83.08                     # pixels of the drawing for one pixel at 1080p
OVER = 4                               # drawn so many times larger, and then reduced


def rgb(h):
    return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float)


class Sheet:
    """A picture w wide and h high, in pixels of the file. Places are given in pixels too, from the middle if mid."""

    def __init__(self, w, h, mid=False):
        self.w, self.h = w, h
        self.at = np.array([w / 2, h / 2]) if mid else np.zeros(2)
        self.px = np.zeros((h * OVER, w * OVER, 4))             # colour times cover, cover

    def mask(self, pts):
        m = np.zeros(self.px.shape[:2], np.uint8)
        p = (np.array(pts, float) + self.at) * OVER
        cv2.fillPoly(m, [np.round(p * 16).astype(np.int32)], 255, cv2.LINE_8, 4)
        return m > 0

    def put(self, m, colour, cover=1.0):
        c = rgb(colour)
        self.px[m, :3] = self.px[m, :3] * (1 - cover) + c * cover
        self.px[m, 3] = self.px[m, 3] * (1 - cover) + cover

    def shape(self, pts, colour, line=0.0, inside=None, cover=1.0, ink=INK):
        m = self.mask(pts)
        if inside is not None:
            m &= inside
        if line:
            r = int(round(line * OVER))
            k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))
            self.put(cv2.dilate(m.astype(np.uint8), k) > 0, ink)
        self.put(m, colour, cover)
        return m

    def done(self):
        s = cv2.resize(self.px, (self.w, self.h), interpolation=cv2.INTER_AREA)
        a = s[..., 3:]
        s[..., :3] = np.where(a > 0, s[..., :3] / np.maximum(a, 1e-6), rgb(INK))
        s[..., 3:] = a * 255
        return np.clip(np.round(s), 0, 255).astype(np.uint8)


def ring(r, n=72, at=(0, 0), wide=1.0):
    return [(at[0] + wide * r * math.cos(math.tau * i / n), at[1] + r * math.sin(math.tau * i / n)) for i in range(n)]


def box(x0, y0, x1, y1, r=0.0, n=8):
    """A box with round corners."""
    if r <= 0:
        return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    out = []
    for cx, cy, a in ((x1 - r, y0 + r, -90), (x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180)):
        out += [(cx + r * math.cos(math.radians(a + 90 * i / n)), cy + r * math.sin(math.radians(a + 90 * i / n))) for i in range(n + 1)]
    return out


def turned(pts, a, at=(0, 0)):
    c, s = math.cos(a), math.sin(a)
    return [(at[0] + x * c - y * s, at[1] + x * s + y * c) for x, y in pts]


# ------------------------------------------------------------------ a sol
def sol(size, r, rim, line, glows=1.0, far=2.35):
    """r: the black disc. rim: how thick the light round it is. A soft halo lies round that, far times as wide as the disc. Nothing on it is brighter in one spot: with a glint it is an eye."""
    s = Sheet(size, size, True)
    y, x = np.mgrid[0:size * OVER, 0:size * OVER]
    out = np.hypot(x / OVER - s.at[0], y / OVER - s.at[1]) - r
    cover = np.clip(1 - out / (r * (far - 1)), 0, 1) ** 2 * 0.52 * glows * (out > 0)
    s.px[..., :3], s.px[..., 3] = rgb("#fff3dc") * cover[..., None], cover
    s.shape(ring(r + rim, 120), WARM, line)
    s.shape(ring(r + rim * 0.80, 120), HOT)
    s.shape(ring(r, 120), BLACK)
    return s.done()


def sols():
    return np.concatenate([sol(72, 8.3 * FINE, 1.95 * FINE, 1.0 * FINE, g) for g in (0.85, 1.05, 1.25, 1.05)], 1)


# ------------------------------------------------------------------ a plan
PAPER, FOLD, EDGE, CORD = "#efe5cd", "#c3b28f", "#fff8e8", "#33404a"


def roll(w, h, long, thick, line, a=0.0):
    s = Sheet(w, h, True)
    x, y = long / 2, thick / 2
    body = [(-x, -y), (x, -y), (x, y), (-x, y)]
    s.shape(turned(body, a), PAPER, line)
    e = 0.36
    s.shape(turned(ring(y, 40, (-x, 0), e), a), PAPER, line)
    s.shape(turned(ring(y, 40, (x, 0), e), a), PAPER, line)
    all_ = s.mask(turned(body, a)) | s.mask(turned(ring(y, 40, (-x, 0), e), a)) | s.mask(turned(ring(y, 40, (x, 0), e), a))
    s.shape(turned([(-x - 9 * line, y * 0.22), (x + 9 * line, y * 0.22), (x + 9 * line, y * 2), (-x - 9 * line, y * 2)], a), FOLD, 0, all_)
    s.shape(turned(ring(y, 40, (x, 0), e), a), EDGE, line * 0.7)                 # the end that looks at us: rolled up
    for r in (0.66, 0.30):
        s.shape(turned(ring(y * r, 30, (x - y * 0.02, 0), e), a), INK)
        s.shape(turned(ring(y * r - line * 0.75, 30, (x - y * 0.02, 0), e), a), EDGE if r > 0.5 else FOLD)
    for c in (-0.10,):                                                          # the cord, twice round it, and its two loose ends
        for d in (0.0, 0.62):
            q = [(c * long + d * y + line * 1.15 * u + y * 0.20 * (1 - v * v), v * y) for u, vs in ((-1, np.linspace(-1, 1, 9)), (1, np.linspace(1, -1, 9))) for v in vs]
            s.shape(turned(q, a), CORD, 0, all_)
        for d, l in ((-0.75, 1.15), (0.35, 0.85)):
            k = [(c * long + 0.3 * y, y * 0.86), (c * long + 0.3 * y + line * 1.7, y * 0.86), (c * long + d * y + line * 1.5, y * (1 + l)), (c * long + d * y - line * 0.6, y * (1 + l * 0.94))]
            s.shape(turned(k, a), CORD, line * 0.35)
    return s.done()


# ------------------------------------------------------------------ a jar: 220 wide and 300 high as it is seen, twice as large here
IRON, IRON_LIT, IRON_DARK, GLASS, GLASS_LOW = "#6d7672", "#98a19a", "#454f4d", "#40504f", "#334241"
JAR = (440, 600)
MOUTH, SILL = 52, 548                   # between these two rows the light can stand
LEFT, RIGHT = 26, 414


def ironwork(s, y0, y1, wide, line=7):
    x0, x1 = 220 - wide, 220 + wide
    m = s.shape(box(x0, y0, x1, y1, 9), IRON, line)
    s.shape(box(x0, y0, x1, y0 + (y1 - y0) * 0.30, 0), IRON_LIT, 0, m)
    s.shape(box(x0, y1 - (y1 - y0) * 0.30, x1, y1, 0), IRON_DARK, 0, m)
    for i in range(5):
        x = 220 + (i - 2) * wide * 0.42
        s.shape(ring(5.2, 24, (x, (y0 + y1) / 2)), IRON_DARK, 2.0)
        s.shape(ring(2.6, 16, (x - 1.2, (y0 + y1) / 2 - 1.6)), IRON_LIT)
    return m


def jar():
    s = Sheet(*JAR)
    m = s.shape(box(LEFT, MOUTH - 20, RIGHT, SILL + 14, 10), GLASS, 7)
    s.shape([(LEFT, SILL - 190), (RIGHT, SILL - 320), (RIGHT, SILL + 20), (LEFT, SILL + 20)], GLASS_LOW, 0, m)
    return s.done()


def jar_front():
    s = Sheet(*JAR)
    glass = s.mask(box(LEFT, MOUTH, RIGHT, SILL, 4))
    for x, w, c in ((LEFT + 16, 17, 0.42), (LEFT + 42, 7, 0.30), (RIGHT - 25, 9, 0.24)):      # where the light of the room lies on the glass
        s.shape(box(x, MOUTH + 26, x + w, SILL - 30, w / 2), "#ffffff", 0, glass, c)
    r = 7
    for x0, x1 in ((LEFT - r, LEFT), (RIGHT, RIGHT + r)):                                      # its edges once more, over the light
        s.shape(box(x0, MOUTH - 6, x1, SILL + 10), INK)
    ironwork(s, SILL, 592, 204)
    ironwork(s, 14, MOUTH, 204)
    s.shape(ring(17, 40, (220, 12), 4.2), INK, 4)                                             # it is open at the top
    s.shape(ring(13, 40, (220, 12), 4.6), IRON_DARK)
    s.shape(ring(9, 40, (220, 14), 5.4), "#1b2624")
    ironwork_lip(s)
    return s.done()


def ironwork_lip(s):
    m = s.shape(box(220 - 212, 22, 220 + 212, 40, 8), IRON_LIT, 6)
    s.shape(box(0, 33, 440, 44), IRON, 0, m)


# ------------------------------------------------------------------ things without a drawing of their own
def flask():
    """One of the flasks beside her lamps, large: glass, what heals in it, and a cap."""
    s = Sheet(200, 360)
    m = s.shape(box(34, 70, 166, 334, 62), "#7c5a2c", 8)
    s.shape(box(34, 126, 166, 334, 62), "#f0b357", 0, m)
    s.shape([(34, 250), (166, 206), (166, 340), (34, 340)], "#cf8a35", 0, m)
    s.shape(box(34, 118, 166, 134, 0), "#ffd894", 0, m)
    s.shape(box(54, 104, 72, 286, 9), "#fff1d2", 0, m)
    s.shape(ring(8, 30, (63, 304)), "#fff1d2", 0, m)
    n = s.shape(box(62, 22, 138, 80, 10), "#5f6b6a", 8)
    s.shape(box(62, 58, 138, 80, 0), "#3f4a49", 0, n)
    s.shape(box(62, 22, 138, 34, 0), "#98a19a", 0, n)
    return s.done()


def pile(rows):
    """Plates of gold on cords, standing side by side, as they lie in somebody's safe: so many in each row."""
    light, shade, glint = "#efc34c", "#a66f29", "#fff4d2"
    s = Sheet(360, 300)
    w, h, gap = 74, 17, 4
    n = len(rows)
    for i, k in enumerate(rows):
        x = 180 + (i - (n - 1) / 2) * (w + 16)
        for j in range(k):
            y = 284 - j * (h + gap)
            top = [(x - w / 2 + 12, y - h - 13), (x + w / 2 + 12, y - h - 13), (x + w / 2, y - h), (x - w / 2, y - h)]
            m = s.shape(box(x - w / 2, y - h, x + w / 2, y, 2), light, 5)
            s.shape(box(x - w / 2, y - h * 0.42, x + w / 2, y, 0), shade, 0, m)
            s.shape([(x + w / 2, y - h), (x + w / 2 + 12, y - h - 13), (x + w / 2 + 12, y - 13), (x + w / 2, y)], shade, 4)
            if j == k - 1:
                m = s.shape(top, light, 5)
                s.shape([(x - w / 2 + 8, y - h - 13), (x - 4, y - h - 13), (x - 18, y - h), (x - w / 2 - 6, y - h)], glint, 0, m)
                c = (x + 6, y - h - 6.5)
                s.shape([(c[0] - 6, c[1] - 3), (c[0] + 9, c[1] - 3), (c[0] + 6, c[1] + 3), (c[0] - 9, c[1] + 3)], INK)
    return s.done()


WOOD, WOOD_LOW, WOOD_TOP = "#6b4a37", "#4c3428", "#8a6249"


def post():
    """A post of the rack in the station. Its last 40 pixels are the foot; in between it can be cut to any length."""
    s = Sheet(56, 640)
    m = s.shape(box(17, 6, 39, 632, 3), WOOD, 3)
    s.shape(box(17, 0, 23, 640), WOOD_TOP, 0, m)
    s.shape(box(32, 0, 40, 640), WOOD_LOW, 0, m)
    for y in range(40, 600, 97):                                                             # the grain of it
        s.shape(box(27, y, 28.4, y + 58), WOOD_LOW, 0, m)
    s.shape(box(12, 4, 44, 17, 3), IRON_DARK, 3)
    s.shape(box(12, 4, 44, 9, 2), IRON)
    s.shape(box(6, 616, 50, 634, 3), IRON_DARK, 3)
    s.shape(box(6, 616, 50, 622, 2), IRON)
    return s.done()


def peg():
    """What a weapon lies on: a short arm of iron, bent up at its end and wrapped with cloth."""
    s = Sheet(48, 40)
    s.shape([(9, 6), (17, 6), (19, 18), (29, 18), (31, 6), (39, 6), (37, 27), (31, 33), (17, 33), (11, 27)], "#a33a30", 3)
    s.shape([(11, 27), (37, 27), (31, 33), (17, 33)], "#7c2a25")
    return s.done()


def all_of_it():
    return {"sol": sols(), "mark": sol(128, 35.0, 8.5, 4.5, 1.0, 1.8), "sun": sol(760, 180.0, 13.0, 7.0, 1.0, 2.1), "roll": roll(152, 72, 104, 27, 3.0), "roll_mark": roll(128, 128, 80, 26, 5.0, -0.62),
            "jar": jar(), "jar_front": jar_front(), "post": post(), "peg": peg(), "flask": flask(), "gold_200": pile((4, 6, 5)), "gold_500": pile((7, 11, 9, 5))}


def look(them, out):
    grounds = ("#223130", "#8f9a98", "#f6d6a0", "#dfe9ee")
    im = np.concatenate([np.zeros((400, 1900, 3)) + rgb(g) for g in grounds], 0)

    def lay(p, x, y, w):
        p = cv2.resize(p.astype(float), (w, round(p.shape[0] * w / p.shape[1])), interpolation=cv2.INTER_AREA)
        a = np.clip(p[..., 3:] / 255, 0, 1)
        at = im[y:y + p.shape[0], x:x + w]
        at[:] = at * (1 - a[:at.shape[0], :at.shape[1]]) + np.clip(p[:at.shape[0], :at.shape[1], :3], 0, 255) * a[:at.shape[0], :at.shape[1]]
    for i in range(4):
        y = 400 * i
        lay(them["sol"], 10, y + 10, 256)
        lay(them["sol"], 10, y + 90, round(256 / FINE))
        lay(them["mark"], 330, y + 90, 40)
        lay(them["mark"], 390, y + 90, 100)
        lay(them["roll"], 10, y + 160, 304)
        lay(them["roll"], 10, y + 320, round(152 / FINE))
        lay(them["roll_mark"], 330, y + 200, 44)
        lay(them["roll_mark"], 390, y + 200, 128)
        lay(them["jar"], 560, y + 40, 220)
        lay(them["jar_front"], 560, y + 40, 220)
        for k, n in enumerate(("flask", "gold_200", "gold_500")):
            lay(them[n], 820 + 260 * k, y + 60, them[n].shape[1] // 2 + 40)
    cv2.imwrite(out, cv2.cvtColor(im.astype(np.uint8), cv2.COLOR_RGB2BGR))


if __name__ == "__main__":
    them = all_of_it()
    if len(sys.argv) > 2:
        look(them, sys.argv[2])
    else:
        os.makedirs(OUT, exist_ok=True)
        for n, p in them.items():
            cv2.imwrite(os.path.join(OUT, n + ".png"), cv2.cvtColor(p, cv2.COLOR_RGBA2BGRA))
