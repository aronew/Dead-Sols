"""The two halves of the red door in the train: places of their own, so the game can slide them apart behind the wall (Ride). x = 0 is the left edge of a half."""
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from place_kit import Place
from train_parts import BACK, DOOR, door_panes, leaf, pane


AT = BACK + 0.24                                           # it runs behind the wall, so far that not even its lines are seen through it
TUCK = 0.16                                                # shut, it still reaches so far behind the wall: from no side is there a slit beside it


def half(name, right):
    wide = (DOOR[1] - DOOR[0]) / 2
    S = Place(name, seed=5, palette="station")
    S.over_water()
    q = door_panes(0, wide, 1)[0]
    with S.part("leaf", sun=0, line=0.8, cast=0) as p:
        leaf(p, 0, wide, q, AT, "ride_door", "theatre_gold", right, TUCK)
    with S.part("rain on it", sun=0, line=0, cast=0) as p:
        pane(p, q, random.Random(12 + right), AT + 0.04)
    S.save()
