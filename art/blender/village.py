"""The haunted river village: a village on stilts under a tall pale moon. The river still shows the evening before everybody left.
REBUILD=1 art/place.sh village

Its grid is game/rooms/village_01.json (made by plan.py, see plan.md). x and height are the cells of the room: 0 is the boardwalk at the left
door, the river stands at -1.8 from the left end to the right one. This file has the head, the water and the calls; what is built stands in
  village_far.py    everything across the river, sky and mist, the boat, the tower that only the water shows
  village_front.py  the first picture, x -10 to 24.5
  village_under.py  the lower way: the lane under the arch, the stage, the washing stones, the mill landing, the wheel and the hoist
  village_masks.py  the gallery, the house of the masks, the white wall with the cloths
  village_roofs.py  the roofs, the supper room, the open storeys, the fallen roof
  village_road.py   the stones across the river, the second boat, the ramp, the red gate, and the people who are only in the water
with the tools of village_kit.py. What is not built yet stands as plain pieces cut out of the grid: PLAIN below.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from place_kit import ROOT, Place

import village_far
import village_front
import village_kit as K
import village_masks
import village_road
import village_roofs
import village_under

PARTS = (village_under, village_masks, village_roofs, village_road)

S = Place("village", seed=66, palette="village")
S.wide(96)
S.mirror(-34, 130, -2, 30, deep=36)
S.doors(None, 96, None)                                                     # the red gate is its own end on the right (own_gate in the room's file): no shadow of a wall there
S.pool(-90, 210, K.WATER, 92, calm=0.3)
S.says["city"] = 0                                                       # its own far bank stands in the place: no city behind it

PLAIN = [(24.0, 102.0, -30, 40)]                                          # x from, x to, height from, height to: bare ground, without the boxes under BUILT in the four files of PARTS


def plain():
    """The ground of the grid as bare pieces, so that the place can be walked while it is being built."""
    d = json.load(open(f"{ROOT}/game/rooms/village_01.json"))
    G, zero, wide = d["grid"], d["ground"], len(d["grid"][0])
    cell = lambda x, row: G[row][min(max(x, 0), wide - 1)]
    built = lambda x, row: any(a <= x < b and c <= zero - row - 1 and zero - row <= d for part in PARTS for a, b, c, d in part.BUILT)
    for n, (x0, x1, z0, z1) in enumerate(PLAIN):
        x0, x1 = int(x0), int(x1)
        done = set()
        inside = lambda x, row: x0 <= x < x1 and z0 <= zero - row - 1 and zero - row <= z1 and 0 <= row < len(G) and (x, row) not in done and not built(x, row)
        with S.part(f"plain ground {n}", floor=1) as p:
            for row in range(min(len(G), zero + 4)):
                for x in range(x0, x1):
                    if cell(x, row) != "#" or not inside(x, row):
                        continue
                    e = x
                    while e < x1 and cell(e, row) == "#" and inside(e, row):
                        e += 1
                    b = row
                    while b < zero + 4 and all(inside(q, b) and cell(q, b) == "#" for q in range(x, e)):
                        done.update((q, b) for q in range(x, e))
                        b += 1
                    top, low = zero - row, zero - b
                    p.box(x, e, -1.2, .6, max(low, -4), top, V + "block_a", skip="kb", top=V + "step")
            for row in range(min(len(G), zero + 3)):
                x = x0
                while x < x1:
                    s, e = cell(x, row), x + 1
                    if s in "><=(" and built(x, row):
                        x = e; continue
                    while e < x1 and cell(e, row) == s and not built(e, row):
                        e += 1
                    lo, hi = zero - row - 1, zero - row
                    if s in "><" and z0 <= lo and hi <= z1:
                        L = [(x, lo), (e, lo), (e if s == ">" else x, hi)]
                        p.extrude(L, "xz", -1.2, .6, V + "block_a", side=V + "step", back=False)
                    if s in "=(" and z0 <= lo and hi <= z1:
                        p.box(x, e, -1.2, .6, hi - .3, hi, V + "front", skip="k", top=V + "plank_a")
                    x = e


V = K.V
village_far.far(S)
village_front.front(S)
for part in PARTS:
    part.build(S)
plain()
S.save()
