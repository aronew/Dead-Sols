"""Cars, vans and a motorbike, for car parks and streets. All of them are of no make.
Everything is measured in cells, see place_kit.py. The hero is 2.2 cells tall, so one cell is about three quarters of a metre.

A car is built whole, in measures of its own: x from its tail to its nose, y from its right side to its left one, z up. Then it is
turned and put where it is wanted. So it has two sides, a nose and a tail wherever it stands, and nothing about it is flat when the
hero runs past. Its windows are real openings: behind them it is dark, with the lighter windows of the far side, and the seats before them.

Round edges only have an outline. Every line inside the outline is drawn on purpose: a door, the shoulder, the frame of a window."""
import math

from mathutils import Matrix, Vector
from mathutils.geometry import delaunay_2d_cdt

from place_kit import RIM, area2, circle, rect, rounded

GLASS, DARK, CHROME, RUBBER = "pane", "unit_dark", "unit", "frame"
ROOM, GLINT = "under_drip", "lab_win_light"                                # painted colours, they have no outline: the dark inside and under a car, the light on its glass
QUIET = 0.0005                                                             # the weight of an edge that is there but not drawn
ROUND = ((0.0, 1.0), (0.19, 0.541), (0.541, 0.19), (1.0, 0.0))             # a round edge in three steps, too flat for a line: how far in, how far down


# ================================================================== outlines
def inset(q, d):
    """A closed outline that runs anticlockwise, moved inwards by d."""
    out, n = [], len(q)
    for i in range(n):
        a, b, c = Vector(q[i - 1]), Vector(q[i]), Vector(q[(i + 1) % n])
        u, v = (b - a).normalized(), (c - b).normalized()
        nu, nv = Vector((-u.y, u.x)), Vector((-v.y, v.x))
        m = nu + nv
        out.append(tuple(b + m * (d / max(0.3, m.dot(nu)))))
    return out


def turn(a, b, c):
    """The angle by which a path turns at b, to the left."""
    u, v = Vector(b) - Vector(a), Vector(c) - Vector(b)
    return math.atan2(u.x * v.y - u.y * v.x, u.dot(v))


def soft(q, r, n=None):
    """A closed outline with round corners. r: one size for all, or one for each corner; a corner of size 0 stays one point. n: in how many
    steps each of them is rounded. As a rule they are so small that a solid with this outline gets no lines there."""
    out, m = [], len(q)
    for i, b in enumerate(q):
        k = r[i] if isinstance(r, (list, tuple)) else r
        b = Vector(b)
        if k < 1e-6:
            out.append(tuple(b))
            continue
        a, c = Vector(q[i - 1]), Vector(q[(i + 1) % m])
        k = min(k, (a - b).length * 0.48, (c - b).length * 0.48)
        t, w = b + (a - b).normalized() * k, turn(a, b, c)
        steps = n[i] if n else pieces(w)
        d = (b - a).normalized()
        ways = [Vector((d.x * math.cos(f) - d.y * math.sin(f), d.x * math.sin(f) + d.y * math.cos(f))) for f in (w * (s + 1) / (steps + 1) for s in range(steps))]
        size = 2 * k * math.cos(w / 2) / max(sum(ways, Vector((0, 0))).length, 1e-9)
        out.append(tuple(t))
        for u in ways:
            t = t + u * size
            out.append(tuple(t))
    return out


def pieces(w):
    return max(2, math.ceil(abs(w) / math.radians(25)) - 1)


def window(q, r, trim=0.045):
    """A window: its hole, and inside it the edge of the glass. q: its corners, anticlockwise. r: how round they are. trim: how wide its frame is."""
    n = len(q)
    r = r if isinstance(r, (list, tuple)) else [r] * n
    slim = [(Vector(q[i - 1]) - Vector(q[i])).angle(Vector(q[(i + 1) % n]) - Vector(q[i])) for i in range(n)]
    n = [pieces(turn(q[i - 1], q[i], q[(i + 1) % n])) for i in range(n)]
    return soft(q, r, n), soft(inset(q, trim), [max(0.012, k - trim / math.tan(a / 2)) for k, a in zip(r, slim)], n)


def clip(q, a, b, c):
    """What of an outline lies where a * u + b * v <= c."""
    out = []
    for i in range(len(q)):
        (u0, v0), (u1, v1) = q[i], q[(i + 1) % len(q)]
        s, t = a * u0 + b * v0 - c, a * u1 + b * v1 - c
        if s <= 0:
            out.append((u0, v0))
        if s * t < 0:
            out.append((u0 + (u1 - u0) * s / (s - t), v0 + (v1 - v0) * s / (s - t)))
    return out


def inner(q, u, v):
    """Does a point lie inside an outline?"""
    return sum((a[1] > v) != (b[1] > v) and u < a[0] + (b[0] - a[0]) * (v - a[1]) / (b[1] - a[1]) for a, b in zip(q, q[1:] + q[:1])) % 2 == 1


def triangles(loops):
    """Cuts an outline with holes into triangles, all of them anticlockwise. They count the points of all outlines, one after the other."""
    flat, edges = [Vector(u) for L in loops for u in L], []
    for L in loops:
        n = len(edges)
        edges += [(n + i, n + (i + 1) % len(L)) for i in range(len(L))]
    _, _, faces, was, _, _ = delaunay_2d_cdt(flat, edges, [], 1, 1e-6)
    out = []
    for f in faces:
        a, b, c = t = [was[k][0] for k in f]
        u, v = (flat[a] + flat[b] + flat[c]) / 3
        if inner(loops[0], u, v) and not any(inner(L, u, v) for L in loops[1:]):
            out.append(t if area2([flat[k] for k in t]) > 0 else t[::-1])
    return out


