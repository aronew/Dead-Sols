"""A plain place to try light one can see through (docs/rooms.md, "Light that stands in the air"), laid out like the harbour: a wet deck, open
water under it and behind it, dark towers, and one drawing of each kind. It is in no run. REBUILD=1 art/place.sh holo

Its grid is game/rooms/holo_01.json. x and height are the cells of the room, height 0 is the deck. The water stands at -2.
"""
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from place_kit import Place, rect

S = Place("holo", seed=3, palette="harbour")
S.wide(96)
S.mirror(-4, 100, -3, 22, deep=5.0)
S.doors(0, 96, 0)
WATER, F, BACK = -2.0, -1.5, 4.6
S.pool(-24, 120, WATER, 90)
R = random.Random(5)


def tower(name, x0, x1, y0, y1, z, mat, fog, lit=0.0, win="far_eve_a", step=(2.0, 2.6), size=(1.0, 0.7), foot=-2.4):
    """A box with some lit windows."""
    with S.part(name, fog=fog) as p:
        p.box(x0, x1, y0, y1, foot, z, mat)
        for i in range(int((x1 - x0 - 1) / step[0])):
            for k in range(int((z - foot - 2) / step[1])):
                if R.random() < lit:
                    a, b = x0 + 0.8 + i * step[0], z - 1.6 - k * step[1]
                    p.mark(rect(a, a + size[0], b - size[1], b), y0, win)


with S.part("deck", floor=1) as p:
    p.slab([(-9, F), (105, F), (105, BACK), (-9, BACK)], 0, 0.7, top="floor", side="edge", rim="edge")
    for x in range(-6, 104, 6):
        p.wire([(x, F + 0.12, 0.004), (x, BACK, 0.004)], 0.45)
with S.part("piles") as p:
    for x in range(-4, 104, 12):
        p.box(x, x + 1.1, 0.4, 1.5, -9, -0.7, "under", skip="t")
with S.part("rail behind") as p:
    p.railing(-9, 105, BACK - 0.25, 0, "rail", h=1.0)
with S.part("house on the deck") as p:                                     # hides a piece of the light behind it, in the wet floor too
    p.box(46, 50, 2.6, BACK - 0.6, 0, 4.6, "wall", top="roof")
    p.mark(rect(46.6, 47.7, 0, 2.3), 2.6, "shutter")
    p.mark(rect(48.2, 49.4, 1.1, 2.2), 2.6, "warm")
with S.part("promenade", fog=0.08) as p:
    p.box(-60, 170, 28, 33, -3, -1.1, "navy", top="edge")
    p.railing(-60, 170, 28.3, -1.1, "rail", h=1.1)
    for x in range(-56, 170, 9):
        p.box(x, x + 0.5, 28.4, 28.8, -1.1, 0.9, "frame")
        p.mark(rect(x + 0.06, x + 0.44, -0.6, 0.8), 28.4, "lamp")
# round house under the first crane
with S.part("round house", fog=0.10) as p:
    p.cyl((-9.7, 40, -2.4), (-9.7, 40, 6.0), 8.6, "tower_a", 40)
    p.cyl((-9.7, 40, 6.0), (-9.7, 40, 9.2), 11.2, "harbour_city_a", 44)
    p.cyl((-9.7, 40, 9.2), (-9.7, 40, 13.2), 7.6, "tower_a", 40)
tower("tower behind the crane", -24, 1, 56, 70, 46, "harbour_city_a_dark", 0.02, 0.05, "harbour_city_warm_b")
tower("slim tower", 4, 14, 60, 70, 24, "harbour_city_b", 0.02, 0.35, "harbour_city_win_c")
tower("tower with the sign", -1.5, 6.5, 44, 54, 33, "harbour_city_a", 0.0, 0.04, "harbour_city_warm_b")
tower("dark tower behind her", 17.5, 38.5, 60, 74, 50, "harbour_city_a_dark", 0.02, 0.03, "harbour_city_win_c")
tower("tower with the second sign", 46, 53, 50, 60, 42, "harbour_city_a", 0.0, 0.07, "harbour_city_warm_b")
tower("low house a", 14, 22, 37, 42, 0.6, "tower_a", 0.12, 0.3, "far_eve_e", (1.6, 1.5), (1.0, 0.35))
tower("low house b", 25, 33, 38, 42, -0.6, "tower_a", 0.14, 0.3, "far_eve_e", (1.6, 1.5), (1.0, 0.35))
tower("low house c", 38, 47, 37, 42, 0.2, "tower_a", 0.12, 0.4, "far_eve_b", (1.6, 1.5), (1.0, 0.35))
# round roof under the near crane
with S.part("round roof", fog=0.04) as p:
    p.cyl((58, 24, -2.4), (58, 24, 5.4), 4.2, "tower_a", 40)
    p.cyl((58, 24, 5.4), (58, 24, 6.5), 6.6, "navy", 44)
