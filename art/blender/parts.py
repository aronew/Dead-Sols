"""Things that several places of the city share. Everything is measured in cells; see place_kit.py."""
import math

from mathutils import Vector

from place_kit import RIM, arc, bend, circle, rect, rounded


def gantry(S, name, x0, x1, z, foot, posts, rail=True, back=1.3):
    """A steel walkway you can jump up through. It has a pale rim, so it reads at a glance."""
    with S.part(name, floor=2) as p:
        p.box(x0, x1, -0.74, back, z - RIM, z, "deck_lip", top="deck", bottom="deck_low")
        p.box(x0 + 0.02, x1 - 0.02, -0.68, -0.56, z - 0.42, z - RIM, "deck")
        p.box(x0 + 0.02, x1 - 0.02, back - 0.14, back - 0.02, z - 0.42, z - RIM, "deck")
        for x in (x0 + 0.02, x1 - 0.14):
            p.box(x, x + 0.12, -0.56, back - 0.14, z - 0.42, z - RIM, "deck")
        n = round((x1 - x0) / 0.9)
        for i in range(1, n):
            x = x0 + (x1 - x0) * i / n
            p.box(x - 0.04, x + 0.04, -0.56, back - 0.14, z - 0.30, z - RIM, "deck_low")
        p.bolts([(x0 + 0.25 + (x1 - x0 - 0.5) * i / n, z - 0.27) for i in range(n + 1)], -0.68, 0.035, 0.4)
        for x, h in ((x0 + 0.9, 0.2), (x1 - 1.3, 0.26)):
            p.drip(x, z - RIM, -0.68, h, "deck_drip", 0.03)
    with S.part(name + " legs") as p:
        y = back - 0.42
        for x in posts:
            p.box(x - 0.12, x + 0.12, y, y + 0.24, foot, z - 0.38, "deck")
            p.box(x - 0.26, x + 0.26, y - 0.13, y + 0.37, foot, foot + 0.1, "deck")
            for s in (-1, 1):
                q = x + s * 0.95
                if x0 + 0.1 < q < x1 - 0.1:
                    p.extrude([(x + s * 0.1, z - 1.45), (x + s * 0.1, z - 1.22), (q - s * 0.08, z - 0.38), (q + s * 0.12, z - 0.38)], "xz", y + 0.06, y + 0.18, "deck")
        if rail:
            p.railing(x0 + 0.12, x1 - 0.12, back - 0.1, z, "rail", 1.15, 1.5, 0.045)


def bench(p, x0, x1, y, mat):
    n = max(1, round((x1 - x0) / 1.3))
    w = (x1 - x0) / n
    p.box(x0, x1, y - 0.75, y + 0.02, 0.78, 0.98, mat)
    for i in range(n):                                                   # the back leans away
        a, b = x0 + i * w + 0.05, x0 + (i + 1) * w - 0.05
        p.extrude([(y - 0.05, 0.98), (y + 0.35, 2.12), (y + 0.5, 2.12), (y + 0.12, 0.98)], "yz", a, b, mat)
    for x in (x0 + 0.35, (x0 + x1) / 2, x1 - 0.35):
        p.box(x - 0.05, x + 0.05, y - 0.62, y - 0.52, 0, 0.78, "frame")
        p.box(x - 0.05, x + 0.05, y - 0.12, y - 0.02, 0, 0.78, "frame")


def number(p, x, z, y, k, mat, w=0.09):
    """A drawn 3, for platform 3."""
    pts = [Vector(q) for q in ((0, 1), (0.62, 1), (0.28, 0.58), (0.5, 0.58), (0.66, 0.42), (0.66, 0.18), (0.5, 0.0), (0.18, 0.0), (0.0, 0.16))]
    way = [(b - a).normalized() for a, b in zip(pts, pts[1:])]
    side = [Vector((-u.y, u.x)) for u in way]
    left, right = [], []
    for i, q in enumerate(pts):                       # one outline round the whole stroke, so no joint shows
        a, b = side[max(i - 1, 0)], side[min(i, len(side) - 1)]
        m = (a + b).normalized()
        m *= min(1.0 / max(m.dot(b), 0.1), 2.0) * w * 0.5 / k
        left.append(q + m)
        right.append(q - m)
    p.mark([(x + k * q.x, z + k * q.y) for q in left + right[::-1]], y, mat)


def arrow(p, x, z, y, k, mat):
    p.mark([(x, z + 0.06 * k), (x + 0.6 * k, z + 0.06 * k), (x + 0.6 * k, z - 0.06 * k), (x, z - 0.06 * k)], y, mat)
    p.mark([(x + 0.52 * k, z + 0.26 * k), (x + 0.92 * k, z), (x + 0.52 * k, z - 0.26 * k)], y, mat)


def stroke(p, pts, w, y, mat):
    """A drawn line of even width, as one outline: for signs and signals."""
    pts = [Vector(q) for q in pts]
    way = [(b - a).normalized() for a, b in zip(pts, pts[1:])]
    side = [Vector((-u.y, u.x)) for u in way]
    left, right = [], []
    for i, q in enumerate(pts):
        a, b = side[max(i - 1, 0)], side[min(i, len(side) - 1)]
        m = (a + b).normalized()
        m *= min(1.0 / max(m.dot(b), 0.1), 2.0) * w * 0.5
        left.append(q + m)
        right.append(q - m)
    p.mark([tuple(q) for q in left + right[::-1]], y, mat)


def runner(p, x, z, k, y, mat, way=1):
    """The running figure of an emergency exit, k high. way: -1 runs to the left."""
    at = lambda *q: [(x + way * k * a, z + k * b) for a, b in q]
    p.mark(circle(x + way * 0.66 * k, z + 0.90 * k, 0.105 * k, 20), y, mat)
    p.mark(at((0.47, 0.76), (0.63, 0.74), (0.50, 0.40), (0.33, 0.43))[::way], y, mat)
    for q in (((0.58, 0.72), (0.79, 0.60), (0.93, 0.70)), ((0.50, 0.74), (0.27, 0.71), (0.17, 0.52)), ((0.44, 0.44), (0.66, 0.31), (0.63, 0.04)), ((0.40, 0.46), (0.28, 0.20), (0.0, 0.17))):
        stroke(p, at(*q), 0.10 * k, y, mat)


