"""The car ferry in its dock, cut open along the lane she runs on. REBUILD=1 art/place.sh ferry

Its grid is game/rooms/ferry_01.json. x and height are the cells of the room, height 0 is the quay on the left, the water stands at -2.2.
The way: over the lowered stern door into the car deck, up a car transporter into the bow hall, back through the lounge, out and up over the
after deck, along the boat deck past the red funnel, and over the gangway to the terminal. One thin red line runs along the edge of every deck,
and one broad red line along the walls inside, which climbs with her: whoever follows it finds the way.
Three tones make every picture: near-black ceilings and foundations, one pale warm wall, and the misty harbour.
"""
import math
import os
import random
import sys

from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cars
import parts
from parts import drinks, evening, letters, plant, runner, sag, smooth, stroke, word
from place_kit import RIM, Place, bend, circle, rect, rounded

parts.KANA.update({"フ": (((.10, .88), (.88, .88), (.74, .40), (.26, .03)),), "ェ": (((.22, .60), (.78, .60)), ((.50, .60), (.50, .08)), ((.10, .08), (.90, .08)))})
for c in ("C",):                                                            # a point that is there twice makes a spike in the line
    parts.LATIN[c] = tuple(tuple(q for i, q in enumerate(k) if not i or math.dist(q, k[i - 1]) > 0.02) for k in parts.LATIN[c])

S = Place("ferry", seed=47, palette="station")
S.wide(80)
S.mirror(-4, 84, -3, 26, deep=9.0)
S.doors(0, 80, 14)
WATER, END = -2.2, 74.0
S.pool(-9, 88, WATER, END)
S.dry(14, 23, 6, -8, 9.2); S.dry(22, 31, 13, -8, 9.2); S.dry(30, 41, 14, -8, 9.2); S.dry(45, 70, 14, -8, 9.2)      # they overlap: else a thin wet strip stays between two. Over the open hatch there is none


# ================================================================== what nobody ever sees
def seen_only(p, put=S._finish):
    """A face that looks away from the viewer, wherever along the way he stands, is never seen and throws no shadow. It is left out here:
    a quarter of all triangles, and each counts twice, for the water shows everything once more. An edge it shared with a face one
    does see stays the outline it was: the game draws an edge with one face at 0.68 of its weight."""
    if not p.how.get("turn") and p.f:
        V, away, N = p.v, [], []
        for f in p.f:
            n = Vector((0, 0, 0))
            for i, j in zip(f, f[1:] + f[:1]):
                a, b = V[i], V[j]
                n += Vector(((a[1] - b[1]) * (a[2] + b[2]), (a[2] - b[2]) * (a[0] + b[0]), (a[0] - b[0]) * (a[1] + b[1])))
            n.normalize(); N.append(n)
            away.append(n.y > 0.8 * abs(n.x) + 0.65 * abs(n.z) and 0.95 * n.y - 0.80 * abs(n.x) - 0.92 * n.z >= 0)
        ink = {(min(a, b), max(a, b)): w for a, b, w in p.wires}
        stay = {}
        for k, f in enumerate(p.f):
            if not away[k]:
                for i, j in zip(f, f[1:] + f[:1]):
                    stay.setdefault((min(i, j), max(i, j)), []).append(k)
        gone = set()
        for k, f in enumerate(p.f):
            if away[k]:
                for i, j in zip(f, f[1:] + f[:1]):
                    e = (min(i, j), max(i, j))
                    if len(stay.get(e, ())) == 1:
                        g = stay[e][0]
                        flat = N[k].dot(N[g]) > 0.883 and not (p.smooth[k] and p.smooth[g])                  # no line there before, none now
                        ink[e] = 0.0005 if flat else (ink.get(e, 0.0) or 1.0) / 0.68
                    elif e not in stay:
                        gone.add(e)
        p.wires = [(a, b, w) for (a, b), w in ink.items() if (a, b) not in gone]
        for name in ("mat", "smooth", "f"):
            setattr(p, name, [q for q, off in zip(getattr(p, name), away) if not off])
    put(p)


S._finish = seen_only
F, CUT, BACK = -1.5, 3.0, 9.0                                              # the front of all floors, how deep the sun falls in through a hatch, the far side of the ship
LOW0, LOW1 = 37.0, 42.0                                                    # the hatch in the passenger deck, 5 cells. It goes right through to the side of the ship: a walkway
                                                                           # behind it looked like the floor that joins both halves, and one ran into the hole
PAN0, PAN1 = LOW0 - 0.05, LOW1 + 0.05                                      # behind that hatch the side of the ship is one tall panel, from the car deck to the boat deck
GAP0, GAP1, WELL = 41.0, 45.0, 8.2                                         # the open hatch in the boat deck: it cuts the deck in two, almost across the whole
                                                                           # ship. Only so one sees from the house of the crane that there is nothing to stand on
QUAY, CAR, LOUNGE, BOAT = 0, -1, 7, 15
STERN, BOW, STEM = 16.0, 68.0, 74.0
SUN = 0.80 / 0.92                                                          # how far to the right a ray of light comes from, for every cell of height
AFT = [(22, 14), (25, 14), (29, 15), (41, 15)]                             # the boat deck behind the hatch
RAMP = [(46, CAR), (55, 2), (64, 2)]                                       # the upper deck of the car transporter
GANG = [(70, 15), (74, 14)]


def at(line, x):
    for (a, b), (c, d) in zip(line, line[1:]):
        if a <= x <= c and c > a:
            return b + (d - b) * (x - a) / (c - a)
    return line[-1][1] if x > line[-1][0] else line[0][1]


# ================================================================== light and shadow, as patches one can see through
def cut(q, x0, x1, z0, z1):
    """What of a convex shape lies inside a rectangle."""
    for k, lim, s in ((0, x0, 1), (0, x1, -1), (1, z0, 1), (1, z1, -1)):
        out = []
        for a, b in zip(q, q[1:] + q[:1]):
            u, v = s * (a[k] - lim), s * (b[k] - lim)
            if u >= 0:
                out.append(a)
            if u * v < 0:
                t = u / (u - v)
                out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
        q = out
    return q


def slanted(p, x, w, y, x0, x1, z0, z1, mat="hall_sun", lift=0.02):
    """A broad slanted band of light on a wall. x: its left end at the foot of the wall. It ends where the wall ends."""
    q = cut([(x, z0), (x + w, z0), (x + w + SUN * (z1 - z0), z1), (x + SUN * (z1 - z0), z1)], x0, x1, z0, z1)
    if len(q) > 2:
        p.mark(q, y, mat, lift)


def lit_wall(p, x, y, z0, top, w, x0=-99, x1=99):
    """What a lamp close to a wall lays on it: an arch that opens towards the floor."""
    q = [(x + w * i / 12, top - (top - z0) * (i / 12) ** 2) for i in range(12, -13, -1)]
    q = [(min(max(a, x0), x1), b) for a, b in q]
    p.mark([q[-1]] + q[:-1], y, "hall_pool", 0.022)


def lit_floor(p, x, y, z, a=3.0, b=2.3, mat="hall_pool"):
    p.poly([(x + a * math.cos(math.tau * i / 28), y + b * math.sin(math.tau * i / 28), z + 0.014) for i in range(28)], mat)


def shine(p, x, y, z, foot, w=0.7, wide=5.0, mat="hall_cone"):
    p.mark([(x - wide / 2, foot), (x + wide / 2, foot), (x + w / 2, z), (x - w / 2, z)], y, mat)


def shadow(p, x0, x1, y0, y1, z):
    """The dark right under a thing that stands on a floor."""
    p.poly([(x0, y0, z + 0.010), (x1, y0, z + 0.010), (x1, y1, z + 0.010), (x0, y1, z + 0.010)], "hall_shade")


# ================================================================== the pieces the ship is made of
def tower(p, outline, rings):
    """An upright body with the same outline all the way up, which may lean. rings: (height, moved to the right, how much wider, material of the
    band above it), from the bottom up."""
    cx, cy = (sum(q[k] for q in outline) / len(outline) for k in (0, 1))
    wide = max(q[0] for q in outline) - min(q[0] for q in outline)
    deep = max(q[1] for q in outline) - min(q[1] for q in outline)
    put = lambda z, dx, g: p.pts([(cx + dx + (x - cx) * (1 + 2 * g / wide), cy + (y - cy) * (1 + 2 * g / deep), z) for x, y in outline])
    R = [(put(z, dx, g), m) for z, dx, g, m in rings]
    n = len(outline)
    for (A, m), (B, _) in zip(R, R[1:]):
        for i in range(n):
            j = (i + 1) % n
            p.face((A[i], A[j], B[j], B[i]), m, True)
    p.face(R[0][0][::-1], rings[0][3]); p.face(R[-1][0], rings[-1][3])


def edge_line(p, line, drop=0.30, thick=0.11, y=F):
    """The thin red line along the white edge of every deck: it marks the way."""
    p.mark([(x, z - drop) for x, z in line] + [(x, z - drop - thick) for x, z in line[::-1]], y, "stripe", 0.012)


def seams(p, x0, x1, z0, z1, y, step=4.0, w=0.4):
    x = x0 + step * 0.6
    while x < x1 - 0.4:
        p.wire([(x, y - 0.008, z0), (x, y - 0.008, z1)], w); x += step


def rust(p, spots, y, mat="ferry_rust"):
    for x, z, h in spots:
        p.drip(x, z, y, h, mat, 0.035)


def ceiling(name, x0, x1, z, xs, y0=F + 0.28, y1=BACK, low=0.45):
    """A deck from below: almost black, with a beam at every frame of the ship."""
    with S.part(name) as p:
        p.box(x0, x1, y0, y1, z, z + 0.46, "hall_dark", skip="t")
        for x in xs:
            p.box(x - 0.14, x + 0.14, y0 + 0.02, y1, z - low, z, "hall_dark", skip="t")
        p.box(x0, x1, 4.2, 4.6, z - low - 0.12, z, "hall_dark", skip="t")


def ribs(name, xs, z0, z1, y=BACK, mat="hall_post", deep=0.34, knee=1.5):
    """The frames of the hull: they stand on the wall and bend over into the ceiling."""
    with S.part(name) as p:
        for x in xs:
            arc_ = [(y - deep - knee * (1 - math.cos(a)), z1 - knee * (1 - math.sin(a))) for a in (math.pi / 2 * i / 6 for i in range(7))]
            q = [(y, z0), (y, z1)] + [(y - deep - knee, z1)] + arc_[::-1] + [(y - deep, z0)]
            p.extrude(q, "yz", x - 0.09, x + 0.09, mat)


def port(p, x0, x1, z0, z1, r, y=BACK, w=0.22, mat="ferry_dado", side="ring_side"):
    """The frame of an opening with round corners, and the bolts in it."""
    p.extrude([rounded(x0 - w, x1 + w, z0 - w, z1 + w, r + w, 6), rounded(x0, x1, z0, z1, r, 6)], "xz", y - 0.12, y + 0.3, mat, side=side)
    n = round((x1 - x0) / 0.8)
    p.bolts([(x0 + (x1 - x0) * (i + 0.5) / n, z) for i in range(n) for z in (z0 - w / 2, z1 + w / 2)], y - 0.12, 0.035, 0.4)


def eye(p, x, z, r, y=BACK, w=0.34, bars=True, n=32, bolts=12):
    """A round window with a thick ring. The glass shows only where light lies on it."""
    p.extrude([circle(x, z, r + w, n), circle(x, z, r, n)], "xz", y - 0.18, y + 0.26, "ring", side="ring_side")
    p.bolts([(x + (r + w / 2) * math.cos(math.tau * (i + 0.5) / bolts), z + (r + w / 2) * math.sin(math.tau * (i + 0.5) / bolts)) for i in range(bolts)], y - 0.18, 0.04 + 0.01 * r, 0.45)
    if bars:
        h = 0.05 + 0.012 * r
        p.box(x - r, x + r, y + 0.1, y + 0.2, z - h, z + h, "ring_side"); p.box(x - h, x + h, y + 0.1, y + 0.2, z - r, z + r, "ring_side")


def glint(p, x, z, r, y=BACK):
    """The sky on the glass: two slanted strokes."""
    for a, w in ((-0.55, 0.42), (0.10, 0.16)):
        c = lambda u, s: (x + r * 0.93 * u, z + s * r * 0.93 * math.sqrt(max(0, 1 - u * u)))
        low, high = a - 0.25, a + 0.45
        p.mark([c(low, -1), c(low + w, -1), c(min(high + w, 0.97), 1), c(high, 1)], y + 0.09, "hall_ray")


def ship_rail(p, x0, x1, y, z, h=1.15, step=1.7, mat="hall_cream", line=None, bars=(0.36, 0.70)):
    """The white railing of a ship: thin posts, two bars and a round handrail."""
    f = (lambda x: at(line, x)) if line else (lambda x: z)
    n = max(1, round((x1 - x0) / step))
    p.extrude([(x0, f(x0) + h - 0.05), (x1, f(x1) + h - 0.05), (x1, f(x1) + h + 0.05), (x0, f(x0) + h + 0.05)], "xz", y - 0.05, y + 0.05, mat, back=False)
    for b in bars:
        p.mark([(x0, f(x0) + h * b - 0.03), (x1, f(x1) + h * b - 0.03), (x1, f(x1) + h * b + 0.03), (x0, f(x0) + h * b + 0.03)], y, mat)
    for i in range(n + 1):
        x = min(max(x0 + (x1 - x0) * i / n, x0 + 0.05), x1 - 0.05)
        p.box(x - 0.045, x + 0.045, y - 0.035, y + 0.035, f(x) - 0.05, f(x) + h - 0.03, mat, skip="tbk")


def side_rail(p, x, y0, y1, z, h=1.15, mat="hall_cream"):
    """The same, running into the picture."""
    for b in (1.0, 0.70, 0.36):
        p.tube([(x, y0, z + h * b), (x, y1, z + h * b)], 0.05 if b == 1 else 0.032, mat, 4)
    n = max(1, round((y1 - y0) / 1.7))
    for i in range(n + 1):
        y = y0 + (y1 - y0) * i / n
        p.box(x - 0.035, x + 0.035, y - 0.035, y + 0.035, z, z + h, mat)


def ring_buoy(p, x, z, y, r=0.42):
    """A life ring on a wall."""
    n = 32
    p.extrude([circle(x, z, r, n), circle(x, z, r * 0.56, n)], "xz", y - 0.12, y, "hall_cream", side="ferry_steel")
    for a in (45, 135, 225, 315):
        q = [(x + k * r * math.cos(math.radians(a + d)), z + k * r * math.sin(math.radians(a + d))) for k, d in ((1, -16), (1, 0), (1, 16), (0.56, 16), (0.56, 0), (0.56, -16))]
        p.mark(q, y - 0.12, "stripe", 0.008)


DOLPHIN = [smooth([(1.02, -0.13), (0.86, -0.02), (0.74, 0.12), (0.50, 0.30), (0.20, 0.40), (0.06, 0.41)], 4), smooth([(0.06, 0.41), (-0.02, 0.60), (-0.16, 0.74)], 4), smooth([(-0.16, 0.74), (-0.17, 0.52), (-0.16, 0.36)], 4),
           smooth([(-0.16, 0.36), (-0.42, 0.22), (-0.64, 0.02), (-0.78, -0.18)], 4), smooth([(-0.78, -0.18), (-0.98, -0.16), (-1.18, -0.24)], 4), smooth([(-1.18, -0.24), (-1.02, -0.30), (-0.90, -0.36)], 3),
           smooth([(-0.90, -0.36), (-0.92, -0.52), (-0.86, -0.72)], 3), smooth([(-0.86, -0.72), (-0.74, -0.52), (-0.66, -0.26)], 4), smooth([(-0.66, -0.26), (-0.44, -0.08), (-0.14, 0.02), (0.20, 0.02)], 4),
           smooth([(0.20, 0.02), (0.12, -0.16), (0.00, -0.28)], 3), smooth([(0.00, -0.28), (0.22, -0.22), (0.42, -0.04)], 4), smooth([(0.42, -0.04), (0.66, -0.12), (0.84, -0.20), (1.02, -0.13)], 4)]


def dolphin(p, x, z, k, y, mat, lift=0.02, tilt=12.0):
    c, s = math.cos(math.radians(tilt)), math.sin(math.radians(tilt))
    p.mark([(x + k * (u * c - v * s), z + k * (u * s + v * c)) for u, v in (q for part in DOLPHIN for q in part[:-1])], y, mat, lift)


def arrow_on(p, x, z, k, y, way, mat="hall_line"):
    """way: to the right 0, up 90, to the left 180, down 270."""
    a = math.radians(way)
    c, s = math.cos(a), math.sin(a)
    q = [(-0.95, -0.17), (0.12, -0.17), (0.12, -0.56), (0.98, 0.0), (0.12, 0.56), (0.12, 0.17), (-0.95, 0.17)]
    p.mark([(x + k * (u * c - v * s), z + k * (u * s + v * c)) for u, v in q], y, mat, 0.016)


def plate(name, x, y, z, up, down, r=0.72, hang=None, post=None, paint="hall_teal"):
    """A round enamel sign. up, down: where its arrow points for those who come from the quay, and in the turned room (None: it is not there).
    hang: the height of the ceiling it hangs from. post: the floor its post stands on."""
    with S.part(name) as p:
        p.extrude(circle(x, z, r, 28), "xz", y - 0.07, y, "hall_cream", side="frame"); p.mark(circle(x, z, r * 0.88, 28), y - 0.07, paint, 0.008)
        if hang is not None:
            for s in (-1, 1):
                p.box(x + s * r * 0.5 - 0.025, x + s * r * 0.5 + 0.025, y + 0.10, y + 0.15, z + r * 0.75, hang, "frame")
        if post is not None:
            p.cyl((x, y + 0.2, post), (x, y + 0.2, z - r * 0.75), 0.05, "frame", 6); p.cyl((x, y + 0.2, post), (x, y + 0.2, post + 0.08), 0.24, "frame", 12)
    for w, a in ((1, up), (2, down)):
        if a is not None:
            with S.part(f"{name}, arrow {w}", when=w) as p:
                arrow_on(p, x, z, r * 0.62, y - 0.085, a)


