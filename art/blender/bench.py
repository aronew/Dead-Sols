"""The smith's workbench on the platform: an old luggage trolley of the station, and on it all he needs. A forge, an anvil with a hammer that falls by
itself, his cushion and his tools, and a vice with a press. Whoever comes by lays a sword on the left side, a gun on the right one.

It is not a place of its own. platform.py calls workbench(S, x) when it builds the platform of a district (smithy.py), so it stands in the same sun
and shade as the platform. What moves are two places of their own, bench_hammer.py and bench_press.py: the game hangs them in their frames and lets
them fall (bench.gd).

x is the middle of the trolley. SPOT: so far to each side of it are the two spots. Between them, over the cushion, HIS cells to each side stay free:
there the smith kneels, or stands, one day. Nothing here reaches nearer to the viewer than FRONT, so the red line on the floor stays free and
nobody has to go round it. Every colour is one of the first 347 rows of the palette, those that all areas share.
"""
import math

from place_kit import bend, circle, rect, rounded

SPOT = 2.0                                                               # how far the two spots are from the middle
HIS = 0.85                                                               # and how much room the smith has to each side of it
FRONT, BACK = 1.42, 2.86                                                 # the trolley
DECK = 0.56                                                              # and how high one stands on it
WEST, EAST = -3.62, 3.30
ANVIL = 1.20                                                             # the face of the anvil, and of the vice: here he works by hand
BED = 2.24                                                               # and here the weapon is held up in the light: just over her head, so she never hides it
STROKE = 0.62                                                            # so far the hammer and the press come down on it
RAM = BED + 0.10 + STROKE                                                # the lower side of both while they wait
ARM = 3.30                                                               # the lower side of the head they hang in
IRON, WORN, STEEL, GRIP, PLANK, DARK = "park_steel", "flange", "train_low", "hall_cab", "wood", "wood_dark"
RUB = "plaster_flake"                                                    # where the iron is rubbed bare, as on his back


def wrap(p, a, b, r, turns=5):
    """A grip wound with yellow cord, from a to b."""
    p.cyl(a, b, r, GRIP, 10)
    d = [b[k] - a[k] for k in range(3)]
    for i in range(turns if r > 0.045 else 2):                           # the cord crosses it at a slant
        t, u = (i + 0.15) / turns, (i + 0.85) / turns
        q, w = ([a[k] + d[k] * s for k in range(3)] for s in (t, u))
        up = abs(d[2]) > abs(d[0])
        q[1] = w[1] = q[1] - r * 1.05
        k = 0 if up else 2
        q[k] -= r * 0.9; w[k] += r * 0.9
        p.wire([tuple(q), tuple(w)], 0.4)