# ================================================================== the city: signs, windows, shops, washing
# Letters for signs, drawn with a few strokes in a square from 0 to 1
KANA = {
    "ゲ": (((.30, .96), (.22, .62), (.06, .46)), ((.22, .68), (.78, .68)), ((.56, .68), (.50, .30), (.26, .02)), ((.78, .98), (.84, .84)), ((.92, .98), (.98, .84))),
    "ム": (((.46, .96), (.14, .14), (.80, .22)), ((.62, .48), (.92, .02))),
    "サ": (((.04, .68), (.96, .68)), ((.30, .94), (.30, .40)), ((.70, .94), (.70, .42), (.62, .18), (.40, .00))),
    "カ": (((.08, .68), (.86, .68), (.80, .10), (.62, .16)), ((.46, .96), (.42, .50), (.10, .04))),
    "ナ": (((.04, .64), (.96, .64)), ((.52, .96), (.50, .40), (.20, .02))),
    "ラ": (((.18, .92), (.80, .92)), ((.06, .62), (.92, .62), (.76, .30), (.34, .02))),
    "ー": (((.50, .98), (.50, .02)),),                                        # on a standing sign it stands
    "メ": (((.80, .96), (.62, .50), (.12, .02)), ((.22, .72), (.86, .16))),
    "ン": (((.10, .88), (.40, .68)), ((.10, .06), (.60, .24), (.94, .78))),
    "ホ": (((.06, .70), (.94, .70)), ((.50, .98), (.50, .02)), ((.27, .50), (.08, .16)), ((.73, .50), (.92, .16))),
    "ボ": (((.04, .66), (.86, .66)), ((.45, .94), (.45, .02)), ((.24, .48), (.06, .16)), ((.66, .48), (.84, .16)), ((.76, .98), (.82, .84)), ((.92, .98), (.98, .84))),
    "テ": (((.20, .92), (.80, .92)), ((.06, .60), (.94, .60)), ((.54, .60), (.46, .24), (.20, .00))),
    "ル": (((.30, .90), (.28, .36), (.04, .04)), ((.60, .94), (.60, .08), (.96, .44))),
    "コ": (((.10, .88), (.86, .88), (.86, .04)), ((.08, .08), (.86, .08))),
    "ヒ": (((.16, .96), (.16, .08), (.92, .08)), ((.84, .76), (.18, .50))),
    "ス": (((.12, .90), (.82, .90), (.54, .42), (.06, .02)), ((.52, .46), (.94, .06))),
    "バ": (((.32, .80), (.24, .40), (.05, .04)), ((.56, .80), (.74, .40), (.94, .04)), ((.74, .98), (.80, .84)), ((.90, .98), (.96, .84))),
    "ト": (((.36, .98), (.36, .02)), ((.36, .62), (.86, .40))),
    "イ": (((.88, .96), (.52, .62), (.08, .40)), ((.56, .64), (.56, .02))),
    "ド": (((.30, .98), (.30, .02)), ((.30, .62), (.78, .40)), ((.64, .96), (.72, .80)), ((.82, .98), (.90, .82))),
    "リ": (((.24, .92), (.24, .40)), ((.76, .96), (.76, .42), (.66, .18), (.40, .00))),
    "パ": (((.30, .78), (.22, .40), (.03, .04)), ((.52, .78), (.70, .40), (.90, .04)), ((.86, .99), (.96, .91), (.86, .82), (.76, .91), (.86, .99))),
    "キ": (((.12, .72), (.88, .80)), ((.05, .40), (.95, .48)), ((.42, .98), (.60, .02))),
    "グ": (((.36, .92), (.24, .62), (.06, .44)), ((.32, .74), (.80, .74), (.70, .36), (.34, .02)), ((.80, .98), (.86, .85)), ((.94, .98), (1.0, .85))),
    "ゆ": (((.16, .90), (.10, .56), (.17, .20), (.25, .46), (.46, .74), (.72, .74), (.88, .52), (.76, .28), (.48, .27)), ((.54, .98), (.59, .52), (.52, .20), (.32, .00))),
}


def _bow(cx, cz, rx, rz, a0, a1, n=18):
    return tuple((cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cz + rz * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1))


# Big letters and numbers for walls and signs, as wide as they stand here and 1 high
LATIN = {
    "1": (((.08, .74), (.34, .96), (.34, 0)),),
    "2": (_bow(.36, .68, .29, .28, 165, -38) + ((.06, .06), (.70, .06)),),
    "3": (_bow(.33, .71, .27, .24, 150, -70) + _bow(.34, .27, .31, .23, 78, -150),),
    "R": (((.08, 0), (.08, 1.025)), ((.08, .95), (.38, .95)) + _bow(.38, .70, .28, .25, 80, -80) + ((.38, .45), (.08, .45)), ((.36, .45), (.68, 0))),
    "P": (((.08, 0), (.08, 1.025)), ((.08, .95), (.38, .95)) + _bow(.38, .68, .30, .27, 80, -80) + ((.38, .41), (.08, .41))),
    "A": (((0, 0), (.34, .95), (.68, 0)), ((.13, .32), (.55, .32))),
    "B": (((.08, -.025), (.08, 1.025)), ((.08, .95), (.34, .95)) + _bow(.36, .73, .24, .22, 80, -80) + ((.08, .51),), ((.08, .51), (.36, .51)) + _bow(.38, .28, .29, .23, 80, -80) + ((.08, .05),)),
    "C": (_bow(.38, .50, .31, .45, 48, 312),),
    "E": (((.62, .95), (.08, .95), (.08, .05), (.62, .05)), ((.08, .51), (.54, .51))),
    "F": (((.62, .95), (.08, .95), (.08, 0)), ((.08, .50), (.52, .50))),
    "I": (((.08, .95), (.08, 0)),),
    "O": (_bow(.38, .50, .31, .45, 90, 450, 32),),
    "T": (((0, .95), (.64, .95)), ((.32, .95), (.32, 0))),
    "U": (((.08, .95),) + _bow(.36, .30, .28, .25, 180, 360) + ((.64, .95),),),
    "X": (((.02, .95), (.62, 0)), ((.62, .95), (.02, 0))),
}


def smooth(pts, n=6, closed=False):
    """A soft curve through all points."""
    P, m, out = list(pts), len(pts), []
    for i in range(m if closed else m - 1):
        a = P[i - 1] if closed or i else P[0]
        b, c = P[i], P[(i + 1) % m]
        d = P[(i + 2) % m] if closed or i + 2 < m else P[-1]
        for j in range(n):
            t = j / n
            out.append(tuple(0.5 * (2 * b[k] + (c[k] - a[k]) * t + (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k]) * t * t + (3 * b[k] - a[k] - 3 * c[k] + d[k]) * t ** 3) for k in range(len(b))))
    return out + [tuple(P[0] if closed else P[-1])]


def letters(p, text, x, z, k, y, mat, w=0.15, gap=0.22):
    """Upright letters in a row, k high. x: the left end, or with a list [x] the middle. z: their foot. Gives back how wide they are."""
    wide = lambda c: max(u for s in LATIN[c] for u, _ in s) if c != " " else 0.3
    long = sum(wide(c) for c in text) * k + gap * k * (len(text) - 1)
    a = x[0] - long / 2 if isinstance(x, (list, tuple)) else x
    for c in text:
        for s in LATIN.get(c, ()):
            stroke(p, [(a + u * k, z + v * k) for u, v in s], w * k, y, mat)
        a += (wide(c) + gap) * k
    return long


def word(p, text, x, top, k, y, mat, w=0.105, gap=0.26):
    """Letters under each other, each k high, the first one with its upper edge at top. x is the middle."""
    for i, c in enumerate(text):
        for s in KANA[c]:
            stroke(p, [(x + (u - 0.5) * k, top - k * (1 - v) - i * k * (1 + gap)) for u, v in s], w * k, y, mat)