def cage_lamp(p, x, y, z, w=0.62):
    """An oval lamp behind bars, on a wall."""
    q = rounded(x - w / 2, x + w / 2, z - 0.17, z + 0.17, 0.165, 3)
    p.extrude([(x + (a - x) * 1.22, z + (b - z) * 1.35) for a, b in q], "xz", y - 0.08, y, "frame", back=False); p.extrude(q, "xz", y - 0.22, y - 0.08, "lamp", back=False)
    for u in (-0.5, 0.0, 0.5):
        p.wire([(x + u * w * 0.62, y - 0.235, z - 0.18), (x + u * w * 0.62, y - 0.235, z + 0.18)], 0.8)


def dish(p, x, y, z, hang, r=0.52):
    """A round lamp of enamel that hangs from the ceiling."""
    p.cyl((x, y, z + 0.32), (x, y, hang), 0.03, "frame", 4, caps=False)
    p.lathe(x, y, [(r, z), (r, z + 0.06), (0.16, z + 0.34)], "ferry_dado", 14); p.lathe(x, y, [(r * 0.82, z - 0.06), (r * 0.86, z)], "lamp", 14)


def cowl(p, x, y, z, r=0.62, h=2.4, way=1, mat="hall_cream"):
    """A ship's ventilator: a pipe that bends into a wide round mouth, red inside."""
    p.lathe(x, y, [(r * 0.86, z), (r * 0.86, z + 0.12)], "ferry_steel", 18)
    R, up = r * 0.98, z + h - r * 0.98
    path = [(Vector((x, y, z + 0.1)), 0.62), (Vector((x, y, up)), 0.62)]
    for i in range(1, 5):
        a = math.pi / 2 * i / 4
        path.append((Vector((x + way * R * (1 - math.cos(a)), y - 0.02 * i, up + R * math.sin(a))), 0.62 + 0.02 * i))
    path += [(Vector((x + way * (R + 0.34 * r), y - 0.13, z + h)), 0.86), (Vector((x + way * (R + 0.60 * r), y - 0.17, z + h)), 1.08)]
    n, rings, u = 14, [], Vector((0, -1, 0))
    for i, (c, k) in enumerate(path):
        t = (path[min(i + 1, len(path) - 1)][0] - path[max(i - 1, 0)][0]).normalized()
        u = (u - t * u.dot(t)).normalized(); w = t.cross(u); k *= r
        rings.append((p.pts([c + (u * math.cos(a) + w * math.sin(a)) * k for a in (math.tau * (j + 0.5) / n for j in range(n))]), c, t, u, w, k))
    for (A, *_), (B, *_) in zip(rings, rings[1:]):
        for j in range(n):
            p.face((A[j], A[(j + 1) % n], B[(j + 1) % n], B[j]), mat, True)
    A, c, t, u, w, k = rings[-1]
    B = p.pts([c + t * 0.07 + (u * math.cos(a) + w * math.sin(a)) * k * 1.10 for a in (math.tau * (j + 0.5) / n for j in range(n))])
    C = p.pts([c + t * 0.07 + (u * math.cos(a) + w * math.sin(a)) * k * 0.90 for a in (math.tau * (j + 0.5) / n for j in range(n))])
    D = p.pts([c - t * 0.45 * r + (u * math.cos(a) + w * math.sin(a)) * k * 0.55 for a in (math.tau * (j + 0.5) / n for j in range(n))])
    for j in range(n):
        i = (j + 1) % n
        p.face((A[j], A[i], B[i], B[j]), mat); p.face((B[j], B[i], C[i], C[j]), mat); p.face((C[j], C[i], D[i], D[j]), "ferry_red", True)
    p.face(D, "vend_low")


# ================================================================== the hull and its decks
CAR_RIBS = (18.6, 22.0, 25.4, 28.8, 44.8, 48.2, 51.6, 55.0, 58.4)
TOP_RIBS = (31.0, 37.2, 40.6, 44.0, 49.6, 53.4, 57.2)
WELL_RIBS = (37.2, 40.6)                                                   # behind the lower hatch they run from the car deck to the boat deck in one piece
CAR_PORTS = ((19.0, 24.9), (46.0, 54.4))
EYES = (47.6, 51.5, 55.4)                                                  # the round windows of the lounge
ROSE = (64.3, 10.9, 2.0)                                                   # the great one in the bow


def quay():
    with S.part("quay", floor=1) as p:
        p.ground([(-9, 0), (12, 0)], F, 5.0, deep=0.86, ends="b", rim="edge")
        p.chips(-8, 11.2, -RIM, F, "edge", 0.8)
        for x in (-6.5, -2.6, 1.3, 5.2, 9.1):
            p.wire([(x, F + 0.1, 0.004), (x, 5.0, 0.004)], 0.35)
        p.wire([(-9, 2.2, 0.004), (12, 2.2, 0.004)], 0.35)
        p.box(-9, 12, 4.6, 5.0, 0, 0.24, "stone", top="coping", skip="b")
        for i in range(5):                                                 # where the cars wait and drive on board
            x = 5.2 + 1.45 * i
            p.poly([(x, 1.74, 0.006), (x + 0.8, 1.74, 0.006), (x + 0.8, 1.92, 0.006), (x, 1.92, 0.006)], "street_line")
    with S.part("quay wall") as p:
        p.box(-9, 11.8, F + 0.22, 4.9, WATER - 0.5, -0.86, "under", skip="tb")
        for x in (-7.9, -3.0, 1.9, 6.8, 10.8):
            p.box(x, x + 0.9, F + 0.06, F + 0.22, WATER - 0.5, -0.84, "under", skip="tbk")
    with S.part("fenders") as p:                                           # old tyres on chains
        for x in (-5.4, -0.6, 4.6, 9.4):
            p.wire([(x, F - 0.02, -0.14), (x, F - 0.02, -0.75)], 1.1)
            p.extrude([circle(x, -1.28, 0.60, 20), circle(x, -1.28, 0.27, 14)], "xz", F - 0.30, F + 0.1, "unit_dark", side="neon_box", back=False)
            p.wire([(x + 0.44 * math.cos(math.tau * i / 24), F - 0.305, -1.28 + 0.44 * math.sin(math.tau * i / 24)) for i in range(25)], 0.4)


def bollard(p, x, y, z, k=1.0, mat="navy_edge"):
    p.lathe(x, y, [(0.42 * k, z), (0.42 * k, z + 0.07 * k), (0.21 * k, z + 0.12 * k), (0.19 * k, z + 0.48 * k), (0.32 * k, z + 0.58 * k), (0.32 * k, z + 0.74 * k)], mat, 12)


def stern_door():
    """The door of the ship lies on the quay: a steel ramp with cleats."""
    line = [(12, 0), (16, CAR)]
    with S.part("stern door", floor=1) as p:
        p.ground(line, F, 6.6, deep=0.34, top="deck", ramp="deck", side="hall_teal", lip="deck_lip", smooth=True, ends="ab", rim="hall_teal")
        for i in range(1, 9):
            x = 12.05 + 0.44 * i
            z = at(line, x)
            p.extrude([(x, z - 0.02), (x + 0.11, z - 0.045), (x + 0.11, z + 0.035), (x, z + 0.06)], "xz", F + 0.35, 6.4, "deck_low")
        edge_line(p, [(12.1, -0.025), (15.96, -0.99)], 0.20, 0.09)
    with S.part("lip of the stern door", floor=1) as p:
        p.extrude([(11.62, 0.0), (12.04, 0.0), (12.04, 0.05), (11.68, 0.04)], "xz", F + 0.14, 4.6, "deck")
    with S.part("chains of the stern door") as p:
        for y in (2.75, 7.6):
            a, b = Vector((13.28, y, 18.2)), Vector((12.35, y, 0.05))
            n = round((a - b).length / 0.52)
            for i in range(n):
                u, v = a.lerp(b, (i + 0.04) / n), a.lerp(b, (i + 0.96) / n)
                p.tube([u, v], 0.062 if i % 2 else 0.026, "frame", 4, caps=False)
            p.box(12.15, 12.6, y - 0.12, y + 0.12, -0.12, 0.16, "frame")


def hull():
    """What one sees of the hull below the car deck, and the frame round the stern door."""
    with S.part("hull below the car deck") as p:
        p.box(15.5, BOW + 0.4, F, 9.2, WATER - 0.5, -1.56, "ferry_red", skip="t")
        p.box(15.5, 16.0, F, 9.2, -1.56, -1.36, "ferry_red", skip="r")
        seams(p, 16, BOW, WATER - 0.4, -1.58, F, 4.4)
        for x in (17.4, 66.2):                                             # draught marks
            for i in range(3):
                p.mark(rect(x, x + 0.26 - 0.08 * (i % 2), -1.72 - 0.17 * i, -1.67 - 0.17 * i), F, "hall_line")
    with S.part("car deck", floor=1) as p:
        p.ground([(16, CAR), (BOW, CAR)], F, BACK, deep=0.56, top="hall_floor", side="hall_cream", lip="deck_lip", ends="a", rim="hall_cream")
        edge_line(p, [(16, CAR), (BOW, CAR)]); seams(p, 16, BOW, CAR - 0.56, CAR - 0.13, F, 4.4)
        rust(p, ((21.2, -1.44, 0.10), (33.6, -1.44, 0.10)), F)
        for y in (0.6, 3.0):                                               # lashing rails let into the floor
            for a, b in ((16.4, 46), ):
                p.wire([(a, y, CAR + 0.004), (b, y, CAR + 0.004)], 0.4); p.wire([(a, y + 0.14, CAR + 0.004), (b, y + 0.14, CAR + 0.004)], 0.4)
    a = [(9.2, CAR), (9.2, 6.0), (F, 6.0), (F, 5.3)]
    inner = [(6.95 - 1.2 * (1 - math.sin(t)), 5.3 - 1.2 * (1 - math.cos(t))) for t in (math.pi / 2 * i / 7 for i in range(8))]
    with S.part("stern frame") as p:
        p.extrude(a + inner + [(6.95, CAR)], "yz", 15.55, 16.0, "hall_cream", side="ferry_steel")
        x = 15.545
        for i in range(9):                                                 # mind your head
            y = F + 0.12 + 0.84 * i
            if y < 5.6:
                p.poly([(x, y, 5.34), (x, y + 0.42, 5.94), (x, y + 0.84, 5.94), (x, y + 0.42, 5.34)][::-1], "hazard")


def hush(p, here):
    """Edges that are there but not drawn: where two pieces meet that should look like one."""
    for f in list(p.f):
        for i, j in zip(f, f[1:] + f[:1]):
            if here(*p.v[i]) and here(*p.v[j]):
                p.wires.append((i, j, 0.0005))


def plate_deck(p, corners, z, top, deep=0.56):
    """A deck in one piece, however many corners it has. corners: (x, y, what the edge from here to the next corner is), seen from above against
    the clock. lip: a pale rim, one sees it from the front. rim: a rim at the side. face: a sharp edge. "": the deck goes on there, or a wall hides it.
    gap: the side of a hatch one jumps over: a broad pale rim. The upright part of it and its red bars are put on by side_bars()."""
    n, L = len(corners), [Vector(q[:2]) for q in corners]
    kind = [q[2] for q in corners]
    wide = [{"lip": RIM, "rim": RIM, "gap": 0.36}.get(k, 0.0) for k in kind]
    into = lambda i: Vector((-(L[(i + 1) % n] - L[i]).y, (L[(i + 1) % n] - L[i]).x)).normalized()
    inner = []
    for i in range(n):                                                     # where the inner edges of both rims meet
        a, b, u, v = into(i - 1), into(i), wide[i - 1], wide[i]
        d = a.x * b.y - a.y * b.x
        inner.append(L[i] + Vector(((u * b.y - v * a.y) / d, (v * a.x - u * b.x) / d)))
    A, C = p.pts([(q.x, q.y, z - deep) for q in L]), p.pts([(q.x, q.y, z) for q in inner])
    B = p.pts([(q.x, q.y, z - RIM) for q in L])
    p.face(C, top)
    for i, k in enumerate(kind):
        j = (i + 1) % n
        if k in ("lip", "rim", "gap"):
            if k != "gap":
                p.face((A[i], A[j], B[j], B[i]), "hall_cream")
            p.face((B[i], B[j], C[j], C[i]), "hall_cream" if k == "rim" else "deck_lip")
        elif k == "face":
            p.face((A[i], A[j], C[j], C[i]), "hall_cream")
    p.face(A[::-1], "hall_cream")


def rim_bars(p, x0, x1, z):
    """The end of a deck at a hatch, from the front: three red bars. The same on both sides and at the same height, so that one sees two rims and a gap."""
    p.stripes(x0, x1, z - 0.50, z - 0.15, F, "hazard", 3, 0.5)


def side_bars(p, x, y0, y1, z, way):
    """The same bars along the side of the hatch. way: 1 its face looks to the right. They are paint on a whole face, for paint throws no shadow:
    if the face itself were made of them, the sun would shine through the deck. The face belongs here and not to the floor: low upright sides of a
    floor are pushed back a little before the hero, and then the dark ceiling below comes through at the front corner."""
    q = [(x, y0, z - 0.56), (x, y1, z - 0.56), (x, y1, z - RIM), (x, y0, z - RIM)]
    p.poly(q if way > 0 else q[::-1], "hall_cream")
    n = round((y1 - y0) / 1.4)
    for i in range(n):
        a, w = y0 + (y1 - y0) * (i + 0.12) / n, (y1 - y0) / n / 2
        q = [(x + way * 0.012, a, z - 0.53), (x + way * 0.012, a + w, z - 0.53), (x + way * 0.012, a + w + 0.28, z - 0.14), (x + way * 0.012, a + 0.28, z - 0.14)]
        p.poly(q if way > 0 else q[::-1], "hazard")


def decks():
    door = 30.5                                                            # here the green steel ends and the wood begins
    with S.part("passenger deck, aft", floor=1) as p:
        plate_deck(p, [(14, F, "lip"), (door, F, ""), (door, BACK, ""), (14, BACK, "rim")], LOUNGE, "ferry_deck")
        hush(p, lambda x, y, z: abs(x - door) < 1e-3 and y < F + RIM + 0.01)
        edge_line(p, [(14.05, LOUNGE), (35.2, LOUNGE)]); seams(p, 14, 37, 6.45, 6.86, F, 4.4)
        rust(p, ((18.3, 6.86, 0.34), (28.6, 6.86, 0.26), (28.75, 6.86, 0.4)), F)
    with S.part("passenger deck, lounge", floor=1) as p:                   # hall and lounge are one floor, with the hatch between them
        plate_deck(p, [(door, F, "lip"), (LOW0, F, "gap"), (LOW0, BACK, ""), (door, BACK, "")], LOUNGE, "wood")
        plate_deck(p, [(LOW1, F, "lip"), (61, F, "rim"), (61, BACK, ""), (LOW1, BACK, "gap")], LOUNGE, "wood")
        hush(p, lambda x, y, z: abs(x - door) < 1e-3 and y < F + RIM + 0.01)
        edge_line(p, [(LOW1 + 1.8, LOUNGE), (60.96, LOUNGE)]); rim_bars(p, LOW0 - 1.65, LOW0 - 0.15, LOUNGE); rim_bars(p, LOW1 + 0.06, LOW1 + 1.56, LOUNGE); seams(p, LOW1, 61, 6.45, 6.86, F, 4.4)
        for y in (0.2, 1.7, 3.2, 4.7, 6.2, 7.7):
            for a, b in ((door + 0.1, LOW0 - 0.4), (46.1 if y < 1.5 else LOW1 + 0.4, 60.8)):
                p.wire([(a, y, LOUNGE + 0.004), (b, y, LOUNGE + 0.004)], 0.28)
        rust(p, ((57.3, 6.86, 0.3), (47.2, 6.86, 0.24)), F)
    with S.part("boat deck, aft", floor=1) as p:
        p.ground(AFT[:-1] + [(37, BOAT)], F, BACK, deep=0.56, top="ferry_deck", ramp="ferry_deck", side="hall_cream", lip="deck_lip", smooth=True, ends="a", rim="hall_cream")
        hush(p, lambda x, y, z: abs(x - 37) < 1e-3)
        edge_line(p, [(22.05, 14)] + AFT[1:-1] + [(39.2, 15)]); rust(p, ((23.4, 13.86, 0.4), (33.2, 14.86, 0.3), (38.4, 14.86, 0.36)), F)
        for x in (24.2, 29.0, 33.4):
            p.wire([(x, F + 0.12, at(AFT, x) + 0.005), (x, BACK, at(AFT, x) + 0.005)], 0.32)
    with S.part("boat deck, forward", floor=1) as p:                       # from the house of the crane to the bow, with the hatch cut out of it
        plate_deck(p, [(37, F, "lip"), (GAP0, F, "gap"), (GAP0, WELL, "face"), (GAP1, WELL, "gap"), (GAP1, F, "lip"), (70, F, "rim"), (70, BACK, ""), (37, BACK, "")], BOAT, "ferry_deck")
        hush(p, lambda x, y, z: abs(x - 37) < 1e-3)
        edge_line(p, [(46.8, BOAT), (69.96, BOAT)]); rim_bars(p, 39.35, 40.85, BOAT); rim_bars(p, 45.06, 46.56, BOAT); seams(p, 46, 70, 14.45, 14.86, F, 4.4); rust(p, ((49.0, 14.86, 0.36), (60.4, 14.86, 0.3), (66.6, 14.86, 0.42)), F)
        for x in (37.0, 50.4, 60.2, 65.0):
            p.wire([(x + 0.01, F + 0.12, BOAT + 0.005), (x + 0.01, BACK, BOAT + 0.005)], 0.32)
        p.stripes(GAP0, GAP1 - 0.14, 14.50, 14.90, WELL, "hazard", 5, 0.5)
    with S.part("bars at the hatches") as p:
        for x, y1, z, way in ((LOW0, BACK, LOUNGE, 1), (LOW1, BACK, LOUNGE, -1), (GAP0, WELL, BOAT, 1), (GAP1, WELL, BOAT, -1)):
            side_bars(p, x, F, y1, z, way)
    with S.part("shade below the open hatch", draw=0) as p:                # the sun falls in at the front only: further back the lifeboat would cut it to shreds on the wall
        p.poly([(GAP0, CUT, 14.42), (GAP1, CUT, 14.42), (GAP1, WELL, 14.42), (GAP0, WELL, 14.42)], "hall_dark")
        p.poly([(LOW0, CUT, 6.42), (LOW1, CUT, 6.42), (LOW1, BACK, 6.42), (LOW0, BACK, 6.42)], "hall_dark")
    ceiling("under the passenger deck, aft", 16.0, LOW0 - 0.1, 6.0, [x for x in CAR_RIBS if x < LOW0]); ceiling("under the passenger deck, forward", LOW1 + 0.1, 60.9, 6.0, [x for x in CAR_RIBS if LOW1 < x < 61])
    ceiling("under the after deck roof", 22.2, 30.0, 13.05, (24.4, 27.0), low=0.3)
    ceiling("under the boat deck, aft", 31.0, 40.9, 14.0, [x for x in TOP_RIBS if x < 41]); ceiling("under the boat deck, forward", 45.1, 67.9, 14.0, [x for x in TOP_RIBS if x > 46.2] + [61.2, 64.4])
    with S.part("under the boat deck, behind the hatch") as p:
        p.box(40.9, 45.1, WELL + 0.1, BACK, 14.0, 14.46, "hall_dark", skip="t")
    with S.part("outer edge of the after deck, from below") as p:
        p.box(14.2, 16.0, F + 0.28, BACK, 6.0, 6.46, "hall_dark", skip="t")
        for y in (F + 0.5, 4.0, 8.4):
            p.extrude([(14.3, 6.0), (15.55, 6.0), (15.55, 4.9)], "xz", y, y + 0.16, "ferry_steel")


