"""The parking tower: what all its pieces share. A machine stacks cars left and right of a shaft, and a platform goes up between them.

The tower is made of storeys, six cells high each, that the game puts above each other: park_foot, park_a, park_b, park_c, park_side,
park_both, park_top, and park_lift, the platform. Every piece is a small file of its own and is also used turned round, so:
  - x 0 to 22; left bay 2 to 8, shaft 8 to 14, right bay 14 to 20. Whatever runs through the tower stands equally far from both sides
  - a piece draws from z = -1 to 5. What runs through goes exactly from there to there. Its floor is z = 0
  - s is a side everywhere: 0 the left one, 1 the right one. sx() and mx() say where something of the left side lies on the right one
Tones: near-black steel in front, one dark flat wall behind, and between them the cars, which are all the colour there is.
By night the cars are dark, and every storey has one lamp that lays its light on one of them.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cars
from mathutils import Matrix, Vector
from place_kit import GATE, RIM, circle, rect, rounded

WIDE, LOW, HIGH = 22.0, -1.0, 5.0
L, R = 8.0, 14.0                                                           # the shaft
F = -1.5                                                                   # the front of all floors
RAIL, RAIL0, RAIL1 = 0.34, -1.40, -0.90                                    # the rails along the shaft: how wide, from which depth to which
CAR, MID = -0.90, 4.95                                                     # the side of the parked cars that one sees, and their middle
ROW = 3.3                                                                  # the second row
BACK = 6.5                                                                 # the wall behind
PIER = GATE["half"], 3.6                                                   # where the pier with the door ends, and how far its end hides the front of a floor
SUN = 0.80 / 0.92                                                          # how far to the right a ray of light comes from, for every cell of height
STEEL, WALL = "park_steel", "hall_dark"


def sx(s, a, b):
    """From x to x on the left side, or the same on the right one."""
    return (a, b) if s == 0 else (WIDE - b, WIDE - a)


def mx(s, x):
    return x if s == 0 else WIDE - x


def cut(q, x0, x1, z0, z1):
    """What of a convex shape lies inside a rectangle."""
    return within(q, rect(x0, x1, z0, z1))


def within(q, c):
    """What of a shape lies inside a convex one, whose corners run anticlockwise. Both are seen from the front. The corners of q are
    (x, z), or (x, y, z) for a face somewhere in the room."""
    for (ax, az), (bx, bz) in zip(c, c[1:] + c[:1]):
        side, out = [(bx - ax) * (v[-1] - az) - (bz - az) * (v[0] - ax) for v in q], []
        for i, a in enumerate(q):
            b, u, v = q[(i + 1) % len(q)], side[i], side[(i + 1) % len(q)]
            if u >= 0:
                out.append(a)
            if u * v < 0:
                out.append(tuple(m + (n - m) * u / (u - v) for m, n in zip(a, b)))
        q = out
    return q


def both_ways(S, name, draw, **how):
    """Light comes from the right, also where the piece is turned round. So whatever is slanted by the light is made twice.
    draw(part, at): at says where an x of the picture lies in the piece."""
    for when, at in ((1, lambda x: x), (2, lambda x: WIDE - x)):
        with S.part(f"{name} {when}", when=when, **{**dict(sun=0, cast=0), **how}) as p:
            draw(p, at)


def hush(p, test):
    """Edges get no line if the test, which sees their two ends, says so."""
    p.wires += [(i, j, cars.QUIET) for q in p.f for i, j in zip(q, q[1:] + q[:1]) if test(p.v[i], p.v[j])]


def bar(p, q, w, y0, y1, mat):
    """A straight bar in the plane of the picture."""
    (a, b), (c, d) = q
    n = math.dist((a, b), (c, d))
    u, v = -(d - b) / n * w / 2, (c - a) / n * w / 2
    p.extrude([(a + u, b + v), (a - u, b - v), (c - u, d - v), (c + u, d + v)], "xz", y0, y1, mat)


# ================================================================== what runs through the whole tower
def rails(S, low=LOW, high=HIGH):
    """Two strong rails, one at each side of the shaft. They say that the racks behind them are closed."""
    with S.part("rails", sun=0) as p:
        for s in (0, 1):
            a, b = sx(s, L - RAIL, L)
            p.box(a, b, RAIL0, RAIL1, low, high, STEEL, skip="tb")
            z = LOW + 0.9
            while z < high - 0.3:                                          # bolts, two and two
                for k in (0, 0.26) if z > low else ():
                    p.mark(circle((a + b) / 2, z + k, 0.045, 8), RAIL0, "ink", 0.01)
                z += 1.5
            c, d = sx(s, L - RAIL + 0.03, L - RAIL + 0.25)                 # the post behind, on which the pallets lie
            p.box(c, d, 2.35, 2.60, low, high, STEEL, skip="tbk")
    with S.part("light on the rails", sun=0, line=0) as p:
        for s in (0, 1):
            p.mark(rect(*sx(s, L - 0.07, L - 0.012), low, high), RAIL0, "navy_edge", 0.008)


def cables(S, low=LOW, high=HIGH):
    """The platform hangs on them."""
    with S.part("cables", sun=0) as p:
        for s in (0, 1):
            for x in (L + 0.50, L + 0.62):
                p.box(mx(s, x) - 0.022, mx(s, x) + 0.022, 2.18, 2.22, low, high, "cable", skip="tbk")
        hush(p, lambda a, b: a[2] == b[2])                                 # nothing shows where the next storey goes on


def back_wall(S, low=LOW, high=HIGH):
    """Dark and flat. A ledge at the foot of every storey hides where one piece ends and the next one begins."""
    with S.part("wall behind", sun=0, line=0.6) as p:
        p.box(-5, 27, BACK, BACK + 0.2, low, high, WALL, skip="klrtb"); p.box(-5, 27, BACK - 0.35, BACK, low, low + 0.30, WALL, skip="klr")


def daylight(S, x=8.2, w=2.5, low=LOW + 0.30, high=HIGH):
    """A hard-edged band of cool light that falls down the shaft. x: its left end at the foot."""
    q = cut([(x, low), (x + w, low), (x + w + SUN * (high - low), high), (x + SUN * (high - low), high)], 5.0, 17.0, low, high)
    both_ways(S, "daylight", lambda p, at: p.mark([(at(a), b) for a, b in q], BACK, "park_day", 0.03))


def drops_only(S, *still):
    """For a piece on which it rains: water falls off its edges in single drops, never as a thread that hangs before the racks below.
    still: (from x, to x, from z, to z), there nothing drips at all."""
    S.says["spouts"] = [[11.0, 0.0, -60.0]]                                # with a spout there are no threads anywhere else, and this one is never seen
    S.says["still"] = [[10.0, 12.0, -61.0, -59.0]] + [list(q) for q in still]


def floor_plan(s, x0, back):
    """The outline of a floor that ends at the shaft. The rail stands in a notch of it. The back of the notch is a hair out of line, or it
    would get the pale rim that only the front has."""
    return [(mx(s, x), y) for x, y in ((x0, F), (L - RAIL - 0.03, F), (L - RAIL - 0.03, RAIL1 + 0.03), (L, RAIL1 + 0.032), (L, back), (x0, back))]


def rim_again(S, name, *bits, sun=0):
    """The front of a floor is drawn as if it lay as deep as she does, so that her feet are seen before it. So everything beside it that is
    nearer to us than that is drawn over it: the end of a pier, the wall of a pit. Along these bits, from x to x, the pale rim is made a second
    time, as an ordinary thing. Its ends are cut like those of the rim itself where a bit is given as (x, x, "l") or "r"."""
    with S.part(name, sun=sun, cast=0) as p:
        for a, b, *end in bits:
            p.face(p.pts([(a, F - 0.003, -RIM), (b, F - 0.003, -RIM), (b - RIM * ("r" in end), F + RIM - 0.003, 0.003), (a + RIM * ("l" in end), F + RIM - 0.003, 0.003)]), "lip")
        hush(p, lambda q, r: q[0] == r[0])


# ================================================================== a rack: two cars above each other
SHOE, SHOE_MAT = (2.27, 2.55), "flange"                                 # from the wall between the places to there: whatever it holds ends in a plate


def shoe(p, s, z0, z1, y=-1.27, back=-0.55):
    """What a beam or a pallet rests in at the outer wall: a steel plate with two bolts. The wall itself is another piece, so the plate brings
    the line along that closes the beam there."""
    a, b = sx(s, *SHOE)
    p.box(a, b, y, back, z0, z1, SHOE_MAT)
    for z in (z0 + 0.13, z1 - 0.13):
        p.mark(circle((a + b) / 2, z, 0.045, 8), y, "ink", 0.01)


def girder(S, s, name="girder", top=-0.02, under_floor=False):
    """The beam a storey stands on, and the dark ceiling of the one below. under_floor: a floor lies on it. Then it has no top, for that
    would be seen through the front of the floor."""
    a, b = sx(s, 0.0, L - RAIL + 0.02)
    with S.part(f"{name} {s}", sun=0) as p:
        q = [(-1.20, LOW), (-1.20, LOW + 0.13), (-1.04, LOW + 0.13), (-1.04, top - 0.13), (-1.20, top - 0.13), (-1.20, top), (BACK, top), (BACK, LOW)]
        p.extrude(q, "yz", a, b, STEEL, sides=[None] * 5 + ["" if under_floor else None, "", None])
        shoe(p, s, LOW + 0.015, -0.36 if under_floor else 0.17)


def tray(S, s, z, bracket=True, under=False):
    """A thin dark pallet with a car on it. under: it lies right on the girder of the storey."""
    a, b = sx(s, 0.0, L - RAIL + 0.02)
    with S.part(f"pallet {s} {z}", sun=0) as p:
        p.box(a, b, -1.14, 1.20, z - 0.15, z - 0.01, STEEL); p.box(a, b, -1.18, -1.10, z - 0.17, z + 0.07, STEEL)
        if bracket:                                                        # it lies on a bracket at the rail
            c, e = mx(s, L - RAIL - 0.55), mx(s, L - RAIL)
            p.extrude([(c, z - 0.17), (e, z - 0.17), (e, z - 0.62)], "xz", -1.12, -1.02, STEEL)
        if z or not under:                                                 # on the ground floor of a storey the shoe of the girder holds it as well
            shoe(p, s, z - 0.36, z + 0.17)


BODIES = dict(saloon=(2.2, 1.72, 5.0, 0.87), estate=(2.2, 1.68, 5.0, 0.87), kei=(1.9, 1.85, 4.5, 0.84), van=(2.0, 2.30, 4.7, 0.92))     # wide, high, long, and how large


def car(p, s, z, body, paint, way=1, shift=0.0, upper=None, y=CAR):
    """One parked car, seen from the side, about 4.3 long and 1.5 high. way: 1 its nose points to the right. shift: nearer to the shaft."""
    W, H, long, k = BODIES[body]
    at = Matrix.Translation((mx(s, MID + shift), y, z)) @ Matrix.Scale(k, 4) @ (Matrix.Identity(4) if way > 0 else Matrix.Translation((0, W, 0)) @ Matrix.Rotation(math.pi, 4, "Z"))
    seen = ("rn" if s == 0 else "rt") if way > 0 else ("lt" if s == 0 else "ln")
    T, N = -long / 2, long / 2
    with cars.Car(p, at, W, paint, seen, seen) as c:
        if body == "saloon":
            cars.saloon(c, T, N, T + long * 0.29, T + long * 0.61, H)
        elif body == "estate":
            cars.estate(c, T, N, H)
        elif body == "kei":
            cars.kei(c, T, N, H, False, upper)
        else:
            cars.onebox(c, T, N, H, 1.28, 0.02, 0.30, upper, None, True, False, 0.40)


def shine(p, on, cone):
    """Lays the light of a lamp on what is already drawn. on: pairs of a part and of those of its materials that take the light: glass and
    tyres stay dark. Only what looks at us or upwards gets any. All faces move by the same little bit, so no gaps show between them."""
    lift = Vector((0.0, -0.02, 0.012))
    for q, mats in on:
        for f, mat in zip(q.f, q.mat):
            v = [Vector(q.v[i]) for i in f]
            n = sum(((a - v[0]).cross(b - v[0]) for a, b in zip(v[1:], v[2:])), Vector()).normalized()
            if mat in mats and n.dot(lift) > 0.004:
                v = within([tuple(a + lift) for a in v], cone)
                if len(v) > 2:
                    p.poly(v, "park_warm")


def rack(S, s, low, high, lamp_on=False):
    """A closed bay with its two cars. low, high: what car() wants to know about each. lamp_on: with the lamp of this storey."""
    girder(S, s)
    for z, q in ((0, low), (3, high)):
        tray(S, s, z, under=True)
        with S.part(f"car {s} {z}", sun=0) as p:
            car(p, s, z, **q)
        if lamp_on and z == 0:
            lamp(S, s, [(p, (q["paint"], q.get("upper"), cars.CHROME))])


def lamp(S, s, on, x=6.55, z=2.52):
    """The lamp of a storey: small, on the side of the rail, under the upper pallet. on: what its light falls on, see shine()."""
    a = lambda q: [(mx(s, u), v) for u, v in q]
    c = mx(s, x)
    with S.part(f"lamp {s}", sun=0) as p:
        p.box(c - 0.34, c + 0.34, -1.10, -0.80, z + 0.12, z + 0.31, STEEL); p.box(c - 0.28, c + 0.28, -1.07, -0.83, z, z + 0.12, "lamp")
    cone = a([(x - 0.28, z), (3.7, 0.0), (L - RAIL, 0.0), (L - RAIL, 1.55), (x + 0.28, z)])
    cone = cone if s == 0 else cone[::-1]
    with S.part(f"light in the air {s}", sun=0, cast=0) as p:
        p.mark(cone, -1.09, "hall_cone", 0.0)
    with S.part(f"light on the car {s}", sun=0, cast=0) as p:
        shine(p, on, cone)


# ================================================================== what stands behind, in shadow
SHAPES = dict(                                                             # side views, 4.4 long, nose to the right: body, window, and the wheels
    saloon=([(-2.18, 0.30), (-2.22, 0.80), (-1.55, 0.93), (-1.02, 1.44), (-0.85, 1.50), (0.25, 1.50), (0.45, 1.44), (1.08, 0.95), (2.10, 0.82), (2.20, 0.44), (2.14, 0.30)],
            [(-1.24, 0.96), (-0.86, 1.36), (0.32, 1.36), (0.84, 0.96)], (-1.32, 1.36)),
    kei=([(-1.90, 0.30), (-1.94, 0.90), (-1.68, 1.46), (-1.50, 1.54), (0.55, 1.54), (0.72, 1.46), (1.22, 0.96), (1.86, 0.84), (1.94, 0.44), (1.88, 0.30)],
         [(-1.62, 0.96), (-1.42, 1.40), (0.54, 1.40), (0.94, 0.96)], (-1.18, 1.18)),
    van=([(-2.04, 0.30), (-2.08, 1.90), (-1.92, 2.04), (1.40, 2.04), (1.60, 1.94), (2.00, 1.16), (2.08, 0.50), (2.02, 0.30)],
         [(-1.80, 1.16), (-1.80, 1.82), (1.36, 1.82), (1.70, 1.16)], (-1.28, 1.24)))


def second_row(S, s, low, high):
    """Flat shapes of cars in the dark. low, high: (kind, way, x as on the left side) of the cars at z 0 and 3."""
    a, b = sx(s, 1.0, L - 0.1)
    with S.part(f"second row {s}", sun=0, cast=0, fog=0.10, line=0.5) as p:
        for z, (kind, way, x) in ((0, low), (3, high)):
            p.box(a, b, ROW - 0.06, 5.2, z - 0.15, z - 0.01, "deck_low", skip="klr")
            body, window, wheels = SHAPES[kind]
            at = lambda q: [(mx(s, x) + way * u, z + v) for u, v in q]
            p.mark(at(body), ROW, "deck", 0.0); p.mark(at(window), ROW, "deck_low", 0.03)
            for u in wheels:
                p.mark(circle(mx(s, x) + way * u, z + 0.33, 0.33, 14), ROW, "deck_low", 0.03)


def noses(S, z=1.35, xs=(8.55, 13.45)):
    """Behind the shaft two more cars look out, half a storey higher than the floors beside it, so nobody takes their pallets for a floor."""
    y = 4.6
    with S.part("noses", sun=0, cast=0, fog=0.06, line=0.55) as p:
        for x in xs:
            at = lambda q: [(x + u, z + v) for u, v in q]
            p.box(x - 1.25, x + 1.25, 4.4, 6.4, z - 0.16, z, "under", skip="k")
            for u in (-0.72, 0.72):
                p.mark(at(rect(u - 0.16, u + 0.16, 0.0, 0.5)), y, "under", 0.0)
            p.mark(at([(-0.98, 0.26), (0.98, 0.26), (1.00, 0.80), (0.92, 0.94), (-0.92, 0.94), (-1.00, 0.80)]), y, "deck", 0.02)
            p.mark(at([(-0.86, 0.94), (0.86, 0.94), (0.66, 1.44), (0.56, 1.50), (-0.56, 1.50), (-0.66, 1.44)]), y, "deck", 0.02)
            p.mark(at([(-0.72, 0.98), (0.72, 0.98), (0.56, 1.38), (-0.56, 1.38)]), y, "deck_low", 0.05)
            p.mark(at(rounded(-0.84, 0.84, 0.56, 0.78, 0.06, 2)), y, "under", 0.05)
            for u in (-0.66, 0.66):
                p.mark(at(circle(u, 0.67, 0.10, 12)), y, "unit", 0.08)


# ================================================================== the open bays
def gallery(S, s, wall_y=3.2, lamp=3.05, wide=1.5):
    """A pallet has been taken out here: a steel walkway with a pale rim, and a dark wall behind it.
    lamp: how high the lamp hangs on the wall, over 4 where a capsule stands under it (art/blender/capsule.py, its middle is x 5).
    wide: how far its light spreads to either side."""
    with S.part(f"walkway {s}", sun=0, floor=1) as p:
        p.slab(floor_plan(s, 0.0, wall_y), 0, 0.34, top="deck", side=STEEL, lip="lip", rim="edge")
        hush(p, lambda a, b: a[0] == b[0] == mx(s, L) and max(a[2], b[2]) < -0.3)      # or it shines through the rim of the platform beside it
    rim_again(S, f"rim of the walkway {s}", sx(s, *PIER))
    girder(S, s, "girder under the walkway", -0.33, True)
    with S.part(f"mark at the edge {s}", sun=0) as p:
        stripes(p, *sx(s, L - RAIL - 1.6, L - RAIL - 0.05), -0.32, -RIM - 0.02, F, 4)
    with S.part(f"wall of the walkway {s}", sun=0) as p:
        c, d = sx(s, 0.0, L - 0.32)
        p.box(c, d, wall_y, wall_y + 0.2, 0, HIGH, WALL, skip="tb"); p.box(c, d, wall_y - 0.06, wall_y, 0, 0.30, STEEL, skip="kb")
    x, z = mx(s, 4.95), lamp                                               # the dim warm lamp beside the door: this is what one sees of the opening from far below
    with S.part(f"lamp at the door {s}", sun=0) as p:
        p.box(x - 0.42, x + 0.42, wall_y - 0.34, wall_y, z + 0.14, z + 0.24, STEEL); p.box(x - 0.34, x + 0.34, wall_y - 0.28, wall_y - 0.02, z, z + 0.14, "lamp")
    with S.part(f"its light {s}", sun=0, cast=0) as p:
        p.mark([(x + wide * i / 12, z - (z - 0.31) * (i / 12) ** 2) for i in range(12, -13, -1)], wall_y, "park_warm", 0.03)
        p.poly([(x + (wide + 0.1) * math.cos(math.tau * i / 28), 1.85 + 1.15 * math.sin(math.tau * i / 28), 0.014) for i in range(28)], "park_warm")


def stripes(p, x0, x1, z0, z1, y, n=4, slant=0.7, back="hall_cab", mat="ink"):
    """Yellow and black on a plate."""
    p.mark(rect(x0, x1, z0, z1), y, back, 0.012)
    w = (x1 - x0) / n
    for i in range(n):
        q = cut([(x0 + i * w - 0.02, z0), (x0 + (i + 0.5) * w, z0), (x0 + (i + 0.5) * w + slant * (z1 - z0), z1), (x0 + i * w + slant * (z1 - z0), z1)], x0, x1, z0, z1)
        if len(q) > 2:
            p.mark(q, y, mat, 0.024)


def broom(p, s, x, wall_y=3.2):
    at = lambda q: [(mx(s, x + u), v) for u, v in q]
    bar(p, at([(0.0, 0.30), (0.16, 2.05)]), 0.05, wall_y - 0.12, wall_y - 0.07, "wood")
    p.extrude(at([(-0.16, 0.02), (0.14, 0.02), (0.07, 0.34), (-0.08, 0.34)]), "xz", wall_y - 0.20, wall_y - 0.04, "cloth_c")


def chair_and_coat(S, s, wall_y=3.2):
    """Somebody sits here between two cars. The chair and the coat keep to the shaft: the capsule stands at x 5, from 3.35 to 6.65."""
    m = -1 if s else 1
    with S.part(f"folding chair {s}", sun=0) as p:
        x = lambda u: mx(s, 6.80) + m * u
        for y in (1.75, 2.35):
            for q in ([(0.52, 0.0), (0.02, 0.62)], [(-0.02, 0.0), (0.50, 0.60)], [(0.02, 0.56), (-0.16, 1.18)]):
                bar(p, [(x(u), v) for u, v in q], 0.055, y, y + 0.05, "frame")
        a, b = sorted((x(-0.02), x(0.56)))
        p.box(a, b, 1.72, 2.43, 0.58, 0.64, "cloth_c")
        p.extrude([(x(-0.055), 0.80), (x(-0.005), 0.80), (x(-0.115), 1.18), (x(-0.165), 1.18)], "xz", 1.76, 2.39, "cloth_c")
    with S.part(f"coat {s}", sun=0) as p:
        x = lambda u: mx(s, 7.12) + m * u
        a, b = sorted((x(-0.45), x(0.45)))
        p.box(a, b, wall_y - 0.05, wall_y, 2.32, 2.44, STEEL, skip="k")
        coat = [(-0.10, 1.98), (0.10, 1.98), (0.30, 1.86), (0.40, 1.28), (0.30, 1.24), (0.24, 1.52), (0.30, 0.78), (-0.30, 0.78), (-0.24, 1.52), (-0.30, 1.24), (-0.40, 1.28), (-0.30, 1.86)]
        p.extrude([(x(u), v + 0.30) for u, v in coat], "xz", wall_y - 0.16, wall_y - 0.02, "cloth_b")
        p.wire([(x(0.0), wall_y - 0.17, 2.22), (x(0.02), wall_y - 0.17, 1.10)], 0.5)


def tyres(S, s, wall_y=3.2):
    """Four old tyres, and a broom."""
    with S.part(f"tyres and broom {s}", sun=0) as p:
        x, y = mx(s, 5.55), wall_y - 0.62
        for i, d in enumerate((0.0, 0.035, -0.02, 0.03)):
            p.lathe(x + d, y, [(0.37, 0.25 * i + 0.005), (0.44, 0.25 * i + 0.065), (0.44, 0.25 * i + 0.185), (0.37, 0.25 * i + 0.245)], "frame", 24)
        p.poly([(a, b, 0.998) for a, b in circle(x + 0.03, y, 0.24, 20)], "ink")
        broom(p, s, 4.35, wall_y)


def bicycle(S, s, wall_y=3.2):
    """It leans at the wall."""
    m = -1 if s else 1
    with S.part(f"bicycle {s}", sun=0, line=0.8) as p:
        x, y, r = (lambda u: mx(s, 5.6) + m * u), wall_y - 0.45, 0.44
        for u in (-0.68, 0.68):
            p.extrude([circle(x(u), r, r, 22), circle(x(u), r, r - 0.055, 22)], "xz", y, y + 0.05, "frame")
            for i in range(5):
                a = math.pi * i / 5 + 0.3
                c, d = (r - 0.06) * math.cos(a), (r - 0.06) * math.sin(a)
                p.wire([(x(u) + c, y + 0.02, r + d), (x(u) - c, y + 0.02, r - d)], 0.35)
        A, B, C, D, E = (-0.68, r), (-0.10, 0.40), (-0.30, 1.00), (0.50, 1.02), (0.68, r)
        for q in ((A, B), (A, C), (B, C), (C, D), (B, D), (D, E), ((-0.34, 1.12), (-0.28, 0.95)), ((0.46, 1.20), (0.52, 0.98))):
            bar(p, [(x(u), v) for u, v in q], 0.05, y, y + 0.05, "cloth_b")
        a, b = sorted((x(-0.50), x(-0.18)))
        p.box(a, b, y - 0.06, y + 0.10, 1.12, 1.19, "frame")
        bar(p, [(x(0.34), 1.22), (x(0.50), 1.20)], 0.05, y - 0.22, y + 0.24, "frame")