def neon(S, name, text, x, y, top, k=0.9, mat="neon_a", arm=None, deep=0.34):
    """A standing neon sign with its front at the depth y. arm: the x of the wall that holds it."""
    w, h = k * 1.5, len(text) * k * 1.26 + 0.34 * k
    with S.part(name, reads=1) as p:
        p.box(x - w / 2, x + w / 2, y, y + deep, top - h, top, "neon_box")
        q = rounded(x - w / 2 + 0.07, x + w / 2 - 0.07, top - h + 0.07, top - 0.07, 0.12, 3)
        n = len(q)
        c = (x, top - h / 2)
        inner = [(a + (c[0] - a) / abs(c[0] - a) * 0.045, b + (c[1] - b) / abs(c[1] - b) * 0.045) for a, b in q]
        for i in range(n):                                                 # a tube of light round the edge
            j = (i + 1) % n
            p.mark([q[i], q[j], inner[j], inner[i]], y, mat)
        word(p, text, x, top - 0.30 * k, k, y, mat)
    if arm is not None:
        side = x + math.copysign(w / 2, arm - x)                               # they end at the side of the sign, or their lines would show through its front
        with S.part(name + " arms") as p:
            for z in (top - 0.5, top - h + 0.5):
                p.box(min(arm, side), max(arm, side), y + deep * 0.3, y + deep * 0.3 + 0.12, z - 0.06, z + 0.06, "frame")


def evening(x, z, share=0.55):
    """The glass of a dark window: many of them light up at dusk, one after another."""
    k = math.sin(x * 12.9898 + z * 78.233) * 43758.5453 % 1.0
    return "eve_" + "abcdef"[int(k / share * 6)] if k < share else "pane"


def window(p, x, z, w, h, y, glass="pane", frame="frame", bars=(2, 1), sill="coping", blind=0.0):
    p.mark(rect(x, x + w, z, z + h), y, evening(x, z) if glass == "pane" else glass)
    if blind:
        p.mark(rect(x, x + w, z + h * (1 - blind), z + h), y, "blind", 0.012)
    t = 0.07
    for a, b, c, d in ((x - t, x, z - t, z + h + t), (x + w, x + w + t, z - t, z + h + t), (x, x + w, z + h, z + h + t), (x, x + w, z - t, z)):
        p.box(a, b, y - 0.10, y, c, d, frame, skip="k")
    for i in range(1, bars[0]):
        u = x + w * i / bars[0]
        p.box(u - 0.03, u + 0.03, y - 0.07, y, z, z + h, frame, skip="ktb")
    for i in range(1, bars[1]):
        u = z + h * i / bars[1]
        p.box(x, x + w, y - 0.07, y, u - 0.03, u + 0.03, frame, skip="klr")
    if sill:
        p.box(x - 0.14, x + w + 0.14, y - 0.24, y, z - t - 0.10, z - t, sill, skip="k")


def windows(p, S, xs, zs, w, h, y, lit=0.25, ac_at=0.25, **how):
    """A field of windows, some of them lit, some with an air conditioner."""
    for z in zs:
        for x in xs:
            k = S.rng.random()
            window(p, x, z, w, h, y, "pane_lit" if k < lit * 0.6 else "pane_dim" if k < lit else "pane", blind=S.rng.choice((0, 0, 0.3, 0.55)), **how)
            if S.rng.random() < ac_at:
                ac(p, x + w * 0.5 - 0.5, y, z - 1.12)


def ac(p, x, y, z, w=1.05, h=0.72, d=0.46):
    """An air conditioner with its back at the depth y."""
    p.box(x, x + w, y - d, y, z, z + h, "unit")
    c = (x + w * 0.37, z + h * 0.5)
    p.mark(circle(*c, h * 0.37, 20), y - d, "unit_dark")
    for r in (0.24, 0.11):
        q = circle(*c, h * r, 14)
        p.wire([(a, y - d - 0.012, b) for a, b in q + q[:1]], 0.4)
    for i in range(4):
        p.wire([(x + w * 0.72, y - d - 0.006, z + h * (0.26 + 0.15 * i)), (x + w * 0.92, y - d - 0.006, z + h * (0.26 + 0.15 * i))], 0.45)
    for u in (x + 0.12, x + w - 0.18):
        p.box(u, u + 0.06, y - d + 0.04, y, z - 0.07, z, "frame", skip="t")


def canopy(S, name, x0, x1, z, a="banner", b="cloth", front=-0.74, back=1.4, drop=0.44, wall=None):
    """The roof over a shop: firm enough to stand on, with a striped cloth along its edge."""
    with S.part(name, floor=2) as p:
        p.box(x0, x1, front, back, z - RIM, z, "deck_lip", top="fascia", bottom="ceil")
        n = max(4, round((x1 - x0) / 0.52))
        s = (x1 - x0) / n
        for i in range(n):
            u = x0 + i * s
            p.extrude([(u, z - RIM), (u, z - RIM - drop * 0.78), (u + s * 0.25, z - RIM - drop), (u + s * 0.75, z - RIM - drop), (u + s, z - RIM - drop * 0.78), (u + s, z - RIM)],
                      "xz", front - 0.03, front, a if i % 2 else b)
        for u in (x0 + 1.4, x1 - 1.4) if x1 - x0 > 4 else ((x0 + x1) / 2,):
            p.wire([(u, front + 0.02, z + 0.004), (u, back, z + 0.004)], 0.4)
    if wall is not None:
        with S.part(name + " stays") as p:
            for u in (x0 + 0.12, x1 - 0.12):
                p.box(u - 0.05, u + 0.05, back - 0.3, wall, z - 0.20, z - 0.10, "frame")
                p.tube([(u, back - 0.25, z - 0.15), (u, wall, z - 1.3)], 0.04, "frame", 6)


def boards(S, name, x0, x1, z, foot=None, posts=(), front=-0.9, back=1.6, wall=None, lines=True):
    """Wooden boards on beams. You can jump up through them."""
    with S.part(name, floor=2) as p:
        p.box(x0, x1, front, back, z - RIM, z, "wood_lip", top="wood", bottom="wood_dark")
        for y in (front + 0.08, back - 0.3):
            p.box(x0 + 0.08, x1 - 0.08, y, y + 0.2, z - 0.42, z - RIM, "wood", bottom="wood_dark")
        n = max(1, round((x1 - x0) / 2.1))
        for i in range(n + 1):                                             # the ends of the joists
            x = x0 + 0.24 + (x1 - x0 - 0.48) * i / n
            p.box(x - 0.13, x + 0.13, front - 0.10, back - 0.05, z - 0.34, z - RIM, "wood", bottom="wood_dark")
        if lines:
            m = max(2, round((x1 - x0) / 0.85))
            for i in range(1, m):
                x = x0 + (x1 - x0) * i / m + S.rng.uniform(-0.06, 0.06)
                p.wire([(x, front, z + 0.004), (x, back, z + 0.004)], 0.35)
                p.wire([(x, front - 0.004, z), (x, front - 0.004, z - RIM)], 0.4)
        for x, h in ((x0 + 0.7, 0.16), (x1 - 0.9, 0.2)):
            p.drip(x, z - RIM - 0.01, front + 0.08, h, "wood_drip", 0.03)
    if posts:
        with S.part(name + " posts") as p:
            y = back - 0.36
            for x in posts:
                p.box(x - 0.14, x + 0.14, y, y + 0.28, foot, z - 0.42, "wood")
                for s in (-1, 1):
                    q = x + s * 0.9
                    if x0 + 0.1 < q < x1 - 0.1:
                        p.extrude([(x + s * 0.12, z - 1.5), (x + s * 0.12, z - 1.2), (q - s * 0.1, z - 0.42), (q + s * 0.14, z - 0.42)], "xz", y + 0.05, y + 0.22, "wood")
    if wall is not None:
        with S.part(name + " brackets") as p:
            for x in (x0 + 0.35, x1 - 0.35):
                p.extrude([(back - 0.2, z - 0.42), (wall, z - 0.42), (wall, z - 1.5), (wall - 0.18, z - 1.5), (wall - 0.3, z - 1.1), (back - 0.2, z - 0.62)], "yz", x - 0.09, x + 0.09, "wood")