class Sheet:
    """A flat side of a car to draw on, however much it leans. at: turns two measures of the car into a point on it, for example the
    way along the car and the height. out: any direction that looks away from the car."""

    def __init__(self, p, at, out):
        o = Vector(at(0, 0))
        a, b = Vector(at(1, 0)) - o, Vector(at(0, 1)) - o
        n = a.cross(b).normalized()
        self.flip = n.dot(Vector(out)) < 0                                 # its first measure runs to the left when one looks at it
        self.p, self.o, self.a, self.b, self.n = p, o, a, b, -n if self.flip else n

    def __call__(self, u, v, lift=0.0):
        return tuple(self.o + self.a * u + self.b * v + self.n * lift)

    def fill(self, loops, mat, lift=0.0, inwards=False, quiet=False, rim=None):
        """A patch; more than one outline: with holes. inwards: it is seen from inside the car. quiet: without a line round it.
        rim: the points of the first outline, if they are there already."""
        p = self.p
        if not isinstance(loops[0][0], (tuple, list, Vector)):
            loops = [loops]
        idx, loops = [rim] if rim else [], [list(L) for L in loops]
        for k, L in enumerate(loops):
            if area2(L) < 0:
                L.reverse()
                if rim and k == 0:
                    idx = [rim[::-1]]
        idx += [p.pts([self(u, v, lift) for u, v in L]) for L in loops[len(idx):]]
        turn = self.flip != inwards
        if len(loops) == 1 and p._convex(loops[0]):
            p.face(idx[0][::-1] if turn else idx[0], mat)
        else:
            flat, where = sum(loops, []), sum(idx, [])
            for t in triangles(loops):
                p.face([where[k] for k in (t[::-1] if turn else t)], mat)
        if quiet:
            p.wires += [(i, j, QUIET) for ring in idx for i, j in zip(ring, ring[1:] + ring[:1])]

    def ring(self, q, inside, mat, lift=0.0):
        """A flat frame between two outlines that have the same number of points."""
        A, B = (self.p.pts([self(u, v, lift) for u, v in L]) for L in (q, inside))
        for i in range(len(A)):
            j = (i + 1) % len(A)
            f = (A[i], A[j], B[j], B[i])
            self.p.face(f[::-1] if self.flip else f, mat)

    def walls(self, q, low, high, mat, hollow=False):
        """The rim of something that stands on the sheet, or of a hole in it (hollow)."""
        p = self.p
        q = list(q) if area2(q) > 0 else list(q)[::-1]
        A, B = p.pts([self(u, v, low) for u, v in q]), p.pts([self(u, v, high) for u, v in q])
        for i in range(len(q)):
            j = (i + 1) % len(q)
            f = (A[i], A[j], B[j], B[i])
            p.face(f if self.flip == hollow else f[::-1], mat)

    def block(self, q, high, mat, side=None, low=-0.02):
        """Something flat that stands on the sheet: a lamp, a handle, a plate."""
        p = self.p
        q = list(q) if area2(q) > 0 else list(q)[::-1]
        A, B = p.pts([self(u, v, low) for u, v in q]), p.pts([self(u, v, high) for u, v in q])
        p.face(B[::-1] if self.flip else B, mat)
        for i in range(len(q)):
            j = (i + 1) % len(q)
            f = (A[i], A[j], B[j], B[i])
            p.face(f[::-1] if self.flip else f, side or mat)
            p.wires.append((A[i], A[j], QUIET))

    def wire(self, q, w=0.45, lift=0.008):
        self.p.wire([self(u, v, lift) for u, v in q], w)


# ================================================================== the parts of a car
def wheel(p, x, y, z, r=0.42, w=0.3, side=True):
    """side: seen from the side, else from the front."""
    here = p.move.copy()
    p.move = here @ (Matrix.Translation((x, y, z + r)) if side else Matrix.Translation((x, y + r, z + r)) @ Matrix.Rotation(-math.pi / 2, 4, "Z"))
    tyre(p, r, w)
    p.move = here


def tyre(p, r=0.42, w=0.3, n=22, plain=False):
    """A wheel round y, its outer side at y = 0. Its tyre has a round shoulder and one outline, from wherever it is seen.
    plain: nobody sees its outer side."""
    k = 0.085
    ring = lambda q, y: p.pts([(q * math.cos(math.tau * (i + 0.5) / n), y, q * math.sin(math.tau * (i + 0.5) / n)) for i in range(n)])
    prof = ([] if plain else [(r * 0.62, 0.035), (r * 0.65, 0.0)]) + [(r - k + k * (1 - d) if not plain else r - k * d, y * k) for y, d in ROUND] + [(r, w)]
    R = [ring(q, y) for q, y in prof]
    for A, B in zip(R, R[1:]):
        for i in range(n):
            j = (i + 1) % n
            p.face((B[i], B[j], A[j], A[i]), RUBBER, True)
    p.face(R[-1][::-1], RUBBER)
    if plain:
        p.face(R[0], RUBBER)
        return
    face = Sheet(p, lambda u, v: (u, 0.0, v), (0, -1, 0))
    face.fill(circle(0, 0, r * 0.62, n), CHROME, -0.035, quiet=True)
    face.fill(circle(0, 0, r * 0.38, 14), CHROME, -0.015)                  # the hub cap
    face.fill(circle(0, 0, r * 0.12, 8), DARK, 0.0)


