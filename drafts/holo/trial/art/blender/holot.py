"""Two more plain places to try the light of the white towers and of the old town: see holo.py."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from place_kit import Place, rect

NAME = globals().get("NAME", "holot")
AREA = {"holot": "towers", "holoo": "oldtown"}[NAME]
S = Place(NAME, seed=3, palette=AREA)
S.wide(48)
S.mirror(-4, 52, -3, 22, deep=5.0)
S.doors(0, 48, 0)
with S.part("deck", floor=1) as p:
    p.slab([(-9, -1.5), (57, -1.5), (57, 4.6), (-9, 4.6)], 0, 0.7, top="floor", side="edge", rim="edge")
    for x in range(-6, 56, 6):
        p.wire([(x, -1.38, 0.004), (x, 4.6, 0.004)], 0.45)
with S.part("under it") as p:
    p.box(-9, 57, 0.4, 4.0, -9, -0.7, "under")
with S.part("rail behind") as p:
    p.railing(-9, 57, 4.35, 0, "rail", h=1.0)


def block(name, x0, x1, y0, y1, z, mat, fog):
    with S.part(name, fog=fog) as p:
        p.box(x0, x1, y0, y1, -12, z, mat, top="roof")


if AREA == "towers":
    block("tower left", -8, 6, 44, 54, 40, "wall", 0.25)
    block("tower right", 38, 48, 50, 60, 30, "wall", 0.30)
    block("low house", 10, 36, 40, 46, 3.0, "wall", 0.20)
    S.hologram("globe", "globe", 24.7, 60, 16.5, 16.7, "amber")
    S.hologram("crane", "crane", 13.0, 34, 4.0, 7.5, "cyan", seen_from=11.55)
    S.hologram("sign", "kai", 33.0, 40, 5.0, 6.0, "cyan", reads=1)
else:
    block("house left", -20, 10, 38, 44, 10.8, "wall", 0.14)
    block("house middle", 12, 30, 40, 45, 12.2, "wall", 0.10)
    block("house right", 31, 56, 40, 45, 13.0, "wall", 0.14)
    block("tower behind", 14, 24, 60, 70, 34, "far_a", 0.25)
    block("tower behind 2", 36, 50, 60, 70, 28, "far_a", 0.25)
    S.hologram("tiger", "tiger", 28.5, 46, 11.0, 15.4, "green")
    S.hologram("sign", "kai", -6.0, 30, 11.6, 7.2, "amber", reads=1)
if __name__ == "__main__":
    S.save()