def fence(p, x0, x1, y, z, h=1.05, step=2.3, mat="wood"):
    """A wooden railing with square panels, as on a veranda."""
    n = max(1, round((x1 - x0) / step))
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n
        p.box(x - 0.10, x + 0.10, y - 0.10, y + 0.10, z, z + h + 0.12, mat)
        p.box(x - 0.14, x + 0.14, y - 0.14, y + 0.14, z + h + 0.12, z + h + 0.20, mat)
    p.box(x0, x1, y - 0.05, y + 0.05, z + h - 0.12, z + h, mat, skip="lr"); p.box(x0, x1, y - 0.04, y + 0.04, z + 0.16, z + 0.25, mat, skip="lr")
    for i in range(n):
        a, b = x0 + (x1 - x0) * i / n + 0.1, x0 + (x1 - x0) * (i + 1) / n - 0.1
        w = b - a
        p.box(a, b, y - 0.03, y + 0.03, z + h * 0.58, z + h * 0.65, mat, skip="lr")
        for u in (0.28, 0.72):
            p.box(a + w * u - 0.035, a + w * u + 0.035, y - 0.03, y + 0.03, z + 0.25, z + h * 0.58, mat, skip="tb")


def sag(p, a, b, drop, w=0.8, n=12):
    """A cable that hangs from a to b."""
    a, b = Vector(a), Vector(b)
    p.wire([tuple(a.lerp(b, i / n) - Vector((0, 0, drop * 4 * (i / n) * (1 - i / n)))) for i in range(n + 1)], w)


def laundry(p, x0, x1, y, z, rng, drop=0.35, start=0.5):
    """A line with washing on it."""
    at = lambda x: z - drop * 4 * ((x - x0) / (x1 - x0)) * (1 - (x - x0) / (x1 - x0))
    sag(p, (x0, y, z), (x1, y, z), drop, 0.7)
    x = x0 + start
    while x < x1 - 1.1:
        kind, mat = rng.choice("sstwp"), rng.choice(("cloth", "cloth", "cloth_b", "cloth_c", "banner"))
        q = at(x + 0.4)
        k = rng.uniform(0.9, 1.1)
        if kind == "s":                                                   # a shirt
            w = 0.86 * k
            pts = [(0.22, 0), (0.38, -0.06), (0.62, -0.06), (0.78, 0), (1.12, -0.30), (0.98, -0.52), (0.80, -0.38), (0.82, -1.0), (0.20, -1.04), (0.20, -0.38), (0.02, -0.52), (-0.12, -0.30)]
        elif kind == "t":                                                 # a towel
            w = 0.62 * k
            pts = [(0, 0), (1, 0), (1.02, -1.5), (0.66, -1.54), (0.3, -1.49), (0.0, -1.52)]
        elif kind == "w":                                                 # a sheet
            w = 1.35 * k
            pts = [(0, 0), (1, 0), (1.01, -0.98), (0.75, -1.03), (0.5, -0.97), (0.25, -1.03), (0.0, -0.99)]
        else:                                                             # trousers
            w = 0.62 * k
            pts = [(0.05, 0), (0.95, 0), (1.04, -1.9), (0.62, -1.92), (0.52, -0.6), (0.38, -1.92), (-0.04, -1.9)]
        p.extrude([(x + a * w, q + b * w) for a, b in pts], "xz", y - 0.02, y + 0.02, mat)
        for a in (0.2, 0.8):
            p.wire([(x + a * w, y - 0.03, q + 0.06), (x + a * w, y - 0.03, q - 0.08)], 1.0)
        x += w + rng.uniform(0.25, 0.7)


def lantern(p, x, y, top, r=0.34, mat="lantern", cord=0.3, n=16):
    """A paper lantern. top: where it hangs. n: how many sides it has; far away 10 are enough."""
    z = top - cord
    p.wire([(x, y, top), (x, y, z)], 0.7)
    p.lathe(x, y, [(r * 0.45, z - 0.09), (r * 0.45, z)], "frame", min(n, 12))
    h = r * 2.3
    prof = [(r * (0.52 + 0.48 * math.sin(math.pi * i / 6)), z - 0.09 - h + h * i / 6) for i in range(7)]
    p.lathe(x, y, prof, mat, n)
    for i in (1, 2, 3, 4, 5):
        q = prof[i]
        p.wire([(x + q[0] * 1.01 * math.cos(math.radians(a)), y - q[0] * 1.01 * math.sin(math.radians(a)), q[1]) for a in range(10, 171, 20)], 0.4)
    p.lathe(x, y, [(r * 0.42, z - 0.18 - h), (r * 0.42, z - 0.09 - h)], "frame", min(n, 12))


def drinks(p, x0, y0, y1, z, mat="cloth_b", side="vend_b", w=1.25, h=2.5):
    """A machine that sells drinks. Its window shines at night."""
    x1 = x0 + w
    p.box(x0, x1, y0, y1, z + 0.08, z + h, side, front=mat); p.box(x0 + 0.05, x1 - 0.05, y0 + 0.05, y1, z, z + 0.08, "frame")
    p.mark(rect(x0 + 0.1, x1 - 0.1, z + 1.15, z + h - 0.12), y0, "vend_glow")
    for r in range(3):
        for i in range(6):
            q, u = x0 + 0.2 + 0.155 * i, z + 1.94 - 0.36 * r
            p.mark(rounded(q, q + 0.10, u, u + 0.27, 0.03, 2, "cd"), y0, ("stripe", "vend_a", "vend_b", "sign_ink")[(i * 3 + r) % 4], 0.009)
    p.mark(rect(x0 + 0.1, x0 + 0.72, z + 0.3, z + 0.62), y0, "unit_dark")


def crate(p, x, y, z, w=0.9, h=0.7, d=0.8, mat="wood"):
    p.box(x, x + w, y, y + d, z, z + h, mat)
    for k in (0.34, 0.67):
        p.wire([(x, y - 0.006, z + h * k), (x + w, y - 0.006, z + h * k)], 0.5)
    for u in (x + 0.08, x + w - 0.08):
        p.wire([(u, y - 0.006, z), (u, y - 0.006, z + h)], 0.5)


def plant(p, x, y, z, rng, h=0.9, pot="pot", leaf="bush"):
    """A plant in a pot."""
    p.lathe(x, y, [(0.17, z), (0.25, z + 0.36), (0.28, z + 0.36), (0.28, z + 0.44)], pot, 14)
    for i in range(7):
        a = math.radians(rng.uniform(28, 152))
        r = h * rng.uniform(0.7, 1.05)
        c, s = math.cos(a), math.sin(a)
        b = (x + 0.05 * c, z + 0.44)
        t = (x + r * c * 0.8, z + 0.44 + r * s)
        m = ((b[0] + t[0]) / 2, (b[1] + t[1]) / 2)
        p.mark([b, (m[0] + 0.10 * s, m[1] - 0.10 * c), t, (m[0] - 0.10 * s, m[1] + 0.10 * c)], y - 0.05 * i + 0.12, leaf)