def red_way():
    """The broad red line on the walls: along the car deck to the bow, up its wall in a bend, and back along the lounge."""
    y, w = BACK, 0.36
    low, high = 1.02, 8.12
    path = bend([(16.0, 0, low), (67.2, 0, low), (67.2, 0, high), (30.6, 0, high)], 1.6, 8)
    with S.part("red line on the walls") as p:
        for a, b in ((16.0, 31.2), (35.8, 58.0)):
            p.mark(rect(a, b, low - w / 2, low + w / 2), y, "hall_red", 0.012)
        q = [(k[0], k[2]) for k in path if k[0] > 58.0] + [(58.0, high)]
        stroke(p, [(58.0, low)] + [k for k in q if k != (16.0, low)], w, y - 0.006, "hall_red")
        for a, b in ((36.0, LOW0 - 0.05), (LOW1 + 0.05, 58.0)):            # it stops at the hatch: whatever lies level behind the hole looks like something to walk on
            p.mark(rect(a, b, high - w / 2, high + w / 2), y, "hall_red", 0.012)
    for when, s in ((1, 1), (2, -1)):
        with S.part(f"red line, heads {when}", when=when) as p:
            up = ((67.2, 4.6, 90), (62.2, high, 180), (49.0, high, 180), (36.2, high, 180)) if s > 0 else ((62.2, high, 180), (49.0, high, 180), (36.2, high, 0))
            for x, z, a in tuple((x, low, 0 if s > 0 else 180) for x in (29.7, 44.2, 59.6)) + up:      # in the turned room all of them lead to the open hatch
                a = math.radians(a)
                c, d = math.cos(a), math.sin(a)
                p.mark([(x + u * c - v * d, z + u * d + v * c) for u, v in ((-0.42, -0.62), (0.72, 0.0), (-0.42, 0.62))], y - 0.02, "hall_red", 0.012)


def far_side():
    """The far side of the hull: a pale wall with round-cornered ports on the car deck and round windows above."""
    y = BACK
    with S.part("wall of the car deck") as p:
        for u, v in ((16, PAN0), (PAN1, BOW)):
            p.extrude([rect(u, v, CAR, 6.0)] + [rounded(c, d, 1.75, 4.45, 0.75, 6) for c, d in CAR_PORTS if u < c < v], "xz", y, y + 0.25, "ferry_steel", side="ring_side")
        p.box(16, BOW, y - 0.03, y, CAR, 0.66, "ferry_dado", skip="kb")
        for x, h in ((26.6, 1.2), (26.75, 0.6), (39.6, 1.5), (57.0, 0.9), (29.8, 0.8)):
            p.drip(x, 5.95, y, h, "ferry_rust", 0.04)
    with S.part("ports of the car deck") as p:
        for a, b in CAR_PORTS:
            port(p, a, b, 1.75, 4.45, 0.75)
            m = (a + b) / 2
            p.box(m - 0.07, m + 0.07, y + 0.05, y + 0.16, 1.75, 4.45, "ring_side")
    with S.part("wall of the lounge") as p:
        holes = [circle(x, 10.3, 1.12, 32) for x in EYES] + [circle(ROSE[0], ROSE[1], ROSE[2], 44)]
        a, b = PAN0, PAN1
        p.extrude([rect(30.5, a, 6.0, 14.0)], "xz", y, y + 0.25, "ferry_cream", side="ring_side"); p.extrude([rect(b, BOW, 6.0, 14.0)] + holes, "xz", y, y + 0.25, "ferry_cream", side="ring_side")
        for u, v in ((30.5, a), (b, 61.0)):
            p.box(u, v, y - 0.05, y, LOUNGE, 7.72, "wood_dark", skip="kb"); p.box(u, v, y - 0.09, y, 7.72, 7.80, "wood_lip", skip="k")
        for i in range(27):
            x = 31.2 + 1.12 * i
            if not a - 0.05 < x < b + 0.05:
                p.wire([(x, y - 0.055, LOUNGE), (x, y - 0.055, 7.72)], 0.35)
        for x, h in ((45.2, 0.7), (45.35, 1.5), (62.2, 1.1), (66.8, 2.0), (66.95, 1.0)):
            p.drip(x, 13.6, y, h, "wall_drip", 0.04)
    with S.part("lining of the lower hatch", sun=0) as p:                  # darker than the walls beside it, and in one piece: a joint at the height of the deck would look like something to walk on
        p.mark(rect(PAN0, PAN1, CAR, 14.0), y, "hall_teal", 0.005)
    with S.part("round windows") as p:
        for x in EYES:
            eye(p, x, 10.3, 1.12)
        eye(p, *ROSE, w=0.52, n=44, bolts=18)
    with S.part("sky on the glass", sun=0) as p:
        for x in EYES:
            glint(p, x, 10.3, 1.12)
        glint(p, *ROSE)
    ribs("ribs of the car deck", [x for x in CAR_RIBS if not any(a - 0.4 < x < b + 0.4 for a, b in CAR_PORTS)], CAR, 6.0)
    ribs("ribs above the ports", (22.0, 48.2, 51.6), 4.72, 6.0, knee=0.9)
    ribs("ribs behind the lower hatch", WELL_RIBS, CAR, 14.0)
    ribs("ribs of the lounge", [x for x in TOP_RIBS if x != 44.0 and x not in WELL_RIBS], 7.8, 14.0, mat="hall_post"); ribs("rib below the open hatch", (44.0,), 7.8, 14.0, mat="hall_post", knee=0.4)
    with S.part("ribs of the bow") as p:                                   # they lean together towards the bow
        for x0, x1, k in ((61.4, 61.7, 2.6), (67.5, 67.9, 4.6)):
            z0 = CAR
            arc_ = [(BACK - 0.5 - k * (i / 9) ** 2.2, z0 + (14.0 - z0) * (i / 9)) for i in range(10)]
            p.extrude([(BACK, z0), (BACK, 14.0)] + [(a + 0.0, b) for a, b in arc_[::-1]], "yz", x0, x1, "hall_post")
    with S.part("inside of the bow") as p:                                 # the bulkhead at the end of the hall
        p.box(BOW, BOW + 0.4, F + 0.02, BACK + 0.25, CAR, 14.0, "hall_post", skip="r")
        for z in (8.0, 11.0):                                              # only above the housing: lower down their ends would stick out of its front
            p.box(BOW - 0.22, BOW, F + 0.1, BACK, z, z + 0.14, "hall_post", skip="r")
    with S.part("light on the walls", sun=0) as p:
        slanted(p, 24.6, 3.4, y, 25.2, 31.0, 0.66, 5.9); slanted(p, 28.9, 0.7, y, 25.2, 31.0, 0.66, 5.9)
        slanted(p, 54.8, 2.8, y, 54.8, 61.3, 0.66, 5.9); slanted(p, 58.6, 0.6, y, 54.8, 61.3, 0.66, 5.9)
        for x, w in ((38.0, 2.6), (41.6, 0.6)):                            # they run down the tall panel without a break
            slanted(p, x - SUN * (7.8 - 0.66), w, y, 36.2, 45.9, 0.66, 13.6)
        slanted(p, 52.6, 1.3, y, 45.0, 61.0, 7.8, 13.6)
        slanted(p, 58.9, 3.6, y, 58.4, 67.5, CAR, 13.9, lift=0.03); slanted(p, 63.6, 0.8, y, 61.8, 67.5, CAR, 13.9, lift=0.03)


def bow():
    """The bow is not cut open: here one looks at the ship from outside, and here it bears its name."""
    X = lambda z: 71.4 + 0.10 * (z + 2.7) + 0.0062 * (z + 2.7) ** 2                  # the stem at a height
    full = lambda z: 1.55 + 1.35 * max(0.0, min(1.0, (z + 1.5) / 15))               # the flare: fuller the higher
    N = 9
    top = lambda s: 14.0 - 0.9 * s ** 1.6
    def spot(s, z, over=0.0):
        s = max(0.0, min(1.0, s))
        return BOW + (X(z) - BOW) * s, F + 5.2 * s ** full(z) - over
    skin = lambda x, z, over=0.05: spot((x - BOW) / (X(z) - BOW), z, over)[1]
    levels = [WATER - 0.5, -1.56, -1.44, -1.32, 1.5, 4.5, 7.5, 10.5, 12.2, None]
    mats = ["ferry_red", "hall_cream", "stripe"] + ["hall_cream"] * 7
    with S.part("bow", cast=0) as p:                                       # its plates would shade each other by a hair, and that shows as dotted lines
        rows = []
        for z in levels:
            row = []
            for i in range(N + 1):
                s = i / N
                h = top(s) if z is None else min(z, top(s) - 0.05)
                x, y = spot(s, h); row.append((x, y, h))
            rows.append(p.pts(row))
        for A, B, m in zip(rows, rows[1:], mats):
            for i in range(N):
                p.face((A[i], A[i + 1], B[i + 1]), m, True); p.face((A[i], B[i + 1], B[i]), m, True)
        a = [(spot(i / N, top(i / N))[0], spot(i / N, top(i / N))[1], top(i / N) - 0.02) for i in range(N + 1)]
        b = [(x, 7.5 - y, z) for x, y, z in a]
        for i in range(N):
            p.poly([a[i], a[i + 1], b[i + 1], b[i]], "ferry_deck")
        p.tube([(x, y - 0.02, z + 0.02) for x, y, z in a], 0.11, "deck_lip", 8)
        for z in (3.2, 7.2):                                               # plates
            p.wire([(spot(i / 16, z)[0], spot(i / 16, z, 0.012)[1], z) for i in range(17)], 0.4)
        for s, z0, z1 in ((0.36, -1.2, 3.2), (0.62, 3.2, 7.2), (0.80, 7.2, 13.1)):
            p.wire([(spot(s, z0 + (z1 - z0) * i / 6)[0], spot(s, z0 + (z1 - z0) * i / 6, 0.012)[1], z0 + (z1 - z0) * i / 6) for i in range(7)], 0.4)
        p.box(BOW - 0.02, BOW + 0.34, F - 0.05, F + 0.2, WATER - 0.4, 14.0, "ferry_steel")
    with S.part("name on the bow", reads=1) as p:
        i = len(p.v)
        word(p, "イルカ", 69.95, 12.5, 1.42, 0, "ferry_name", 0.13, 0.20)
        p.v[i:] = [(x, skin(x, z), z) for x, _, z in p.v[i:]]
    with S.part("anchor") as p:
        x, z, k = 69.7, 4.9, 0.8
        i, d = len(p.v), 0.02
        p.extrude(circle(x, z + 0.9 * k, 0.42, 18), "xz", -0.02, 0.0, "ferry_steel"); p.extrude(circle(x, z + 0.9 * k, 0.25, 14), "xz", -0.04, -0.02, "under", back=False)
        p.box(x - 0.08, x + 0.08, -0.16, -0.05, z - 1.0 * k, z + 0.8 * k, "navy")
        p.box(x - 0.42 * k, x + 0.42 * k, -0.18, -0.08, z + 0.30 * k, z + 0.44 * k, "navy")
        q = [(x + 0.86 * k * math.cos(math.radians(a)), z + k * (-0.42 + 0.70 * math.sin(math.radians(a)))) for a in range(195, 346, 15)]
        r = [(x + 0.60 * k * math.cos(math.radians(a)), z + k * (-0.28 + 0.52 * math.sin(math.radians(a)))) for a in range(345, 194, -15)]
        p.extrude(q + r, "xz", -0.17, -0.06, "navy")
        for s in (-1, 1):
            p.extrude([(x + s * 0.58 * k, z - 0.50 * k), (x + s * 1.02 * k, z - 0.62 * k), (x + s * 0.92 * k, z - 0.12 * k)], "xz", -0.19, -0.05, "navy")
        a, b = (skin(x + d, z) - skin(x - d, z)) / (2 * d), (skin(x, z + d) - skin(x, z - d)) / (2 * d)       # the plane that touches the hull there
        p.v[i:] = [(u, skin(x, z) + a * (u - x) + b * (w - z) + v, w) for u, v, w in p.v[i:]]


# ================================================================== the landmark
def funnel():
    """The big red funnel. Its trunk runs down through all decks, so one meets it on every floor."""
    box_ = rounded(31.1, 35.9, 4.4, 8.9, 1.2, 5)
    for when, red in ((1, "ferry_red"), (2, "ferry_trunk")):               # in the turned room the sun would only leave a crumb at its foot
        with S.part(f"trunk on the car deck {when}", when=when, sun=2 - when) as p:
            tower(p, box_, [(CAR, 0, 0.10, "hall_dark"), (CAR + 0.3, 0, 0.10, red), (CAR + 0.3, 0, 0, red), (6.0, 0, 0, red)])
            for z in (1.5, 4.55):
                tower(p, box_, [(z, 0, 0.05, red), (z + 0.16, 0, 0.05, red)])
                p.bolts([(32.4 + 0.37 * i, z + 0.08) for i in range(7)], 4.35, 0.035, 0.45)
    with S.part("trunk in the hall", sun=0) as p:                          # the sun only reaches its foot, in crumbs: so it has a calm red of its own
        tower(p, box_, [(LOUNGE, 0, 0.10, "wood_dark"), (LOUNGE + 0.72, 0, 0.10, "ferry_trunk"), (LOUNGE + 0.72, 0, 0, "ferry_trunk"), (14.0, 0, 0, "ferry_trunk")])
        for z in (9.2, 12.5):
            tower(p, box_, [(z, 0, 0.05, "ferry_trunk"), (z + 0.16, 0, 0.05, "ferry_trunk")])
            p.bolts([(32.4 + 0.37 * i, z + 0.08) for i in range(7)], 4.35, 0.035, 0.45)
    for t, z, when, sun in (("C", 1.95, 1, 1), ("C", 1.95, 2, 0), ("B", 9.72, 0, 0)):
        with S.part(f"trunk, {t} {when}", reads=1, when=when, sun=sun) as p:
            letters(p, t, [33.5], z, 2.2, 4.4, "hall_line", 0.17)
    big = rounded(30.4, 36.2, 3.9, 9.0, 1.5, 6)
    lean = lambda z: -0.10 * (z - BOAT)
    with S.part("funnel") as p:
        z = BOAT
        R = [(z, 0.10, "hall_cream"), (z + 0.55, 0.10, "hall_cream"), (z + 0.55, 0, "ferry_red"), (z + 2.4, 0, "hall_cream"), (z + 5.9, 0, "ferry_red"), (z + 7.3, 0, "neon_box"), (z + 9.2, 0, "neon_box"), (z + 9.2, 0.16, "neon_box"), (z + 9.5, 0.16, "neon_box")]
        tower(p, big, [(h, lean(h), g, m) for h, g, m in R])
        for h in (z + 7.3, z + 2.4, z + 5.9):
            tower(p, big, [(h - 0.06, lean(h), 0.04, "ferry_red"), (h + 0.06, lean(h), 0.04, "ferry_red")])
        p.tube([(36.9, 5.0, z + 0.2), (36.9 + lean(z + 6.5), 5.0, z + 6.6), (36.6 + lean(z + 8), 5.6, z + 8.8)], 0.13, "ferry_steel", 10)
        for h in (z + 1.4, z + 3.6, z + 5.8):
            p.box(36.0 + lean(h), 36.95 + lean(h), 5.0, 5.12, h, h + 0.08, "ferry_steel")
    with S.part("dolphin on the funnel") as p:
        dolphin(p, 33.35 + lean(19.2), 19.15, 1.85, 3.9, "ferry_red")
    with S.part("light on the funnel", sun=0) as p:
        for x in (31.9, 34.7):
            p.mark([(x - 0.35, 15.62), (x + 0.35, 15.62), (x + 1.15 - 0.6, 21.9), (x - 1.15 - 0.6, 21.9)], 3.9, "ferry_glow", 0.03)
    with S.part("lamps of the funnel") as p:
        for x in (31.9, 34.7):
            p.box(x - 0.3, x + 0.3, 3.0, 3.3, BOAT, BOAT + 0.26, "frame", top="lamp")
        for q in ((31.0, 3.86, 15.1), (35.6, 3.86, 15.1)):
            p.cyl((q[0], 3.5, 16.0), (q[0], 3.9, 16.0), 0.1, "ferry_steel", 10)
    with S.part("smoke", sun=0, cast=0, line=0) as p:
        x, z = 32.0, 24.9
        for a, b, w, h in ((-0.6, 0.5, 2.0, 0.8), (-2.6, 1.0, 3.0, 0.9), (-5.8, 1.5, 4.4, 0.8)):
            p.mark([(x + a + w * math.cos(t) * (1 + 0.10 * math.sin(3 * t)), z + b + h * math.sin(t) * (1 + 0.2 * math.sin(2 * t + a))) for t in (math.tau * i / 26 for i in range(26))], 7.0 + 0.1 * a, "mist_b")


# ================================================================== the car deck
def parked(p, x, y, z, mat, body="saloon", **how):
    cars.front(p, x, y, z, mat, body=body, **how)