class Car:
    """What all cars have in common. p: the part it is drawn into. at: where it stands, a matrix. wide: from its right side to its left.
    seen: which of its sides somebody can see: r right, l left, n nose, t tail. glints: where one looks straight at the glass."""

    def __init__(self, p, at, wide, paint, seen="rlnt", glints="rlnt"):
        self.p, self.wide, self.paint, self.seen, self.glints, self.before = p, wide, paint, seen, glints, p.move.copy()
        self.belt = self.foot = self.slope = self.waist = self.lean = 0.0
        self.front = self.back = None
        p.move = self.before @ at

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.p.move = self.before

    # ---------------------------------------------------------------- body
    def body(self, path, arches, sill=0.32, deep=0.12, waist=None, lean=0.0, side=(), screen=None, gate=None, upper=None, n=10):
        """The car up to its shoulders, or up to its roof: one closed shape with real wheel arches.
        path: its outline seen from its right side, from the foot of the nose over the top to the foot of the tail. Every point is
        (x, z, how round this corner is, what follows): "-" a stretch without lines, for a bumper lies before it, "." nothing, but the
        corner itself has no line, "o" and "b" a stretch with a windscreen or a back window. arches: (x, z, radius), from the tail to the nose. deep: how round its long edges are.
        waist: above this height its sides lean in, by lean for every cell, have windows and the colour upper. side: the outlines of the
        side windows. screen, gate: those of the windscreen and the back window, in y and z."""
        p, w = self.p, self.wide
        path = [tuple(q) + (0.0, "")[len(q) - 2:] for q in path]
        self.sill, self.deep, self.waist, self.lean = sill, deep, waist or 99.0, lean
        self.belt = max(q[1] for q in path)
        rows = [(0.0, deep * 1.15)] + [(y * deep, d * deep) for y, d in ROUND]
        rows += [(w - y, d) for y, d in rows[::-1]]
        self.path, self.rows = path, rows
        lines = [self.outline(path, d) for _, d in rows]
        flags = [f for _, _, f in lines[0]]
        upper = upper or self.paint
        R = [p.pts([(x, self.lay(y, z), z) for x, z, _ in L]) for (y, _), L in zip(rows, lines)]
        m, mid = len(flags), len(rows) // 2 - 1
        high = [i for i, f in enumerate(flags) if "^" in f or "v" in f]
        for k, (A, B) in enumerate(zip(R, R[1:])):
            for i in range(m - 1):
                q = [A[i + 1], A[i], B[i], B[i + 1]]
                (xa, za, _), (xb, zb, _) = lines[k][i], lines[k][i + 1]
                paint = upper if waist and high[0] <= i < high[1] else self.paint
                if k == mid and flags[i][:1] in ("o", "b"):
                    hole, s = (screen, "n") if flags[i][0] == "o" else (gate, "t")
                    pane = Sheet(p, lambda y, z, xa=xa, za=za, xb=xb, zb=zb: (xa + (z - za) * (xb - xa) / (zb - za), y, z), (1 if s == "n" else -1, 0, 0))
                    pane.fill([[(self.lay(rows[k + a][0], z), z) for a, z in ((0, zb), (0, za), (1, za), (1, zb))], hole[0]], paint, rim=q)
                    self.glaze(pane, hole, s)
                    if s == "n":
                        self.front = pane
                    else:
                        self.back = pane
                else:
                    p.face(q, paint, True)
                if flags[i][:1] == ".":
                    p.wires.append((A[i], B[i], QUIET))
                if flags[i][:1] == "-":
                    p.wires += [(A[i], A[i + 1], QUIET), (B[i], B[i + 1], QUIET)]
        # its underside with the arches
        low = []
        for x, z, r in arches:
            a = math.asin((sill - z) / r)
            low += [(x - r * math.cos(t), z + r * math.sin(t)) for t in (a + (math.pi - 2 * a) * i / n for i in range(n + 1))]
        N, F = p.pts([(x, 0.0, z) for x, z in low]), p.pts([(x, w, z) for x, z in low])
        for i in range(len(low) - 1):
            p.face((F[i], F[i + 1], N[i + 1], N[i]), ROOM)
        ends = [L[0] for L in R[::-1]], [L[-1] for L in R]
        for q in ([F[-1]] + ends[0] + [N[-1]], [N[0]] + ends[1] + [F[0]]) if low else (ends[1] + ends[0],):
            p.face(q, ROOM)
        # its two sides
        self.sides = [Sheet(p, lambda x, z: (x, 0.0, z), (0, -1, 0)), Sheet(p, lambda x, z: (x, w, z), (0, 1, 0))]
        self.high = [Sheet(p, lambda x, z: (x, lean * (z - self.waist), z), (0, -1, 0)), Sheet(p, lambda x, z: (x, w - lean * (z - self.waist), z), (0, 1, 0))]
        flat = [q[:2] for q in lines[0]]
        for s, ring, foot in ((0, R[0], N), (1, R[-1], F)):
            if waist:
                a, b = high
                self.sides[s].fill([flat[:a + 1] + flat[b:] + low], self.paint, rim=ring[:a + 1] + ring[b:] + foot)
                self.high[s].fill([flat[a:b + 1]] + [q for q, _ in side], upper, rim=ring[a:b + 1])
                for q in side:
                    self.glaze(self.high[s], q, "rl"[s])
            else:
                self.sides[s].fill([flat + low], self.paint, rim=ring + foot)
        # the dark one sees through the arches and under the sills, and the dark right under it: so it stands firmly
        if arches:
            p.box(arches[0][0] - 0.42, arches[-1][0] + 0.42, 0.37, w - 0.37, 0.07, min(self.belt, self.waist) - 0.2, ROOM)
            self.ground(min(q[0] for q in path) + 0.05, max(q[0] for q in path) - 0.05, 0.02, w - 0.02)

    def ground(self, a, b, c, d, r=0.3):
        """The dark right under a car, a hair above the floor."""
        self.p.face(self.p.pts([(x, y, 0.012) for x, y in soft([(a, c), (b, c), (b, d), (a, d)], r)]), ROOM)

    def lay(self, y, z):
        """Where a point goes when the sides lean in."""
        return y + self.lean * max(0.0, z - self.waist) * (1 - 2 * y / self.wide)

    def outline(self, path, d):
        """The upper outline, moved inwards by d: points, and what follows after each. "^" and "v" mark where it passes the waist."""
        q, out, e = [], [], len(path) - 1
        for i, (x, z, _, _) in enumerate(path):
            m = [Vector((path[j + 1][1] - path[j][1], path[j][0] - path[j + 1][0])).normalized() for j in (i - 1, i) if 0 <= j < e]
            s = m[0] + m[-1]
            b = Vector((x, z)) - s * (d / max(0.5, s.dot(m[0])))
            q.append((b.x, self.sill if i in (0, e) else b.y))
        for i, (_, z, r, f) in enumerate(path):
            c = [q[i]]
            if r:                                                          # all these outlines run side by side
                w = turn(path[i - 1][:2], path[i][:2], path[i + 1][:2])
                k = abs(math.tan(w / 2))
                c = soft(q[i - 1:i + 2], [0, max(r - d * k, 0.07 + (self.deep * 1.15 - d) * k), 0], [0, pieces(w), 0])[1:-1]
            f += ("" if abs(z - self.waist) > 1e-6 else "^" if i < e / 2 else "v")
            out += [(*u, "") for u in c[:-1]] + [(*c[-1], f)]
        return out

    def skin(self, x, z):
        """How deep in the picture its right side lies at a height, for lines that run over it."""
        if z > self.belt:
            return self.foot + (z - self.belt) * self.slope
        q = [(y * self.deep, self.belt - d * self.deep) for y, d in ROUND]
        for (ya, za), (yb, zb) in zip(q, q[1:]):
            if za <= z <= zb:
                return ya + (yb - ya) * (z - za) / (zb - za)
        return self.lay(0.0, z)

    def seam(self, q, w=0.45, sides=(0, 1)):
        """A line along both sides of the car, over the shoulder and up the cabin: the edge of a door. q: points (x, z)."""
        cuts = [self.belt - d * self.deep for _, d in ROUND] + [self.waist]
        out = []
        for (xa, za), (xb, zb) in zip(q, q[1:]):
            ts = sorted([0.0, 1.0] + [(c - za) / (zb - za) for c in cuts if min(za, zb) + 1e-6 < c < max(za, zb) - 1e-6])
            for t in ts:
                x, z = xa + (xb - xa) * t, za + (zb - za) * t
                pair = [z - 1e-5, z + 1e-5] if abs(z - self.belt) < 1e-5 and zb != za and self.foot else [z]       # over the ledge at the foot of the cabin
                out += [(x, self.skin(x, h) - 0.008, z + 0.008 * (len(pair) > 1)) for h in (pair if zb > za else pair[::-1])]
        out = [a for i, a in enumerate(out) if i == 0 or (Vector(a) - Vector(out[i - 1])).length > 1e-4]
        for s in sides:
            if "rl"[s] in self.seen:
                self.p.wire([(x, y if s == 0 else self.wide - y, z) for x, y, z in out], w)

    def wheels(self, xs, r=0.42, w=0.32):
        p, here = self.p, self.p.move.copy()
        for x in xs:
            for y, turn, s in ((0.05, 0.0, "r"), (self.wide - 0.05, math.pi, "l")):
                p.move = here @ Matrix.Translation((x, y, r)) @ Matrix.Rotation(turn, 4, "Z")
                tyre(p, r, w, 22 if s in self.seen else 12, plain=s not in self.seen)
        p.move = here

    # ---------------------------------------------------------------- cabin
    def cabin(self, foot, head, top, yb, yt, side, fore=(0.09, 0.07, 0.085, 0.07), aft=(0.16, 0.10, 0.13, 0.08), frame=CHROME, paint=None):
        """The upper half: four leaning walls with openings, and the dark inside. foot, head: from x to x at its foot and under the roof.
        top: how high it goes. yb, yt: how far its sides stand in from those of the body, below and above. side: the outlines of the side
        windows. fore, aft: how much wall there is round the windscreen and the rear window: beside it, below it, beside it at the top, above it."""
        p, w, paint = self.p, self.wide, paint or self.paint
        z0, z1 = self.belt, top
        h = z1 - z0
        self.foot, self.slope, self.yt, self.zt, self.head = yb, (yt - yb) / h, yt, z1, head
        near = Sheet(p, lambda x, z: (x, yb + (z - z0) * self.slope, z), (0, -1, 0))
        far = Sheet(p, lambda x, z: (x, w - yb - (z - z0) * self.slope, z), (0, 1, 0))
        front = Sheet(p, lambda y, z: (foot[1] - (z - z0) * (foot[1] - head[1]) / h, y, z), (1, 0, 0))
        back = Sheet(p, lambda y, z: (foot[0] + (z - z0) * (head[0] - foot[0]) / h, y, z), (-1, 0, 0))
        self.panels, self.front, self.back = [near, far], front, back
        flank = [(foot[0], z0), (foot[1], z0), (head[1], z1), (head[0], z1)]
        ends = [(yb, z0), (w - yb, z0), (w - yt, z1), (yt, z1)]
        pane = lambda a, b, c, d: [window([(yb + a, z0 + b), (w - yb - a, z0 + b), (w - yt - c, z1 - d), (yt + c, z1 - d)], 0.09)]
        for s, sheet, edge, holes in (("r", near, flank, side), ("l", far, flank, side), ("n", front, ends, pane(*fore) if fore else []), ("t", back, ends, pane(*aft) if aft else [])):
            loops = [edge] + [q for q, _ in holes]
            if s in self.seen:
                sheet.fill(loops, paint)
            sheet.fill(loops, ROOM, -0.05, inwards=True)
            for q in holes:
                self.glaze(sheet, q, s, frame)
        p.face(p.pts([(foot[0], yb, z0 + 0.012), (foot[1], yb, z0 + 0.012), (foot[1], w - yb, z0 + 0.012), (foot[0], w - yb, z0 + 0.012)]), ROOM)
        p.face(p.pts([(head[0], yt, z1 - 0.01), (head[1], yt, z1 - 0.01), (head[1], w - yt, z1 - 0.01), (head[0], w - yt, z1 - 0.01)])[::-1], ROOM)

    def glaze(self, sheet, hole, s, frame=CHROME):
        """A window: a thin frame, the light on the glass, and from inside the light of the day. s: on which side of the car it is."""
        rim, q = hole
        sheet.fill(q, GLASS, -0.03, inwards=True, quiet=True)
        if s not in self.seen:
            return
        sheet.ring(rim, q, frame, 0.012)
        sheet.walls(q, -0.06, 0.012, ROOM, hollow=True)
        a, b = min(u for u, _ in q), max(u for u, _ in q)
        c = (min(v for _, v in q) + max(v for _, v in q)) / 2
        k = -0.55 if sheet.flip else 0.55                                  # it leans to the right on its way up
        for at, wide in ((0.42, 0.13), (0.57, 0.035)) if s in self.glints else ():
            u = b + (a - b) * at if sheet.flip else a + (b - a) * at
            g = min(b - a, 1.3) * wide * (-1 if sheet.flip else 1)
            lo, hi = min(u, u + g), max(u, u + g)
            g = clip(clip(q, -1, k, k * c - lo), 1, -k, hi - k * c)
            if len(g) > 2:
                sheet.fill(g, GLINT, -0.015)

    def seats(self, xs, driver=None, bench=()):
        """Dark shapes behind the glass. xs: where the backs of the front seats stand. driver: the x of the steering wheel. bench: the x of a seat over the whole width."""
        p, w, z, d = self.p, self.wide, self.belt if self.foot else self.waist, self.foot
        for x in xs:
            for y in (d + 0.44, w - d - 0.44):
                self.seat(x, y, 0.29, z, 0.30, 0.53)
        for x in bench:
            self.seat(x, w / 2, w / 2 - d - 0.16, z, 0.27)
            for y in (d + 0.44, w - d - 0.44):
                self.seat(x - 0.02, y, 0.15, z, 0.42)
        if driver:
            y, r = d + 0.46, 0.21                                          # it is on the right
            p.tube([(driver - 0.42 * r * math.sin(a), y + r * math.cos(a), z + 0.10 + 0.9 * r * math.sin(a)) for a in (math.tau * i / 12 for i in range(13))], 0.022, ROOM, 5, caps=False)
            p.box(driver + 0.12, driver + 0.40, d + 0.08, w - d - 0.08, z, z + 0.09, ROOM)

    def seat(self, x, y, half, z, top, head=None):
        """The back of a seat, and its headrest up to the height head."""
        z, top, head = z - 0.1, z + top, head and z + head
        some = [soft([(y - half, z), (y + half, z), (y + half * 0.92, top), (y - half * 0.92, top)], [0, 0, 0.1, 0.1])]
        some += [soft([(y - 0.15, top - 0.05), (y + 0.15, top - 0.05), (y + 0.13, head), (y - 0.13, head)], [0, 0, 0.06, 0.06])] if head else []
        fore, aft = (Sheet(self.p, lambda u, v, a=a: (x - a - (v - z) * 0.22, u, v), (o, 0, 0)) for a, o in ((0.0, 1), (0.13, -1)))
        for q in some:
            fore.fill(q, ROOM); aft.fill(q, ROOM); fore.walls(q, -0.13, 0.0, ROOM)

    def lid(self, top, mat=None, over=0.012, wide=0.34):
        """A roof that nobody stands on, round on all sides."""
        p, w = self.p, self.wide
        (a, b), y, z = self.head, self.yt, self.zt
        rows = []
        for i, d in ROUND:
            d, i = 1 - d, i * wide - over
            rows.append(p.pts([(u, v, z + (top - z) * d) for u, v in soft([(a + i, y + i), (b - i, y + i), (b - i, w - y - i), (a + i, w - y - i)], 0.16)]))
        n = len(rows[0])
        for A, B in zip(rows, rows[1:]):
            for i in range(n):
                p.face((A[i], A[(i + 1) % n], B[(i + 1) % n], B[i]), mat or self.paint, True)
        p.face(rows[-1], mat or self.paint, True); p.face(rows[0][::-1], ROOM)

    # ---------------------------------------------------------------- what is fixed to it
    def reach(self, z, way=1):
        """How far the body reaches at a height: its nose (way 1) or its tail (way -1)."""
        q = self.path if way > 0 else self.path[::-1]
        for a, b in zip(q, q[1:]):
            if a[1] <= z <= b[1]:
                return a[0] + (b[0] - a[0]) * (z - a[1]) / max(b[1] - a[1], 1e-6)

    def around(self, x, way, out, end):
        """The outline of the body seen from above, moved outwards: from x = end on its right side round the nose (way 1) or the tail (way -1),
        which lies at x, to the same place on its left side."""
        q = [Vector(u) for u in [(end, 0.0)] + [(x - way * d, y) for y, d in self.rows[1:-1]] + [(end, self.wide)]]
        n = [Vector((b.y - a.y, a.x - b.x)).normalized() * way for a, b in zip(q, q[1:])]
        n = [n[0]] + [(a + b) / max(0.3, (a + b).dot(a)) for a, b in zip(n, n[1:])] + [n[-1]]
        return [tuple(a + b * out) for a, b in zip(q, n)]

    def strip(self, z0, z1, mat, way=1, end=None, out=0.01, thick=0.0):
        """A band round the nose or the tail that follows the body: a stripe of paint or, with thick, a bumper. end: how far it goes along the sides."""
        p, X = self.p, [self.reach(z, way) for z in (z0, z1)]
        if thick:
            X = [max(X, key=lambda x: way * x)] * 2
        end = X[0] - way * 0.42 if end is None else end
        ring = lambda out: [p.pts([(u, v, z) for u, v in self.around(x, way, out, end)]) for x, z in zip(X, (z0, z1))]
        turn = lambda *f: f if way > 0 else f[::-1]
        A, B = ring(out)
        quiet = [] if thick else [A, B, *zip(A, B)]
        for a, b, d, c in zip(A, A[1:], B, B[1:]):
            p.face(turn(a, b, c, d), mat, True)
        if thick:
            C, D = ring(out - thick)
            for a, b, c, d, e, f, g, h in zip(A, A[1:], B[1:], B, C, C[1:], D[1:], D):
                p.face(turn(d, c, g, h), mat); p.face(turn(e, f, b, a), mat)
            p.face(turn(C[0], A[0], B[0], D[0]), mat); p.face(turn(A[-1], C[-1], D[-1], B[-1]), mat)
            quiet = [C, D, (C[0], D[0]), (C[-1], D[-1])]
        p.wires += [(a, b, QUIET) for L in quiet for a, b in zip(L, L[1:])]

    def bumper(self, way, z0=0.42, z1=0.58, mat=CHROME, wrap=0.42, out=0.085):
        self.strip(z0, z1, mat, way, self.reach(z0, way) - way * wrap, out, 0.13)

    def plate(self, x, way, z0, z1, mat="sign", half=0.30):
        """A number plate that stands upright at x."""
        m, s = self.wide / 2, Sheet(self.p, lambda y, z: (x, y, z), (way, 0, 0))
        s.block(rounded(m - half, m + half, z0, z1, 0.02, 1), 0.025, mat)
        s.fill(rect(m - half * 0.62, m + half * 0.62, z0 + (z1 - z0) * 0.36, z0 + (z1 - z0) * 0.62), "sign_ink" if mat == "sign" else "hall_line", 0.035)

    def handle(self, x, z, long=0.24, mat=CHROME):
        for s, k in zip(self.sides, "rl"):
            if k in self.seen:
                s.block(rounded(x, x + long, z, z + 0.065, 0.02, 1), 0.03, mat)

    def end(self, way, z0, z1):
        """The nose (way 1) or the tail (way -1) as a sheet to draw on, between two heights at which the body is straight."""
        a, b = self.reach(z0, way), self.reach(z1, way)
        return Sheet(self.p, lambda y, z: (a + (b - a) * (z - z0) / (z1 - z0), y, z), (way, 0, 0))

    def wipers(self):
        """Two wipers at rest, and the dark gap under them."""
        p, w, x, z = self.p, self.wide, self.front(0, self.belt)[0], self.belt
        p.face(p.pts([(x - 0.02, 0.30, z + 0.012), (x + 0.07, 0.30, z + 0.012), (x + 0.07, w - 0.30, z + 0.012), (x - 0.02, w - 0.30, z + 0.012)]), ROOM)
        for y in (0.42 * w, 0.76 * w):
            self.front.wire([(y, z + 0.07), (y - 0.25 * w, z + 0.17)], 0.8, 0.02)

    def inside(self, back, cowl, head, top, side=(), screen=None, gate=None):
        """The dark inside of a van, from the wall behind the seats to the windscreen. cowl, head: where the windscreen starts and ends, in x.
        gate: the outline of a back window; without one there is a wall behind the seats, with a small window in it."""
        p, w, z, a = self.p, self.wide, self.waist, self.lay(0.0, top)
        ends = [(0, z), (w, z), (w - a, top), (a, top)]
        for s in self.high:
            s.fill([[(back, z), (cowl, z), (head, top), (back, top)]] + [q for q, _ in side], ROOM, -0.05, inwards=True)
        self.front.fill([ends, screen[0]], ROOM, -0.05, inwards=True)
        if gate:
            self.back.fill([ends, gate[0]], ROOM, -0.05, inwards=True)
        else:
            s = Sheet(p, lambda y, h: (back, y, h), (1, 0, 0))
            s.fill(ends, ROOM); s.fill(rounded(0.45, w - 0.45, z + 0.28, z + 0.85, 0.08, 2), GLASS, 0.012, quiet=True)
        p.face(p.pts([(back, 0, z), (cowl, 0, z), (cowl, w, z), (back, w, z)]), ROOM); p.face(p.pts([(back, a, top), (head, a, top), (head, w - a, top), (back, w - a, top)])[::-1], ROOM)