# ================================================================== the trolley
def trolley(S, X):
    with S.part("trolley") as p:
        p.box(X + WEST, X + EAST, FRONT, BACK, DECK - 0.07, DECK, PLANK, front=DARK, left=DARK, right=DARK)
        for i in range(1, 6):                                            # its boards
            y = FRONT + (BACK - FRONT) * i / 6
            p.wire([(X + WEST, y, DECK + 0.004), (X + EAST, y, DECK + 0.004)], 0.35)
        p.box(X + WEST + 0.04, X + EAST - 0.04, FRONT + 0.05, FRONT + 0.15, DECK - 0.24, DECK - 0.07, IRON, skip="t")
        p.box(X + WEST + 0.04, X + EAST - 0.04, BACK - 0.15, BACK - 0.05, DECK - 0.24, DECK - 0.07, IRON, skip="t")
        for u in (WEST + 0.02, EAST - 0.14):                             # iron at its corners
            p.box(X + u, X + u + 0.12, FRONT - 0.02, FRONT + 0.10, DECK - 0.26, DECK + 0.02, WORN)
        for u in (-2.78, 2.72):
            for y in (FRONT + 0.02, BACK - 0.14):
                p.cyl((X + u, y, 0.27), (X + u, y + 0.12, 0.27), 0.27, "cable", 22, cap=IRON)
            p.cyl((X + u, FRONT - 0.03, 0.27), (X + u, FRONT + 0.02, 0.27), 0.17, WORN, 18)
            p.cyl((X + u, FRONT - 0.07, 0.27), (X + u, FRONT - 0.03, 0.27), 0.06, IRON, 10)
            p.box(X + u - 0.30, X + u + 0.30, FRONT + 0.16, FRONT + 0.30, 0.22, 0.34, IRON)
        for u in (-SPOT - 0.16, SPOT - 0.16):                            # two red strokes under each spot: something here is for her, as on every case
            for k in (0.0, 0.17):
                p.mark([(X + u + k, DECK - 0.235), (X + u + k + 0.09, DECK - 0.235), (X + u + k + 0.15, DECK - 0.075), (X + u + k + 0.06, DECK - 0.075)], FRONT + 0.05, "stripe")
    with S.part("handle of the trolley", line=0.9) as p:                  # pushed up, so nobody falls over it
        x, y = X + WEST, 2.14
        p.tube([(x + 0.02, y, 0.44), (x - 0.20, y, 0.42), (x - 0.30, y, 0.60), (x - 0.42, y, 1.32)], 0.032, IRON, 8)
        wrap(p, (x - 0.42, y - 0.24, 1.33), (x - 0.42, y + 0.24, 1.33), 0.042, 3)
    with S.part("shade under the trolley", sun=0, line=0, cast=0) as p:
        p.poly([(X + WEST - 0.1, FRONT - 0.16, 0.012), (X + EAST + 0.1, FRONT - 0.16, 0.012), (X + EAST + 0.1, BACK, 0.012), (X + WEST - 0.1, BACK, 0.012)], "hall_shade")


# ================================================================== left: the forge, the anvil and its hammer
def forge(S, X):
    a, b, y0, y1, low, top = X + WEST + 0.10, X - 2.80, 1.66, 2.62, DECK, 1.34
    m = (a + b) / 2
    with S.part("forge") as p:
        for x in (a + 0.02, b - 0.12):
            p.box(x, x + 0.10, y0 + 0.02, y0 + 0.12, low, low + 0.14, IRON)
        p.box(a, b, y0, y1, low + 0.12, top, IRON)
        p.box(a - 0.04, b + 0.04, y0 - 0.05, y1, top, top + 0.07, WORN, top=IRON)
        p.extrude([(a + 0.05, top + 0.07), (b - 0.05, top + 0.07), (m + 0.15, top + 0.44), (m - 0.15, top + 0.44)], "xz", y0 + 0.10, y1 - 0.10, IRON)
        p.cyl((m, 2.14, top + 0.40), (m, 2.14, 2.94), 0.115, "deck", 16)
        p.lathe(m, 2.14, [(0.15, 2.34), (0.15, 2.42)], WORN, 16)
        p.lathe(m, 2.14, [(0.235, 2.98), (0.05, 3.14)], IRON, 16)          # a hat on the pipe, on three thin legs
        for u in (-0.09, 0.0, 0.09):
            p.box(m + u - 0.012, m + u + 0.012, 2.06, 2.08, 2.92, 3.00, IRON)
        for x, z in ((a + 0.07, low + 0.19), (b - 0.07, low + 0.19), (a + 0.07, top - 0.07), (b - 0.07, top - 0.07)):
            p.cyl((x, y0 - 0.02, z), (x, y0, z), 0.026, WORN, 8)
        p.box(a + 0.06, b - 0.06, y0 - 0.17, y0, low + 0.20, low + 0.25, WORN, skip="k")      # the sill where the steel lies
    with S.part("glow of the forge", sun=0, line=0.8, cast=0) as p:       # it burns evenly, day and night
        q = rounded(a + 0.13, b - 0.13, low + 0.25, top - 0.09, 0.20, 5, "cd")
        p.mark(q, y0, "cistern_orange", 0.010)
        w = (b - a) / 2 - 0.20
        p.mark([(m - w, low + 0.255), (m + w, low + 0.255)] + [(m + w * u, low + v) for u, v in ((0.86, 0.33), (0.62, 0.36), (0.50, 0.41), (0.18, 0.43), (0.05, 0.40), (-0.22, 0.42), (-0.46, 0.38), (-0.58, 0.34), (-0.88, 0.32))], y0, "lamp", 0.016)
    with S.part("light of the forge", sun=0, line=0, cast=0) as p:
        p.poly([(a + 0.10, y0 - 0.005, DECK + 0.006), (a - 0.02, FRONT + 0.01, DECK + 0.006), (b + 0.16, FRONT + 0.01, DECK + 0.006), (b - 0.10, y0 - 0.005, DECK + 0.006)], "small1_glow")
        p.poly([(m + 0.95 * c, FRONT - 0.46 + 0.34 * s, 0.013) for c, s in circle(0, 0, 1, 32)], "park_warm")