def tank(p, x, y, z, r=1.5, h=2.4, leg=1.4, mat="wood", hoops=4):
    """A water tank on legs, with a pointed lid."""
    for a in (45, 135, 225, 315):
        u, v = x + r * 0.72 * math.cos(math.radians(a)), y + r * 0.72 * math.sin(math.radians(a))
        p.box(u - 0.09, u + 0.09, v - 0.09, v + 0.09, z, z + leg, "deck")
    p.box(x - r * 0.95, x + r * 0.95, y - r * 0.95, y + r * 0.95, z + leg, z + leg + 0.14, "deck")
    p.tube([(x - r * 0.7, y - r * 0.72, z + 0.1), (x + r * 0.7, y - r * 0.72, z + leg)], 0.03, "deck", 5)
    b = z + leg + 0.14
    p.lathe(x, y, [(r, b), (r, b + h)], mat, 28)
    for i in range(hoops):
        q = b + h * (i + 0.5) / hoops
        p.lathe(x, y, [(r + 0.03, q - 0.04), (r + 0.03, q + 0.04)], "frame", 28, caps=False)
    for i in range(-4, 5):                                                # staves
        a = math.radians(-90 + 19 * i)
        p.wire([(x + (r + 0.008) * math.cos(a), y + (r + 0.008) * math.sin(a), k) for k in (b, b + h)], 0.35)
    p.lathe(x, y, [(r * 1.08, b + h), (r * 1.08, b + h + 0.08), (0.05, b + h + r * 0.55)], "tile_edge", 28)


def shutter(p, x0, x1, z0, z1, y, mat="shutter"):
    """A roller shutter that is down."""
    p.mark(rect(x0, x1, z0, z1), y, mat)
    n = round((z1 - z0) / 0.26)
    for i in range(1, n):
        p.wire([(x0, y - 0.01, z0 + (z1 - z0) * i / n), (x1, y - 0.01, z0 + (z1 - z0) * i / n)], 0.38)
    p.box(x0 - 0.12, x1 + 0.12, y - 0.3, y, z1, z1 + 0.38, "frame")
    for x in (x0 - 0.1, x1):
        p.box(x, x + 0.1, y - 0.12, y, z0, z1, "frame")
    p.box((x0 + x1) / 2 - 0.2, (x0 + x1) / 2 + 0.2, y - 0.07, y, z0 + 0.1, z0 + 0.2, "frame")


def door(p, x, z, y, w=1.15, h=2.5, mat="deck", lamp=True):
    p.box(x - 0.1, x + w + 0.1, y - 0.12, y, z, z + h + 0.1, "frame", skip="kb")
    p.mark(rect(x, x + w, z + 0.02, z + h), y - 0.12, mat)
    p.box(x + w * 0.24, x + w * 0.76, y - 0.14, y - 0.12, z + h * 0.62, z + h * 0.86, "frame", front="pane_dim", skip="k")
    p.box(x + w - 0.2, x + w - 0.12, y - 0.2, y - 0.12, z + h * 0.42, z + h * 0.5, "coping", skip="k")
    if lamp:
        p.box(x + w / 2 - 0.22, x + w / 2 + 0.22, y - 0.36, y, z + h + 0.34, z + h + 0.52, "frame", bottom="lamp", front="lamp")


def poster(p, x, z, w, h, y, rng):
    """Paper on a wall: a picture made of a circle, a mountain or a bar, and a few lines of writing."""
    a, b = rng.choice((("sign", "stripe"), ("cloth_c", "banner"), ("cloth", "cloth_b"), ("banner", "cloth")))
    p.mark(rect(x, x + w, z, z + h), y, a)
    k = rng.randint(0, 2)
    if k == 0:
        p.mark(circle(x + w / 2, z + h * 0.62, w * 0.3, 24), y, b, 0.012)
    elif k == 1:
        p.mark([(x + w * 0.08, z + h * 0.42), (x + w * 0.92, z + h * 0.42), (x + w * 0.62, z + h * 0.84), (x + w * 0.46, z + h * 0.66), (x + w * 0.34, z + h * 0.78)], y, b, 0.012)
    else:
        p.mark(rect(x + w * 0.12, x + w * 0.88, z + h * 0.5, z + h * 0.86), y, b, 0.012)
    for i in range(3):
        p.wire([(x + w * 0.14, y - 0.012, z + h * (0.30 - 0.09 * i)), (x + w * rng.uniform(0.5, 0.88), y - 0.012, z + h * (0.30 - 0.09 * i))], 0.5)


# ================================================================== houses along a street
FRONT = 4.6                                                               # how deep their fronts stand


def house(S, name, x0, x1, foot, top, mat, holes=(), back=9.0, band=None):
    """A front with openings, and the walls behind it."""
    with S.part(name) as p:
        p.extrude([rect(x0, x1, foot, top)] + [rect(*h) for h in holes], "xz", FRONT, FRONT + 0.35, mat, side=mat)
        p.box(x0, x0 + 0.3, FRONT + 0.35, back, foot, top, mat); p.box(x1 - 0.3, x1, FRONT + 0.35, back, foot, top, mat)
        p.box(x0, x1, back, back + 0.3, foot, top, mat)
        if band:
            p.box(x0 - 0.05, x1 + 0.05, FRONT - 0.14, FRONT, band, band + 0.2, "stone", skip="k")
        for _ in range(max(2, round((x1 - x0) / 3))):
            p.drip(S.rng.uniform(x0 + 0.4, x1 - 0.4), top - 0.1, FRONT, S.rng.uniform(0.6, 1.7), mat.replace("lab_wall", "lab") + "_drip")


def inside(S, name, x0, x1, z0, z1, back=7.6, mats=("warm", "warm_dark", "warm_floor", "warm_deep")):
    """A room that is always lit."""
    with S.part(name, sun=0, line=0.8) as p:
        p.box(x0 - 0.3, x1 + 0.3, back, back + 0.2, z0, z1 + 0.3, mats[0]); p.box(x0 - 0.3, x0, FRONT + 0.35, back, z0, z1 + 0.3, mats[1]); p.box(x1, x1 + 0.3, FRONT + 0.35, back, z0, z1 + 0.3, mats[1])
        p.box(x0 - 0.3, x1 + 0.3, FRONT, back, z0 - 0.02, z0 + 0.012, mats[2]); p.box(x0 - 0.3, x1 + 0.3, FRONT + 0.35, back, z1, z1 + 0.2, mats[3])


