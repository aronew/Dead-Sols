"""What goes by outside the moving train: a canal, and the city on its far bank. Three strips of 60 cells, train_out_a, _b and _c. The game lets them glide past
one after the other, for ever ("rides" in train_01.json), so a street comes again only after 180 cells.

The rules of a view from a train: near by only what is large and level (masts, piers, posts in the water), so nothing flickers. On the bank lit shops as high as
the windows of the coach, over its roof the tops of the houses with one large sign or thing on every one, and gaps through which one sees far.
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from parts import ac, evening, far_house, lantern, neon, old_roof, sag, stroke, tank, word
from place_kit import Place, arc, circle, rect, rounded

LONG, WATER, QUAY = 60, -2.0, -0.35
BANK = 13.0                                                # how deep in the picture the far bank begins,
FACE = 17.5                                                # and the houses on it
haze = lambda y: min(0.60, max(0.0, (y - 9) / 64))


def crown(x, z, a, b, lobes, turn=0.0):
    """The outline of a tree top: small round lobes side by side."""
    out = []
    for i in range(lobes * 5):
        t = i / (lobes * 5); k = 0.86 + 0.17 * abs(math.sin(math.pi * lobes * t)) + 0.05 * math.sin(math.tau * (2 * t + turn))
        out.append((x + a * k * math.cos(math.tau * (t + turn)), z + b * k * math.sin(math.tau * (t + turn))))
    return out


class City:
    def __init__(self, name, seed, light=0.62):
        self.S = Place(name, seed=seed, palette="station")
        self.S.over_water()
        self.R, self.light = random.Random(seed), light
        self.bridge(); self.bank()

    # ------------------------------------------------------------ what is on every strip, so they join
    def bridge(self):
        """The piers the train rides over, the masts with their wire, and posts in the water with a lamp."""
        S = self.S
        with S.part("piers", cast=0) as p:
            for x in (5.0, 20.0, 35.0, 50.0):
                p.box(x - 0.45, x + 0.45, -1.0, 1.1, WATER, -1.72, "far_b", skip="tb"); p.box(x - 0.7, x + 0.7, -1.2, 1.3, -1.86, -1.70, "far_a", skip="t")
        with S.part("masts", line=0.85, cast=0) as p:
            for x in (12.5, 27.5, 42.5, 57.5):
                p.box(x - 0.14, x + 0.14, 4.0, 4.28, WATER, 9.7, "deck"); p.box(x - 0.06, x + 0.06, 0.3, 4.0, 8.86, 8.98, "deck")
                p.tube([(x, 4.0, 7.6), (x, 0.7, 8.86)], 0.045, "deck", 5); p.cyl((x, 0.75, 8.42), (x, 0.75, 8.86), 0.08, "flange", 8)
            p.wire([(0, 0.75, 7.98), (LONG, 0.75, 7.98)], 0.9)
            for a in (-2.5, 12.5, 27.5, 42.5, 57.5):
                q = [(a + 15 * i / 20, 0.75, 8.42 - 0.32 * 4 * (i / 20) * (1 - i / 20)) for i in range(21)]
                q = [w for w in q if 0 <= w[0] <= LONG]
                if len(q) > 1:
                    p.wire(q, 0.7)
                for w in q[2:-1:4]:
                    p.wire([w, (w[0], 0.75, 7.98)], 0.35)
        with S.part("posts in the water", line=0.8, cast=0) as p:
            for x in (0.0, 30.0):
                for u, y in ((x + 1.2, 6.2), (x + 1.75, 6.5), (x + 1.45, 5.9)):
                    p.cyl((u, y, WATER), (u, y, -0.55), 0.13, "wood_dark", 8, cap="wood")
                p.lathe(x + 1.45, 5.9, [(0.10, -0.55), (0.14, -0.42), (0.14, -0.16), (0.05, -0.06)], "lamp", 8)

    def bank(self):
        S, R = self.S, self.R
        with S.part("quay", fog=haze(BANK), line=0.6, cast=0) as p:
            p.box(0, LONG, BANK, 60, WATER, QUAY, "far_a", skip="lrkb", top="stone"); p.box(0, LONG, BANK - 0.12, BANK + 0.3, QUAY - 0.12, QUAY + 0.10, "stone", skip="lrkb")
            for i in range(12):
                x = 5.0 * i + 1.0; p.wire([(x, BANK - 0.01, WATER), (x, BANK - 0.01, QUAY - 0.12)], 0.4)
        with S.part("railing and lamps", fog=haze(BANK), line=0.6, cast=0) as p:
            for z in (0.18, 0.62):
                p.box(0, LONG, BANK + 0.10, BANK + 0.15, z, z + 0.06, "deck", skip="lrkb")
            for i in range(20):
                x = 3.0 * i + 1.5; p.box(x - 0.05, x + 0.05, BANK + 0.08, BANK + 0.18, QUAY + 0.1, 0.70, "deck", skip="kb")
            for x in (7.5, 22.5, 37.5, 52.5):
                p.box(x - 0.07, x + 0.07, BANK + 0.6, BANK + 0.74, QUAY, 3.05, "deck", skip="kb"); p.box(x - 0.20, x + 0.20, BANK + 0.48, BANK + 0.86, 3.05, 3.12, "deck")
                p.lathe(x, BANK + 0.67, [(0.16, 3.12), (0.27, 3.34), (0.27, 3.52), (0.12, 3.72)], "lamp", 10); p.lathe(x, BANK + 0.67, [(0.30, 3.70), (0.06, 3.92)], "deck", 10)

    # ------------------------------------------------------------ houses
    def glass(self, x, z, share):
        return evening(x * 1.7 + 0.31, z, share)

    def house(self, x, w, top, wall="wall", y=FACE, d=8, kind="flats", roof="stone", share=None, low=None, wide=1.35, tall=1.45, step=2.75, foot=None):
        """A house with a flat roof. kind: flats has balconies, office bands of glass, plain windows."""
        S, R = self.S, self.R
        near, share = y < 24, self.light if share is None else share
        foot = foot if foot is not None else (3.9 if near else QUAY)
        with S.part(f"house {x:.0f} {y:.0f}", fog=haze(y), line=0.72 if near else 0.5, cast=0) as p:
            p.box(x, x + w, y, y + d, QUAY, top, wall, skip="kb")
            p.box(x - 0.22, x + w + 0.22, y - 0.25, y + d, top - 0.05, top + 0.42, roof, skip="k")
            z = top - 0.85 - tall
            n = max(2, round((w - 0.9) / (wide + 0.95)))
            while z > foot:
                if kind == "office":
                    p.mark(rect(x + 0.5, x + w - 0.5, z, z + tall), y, "pane")
                    for i in range(n * 2):
                        u = x + 0.5 + (w - 1.0) * i / (n * 2); g = self.glass(u + y, z, share)
                        if g != "pane":
                            p.mark(rect(u + 0.02, u + (w - 1.0) / (n * 2) - 0.02, z, z + tall), y, g, 0.012)
                        p.wire([(u, y - 0.02, z), (u, y - 0.02, z + tall)], 0.4)
                    p.box(x, x + w, y - 0.16, y, z - 0.18, z - 0.04, roof, skip="klr")
                else:
                    for i in range(n):
                        u = x + 0.7 + (w - 1.4 - wide) * i / (n - 1); g = self.glass(u + y, z, share)
                        p.mark(rect(u, u + wide, z, z + tall), y, g)
                        p.wire([(u + wide / 2, y - 0.02, z), (u + wide / 2, y - 0.02, z + tall)], 0.4)
                        if kind == "flats" and near and i % 2 == 0:
                            a, b = u - 0.28, u + wide + 0.28   # a balcony, and now and then washing on it
                            p.box(a, b, y - 0.85, y, z - 0.42, z - 0.28, roof, skip="k"); p.box(a, b, y - 0.85, y - 0.79, z - 0.28, z + 0.42, "far_a" if (i // 2 + int(z)) % 3 else "cloth_b", skip="kb")
                            if R.random() < 0.35:
                                p.mark(rect(a + 0.2, a + 0.75, z - 0.12, z + 0.72), y - 0.86, R.choice(("cloth", "cloth_c", "banner")), 0.02)
                        else:
                            p.box(u - 0.1, u + wide + 0.1, y - 0.13, y, z - 0.15, z - 0.02, roof, skip="k")
                            if near and R.random() < 0.28:
                                ac(p, u + 0.15, y, z - 1.0)
                z -= step
            if near:
                p.tube([(x + w - 0.28, y - 0.1, top), (x + w - 0.28, y - 0.1, 3.6)], 0.085, roof, 6)

    def shop(self, x, w, cloth=("banner", "cloth"), y=FACE, wall="wood", lamps=0, glow=True):
        """The ground floor: a wide lit window, a door, a striped cloth. All of it as high as one sees through the coach."""
        S = self.S
        with S.part(f"shop {x:.0f}", fog=haze(y), line=0.65, cast=0) as p:
            p.box(x + 0.15, x + w - 0.15, y - 0.32, y, QUAY, 3.55, wall, skip="kb")
            f = y - 0.32
            door = x + w - 1.75
            p.mark(rect(door, door + 1.15, QUAY, 2.25), f, evening(door, 1.0, 1.0)); p.wire([(door + 0.57, f - 0.02, QUAY), (door + 0.57, f - 0.02, 2.25)], 0.4)
            m = max(1, round((w - 2.7) / 1.7))
            for i in range(m):
                a = x + 0.55 + (w - 2.7) * i / m; b = a + (w - 2.7) / m - 0.12
                p.mark(rect(a, b, 0.45, 2.25), f, evening(a + 7.7, 2.0, 1.0))
                for k in range(2):                         # what stands in the window
                    u = a + (b - a) * (0.3 + 0.4 * k); h = 0.35 + 0.3 * ((i + k) % 3) / 2
                    p.mark(rect(u - 0.16, u + 0.16, 0.45, 0.45 + h), f, ("wood_dark", "banner", "hall_teal")[(i + 2 * k) % 3], 0.012)
            a, b, n = x + 0.05, x + w - 0.05, max(4, round(w / 0.8))
            for i in range(n):                             # the cloth over it
                u, v = a + (b - a) * i / n, a + (b - a) * (i + 1) / n
                c = cloth[i % 2]
                p.poly([(u, f, 3.25), (v, f, 3.25), (v, f - 1.1, 2.62), (u, f - 1.1, 2.62)][::-1], c); p.poly([(u, f - 1.1, 2.62), (v, f - 1.1, 2.62), (v, f - 1.1, 2.34), (u, f - 1.1, 2.34)][::-1], c)
        if lamps:
            with S.part(f"lanterns {x:.0f}", fog=haze(y) * 0.5, line=0.6, cast=0) as p:
                for i in range(lamps):
                    lantern(p, x + w * (i + 0.5) / lamps, y - 1.6, 2.45, 0.26, "lantern" if i % 2 == 0 else "lantern_b", 0.16, 10)

    def sign(self, text, x, top, k, mat, y=FACE):
        neon(self.S, f"sign {x:.0f}", text, x, y - 0.75, top, k, mat)

    def roofs(self, *things, fog=0.13):
        """tank, hut, mast, billboard: (what, x, height, …)"""
        S = self.S
        with S.part("on the roofs", fog=fog, line=0.65, cast=0) as p:
            for kind, x, z, *more in things:
                y = more[0] if more else FACE + 2.5
                if kind == "tank":
                    tank(p, x, y, z, 1.25, 2.0, 1.0, "wood", 3)
                elif kind == "hut":
                    p.box(x, x + 2.4, y, y + 2, z, z + 1.7, "wall"); p.box(x - 0.15, x + 2.55, y - 0.15, y + 2, z + 1.7, z + 1.9, "stone"); p.mark(rect(x + 0.4, x + 1.2, z, z + 1.3), y, "deck")
                elif kind == "mast":
                    p.box(x, x + 0.12, y, y + 0.12, z, z + 4.6, "far_rail")
                    for h, w in ((3.1, 0.9), (3.6, 0.7), (4.1, 0.5)):
                        p.box(x - w + 0.06, x + w + 0.06, y, y + 0.08, z + h, z + h + 0.08, "far_rail")

    def washing(self, x0, x1, z, y=FACE + 1.0):
        S, R = self.S, self.R
        with S.part(f"washing {x0:.0f}", fog=0.12, line=0.6, cast=0) as p:
            for x in (x0, x1):
                p.box(x - 0.05, x + 0.05, y, y + 0.1, z, z + 1.75, "deck")
            sag(p, (x0, y, z + 1.7), (x1, y, z + 1.7), 0.18, 0.6)
            u = x0 + 0.4
            while u < x1 - 0.9:
                w = R.uniform(0.55, 0.95); h = R.uniform(0.7, 1.15)
                p.mark(rect(u, u + w, z + 1.55 - h, z + 1.58), y, R.choice(("cloth", "cloth_b", "cloth_c", "banner", "cloth"))); u += w + R.uniform(0.12, 0.35)

    def far(self, *houses):
        """Those behind: (x, width, top, depth, wall)"""
        for x, w, top, y, wall in houses:
            self.house(x, w, top, wall, y, 9, "plain", "stone", self.light * 0.9, wide=1.5, tall=1.5, step=3.1)

    def trees(self, *spots):
        """Round trees on the bank."""
        S, R = self.S, self.R
        for x, h, r in spots:
            with S.part(f"tree {x:.0f}", fog=haze(BANK + 1.5), line=0.6, cast=0) as p:
                y = BANK + 1.6
                p.box(x - 0.12, x + 0.12, y, y + 0.2, QUAY, h, "wood_dark", skip="kb")
                for u in (-0.32, 0.30):
                    p.tube([(x, y + 0.1, h - 0.5), (x + u * r, y + 0.1, h + 0.5 * r)], 0.07, "wood_dark", 5)
                a0 = R.uniform(0, 1)
                p.mark(crown(x, h + r * 0.75, 1.15 * r, 0.92 * r, 11, a0), y - 0.1, "bush_dark")
                p.mark(crown(x - 0.16 * r, h + r * 0.98, 0.86 * r, 0.62 * r, 9, a0), y - 0.14, "bush"); p.mark(crown(x + 0.52 * r, h + r * 0.55, 0.42 * r, 0.30 * r, 6, a0), y - 0.14, "bush")

    def save(self):
        self.S.save()