# ================================================================== the cars
def arc_(x, z, r, a, b, n=5):
    """A part of a circle, for the edge of a door over a wheel."""
    return [(x + r * math.cos(math.radians(a + (b - a) * i / n)), z + r * math.sin(math.radians(a + (b - a) * i / n))) for i in range(n + 1)]


def saloon(c, T, N, a, b, top, lit=False, lid=True, plate="sign"):
    """Three boxes: a bonnet, a cabin, a boot. T, N: its tail and its nose. a, b: the ends of the flat part of its roof."""
    w, belt = c.wide, max(top * 0.565, 1.085)                              # the shoulders stay clear of the wheels
    cowl, shelf, r = b + 0.86, a - 0.62, 0.42
    aft, fore = max(a - 0.20, T + 0.84), min(b + 1.02, N - 0.84)          # a short car: the arches keep clear of its ends
    c.body([(N - 0.17, 0.32), (N - 0.06, 0.41, 0, "-"), (N - 0.045, 0.59), (N, belt - 0.165, 0.15), (cowl, belt), (shelf, belt), (T, belt - 0.07, 0.15), (T + 0.045, 0.59, 0, "-"), (T + 0.06, 0.41), (T + 0.17, 0.32)],
           [(aft, r, 0.50), (fore, r, 0.50)])
    zt = top - (0.17 if lid else RIM)
    g, h = belt + 0.085, top - 0.215
    mid = (a + b) / 2 + 0.27
    c.cabin((shelf + 0.06, cowl - 0.06), (a - 0.13, b + 0.15), zt, 0.15, 0.24,
            [window([(mid + 0.06, g), (cowl - 0.30, g), (b + 0.10, h), (mid + 0.06, h)], [0.05, 0.14, 0.09, 0.05]), window([(a + 0.10, g), (mid - 0.06, g), (mid - 0.06, h), (a + 0.24, h)], [0.07, 0.05, 0.05, 0.10])],
            fore=(0.09, 0.07, 0.085, zt - h), aft=(0.16, 0.10, 0.13, zt - h))
    c.seats([mid + 0.22], cowl - 0.62, [a + 0.30])
    c.wheels((aft, fore), r)
    if lid:
        c.lid(top)
    # doors, and the line of the shoulder
    c.seam([(mid, zt), (mid, 0.40)])
    c.seam([(fore - 0.36, belt)] + arc_(fore, r, 0.58, 128, 180))
    c.seam([(aft + 0.27, belt)] + arc_(aft, r, 0.58, 62, 0))
    c.seam([(T + 0.13, belt - 0.245), (a, belt - 0.185), (b + 0.7, belt - 0.185), (N - 0.13, belt - 0.28)], 0.4)
    c.handle(mid + 0.12, belt - 0.30); c.handle(a + 0.36, belt - 0.30)
    c.bumper(1, wrap=0.34); c.bumper(-1)
    if "n" in c.seen:
        s = c.end(1, 0.59, belt - 0.165)
        z0, z1 = 0.65, belt - 0.23
        s.fill(rounded(0.15, w - 0.15, z0, z1, 0.05, 2), DARK, 0.012)
        for y in (0.18, w - 0.18 - 0.40):
            s.block(rounded(y, y + 0.40, z0 + 0.03, z1 - 0.03, 0.04, 2), 0.03, "lamp" if lit else "cloth", CHROME)
        for k in (0.36, 0.68):
            s.wire([(0.66, z0 + (z1 - z0) * k), (w - 0.66, z0 + (z1 - z0) * k)], 0.5, 0.02)
        c.plate(N + 0.05, 1, 0.41, 0.59, plate)
        c.wipers()
    if "t" in c.seen:
        s = c.end(-1, 0.59, belt - 0.07)
        z0, z1 = 0.65, belt - 0.21
        for y, way in ((0.16, 1), (w - 0.16, -1)):
            for u, v, mat in ((0.0, 0.36, "banner"), (0.36, 0.50, "cloth_c")):
                s.fill(rect(min(y + way * u, y + way * v), max(y + way * u, y + way * v), z0, z1), mat, 0.012)
        c.plate(T + 0.03, -1, 0.66, 0.84, plate)