def tiles(S, name, x0, x1, z, y0=3.7, y1=9.4, rise=2.1, mat="tile"):
    """A red roof with its eaves towards the street. z: the eaves."""
    ym = (y0 + y1) / 2
    with S.part(name) as p:
        p.extrude([(y0, z - 0.14), (y0, z + 0.12), (ym, z + rise), (y1, z + 0.12), (y1, z - 0.14), (ym, z + rise - 0.5)], "yz", x0 - 0.45, x1 + 0.45, mat, side=mat,
                  sides=["tile_edge", mat, mat, "tile_edge", "wood_dark", "wood_dark"])
        k = (rise - 0.12) / (ym - y0)
        n = round((x1 - x0 + 0.9) / 0.62)
        for i in range(1, n):                                              # rows of round tiles
            x = x0 - 0.45 + (x1 - x0 + 0.9) * i / n
            p.wire([(x, y0 - 0.01, z - 0.10), (x, y0 - 0.01, z + 0.13), (x, ym, z + rise + 0.01)], 0.4)
        for t in (0.34, 0.67):
            y = y0 + (ym - y0) * t
            p.wire([(x0 - 0.45, y, z + 0.13 + k * (y - y0)), (x1 + 0.45, y, z + 0.13 + k * (y - y0))], 0.35)
        p.box(x0 - 0.55, x1 + 0.55, ym - 0.16, ym + 0.16, z + rise - 0.06, z + rise + 0.22, "tile_edge")
        for _ in range(3):
            i = S.rng.randint(1, n - 2)
            a, b = (x0 - 0.45 + (x1 - x0 + 0.9) * j / n for j in (i, i + 1))
            u, v = y0 + (ym - y0) * 0.36, y0 + (ym - y0) * 0.65
            p.poly([(a, u, z + 0.135 + k * (u - y0)), (b, u, z + 0.135 + k * (u - y0)), (b, v, z + 0.135 + k * (v - y0)), (a, v, z + 0.135 + k * (v - y0))], "tile_flake")
    with S.part(name + " rafters") as p:
        n = round((x1 - x0) / 0.9)
        for i in range(n + 1):
            x = x0 + (x1 - x0) * i / n
            p.box(x - 0.07, x + 0.07, y0 + 0.1, FRONT, z - 0.30, z - 0.13, "wood", skip="kt")


# ================================================================== roofs, arches, leaves, mist
def heap(r, humps, x0, x1, base, step=0.8, shift=(0, 0), grow=1.0):
    """The outline of a heaped cloud: the upper edge of many circles, flat below. humps: (x, height, radius)."""
    circles = []
    for x, z, k in humps:
        circles.append((x + shift[0] * k, z - k + shift[1] * k, k * grow))
        for i in range(9):                                                # small humps sit on the big ones
            a = math.radians(12 + 156 * (i + r.uniform(-0.3, 0.3)) / 8)
            q = k * r.uniform(0.20, 0.42)
            circles.append((x + (k - q * 0.55) * math.cos(a) + shift[0] * k, z - k + (k - q * 0.55) * math.sin(a) + shift[1] * k, q * grow))
    n = round((x1 - x0) / step)
    top = []
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n
        top.append((x, max([base + 0.01] + [z + math.sqrt(k * k - (x - c) ** 2) for c, z, k in circles if abs(x - c) < k])))
    return top


def lens(x, z, w, h, r):
    """A thin flat cloud."""
    n, a, b = 40, r.uniform(0, 6), r.uniform(0, 6)
    t = [-1 + 2 * i / n for i in range(n + 1)]
    up = [(x + w * u, z + h * max(0.0, 1 - u * u) ** 0.7 * (0.75 + 0.25 * math.sin(5 * u + a) + 0.12 * math.sin(13 * u + b))) for u in t]
    low = [(x + w * u, z - 0.22 * h * max(0.0, 1 - u * u) ** 0.5) for u in t]
    return low + up[-2:0:-1]


def arcade(p, x0, x1, z0, z1, y0, y1, mat, n, pier=1.0, top=0.7, side=None, rim=None):
    """A wall with n round arches that stand on the floor. top: how much wall there is above them."""
    w = (x1 - x0 - pier) / n - pier
    r, k = w / 2, 14
    up = min(r, (z1 - top - z0) * 0.8)                                    # low rooms get flatter arches
    spring = z1 - top - up
    loop, arches = [(x0, z0)], []
    for i in range(n):
        a = x0 + pier + i * (w + pier)
        curve = [(a + r - r * math.cos(math.pi * j / k), spring + up * math.sin(math.pi * j / k)) for j in range(k + 1)]
        loop += [(a, z0)] + curve + [(a + w, z0)]
        arches.append((a + r, spring, r, up))
    p.extrude(loop + [(x1, z0), (x1, z1), (x0, z1)], "xz", y0, y1, mat, side=side or mat)
    if rim:                                                               # a band of cut stones round every arch
        for c, s, r, up in arches:
            out = [(c - (r + rim) * math.cos(math.pi * j / k), s + (up + rim) * math.sin(math.pi * j / k)) for j in range(k + 1)]
            p.wire([(a, y0 - 0.006, b) for a, b in out], 0.55)
            for j in range(1, k, 2):
                t = math.pi * j / k
                p.wire([(c - r * math.cos(t), y0 - 0.006, s + up * math.sin(t)), (c - (r + rim) * math.cos(t), y0 - 0.006, s + (up + rim) * math.sin(t))], 0.45)
    return arches


def eave(S, name, x0, z0, x1, z1, y0, y1, h=0.85, mat="tile", beams=3, step=1.3, under="wood_dark"):
    """A big roof you look up at. It runs from (x0, z0) to (x1, z1) and hangs over the way: red tiles, dark boards, beams."""
    k = (z1 - z0) / (x1 - x0)
    at = lambda x: z0 + (x - x0) * k
    with S.part(name) as p:
        p.extrude([(x0, z0), (x1, z1), (x1 + 0.12, z1 + h), (x0, z0 + h + 0.1)], "xz", y0, y1, mat, side=under, sides=[under, "tile_edge", mat, mat])
        n = round((x1 - x0) / step)
        for i in range(n + 1):                                            # three rows of tiles along the edge
            x = x0 + (x1 - x0) * i / n
            for j in range(3):
                u = min(x + (step * 0.5 if j % 2 else 0), x1)
                p.wire([(u, y0 - 0.006, at(u) + h * j / 3), (u + 0.02, y0 - 0.006, at(u) + h * (j + 1) / 3)], 0.5)
        for j in (1, 2):
            p.wire([(x0, y0 - 0.006, z0 + h * j / 3), (x1, y0 - 0.006, z1 + h * j / 3)], 0.6)
        for _ in range(3):
            u = S.rng.uniform(x0 + 1, x1 - 1)
            p.mark([(u, at(u) + h * 0.36), (u + step * 0.8, at(u + step * 0.8) + h * 0.36), (u + step * 0.8, at(u + step * 0.8) + h * 0.63), (u, at(u) + h * 0.63)], y0, "tile_flake")
    with S.part(name + " beams") as p:
        for i in range(beams):
            y = y0 + 0.5 + (y1 - y0 - 1.0) * i / max(1, beams - 1)
            p.extrude([(x0 + 0.05, z0 - 0.34), (x1 - 0.5, at(x1 - 0.5) - 0.34), (x1 - 0.3, at(x1 - 0.3)), (x0 + 0.05, z0)], "xz", y, y + 0.3, "wood", side="wood", sides=["wood_dark", "wood", "wood", "wood"])
        n = max(2, round((x1 - x0) / 2.2))
        for i in range(1, n):
            x = x0 + (x1 - x0) * i / n
            p.box(x - 0.11, x + 0.11, y0 + 0.2, y1 - 0.2, at(x) - 0.2 - abs(k) * 0.11, at(x) - 0.02 - abs(k) * 0.11, "wood", bottom="wood_dark")