tower("tower behind the near crane", 50, 72, 60, 72, 44, "harbour_city_a_dark", 0.02, 0.05, "harbour_city_win_c")
# roofs under the tiger, towers behind it
for i, (x0, x1, z) in enumerate(((68, 80, 9.2), (80.5, 92, 12.0), (92, 99, 10.4), (99.5, 112, 12.6), (112, 126, 11.2))):
    tower(f"roof {i}", x0, x1, 42, 45, z, "harbour_city_a_dark" if i % 2 else "harbour_city_a", 0.0, 0.10, "harbour_city_warm_b")
for i, (x0, x1, z) in enumerate(((74, 84, 30), (86, 97, 24), (100, 112, 38), (114, 126, 27))):
    tower(f"tower behind the tiger {i}", x0, x1, 60, 70, z, "harbour_city_a" if i % 2 else "harbour_city_b_dark", 0.02, 0.05, "harbour_city_win_c")

S.hologram("woman", "woman", 30.65, 46, -2.8, 30.1, "coral")
S.hologram("crane", "crane", -9.6, 40, 14.0, 9.5, "cyan", seen_from=11.55)
S.hologram("near crane", "crane", 58, 24, 7.6, 7.2, "cyan", seen_from=48.8)
S.hologram("tiger", "tiger", 100.4, 46, 10.6, 15.0, "green")
S.hologram("globe", "globe", 76, 52, 18, 13, "amber", fog=0.05)
S.hologram("ring in front", "kai", 69, -3.0, 0.3, 4.6, "coral", front=True)
S.hologram("small crane that travels", "crane", -20, 34, 24, 2.2, "cyan", goes=[120, -8, 60, 6, 12], rings=False, column=False)
S.figure("sign 1", "rain_moon", 2.4, 43.6, 14.0, 12.5, rows={"deep": "frame", "mid": "wall", "light": "lamp", "line": "ink"}, reads=1)
S.figure("sign 2", "sea_city", 48.2, 49.6, 12.0, 13.0, rows={"deep": "tower_c", "mid": "neon_a", "light": "far_eve_a", "line": "neon_a"}, reads=1)
S.figure("poster", "android_small", 48.6, 2.58, 2.5, 1.7, rows={"deep": "wall_drip", "mid": "lamp", "light": "sign", "line": "warm"})
S.figure("walker", "umbrella_woman", -4, 3.3, 0, 2.0, rows={"deep": "ink", "mid": "rail", "light": "sign", "line": "frame"}, goes=[60, 0, 48, 5, 10])
S.figure("he who waits", "umbrella_man_waits", 64, 3.6, 0, 2.1, rows={"deep": "ink", "mid": "rail", "light": "sign", "line": "frame"})
for i, (x, way) in enumerate(((-20, 40), (10, 50), (62, -52), (90, -40))):
    S.figure(f"far walker {i}", "umbrella_man_far" if i % 2 else "umbrella_woman_far", x, 28.9, -1.1, 2.1, rows={"deep": "ink", "mid": "navy", "light": "rail", "line": "ink"}, fog=0.06, goes=[way, 0, 46, 3, 11 * i])
S.figure("doll", "woman", 52.6, 2.6, 0, 1.7, rows={"dark": "ink", "deep": "wall_drip", "mid": "warm", "light": "sign", "line": "lamp"})
S.figure("steam", "steam", 49.4, 2.4, 4.7, 2.4, rows={"deep": "harbour_city_mist_c", "mid": "harbour_city_mist_b", "light": "harbour_city_mist_a", "line": "harbour_city_mist_a"})
with S.part("ferry", goes=[-130, 0, 70, 5, 40], fog=0.06) as p:
    p.box(84, 96, 22, 25, -2.2, -0.6, "edge", top="floor")
    p.box(86, 94, 22.4, 24.6, -0.6, 0.8, "wall", top="roof")
    for x in range(87, 94, 2):
        p.mark(rect(x, x + 1.2, -0.3, 0.5), 22.4, "warm")

if __name__ == "__main__":
    S.save()