def frame(p, x, way):
    """What the hammer and the press hang in: a post behind, a head on it, and halfway up the bed that holds a weapon out into the light. way: on which
    side of the post its pipe goes up."""
    y0, y1, top = 2.34, 2.74, ARM + 0.44
    p.extrude([(y1, DECK), (y0, DECK), (y0, ARM - 0.30), (y0 - 0.20, ARM), (1.72, ARM), (1.66, ARM + 0.06), (1.66, ARM + 0.26), (1.86, top), (y1, top)], "yz", x - 0.20, x + 0.20, IRON)
    p.extrude(rounded(x - 0.36, x + 0.36, ARM - 0.02, ARM + 0.26, 0.06, 3), "xz", 1.62, 2.22, IRON)      # the head
    p.mark(rect(x - 0.36, x + 0.36, ARM + 0.04, ARM + 0.075), 1.62, WORN)
    p.box(x - 0.28, x + 0.28, y0 - 0.04, y1, DECK, DECK + 0.14, WORN, top=IRON)
    for u in (-0.27, 0.27):
        for z in (ARM + 0.03, ARM + 0.20):
            p.cyl((x + u, 1.60, z), (x + u, 1.62, z), 0.030, WORN, 8)
    for z, w, h in ((1.62, 0.13, 0.20), (2.74, 0.10, 0.16), (1.02, 0.09, 0.13)):      # worn along its edges
        p.mark([(x - 0.20, z), (x - 0.20 + w, z + h * 0.35), (x - 0.20 + w * 0.6, z + h * 0.6), (x - 0.20 + w * 0.8, z + h), (x - 0.20, z + h * 1.5)], y0, RUB)
    p.mark([(x + 0.36, ARM + 0.10), (x + 0.36, ARM + 0.22), (x + 0.29, ARM + 0.18), (x + 0.24, ARM + 0.20), (x + 0.27, ARM + 0.12)], 1.62, RUB)
    for u in (-0.15, 0.15):                                              # the two rods on which the hammer slides, from the head down to the bed
        p.cyl((x + u, 2.02, BED - 0.12), (x + u, 2.02, ARM), 0.030, WORN, 8)
    q = x + way * 0.27
    p.tube(bend([(q, 2.50, DECK + 0.02), (q, 2.50, ARM + 0.34), (x + way * 0.12, 2.50, ARM + 0.34)], 0.12), 0.036, WORN, 8)


def bed(p, x, reach):
    """The bed: an arm out of the post, and a beam across it with a fork at each end, wound with cord where the weapon lies."""
    p.extrude([(2.34, BED - 0.52), (2.34, BED - 0.10), (1.80, BED - 0.10), (1.80, BED - 0.24)], "yz", x - 0.11, x + 0.11, IRON)
    p.box(x - reach - 0.05, x + reach + 0.05, 1.82, 1.98, BED - 0.16, BED - 0.06, IRON, front=WORN)
    for s in (-1, 1):
        u = x + s * reach
        p.box(u - 0.055, u + 0.055, 1.78, 2.00, BED - 0.20, BED - 0.02, IRON)
        for y in (1.80, 2.00):                                           # its two prongs, the weapon lies between them
            wrap(p, (u, y, BED - 0.04), (u, y, BED + 0.15), 0.046, 2)