def flag(p, x, top, w, h, y, mat="banner", mark="banner_mark", torn=True):
    """A long cloth on a rod, with two curved stripes."""
    p.tube([(x - 0.18, y, top + 0.04), (x + w + 0.18, y, top + 0.04)], 0.06, "wood_dark", 8)
    low = [(1.02, -1.0), (0.86, -0.97), (0.7, -1.03), (0.48, -0.94), (0.3, -0.98), (0.02, -0.9)] if torn else [(1, -0.92), (0.5, -1.0), (0, -0.92)]
    q = [(x + a * w, top + b * h) for a, b in [(0, 0), (1, 0)] + low]
    p.extrude(q, "xz", y - 0.02, y + 0.02, mat)
    if mark:
        for k in (0.0, 0.16):
            a = [(x + w * (0.06 + 0.0 * i), top - h * (0.62 + k)) if i == 0 else (x + w * (0.06 + 0.88 * (i / 8) ** 0.7), top - h * (0.62 + k - 0.42 * (i / 8) ** 1.7)) for i in range(9)]
            b = [(u, v - h * 0.055) for u, v in a]
            p.mark(a + b[::-1], y - 0.02, mark)
    for a in (0.12, 0.37, 0.63, 0.88):
        p.box(x + a * w - 0.045, x + a * w + 0.045, y - 0.075, y + 0.075, top - 0.05, top + 0.12, mat)


def leaves(p, spots, rng, mat="leaf", n=34):
    """Clouds of leaves: (x, y, z, width, height). Spiky all round, flatter below."""
    for x, y, z, w, h in spots:
        pts = []
        for i in range(n):
            a = math.tau * i / n
            k = (1.0 if i % 2 else 0.80) * rng.uniform(0.88, 1.08) * (0.72 if math.sin(a) < -0.2 else 1.0)
            pts.append((x + w * 0.62 * k * math.cos(a), z + h * 0.72 * k * math.sin(a)))
        p.extrude(pts, "xz", y, y + 0.22, mat)
        for _ in range(5):
            u, v = x + rng.uniform(-0.38, 0.38) * w, z + rng.uniform(-0.30, 0.30) * h
            p.wire([(u, y - 0.01, v), (u + 0.12, y - 0.01, v + 0.1), (u + 0.24, y - 0.01, v + 0.02)], 0.55)


def mist(S, rng, x0, x1, layers):
    """Clouds that lie below: (depth, height, size, colour). They stand still and hide the ground of the city."""
    with S.part("mist", line=0, cast=0, sun=0) as p:
        for deep, top, size, mat in layers:
            humps, x = [], x0
            while x < x1:
                humps.append((x, top + rng.uniform(-0.5, 0.4) * size, size * rng.uniform(0.8, 1.3)))
                x += size * rng.uniform(1.0, 1.7)
            p.mark([(x0, top - size * 12), (x1, top - size * 12)] + heap(rng, humps, x0, x1, top - size * 1.6, size * 0.055)[::-1], deep, mat)


def far_house(p, rng, x, y, z, w, h, d=6.0, low=20.0, wall="plaster", roof="tile"):
    """A house with a red roof, seen from the side of its eaves. z is the height of the eaves."""
    p.box(x, x + w, y, y + d, z - low, z, wall)
    r = d * 0.42
    p.extrude([(y - 0.5, z - 0.1), (y - 0.5, z + 0.12), (y + d / 2, z + r), (y + d + 0.5, z + 0.12), (y + d + 0.5, z - 0.1)], "yz", x - 0.4, x + w + 0.4, roof, side=roof, sides=["tile_edge", roof, roof, "tile_edge", "wood_dark"])
    n = round(w / 1.3)
    for i in range(1, n):                                                 # seams of the tiles, up the slope
        u = x + w * i / n
        p.wire([(u, y - 0.51, z + 0.13), (u, y + d / 2, z + r + 0.02)], 0.4)
    for k in (0.33, 0.66):
        a = y - 0.5 + (d / 2 + 0.5) * k
        p.wire([(x - 0.4, a - 0.01, z + 0.13 + (r - 0.12) * k), (x + w + 0.4, a - 0.01, z + 0.13 + (r - 0.12) * k)], 0.35)
    u = x + 0.8
    while u < x + w - 1.2:
        for v in (z - 2.3, z - 5.2):
            g = "pane_dim" if rng.random() < 0.3 else evening(u, v)
            p.mark(rect(u, u + 0.95, v, v + 1.4), y, g)
            p.box(u - 0.12, u + 1.07, y - 0.12, y, v - 0.16, v, "wood", skip="k")
        u += rng.uniform(1.9, 2.8)
    if rng.random() < 0.6:
        u = x + w * rng.uniform(0.2, 0.8)
        p.box(u, u + 0.7, y + d * 0.3, y + d * 0.3 + 0.7, z + r * 0.4, z + r + 0.9, "brick"); p.box(u - 0.08, u + 0.78, y + d * 0.3 - 0.08, y + d * 0.3 + 0.78, z + r + 0.9, z + r + 1.05, "stone")


# ================================================================== mountains, trees, old roofs
def crowns(rng, path, r):
    """The clumpy edge of a wood along a line from left to right: one small arc for every crown."""
    out = []
    a, i, t = path[0], 0, 0.0
    while i < len(path) - 1:
        s, q = r * rng.uniform(0.75, 1.7), a
        while i < len(path) - 1 and s > 0:                                 # walks s further along the line
            b = path[i + 1]
            d = math.hypot(b[0] - q[0], b[1] - q[1])
            if d > s:
                q = (q[0] + (b[0] - q[0]) * s / d, q[1] + (b[1] - q[1]) * s / d)
                s = 0
            else:
                q, s, i = b, s - d, i + 1
        dx, dz = q[0] - a[0], q[1] - a[1]
        h = rng.uniform(0.34, 0.60)
        for k in range(5):
            u = k / 5
            v = h * math.sin(math.pi * (0.06 + 0.88 * u)) ** 0.7
            out.append((a[0] + dx * u - dz * v, a[1] + dz * u + dx * v))
        a = q
    return out + [path[-1]]


def slope(p, rng, path, deep, mat, r, foot=-90.0):
    """A wooded hillside. path: its upper edge from left to right."""
    p.mark([(path[0][0], foot)] + crowns(rng, path, r) + [(path[-1][0], foot)], deep, mat)


def range_(rng, x0, x1, step, low, high, sharp=0.55):
    """The jagged edge of far mountains: big peaks with smaller ones on their sides."""
    pts, x, up = [], x0, True
    while x < x1:
        z = rng.uniform(low + (high - low) * sharp, high) if up else rng.uniform(low, low + (high - low) * (1 - sharp))
        if pts:
            a = pts[-1]
            for t in (0.3, 0.62):
                pts.append((a[0] + (x - a[0]) * (t + rng.uniform(-0.07, 0.07)), a[1] + (z - a[1]) * (t + rng.uniform(-0.14, 0.14))))
        pts.append((x, z))
        x += step * rng.uniform(0.6, 1.4)
        up = not up
    return pts