def onebox(c, T, N, top, waist, snub, rake, upper=None, stripe=None, gate=False, lit=False, r=0.46, lid=True, screen=0.22):
    """A van, all in one box. T, N: its tail and its nose. waist: how high its windows start. snub: how far the nose reaches out under the
    windscreen, rake: how far the windscreen leans back. gate: a back window. lid=False: something else lies on it as a roof."""
    p, w = c.p, c.wide
    cowl = N - snub
    head, zt = cowl - rake, top - (0.22 if lid else RIM)
    x_at = lambda z: cowl - rake * (z - waist) / (zt - waist)              # the windscreen, seen from the side
    lo, hi = waist + 0.10, zt - (0.10 if lid else 0.24)
    aft, fore, R = T + 0.86, N - 0.88, r + 0.08
    cab = fore - 0.86                                                      # where the doors of the cab end
    glass = lambda a, b, slant=False: window([(a, lo), (b(lo) if slant else b, lo), (b(hi) if slant else b, hi), (a, hi)], [0.06, 0.13 if slant else 0.06, 0.09 if slant else 0.06, 0.06])
    side = [glass(cab + 0.08, lambda z: x_at(z) - 0.25, True)] + ([glass(T + 0.24, cab - 0.10)] if gate else [])
    pane = lambda k, up: window([(k, lo), (w - k, lo), (w - k - 0.03, up), (k + 0.03, up)], 0.09)
    fore_, aft_ = pane(screen, hi + (0.02 if lid else 0.06)), pane(0.26, hi - 0.02) if gate else None
    roof = [(head, zt), (head - 0.22, top, 0.12), (T + 0.06, top, 0.12)] if lid else [(x_at(zt + 0.03), zt + 0.03), (T, zt + 0.03, 0, ".")]
    c.body([(N - 0.14, 0.34), (N - 0.055, 0.45, 0, "-"), (N - 0.045, 0.64)] + ([(N, waist - 0.26, 0.18)] if snub > 0.2 else []) + [(cowl, waist, 0, "o")] + roof
           + ([(T, zt, 0, "b")] if gate else []) + [(T, waist), (T, 0.64, 0, "-"), (T, 0.45), (T + 0.10, 0.34)],
           [(aft, r, R), (fore, r, R)], 0.34, 0.14, waist, 0.05, side, fore_, aft_, upper)
    c.inside(T if gate else cab - 0.03, cowl, head, zt, side, fore_, aft_)
    c.seats([cab + 0.40], cowl - 0.62, [T + 1.3] if gate else ())
    c.wheels((aft, fore), r)
    if stripe:
        c.strip(waist - 0.52, waist - 0.28, stripe, 1, T + 0.15)
    c.seam([(cab, zt), (cab, 0.44)]); c.seam([(cowl - 0.10, waist)] + arc_(fore, r, R + 0.09, 55, 180, 9))
    c.handle(cab + 0.10, waist - 0.18)
    c.bumper(1, 0.45, 0.63, wrap=0.26); c.bumper(-1, 0.45, 0.63, wrap=0.24)
    if "n" in c.seen:
        s = c.end(1, 0.64, waist - 0.26 if snub > 0.2 else waist)
        z = waist - 0.50
        for y in (0.38, w - 0.38):
            lamp(s, y, z, 0.15, lit)
        s.fill(rounded(0.66, w - 0.66, z - 0.09, z + 0.09, 0.05, 2), DARK, 0.012)
        s.wire([(0.70, z), (w - 0.70, z)], 0.5, 0.02)
        c.plate(N + 0.05, 1, 0.45, 0.63)
    if "t" in c.seen:
        s = c.end(-1, 0.64, waist)
        for y in (0.17, w - 0.17 - 0.16):
            s.fill(rounded(y, y + 0.16, 0.74, 1.14, 0.03, 1), "banner", 0.012)
            s.fill(rect(y, y + 0.16, 0.74, 0.86), "cloth_c", 0.022)
        c.plate(T, -1, 0.80, 0.98)