def lorry(p, x, y, z, cab, load, w=2.6, high=4.0, long=5.2, s=1.0, tarp=None):
    """A lorry with its nose to the viewer, or with s under 1 one of the very small ones. tarp: an open bed with something under a cloth."""
    m = x + w / 2
    shadow(p, x - 0.12, x + w + 0.12, y - 0.15, y + long, z)
    if tarp:
        p.box(x + 0.02, x + w - 0.02, y + 1.45 * s, y + long, z + 0.62 * s, z + 1.30 * s, load, skip="b")
        p.extrude([(x + 0.10, z + 1.30 * s), (x + w - 0.10, z + 1.30 * s), (x + w - 0.16, z + high - 0.35), (x + w - 0.55, z + high - 0.05), (m + 0.1, z + high - 0.16), (x + 0.6, z + high), (x + 0.18, z + high - 0.30)], "xz", y + 1.7 * s, y + long - 0.1, tarp)
    else:
        p.extrude(rounded(x - 0.04, x + w + 0.04, z + 0.95 * s, z + high, 0.10, 2), "xz", y + 1.6 * s, y + long, load)
    p.box(x + 0.1, x + w - 0.1, y + 0.4, y + long, z + 0.45 * s, z + 0.95 * s, "under", skip="t")
    q = [(0.10, 0.50), (0, 0.75), (0, 1.42), (0.42, 2.62), (0.60, 2.72), (1.5, 2.72), (1.5, 0.50)]
    p.extrude([(y + a * s, z + b * s) for a, b in q], "yz", x + 0.05, x + w - 0.05, cab)
    lean = lambda t: y + 0.42 * s * (t - 1.42) / 1.2                       # the front window leans back

    def pane(q, mat, lift):
        p.poly([(a, lean(t) - lift, z + t * s) for a, t in q], mat)
    pane([(x + 0.18, 1.54), (x + w - 0.18, 1.54), (x + w - 0.18, 2.50), (x + 0.18, 2.50)], "frame", 0.012); pane([(x + 0.27, 1.63), (x + w - 0.27, 1.63), (x + w - 0.27, 2.41), (x + 0.27, 2.41)], "ferry_glass", 0.022)
    pane([(x + 0.5, 1.63), (x + 0.85, 1.63), (x + 1.35, 2.41), (x + 1.0, 2.41)], "hall_ray", 0.032)
    for a in (m - 0.85 * s, m + 0.12):
        p.wire([(a, lean(1.62) - 0.035, z + 1.62 * s), (a + 0.65 * s, lean(1.9) - 0.035, z + 1.90 * s)], 0.8)
    p.box(x, x + w, y - 0.10, y + 0.2, z + 0.42 * s, z + 0.72 * s, "ferry_steel", skip="k")
    p.mark(rect(m - 0.62 * s, m + 0.62 * s, z + 0.86 * s, z + 1.30 * s), y, "frame")
    for i in range(1, 4):
        p.wire([(m - 0.6 * s, y - 0.012, z + (0.86 + 0.11 * i) * s), (m + 0.6 * s, y - 0.012, z + (0.86 + 0.11 * i) * s)], 0.5)
    for k in (-1, 1):
        c = m + k * (w / 2 - 0.38)
        p.extrude(circle(c, z + 1.08 * s, 0.20, 12), "xz", y - 0.05, y, "ferry_steel", back=False); p.mark(circle(c, z + 1.08 * s, 0.14, 10), y - 0.05, "vend_glow", 0.006)
        a, b = m + k * (w / 2 - 0.32), m + k * (w / 2 + 0.13)
        p.box(a - 0.18, a + 0.18, y + 0.45 * s, y + 1.35 * s, z, z + 0.62 * s, "neon_box", skip="tb")
        p.box(b - 0.08, b + 0.08, y + 0.3, y + 0.36, z + 1.7 * s, z + 2.35 * s, "frame"); p.box(min(b, a), max(b, a), y + 0.31, y + 0.35, z + 2.2 * s, z + 2.26 * s, "frame")
    p.mark(rect(m - 0.3, m + 0.3, z + 0.49 * s, z + 0.66 * s), y - 0.10, "sign", 0.008)


def wheel(p, x, y, z, r, w):
    """A lorry's wheel seen from the side: a dark tyre, a pale rim, a hub."""
    c = z + r
    p.extrude(circle(x, c, r, 20), "xz", y, y + w, "neon_box", back=False); p.mark(circle(x, c, r * 0.64, 16), y, "ferry_steel", 0.008); p.mark(circle(x, c, r * 0.30, 10), y, "navy_edge", 0.016)
    p.bolts([(x + r * 0.47 * math.cos(math.tau * i / 6), c + r * 0.47 * math.sin(math.tau * i / 6)) for i in range(6)], y - 0.01, 0.03, 0.4)


def strap(p, a, b):
    """A car is lashed to the deck."""
    p.tube([a, b], 0.022, "cloth_c", 5)
    p.box(b[0] - 0.09, b[0] + 0.09, b[1] - 0.06, b[1] + 0.06, b[2], b[2] + 0.05, "frame")


def low_loader():
    """An empty trailer, seen from its side. She runs over its bed."""
    x0, x1, z = 20.0, 28.0, 0.0
    with S.part("low loader", floor=1) as p:
        p.slab([(x0, F), (x1, F), (x1, 1.5), (x0, 1.5)], z, 0.34, top="wood", side="navy_edge", rim="navy_edge")
        for i in range(1, 16):
            p.wire([(x0 + 0.5 * i, F + 0.14, z + 0.005), (x0 + 0.5 * i, 1.38, z + 0.005)], 0.3)
        p.stripes(x0 + 0.1, x0 + 1.4, z - 0.30, z - RIM - 0.03, F, "vend_a", 3, 0.6); p.stripes(x1 - 1.5, x1 - 0.2, z - 0.30, z - RIM - 0.03, F, "vend_a", 3, 0.6)
    with S.part("low loader, wheels") as p:
        shadow(p, x0 + 0.1, x1 - 0.1, F + 0.05, 1.7, CAR)
        p.box(x0 + 0.2, x1 - 0.2, F + 0.30, 1.2, CAR + 0.36, z - 0.34, "under", skip="t")
        for x in (24.75, 25.55, 26.35):
            wheel(p, x, F + 0.14, CAR, 0.355, 0.4)
        for x in (21.2, 21.55):                                            # it stands on two legs
            p.box(x - 0.07, x + 0.07, F + 0.2, F + 0.36, CAR + 0.05, z - 0.34, "ferry_steel"); p.box(x - 0.2, x + 0.2, F + 0.1, F + 0.5, CAR, CAR + 0.06, "frame")
        p.mark(rect(27.35, 27.75, -0.62, -0.46), F + 0.30, "stripe")


def hold():
    """What stands behind the lane on the car deck."""
    z = CAR
    with S.part("cars on board", line=0.9) as p:
        lorry(p, 17.0, 3.7, z, "hall_cab", "hall_cream", 2.0, 2.65, 4.2, 0.76)
        strap(p, (17.4, 3.7, z + 0.55), (16.9, 2.9, z)); strap(p, (18.9, 3.7, z + 0.55), (19.4, 2.9, z))
    with S.part("lorries on board", line=0.95) as p:
        lorry(p, 20.2, 3.8, z, "hall_cream", "ferry_steel", 2.0, 2.05, 4.2, 0.76, "hall_teal"); lorry(p, 23.1, 3.6, z, "ferry_steel", "ferry_steel", 2.0, 2.0, 4.2, 0.76, "hall_gold")
        lorry(p, 26.4, 3.6, z, "hall_teal", "hall_cream"); dolphin(p, 27.7, z + 3.38, 0.62, 5.2, "hall_teal")
    with S.part("behind the trunk") as p:                                  # fish on its way to the market
        for x, h in ((37.0, 4), (38.05, 3), (39.1, 2)):
            for i in range(h):
                p.box(x + 0.04 * (i % 2), x + 0.96 + 0.04 * (i % 2), 5.6, 6.5, z + 0.50 * i, z + 0.50 * i + 0.48, "hall_cream" if (i + round(x)) % 3 else "hall_teal", top="ferry_glass")
                p.mark(rect(x + 0.32, x + 0.70, z + 0.50 * i + 0.24, z + 0.50 * i + 0.34), 5.6, "neon_box", 0.006)
        shadow(p, 36.9, 40.3, 5.2, 6.6, z)
    sacks()
    transporter()


def sacks():
    """Mail, right under the hatches: a low crate in the lane and a heap behind it. In the turned room, where the way goes down here, a full net hangs
    on the hook of the crane. In the normal room there is no net: whoever had fallen took it for the way back up, and nothing holds her there. The hook
    is drawn up under the tip of the crane."""
    z = CAR
    with S.part("crate under the hatch", floor=1) as p:
        p.slab([(40, F), (43, F), (43, 1.3), (40, 1.3)], 0.0, 0.16, top="wood", side="wood_lip", lip="wood_lip", rim="wood_dark")
        p.box(40.08, 42.92, F + 0.06, 1.26, z + 0.16, -0.16, "wood", skip="t")
        for i in range(1, 4):
            p.wire([(40.08, F + 0.05, z + 0.16 + 0.17 * i), (42.92, F + 0.05, z + 0.16 + 0.17 * i)], 0.45)
        for x in (40.08, 41.39, 42.70):
            p.box(x, x + 0.22, F + 0.01, F + 0.06, z + 0.16, -0.16, "wood_dark", skip="k"); p.box(x - 0.04, x + 0.28, F + 0.05, 1.26, z, z + 0.16, "wood_dark")
    with S.part("mail sacks") as p:
        r = random.Random(8)
        shadow(p, 39.2, 45.4, 1.9, 4.4, z)
        for x, y, h, k in ((39.9, 3.3, 0, 1.0), (41.0, 3.5, 0, 1.1), (42.2, 3.3, 0, 1.0), (43.4, 3.5, 0, 1.1), (44.5, 3.2, 0, 0.95), (40.5, 3.6, 0.72, 0.95), (41.7, 3.7, 0.75, 1.0), (42.9, 3.6, 0.74, 0.95)):
            sack(p, x, y, z + h, k, r)
    x, y, h = 41.6, 2.2, 1.60                                              # the net: its middle, and its lowest point
    top = h + 3.95                                                         # the wheel of the block
    with S.part("net on the hook", when=2, cast=0) as p:
        r = random.Random(3)
        for u, v, d, k in ((-0.05, 0.95, 0.30, 1.35), (-0.62, 0.45, 0.14, 1.30), (0.66, 0.50, 0.14, 1.30), (0.02, 0.0, 0.0, 1.45)):
            sack(p, x + u, y + d, h + v, k, r)
        for i, u in enumerate((-1.36, -0.98, -0.52, 0.0, 0.52, 0.98, 1.36)):                                                 # thin ropes that meet at the hook
            foot = -0.02 + 0.30 * (abs(u) / 1.36) ** 2
            p.wire([(x + u * 0.72, y - 0.62, h + foot), (x + u * 0.96, y - 0.64, h + 0.45), (x + u, y - 0.62, h + 0.95), (x + u * 0.78, y - 0.55, h + 1.65), (x + u * 0.36, y - 0.40, h + 2.35), (x, y - 0.1, top - 1.0)], 1.0)
        for v, w in ((0.32, 1.24), (0.78, 1.36), (1.24, 1.24), (1.70, 1.0)):
            p.wire([(x + w * (i / 6 - 1), y - 0.63, h + v - 0.10 * (1 - (i / 6 - 1) ** 2)) for i in range(13)], 0.8)
        hook(p, x, y, top)
    with S.part("lamp on the hook", when=2, cast=0) as p:                  # two spots on a bar across the block: the net hangs in their light
        p.box(x - 0.86, x + 0.86, y - 0.06, y + 0.06, top - 0.04, top + 0.06, "frame")
        for u in (-0.78, 0.78):
            p.extrude([(x + u - 0.25, top - 0.41), (x + u + 0.25, top - 0.41), (x + u + 0.13, top - 0.04), (x + u - 0.13, top - 0.04)], "xz", y - 0.22, y + 0.22, "hall_cab"); p.box(x + u - 0.20, x + u + 0.20, y - 0.18, y + 0.18, top - 0.48, top - 0.41, "lamp")
    with S.part("lamp on the hook, light in the air", when=2, sun=0) as p:
        shine(p, x, 3.02, top - 0.45, CAR, 1.9, 5.0)
    with S.part("light on the crate", sun=0, floor=1) as p:                # from the spots on the hook, in the normal room from the lamp at the rim of the hatch
        lit_floor(p, 41.5, -0.05, 0.0, 1.42, 1.22)
    with S.part("ropes through the hatches", when=2) as p:                 # both hatches lie over each other only between x 41 and 42
        for s in (-0.12, 0.12):
            p.cyl((x + s, y, top + 0.15), (41.9 + s, y, 24.35), 0.035, "frame", 6)
    with S.part("hook of the crane, drawn up", when=1, cast=0) as p:
        hook(p, 42.13, y, 23.25); p.wire([(42.13, y, 23.55), (42.13, y, 24.3)], 0.9)


def hook(p, x, y, z):
    """The block of the crane and its hook. z: the middle of the wheel."""
    p.tube([(x, y, z - 0.30), (x + 0.02, y, z - 0.63), (x + 0.2, y, z - 0.83), (x, y, z - 1.03), (x - 0.18, y, z - 0.89)], 0.07, "frame", 6)
    p.extrude(circle(x, z, 0.34, 18), "xz", y - 0.16, y + 0.16, "hall_cab"); p.mark(circle(x, z, 0.12, 12), y - 0.16, "frame")


def sack(p, x, y, z, k, r):
    """A full mail sack: lying, with a tied neck."""
    n, w, h = 14, 0.66 * k, 0.40 * k
    q = [(x + w * math.cos(t) * (1 + r.uniform(-0.04, 0.04)), z + h + h * math.sin(t) * (1.0 if math.sin(t) > -0.6 else 0.94)) for t in (math.tau * i / n for i in range(n))]
    p.extrude(q, "xz", y - 0.38 * k, y + 0.38 * k, r.choice(("hall_gold", "ferry_cream", "hall_gold", "ferry_steel")), smooth=False)
    p.wire([(x - 0.30 * k, y - 0.39 * k, z + h * 1.3), (x - 0.05 * k, y - 0.39 * k, z + h * 1.05), (x + 0.30 * k, y - 0.39 * k, z + h * 1.25)], 0.5)
    p.mark(rect(x - 0.10 * k, x + 0.20 * k, z + h * 0.55, z + h * 0.85), y - 0.38 * k, "hall_teal", 0.006)


def transporter():
    """A lorry that carries cars. The tail of its upper deck is let down: she runs up it and over the roof of the cab."""
    z = CAR
    with S.part("transporter, upper deck", floor=1) as p:
        p.ground(RAMP, F, 1.5, deep=0.26, top="deck", ramp="deck", side="hall_teal", lip="deck_lip", smooth=True, ends="b", rim="hall_teal")
        edge_line(p, [(46.7, at(RAMP, 46.7)), (55, 2), (64, 2)], 0.155, 0.075)
        for i in range(17):
            x = 46.7 + 0.5 * i
            p.wire([(x, F + 0.2, at(RAMP, x) + 0.006), (x, 1.4, at(RAMP, x) + 0.006)], 0.3)
        for i in range(9):
            x = 55.5 + 0.95 * i
            p.wire([(x, F + 0.2, 2.006), (x, 1.4, 2.006)], 0.3)
    with S.part("transporter, frame") as p:
        shadow(p, 46.4, 63.9, F + 0.02, 1.9, z)
        p.extrude([(47.6, z + 0.02), (54.6, z + 0.02), (54.6, 1.12), (48.2, z + 0.10)], "xz", 1.0, 1.3, "under", back=False)
        p.box(50.4, 60.5, F + 0.10, 1.4, z + 0.52, z + 0.74, "hall_teal", top="deck")                                          # its lower deck
        p.box(50.6, 60.4, F + 0.4, 1.2, z + 0.34, z + 0.52, "under", skip="t")
        for x in (52.9, 55.05, 60.15):
            for y in (F + 0.10, 1.24):
                p.box(x - 0.09, x + 0.09, y, y + 0.16, z + 0.7, at(RAMP, x) - 0.24, "hall_teal")
        p.extrude([(52.95, z + 0.76), (53.15, z + 0.76), (55.02, 1.5), (54.82, 1.5)], "xz", F + 0.12, F + 0.22, "hall_teal")
        p.tube([(51.2, F + 0.24, z + 0.85), (54.3, F + 0.24, 1.42)], 0.085, "ferry_steel", 10); p.tube([(51.2, F + 0.24, z + 0.85), (52.6, F + 0.24, at([(51.2, z + 0.85), (54.3, 1.42)], 52.6))], 0.13, "navy_edge", 10)
        for x in (51.6, 52.55):
            wheel(p, x, F + 0.06, z, 0.44, 0.45)
        wheel(p, 59.5, F + 0.06, z, 0.44, 0.45)
        for x in (56.6, 58.0):
            p.mark(rect(x, x + 0.5, z + 0.58, z + 0.68), F + 0.10, "vend_a")
    with S.part("car on the transporter", line=0.95) as p:
        at_ = cars.along(57.45, F + 0.32, z + 0.74, 2.1, 1)
        with cars.Car(p, at_, 2.1, "hall_cream", "rnt") as c:
            cars.saloon(c, -2.15, 2.35, -0.95, 0.55, 1.62)
    with S.part("transporter, cab") as p:
        x0, x1, y = 60.75, 63.8, F + 0.08
        q = [(x0, z + 0.45), (61.55, z + 0.45)] + [(62.1 + 0.55 * math.cos(math.radians(a)), z + 0.44 + 0.55 * math.sin(math.radians(a))) for a in range(180, -1, -20)] + [(x1 - 0.08, z + 0.45), (x1, z + 0.7), (x1 - 0.06, z + 1.45), (x1 - 0.42, z + 2.56), (x1 - 0.6, z + 2.66), (x0, z + 2.66)]
        p.extrude(q, "xz", y, -0.62, "hall_cream"); p.box(x0 + 0.1, x1 - 0.3, -0.62, 1.3, z + 0.3, z + 1.7, "under", skip="t")
        p.mark([(61.45, z + 1.42), (63.42, z + 1.42), (63.12, z + 2.42), (61.45, z + 2.42)], y, "frame"); p.mark([(61.53, z + 1.49), (63.30, z + 1.49), (63.05, z + 2.35), (61.53, z + 2.35)], y, "ferry_glass", 0.012)
        p.mark([(61.9, z + 1.49), (62.3, z + 1.49), (62.75, z + 2.35), (62.35, z + 2.35)], y, "hall_ray", 0.02)
        p.wire([(61.35, y - 0.01, z + 0.5), (61.35, y - 0.01, z + 2.5)], 0.5); p.wire([(62.75, y - 0.01, z + 0.75), (63.5, y - 0.01, z + 1.4)], 0.5)
        p.mark(rect(x0, x1 - 0.02, z + 1.16, z + 1.28), y, "stripe"); p.box(61.45, 61.75, y - 0.03, y, z + 1.0, z + 1.06, "frame")
        p.box(x1 - 0.12, x1 + 0.06, y - 0.02, 1.42, z + 0.40, z + 0.70, "ferry_steel"); p.box(x1 - 0.14, x1 + 0.0, y - 0.01, y + 0.4, z + 0.84, z + 1.04, "lamp")
        p.box(x0 - 0.2, x0 - 0.06, F + 0.2, F + 0.34, z + 0.7, 1.7, "ferry_steel")
        wheel(p, 62.1, F + 0.10, z, 0.44, 0.45)