def pine(p, rng, x, z, y, s, mat="hill_tree", lean=0.0):
    """An old pine on a ledge, seen from far away: a bent trunk and a few flat clouds of needles."""
    top = (x + lean * s, z + 0.80 * s)
    mid = (x + (lean * 0.2 - 0.10) * s, z + 0.42 * s)
    p.mark([(x - 0.06 * s, z - 0.4 * s), mid, (top[0] - 0.02 * s, top[1]), (top[0] + 0.03 * s, top[1]), (mid[0] + 0.07 * s, mid[1]), (x + 0.07 * s, z - 0.4 * s)], y, mat)
    for i, (dx, dz, w) in enumerate(((0.0, 0.78, 0.86), (-0.42, 0.50, 0.66), (0.40, 0.44, 0.74), (0.06, 0.62, 0.5))):
        cx, cz, w, h = x + (dx + lean * dz) * s, z + dz * s, w * s * rng.uniform(0.9, 1.1), 0.26 * w * s
        edge = [(cx - w / 2 * math.cos(math.pi * k / 8), cz + h * math.sin(math.pi * k / 8) ** 0.8) for k in range(9)]
        under = crowns(rng, [(cx - w / 2, cz), (cx - w * 0.2, cz - h * 0.16), (cx + w * 0.25, cz - h * 0.10), (cx + w / 2, cz)], 0.10 * s)
        p.mark(crowns(rng, edge, 0.10 * s) + [(a, 2 * cz - b - h * 0.05) for a, b in under[::-1]], y - 0.45 * (i + 1), mat)


def cliff(p, rng, path, deep, mat="rock", dark="rock_b", foot=-90.0, tilt=-0.35):
    """A face of bare rock: long splinters of shade run down from its edge, and cracks between them."""
    p.mark([(path[0][0], foot)] + path + [(path[-1][0], foot)], deep, mat)
    for i in range(1, len(path)):
        a, b = path[i - 1], path[i]
        n = max(1, round(math.hypot(b[0] - a[0], b[1] - a[1]) / 3.2))
        for k in range(n):
            t = (k + rng.uniform(0.1, 0.8)) / n
            x, z = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
            u = min(1.0, t + rng.uniform(0.7, 1.9) / max(1.0, math.hypot(b[0] - a[0], b[1] - a[1])))
            x2, z2 = a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u
            l = rng.uniform(4.0, 13.0)
            e = tilt * rng.uniform(0.6, 1.3)
            j = rng.uniform(0.25, 0.45)
            p.mark([(x, z - 0.03), (x2, z2 - 0.03), (x2 + e * l * 0.35, z2 - l * 0.34), (x2 + e * l * 0.35 - 0.5, z2 - l * 0.36), (x + e * l, z - l), (x + e * l * j - 0.25, z - l * j)], deep - 0.5, dark)
            if rng.random() < 0.6:
                q = [(x + e * l * 0.8 + 1.2, z - l * 0.5)]
                for _ in range(4):
                    q.append((q[-1][0] + e * rng.uniform(0.6, 2.2), q[-1][1] - rng.uniform(0.8, 2.4)))
                p.wire([(c, deep - 0.55, d) for c, d in q], 0.8)


MAPLE = ((-90, 1.0), (-62, 0.42), (-32, 0.86), (-6, 0.40), (24, 0.62), (58, 0.30), (90, 0.20), (122, 0.30), (156, 0.62), (186, 0.40), (212, 0.86), (242, 0.42))     # five points
GINKGO = ((-88, 0.52), (-76, 0.94), (-48, 1.02), (-18, 0.90), (62, 0.14), (84, 0.66), (96, 0.66), (118, 0.14), (198, 0.90), (228, 1.02), (256, 0.94), (268, 0.52))    # a fan with a notch


def maple(p, spots, rng, layers=4, mats=("leaf_b", "leaf_b", "leaf", "leaf"), star=MAPLE):
    """Boughs of a tree. Every leaf is drawn on its own, hanging. spots: (x, y, z, width, height). star: the outline of a leaf."""
    for x, y, z, w, h in spots:
        for i in range(layers):
            grow, set_ = 1.06 - 0.14 * i, []
            for _ in range(int(150 * w * h / 6)):
                a, k = rng.uniform(0, math.tau), math.sqrt(rng.random())
                u, v = x + w / 2 * grow * k * math.cos(a), z + h / 2 * grow * k * math.sin(a) - 0.05 * i
                r = rng.uniform(0.26, 0.40)
                if all((u - b) ** 2 + (v - c) ** 2 > (0.80 * (r + d)) ** 2 for b, c, d in set_):
                    set_.append((u, v, r))
                    t = math.radians((u - x) / w * 95 + rng.uniform(-38, 38))         # the outer ones point outwards
                    p.mark([(u + r * m * math.cos(math.radians(g) + t), v + r * m * math.sin(math.radians(g) + t)) for g, m in star], y - 0.21 * i, mats[i])


def old_roof(p, x, z, half, h, y0, y1, step=0.55, mat="navy", edge="navy_edge", horns=True):
    """An old tiled roof seen from the front: its corners curve up, small horns sit on the ends of its ridge. z: its eaves."""
    side = [(half - 1.4, 0.0), (half - 0.35, 0.10 * h + 0.10), (half + 0.45, 0.30 * h + 0.18), (half + 0.95, 0.46 * h + 0.32), (half + 0.35, 0.46 * h + 0.16), (half - 0.6, 0.48 * h + 0.10), (half - 1.7, 0.62 * h + 0.1), (half - 2.5, h)]
    if half < 5:
        side = [(half + (a - half) * 0.55, b) for a, b in side]
    q = [(x + a, z + b) for a, b in side]
    p.extrude(q + [(2 * x - a, b) for a, b in q[::-1]], "xz", y0, y1, mat, side=mat)
    top = side[-1][0]
    n = round(2 * top / step)
    for i in range(1, n):                                                 # rows of round tiles
        u = -top + 2 * top * i / n
        p.wire([(x + u * 1.05, y0 - 0.02, z + 0.24 * h), (x + u, y0 - 0.02, z + h * 0.97)], 0.35)
    p.wire([(x - side[1][0], y0 - 0.02, z + 0.16 * h + 0.1), (x + side[1][0], y0 - 0.02, z + 0.16 * h + 0.1)], 0.6)
    p.box(x - top - 0.1, x + top + 0.1, y0 - 0.1, y1, z + h, z + h + 0.09 * h + 0.08, edge)
    if horns:
        for s in (-1, 1):
            k = 0.5 + 0.16 * h
            p.extrude([(x + s * (top + a * k), z + h + b * k) for a, b in ((0.25, -0.3), (0.35, 0.55), (0.18, 1.0), (-0.12, 0.95), (-0.2, 0.42), (-0.7, 0.2), (-0.7, -0.1))], "xz", y0 - 0.15, y0 + 0.5, mat)


def shutters(p, x0, x1, z0, z1, y, mat="banner", frame="navy", step=0.42):
    """A row of red wooden shutters between dark posts."""
    p.box(x0, x1, y, y + 0.6, z0, z1, mat, front=mat)
    n = round((x1 - x0) / step)
    for i in range(1, n):
        u = x0 + (x1 - x0) * i / n
        p.wire([(u, y - 0.02, z0), (u, y - 0.02, z0 + (z1 - z0) * 0.68)], 0.8)
    p.box(x0, x1, y - 0.10, y, z0 + (z1 - z0) * 0.68, z0 + (z1 - z0) * 0.76, frame); p.box(x0 - 0.15, x1 + 0.15, y - 0.12, y + 0.6, z0 - 0.16, z0, frame)

