"""Outside the moving train, second strip: the old market under tiled roofs, and a pagoda behind it. See train_city.py."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from train_city import FACE, QUAY, City, evening, haze, lantern, old_roof, rect, sag

C = City("train_out_b", 31)
S = C.S


def inn(x, w, floors, y=FACE, wall="plaster", d=7):
    """A wooden house with a curved tiled roof, its upper floors all lit paper windows."""
    top = 3.6 + 2.7 * floors
    with S.part(f"inn {x:.0f}", fog=haze(y), line=0.68, cast=0) as p:
        p.box(x, x + w, y, y + d, QUAY, top, wall, skip="kb")
        for k in range(floors):
            z = 3.9 + 2.7 * k
            p.box(x - 0.3, x + w + 0.3, y - 0.7, y, z - 0.28, z - 0.12, "wood", skip="k"); p.box(x - 0.3, x + w + 0.3, y - 0.70, y - 0.64, z + 0.42, z + 0.52, "wood", skip="k")
            n = round(w / 0.75)
            for i in range(n + 1):
                u = x - 0.25 + (w + 0.5) * i / n; p.wire([(u, y - 0.705, z - 0.12), (u, y - 0.705, z + 0.42)], 0.4)
            m = max(2, round(w / 2.1))
            for i in range(m):
                a = x + 0.35 + (w - 0.7) * i / m; b = a + (w - 0.7) / m - 0.3
                p.mark(rect(a, b, z + 0.1, z + 1.75), y, evening(a + 3.3 * y, z, 0.95))
                for j in range(1, 4):
                    p.wire([(a + (b - a) * j / 4, y - 0.02, z + 0.1), (a + (b - a) * j / 4, y - 0.02, z + 1.75)], 0.35)
                p.wire([(a, y - 0.02, z + 0.95), (b, y - 0.02, z + 0.95)], 0.35)
        old_roof(p, x + w / 2, top - 0.1, w / 2 + 0.2, 1.9, y - 1.0, y + d, 0.62, "tile", "tile_edge")


def pagoda(x, y, floors=5):
    with S.part("pagoda", fog=haze(y), line=0.5, cast=0) as p:
        z, w = 3.0, 4.6
        p.box(x - w - 0.6, x + w + 0.6, y, y + 8, QUAY, z, "stone", skip="kb")
        for k in range(floors):
            h = 3.0 - 0.14 * k
            p.box(x - w * 0.72, x + w * 0.72, y, y + 6, z, z + h, "hall_red", skip="kb")
            for i in range(3):
                a = x + (i - 1) * w * 0.44; p.mark(rect(a - 0.62, a + 0.62, z + 0.5, z + h - 0.75), y, evening(a + 5 * k, z, 1.0))
            old_roof(p, x, z + h - 0.35, w * 0.86, 1.35, y - 0.6, y + 6, 0.8, "navy", "navy_edge", False)
            z += h + 0.75; w *= 0.875
        p.box(x - 0.12, x + 0.12, y + 2.8, y + 3.0, z, z + 5.0, "hall_gold", skip="b")
        for i in range(5):
            p.box(x - 0.52 + 0.06 * i, x + 0.52 - 0.06 * i, y + 2.7, y + 3.1, z + 1.2 + 0.62 * i, z + 1.36 + 0.62 * i, "hall_gold")


inn(1.0, 8.6, 1); inn(10.6, 7.2, 2, wall="wall"); inn(33.6, 9.6, 1, wall="wall"); inn(44.4, 7.4, 2)
C.house(53.0, 6.2, 9.2, "brick", kind="plain")
C.shop(1.0, 8.6, ("banner", "banner"), lamps=6); C.shop(10.6, 7.2, ("navy", "navy"), lamps=4); C.shop(33.6, 9.6, ("cloth_c", "cloth"), lamps=5); C.shop(44.4, 7.4, ("banner", "cloth"), lamps=4); C.shop(53.0, 6.2, ("cloth_b", "cloth"))
pagoda(26.0, 31.0)
with S.part("lanterns over the square", fog=0.05, line=0.55, cast=0) as p:
    for a, b, z in ((17.8, 25.6, 5.0), (25.6, 33.6, 5.2)):
        q = lambda t: (a + (b - a) * t, FACE - 1.0, z - 0.9 * 4 * t * (1 - t))
        p.wire([q(i / 12) for i in range(13)], 0.6)
        for i in range(1, 6):
            u, y, v = q(i / 6); lantern(p, u, y, v, 0.30, "lantern" if i % 2 else "lantern_b", 0.10, 10)
    p.box(25.5, 25.7, FACE - 1.0, FACE - 0.8, QUAY, 5.2, "deck", skip="kb")
C.trees((19.6, 1.6, 1.5), (31.6, 1.8, 1.5))
C.roofs(("tank", 56.6, 9.5), ("mast", 54.2, 9.5))
C.far((1.0, 9.0, 18.0, 36, "wall"), (44.0, 10.0, 22.0, 38, "plaster"), (11.0, 9.0, 27.0, 50, "wall"), (34.0, 8.0, 20.5, 50, "plaster"))

if __name__ == "__main__":
    C.save()