def hold_light():
    """The lamps of the car deck, and the light that falls through both hatches."""
    with S.part("lamps of the car deck", sun=0, cast=0) as p:              # no shadow: the sun that falls in through the hatch would throw a dish on the red trunk
        for x in (39.7, ):
            cage_lamp(p, x, BACK, 5.0)
        for x in (18.2, 25.4, 36.2, 49.8, 57.6):
            dish(p, x, 1.9, 4.75, 6.0)
    with S.part("lamps of the car deck, light", sun=0) as p:
        for x, a, b in ((39.7, 36.2, 45.7), ):
            lit_wall(p, x, BACK, CAR, 4.8, 2.2, a, b)
        for x, f in ((18.2, CAR), (25.4, CAR), (36.2, CAR), (49.8, 0.27), (57.6, 2.0)):
            shine(p, x, 1.9, 4.68, f)
    with S.part("lamps of the car deck, on the floor", sun=0, floor=1) as p:
        for x in (18.2, 36.2):
            lit_floor(p, x, 1.4, CAR)
        lit_floor(p, 25.4, 0.0, 0.0, 2.5, 1.3)
        p.poly([(30.3, 1.0, CAR + 0.014), (31.55, 1.0, CAR + 0.014), (32.55, 4.2, CAR + 0.014), (31.3, 4.2, CAR + 0.014)], "ferry_shaft")
    with S.part("lamp at the rim of the hatch", when=1, sun=0, cast=0) as p:                                                  # in the turned room the lamps on the hook do its work
        dish(p, 42.9, 1.9, 4.75, 6.0)
    with S.part("lamp at the rim of the hatch, light", when=1, sun=0) as p:
        shine(p, 42.9, 1.9, 4.68, CAR)
    with S.part("light through the hatches", sun=0) as p:                  # what passes between the lower corners of both rims, in one piece from the roof to the car deck
        a, b = lambda h: LOW0 - 0.1 + SUN * (h - 6.0), lambda h: GAP1 + 0.1 + SUN * (h - 14.0)
        p.mark([(a(CAR), CAR), (b(CAR), CAR), (b(14.9), 14.9), (a(14.9), 14.9)], 2.7, "ferry_shaft")


# ================================================================== the bow hall
def bow_hall():
    """Here the bow door is lifted, by a machine as big as a house. The hall is as high as two decks and turns her round."""
    x0, x1, z = 64.0, BOW, 5.0
    with S.part("machinery of the bow door", floor=1) as p:
        p.slab([(x0, F), (x1, F), (x1, 3.4), (x0, 3.4)], z, 0.5, top="deck", side="hall_cream", lip="deck_lip", rim="hall_cream")
        edge_line(p, [(x0 + 0.05, z), (x1, z)], 0.24, 0.10)
    with S.part("machinery of the bow door, front") as p:
        y = F + 0.12
        p.box(x0 + 0.08, x1, y, 3.3, CAR, z - 0.5, "ferry_dado", skip="tb", left="hall_post")
        shadow(p, x0 - 0.5, x0 + 0.1, F, 3.4, CAR)
        for a, b in ((x0 + 0.42, x0 + 1.86), (x0 + 2.16, x0 + 3.60)):      # louvred doors
            p.extrude(rounded(a, b, CAR + 0.32, 1.62, 0.12, 3), "xz", y - 0.05, y, "ring_side")
            for i in range(9):
                h = CAR + 0.55 + 0.21 * i
                p.mark(rect(a + 0.16, b - 0.16, h, h + 0.09), y - 0.05, "under", 0.006)
        p.box(x0 + 0.08, x1, y - 0.10, y, 1.88, 2.10, "ferry_dado", skip="k")
        c, h = x0 + 2.0, 3.24                                              # the great wheel that winds up the chain
        p.extrude(circle(c, h, 1.06, 28), "xz", y - 0.04, y, "under"); p.extrude([circle(c, h, 0.98, 28), circle(c, h, 0.72, 24)], "xz", y - 0.22, y - 0.04, "hall_cab")
        for i in range(6):
            a = math.tau * (i + 0.25) / 6
            d = (math.cos(a), math.sin(a)); e = (-d[1] * 0.075, d[0] * 0.075)
            p.extrude([(c + d[0] * 0.1 + e[0], h + d[1] * 0.1 + e[1]), (c + d[0] * 0.1 - e[0], h + d[1] * 0.1 - e[1]), (c + d[0] * 0.76 - e[0], h + d[1] * 0.76 - e[1]), (c + d[0] * 0.76 + e[0], h + d[1] * 0.76 + e[1])], "xz", y - 0.18, y - 0.06, "hall_cab")
        p.extrude(circle(c, h, 0.24, 12), "xz", y - 0.28, y - 0.04, "hall_cab"); p.bolts([(c + 0.85 * math.cos(math.tau * i / 12), h + 0.85 * math.sin(math.tau * i / 12)) for i in range(12)], y - 0.22, 0.045, 0.45)
        for i in range(3):                                                 # nobody drives into its corner
            p.mark([(x0 + 0.09, CAR + 0.1 + 0.52 * i), (x0 + 0.36, CAR + 0.28 + 0.52 * i), (x0 + 0.36, CAR + 0.54 + 0.52 * i), (x0 + 0.09, CAR + 0.36 + 0.52 * i)], y, "hazard", 0.008)
    with S.part("rams of the bow door") as p:                              # two pistons that push it up
        for y in (4.6, ):
            p.tube([(65.2, y, 4.9), (66.6, y, 9.2)], 0.30, "ferry_dado", 14); p.tube([(66.6, y, 9.2), (67.9, y, 13.2)], 0.17, "ferry_steel", 12)
            p.cyl((66.55, y, 9.05), (66.66, y, 9.38), 0.37, "hall_cab", 14); p.box(64.7, 65.7, y - 0.45, y + 0.45, CAR, 5.0, "ferry_dado")
        p.tube(bend([(65.0, 4.2, 5.0), (65.0, 4.2, 6.2), (65.7, 4.2, 6.9)], 0.3), 0.05, "cable", 6)
    with S.part("lamps of the bow hall", sun=0) as p:
        cage_lamp(p, 64.2, BACK, 6.7)
        dish(p, 65.6, 1.6, 11.6, 14.0, 0.62)
    with S.part("lamps of the bow hall, light", sun=0) as p:
        lit_wall(p, 64.2, BACK, CAR, 6.5, 2.6, 61.75, 67.5); shine(p, 65.6, 1.6, 11.52, 5.0, 0.9, 5.2)
    with S.part("lamps of the bow hall, on the floor", sun=0, floor=1) as p:
        lit_floor(p, 66.0, 0.6, 5.0, 1.9, 1.8)
    with S.part("rail at the end of the lounge") as p:
        side_rail(p, 60.86, 3.0, 8.8, LOUNGE)
    plate("sign at the turn", 60.3, 3.0, 9.5, 180, 180, 0.72, post=LOUNGE)


# ================================================================== the lounge
def lounge():
    z = LOUNGE
    with S.part("tatami", floor=1) as p:                                   # a low stage behind the lane: here one takes off one's shoes and sleeps
        x0, x1, y0, y1 = 48.0, 57.6, 3.6, 8.5
        p.box(x0, x1, y0, y1, z, z + 0.42, "wood_dark", top="ferry_tatami", front="wood"); shadow(p, x0 - 0.1, x1 + 0.1, y0 - 0.35, y0, z)
        for i in range(1, 5):
            x = x0 + (x1 - x0) * i / 5
            p.poly([(x - 0.05, y0 + 0.05, z + 0.426), (x + 0.05, y0 + 0.05, z + 0.426), (x + 0.05, y1, z + 0.426), (x - 0.05, y1, z + 0.426)], "neon_box")
        p.poly([(x0, 6.0, z + 0.428), (x1, 6.0, z + 0.428), (x1, 6.1, z + 0.428), (x0, 6.1, z + 0.428)], "neon_box")
    with S.part("on the tatami") as p:
        h = z + 0.42
        p.box(51.3, 54.1, 4.9, 6.1, h + 0.42, h + 0.52, "wood_lip", front="wood", top="wood")                                  # a low table
        for x in (51.5, 53.8):
            p.box(x, x + 0.12, 5.0, 5.12, h, h + 0.42, "wood_dark"); p.box(x, x + 0.12, 5.9, 6.0, h, h + 0.42, "wood_dark")
        p.lathe(52.4, 5.4, [(0.14, h + 0.52), (0.20, h + 0.62), (0.18, h + 0.76), (0.08, h + 0.80)], "banner", 14); p.tube([(52.58, 5.4, h + 0.62), (52.74, 5.4, h + 0.76)], 0.03, "banner", 6)
        for x in (52.95, 53.3):
            p.lathe(x, 5.35, [(0.06, h + 0.52), (0.09, h + 0.64)], "hall_cream", 10)
        for x, m in ((50.5, "hall_teal"), (54.6, "banner"), (52.6, "hall_cab")):                                              # cushions
            y = 4.6 if x == 52.6 else 5.4
            if x != 52.6:
                p.extrude(rounded(x - 0.42, x + 0.42, h, h + 0.16, 0.07, 2), "xz", y - 0.4, y + 0.4, m)
        for i, m in enumerate(("hall_cream", "hall_teal", "hall_cream", "hall_cab")):                                         # blankets in the corner
            p.extrude(rounded(55.7, 57.3, h + 0.20 * i, h + 0.19 + 0.20 * i, 0.08, 2), "xz", 6.6, 7.8, m)
        p.extrude(rounded(55.95, 56.75, h + 0.80, h + 1.04, 0.11, 4), "xz", 6.7, 7.4, "hall_cream")
        for x, m in ((48.6, "neon_box"), (49.1, "banner"), (49.6, "hall_teal")):                                              # shoes in front of it
            for k in (0, 0.17):
                p.box(x + k, x + 0.12 + k, 3.2, 3.5, z, z + 0.10, m)
    with S.part("lamps of the lounge", sun=0) as p:
        for x in (49.5, 53.4, 57.2):
            globe(p, x, 4.0, 12.1, 13.55)
    with S.part("lamps of the lounge, light", sun=0) as p:
        for x in (49.5, 53.4, 57.2):
            shine(p, x, 4.0, 11.75, z + 0.43, 0.6, 4.4)
        for x in (45.7, ):
            lit_wall(p, x, BACK, 7.8, 12.6, 1.5, 44.2, 60.8); cage_lamp(p, x, BACK, 12.8)
    with S.part("lamps of the lounge, on the floor", sun=0, floor=1) as p:
        for x in (48.4, 54.6):
            lit_floor(p, x, 1.2, z, 2.6, 1.9)
    with S.part("seats by the window") as p:                               # a bench along the wall, and a clock over it
        for a, b in ((58.2, 60.6), (45.4, 47.9)):
            p.box(a, b, 7.6, 8.4, z + 0.42, z + 0.60, "banner"); p.box(a, b, 8.4, 8.7, z + 0.42, z + 1.30, "banner"); p.box(a + 0.1, b - 0.1, 7.75, 8.6, z, z + 0.42, "wood_dark")
    with S.part("rain through the hatch", sun=0) as p:
        for a, b in ((41.05, 41.35), (41.7, 43.85)):                       # it comes in between the two rims and goes on to the floor beyond the lower hatch
            d = SUN * (14.98 - z)
            p.mark([(a - d, z), (b - d, z), (b, 14.98), (a, 14.98)], 2.7, "ferry_shaft")
    ramp(); vending(); boards_below(); deckhouse()


def ramp():
    """The cover of the lower hatch lies at its rim as a ramp, h 7 to 8: one runs up it and jumps from its upper end. Yellow chevrons and an arrow point to
    the hatch: across it in the normal room, into it in the turned one."""
    z, y0, ya, yb, foot = LOUNGE, F + 0.2, F + 0.2 + RIM, 1.5, 45.64       # the grid's ramp ends at 46; the last bit of it would lie in the deck
    ym, up = (ya + yb) / 2, lambda x: min(z + 1.0, z + (46.0 - x) / 3)
    low = lambda x: z - 0.12 * max(0.0, 1 - (x - LOW1) / 0.36)             # the rim of the deck below it is bevelled
    with S.part("ramp at the hatch", floor=1) as p:
        pool = {}

        def at_(*q):
            k = tuple(round(u, 4) for u in q)
            if k not in pool:
                pool[k] = p.pts([q])[0]
            return pool[k]

        def quad(mat, *q):
            i = [at_(*k) for k in q]
            i = [k for n, k in enumerate(i) if k != i[n - 1]]
            if len(i) > 2:
                p.face(i, mat)
        lines, mats = [(43.0, 43.0)], ["deck"]                             # chevrons: at the sides, in the middle. They are pieces of the plate, not paint on it
        for c in (43.30, 44.02, 44.74):
            lines += [(c + 0.42, c), (c + 0.70, c + 0.28)]; mats += ["hall_cab", "deck"]
        lines.append((foot, foot))
        quad("deck", (LOW1 + RIM, ya, z + 1), (LOW1 + 0.36, ya, z + 1), (43.0, ya, z + 1), (43.0, ym, z + 1), (43.0, yb, z + 1), (LOW1 + RIM, yb, z + 1))
        for (a, am), (b, bm), m in zip(lines, lines[1:], mats):
            quad(m, (a, ya, up(a)), (b, ya, up(b)), (bm, ym, up(bm)), (am, ym, up(am))); quad(m, (am, ym, up(am)), (bm, ym, up(bm)), (b, yb, up(b)), (a, yb, up(a)))
        side = [LOW1, LOW1 + 0.36] + [a for a, _ in lines]
        for a, b in zip(side, side[1:]):                                   # the pale lip along the front, and the front below it
            c = max(a, LOW1 + RIM)
            quad("deck_lip", (a, y0, up(a) - RIM), (b, y0, up(b) - RIM), (b, ya, up(b)), (c, ya, up(c)))
            quad("hall_teal", (a, y0, low(a)), (b, y0, low(b)), (b, y0, up(b) - RIM), (a, y0, up(a) - RIM))
        quad("deck_lip", (LOW1, yb, z + 1 - RIM), (LOW1, y0, z + 1 - RIM), (LOW1 + RIM, ya, z + 1), (LOW1 + RIM, yb, z + 1))
        quad("hall_teal", (LOW1, yb, low(LOW1)), (LOW1, y0, low(LOW1)), (LOW1, y0, z + 1 - RIM), (LOW1, yb, z + 1 - RIM))
        quad("deck_lip", (foot, y0, z), (foot, yb, z), (foot, yb, up(foot)), (foot, ya, up(foot)))
    with S.part("ramp at the hatch, its arrow") as p:                      # not in the part one walks on: there thin things shine through each other
        arrow_on(p, 43.04, z + 0.43, 0.60, y0, 180)


def globe(p, x, y, z, hang, r=0.36):
    p.cyl((x, y, z + r), (x, y, hang), 0.025, "frame", 4, caps=False); p.cyl((x, y, z + r * 0.92), (x, y, z + r * 1.18), 0.15, "hall_cab", 12)
    p.lathe(x, y, [(r * math.cos(a), z + r * math.sin(a)) for a in (math.radians(-75 + 30 * i) for i in range(6))], "lamp", 14)


def vending():
    """Two machines and a bin on the near side of the lower hatch, never behind it. The lamp beyond it lights the place where she lands; in the turned room it
    is not there, for then one is meant to go down, and the light is over the hole (boards_below)."""
    z = LOUNGE
    with S.part("machines") as p:
        shadow(p, 42.95, 45.95, 4.9, 6.4, z)
        drinks(p, 43.15, 5.4, 6.3, z, "stripe", "vend_a"); drinks(p, 44.55, 5.4, 6.3, z)
        p.cyl((46.25, 5.9, z), (46.25, 5.9, z + 0.8), 0.25, "unit", 16); p.cyl((46.25, 5.9, z + 0.8), (46.25, 5.9, z + 0.87), 0.27, "frame", 16)
    with S.part("machines, light", sun=0, floor=1) as p:
        lit_floor(p, 44.45, 4.4, z, 2.0, 0.9)
    with S.part("lamp beyond the lower hatch", when=1, sun=0, cast=0) as p:
        dish(p, 35.2, 1.9, 12.5, 14.0)
    with S.part("lamp beyond the lower hatch, light", when=1, sun=0) as p:
        p.mark([(32.7, z), (LOW0 - 0.05, z), (35.55, 12.42), (34.85, 12.42)], 1.9, "hall_cone")
    with S.part("lamp beyond the lower hatch, on the floor", when=1, sun=0, floor=1) as p:
        p.poly([(min(LOW0 - 0.02, 34.7 + 2.6 * math.cos(math.tau * i / 28)), 1.2 + 1.9 * math.sin(math.tau * i / 28), z + 0.014) for i in range(28)], "hall_pool")
    plate("sign over the hatch", 46.9, 2.6, 11.5, 180, 225, 0.72, hang=14.0)