def lamp(s, y, z, r, lit=False):
    """A round headlamp in its ring."""
    s.block(circle(y, z, r, 14), 0.03, CHROME)
    s.fill(circle(y, z, r * 0.74, 12), "lamp" if lit else "cloth", 0.04)


def kei(c, T, N, top, lit=False, upper=None):
    """A small upright car with two boxes: a short high bonnet, and a cabin that goes on to the tail."""
    w, belt, r = c.wide, top * 0.56, 0.38
    aft, fore, R = T + 0.72, N - 0.76, 0.45
    cowl = N - 0.62
    c.body([(N - 0.12, 0.32), (N - 0.05, 0.40, 0, "-"), (N - 0.04, 0.54), (N, belt - 0.11, 0.16), (cowl, belt), (T + 0.02, belt, 0.08), (T, 0.54, 0, "-"), (T, 0.40), (T + 0.06, 0.32)], [(aft, r, R), (fore, r, R)], 0.32, 0.12)
    foot, head, zt = (T + 0.10, cowl - 0.04), (T + 0.36, cowl - 0.50), top - 0.18
    g, h, mid = belt + 0.08, zt - 0.05, (head[0] + head[1]) / 2 + 0.10
    c.cabin(foot, head, zt, 0.13, 0.20, [window([(mid + 0.06, g), (foot[1] - 0.22, g), (head[1] - 0.06, h), (mid + 0.06, h)], [0.05, 0.13, 0.09, 0.05]), window([(foot[0] + 0.22, g), (mid - 0.06, g), (mid - 0.06, h), (head[0] + 0.12, h)], [0.09, 0.05, 0.05, 0.09])],
            fore=(0.09, 0.07, 0.08, 0.05), aft=(0.12, 0.09, 0.11, 0.05), paint=upper)
    c.lid(top, upper)
    c.seats([mid + 0.10], cowl - 0.50, [T + 0.75])
    c.wheels((aft, fore), r, 0.28)
    c.seam([(mid, zt), (mid, 0.40)]); c.seam([(fore - 0.30, belt)] + arc_(fore, r, 0.53, 126, 180))
    c.seam([(T + 0.13, belt - 0.21), (N - 0.13, belt - 0.21)], 0.4)
    c.handle(mid + 0.10, belt - 0.33)
    c.bumper(1, 0.40, 0.52, wrap=0.18); c.bumper(-1, 0.40, 0.52, wrap=0.14)
    if "n" in c.seen:
        s = c.end(1, 0.54, belt - 0.11)
        for y in (0.33, w - 0.33):
            lamp(s, y, 0.78, 0.145, lit)
        s.fill(rounded(0.60, w - 0.60, 0.72, 0.84, 0.05, 2), DARK, 0.012)
        c.plate(N + 0.04, 1, 0.38, 0.55, "cloth_c", 0.27)
        c.wipers()
    if "t" in c.seen:
        s = c.end(-1, 0.54, belt - 0.05)
        for y in (0.17, w - 0.17 - 0.17):
            s.fill(rounded(y, y + 0.17, 0.66, 0.92, 0.04, 2), "banner", 0.012); s.fill(rect(y, y + 0.17, 0.66, 0.74), "cloth_c", 0.022)
        c.plate(T, -1, 0.64, 0.81, "cloth_c", 0.27)