def anvil(S, X):
    x = X - SPOT
    with S.part("block of the anvil") as p:
        p.lathe(x, 1.92, [(0.43, DECK), (0.40, 0.84)], DARK, 22)
        p.lathe(x, 1.92, [(0.435, DECK + 0.07), (0.43, DECK + 0.13)], WORN, 22, caps=False)
        for i in range(-3, 4):
            a = math.radians(-90 + 24 * i)
            p.wire([(x + 0.425 * math.cos(a), 1.92 + 0.425 * math.sin(a), DECK + 0.14), (x + 0.412 * math.cos(a), 1.92 + 0.412 * math.sin(a), 0.83)], 0.35)
    with S.part("anvil") as p:
        z = ANVIL
        shape = [(-0.33, 0.84), (0.31, 0.84), (0.29, 0.90), (0.17, 0.965), (0.17, 1.01), (0.44, 1.07), (0.52, 1.07), (0.52, z), (-0.42, z), (-0.62, z - 0.035), (-0.78, z - 0.085), (-0.60, z - 0.135), (-0.42, z - 0.165), (-0.20, 1.00), (-0.19, 0.965), (-0.31, 0.90)]
        p.extrude([(x + u, v) for u, v in shape], "xz", 1.74, 2.12, IRON)
        p.mark([(x - 0.42, z - 0.045), (x + 0.52, z - 0.045), (x + 0.52, z - 0.002), (x - 0.42, z - 0.002)], 1.74, WORN)      # worn bright along its face
        p.poly([(x - 0.42, 1.75, z + 0.004), (x + 0.51, 1.75, z + 0.004), (x + 0.51, 2.11, z + 0.004), (x - 0.42, 2.11, z + 0.004)], WORN)
        frame(p, x, -1)
    with S.part("rests for a sword", line=0.9) as p:
        bed(p, x, 0.62)


# ================================================================== the middle: where he kneels, and his tools behind him
def cushion(S, X):
    with S.part("cushion") as p:
        z = DECK
        p.extrude(rounded(X - 0.56, X + 0.56, z, z + 0.20, 0.10, 5), "xz", 1.62, 2.34, "navy")
        p.wire([(X - 0.56, 1.612, z + 0.095), (X + 0.56, 1.612, z + 0.095)], 0.5)
        for u in (-0.55, 0.55):                                          # a tuft of yellow cord at each corner
            p.cyl((X + u, 1.60, z + 0.10), (X + u * 1.09, 1.57, z + 0.015), 0.030, GRIP, 8, r2=0.05)


def tool(p, x, top, y, kind, k=1.0):
    """One tool on its hook. top: where it hangs. All of them have the same yellow grip at their lower end."""
    w = 0.036 * k
    if kind == "hammer":
        p.box(x - 0.17 * k, x + 0.17 * k, y - 0.10, y, top - 0.20 * k, top, IRON, left=WORN, right=WORN)
        p.box(x - w, x + w, y - 0.07, y - 0.02, top - 0.52 * k, top - 0.20 * k, IRON, skip="t")
        grip = top - 0.52 * k
    elif kind == "tongs":
        for s in (-1, 1):
            q = [(x + 0.030 * s, top), (x + 0.085 * s, top - 0.13 * k), (x - 0.02 * s, top - 0.30 * k), (x - 0.055 * s, top - 0.52 * k)]
            p.tube([(a, y - 0.05 + 0.012 * s, b) for a, b in q], 0.024, IRON, 6)
            p.box(x - 0.055 * s - 0.030, x - 0.055 * s + 0.030, y - 0.08, y - 0.02, top - 0.82 * k, top - 0.52 * k, GRIP)
        return
    elif kind == "file":
        p.extrude([(x - 0.045 * k, top - 0.52 * k), (x + 0.045 * k, top - 0.52 * k), (x + 0.045 * k, top - 0.09 * k), (x, top), (x - 0.045 * k, top - 0.09 * k)], "xz", y - 0.06, y - 0.02, WORN)
        grip = top - 0.52 * k
    else:                                                                # a chisel
        p.box(x - 0.028 * k, x + 0.028 * k, y - 0.06, y - 0.02, top - 0.40 * k, top - 0.10, WORN)
        p.extrude([(x - 0.028 * k, top - 0.10), (x + 0.028 * k, top - 0.10), (x + 0.065 * k, top), (x - 0.065 * k, top)], "xz", y - 0.055, y - 0.025, WORN)
        grip = top - 0.40 * k
    g = 0.052 * k
    p.box(x - g, x + g, y - 0.095, y - 0.005, grip - 0.27 * k, grip, GRIP, skip="k")
    p.wire([(x - g, y - 0.102, grip - 0.08 * k), (x + g, y - 0.102, grip - 0.17 * k)], 0.4)


