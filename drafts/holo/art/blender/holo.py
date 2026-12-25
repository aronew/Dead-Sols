"""A plain place to try light one can see through (docs/rooms.md, "Light that stands in the air"): a wet deck over a harbour basin, open water
beside and behind it, dark towers, and one drawing of each kind. It is in no run. REBUILD=1 art/place.sh holo

Its grid is game/rooms/holo_01.json. x and height are the cells of the room, height 0 is the deck. The water stands at -1.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from place_kit import Place, rect

S = Place("holo", seed=3, palette="station")
S.wide(72)
S.mirror(-4, 76, -3, 22, deep=5.0)
S.doors(0, 72, 0)
WATER, F, BACK = -1.0, -1.5, 4.6
S.pool(42, 60, WATER, 70)

with S.part("deck", floor=1) as p:
    p.slab([(-9, F), (42, F), (42, BACK), (-9, BACK)], 0, 0.7, top="floor", side="edge", rim="edge")
    p.slab([(60, F), (81, F), (81, BACK), (60, BACK)], 0, 0.7, top="floor", side="edge", rim="edge")
    for x in range(-6, 42, 6):
        p.wire([(x, F + 0.12, 0.004), (x, BACK, 0.004)], 0.45)
with S.part("quay") as p:
    p.box(-9, 41.8, F + 0.25, BACK - 0.2, -14, -0.7, "under", skip="t")
    p.box(60.2, 81, F + 0.25, BACK - 0.2, -14, -0.7, "under", skip="t")
with S.part("rail behind") as p:
    p.railing(-9, 41.8, BACK - 0.25, 0, "rail", h=1.1)
    p.railing(60.2, 81, BACK - 0.25, 0, "rail", h=1.1)
with S.part("house on the deck") as p:                                     # hides a piece of the light behind it, in the wet floor too
    p.box(23, 27, 2.4, BACK - 0.6, 0, 5.4, "wall", top="roof")
    p.mark(rect(23.6, 24.9, 0, 2.3), 2.4, "shutter")
    p.mark(rect(25.3, 26.5, 1.1, 2.2), 2.4, "warm")
with S.part("dark tower", fog=0.10) as p:
    p.box(30, 47, 52, 62, -1, 44, "tower_a")
    for i in range(9):
        for k in range(4):
            if (i * 7 + k * 5) % 4 == 0:
                p.mark(rect(31.5 + k * 4, 33.6 + k * 4, 5 + i * 4, 6.1 + i * 4), 52, "far_eve_a")
with S.part("far towers", fog=0.30) as p:
    for x0, x1, h in ((-46, -34, 30), (-27, -18, 20), (-14, -4, 34), (9, 18, 25), (58, 70, 38), (76, 90, 27), (96, 110, 35)):
        p.box(x0, x1, 63, 71, -1, h, "tower_a")
with S.part("pile") as p:                                                  # nearer than all light, in the water
    p.cyl((51.5, 9, -3), (51.5, 9, 3.4), 0.45, "rail", 14)

S.hologram("robe", "try_robe", 2, 46, 0, 26, "coral")
S.hologram("crane", "try_crane", 38, 44, 10, 13, "cyan")
S.hologram("ring", "kai", 74, 50, 13, 17, "amber", fog=0.05)
S.hologram("ring in front", "kai", 33, -3.0, 0.3, 4.6, "coral", front=True)
S.hologram("small crane that travels", "try_crane", -20, 30, 21, 3.0, "green", goes=[90, 4, 45, 6, 12])
S.figure("shop sign", "rain_moon", 27.2, 51.0, 14, 13, rows={"deep": "frame", "mid": "wall", "light": "lamp", "line": "ink"}, reads=1)
S.figure("poster", "kai", 24.2, 2.38, 2.7, 1.9, rows={"mid": "wall_drip", "light": "lamp", "line": "warm"}, reads=1)
S.figure("walker", "try_walker", -4, 3.3, 0, 2.1, rows={"deep": "ink", "mid": "rail", "light": "lamp", "line": "frame"}, goes=[48, 0, 34, 5, 6])
S.figure("walker who waits", "try_walker", 16, 3.6, 0, 2.0, rows={"deep": "frame", "mid": "wall", "light": "lamp", "line": "ink"})
with S.part("ferry", goes=[-110, 0, 60, 5, 20], fog=0.12) as p:
    p.box(80, 94, 26, 29, -1, 1.4, "edge", top="floor")
    p.box(82, 91, 26.4, 28.6, 1.4, 3.2, "wall", top="roof")
    for x in range(83, 91, 2):
        p.mark(rect(x, x + 1.2, 1.9, 2.8), 26.4, "warm")

if __name__ == "__main__":
    S.save()