def deckhouse():
    """The wall between the hall and the after deck, with the door in it."""
    z = LOUNGE
    with S.part("deckhouse") as p:
        a = [(F, 14.0), (F, 11.0), (F + 0.0, 11.0)]
        q = [(F, 11.0), (3.4, 11.0)] + [(3.4 + 0.6 * math.sin(t), 10.4 + 0.6 * math.cos(t)) for t in (math.pi / 2 * i / 5 for i in range(1, 6))] + [(4.0, z), (BACK + 0.25, z), (BACK + 0.25, 14.0), (F, 14.0)]
        p.extrude(q, "yz", 30.0, 30.5, "hall_cream", side="ferry_steel")
        p.box(30.0, 31.0, F, F + 0.5, 11.0, 14.0, "hall_cream", skip="t")
        p.stripes(30.02, 30.7, 11.04, 11.36, F, "hazard", 2, 0.6)
    with S.part("lamp over the door", sun=0) as p:
        p.box(30.28, 30.72, F - 0.16, F, 11.62, 11.84, "frame"); p.extrude(rounded(30.32, 30.68, 11.50, 11.72, 0.09, 4), "xz", F - 0.24, F - 0.06, "lamp")


# ================================================================== the after deck
def after_deck():
    z = LOUNGE
    with S.part("container", floor=1) as p:                                # six cells long, three high: something else than a wall
        x0, x1, top = 19.0, 25.0, 10.0
        p.slab([(x0, F), (x1, F), (x1, 1.5), (x0, 1.5)], top, 0.26, top="hall_teal", side="hall_teal", lip="deck_lip", rim="hall_teal")
        p.box(x0, x1, F, 1.5, z + 0.06, z + 0.30, "hall_teal"); p.box(x0 + 0.02, x1 - 0.02, F + 0.10, 1.4, z + 0.3, top - 0.26, "hall_teal", skip="tb")
        for a in (x0, x1 - 0.26):
            p.box(a, a + 0.26, F, F + 0.3, z + 0.06, top - 0.2, "hall_teal", skip="tb"); p.box(a - 0.03, a + 0.29, F - 0.03, F + 0.3, z, z + 0.22, "frame"); p.box(a - 0.03, a + 0.29, F - 0.03, F + 0.3, top - 0.34, top - 0.14, "frame")
        n = 17
        for i in range(n):                                                 # its sheet is folded
            a = x0 + 0.36 + (x1 - x0 - 0.72) * i / n
            p.box(a, a + 0.16, F + 0.045, F + 0.10, z + 0.32, top - 0.28, "hall_teal", skip="ktb")
        rust(p, ((20.1, 9.7, 0.7), (24.3, 9.7, 0.5)), F + 0.045)
    with S.part("container, dolphin") as p:
        p.extrude(circle(22.0, 8.55, 0.98, 32), "xz", F - 0.05, F + 0.05, "hall_cream", side="ferry_steel", back=False); dolphin(p, 22.02, 8.52, 0.74, F - 0.05, "ferry_red")
    with S.part("ventilator house", floor=1) as p:                         # it blows the air out of the car deck
        x0, x1, top = 14.0, 19.0, 12.0
        p.slab([(x0, F), (x1, F), (x1, 3.0), (x0, 3.0)], top, 0.34, top="ferry_deck", side="hall_cream", lip="deck_lip", rim="hall_cream")
        p.box(x0 + 0.12, x1 - 0.12, F + 0.12, 2.9, z, top - 0.34, "hall_cream", skip="tb")
        edge_line(p, [(x0 + 0.05, top), (x1 - 0.05, top)], 0.20, 0.09)
    with S.part("ventilator house, front") as p:
        y = F + 0.12
        for a, b in ((14.5, 16.3), (16.7, 18.5)):
            p.extrude([rounded(a - 0.10, b + 0.10, z + 1.0, z + 4.1, 0.18, 4)], "xz", y - 0.08, y, "ferry_steel"); p.mark(rounded(a, b, z + 1.1, z + 4.0, 0.12, 4), y - 0.08, "unit_dark")
            for i in range(9):
                h = z + 1.22 + 0.31 * i
                p.extrude([(y - 0.18, h), (y - 0.06, h + 0.18), (y - 0.06, h + 0.22), (y - 0.18, h + 0.05)], "yz", a + 0.02, b - 0.02, "ferry_steel")
        p.box(x0 + 0.1, x1 - 0.1, y - 0.03, y, z, z + 0.30, "ferry_dado", skip="k")
        rust(p, ((14.36, z + 4.6, 0.9), (18.7, z + 4.6, 0.6), (16.5, z + 1.0, 0.5)), y)
    gantry()
    with S.part("ventilators") as p:
        cowl(p, 17.6, 4.9, z, 0.85, 6.6); cowl(p, 20.6, 5.6, z, 0.60, 3.4)
    winch(27.6, 5.6)
    with S.part("rail of the after deck") as p:
        ship_rail(p, 14.1, 29.9, 8.8, z); side_rail(p, 14.12, 3.2, 8.8, z)
    with S.part("life rings") as p:
        for x in (24.6, ):
            p.box(x - 0.55, x + 0.55, 8.70, 8.76, z + 0.15, z + 1.25, "hall_cream"); ring_buoy(p, x, z + 0.70, 8.70)
    with S.part("posts of the roof") as p:
        for x in (22.5, 28.4):
            p.cyl((x, 6.6, z), (x, 6.6, 13.1), 0.13, "hall_cream", 12); p.cyl((x, 6.6, z), (x, 6.6, z + 0.12), 0.28, "ferry_steel", 14)
    with S.part("lamps of the after deck", sun=0) as p:
        for x in (24.6, 27.8):
            dish(p, x, 2.0, 12.0, 13.1, 0.42)
    with S.part("lamps of the after deck, light", sun=0) as p:
        shine(p, 24.6, 2.0, 11.94, 10.0, 0.6, 2.6); shine(p, 27.8, 2.0, 11.94, z, 0.6, 4.6)
    with S.part("lamps of the after deck, on the floor", sun=0, floor=1) as p:
        lit_floor(p, 27.8, 1.0, z, 2.3, 1.8)
    plate("sign on the after deck", 26.7, 3.2, 9.9, 135, 0, 0.72, post=z)


def gantry():
    """The frame over the stern that holds the chains of the door: two legs, a beam between them, wheels for the chains."""
    z, top = 12.0, 20.0
    with S.part("stern gantry") as p:
        for y0, y1 in ((F, 0.6), (7.0, 9.0)):
            q = [(14.0, z), (16.0, z), (16.0, z + 0.5), (15.75, z + 1.2), (15.75, top - 1.3), (16.0, top - 0.7), (16.0, top), (14.0, top), (14.0, top - 0.7), (14.25, top - 1.3), (14.25, z + 1.2), (14.0, z + 0.5)]
            holes = [rounded(14.62, 15.38, z + 1.5 + 1.45 * i, z + 2.45 + 1.45 * i, 0.38, 5) for i in range(3)]
            p.extrude([q] + holes, "xz", y0, y1, "ferry_dado", side="ferry_dado")
            p.wire([(14.0, y0 - 0.008, z + 0.5), (16.0, y0 - 0.008, z + 0.5)], 0.45); p.wire([(14.0, y0 - 0.008, top - 0.7), (16.0, y0 - 0.008, top - 0.7)], 0.45)
            p.bolts([(14.25 + 0.5 * i, z + 0.25) for i in range(4)] + [(14.25 + 0.5 * i, top - 0.35) for i in range(4)], y0, 0.055, 0.5)
        p.box(14.3, 15.7, 0.6, 7.0, top - 1.2, top - 0.1, "ferry_dado")
        for y in (2.75, 7.6):                                              # arms that hold the wheels of the chains out over the door
            p.extrude([(14.4, top - 1.1), (13.3, top - 1.35), (13.3, top - 1.05), (14.4, top - 0.35)], "xz", y - 0.12, y + 0.12, "ferry_dado")
            p.extrude(circle(13.62, top - 1.72, 0.42, 20), "xz", y - 0.16, y + 0.16, "hall_cab"); p.mark(circle(13.62, top - 1.72, 0.13, 10), y - 0.16, "frame")
        p.box(14.0, 16.0, F - 0.01, 0.62, top, top + 0.14, "deck_low")
        p.stripes(14.05, 15.75, z + 0.62, z + 1.02, F, "hazard", 3, 0.5)
    with S.part("light on the gantry") as p:
        p.cyl((15.0, 0.0, top + 0.1), (15.0, 0.0, top + 1.1), 0.05, "frame", 8); p.lathe(15.0, 0.0, [(0.13, top + 1.1), (0.17, top + 1.2), (0.17, top + 1.4), (0.07, top + 1.52)], "lantern_b", 12)


def winch(x, y):
    z = LOUNGE
    with S.part("winch") as p:
        shadow(p, x - 1.5, x + 1.5, y - 0.9, y + 0.7, z)
        p.box(x - 1.35, x + 1.35, y - 0.6, y + 0.6, z, z + 0.22, "navy_edge")
        for s in (-1, 1):
            p.extrude([(x + s * 0.85 - 0.12, z + 0.2), (x + s * 0.85 + 0.12, z + 0.2), (x + s * 0.85 + 0.12, z + 1.25), (x + s * 0.85 - 0.12, z + 1.25)], "xz", y - 0.5, y + 0.5, "navy_edge")
            p.cyl((x + s * 1.0, y, z + 0.78), (x + s * 1.42, y, z + 0.78), 0.34, "ferry_steel", 18)
        p.cyl((x - 0.74, y, z + 0.78), (x + 0.74, y, z + 0.78), 0.44, "cloth_c", 20)
        for i in range(1, 9):
            p.wire([(x - 0.74 + 0.165 * i, y - 0.445 * math.cos(math.radians(a)), z + 0.78 + 0.445 * math.sin(math.radians(a))) for a in range(-50, 61, 20)], 0.4)


# ================================================================== the boat deck
def boat_deck():
    z = BOAT
    with S.part("rail of the boat deck") as p:
        ship_rail(p, 22.1, 25.0, 8.8, 14); ship_rail(p, 25.0, 29.0, 8.8, 14, line=AFT); ship_rail(p, 36.9, 60.4, 8.8, z); ship_rail(p, 29.0, 30.0, 8.8, z)
        side_rail(p, 22.14, 4.4, 8.8, 14)
        S.spout(p, 22, 1.2, 13.62, -1, "ferry_steel")
    crane(); lifeboat(); skylight(); wheelhouse()
    plate("sign at the end of the boat deck", 23.15, 2.7, 16.35, 0, 225, 0.78, post=14)      # the way turns back here: up on this deck and to the right. From the box down there one sees nothing else that says so
    with S.part("ventilators on the boat deck") as p:
        cowl(p, 27.0, 6.4, 14.4, 0.70, 2.6, -1); cowl(p, 57.4, 6.6, z, 0.62, 2.3)
    with S.part("deck chairs") as p:
        for x, m in ((48.0, "hall_teal"), (50.0, "hall_cab")):
            deck_chair(p, x, 6.9, z, m)


def deck_chair(p, x, y, z, mat):
    for d in (0.0, 0.72):
        p.extrude([(x - 0.72, z), (x - 0.62, z), (x + 0.72, z + 1.18), (x + 0.62, z + 1.22)], "xz", y + d, y + d + 0.05, "wood"); p.extrude([(x + 0.62, z), (x + 0.72, z), (x - 0.62, z + 0.62), (x - 0.72, z + 0.58)], "xz", y + d, y + d + 0.05, "wood")
    q = smooth([(x - 0.66, z + 0.58), (x - 0.25, z + 0.34), (x + 0.12, z + 0.46), (x + 0.66, z + 1.18)], 4)
    p.extrude([(a, b + 0.05) for a, b in q] + q[::-1], "xz", y + 0.06, y + 0.70, mat)


def crane():
    """The deck crane stands on the house of its machine. In the turned room its ropes hang down through both hatches."""
    x0, x1, z, top = 37.0, 41.0, BOAT, 18.0
    with S.part("house of the crane", floor=1) as p:
        p.slab([(x0, F), (x1, F), (x1, 2.8), (x0, 2.8)], top, 0.34, top="deck", side="hall_cream", lip="deck_lip", rim="hall_cream")
        p.box(x0 + 0.12, x1 - 0.12, F + 0.12, 2.7, z, top - 0.34, "hall_cream", skip="tb"); edge_line(p, [(x0 + 0.05, top), (x1 - 0.05, top)], 0.20, 0.09)
    with S.part("house of the crane, front") as p:
        y = F + 0.12
        p.extrude(rounded(x0 + 0.5, x0 + 1.5, z + 0.18, z + 2.25, 0.30, 5), "xz", y - 0.06, y, "ferry_dado"); p.extrude(circle(x0 + 1.0, z + 1.65, 0.24, 18), "xz", y - 0.10, y - 0.05, "ring_side"); p.mark(circle(x0 + 1.0, z + 1.65, 0.17, 16), y - 0.10, "pane_lit")
        p.box(x0 + 1.32, x0 + 1.40, y - 0.12, y - 0.05, z + 0.95, z + 1.2, "frame")
        p.extrude(rounded(x0 + 2.0, x0 + 3.0, z + 0.95, z + 2.05, 0.10, 3), "xz", y - 0.06, y, "ferry_steel"); p.mark(rounded(x0 + 2.1, x0 + 2.9, z + 1.05, z + 1.95, 0.06, 3), y - 0.06, "unit_dark")
        for i in range(4):
            p.wire([(x0 + 2.12, y - 0.075, z + 1.2 + 0.2 * i), (x0 + 2.88, y - 0.075, z + 1.2 + 0.2 * i)], 0.8)
        p.box(x0 + 0.1, x1 - 0.1, y - 0.03, y, z, z + 0.16, "ferry_dado", skip="k")
        for i in range(5):                                                 # the corner at the hatch
            h = z + 0.24 + 0.50 * i
            p.mark([(x1 - 0.52, h), (x1 - 0.14, h + 0.24), (x1 - 0.14, h + 0.49), (x1 - 0.52, h + 0.25)], y, "hazard", 0.008)
        rust(p, ((x0 + 0.3, top - 0.34, 0.6), (x0 + 1.8, top - 0.34, 0.9)), y)
    with S.part("deck crane") as p:
        x, y = 39.0, 4.4
        p.cyl((x, y, z), (x, y, z + 3.4), 0.55, "ferry_steel", 20); p.cyl((x, y, z + 3.4), (x, y, z + 3.7), 0.78, "ferry_dado", 22)
        p.extrude([(x - 1.25, z + 3.7), (x + 0.9, z + 3.7), (x + 0.9, z + 5.0), (x + 0.45, z + 5.7), (x - 0.7, z + 5.7), (x - 1.25, z + 5.0)], "xz", y - 0.8, y + 0.8, "hall_cab")
        p.mark([(x - 0.05, z + 4.35), (x + 0.72, z + 4.35), (x + 0.72, z + 4.95), (x + 0.38, z + 5.45), (x - 0.05, z + 5.45)], y - 0.8, "ferry_glass"); p.mark(rect(x - 1.1, x - 0.35, z + 4.0, z + 4.9), y - 0.8, "unit_dark")
        for i in range(3):
            p.wire([(x - 1.05, y - 0.81, z + 4.2 + 0.22 * i), (x - 0.4, y - 0.81, z + 4.2 + 0.22 * i)], 0.7)
        a, b = Vector((x + 0.6, y - 0.9, z + 4.6)), Vector((42.35, 2.35, 24.7))                                               # the jib
        up = Vector((-0.42, 0, 0.30))
        for s in (0.0, 1.0):
            p.tube([a + up * s, b + up * s * 0.4], 0.09, "hall_cab", 6)
        for i in range(8):
            u, v = a.lerp(b, i / 8), a.lerp(b, (i + 0.5) / 8)
            p.tube([u, v + up * (1 - 0.6 * (i + 0.5) / 8)], 0.045, "hall_cab", 4, caps=False)
        p.extrude(circle(42.13, 24.5, 0.34, 20), "xz", 2.05, 2.35, "frame"); p.extrude(circle(42.13, 24.5, 0.12, 12), "xz", 2.0, 2.4, "hall_cab")
        p.tube([(x - 0.4, y, z + 5.7), (x - 0.4, y, z + 7.2)], 0.09, "hall_cab", 8); p.tube([(x - 0.4, y, z + 7.2), tuple(b + up * 0.4)], 0.03, "frame", 5)
    with S.part("lamps of the crane", sun=0) as p:
        p.box(41.2, 41.75, 2.5, 2.8, 22.35, 22.52, "frame", bottom="lamp", front="lamp")
    with S.part("lamps of the crane, on the far rim", when=1, sun=0) as p:       # for those who come up it lights the other side of the gap
        p.mark([(45.05, z), (48.6, z), (41.78, 22.33), (41.18, 22.33)], 2.6, "hall_cone")
    with S.part("lamps of the crane, on the far rim, the floor", when=1, sun=0, floor=1) as p:
        p.poly([(max(GAP1 + 0.02, 46.5 + 1.95 * math.cos(math.tau * i / 28)), 0.15 + 1.5 * math.sin(math.tau * i / 28), z + 0.014) for i in range(28)], "hall_pool")
    with S.part("lamps of the crane, down the hatch", when=2, sun=0) as p:       # and for those who go down the way down
        q = cut([(40.4, LOUNGE), (45.4, LOUNGE), (41.78, 22.33), (41.18, 22.33)], GAP0 + 0.02, GAP1 - 0.02, LOUNGE, 22.33)
        i = min(range(len(q)), key=lambda k: q[k][0] + q[k][1])            # its lower left corner hangs over the lower hatch: there the light goes on down to the car deck
        p.mark(q[:i] + [(GAP0 + 0.02, CAR), (LOW1 - 0.02, CAR), (LOW1 - 0.02, LOUNGE)] + q[i + 1:], 2.6, "hall_cone")
    boards()