def tools(S, X):
    a, b, y, low, top = X - 1.12, X + 1.12, 2.62, 1.30, 2.66
    with S.part("board of the tools") as p:
        for x in (a + 0.12, b - 0.20):
            p.box(x, x + 0.08, y + 0.02, y + 0.10, DECK, low + 0.1, DARK)
        p.box(a, b, y, y + 0.07, low, top, PLANK)
        for z in (low + 0.45, low + 0.90):
            p.wire([(a, y - 0.006, z), (b, y - 0.006, z)], 0.35)
        for z0, z1 in ((low - 0.04, low + 0.05), (top - 0.05, top + 0.05)):
            p.box(a - 0.05, b + 0.05, y - 0.05, y + 0.09, z0, z1, DARK)
        p.box(a + 0.05, b - 0.05, y - 0.06, y, top - 0.20, top - 0.14, IRON)      # the rail they hang from
    with S.part("tools", line=0.9) as p:
        hang = top - 0.19
        for x, kind, k in ((-0.86, "hammer", 0.82), (-0.45, "hammer", 1.0), (-0.09, "tongs", 1.0), (0.20, "tongs", 0.86), (0.47, "file", 1.0), (0.66, "file", 0.90), (0.84, "chisel", 1.0), (1.00, "chisel", 0.86)):
            tool(p, X + x, hang, y - 0.02, kind, k)
    with S.part("sign of the smith", sun=0, reads=1) as p:                 # a lit board: a hammer over an anvil. There is no word on it
        z, h, w, f = top + 0.07, 0.50, 0.42, y - 0.12
        p.box(X - w, X + w, f, y + 0.06, z, z + h, IRON)
        p.mark(rect(X - w + 0.055, X + w - 0.055, z + 0.055, z + h - 0.055), f, "vend_glow")
        ink = lambda pts: p.mark([(X + u, z + v) for u, v in pts], f, "clock_ink", 0.012)
        ink([(-0.10, 0.10), (0.12, 0.10), (0.05, 0.155), (0.06, 0.185), (0.19, 0.215), (0.19, 0.265), (-0.13, 0.265), (-0.26, 0.225), (-0.08, 0.185), (-0.05, 0.155)])
        c, s = math.cos(math.radians(24)), math.sin(math.radians(24))
        turn = lambda pts: [(0.02 + u * c - v * s, 0.345 + u * s + v * c) for u, v in pts]
        ink(turn([(-0.13, -0.055), (0.0, -0.055), (0.0, 0.055), (-0.13, 0.055)])); ink(turn([(0.0, -0.018), (0.24, -0.018), (0.24, 0.018), (0.0, 0.018)]))