def estate(c, T, N, top, lit=False):
    """A long roof with a rack on it, and an upright tail."""
    w, belt, r = c.wide, max(top * 0.565, 1.085), 0.42
    aft, fore, cowl = T + 0.98, N - 0.93, N - 1.09
    c.body([(N - 0.17, 0.32), (N - 0.06, 0.41, 0, "-"), (N - 0.045, 0.59), (N, belt - 0.13, 0.15), (cowl, belt), (T + 0.02, belt, 0.06), (T, 0.59, 0, "-"), (T + 0.02, 0.41), (T + 0.15, 0.32)], [(aft, r, 0.50), (fore, r, 0.50)])
    foot, head, zt = (T + 0.10, cowl - 0.06), (T + 0.34, cowl - 0.70), top - 0.17
    g, h, mid, rear = belt + 0.085, zt - 0.05, (T + N) / 2 + 0.05, T + 1.30
    c.cabin(foot, head, zt, 0.15, 0.24, [window([(mid + 0.06, g), (foot[1] - 0.25, g), (head[1] - 0.05, h), (mid + 0.06, h)], [0.05, 0.14, 0.09, 0.05]), window(rect(rear + 0.06, mid - 0.06, g, h), 0.05),
                                         window([(foot[0] + 0.20, g), (rear - 0.06, g), (rear - 0.06, h), (head[0] + 0.10, h)], [0.08, 0.05, 0.05, 0.08])], aft=(0.13, 0.10, 0.11, 0.05))
    c.lid(top)
    c.seats([mid + 0.22], cowl - 0.62, [T + 1.7])
    c.wheels((aft, fore), r)
    c.seam([(mid, zt), (mid, 0.40)]); c.seam([(rear, zt), (rear, belt - 0.10)] + arc_(aft, r, 0.58, 58, 0)); c.seam([(fore - 0.36, belt)] + arc_(fore, r, 0.58, 128, 180))
    c.seam([(T + 0.13, belt - 0.185), (N - 1.6, belt - 0.185), (N - 0.13, belt - 0.26)], 0.4)
    c.handle(mid + 0.12, belt - 0.30); c.handle(rear + 0.14, belt - 0.30)
    c.bumper(1, wrap=0.34); c.bumper(-1, wrap=0.34)
    # the rack
    p, a, b = c.p, head[0] + 0.25, head[1] - 0.30
    for y in (c.yt + 0.14, w - c.yt - 0.14):
        p.box(a, b, y - 0.03, y + 0.03, top + 0.10, top + 0.16, RUBBER)
        for x in (a + 0.1, b - 0.16):
            p.box(x, x + 0.06, y - 0.03, y + 0.03, top - 0.08, top + 0.10, RUBBER)
    for i in range(4):
        x = a + 0.12 + (b - a - 0.30) * i / 3
        p.box(x, x + 0.06, c.yt + 0.11, w - c.yt - 0.11, top + 0.10, top + 0.14, RUBBER)
    if "n" in c.seen:
        s = c.end(1, 0.59, belt - 0.13)
        z = 0.765
        s.fill(rounded(0.15, w - 0.15, z - 0.12, z + 0.12, 0.05, 2), DARK, 0.012)
        for y in (0.30, 0.56, w - 0.30, w - 0.56):
            lamp(s, y, z, 0.105, lit)
        s.block(rect(0.72, w - 0.72, z - 0.025, z + 0.025), 0.03, CHROME)
        c.plate(N + 0.05, 1, 0.41, 0.59)
        c.wipers()
    if "t" in c.seen:
        s = c.end(-1, 0.59, belt - 0.05)
        for y in (0.15, w - 0.15 - 0.20):
            s.fill(rounded(y, y + 0.20, 0.66, belt - 0.13, 0.03, 1), "banner", 0.012); s.fill(rect(y, y + 0.20, 0.72, 0.80), "cloth_c", 0.022)
        s.wire([(0.45, belt - 0.13), (w - 0.45, belt - 0.13)], 0.45)
        c.plate(T, -1, 0.70, 0.88)


BODIES = dict(saloon=(2.2, 1.92, 5.0), kei=(1.9, 2.0, 4.0), estate=(2.2, 1.92, 5.0), van=(2.0, 2.65, 4.3))        # how wide, high and long they are
LEAST = dict(saloon=(1.6, 3.4), kei=(1.8, 3.4), estate=(1.6, 4.2), van=(2.0, 3.4))        # how high and how long they have to be at least


def front(p, x, y, z, mat="cloth_b", tail=False, long=None, lit=False, w=None, high=None, body="saloon"):
    """Parked with its nose towards the viewer, or with its tail. x: its left side, y: its front end.
    body: saloon, kei (small and upright), estate, van (small, with a flat face). A narrower one stands in the middle of the 2.2 cells of a saloon."""
    if body not in BODIES:
        raise SystemExit(f"No car body called '{body}'. There are: {', '.join(BODIES)}")
    W, H, L = BODIES[body]
    x, w, high, long = x if w else x + (2.2 - W) / 2, w or W, high or H, long or L
    low, short = LEAST[body]
    if high < low or long < short:
        raise SystemExit(f"The car body '{body}' has to be at least {low} high and {short} long")
    pale = "hall_cream" if mat.startswith("hall") else "cloth"
    pale = pale if pale != mat else "hall_teal" if mat.startswith("hall") else "cloth_b"
    with Car(p, across(x, y, z, w, 0.0 if tail else long, tail), w, mat, "rlt" if tail else "rln", "nt") as c:
        if body == "saloon":
            saloon(c, 0.0, long, long * 0.29, long * 0.61, high, lit)
        elif body == "kei":
            kei(c, 0.0, long, high, lit, pale)
        elif body == "estate":
            estate(c, 0.0, long, high, lit)
        elif body == "van":
            onebox(c, 0.0, long, high, 1.40, 0.02, 0.30, pale, None, True, lit, 0.40)


def along(x, y, z, wide, way=1):
    """Where a car stands along the lane. x: its own zero, y: its side towards the viewer. way: 1 when its nose points to the right."""
    return Matrix.Translation((x, y, z)) if way > 0 else Matrix.Translation((x, y + wide, z)) @ Matrix.Rotation(math.pi, 4, "Z")


def across(x, y, z, wide, end, tail=False):
    """Where a car stands with its nose to the viewer, or with its tail. x: its left side as seen, y: the end that is nearer. end: where that end lies in the car's own measures."""
    if tail:
        return Matrix.Translation((x + wide, y - end, z)) @ Matrix.Rotation(math.pi / 2, 4, "Z")
    return Matrix.Translation((x, y + end, z)) @ Matrix.Rotation(-math.pi / 2, 4, "Z")