def panel(p, x, y, low, high, w=1.25):
    """The frame of the signs at the hatches, w is half its width: pale, red at the top and at the bottom, with its own lamp on two arms."""
    k = w / 1.25
    p.box(x - w, x + w, y, y + 0.16, low, high, "hall_cream", left="ferry_red", right="ferry_red"); p.box(x - w - 0.07, x + w + 0.07, y - 0.03, y + 0.19, high, high + 0.12, "frame")
    for a, b in ((low, low + 0.28 * k), (high - 0.28 * k, high)):
        p.mark(rect(x - w, x + w, a, b), y, "ferry_red")
    for u in (-0.75 * k, 0.75 * k):
        p.box(x + u - 0.03, x + u + 0.03, y - 0.5, y, high + 0.06, high + 0.12, "frame")
    p.box(x - 0.95 * k, x + 0.95 * k, y - 0.60, y - 0.44, high + 0.04, high + 0.16, "frame", bottom="lamp", front="lamp")


def panel_lit(name, when, x, y, low, high, w=1.25):
    k = w / 1.25
    with S.part(f"{name}, lit", when=when, sun=0, cast=0) as p:
        p.mark(rect(x - w, x + w, low + 0.28 * k, high - 0.28 * k), y, "hall_pool", 0.010)


def panel_down(name, x, y, low):
    """What stands on the signs of the turned room: C, and straight down."""
    with S.part(f"{name}, down", when=2, sun=0, cast=0) as p:
        arrow_on(p, x - 0.45, low + 1.57, 1.08, y - 0.012, 270, "ferry_name")
    with S.part(f"{name}, what", when=2, reads=1, sun=0, cast=0) as p:
        letters(p, "C", [x + 0.68], low + 1.08, 1.0, y - 0.012, "ferry_name", 0.18)


def boards():
    """The sign at the open hatch, one frame and two places. For those who come up it stands beyond the gap, at the height of their eyes: a running
    figure and an arrow onwards. In the turned room, where one is meant to leap, it hangs in a yellow frame right over the gap: C, and straight down."""
    z = BOAT
    x, y, low, high = 46.4, 3.6, z + 0.70, z + 3.85
    with S.part("sign beyond the gap", when=1, sun=0, cast=0) as p:        # it throws no shadow: that would fall on the wall of the lounge, through the hatch
        for u in (x - 0.9, x + 0.9):
            p.box(u - 0.07, u + 0.07, y + 0.19, y + 0.32, z, high, "frame")
        panel(p, x, y, low, high)
    panel_lit("sign beyond the gap", 1, x, y, low, high)
    with S.part("sign beyond the gap, onwards", when=1, sun=0, cast=0) as p:
        arrow_on(p, x, low + 0.80, 0.86, y - 0.012, 0, "ferry_name"); runner(p, x - 0.62, low + 1.40, 1.36, y - 0.012, "ferry_name")

    x, y, low, high = 43.0, 1.88, z + 1.55, z + 4.70
    with S.part("sign over the gap", when=2, sun=0, cast=0) as p:
        for u, foot in ((GAP0 - 0.34, z + 3.0), (GAP1 + 0.10, z)):         # one post stands on the house of the crane, one on the deck
            p.box(u, u + 0.24, y, y + 0.22, foot, z + 5.0, "hall_cab"); p.box(u - 0.10, u + 0.34, y - 0.08, y + 0.30, foot, foot + 0.12, "ferry_steel")
        p.box(GAP0 - 0.46, GAP1 + 0.46, y, y + 0.22, z + 5.0, z + 5.28, "hall_cab")
        for u in (x - 0.8, x + 0.8):
            p.box(u - 0.04, u + 0.04, y + 0.06, y + 0.14, high, z + 5.0, "frame")
        panel(p, x, y, low, high)
    panel_lit("sign over the gap", 2, x, y, low, high); panel_down("sign over the gap", x, y, low)


def boards_below():
    """The same two signs at the lower hatch: for those who come from the bow the running figure beyond the hole, somewhat smaller, and in the turned room
    C and straight down over the hole itself, with a lamp that shines through it."""
    z = LOUNGE
    x, y, low, high, w = 35.75, 3.6, z + 0.85, z + 3.45, 1.0
    with S.part("sign beyond the lower hatch", when=1, sun=0, cast=0) as p:
        for u in (x - 0.72, x + 0.72):
            p.box(u - 0.06, u + 0.06, y + 0.19, y + 0.30, z, high, "frame")
        panel(p, x, y, low, high, w)
    panel_lit("sign beyond the lower hatch", 1, x, y, low, high, w)
    with S.part("sign beyond the lower hatch, onwards", when=1, sun=0, cast=0) as p:
        arrow_on(p, x, low + 0.70, 0.69, y - 0.012, 180, "ferry_name"); runner(p, x + 0.50, low + 1.17, 1.10, y - 0.012, "ferry_name", -1)

    x, y, low, high = 39.5, 1.88, z + 1.75, z + 4.90
    with S.part("sign over the lower hatch", when=2, sun=0, cast=0) as p:
        for u in (x - 0.8, x + 0.8):
            p.box(u - 0.04, u + 0.04, y + 0.06, y + 0.14, high, 14.0, "frame")
        panel(p, x, y, low, high)
    panel_lit("sign over the lower hatch", 2, x, y, low, high); panel_down("sign over the lower hatch", x, y, low)
    with S.part("lamp over the lower hatch", when=2, sun=0, cast=0) as p:
        dish(p, x, 2.75, 12.75, 14.0)
    with S.part("lamp over the lower hatch, light", when=2, sun=0) as p:
        shine(p, x, 2.75, 12.67, CAR, 0.8, 6.0)


def boat(p, x0, x1, yc, half, keel, top, n=14, m=8):
    """The hull of a lifeboat: pointed at both ends, round below."""
    rows = []
    for i in range(n + 1):
        t = 2 * i / n - 1
        w = half * max(0.0, 1 - abs(t) ** 2.6) ** 0.62 + 0.02
        k = keel + (top - keel) * 0.55 * abs(t) ** 3.4
        x = x0 + (x1 - x0) * i / n
        rows.append(p.pts([(x, yc - w * math.cos(math.pi * j / m), top + (0.10 * abs(t) ** 2) - (top - k) * math.sin(math.pi * j / m) ** 0.72) for j in range(m + 1)]))
    for A, B in zip(rows, rows[1:]):
        for j in range(m):
            for q in ((A[j], A[j + 1], B[j + 1]), (A[j], B[j + 1], B[j])):
                p.face(q, "ferry_red" if j in (1, m - 2) else "hall_cream", True)


def lifeboat():
    """It hangs over her head in its davits. Its cover is firm enough to stand on."""
    x0, x1, top, z = 47.0, 53.0, 19.0, BOAT
    with S.part("lifeboat", floor=2) as p:
        boat(p, x0 - 0.35, x1 + 0.35, 1.0, 1.55, 17.35, top - 0.42)
        rows = []
        n = 14
        for i in range(n + 1):
            t = 2 * i / n - 1
            w = 1.62 * max(0.0, 1 - abs(t) ** 2.6) ** 0.62 + 0.06
            rows.append((x0 - 0.35 + (x1 - x0 + 0.7) * i / n, w))
        q = [(x, 1.0 - w) for x, w in rows] + [(x, 1.0 + w) for x, w in rows[::-1]]
        p.slab(q, top, 0.44, top="cloth_c", side="cloth_c", lip="deck_lip", bevel=0.10)
        for x in (48.1, 49.6, 51.1, 52.4):
            w = 1.62 * max(0.0, 1 - abs(2 * (x - x0 + 0.35) / 6.7 - 1) ** 2.6) ** 0.62 + 0.06
            p.wire([(x, 1.0 - w - 0.01, top - 0.42), (x, 1.0 - w - 0.01, top - 0.1)], 0.5)
    with S.part("davits") as p:
        for x in (47.6, 52.4):
            p.tube(bend([(x, 4.0, z), (x, 4.0, 20.4), (x, 3.0, 21.3), (x, 1.2, 21.3)], 1.2, 5), 0.16, "hall_cream", 8, caps=False); p.box(x - 0.35, x + 0.35, 3.6, 4.4, z, z + 0.24, "ferry_steel")
            p.extrude(circle(x, 21.02, 0.2, 14), "xz", 1.0, 1.24, "hall_cab")
            for d in (-0.07, 0.07):
                p.wire([(x + d, 1.12, 20.9), (x + d, 1.12, top)], 1.2)
            p.box(x - 0.16, x + 0.16, 0.96, 1.28, top, top + 0.22, "frame")


def skylight():
    """The glass roof of the lounge."""
    x0, x1, z = 54.0, 59.0, 16.0
    with S.part("skylight", floor=1) as p:
        p.slab([(x0, F), (x1, F), (x1, 2.6), (x0, 2.6)], z, 0.22, top="ferry_glass", side="hall_cream", lip="deck_lip", rim="hall_cream")
        p.box(x0 + 0.05, x1 - 0.05, F + 0.05, 2.55, BOAT, z - 0.22, "hall_cream", skip="tb")
        for i in range(1, 5):
            x = x0 + i
            p.poly([(x - 0.06, F + RIM, z + 0.006), (x + 0.06, F + RIM, z + 0.006), (x + 0.06, 2.5, z + 0.006), (x - 0.06, 2.5, z + 0.006)], "hall_cream")
        p.poly([(x0 + RIM, 0.6, z + 0.007), (x1 - RIM, 0.6, z + 0.007), (x1 - RIM, 0.72, z + 0.007), (x0 + RIM, 0.72, z + 0.007)], "hall_cream")
        for i in range(5):
            p.mark(rounded(x0 + 0.16 + i, x0 + 0.84 + i, BOAT + 0.18, z - 0.30, 0.10, 3), F + 0.05, "pane_lit")


def wheelhouse():
    """From here the ship is steered. Somebody has left the light on."""
    x0, x1, y0, y1, z = 61.0, 68.6, 4.6, 8.9, BOAT
    low, high = 17.0, 18.75
    with S.part("wheelhouse") as p:
        q = rounded(x0, x1, y0, y1, 0.9, 5)
        tower(p, q, [(z, 0, 0.0, "hall_cream"), (low, 0, 0.0, "hall_cream")])
        tower(p, q, [(high, 0, 0.0, "hall_cream"), (high + 0.35, 0, 0.0, "hall_cream")]); tower(p, q, [(high + 0.35, 0, 0.35, "hall_cream"), (high + 0.62, 0, 0.35, "hall_cream")])
        for i in range(7):
            x = x0 + 0.9 + (x1 - x0 - 1.8) * i / 6
            p.box(x - 0.07, x + 0.07, y0 + 0.01, y0 + 0.16, low, high, "hall_cream")
        for x in (x0 + 0.02, x1 - 0.16):
            p.box(x, x + 0.14, 5.5, 5.64, low, high, "hall_cream"); p.box(x, x + 0.14, 8.0, 8.14, low, high, "hall_cream")
        p.mark(rect(x0 + 0.7, x1 - 0.7, 16.52, 16.74), y0, "stripe", 0.012)
        p.extrude(rounded(62.0, 63.0, z + 0.1, 16.38, 0.24, 4), "xz", y0 - 0.05, y0, "ferry_dado")
        rust(p, ((64.3, low, 0.5), (67.2, low, 0.8)), y0)
        ring_buoy(p, 66.3, 15.95, y0, 0.40)
    with S.part("inside the wheelhouse", sun=0, line=0.85) as p:
        p.box(x0 + 0.5, x1 - 0.5, y1 - 0.5, y1 - 0.3, low - 0.6, high, "warm"); p.box(x0 + 0.4, x1 - 0.4, y0 + 0.4, y1 - 0.3, low - 0.1, low, "warm_floor", skip="b"); p.box(x0 + 0.4, x1 - 0.4, y0 + 0.4, y1 - 0.3, high - 0.05, high, "warm_deep")
        p.box(65.9, 67.4, 5.6, 6.2, low, low + 0.62, "warm_dark"); p.mark(rounded(66.1, 66.7, low + 0.18, low + 0.5, 0.05, 2), 5.6, "crt_glow")
        c, h = 64.2, low + 0.72                                            # the wheel
        n = 24
        p.extrude([circle(c, h, 0.52, n), circle(c, h, 0.40, n)], "xz", 5.7, 5.8, "warm_dark")
        for i in range(8):
            a = math.tau * i / 8
            p.wire([(c + 0.1 * math.cos(a), 5.69, h + 0.1 * math.sin(a)), (c + 0.68 * math.cos(a), 5.69, h + 0.68 * math.sin(a))], 1.3)
        p.box(62.3, 63.2, y1 - 0.56, y1 - 0.5, low + 0.6, low + 1.3, "warm_glare")
    with S.part("mast") as p:
        x, y, h = 64.6, 6.8, high + 0.62
        p.extrude([(x - 0.42, h), (x + 0.42, h), (x + 0.16, h + 5.0), (x - 0.16, h + 5.0)], "xz", y - 0.22, y + 0.22, "hall_cab")
        p.box(x - 1.5, x + 1.5, y - 0.1, y + 0.1, h + 3.3, h + 3.42, "hall_cab"); p.box(x - 0.9, x + 0.9, y - 0.42, y - 0.24, h + 2.1, h + 2.42, "hall_cream"); p.cyl((x, y - 0.33, h + 1.8), (x, y - 0.33, h + 2.1), 0.12, "frame", 10)
        for u in (-1.4, 1.4):
            p.lathe(x + u, y, [(0.10, h + 3.42), (0.14, h + 3.52), (0.14, h + 3.72), (0.05, h + 3.8)], "lantern_b", 10)
        p.lathe(x, y, [(0.10, h + 5.0), (0.14, h + 5.1), (0.14, h + 5.32), (0.05, h + 5.4)], "lantern", 10)
        p.lathe(62.4, 7.0, [(0.5, h), (0.62, h + 0.4), (0.5, h + 0.85), (0.2, h + 1.05)], "hall_cream", 18)
        sag(p, (x, y, h + 4.7), (34.6, 6.0, 24.6), 1.6, 0.8); sag(p, (x + 0.2, y, h + 4.7), (69.8, 3.75, 15.4), 0.5, 0.7)
    with S.part("flags on the line") as p:                                 # signal flags between the mast and the funnel
        a, b, n = Vector((64.6, 6.8, 24.07)), Vector((34.6, 6.0, 24.6)), 9
        r = random.Random(4)
        for i in range(n):
            t = 0.06 + 0.055 * i
            c = a.lerp(b, t) - Vector((0, 0, 1.6 * 4 * t * (1 - t)))
            m = ("banner", "hall_cream", "hall_teal", "hall_cab")[(i * 3) % 4]
            p.extrude([(c.x - 0.36, c.z - 0.02), (c.x + 0.36, c.z + 0.02), (c.x + 0.30, c.z - 0.62), (c.x - 0.42, c.z - 0.68)], "xz", c.y - 0.01, c.y + 0.01, m)
    with S.part("sign on the wheelhouse") as p:
        p.box(63.6, 65.7, y0 - 0.12, y0 - 0.02, 15.35, 16.25, "vend_glow")
    for w, s in ((1, 1), (2, -1)):
        with S.part(f"sign on the wheelhouse {w}", when=w) as p:
            runner(p, 64.65 - s * 0.85, 15.44, 0.66, y0 - 0.12, "vend_b", s); arrow_on(p, 64.65 + s * 0.42, 15.80, 0.44, y0 - 0.12, 0 if s > 0 else 180, "vend_b")


# ================================================================== the gangway and the terminal
def terminal():
    with S.part("gangway", floor=1) as p:
        p.ground(GANG, F, 2.4, deep=0.24, top="deck", ramp="deck", side="hall_teal", lip="deck_lip", smooth=True)
        edge_line(p, GANG, 0.145, 0.07)
        for i in range(1, 9):
            x = 70 + 0.44 * i
            p.wire([(x, F + 0.15, at(GANG, x) + 0.006), (x, 2.3, at(GANG, x) + 0.006)], 0.4)
        ship_rail(p, 70.1, 73.9, 2.35, 15, line=GANG, step=1.3)
        for x in (73.4, 73.8):
            p.cyl((x, F + 0.2, at(GANG, x) - 0.36), (x, F + 0.45, at(GANG, x) - 0.36), 0.13, "frame", 12)
    with S.part("footbridge", floor=1) as p:
        p.ground([(74, 14), (88, 14)], F, 14.0, deep=0.62, top="floor", side="edge", ends="a", rim="edge")
        p.chips(75, 87, 14 - RIM, F, "edge", 0.7, 0.35)
        for x in (76.6, 79.2, 81.8, 84.4):
            p.wire([(x, F + 0.1, 14.005), (x, 5.0, 14.005)], 0.35)
        p.stripes(74.05, 75.5, 13.42, 13.80, F, "hazard", 3, 0.5)
    with S.part("footbridge, from below") as p:
        p.box(74.1, 88, F + 0.3, 13.8, 13.0, 13.4, "under", skip="t")
        for x in (75.6, 79.2, 84.6):
            for y in (F + 0.5, 8.0):
                p.cyl((x, y, WATER - 0.4), (x, y, 13.0), 0.34, "under", 14); p.box(x - 0.55, x + 0.55, y - 0.4, y + 0.4, 12.6, 13.0, "under")
            p.box(x - 0.2, x + 0.2, F + 0.5, 8.0, 9.6, 10.1, "under")
    y = 5.4
    with S.part("terminal hall") as p:                                     # the lit hall behind the glass
        p.box(75.4, 90, y - 0.05, 13.5, 18.4, 18.9, "neon_box"); p.box(74.2, 90, 0.9, 13.6, 18.9, 19.2, "ferry_steel", bottom="hall_dark")
        p.box(75.4, 90, y - 0.05, y + 0.15, 14, 14.5, "ferry_dado", skip="b")
        for i in range(8):
            x = 75.4 + 2.05 * i
            p.box(x, x + 0.13, y, y + 0.15, 14.5, 18.4, "frame")
        p.box(75.4, 90, y, y + 0.13, 17.2, 17.32, "frame")
        for x in (74.8, 82.6):
            p.box(x - 0.09, x + 0.09, 3.7, 3.88, 14, 18.9, "frame")
    with S.part("inside the terminal", sun=0, line=0.85) as p:
        p.box(75.4, 90, 12.8, 13.2, 14, 18.4, "warm"); p.box(75.4, 90, y + 0.2, 12.8, 13.9, 14.02, "warm_floor", skip="b"); p.box(75.3, 75.5, y + 0.2, 13, 14, 18.4, "warm_dark"); p.box(75.4, 90, y + 0.2, 13, 18.35, 18.4, "warm_deep")
        for x in (77.2, 79.4, 81.6):
            p.box(x, x + 1.7, 8.6, 9.2, 14.42, 14.6, "warm_dark"); p.box(x, x + 1.7, 9.2, 9.35, 14.42, 15.3, "warm_dark")
        p.box(77.6, 80.6, 12.7, 12.8, 16.0, 17.4, "warm_glare")
        for i in range(4):
            p.wire([(77.8, 12.69, 16.25 + 0.3 * i), (80.4, 12.69, 16.25 + 0.3 * i)], 0.6)
    with S.part("lamps of the terminal", sun=0) as p:
        for x in (75.5, 81.0):
            p.box(x - 0.8, x + 0.8, 2.2, 2.6, 18.78, 18.9, "lamp")
    with S.part("lamps of the terminal, light", sun=0, floor=1) as p:
        lit_floor(p, 76.4, 1.9, 14, 2.0, 1.9); lit_floor(p, 81.0, 1.9, 14, 2.4, 1.9)
    S.dry(74.2, 90, 18.9, 0.9, 13.6)
    with S.part("board of the terminal") as p:
        x, z = 75.45, 16.85
        p.box(x - 1.06, x + 1.06, 1.0, 1.2, z, z + 1.02, "frame"); p.mark(rounded(x - 0.98, x + 0.98, z + 0.08, z + 0.94, 0.06, 3), 1.0, "vend_glow")
        for u in (x - 0.8, x + 0.8):
            p.box(u - 0.03, u + 0.03, 1.1, 1.16, z + 1.02, 18.9, "frame")
    with S.part("board of the terminal, out", when=1) as p:
        runner(p, x - 0.88, z + 0.16, 0.70, 0.988, "vend_b", 1); arrow_on(p, x + 0.42, z + 0.51, 0.42, 0.988, 0, "vend_b")
    with S.part("board of the terminal, on board", when=2) as p:
        ship_sign(p, x + 0.36, z + 0.20, 0.48, 0.988, "vend_b"); arrow_on(p, x - 0.58, z + 0.51, 0.32, 0.988, 180, "vend_b")


