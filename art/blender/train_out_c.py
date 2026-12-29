"""Outside the moving train, third strip: a picture house in neon, warehouses, cranes against the sky. See train_city.py."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from train_city import FACE, QUAY, City, arc, circle, evening, haze, rect, rounded, word

C = City("train_out_c", 57)
S = C.S


def picture_house(x, w):
    y = FACE
    with S.part("picture house", fog=haze(y), line=0.7, cast=0) as p:
        p.box(x, x + w, y, y + 9, QUAY, 8.9, "navy", skip="kb"); p.box(x + 2.2, x + w - 2.2, y - 0.5, y + 6, 9.0, 11.2, "navy", skip="kb")
        p.box(x - 0.2, x + w + 0.2, y - 0.2, y + 9, 8.8, 9.2, "hall_gold", skip="k"); p.box(x + 2.0, x + w - 2.0, y - 0.7, y + 6, 11.1, 11.5, "hall_gold", skip="k")
        for i in range(7):                                 # ribs over the front, lit from below
            u = x + 2.9 + (w - 5.8) * i / 6; p.box(u - 0.12, u + 0.12, y - 0.68, y - 0.5, 4.9, 11.1, "hall_gold", skip="kb")
        a, b = x + 0.4, x + w - 0.4                        # the bright board over the doors
        p.box(a, b, y - 2.4, y, 3.15, 4.75, "hall_red", skip="k"); p.mark(rect(a + 0.2, b - 0.2, 3.35, 4.55), y - 2.4, "vend_glow")
        for i, (u, v) in enumerate(((0.06, 0.30), (0.34, 0.47), (0.51, 0.66), (0.70, 0.94))):
            for z in (3.62, 4.12):
                p.mark(rect(a + (b - a) * u, a + (b - a) * v, z, z + 0.24), y - 2.4, "sign_ink", 0.014)
        for i in range(12):                                # bulbs along its lower edge
            u = a + (b - a) * (i + 0.5) / 12; p.mark(circle(u, 3.24, 0.055, 8), y - 2.4, "lamp", 0.014)
        for i in range(4):
            u = x + 1.4 + (w - 2.8) * i / 4; p.mark(rect(u + 0.1, u + (w - 2.8) / 4 - 0.1, QUAY, 2.6), y, evening(u, 1.0, 1.0)); p.wire([(u + (w - 2.8) / 8, y - 0.02, QUAY), (u + (w - 2.8) / 8, y - 0.02, 2.6)], 0.4)
        for u, c in ((x + 0.45, "banner"), (x + w - 1.35, "cloth_c")):
            p.mark(rect(u, u + 0.9, 0.4, 2.3), y, c, 0.014)
    with S.part("its sign", fog=haze(y) * 0.6, reads=1, line=0.7, cast=0) as p:
        m, z, y1 = x + w / 2, 13.35, y - 0.2
        for r, c in ((1.72, "neon_box"), (1.56, "neon_b"), (1.38, "neon_box")):
            p.mark(circle(m, z, r, 40), y1 - 0.02 * (2 - r), c)
        for i in range(5):                                 # a reel of film
            t = math.tau * i / 5 + 0.3; p.mark(circle(m + 0.80 * math.cos(t), z + 0.80 * math.sin(t), 0.32, 18), y1 - 0.02, "neon_c", 0.02)
        p.mark(circle(m, z, 0.26, 16), y1 - 0.02, "neon_c", 0.02)
        p.box(m - 0.9, m - 0.75, y1, y1 + 0.2, 11.5, 12.0, "deck"); p.box(m + 0.75, m + 0.9, y1, y1 + 0.2, 11.5, 12.0, "deck")


def warehouse(x, w, n, mat="brick"):
    """Gables side by side, a large round lamp-lit window in each."""
    y = FACE; k = w / n
    with S.part(f"warehouse {x:.0f}", fog=haze(y), line=0.7, cast=0) as p:
        for i in range(n):
            a, b = x + k * i, x + k * (i + 1)
            p.extrude([(a, QUAY), (b, QUAY), (b, 6.4), ((a + b) / 2, 8.6), (a, 6.4)], "xz", y, y + 10, mat, side="tile", back=False)
            p.box(a - 0.05, a + 0.35, y - 0.12, y, QUAY, 6.4, "stone", skip="kb")
            m = (a + b) / 2
            p.mark(circle(m, 6.35, 0.82, 22), y, evening(m, 6.0, 1.0)); q = circle(m, 6.35, 0.82, 22); p.wire([(u, y - 0.03, v) for u, v in q + q[:1]], 0.8); p.wire([(m - 0.82, y - 0.03, 6.35), (m + 0.82, y - 0.03, 6.35)], 0.4); p.wire([(m, y - 0.03, 5.53), (m, y - 0.03, 7.17)], 0.4)
            arch = [(m - 1.15, QUAY), (m + 1.15, QUAY), (m + 1.15, 2.3)] + arc((m + 1.15, 2.3), (m, 3.9), (m - 1.15, 2.3), 10)[1:]
            p.mark(arch, y, evening(m + 2, 2.0, 1.0) if i % 2 == 0 else "shutter")
            for z in (0.4, 1.1, 1.8) if i % 2 else ():
                p.wire([(m - 1.15, y - 0.02, z), (m + 1.15, y - 0.02, z)], 0.4)
        p.box(x - 0.2, x + w + 0.2, y - 0.1, y + 1, 4.55, 4.75, "stone", skip="k")


def crane(x, z, s=1, y=34.0, fog=0.34):
    """A crane of the harbour against the sky, with a red light at its top."""
    with S.part(f"crane {x:.0f}", fog=fog, line=0.55, cast=0) as p:
        for u in (-1.5, 1.5):
            p.box(x + u - 0.2, x + u + 0.2, y, y + 0.4, QUAY, z, "banner", skip="kb")
        for i in range(5):
            a = z * i / 5; p.tube([(x - 1.5, y, a), (x + 1.5, y, a + z / 5)], 0.09, "banner", 4)
        p.box(x - 2.4, x + 2.4, y - 0.6, y + 2, z, z + 2.2, "banner"); p.mark(rect(x + s * 1.2 - 0.8, x + s * 1.2 + 0.8, z + 0.8, z + 1.8), y - 0.6, evening(x, z, 1.0))
        tip = (x + s * 13.0, z + 10.0)
        for d in (0.0, 1.1):
            p.tube([(x + s * 1.0, y, z + 2.2 + d), (tip[0], y, tip[1])], 0.13, "banner", 4)
        for i in range(8):
            t0, t1 = i / 8, (i + 0.5) / 8; q = lambda t, d: (x + s * (1.0 + 12.0 * t), y, z + 2.2 + d * (1 - t) + (7.8) * t)
            p.wire([q(t0, 1.1), q(t1, 0), q((i + 1) / 8, 1.1)], 0.6)
        p.wire([(tip[0], y, tip[1]), (tip[0], y, z + 1.0)], 0.7); p.box(tip[0] - 0.4, tip[0] + 0.4, y - 0.2, y + 0.2, z + 0.4, z + 1.0, "deck")
        p.mark(circle(tip[0], tip[1] + 0.35, 0.34, 10), y - 0.3, "lantern")


picture_house(3.0, 13.0); warehouse(32.0, 16.5, 4)
C.house(18.4, 7.6, 11.4, "wall"); C.shop(18.5, 7.4, ("cloth_b", "cloth"), lamps=4); C.house(50.6, 8.6, 12.6, "plaster", kind="office"); C.shop(50.7, 8.4, ("banner", "cloth"))
C.sign("バー", 27.6, 13.4, 1.5, "neon_a")
C.roofs(("tank", 21.0, 11.7), ("hut", 53.4, 13.0), ("mast", 24.4, 11.8))
crane(31.0, 9.0, 1); crane(49.0, 13.0, -1, 44.0, 0.45)
C.trees((1.2, 1.5, 1.3), (29.6, 1.6, 1.4))
C.far((16.0, 9.0, 23.0, 40, "plaster"), (1.0, 8.0, 19.0, 44, "wall"), (55.0, 5.0, 28.0, 46, "wall"))

if __name__ == "__main__":
    C.save()