# ================================================================== right: the vice and its press
def vice(S, X):
    x = X + SPOT
    with S.part("chest of the vice") as p:
        a, b, y = x - 0.62, x + 0.62, 1.68
        p.box(a, b, y, 2.62, DECK, 0.98, STEEL)
        p.box(a - 0.05, b + 0.05, y - 0.05, 2.62, 0.98, 1.05, WORN)
        for u in (a + 0.05, x + 0.025):                                  # two drawers, a yellow pull on each
            p.box(u, u + 0.545, y - 0.03, y, DECK + 0.07, 0.92, STEEL, skip="k")
            p.box(u + 0.17, u + 0.375, y - 0.08, y - 0.03, 0.74, 0.785, GRIP, skip="k")
        frame(p, x, 1)
    with S.part("rests for a gun", line=0.9) as p:
        bed(p, x, 0.40)
    with S.part("vice") as p:
        for s in (-1, 1):                                                # two padded jaws hold what lies between them
            u = x + s * 0.40
            p.box(u - 0.09, u + 0.09, 1.72, 2.06, 1.05, ANVIL + 0.02, IRON)
            p.box(u - 0.07, u + 0.07, 1.70, 2.06, ANVIL + 0.02, ANVIL + 0.10, GRIP)
        p.box(x - 0.31, x + 0.31, 1.76, 2.04, 1.05, ANVIL - 0.03, IRON)
        p.box(x - 0.16, x + 0.16, 1.74, 2.06, ANVIL - 0.03, ANVIL + 0.015, WORN)
        p.cyl((x + 0.48, 1.88, 1.125), (x + 0.74, 1.88, 1.125), 0.035, WORN, 10)      # its screw, and the bar that turns it
        p.cyl((x + 0.76, 1.88, 0.98), (x + 0.76, 1.88, 1.27), 0.024, IRON, 8)
        for z in (0.97, 1.28):
            p.cyl((x + 0.76, 1.88, z - 0.02), (x + 0.76, 1.88, z + 0.02), 0.042, IRON, 8)
    with S.part("lever of the press", line=0.9) as p:
        p.cyl((x + 0.35, 1.92, ARM + 0.12), (x + 0.43, 1.92, ARM + 0.12), 0.085, WORN, 14)
        q = lambda t: (x + 0.41 + 0.34 * t, 1.92, ARM + 0.12 + 0.50 * t)
        p.cyl(q(0.0), q(0.52), 0.030, IRON, 8)
        wrap(p, q(0.52), q(1.0), 0.050, 3)


def bars(S, X):
    """A can with bars of new steel at the end of the trolley, and the umbrella somebody forgot."""
    x, y = X + 3.00, 2.10
    with S.part("bars of steel", line=0.9) as p:
        for u, v, lean, h in ((-0.10, 0.06, -0.07, 1.42), (-0.03, -0.04, 0.02, 1.62), (0.05, 0.05, 0.08, 1.50), (0.10, -0.05, 0.13, 1.28)):
            p.cyl((x + u, y + v, DECK + 0.08), (x + u + lean, y + v, DECK + h), 0.026, WORN, 7)
        p.lathe(x, y, [(0.19, DECK), (0.21, DECK + 0.50)], STEEL, 18)
        p.lathe(x, y, [(0.222, DECK + 0.42), (0.222, DECK + 0.49)], WORN, 18, caps=False)
    with S.part("umbrella", line=0.8) as p:
        a, b = (X + EAST + 0.30, FRONT + 0.40, 0.02), (X + EAST + 0.03, FRONT + 0.42, 1.02)
        at = lambda t: tuple(a[k] + (b[k] - a[k]) * t for k in range(3))
        p.cyl(at(0.08), at(0.72), 0.024, "cloth_c", 8, r2=0.080)
        p.tube([at(0.0), at(0.08)], 0.012, IRON, 5)
        p.tube([at(0.72), at(1.0), (b[0] - 0.03, b[1], b[2] + 0.07), (b[0] - 0.11, b[1], b[2] + 0.07), (b[0] - 0.13, b[1], b[2] - 0.01)], 0.019, IRON, 6)


def workbench(S, X):
    trolley(S, X); forge(S, X); anvil(S, X); cushion(S, X); tools(S, X); vice(S, X); bars(S, X)


# ================================================================== the two parts that fall
def falls(name, foot):
    """A place of its own with one thing in it: what hangs in the frame at x = 0 and comes down STROKE. foot(p): what its lower end looks like.
    It lies in no sun: it hangs in the shade of its arm. The rods it slides on belong to the frame."""
    from place_kit import Place
    S = Place(name, seed=5, palette="station")
    S.wide(0)
    with S.part("ram", sun=0, cast=0) as p:
        foot(p)
    S.save()