def ship_sign(p, x, z, k, y, mat):
    """The little picture of a ship."""
    p.mark([(x - 1.0 * k, z + 0.42 * k), (x + 1.05 * k, z + 0.42 * k), (x + 0.78 * k, z), (x - 0.86 * k, z)], y, mat)
    p.mark(rect(x - 0.62 * k, x + 0.55 * k, z + 0.48 * k, z + 0.76 * k), y, mat); p.mark(rect(x - 0.30 * k, x + 0.32 * k, z + 0.80 * k, z + 1.0 * k), y, mat); p.mark([(x - 0.02 * k, z + 1.03 * k), (x + 0.26 * k, z + 1.03 * k), (x + 0.22 * k, z + 1.36 * k), (x - 0.06 * k, z + 1.36 * k)], y, mat)


# ================================================================== on the quay
def on_the_quay():
    with S.part("ticket hut") as p:
        x0, x1, y0, y1 = 0.6, 3.9, 3.0, 4.5
        shadow(p, x0 - 0.1, x1 + 0.1, y0 - 0.3, y0 + 0.2, 0)
        p.box(x0, x1, y0, y1, 0, 1.12, "hall_cream", skip="t"); p.box(x0, x1, y0, y1, 0, 0.24, "ferry_dado", skip="tb"); p.mark(rect(x0, x1, 0.72, 0.86), y0, "stripe", 0.012)
        p.box(x0 - 0.05, x1 + 0.05, y0 - 0.24, y0 + 0.1, 1.10, 1.20, "coping")
        for x in (x0, 1.62, 2.72, x1 - 0.14):
            p.box(x, x + 0.14, y0, y0 + 0.14, 1.2, 2.7, "hall_cream")
        p.box(x0, x1, y0, y0 + 0.14, 2.52, 2.8, "hall_cream"); p.box(x0, x0 + 0.14, y0, y1, 1.12, 2.8, "hall_cream"); p.box(x1 - 0.14, x1, y0, y1, 1.12, 2.8, "hall_cream")
        p.extrude([(y0 - 0.65, 2.72), (y1 + 0.3, 3.12), (y1 + 0.3, 3.28), (y0 - 0.65, 2.90)], "yz", x0 - 0.35, x1 + 0.35, "hall_teal")
    with S.part("light in the hut", sun=0, line=0.85) as p:
        p.box(x0 + 0.1, x1 - 0.1, y1 - 0.16, y1 - 0.06, 1.12, 2.7, "warm"); p.box(x0 + 0.13, x1 - 0.13, y0 + 0.16, y1 - 0.1, 2.62, 2.68, "warm_deep")
        p.box(0.95, 2.0, y1 - 0.22, y1 - 0.16, 1.5, 2.3, "warm_glare"); p.box(2.95, 3.5, 3.9, 4.2, 1.12, 1.75, "warm_dark")
        ship_sign(p, 1.48, 1.68, 0.34, y1 - 0.22, "warm_dark")
    k, x, y, top = 0.86, 4.85, 2.7, 6.9
    text = "フェリー"
    with S.part("sign of the ferry", reads=1) as p:
        w, h = k * 1.5, len(text) * k * 1.26 + 0.34 * k
        p.box(x - w / 2, x + w / 2, y, y + 0.34, top - h, top, "neon_box")
        q, c = rounded(x - w / 2 + 0.07, x + w / 2 - 0.07, top - h + 0.07, top - 0.07, 0.12, 3), (x, top - h / 2)
        r = [(a + (c[0] - a) / abs(c[0] - a) * 0.045, b + (c[1] - b) / abs(c[1] - b) * 0.045) for a, b in q]
        for i in range(len(q)):
            j = (i + 1) % len(q)
            p.mark([q[i], q[j], r[j], r[i]], y, "neon_a")
        word(p, text, x, top - 0.30 * k, k, y, "neon_b", 0.12)
    with S.part("sign of the ferry, post") as p:
        p.box(4.77, 4.93, 2.8, 2.96, 0, top - h, "frame"); p.box(4.5, 5.2, 2.6, 3.16, 0, 0.12, "frame")
    with S.part("bollards") as p:
        for x, y in ((7.6, 2.9), (11.0, 3.4), (-3.4, 2.9)):
            bollard(p, x, y, 0, 1.15)
        for i in range(4):                                                 # a coil of rope
            r = 0.62 - 0.06 * i
            p.tube([(9.0 + r * math.cos(math.tau * j / 16), 3.6 + 0.8 * r * math.sin(math.tau * j / 16), 0.08 + 0.12 * i) for j in range(17)], 0.075, "cloth_c", 4, caps=False)
    with S.part("mooring lines") as p:
        for a, b, d in (((11.0, 3.4, 0.62), (14.3, 3.9, 6.2), 0.7), ((7.6, 2.9, 0.62), (14.3, 7.6, 6.2), 1.1)):
            a, b = Vector(a), Vector(b)
            p.tube([a.lerp(b, i / 12) - Vector((0, 0, d * 4 * (i / 12) * (1 - i / 12))) for i in range(13)], 0.045, "cloth_c", 4, caps=False)
    with S.part("lamp on the quay") as p:
        x = 9.9
        p.box(x - 0.2, x + 0.2, 4.0, 4.4, 0, 0.5, "stone"); p.tube(bend([(x, 4.2, 0.4), (x, 4.2, 6.6), (x - 1.5, 4.2, 7.1)], 0.6), 0.085, "deck", 8)
        p.box(x - 2.1, x - 1.1, 4.02, 4.38, 7.04, 7.2, "deck", bottom="lamp"); p.box(x - 2.0, x - 1.2, 4.06, 4.34, 6.96, 7.04, "lamp")
    with S.part("lamp on the quay, light", sun=0) as p:
        shine(p, x - 1.6, 4.2, 6.96, 0, 0.9, 5.2)
    with S.part("lamp on the quay, on the ground", sun=0, floor=1) as p:
        lit_floor(p, x - 1.6, 2.4, 0, 2.7, 1.9)
    plate("sign on the quay", 6.4, 3.3, 2.5, 0, 180, 0.62, post=0)


# ================================================================== the harbour in the mist
def far_ship(p, x0, x1, y, k=1.0):
    """The sister ship: whole, and small enough to be seen whole. Her bow is on the left."""
    L = x1 - x0
    X = lambda t: x0 + L * t
    deck, d = 6.6, 9.0
    p.extrude([(X(0.030), WATER - 0.4), (X(1.0), WATER - 0.4), (X(1.0), -0.4), (X(0.022), -0.4)], "xz", y, y + d, "ferry_red")
    p.extrude([(X(0.022), -0.4), (X(1.0), -0.4), (X(1.0), deck), (X(0.17), deck), (X(0.15), deck + 1.5), (X(-0.015), deck + 1.9)], "xz", y, y + d, "hall_cream")
    p.mark([(X(0.024), 0.0), (X(1.0), 0.0), (X(1.0), 0.45), (X(0.020), 0.45)], y, "stripe", 0.03)
    p.box(X(0.16), X(0.94), y + 0.6, y + d - 0.6, deck, deck + 3.4, "hall_cream"); p.box(X(0.19), X(0.80), y + 1.2, y + d - 1.2, deck + 3.4, deck + 6.4, "hall_cream"); p.box(X(0.15), X(0.32), y + 0.4, y + d - 0.4, deck + 6.4, deck + 9.2, "hall_cream")
    p.box(X(0.14), X(0.96), y + 0.3, y + d - 0.3, deck + 3.4, deck + 3.65, "ferry_steel"); p.box(X(0.14), X(0.82), y + 0.6, y + d - 0.6, deck + 6.4, deck + 6.65, "ferry_steel"); p.box(X(0.14), X(0.33), y + 0.2, y + d - 0.2, deck + 9.2, deck + 9.5, "ferry_steel")
    for i in range(24):
        x = X(0.20) + L * 0.032 * i
        if x < X(0.92):
            p.mark(circle(x, deck - 2.2, 0.42, 10), y, evening(x, 3.1, 0.7), 0.03)
        if x < X(0.90):
            p.mark(rounded(x - 0.3, x + 0.6, deck + 1.3, deck + 2.5, 0.2, 1), y + 0.6, evening(x, 8.3, 0.75), 0.03)
        if x < X(0.76):
            p.mark(rounded(x + 0.1, x + 1.0, deck + 4.4, deck + 5.5, 0.2, 1), y + 1.2, evening(x, 11.7, 0.6), 0.03)
    p.mark(rect(X(0.165), X(0.305), deck + 7.7, deck + 8.7), y + 0.4, "pane_lit", 0.03)
    a, b, h = X(0.52), X(0.65), deck + 6.6                                  # her funnel
    p.extrude([(a, h), (b, h), (b + 1.1, h + 6.5), (a + 1.1, h + 6.5)], "xz", y + 2, y + 6, "ferry_red"); p.mark([(a + 0.45, h + 2.6), (b + 0.45, h + 2.6), (b + 0.80, h + 4.7), (a + 0.80, h + 4.7)], y + 2, "hall_cream", 0.04)
    p.extrude([(a + 0.95, h + 5.6), (b + 0.95, h + 5.6), (b + 1.1, h + 6.5), (a + 1.1, h + 6.5)], "xz", y + 1.9, y + 6.1, "neon_box")
    p.box(X(0.235), X(0.245), y + 4, y + 4.4, deck + 9.2, deck + 15.5, "hall_cab"); p.box(X(0.215), X(0.265), y + 4, y + 4.4, deck + 12.6, deck + 12.9, "hall_cab")
    p.box(X(0.075), X(0.083), y + 4, y + 4.4, deck + 1, deck + 7.5, "hall_cab")
    for x in (0.70, 0.75):                                                 # her boats
        p.extrude(rounded(X(x) - 1.0, X(x) + 1.0, deck + 4.2, deck + 5.2, 0.45, 3, "ab"), "xz", y + 0.1, y + 1.2, "hall_cab")


def giraffe(p, x, y, z, k=1.0, way=-1, mat="tower_b"):
    """A harbour crane with a raised neck."""
    P = lambda u, v: (x + way * u * k, z + v * k)
    w = 0.42 * k
    for u in (0, 7):
        p.box(P(u, 0)[0] - w, P(u, 0)[0] + w, y, y + 1.2, z, z + 17 * k, mat); p.box(P(u, 0)[0] - w, P(u, 0)[0] + w, y + 9, y + 10.2, z, z + 17 * k, mat)
    for v in (6, 13.4, 17):
        a, b = sorted((P(-1.6 if v == 17 else 0, 0)[0], P(9 if v == 17 else 7, 0)[0]))
        p.box(a, b, y, y + 1.2, z + v * k, z + (v + 1.1) * k, mat)
    p.tube([(*[P(0, 6.5)[0], y - 0.1], P(0, 6.5)[1]), (P(7, 13.6)[0], y - 0.1, P(7, 13.6)[1])], 0.28 * k, mat, 5)
    a, b = P(7, 17.5), P(19, 33)                                           # the neck
    p.extrude([(a[0], a[1]), (a[0], a[1] + 1.5 * k), (b[0], b[1] + 0.6 * k), (b[0], b[1])] if way > 0 else [(a[0], a[1]), (b[0], b[1]), (b[0], b[1] + 0.6 * k), (a[0], a[1] + 1.5 * k)], "xz", y + 1, y + 2, mat)
    t = P(4.5, 27)
    p.extrude([(P(2, 18)[0], P(2, 18)[1]), (P(3, 18)[0], P(3, 18)[1]), t, (t[0] - 0.4 * way * k, t[1])], "xz", y + 1, y + 2, mat); p.tube([(t[0], y + 1.2, t[1]), (P(14, 27)[0], y + 1.2, P(14, 27)[1])], 0.13 * k, mat, 5); p.tube([(t[0], y + 1.2, t[1]), (P(-5, 18)[0], y + 1.2, P(-5, 18)[1])], 0.13 * k, mat, 5)
    a, b = sorted((P(-6.5, 0)[0], P(-1, 0)[0]))
    p.box(a, b, y, y + 3, z + 17 * k, z + 20.4 * k, mat)


def harbour():
    how = dict(cast=0)
    with S.part("sister ship", fog=0.30, line=0.7, **how) as p:
        far_ship(p, -23.0, 18.5, 44)
    with S.part("breakwater", fog=0.22, line=0.7, **how) as p:
        p.extrude([(20.5, WATER - 0.4), (37, WATER - 0.4), (37, -0.9), (21.4, -0.9)], "xz", 31, 34, "stone")
        p.lathe(23.0, 32.5, [(1.05, -0.9), (1.05, -0.2), (0.72, -0.2), (0.52, 4.4), (0.86, 4.4), (0.86, 4.6)], "banner", 18, sides=["ferry_steel", "ferry_steel", "banner", "ferry_steel", "ferry_steel"])
        p.lathe(23.0, 32.5, [(0.44, 4.6), (0.44, 5.5)], "lantern_b", 14); p.lathe(23.0, 32.5, [(0.66, 5.5), (0.1, 6.2)], "banner", 14)
        p.lathe(23.0, 32.5, [(0.645, 1.6), (0.60, 2.9)], "hall_cream", 18, caps=False)
    with S.part("cranes of the harbour", fog=0.34, line=0.6, **how) as p:
        giraffe(p, 47.0, 58, -1.4, 1.0, -1); giraffe(p, 62.0, 60, -1.4, 1.08, -1)
    with S.part("far quay", fog=0.42, line=0.6, **how) as p:
        p.box(24, 100, 56, 73, WATER - 0.4, -1.4, "wall")
        for i, (x, w, h, m) in enumerate(((64, 9, 6.2, "banner"), (75, 12, 5.0, "wall"), (88, 10, 7.4, "wall"), (28, 8, 4.4, "wall"))):       # sheds
            p.extrude([(x, -1.4), (x + w, -1.4), (x + w, h), (x + w / 2, h + 1.8), (x, h)], "xz", 57 + i, 67, m)
            for j in range(int(w / 3)):
                p.mark(rect(x + 1.0 + 3 * j, x + 2.4 + 3 * j, h - 2.4, h - 1.2), 57 + i, evening(x + 3 * j, h, 0.6), 0.03)
        for x, h, m in ((37.0, 3, "hall_teal"), (40.2, 2, "wall"), (43.4, 3, "banner"), (52.4, 2, "hall_teal"), (55.6, 3, "wall")):                    # boxes in heaps
            for i in range(h):
                p.box(x, x + 3.0, 56.4, 59, -1.4 + 1.5 * i, 0.06 + 1.5 * i, m if i % 2 else "wall")
    with S.part("tug", fog=0.14, line=0.8, **how) as p:                    # it waits for the ship
        x, y, z = 55.4, 22.0, WATER
        p.extrude([(x + 0.5, z - 0.3), (x + 6.6, z - 0.3), (x + 7.0, z + 1.3), (x + 5.0, z + 1.2), (x + 2.2, z + 1.5), (x - 0.3, z + 2.3)], "xz", y, y + 2.6, "hall_teal"); p.box(x + 1.5, x + 4.4, y + 0.4, y + 2.2, z + 1.3, z + 3.0, "hall_cream"); p.box(x + 1.7, x + 3.4, y + 0.5, y + 2.1, z + 3.0, z + 4.4, "hall_cream")
        p.box(x + 1.5, x + 3.6, y + 0.4, y + 2.2, z + 4.4, z + 4.6, "banner"); p.mark(rect(x + 1.9, x + 3.2, z + 3.4, z + 4.2), y + 0.5, "pane_lit"); p.mark(circle(x + 2.2, z + 2.1, 0.24, 14), y + 0.4, "pane_lit"); p.mark(circle(x + 3.2, z + 2.1, 0.24, 14), y + 0.4, "pane")
        p.cyl((x + 4.0, y + 1.3, z + 3.0), (x + 4.0, y + 1.3, z + 5.4), 0.34, "banner", 14); p.box(x + 2.5, x + 2.58, y + 1.2, y + 1.28, z + 4.6, z + 7.0, "frame")
        for u in (1.2, 2.6, 4.0, 5.4):
            p.extrude(circle(x + u, z + 0.62, 0.34, 14), "xz", y - 0.14, y, "neon_box")


quay(); stern_door(); hull(); decks(); far_side(); red_way(); bow(); funnel()
low_loader(); hold(); hold_light(); bow_hall(); lounge()
after_deck(); boat_deck(); terminal(); on_the_quay(); harbour()

if __name__ == "__main__":
    S.save()
