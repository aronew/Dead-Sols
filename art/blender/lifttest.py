"""A plain room to try the lifts of the game: a hall, a deck over it, and a lift between them. REBUILD=1 art/place.sh lifttest

Its grid is game/rooms/lifttest_01.json. x and height are the cells of the room, height 0 is the floor of the hall. It is in no run.
What a lift needs: its cabin in one part with lift=0, built where it stands at its lower floor, and the ground below it, which shows
while it is up. Everything that stands still, such as the shaft and its rails, belongs into other parts.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from place_kit import RIM, Place, rect

S = Place("lifttest", seed=5, palette="station")
S.wide(40)
S.mirror(-4, 44, -3, 16, deep=9.0)
S.doors(0, 40, 8)
S.dry(-6, 29, 7.0, -8, 12)
F, BACK = -1.5, 9.0
X0, X1, TOP = 25, 29, 8                                                    # the shaft, and how high the lift goes

with S.part("hall floor", floor=1) as p:
    p.ground([(-7, 0), (X1, 0)], F, BACK, top="hall_floor")
with S.part("below") as p:
    p.below([(-7, 0), (47, 0)], F + 0.2, BACK, -12, "under")
with S.part("deck", floor=1) as p:
    p.slab([(-7, F), (X0, F), (X0, BACK), (-7, BACK)], TOP, 1.0, top="asphalt", rim="hall_post")
with S.part("street", floor=1) as p:                                       # behind the shaft it goes on at the same height
    p.ground([(X1, TOP), (47, TOP)], F, BACK, top="asphalt", rim="hall_post", ends="a")
with S.part("under the street") as p:
    p.box(X1, 47, F + 0.1, BACK, -0.8, TOP - 0.8, "hall_dark", skip="t")
with S.part("back wall") as p:
    p.box(-7, X0, BACK, BACK + 0.4, 0, TOP - 1, "hall_wall")
    for x in (3, 10, 17):
        p.box(x - 0.4, x + 0.4, 5.0, 5.8, 0, TOP - 1, "hall_post")
with S.part("shaft") as p:
    p.box(X0, X1, 3.4, 3.8, 0, TOP + 4.6, "hall_dark")                     # its back, and the two rails the cabin runs on
    for x in (X0 + 0.35, X1 - 0.6):
        p.box(x, x + 0.25, 3.1, 3.4, 0, TOP + 4.4, "rail")
    p.box(X0 - 0.3, X1 + 0.3, 2.6, 4.0, TOP + 4.6, TOP + 5.2, "hall_cab")
with S.part("lift", lift=0) as p:
    p.slab([(X0 + 0.06, F), (X1 - 0.06, F), (X1 - 0.06, 2.6), (X0 + 0.06, 2.6)], 0, 0.36, top="hall_floor", side="hall_red", rim="hall_post")
    p.box(X0 + 0.1, X1 - 0.1, 2.6, 2.8, -0.36, 3.6, "hall_cab")
    p.mark(rect(X0 + 0.5, X1 - 0.5, 1.2, 3.1), 2.6, "hall_wall")
    p.box(X0 + 0.1, X1 - 0.1, 0.6, 2.6, 3.6, 3.8, "hall_cab", bottom="lamp")
    p.mark([(X0 + 0.5, 0), (X1 - 0.5, 0), (X1 - 1.1, 3.6), (X0 + 1.1, 3.6)], 2.6, "hall_cone", 0.03)
for w, s in ((1, 1), (2, -1)):
    with S.part(f"arrow {w}", when=w) as p:
        c = 21.6
        p.mark([(c - 0.7, 3.0), (c, 4.2), (c + 0.7, 3.0)] if s > 0 else [(c - 0.7, 4.2), (c + 0.7, 4.2), (c, 3.0)], BACK, "hall_red", 0.02)

if __name__ == "__main__":
    S.save()
