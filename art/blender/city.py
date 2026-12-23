"""The far city: towers in the mist, behind every room. REBUILD=1 art/place.sh city

It repeats: the game sets copies of it side by side, every 350 cells.
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from place_kit import Place, bend, rect

S = Place("city", seed=11, palette="station")


def tower(p, x, y, w, d, h, mat, foot=-70):
    p.box(x, x + w, y, y + d, foot, h, mat)


def towers():
    y, a = 92, "tower_a"

    def windows(p, *boxes):
        for q in boxes:
            c = rect(*q); p.wire([(u, y - 0.1, v) for u, v in c + c[:1]], 0.6)

    def pair(p, x):                                                       # a tall pair with an aerial
        tower(p, x, y, 17, 18, 38, a); tower(p, x - 4, y + 6, 6, 14, 27, a); tower(p, x + 2.5, y + 5, 7.5, 10, 40, a)
        p.wire([(x + 7.6, y - 0.1, -60), (x + 7.6, y - 0.1, 38)], 0.8); p.wire([(x + 9, y - 0.1, 6), (x + 9, y - 0.1, 34.5), (x + 7.8, y - 0.1, 34.5)], 0.6)
        windows(p, (x + 11.5, x + 15.3, 32.4, 33.7), (x + 3, x + 6, 17, 17.01), (x + 2, x + 6, -4, -2.7), (x + 14.4, x + 16.2, 12, 12.9))
        for u, h in ((x + 7.0, 46), (x + 8.8, 49.5)):
            p.box(u, u + 0.32, y + 8, y + 8.32, 38, h, a)

    def low(p, x):                                                        # a lower block
        tower(p, x, y + 4, 19, 18, 28.5, a); tower(p, x + 2.4, y + 8, 10.5, 10, 31.8, a); tower(p, x - 1.8, y + 10, 4, 8, 23, a)
        windows(p, (x + 11.5, x + 17.7, 24.3, 25.4)); p.box(x + 7, x + 7.7, y + 11, y + 12, 31.8, 34, a)

    def tank(p, x):                                                       # the water tank
        p.cyl((x, y, -70), (x, y, 28), 8.3, a, 36); p.cyl((x, y, 28), (x, y, 31.5), 9.8, a, 36)
        p.cyl((x, y, 31.5), (x, y, 41), 9.2, a, 36); p.cyl((x, y, 41), (x, y, 43.2), 9.9, a, 36)
        p.cyl((x, y, 43.2), (x, y, 43.9), 5.0, a, 24)
        for z in (33.0, 34.6, 36.2, 37.8, 39.2):
            p.cyl((x, y, z), (x, y, z + 0.7), 9.32, "tower_win", 36)
        for t in range(-75, 76, 25):
            c, s = math.sin(math.radians(t)), -math.cos(math.radians(t))
            p.box(x + 9.4 * c - 0.55, x + 9.4 * c + 0.55, y + 9.4 * s, y + 9.4 * s + 1, 31.5, 41, a)
        p.tube(bend([(x - 9.6, y - 3, -60), (x - 9.6, y - 3, 21), (x - 7.4, y - 3, 21)], 1.2), 0.4, a, 8)
        p.tube(bend([(x + 9.3, y - 3, -60), (x + 9.3, y - 3, 25), (x + 7.4, y - 3, 25)], 1.2), 0.4, a, 8)

    def slim(p, x):
        tower(p, x, y, 14.5, 18, 35.5, a); tower(p, x - 2.8, y + 5, 4, 12, 31.5, a); tower(p, x + 2, y + 4, 5.5, 8, 37.2, a)
        windows(p, (x + 2.4, x + 7, 28.6, 29.7), (x + 3, x + 4.6, -2, 8)); p.box(x + 9.4, x + 9.75, y + 8, y + 8.35, 35.5, 44, a)
    with S.part("towers", line=0.8, cast=0) as p:
        pair(p, -13); low(p, 11); tank(p, 48); slim(p, 69)
        tower(p, 86, y + 8, 21, 20, 16, a); tower(p, 97, y + 12, 9, 14, 21, a)
        pair(p, 112); tank(p, 146); low(p, 160)
        slim(p, -42); low(p, -72); pair(p, 196); low(p, 220); slim(p, 248)
        tower(p, 180, y + 12, 9, 14, 12, a); tower(p, 27, y + 14, 9, 14, 9, a); tower(p, 32, y + 12, 7, 14, 2, a)
    with S.part("far towers", line=0.7, cast=0) as p:
        y2, b = 150, "tower_b"
        for x, w, h in ((-120, 30, 30), (-92, 20, 42), (-60, 16, 12), (-46, 40, 3), (-16, 26, 14), (12, 10, 34), (22, 14, 20), (36, 14, 5), (64, 28, 8), (78, 14, 27),
                        (92, 34, 1), (118, 22, 33), (140, 30, 14), (166, 24, 40), (190, 40, 18)):
            tower(p, x, y2 + (x % 7), w, 20, h, b, -110)
        for i in range(9):                                                # rooftops stepping down into the mist
            tower(p, 40 + 6 * i, y2 - 20 + i, 6, 10, -4 - 5 * ((i * 5) % 4), b, -110)


def lit_windows():
    """At dusk they light up one after another. By day they have the colour of the wall."""
    r = random.Random(8)
    with S.part("lit windows", line=0, cast=0, sun=0) as p:
        for x, y, w, top, k in ((-13, 92, 17, 36, 0.16), (11, 96, 19, 26.5, 0.2), (69, 92, 14.5, 33.5, 0.18), (86, 100, 21, 14, 0.2), (112, 92, 17, 36, 0.16), (160, 96, 19, 26.5, 0.2),
                                (-42, 92, 14.5, 33.5, 0.18), (-72, 96, 19, 26.5, 0.2), (196, 92, 17, 36, 0.16), (220, 96, 19, 26.5, 0.2), (248, 92, 14.5, 33.5, 0.18)):
            for i in range(int((w - 2) / 1.9)):
                for j in range(int((top + 12) / 2.7)):
                    if r.random() < k:
                        u, v = x + 1.5 + i * 1.9, top - 1.6 - j * 2.7
                        p.mark(rect(u, u + (2.7 if r.random() < 0.2 else 0.95), v, v + 1.25), y - 0.15, "far_eve_" + r.choice("abcdef"))


towers(); lit_windows()

if __name__ == "__main__":
    S.save()