def side(S, name, x0, x1, z, mat="vend", y=0.2, deep=2.1, taxi=False, way=1):
    """A car that stands along the lane. Its roof reaches from x0 to x1, two cells over the ground, and has the pale rim: it can be
    stood on. way: 1 when its nose points to the right."""
    top, m, r = 2.0, (x0 + x1) / 2, (x1 - x0) / 2
    at = along(m, y, z, deep, way)
    with S.part(name) as p:
        with Car(p, at, deep, mat, "rnt" if way > 0 else "lnt") as c:
            saloon(c, -r - 1.35, r + 1.95, -r, r, top, lid=False, plate="hall_teal" if taxi else "sign")
            if taxi:
                for s, k in zip(c.sides, "rl"):
                    if k in c.seen:
                        n = 13
                        for i in range(n):
                            u = -r + 0.42 + (2 * r + 0.0) * i / n
                            s.fill(rect(u, u + r / n, 0.60, 0.70), DARK, 0.01, quiet=True)
    shade(S, name, x0 - 2.4, x1 + 2.4, y, z, 0.80)
    platform(S, name + " roof", c, -r, r, top, mat, at)
    if taxi:
        lantern(S, name + " lantern", m, y + 0.62, z + top)


def lantern(S, name, x, y, z):
    """The lamp on the roof of a taxi."""
    from parts import letters
    with S.part(name, floor=2) as p:
        p.box(x - 0.40, x + 0.40, y, y + 0.30, z, z + 0.05, RUBBER)
        p.extrude(soft([(x - 0.36, z + 0.05), (x + 0.36, z + 0.05), (x + 0.30, z + 0.30), (x - 0.30, z + 0.30)], [0, 0, 0.07, 0.07]), "xz", y + 0.04, y + 0.26, "lamp")
    with S.part(name + ", writing", floor=2, reads=1) as p:
        letters(p, "TAXI", [x], z + 0.11, 0.12, y + 0.04, "ink", 0.2, 0.3)


def shade(S, name, x0, x1, y, z, high):
    """The lower half of a flank lies in its own shade, with a hard edge along the car: something nobody sees sticks out from it at that height."""
    with S.part(name + " shade", draw=0) as p:
        p.box(x0, x1, y - 0.87 * high, y + 0.2, z + high, z + high + 0.004, "wall")


def platform(S, name, c, a, b, top, mat, at, over=0.03, e=0.16, f=0.16):
    """The roof she stands on: flat from a to b, with round ends of the lengths e and f down to the glass. at: where the car stands."""
    with S.part(name, floor=2) as p:
        p.move = at
        t = [math.pi / 2 * i / 5 for i in range(6)]
        q = [(a - e, top - RIM), (b + f, top - RIM)] + [(b + f * math.cos(k), top - RIM + RIM * math.sin(k)) for k in t[1:]] + [(a - e * math.sin(k), top - RIM + RIM * math.cos(k)) for k in t[:-1]]
        p.extrude(q, "xz", c.yt - over, c.wide - c.yt + over, mat, front="deck_lip", smooth=True)


def van(S, name, x0, x1, z, mat="cloth", stripe="cloth_b", y=0.2, deep=2.3, way=1):
    """A delivery van along the lane, three cells high. Its roof reaches from x0 to x1 and can be stood on."""
    top, m, r = 3.0, (x0 + x1) / 2, (x1 - x0) / 2
    at = along(m, y, z, deep, way)
    with S.part(name) as p:
        with Car(p, at, deep, mat, "rnt" if way > 0 else "lnt") as c:
            onebox(c, -r - 0.10, r + 1.10, top, 1.56, 0.42, 0.51, None, stripe, lid=False)
            c.yt = c.lay(0.0, top - RIM)
            c.seam([(-0.40, top - RIM), (-0.40, 0.44)])
            c.handle(r - 1.98, 1.38)
    shade(S, name, x0 - 0.8, x1 + 1.8, y, z, 1.0)
    platform(S, name + " roof", c, -r, r, top, mat, at, e=0.10)


def motorbike(p, x, y, z, mat="vend", way=1):
    """An old road bike: a long tank, a round lamp, an open engine. Seen from the side, x is its middle."""
    X = lambda u: x + way * u
    P = lambda *q: [(X(a), z + b) for a, b in q]
    for u in (-0.98, 1.02):
        c = (X(u), z + 0.44)
        p.cyl((c[0], y, c[1]), (c[0], y + 0.2, c[1]), 0.44, "frame", 26)
        p.mark(circle(*c, 0.32, 24), y, "unit_dark", 0.01)
        p.mark(circle(*c, 0.12, 14), y, "unit", 0.02)
        for i in range(8):
            a = math.tau * i / 8
            p.wire([(c[0] + 0.12 * math.cos(a), y - 0.024, c[1] + 0.12 * math.sin(a)), (c[0] + 0.31 * math.cos(a), y - 0.024, c[1] + 0.31 * math.sin(a))], 0.4)
    p.tube([(X(1.02), y - 0.05, z + 0.44), (X(0.66), y - 0.05, z + 1.18)], 0.045, "unit", 8)                 # the fork
    p.tube([(X(-0.98), y - 0.04, z + 0.44), (X(-0.25), y - 0.04, z + 0.42)], 0.05, "unit", 8)
    p.extrude(P((-0.34, 0.26), (0.36, 0.26), (0.44, 0.52), (0.26, 0.80), (-0.24, 0.80), (-0.42, 0.52)), "xz", y - 0.02, y + 0.26, "unit_dark")      # the engine
    for i in range(3):
        p.wire([(X(-0.18), y - 0.03, z + 0.56 + 0.07 * i), (X(0.24), y - 0.03, z + 0.56 + 0.07 * i)], 0.5)
    p.mark(circle(X(-0.10), z + 0.40, 0.13, 16), y - 0.02, "unit", 0.01)
    p.extrude(P((-0.12, 0.80), (0.52, 0.92), (0.62, 1.08), (0.46, 1.22), (0.06, 1.20), (-0.18, 1.02)), "xz", y - 0.05, y + 0.29, mat)                # the tank
    p.wire([(X(-0.05), y - 0.058, z + 0.98), (X(0.54), y - 0.058, z + 1.04)], 0.5)
    p.extrude(P((-0.95, 0.96), (-0.14, 0.88), (-0.12, 1.02), (-0.76, 1.10), (-1.06, 1.16)), "xz", y - 0.02, y + 0.26, "frame")                       # the seat
    p.extrude(P((-1.08, 1.02), (-0.86, 0.94), (-0.80, 1.06), (-1.08, 1.18)), "xz", y - 0.03, y + 0.27, mat)
    p.mark(circle(X(-1.06), z + 1.10, 0.05, 10), y - 0.03, "banner", 0.01)
    p.cyl((X(0.70), y + 0.12, z + 1.10), (X(0.88), y + 0.12, z + 1.08), 0.14, "unit", 16)
    p.tube([(X(0.64), y - 0.16, z + 1.34), (X(0.60), y + 0.12, z + 1.26), (X(0.64), y + 0.4, z + 1.34)], 0.03, "frame", 6)
    p.tube([(X(0.30), y - 0.07, z + 0.50), (X(0.42), y - 0.07, z + 0.26), (X(-0.30), y - 0.07, z + 0.20), (X(-1.10), y - 0.07, z + 0.30)], 0.055, "unit", 8)
    p.tube([(X(-0.18), y + 0.05, z + 0.24), (X(-0.34), y - 0.2, z)], 0.025, "frame", 5)
