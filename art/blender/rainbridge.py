"""The rain bridge, second place of the river village: a long covered bridge on red arches. She crosses it over its roofs, comes back through its street of shut stalls
and goes on under its arches from pier to pier. Its market is still open, but only in the water.
art/place.sh rainbridge

The grid is game/rooms/rainbridge_01.json (made by plan.py, see plan.md). x and height are the cells of the room: 0 is the top of the piers, the river stands at -1.8.
  rainbridge_far.py     the valley, the moon, the houses in the mist
  rainbridge_under.py   the lower way: arches, piers, stones, the timber over them
  rainbridge_water.py   what only the water shows: the open market and its crowd (drawn by art/ink/rainbridge_people.py, run once with python3)
  rainbridge_street.py  the street of shut stalls, the hall of umbrellas, the hatch and the barge
  rainbridge_trades.py  the boards of the seven trades, for the stalls above and for those in the water
  rainbridge_roofs.py   the gate house, the roofs, the tower
  rainbridge_ends.py    the high bank, the landing with the boat that is a lift, the low bank
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from place_kit import Place

import rainbridge_ends
import rainbridge_far
import rainbridge_roofs
import rainbridge_street
import rainbridge_under
import rainbridge_water
import village_kit as K

S = Place("rainbridge", seed=77, palette="village")
S.wide(98)
S.mirror(-34, 130, -2, 30, deep=36)
S.doors(13, 98, 9)
S.pool(-90, 210, K.WATER, 92, calm=0.3)
S.says["city"] = 0                                                         # its own far bank stands in the place: no city behind it
rainbridge_far.far(S)
rainbridge_under.build(S)
rainbridge_water.build(S)
rainbridge_street.build(S)
rainbridge_roofs.build(S)
rainbridge_ends.build(S)
S.dry(10, 28, 20.2, -2, 5)
S.dry(28, 82, 14.0, -2, 3.4)
S.dry(41, 57, 9.0, -1.2, 5.4)
S.dry(18, 86, 8.0, -1.2, 5.4)
S.save()
