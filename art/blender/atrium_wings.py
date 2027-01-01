"""What hangs in the shaft of light: eight long quiet feathers, one above the other on one thread. Each of them hangs by two slanting threads from a knot, like
the pieces of a mobile, and none of them is level: one end points up, the other one down, and each is a little further round than the one before it. So they
can never be taken for something to stand on. They turn so slowly that one only sees it when one stands still.

They have the cool grey of the glass behind them, so that she, the blades of the orb and everything else that matters stands out before them; only their quill
is cream, a thin line that runs out into the point. On its upper side the vane is narrow and darker, on its lower side broad, and as in every real feather it is torn
in one or two places, and no two alike. The lowest one ends above height 6.5: behind the two lowest floors, where she lands and fights, there is only glass.
Every face is there once and is seen from both sides, and the vane begins where the quill ends: two that lie in one another would flicker while it turns.
This file draws them into art/source/holo/atrium_wings.json as a solid of flat faces; atrium_shaft.py hangs it up."""
import json
import math
import os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FOOT, ROOF = 6.5, 30.2                                                     # between these heights of the room it hangs
MANY, FIRST, GAP, STEP, TURN = 8, 1.95, 2.62, 67.0, 140                    # how many, how high the middle of the lowest one is above FOOT, how far one is above the other and further round, seconds for one turn
TILT = (34, 41, 30, 38, 44, 32, 40, 35)                                    # how steep each one hangs
ROLL = 42                                                                  # and how far it is turned about its own length, so that one always sees a little of its broad side
HALF = (1.70, 2.05, 2.30, 2.45, 2.45, 2.25, 2.05, 1.70)                    # half as long as each one is
HIGH = ROOF - FOOT
UNIT = 6.0                                                                 # so many cells are 1 in the file: the ink is as wide as it is on something of that height
KNOT, HELD = 1.30, .40                                                     # how high the knot is above the middle of a feather, and where its threads hold it, as a share of its half length


VANE = -.72                                                                # where the vane begins. What lies before it is bare quill
TORN = (((-.18, .42), (.30,)), ((.16,), (-.10,)), ((-.30, .30), ()), ((.05, .55), (.42,)), ((-.22,), (.12,)), ((.24,), ()), ((-.34, .12), (.36,)), ((.34,), (-.16,)))      # where the vane of each one is torn: below the quill, above it
BROAD, NARROW = .30, .105                                                  # how broad the vane is below and above the quill, as a share of half the length


def spine(t):
    """The quill from above: it bends like a bow. t: -1 its bare end, 1 the point of the feather."""
    return .13 * (1 - t * t) - .05 * t


def thick(t):
    """Half as thick as the quill is here: it runs out into the point."""
    return .017 * (1 - ((t + 1) / 2) ** 2) + .002


def full(t):
    """How much of its breadth the vane has here: soon all of it, then less and less, up to the point."""
    u = min(1.0, max(0.0, (t - VANE) / (1 - VANE))); return max(0.0, math.sin(math.pi * u ** .60)) ** .62


def vane(side, torn):
    """One side of the vane as pieces between the tears: (points on the quill, points on the edge). The barbs run slantwise towards the point, and so do the tears."""
    wide, lean = (-BROAD, .20) if side < 0 else (NARROW, .13); out = []
    for a, b in zip((VANE, *torn), (*torn, 1.0)):
        n = max(3, round((b - a) * 11)); S, E = [], []
        for i in range(n + 1):
            q = i / n; t = a + (b - a) * q; e = t + lean * (1 - t) / 1.7 + (.030 * (1 - q) ** 3 if a > VANE else 0) - (.030 * q ** 3 if b < 1 else 0)
            S.append((t, spine(t) + math.copysign(thick(t), side))); E.append((e, spine(e) + wide * full(e) * (1 - (.10 * q ** 6 if b < 1 else 0))))
        out.append((S, E))
    return out


def place(k, q, turn=0.0):
    """A point of the flat feather, in cells round the thread."""
    a, b, c, l = math.radians(k * STEP + turn), math.radians(TILT[k]), math.radians(ROLL), HALF[k]; t, v = q
    x, y, z = t * l, (v - .10) * l * math.cos(c), -(.13 * t * t) * l + (v - .10) * l * math.sin(c)          # both ends hang a little
    x, z = x * math.cos(b) - z * math.sin(b), x * math.sin(b) + z * math.cos(b)
    return x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a), FIRST + k * GAP + z


def feather(k):
    """One of them, flat: its faces (points, tone) and its lines."""
    faces, lines = [], []; T = sorted({round(-1 + .28 * i / 4, 4) for i in range(5)} | {round(q[0], 4) for side in (-1, 1) for S, _ in vane(side, TORN[k][side > 0]) for q in S})
    for side, tone in ((-1, "light"), (1, "deep")):
        for S, E in vane(side, TORN[k][side > 0]):
            faces += [([S[i], S[i + 1], E[i + 1], E[i]], tone) for i in range(len(S) - 1)]; lines += list(zip(E, E[1:])) + [(S[0], E[0])] + ([(S[-1], E[-1])] if S[-1][0] < 1 else [])
            if side < 0:                                                   # a few barbs, not all the way, so that the broad side is not one bare board
                lines += [(tuple(a + (b - a) * u for a, b in zip(S[i], E[i])), tuple(a + (b - a) * w for a, b in zip(S[i], E[i]))) for i, u, w in ((j, (.34, .12, .46)[j % 3], (.90, .62, .98)[j % 3]) for j in range(1, len(S) - 1, 2))]
    up, low = [(t, spine(t) + thick(t)) for t in T], [(t, spine(t) - thick(t)) for t in T]
    faces += [([up[i], low[i], low[i + 1], up[i + 1]], "mid") for i in range(len(T) - 1)]; lines += list(zip(low, low[1:])) + [(up[0], low[0])] + list(zip(up[:4], up[1:4]))
    return faces, lines


def draw():
    P, at, faces, lines = [], {}, [], []

    def put(v):
        v = tuple(round(u / UNIT, 5) for u in v)
        if v not in at:
            at[v] = len(P); P.append(list(v))
        return at[v]
    for k in range(MANY):
        F_, L = feather(k); m = FIRST + k * GAP; knot = put((0, 0, m + KNOT))
        faces += [{"at": [put(place(k, v)) for v in q], "tone": tone} for q, tone in F_]; lines += [[put(place(k, a)), put(place(k, b))] for a, b in L]
        lines += [[knot, put(place(k, (side * HELD, spine(side * HELD))))] for side in (-1, 1)]
        lines.append([knot, put(place(k + 1, (0, spine(0)))) if k < MANY - 1 else put((0, 0, HIGH))])           # every one hangs from the quill of the one above it
    json.dump({"kind": "solid", "about": "eight feathers on threads, for the shaft of light (art/blender/atrium_wings.py draws it)", "spin": TURN, "points": P, "faces": faces, "lines": lines},
              open(f"{ROOT}/art/source/holo/atrium_wings.json", "w"), separators=(",", ":"))


draw()
if __name__ == "__main__":
    print("the lowest point is at height", round(FOOT + min(place(k, v)[2] for k in range(MANY) for q, _ in feather(k)[0] for v in q), 2))
