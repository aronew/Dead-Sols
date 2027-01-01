"""What stands round the bath house: the rusty roofs of the quarter, the brick tower with its tank, and the small real things on walls."""
import math
import random

from bathhouse_kit import B, O, broken, crack, curve, flat, framed, glow, grid, pipe, plate, put, round_it, run, runs, tin, within
from place_kit import circle, rect, rounded


# ================================================================== small things on walls
def unit(p, x, z, y, w=1.15, h=0.78, d=0.5):
    """The box that cools a room, on two brackets, and the stain under it."""
    p.box(x, x + w, y - d, y, z, z + h, O + "unit", front=O + "unit", left=O + "unit_side", right=O + "unit_side"); f = y - d
    cx, cz, q = x + w * 0.36, z + h * 0.52, h * 0.38; p.mark(circle(cx, cz, q, 22), f, O + "unit_dark")
    for i in range(7):
        e = q * (-0.78 + 0.26 * i); a = math.sqrt(max(0, q * q - e * e)) * 0.94; p.mark(rect(cx - a, cx + a, cz + e - 0.014, cz + e + 0.014), f - 0.006, O + "grille")
    p.mark(rect(x + w * 0.73, x + w * 0.90, z + h * 0.62, z + h * 0.82), f, O + "grille"); p.box(x - 0.03, x + w + 0.03, f, y, z - 0.07, z, O + "unit_dark")
    for u in (0.17, 0.78):
        p.box(x + w * u - 0.045, x + w * u + 0.045, f + 0.04, y, z - 0.24, z - 0.07, O + "unit_dark")


def window(p, x, z, w, h, y, kind="lit", r=None):
    """One window of a house. kind: lit, warm (low light behind a blind), dark, dusk, shut (boards), cloth (a curtain, half drawn), calm (one even glow, for a window with somebody in it)."""
    p.box(x, x + w, y - 0.07, y, z, z + h, O + "frame", skip="k"); f = y - 0.07; a, b, c, d = x + 0.09, x + w - 0.09, z + 0.09, z + h - 0.09
    if kind == "shut":
        n = 5
        for i in range(n):
            p.mark(rect(a, b, c + (d - c) * i / n + 0.015, c + (d - c) * (i + 1) / n - 0.015), f, B + ("wood_p" if i % 2 else "wood_d"))
        return
    p.mark(rect(a, b, c, d), f, B + dict(lit="pane", warm="pane_c", dark="dusk_c", dusk="dusk", cloth="pane", calm="pane")[kind])
    if kind == "lit":
        p.mark(rect(a, b, c, c + (d - c) * 0.45), f - 0.004, B + "pane_b")
    if kind == "warm":
        n = 6; [p.mark(rect(a, b, d - (d - c) * 0.62 * (i + 1) / n + 0.02, d - (d - c) * 0.62 * i / n), f - 0.004, B + "pane") for i in range(n)]
    if kind == "cloth":
        q = a + (b - a) * 0.55; p.mark([(a, d), (q, d), (q - 0.1, (c + d) / 2), (q - (b - a) * 0.22, c), (a, c)], f - 0.004, O + "room_cloth")
    if kind in ("dark", "dusk"):
        p.mark([(a, c + (d - c) * 0.3), (a + (b - a) * 0.5, d), (a + (b - a) * 0.75, d), (a, c)], f - 0.004, B + ("glaze" if kind == "dark" else "dusk_b"))
    p.mark(rect((a + b) / 2 - 0.035, (a + b) / 2 + 0.035, c, d), f - 0.012, O + "frame"); p.box(x - 0.08, x + w + 0.08, y - 0.14, y, z - 0.08, z, O + "ledge", skip="k")


def stones(p, r, x0, x1, top, low, y, high=0.62, wide=1.7, mark=True):
    """An old wall under the ground: courses of big stones, some lighter, some with moss, and where water came out of it."""
    z, k = top, 0
    while z > low + 0.1:
        h = high * r.uniform(0.85, 1.25); b = max(low, z - h); p.wire([(x0, y - 0.008, b), (x1, y - 0.008, b)], 0.30); x = x0 + wide * r.uniform(0.1, 1.0)
        while x < x1:
            p.wire([(x, y - 0.008, z), (x, y - 0.008, b)], 0.26); w = wide * r.uniform(0.6, 1.35)
            if mark and r.random() < 0.30 - 0.05 * k and x + w < x1:
                p.mark(rounded(x + 0.06, x + w - 0.06, b + 0.05, z - 0.05, 0.08), y, O + r.choice(("dam_light", "dam_light", "dam_edge", "dam_panel")))
            x += w
        z = b; k += 1


def drain(p, r, x, z, y, s=0.34, grille=False):
    """A pipe that ends in a wall, with its rust under it."""
    p.extrude(circle(x, z, s, 20), "xz", y - 0.16, y, O + "dam_stone", back=False); p.mark(circle(x, z, s * 0.72, 18), y - 0.16, O + "hole"); run(p, r, x, z - s * 0.9, 1.6, s * 1.1, y - 0.004, O + "dam_rust"); run(p, r, x + 0.05, z - s * 0.9, 1.0, s * 0.5, y - 0.008, O + "dam_wet")
    if grille:
        [p.box(x + u * s - 0.025, x + u * s + 0.025, y - 0.24, y - 0.17, z - s * 0.72 * math.sqrt(1 - u * u), z + s * 0.72 * math.sqrt(1 - u * u), O + "iron_s", skip="ktb") for u in (-0.5, -0.17, 0.17, 0.5)]; p.box(x - s * 0.7, x + s * 0.7, y - 0.25, y - 0.17, z - 0.03, z + 0.03, O + "iron_s", skip="k")


# ================================================================== the roofs round the drying floor
def slope(p, r, x, w, y, deep, foot, eave, rise, wall="side_low", red=0.55):
    """A house with its eave towards us."""
    p.box(x, x + w, y + 0.35, y + deep, foot, eave, O + wall, skip="kb"); tin(p, (x - 0.3, y, eave), (x + w + 0.3, y, eave), (x + w + 0.3, y + deep, eave + rise), (x - 0.3, y + deep, eave + rise), r, 0.95, red); p.box(x - 0.3, x + w + 0.3, y + deep - 0.1, y + deep + 0.12, eave + rise - 0.05, eave + rise + 0.10, O + "tin_edge", skip="k")
    runs(p, r, x, x + w, eave - 0.15, y + 0.34, O + "plaster_drip", 5, 1.2, 0.12)


def gable(p, r, x, w, y, deep, foot, eave, rise, wall="wall"):
    """A house with its gable towards us."""
    m = x + w * r.uniform(0.46, 0.54); p.extrude([(x, foot), (x + w, foot), (x + w, eave), (m, eave + rise), (x, eave)], "xz", y, y + deep, O + wall, side=O + "side_low", back=False)
    k = rise / (w / 2) * 0.34; p.extrude([(x - 0.34, eave - k - 0.02), (m, eave + rise - 0.02), (x + w + 0.34, eave - k - 0.02), (x + w + 0.34, eave - k + 0.16), (m, eave + rise + 0.18), (x - 0.34, eave - k + 0.16)], "xz", y - 0.35, y + deep, O + "rust", side=O + r.choice(("tin", "rust", "rust_b")), front=O + "tin_edge", back=False)
    runs(p, r, x + 0.2, x + w - 0.2, eave, y - 0.004, O + "wall_drip", 5, 1.0, 0.12)
    if r.random() < 0.8:
        a = x + w * r.uniform(0.2, 0.7); p.mark(broken(r, a, eave - 0.9, 0.9, 0.8, 0, 0.14), y, O + "wall_off")


def mast(p, x, y, z, h, arms=3):
    """An aerial."""
    p.box(x - 0.03, x + 0.03, y, y + 0.05, z, z + h, O + "iron_u", skip="k"); [p.box(x - 0.55 + 0.1 * i, x + 0.55 - 0.1 * i, y, y + 0.03, z + h - 0.12 - 0.22 * i, z + h - 0.08 - 0.22 * i, O + "iron_u", skip="k") for i in range(arms)]


def stack(p, x, y, z, h, s=0.17):
    """A stove pipe with a hat."""
    p.cyl((x, y, z), (x, y, z + h), s, O + "iron", 12); p.cyl((x, y, z + h + 0.10), (x, y, z + h + 0.34), s * 1.9, O + "iron", 12, 0.04)


def barrel(p, x, y, z, s=0.7, h=1.3):
    """A small tank on legs."""
    for a in (-0.7, 0.7):
        p.box(x + a * s - 0.05, x + a * s + 0.05, y - 0.3, y - 0.2, z, z + 0.6, O + "iron_u")
    p.lathe(x, y, [(s, z + 0.6), (s, z + 0.6 + h), (s * 0.3, z + 0.8 + h)], O + "tin_b", 18); [p.lathe(x, y, [(s * 1.03, z + q), (s * 1.03, z + q + 0.06)], O + "tin_edge", 18, caps=False) for q in (0.9, 1.5)]


def roofs(S):
    r = random.Random(31)
    lit = lambda p, y, q: [window(p, x, z, w, h, y, k) for x, z, w, h, k in q]
    with S.part("roofs, near", fog=0.10, line=0.8, cast=0) as p:
        slope(p, r, 18.6, 6.4, 7.0, 3.2, -1, 7.4, 1.9); stack(p, 20.2, 8.6, 8.2, 1.1); lit(p, 7.35, ((19.6, 5.4, 1.2, 1.1, "lit"), (22.9, 5.2, 1.0, 1.2, "dusk")))
        gable(p, r, 26.0, 5.4, 7.6, 4.0, -1, 9.0, 2.3, "plaster"); lit(p, 7.6, ((27.4, 8.3, 1.1, 1.3, "warm"), (29.4, 7.9, 0.9, 1.0, "dark")))
        slope(p, r, 36.6, 7.4, 10.0, 3.4, 6, 12.1, 2.0); stack(p, 42.0, 11.6, 13.0, 1.2); mast(p, 38.2, 12.4, 13.4, 2.6)
        gable(p, r, 45.6, 5.0, 10.4, 4.0, 6, 13.0, 2.2, "wall"); lit(p, 10.4, ((47.5, 13.1, 1.1, 1.0, "lit"),))
        slope(p, r, 52.4, 8.6, 10.2, 3.6, 6, 12.9, 1.8, "side_low", 0.7); barrel(p, 58.6, 11.6, 13.6)
        gable(p, r, 62.6, 5.8, 10.6, 4.2, 6, 12.1, 2.5, "plaster"); lit(p, 10.6, ((64.2, 12.0, 1.0, 1.3, "warm"), (66.0, 12.0, 0.9, 1.1, "dusk")))
        slope(p, r, 69.6, 6.6, 10.4, 3.2, 6, 12.0, 1.9); mast(p, 74.6, 12.6, 13.2, 2.2, 2)
        gable(p, r, 83.4, 6.0, 12.0, 4.0, -8, 7.6, 2.8, "plaster"); lit(p, 12.0, ((84.6, 5.4, 1.2, 1.6, "lit"), (87.2, 5.2, 1.0, 1.4, "dusk"), (84.8, 1.6, 1.1, 1.5, "warm"), (87.0, 1.2, 1.3, 1.5, "dark")))
        slope(p, r, 91.0, 9.0, 11.6, 4.0, -8, 3.4, 2.0); stack(p, 93.2, 13.0, 4.2, 1.4); lit(p, 11.95, ((92.4, 0.7, 1.2, 1.5, "cloth"), (95.6, 0.9, 1.0, 1.2, "dusk"), (98.0, 0.6, 1.2, 1.4, "lit")))
    with S.part("roofs, behind them", fog=0.24, line=0.7, cast=0) as p:
        gable(p, r, 15.5, 6.0, 13.5, 4, 0, 9.0, 2.6, "side_low"); slope(p, r, 23.0, 7.0, 13.0, 4, 0, 9.6, 2.4, "wall"); barrel(p, 28.0, 14.6, 10.8)
        slope(p, r, 40.6, 6.4, 15.5, 4, 5, 13.9, 2.4, "wall"); gable(p, r, 49.4, 5.6, 15.0, 4, 5, 14.1, 2.6, "side_low"); lit(p, 15.0, ((51.4, 14.3, 1.2, 1.2, "lit"),)); mast(p, 53.8, 16, 15.2, 2.6)
        slope(p, r, 57.4, 7.4, 15.6, 4, 5, 14.0, 2.2, "wall"); stack(p, 62.6, 17.2, 15.0, 1.5, 0.24)
        gable(p, r, 67.2, 5.4, 15.4, 4, 5, 13.6, 2.6, "side_low"); lit(p, 15.4, ((69.2, 13.6, 1.1, 1.2, "warm"),)); slope(p, r, 74.4, 9.0, 16.0, 4, 2, 12.6, 2.6, "wall")
        slope(p, r, 88.0, 8.0, 17.0, 4, -6, 7.0, 2.4, "wall"); lit(p, 17.35, ((89.6, 4.8, 1.2, 1.3, "lit"), (93.2, 4.6, 1.1, 1.3, "dark"))); gable(p, r, 98.0, 7, 16.5, 4, -6, 6.2, 2.8, "side_low")
    with S.part("roofs, farthest", fog=0.40, line=0.6, cast=0) as p:
        for x, w, e, h, k in ((20, 8, 12.0, 2.6, 0), (30.5, 6, 12.8, 2.8, 1), (38, 7, 15.2, 2.6, 1), (46.5, 9, 15.6, 2.6, 0), (57, 6.4, 15.8, 3.0, 1), (65, 9, 15.4, 2.6, 0), (76, 6.6, 15.2, 3.0, 1), (85, 9, 11.0, 2.8, 0), (96, 7, 9.6, 3.0, 1)):
            (gable if k else slope)(p, r, x, w, 21.5, 4, 2, e, h, "side_low")
    # a wire from house to house, with two birds' worth of slack in it
    with S.part("wires over the roofs", fog=0.10, line=0.8, cast=0, sun=0) as p:
        for a, b, d, n in (((35.86, 18.62), (47.2, 17.6), 1.1, 14), ((47.2, 17.6), (63.0, 18.2), 1.4, 16), ((63.0, 18.2), (78.0, 17.2), 1.2, 16)):
            p.wire([(a[0] + (b[0] - a[0]) * i / n, 9.6 if a[0] > 36 else 13.0 - 3.4 * i / n, a[1] + (b[1] - a[1]) * i / n - d * (1 - (2 * i / n - 1) ** 2)) for i in range(n + 1)], 0.9)
        for x, h in ((47.2, 17.8), (63.0, 18.4)):
            p.box(x - 0.07, x + 0.07, 9.6, 9.75, 9, h + 0.3, B + "post"); p.box(x - 0.6, x + 0.6, 9.56, 9.66, h - 0.25, h - 0.13, B + "post")


# ================================================================== the brick tower
TOP = 17.5


LEFT, NEAR, FOOT = 78.6, 0.45, -1.67                                        # where its front begins, where its left side stands on the cell 78, and where its bricks end: a beam of steel carries it
PANES = ((79.15, 7.9, 0.95, 1.5, "pane"), (80.12, 4.3, 0.95, 1.5, "pane_c"), (79.35, 13.6, 0.95, 1.5, "pane"), (79.2, 1.9, 0.95, 1.4, "dusk_c"))


def arched(x, z, w, h, a=1.0, b=1.0):
    """A window with a round top, a and b times as wide and as high round its middle."""
    L = [(x, z), (x + w, z)] + [(x + w / 2 + (w / 2) * math.cos(math.pi * i / 10), z + h - w / 2 + (w / 2) * math.sin(math.pi * i / 10)) for i in range(11)]
    return [(x + w / 2 + (u - x - w / 2) * a, z + h / 2 + (v - z - h / 2) * b) for u, v in L]


def tower(S):
    """It carries the water of the bath. In it a stair goes up, one sees that by its windows; nothing on it can be climbed.
    The wall she comes up against is on the cell 78. Her plane lies behind the front of the tower, so the front only begins at LEFT: else it would cover her."""
    r = random.Random(9); y0, y1, z0 = -1.5, 9.4, FOOT
    with S.part("tower") as p:
        holes = [arched(x, z, w, h, 1.36, 1.22) for x, z, w, h, _ in PANES] + [rect(x - 0.24, x + w + 0.24, z - 0.16, z) for x, z, w, h, _ in PANES]
        p.box(LEFT, 82, y0, y1, z0, TOP, B + "brick", skip="kt"); p.box(78, LEFT + 0.1, NEAR, y1, z0, TOP, B + "brick", skip="krt"); grid(p, LEFT, 82, z0, TOP, y0, 0.5, 0.22, cols=False, holes=holes); grid(p, 78, LEFT, 11.5, TOP, NEAR, 0.5, 0.2, cols=False)
        for _ in range(64):
            a, z = LEFT + 0.5 * r.randrange(7) - 0.1 * r.randrange(2), -2 + 0.5 * r.randrange(1, 38); b = min(82, a + 0.9); a = max(a, LEFT)
            if not any(within(L, a - 0.05, b + 0.05, v) for L in holes for v in (z + 0.01, z + 0.25, z + 0.49)):      # no brick looks out from under a window
                p.mark(rect(a, b, z + 0.02, z + 0.48), y0, B + r.choice(("brick_b", "brick_c")), 0.003)
        for z, h in ((11.2, 0.26), (TOP - 0.9, 0.22)):                      # bands of stone
            p.box(LEFT - 0.1, 82.1, y0 - 0.06, y1, z, z + h, O + "dam_stone", top=O + "dam_light", skip="k"); p.box(77.9, LEFT, NEAR - 0.06, y1, z, z + h, O + "dam_stone", top=O + "dam_light", skip="kr")
        p.box(LEFT - 0.24, 82.24, y0 - 0.14, y1 + 0.1, TOP - 0.28, TOP, O + "dam_stone", top=O + "tin_dark"); p.box(77.76, LEFT, NEAR - 0.14, y1 + 0.1, TOP - 0.28, TOP, O + "dam_stone", top=O + "tin_dark", skip="r"); [p.box(LEFT + 0.5 * i, LEFT + 0.25 + 0.5 * i, y0 - 0.10, y0, TOP - 0.52, TOP - 0.28, B + "brick", skip="k") for i in range(7)]
        runs(p, r, LEFT + 0.1, 81.2, TOP - 0.9, y0 - 0.004, B + "soot", 6, 1.5, 0.09); runs(p, r, LEFT + 0.1, 81.2, 11.2, y0 - 0.004, B + "soot", 6, 1.3, 0.09)
    with S.part("tower, what carries it", sun=0, cast=0) as p:              # a beam of steel under all of it, on two columns behind the way; seen from below it is one dark slab
        p.box(LEFT - 0.04, 82.06, y0 - 0.02, y1, -2.0, z0, O + "machine_e", bottom=B + "under_t", skip="k"); [p.box(LEFT - 0.06, 82.10, y0 - 0.08, y0 - 0.02, a, a + 0.07, O + "iron_s", skip="k") for a in (-2.0, z0 - 0.07)]
        p.bolts([(LEFT + 0.16 + 0.345 * i, (-2.0 + z0) / 2) for i in range(10)], y0 - 0.02, 0.035)
        for x in (78.42, 81.72):
            p.box(x - 0.14, x + 0.14, 4.3, 4.6, -6, -2.0, O + "iron_s", skip="ktb"); [p.box(x - 0.24, x + 0.24, 4.2, 4.7, a, b, O + "iron_s", skip="k") for a, b in ((-6, -5.84), (-2.2, -2.0))]
    with S.part("tower, its sides", cast=0, line=0.8) as p:
        for s, x in ((-1, 77.99), (1, 82.01)):                              # courses, and bricks that are lighter
            to = (s, 0, 0); q = lambda a, b, c, d, x=x: [(x, a, c), (x, b, c), (x, b, d), (x, a, d)]
            for a, b, at in (((y0, y1, x),) if s > 0 else ((y0, NEAR, LEFT - 0.01), (NEAR, y1, x))):
                [p.wire([(at + s * 0.01, a, -2 + 1.0 * i), (at + s * 0.01, b, -2 + 1.0 * i)], 0.20) for i in range(1, 20)]
            for _ in range(70):
                a, z = y0 + 0.5 * r.randrange(20), -2 + 0.5 * r.randrange(1, 38); b = a + 0.95; m = B + r.choice(("brick_b", "brick_b", "brick_c"))
                if s > 0 or a >= NEAR:
                    put(p, q(a, b, z + 0.02, z + 0.48), m, to)
                elif b <= NEAR:
                    put(p, q(a, b, z + 0.02, z + 0.48, LEFT - 0.01), m, to)
            for a, z, w, h, k in (((1.0, 9.2, 1.1, 1.5, "pane"), (4.6, 7.4, 1.1, 1.5, "pane_c"), (1.4, 4.8, 1.1, 1.5, "pane"), (5.2, 2.6, 1.1, 1.5, "dusk_c")) if s > 0 else ((7.9, 13.0, 1.0, 1.4, "pane_c"),)):
                v = x + s * 0.02; f = lambda e, t: [(v + s * t, a - e, z - e), (v + s * t, a + w + e, z - e), (v + s * t, a + w + e, z + h + e), (v + s * t, a - e, z + h + e)]
                put(p, f(0.14, 0), O + "dam_stone", to); put(p, f(0, 0.02), B + k, to); put(p, [(v + s * 0.04, a + w / 2 - 0.04, z), (v + s * 0.04, a + w / 2 + 0.04, z), (v + s * 0.04, a + w / 2 + 0.04, z + h), (v + s * 0.04, a + w / 2 - 0.04, z + h)], O + "frame", to); put(p, [(v + s * 0.04, a, z + h * 0.55), (v + s * 0.04, a + w, z + h * 0.55), (v + s * 0.04, a + w, z + h * 0.62), (v + s * 0.04, a, z + h * 0.62)], O + "frame", to)
    advert(S, r)
    with S.part("tower, windows", sun=0, cast=0) as p:
        for x, z, w, h, k in PANES:
            L = arched(x, z, w, h); p.extrude(arched(x, z, w, h, 1.32, 1.20), "xz", y0 - 0.06, y0, O + "dam_stone", back=False); p.mark(L, y0 - 0.06, B + k)
            if k == "pane":
                p.mark([(x, z), (x + w, z), (x + w, z + h * 0.34), (x, z + h * 0.5)], y0 - 0.064, B + "pane_b")
            p.mark(rect(x + w / 2 - 0.035, x + w / 2 + 0.035, z, z + h), y0 - 0.07, O + "frame"); p.mark(rect(x, x + w, z + h * 0.52, z + h * 0.57), y0 - 0.07, O + "frame"); p.box(x - 0.22, x + w + 0.22, y0 - 0.14, y0, z - 0.14, z - 0.02, O + "dam_light", skip="k")
    with S.part("tower, pipe") as p:
        x = 81.5; pipe(p, [(x, y0 - 0.16, FOOT + 0.05), (x, y0 - 0.16, TOP - 0.95)], 0.12, O + "pipe", 0.25, [((x, y0 - 0.16, z), (0, 0, 1)) for z in (0.2, 3.6, 7.0, 10.4, 13.4, 15.9)])
        for u, z in ((80.75, 2.5), (80.6, 9.8), (80.9, 12.6)):               # iron plates that hold the old wall together
            p.box(u - 0.07, u + 0.07, y0 - 0.05, y0, z - 0.42, z + 0.42, O + "iron_u", skip="k"); p.extrude(circle(u, z, 0.15, 12), "xz", y0 - 0.10, y0 - 0.05, O + "iron_s", back=False)
    with S.part("water tank") as p:                                         # it stands on the top, far too high for anybody
        x, y, R = 80.0, 3.6, 2.25; p.box(77.9, 82.1, 1.0, 6.2, TOP, TOP + 0.34, B + "post"); [p.box(q, q + 0.22, 1.1, 1.34, TOP + 0.34, TOP + 0.9, B + "post") for q in (78.1, 79.9, 81.7)]; p.box(77.7, 82.3, 1.0, 6.4, TOP + 0.9, TOP + 1.06, B + "post")
        p.lathe(x, y, [(R, TOP + 1.06), (R, TOP + 3.7)], O + "beam_b", 28); p.lathe(x, y, [(R + 0.2, TOP + 3.7), (0.2, TOP + 4.9)], O + "tin", 28); [p.lathe(x, y, [(R + 0.03, z), (R + 0.03, z + 0.12)], B + "steel", 28, caps=False) for z in (TOP + 1.35, TOP + 2.3, TOP + 3.2)]
        for i in range(-4, 5):
            a = math.pi * 1.5 + 0.34 * i; p.wire([(x + (R + 0.02) * math.cos(a), y + (R + 0.02) * math.sin(a), TOP + 1.08), (x + (R + 0.02) * math.cos(a), y + (R + 0.02) * math.sin(a), TOP + 3.68)], 0.35)
    with S.part("tower, light of its windows", sun=0, cast=0, line=0) as p:
        for x, z in ((79.62, 8.6), (79.82, 14.3)):
            glow(p, x, z, y0 - 0.2, 1.3, 1.4, O + "glow_hot", 6)


def advert(S, r):
    """On the side towards the drying floor somebody once painted what one gets below: a tub, and steam over it. Sun and rain have taken half of it."""
    x = 77.97; to = (-1, 0, 0); m = lambda L, mat, k=0: plate(p, lambda u, v: (x - 0.006 * k, 7.5 - u, v), L, mat, to)      # u: from left to right as one sees it from the drying floor
    with S.part("tower, painted advertisement", cast=0, line=0) as p:
        m(rect(0, 7.0, 12.35, 16.35), O + "white_paint"); m(rect(0.25, 6.75, 12.6, 16.1), B + "indigo_f", 1); m(rect(0.42, 6.58, 12.77, 15.93), O + "white_paint", 2)
        bowl = [(1.5, 14.0), (5.5, 14.0), (5.15, 13.35), (4.5, 13.05), (2.5, 13.05), (1.85, 13.35)]; m(bowl, B + "indigo_f", 3); m([(1.62, 13.86), (5.38, 13.86), (5.32, 13.72), (1.68, 13.72)], O + "white_paint", 4)
        for c, h in ((2.45, 1.25), (3.5, 1.6), (4.55, 1.25)):               # three strokes of steam
            L = [(c + 0.24 * math.sin(math.tau * i / 12 * 0.95), 14.2 + h * i / 12) for i in range(13)]; w = lambda i: 0.17 * math.sin(math.pi * (i + 1.2) / 14.4) ** 0.6; m([(a - w(i), b) for i, (a, b) in enumerate(L)] + [(a + w(i), b) for i, (a, b) in reversed(list(enumerate(L)))], B + "indigo_f", 3)
        for u, v, a, h in ((0.5, 15.9, 1.6, 0.9), (6.2, 13.1, 1.4, 1.2), (3.3, 12.6, 1.9, 0.6), (5.3, 15.4, 0.9, 0.7), (1.5, 13.3, 0.7, 0.9), (6.5, 15.9, 1.0, 0.8), (4.0, 14.7, 0.5, 0.5), (0.3, 13.9, 0.7, 1.3)):
            L = [(min(7, max(0, q)), min(16.35, max(12.35, w))) for q, w in broken(r, u, v, a, h, 0, 0.16)]; m(L, B + "brick_b", 5)


def limb(pts, w0, w1, n=8):
    """The shadow of an arm: round at both ends, from w0 to w1 wide. Gives the pieces it is made of."""
    out = []; m = len(pts) - 1; W = [w0 + (w1 - w0) * i / m for i in range(m + 1)]
    for (a, b), (c, d), u, v in zip(pts, pts[1:], W, W[1:]):
        k = math.hypot(c - a, d - b); s, t = -(d - b) / k / 2, (c - a) / k / 2; out.append([(a - s * u, b - t * u), (c - s * v, d - t * v), (c + s * v, d + t * v), (a + s * u, b + t * u)])
    return out + [[(a + w / 2 * math.cos(math.tau * i / n), b + w / 2 * math.sin(math.tau * i / n)) for i in range(n)] for (a, b), w in zip(pts, W)]


def egg(x, z, a, b, turn=0.0, n=14):
    s, c = math.sin(math.radians(turn)), math.cos(math.radians(turn)); return [(x + a * math.cos(t) * c - b * math.sin(t) * s, z + a * math.cos(t) * s + b * math.sin(t) * c) for t in [math.tau * i / n for i in range(n)]]


# Three people as one sees them from the street at dusk, dark before their lamp: (is it the lighter tone, outline), 1 is about half of somebody's height
def dries_her_hair():
    """She has come out of the water and rubs her hair with a towel, both elbows up."""
    body = curve([(-0.36, -0.1), (-0.37, 0.22), (-0.33, 0.44), (-0.20, 0.55), (-0.08, 0.59), (-0.07, 0.72), (0.07, 0.72), (0.08, 0.59), (0.20, 0.55), (0.33, 0.44), (0.37, 0.22), (0.36, -0.1)], 3)
    towel = curve([(-0.16, 0.94), (-0.12, 1.05), (0.01, 1.11), (0.14, 1.06), (0.20, 0.95), (0.22, 0.78), (0.29, 0.55), (0.25, 0.50), (0.14, 0.53), (0.15, 0.70), (0.11, 0.86), (0.02, 0.97), (-0.08, 0.98)], 3)
    return [(0, body), (0, egg(0.0, 0.86, 0.135, 0.175))] + [(0, q) for q in limb([(0.28, 0.46), (0.55, 0.68), (0.22, 0.93)], 0.17, 0.09) + limb([(-0.28, 0.46), (-0.50, 0.76), (-0.14, 1.00)], 0.17, 0.09)] + [(1, towel), (0, egg(0.18, 0.95, 0.06, 0.05, 30)), (0, egg(-0.11, 1.02, 0.06, 0.05, -20))]


def pours_the_tea():
    """An old man with a knot of hair, from the side: he holds the pot high, the tea falls into the cup."""
    man = [(-0.36, -0.1), (-0.39, 0.20), (-0.34, 0.43), (-0.21, 0.56), (-0.12, 0.62), (-0.13, 0.72), (-0.165, 0.83), (-0.14, 0.95), (-0.04, 1.025), (0.06, 1.005), (0.115, 0.935), (0.125, 0.885), (0.168, 0.835), (0.136, 0.812), (0.140, 0.778), (0.118, 0.750), (0.135, 0.690), (0.085, 0.610), (0.035, 0.655), (0.025, 0.600), (0.10, 0.49), (0.155, 0.30), (0.17, -0.1)]
    pot = curve([(0.50, 0.55), (0.52, 0.66), (0.62, 0.70), (0.71, 0.66), (0.73, 0.57), (0.67, 0.50), (0.56, 0.49)], 3)
    return [(0, man), (0, egg(-0.095, 1.035, 0.066, 0.056))] + [(0, q) for q in limb([(-0.06, 0.45), (0.24, 0.34), (0.49, 0.56)], 0.17, 0.08)] + [(0, pot), (0, [(0.70, 0.60), (0.85, 0.53), (0.845, 0.495), (0.69, 0.53)]), (0, egg(0.635, 0.715, 0.03, 0.025)), (1, [(0.828, 0.50), (0.850, 0.50), (0.845, 0.20), (0.830, 0.20)]),
            (0, [(0.76, 0.09), (0.92, 0.09), (0.945, 0.21), (0.735, 0.21)]), (0, [(0.40, -0.1), (1.8, -0.1), (1.8, 0.09), (0.40, 0.09)])]


def leans_on_the_sill():
    """She has put her arms on the window sill, her cheek in her hand, and looks at the rain."""
    body = curve([(-0.40, -0.1), (-0.41, 0.15), (-0.34, 0.33), (-0.20, 0.43), (-0.07, 0.48), (-0.03, 0.58), (0.11, 0.58), (0.13, 0.47), (0.25, 0.42), (0.36, 0.32), (0.42, 0.15), (0.42, -0.1)], 3)
    hair = curve([(-0.09, 0.70), (-0.125, 0.82), (-0.07, 0.95), (0.06, 1.01), (0.20, 0.965), (0.285, 0.84), (0.29, 0.66), (0.36, 0.50), (0.40, 0.33), (0.33, 0.25), (0.24, 0.31), (0.19, 0.45), (0.15, 0.58), (0.10, 0.80), (0.0, 0.86)], 3)
    return [(0, body), (0, egg(0.06, 0.74, 0.125, 0.165, 12)), (0, hair)] + [(1, q) for q in limb([(-0.30, 0.10), (-0.085, 0.58)], 0.125, 0.085) + [egg(-0.065, 0.625, 0.055, 0.075, -18)] + limb([(-0.52, 0.065), (0.10, 0.075), (0.38, 0.085)], 0.13, 0.10)]


def somebody(p, x, z, y, k, doing, pane):
    """One of them at a lit window. x: the middle of the body. z: the sill. k: how large. pane: (x0, x1, z0, z1), what the frame leaves of them."""
    for i, (light, L) in enumerate(doing()):
        L = framed([(x + u * k, z + v * k) for u, v in L], *pane)
        if len(L) > 2:
            p.mark(L, y - 0.0015 * light, B + "man_l" if light else O + "shadow_man")


def tub(p, x, y, z, R, h, ry=None, wood=("wood", "wood_p"), inside="beam", n=30):
    """A tub of staves with two hoops, seen from a little above."""
    ry = ry or R * 0.9; f = lambda k, v, a: (x + k * R * math.cos(a), y + k * ry * math.sin(a), v); top = z + h
    for i in range(n):
        a, b = math.tau * i / n, math.tau * (i + 1) / n; s = math.sin((a + b) / 2)
        if s < 0.05:
            put(p, [f(0.93, z, a), f(0.93, z, b), f(1, top, b), f(1, top, a)], B + wood[i % 3 == 0], (math.cos(a), math.sin(a), 0))
        else:
            put(p, [f(0.88, top - 0.35, a), f(0.88, top - 0.35, b), f(0.93, top, b), f(0.93, top, a)], B + inside, (-math.cos(a), -math.sin(a), 0))
        put(p, [f(0.90, top, a), f(0.90, top, b), f(1.0, top, b), f(1.0, top, a)], B + "rim", (0, 0, 1))
    for v in (z + h * 0.16, z + h * 0.72):
        k = 0.94 + 0.07 * (v - z) / h; p.tube([(x + k * R * 1.005 * math.cos(t), y + k * ry * 1.005 * math.sin(t), v) for t in [math.pi + math.pi * i / 18 for i in range(19)]], 0.035, B + "brass", 6, caps=False)


def stones_under(p, r, line, low, y, high=0.66, wide=1.8):
    """The same old wall under a floor that rises and falls: line is its height, only whole stones are drawn."""
    at = lambda x: next((a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0]) for a, b in zip(line, line[1:]) if a[0] <= x <= b[0]), line[-1][1]); x0, x1 = line[0][0], line[-1][0]; z = max(q[1] for q in line) - 0.2; k = 0
    while z > low:
        h = high * r.uniform(0.88, 1.2); x = x0 - wide * r.uniform(0.0, 0.9)
        while x < x1:
            w = wide * r.uniform(0.65, 1.3); a, b = max(x0, x), min(x1, x + w); x += w
            if b - a > 0.2 and min(at(a), at(b)) - 0.18 > z:
                p.wire([(a, y - 0.008, z), (b, y - 0.008, z)], 0.28); p.wire([(a, y - 0.008, z), (a, y - 0.008, z - h)], 0.26); p.wire([(a, y - 0.008, z - h), (b, y - 0.008, z - h)], 0.28)
                if r.random() < 0.26 and b - a > 0.8:
                    p.mark(rounded(a + 0.06, b - 0.06, z - h + 0.05, z - 0.05, 0.08), y, O + r.choice(("dam_light", "dam_edge", "dam_panel")))
        z -= h; k += 1


def arm(p, x, d, z, k=1.0, red=False, open_=True):
    """A steel arm that hangs from a hook by its shoulder."""
    m = B + ("red" if red else "steel"); p.tube([(x, d, z + 0.22), (x, d, z)], 0.025, B + "post", 6); p.box(x - 0.16 * k, x + 0.16 * k, d - 0.12, d + 0.1, z - 0.14 * k, z + 0.04, B + "boiler_e")
    p.tube([(x, d, z - 0.1 * k), (x + 0.06 * k, d, z - 0.78 * k)], 0.135 * k, m, 10, r2=0.10 * k); p.cyl((x + 0.06 * k, d - 0.14 * k, z - 0.84 * k), (x + 0.06 * k, d + 0.1 * k, z - 0.84 * k), 0.13 * k, B + "boiler_e", 12)
    p.tube([(x + 0.06 * k, d, z - 0.9 * k), (x - 0.06 * k, d, z - 1.5 * k)], 0.11 * k, B + "steel", 10, r2=0.07 * k); p.box(x - 0.17 * k, x + 0.06 * k, d - 0.06 * k, d + 0.06 * k, z - 1.68 * k, z - 1.5 * k, B + "boiler")
    for u in (-1.4, -0.45, 0.45, 1.4):
        s = 1.0 if open_ else 0.4; p.tube([(x - 0.055 * k + 0.055 * u * k, d - 0.02, z - 1.66 * k), (x - 0.055 * k + 0.08 * u * k * s, d - 0.04, z - 1.84 * k), (x - 0.07 * k + 0.07 * u * k * s, d - 0.10, z - 1.97 * k)], 0.027 * k, B + "steel", 6)


def lying_arm(p, x, d, z, k=1.0):
    """One that lies on the bench, its hand open upwards."""
    p.box(x - 0.1 * k, x + 0.14 * k, d - 0.14 * k, d + 0.14 * k, z, z + 0.30 * k, B + "boiler_e"); p.tube([(x + 0.1 * k, d, z + 0.16 * k), (x + 0.85 * k, d, z + 0.18 * k)], 0.13 * k, B + "steel", 10, r2=0.11 * k); p.cyl((x + 0.92 * k, d - 0.15 * k, z + 0.18 * k), (x + 0.92 * k, d + 0.12 * k, z + 0.18 * k), 0.15 * k, B + "red", 12); p.tube([(x + 1.0 * k, d, z + 0.2 * k), (x + 1.55 * k, d, z + 0.34 * k)], 0.11 * k, B + "steel", 10, r2=0.07 * k)
    for u in (-1, 0, 1, 2):
        p.tube([(x + 1.55 * k, d, z + 0.34 * k), (x + 1.72 * k, d - 0.02, z + (0.40 + 0.05 * u) * k), (x + (1.80 - 0.03 * u) * k, d - 0.03, z + (0.52 + 0.07 * u) * k)], 0.028 * k, B + "steel", 6)


def heap(p, r, pts, y, mat="coal2", edge="coal2_m", lumps=30):
    """Loose coal: a ragged outline with a light edge, lumps whose upper left sides catch the light. It is lighter than her hair, so that she stands out before it."""
    L = []
    for (a, b), (c, d) in zip(pts, pts[1:]):
        n = max(2, round(abs(c - a) / 0.22)); L += [(a + (c - a) * i / n + r.uniform(-0.05, 0.05), b + (d - b) * i / n + (r.uniform(-0.07, 0.10) if i else 0)) for i in range(n)]
    L.append(pts[-1]); p.extrude(L, "xz", y, y + 2.2, B + mat, back=False); [p.mark([(a, b - 0.005), (c, d - 0.005), (c, d - 0.075), (a, b - 0.06)], y, B + "coal2_e") for (a, b), (c, d) in zip(L, L[1:])]; top = lambda x: next((a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0]) for a, b in zip(pts, pts[1:]) if a[0] <= x <= b[0]), pts[0][1]); foot = pts[0][1]
    for _ in range(lumps):
        x = r.uniform(pts[0][0] + 0.3, pts[-1][0] - 0.3); h = top(x) - foot; z = foot + h * r.uniform(0.04, 0.9); s = r.uniform(0.08, 0.20)
        if z + s < top(x) - 0.05:
            p.mark([(x - s, z), (x - s * 0.6, z + s * 0.8), (x + s * 0.3, z + s), (x + s * 0.1, z + s * 0.45)], y, B + r.choice((edge, edge, "coal2_e"))); p.wire([(x + s * 0.3, y - 0.01, z + s), (x + s, y - 0.01, z + s * 0.3), (x + s * 0.8, y - 0.01, z - s * 0.5)], 0.35)


def boiler_room_boiler(S):
    """One old boiler: an iron drum as long as three people, riveted, on a stove of bricks with three fire doors."""
    r = random.Random(51); x0, x1, cy, cz, R = 55.0, 62.7, 4.6, -4.02, 1.45; front = lambda z: cy - math.sqrt(max(0.01, R * R - (z - cz) ** 2))
    with S.part("boiler, drum", sun=0, cast=0) as p:
        p.tube([(x0, cy, cz), (x1, cy, cz)], R, B + "boiler", 32); p.tube([(x0 - 0.42, cy, cz), (x0, cy, cz)], R * 0.55, B + "boiler", 32, r2=R); p.tube([(x1, cy, cz), (x1 + 0.42, cy, cz)], R, B + "boiler", 32, r2=R * 0.55)
        for x in (55.3, 57.7, 60.1, 62.4):
            p.tube([(x - 0.13, cy, cz), (x + 0.13, cy, cz)], R + 0.035, O + "machine_e", 32)
            for i in range(9):
                z = cz - 1.05 + 0.26 * i
                for s in (-0.22, 0.22):
                    p.bolts([(x + s, z)], front(z) - 0.02, 0.035)
        for z, h, m in ((cz + 0.66, 0.16, "boiler_e"), (cz + 0.90, 0.06, "boiler_e")):      # where the light of the lamps lies on the iron
            for a, b in ((55.6, 57.4), (58.0, 59.8), (60.4, 62.1)):
                p.mark(rounded(a + r.uniform(0, 0.2), b - r.uniform(0, 0.3), z, z + h, h * 0.45), front(z) - 0.03, B + m)
        for x, side, at in ((55.3, 1, (0, 3, 4)), (57.7, -1, (2, 3, 6)), (57.7, 1, (5,)), (60.1, 1, (1, 2, 5)), (60.1, -1, (6,)), (62.4, -1, (3, 4))):      # rust sits along the bands and runs down from the rivets, each streak as long as it is old
            for k in at:
                z = cz + 0.80 - 0.26 * k; u = x + side * 0.22; h = r.choice((0.16, 0.24, 0.34, 0.52, 0.75)) * r.uniform(0.85, 1.2); n = max(3, round(h / 0.10)); w = r.uniform(0.030, 0.055)
                L = [(u + r.uniform(-0.008, 0.008), z + 0.02 - h * i / n, w * (1.25 if i == 0 else 1 - 0.85 * i / n)) for i in range(n + 1)]
                for (a, b, c), (d, e, f) in zip(L, L[1:]):                  # short pieces, so that it follows the round of the drum
                    if min(b, e) > cz - 1.25:
                        p.poly([(a - c, front(b) - 0.012, b), (d - f, front(e) - 0.012, e), (d + f, front(e) - 0.012, e), (a + c, front(b) - 0.012, b)], O + "rust_q")
            a, b = sorted((x + side * 0.135, x + side * 0.20)); z0, z1 = cz + 0.80 - 0.26 * max(at) - 0.2, cz + 0.90 - 0.26 * min(at); m = 6
            for i in range(m):
                v0, v1 = z0 + (z1 - z0) * i / m, z0 + (z1 - z0) * (i + 1) / m; e = lambda v: x + side * (0.135 + 0.045 + 0.035 * math.sin(v * 17))
                if v0 > cz - 1.25:
                    q = [(x + side * 0.13, front(v0) - 0.010, v0), (e(v0), front(v0) - 0.010, v0), (e(v1), front(v1) - 0.010, v1), (x + side * 0.13, front(v1) - 0.010, v1)]; p.poly(q if side > 0 else q[::-1], O + "rust_q")
        p.lathe(58.9, cy, [(0.62, cz + R - 0.15), (0.62, cz + R + 0.28), (0.40, cz + R + 0.46), (0.14, cz + R + 0.50)], B + "brass", 22)
    with S.part("boiler, its stove", sun=0, cast=0) as p:
        y = 2.72; p.box(54.3, 63.4, y, 6, -7, -5.30, B + "hz_stove", top=O + "dam_stone", left=B + "hz_st_c", right=B + "hz_st_c", skip="kb"); p.box(54.15, 63.55, y - 0.1, 6, -5.34, -5.16, O + "dam_stone", top=O + "dam_light", skip="kb")
        for i in range(1, 5):                                               # courses of bricks, they stop at the doors
            z = -7 + 0.33 * i; ends = (54.3, 54.94, 57.06, 57.79, 59.91, 60.64, 62.76, 63.4) if z > -6.86 and z < -5.42 else (54.3, 63.4); [p.wire([(a, y - 0.011, z), (b, y - 0.011, z)], 0.16) for a, b in zip(ends[::2], ends[1::2])]
        for _ in range(30):
            a, z = 54.3 + 0.55 * r.randrange(16), -7 + 0.33 * r.randrange(5); p.mark(rect(a, min(63.4, a + 0.52), z + 0.015, min(-5.35, z + 0.315)), y, B + r.choice(("hz_st_b", "hz_st_c", "hz_st_c")), 0.003)
        fires = []                                                          # a fire takes no stains, so it is a part of its own
        for k, x in enumerate((55.1, 57.95, 60.8)):                         # the fire doors
            a, b, c, d = x, x + 1.8, -6.72, -5.56; p.box(a - 0.12, b + 0.12, y - 0.08, y, c - 0.12, d + 0.12, O + "machine_e", skip="k"); f = y - 0.085
            if k != 1:
                e = b if k == 0 else (a + b) / 2; fires.append((rect(a, e, c, d), f, B + "fire_d"))
                for m, hi, lo, n, lift in (("fire", 0.92, 0.42, 5 if k == 0 else 3, 1), ("fire_h", 0.55, 0.20, 4 if k == 0 else 2, 2)):      # tongues of flame, each leans a little
                    w = (e - a - 0.06) / n; L = [(a + 0.03, c + 0.08)]
                    for i in range(n):
                        u = a + 0.03 + w * i; t = hi * (0.72 + 0.28 * math.sin(i * 2.1 + k)); L += [(u + w * 0.10, c + lo), (u + w * 0.42, c + t * 0.78), (u + w * 0.62, c + t), (u + w * 0.74, c + t * 0.62), (u + w * 0.98, c + lo * 0.8)]
                    fires.append((curve(L, 3, False) + [(e - 0.03, c + 0.08)], f - 0.006 * lift, B + m))
                fires.append((rect(a, e, c, c + 0.10), f - 0.018, B + "soot")); [p.box(a + 0.18 + 0.29 * i, a + 0.24 + 0.29 * i, f - 0.05, f - 0.02, c, c + 0.12, O + "machine_e") for i in range(6 if k == 0 else 3)]
            if k == 0:                                                      # its leaf stands open
                put(p, [(a - 0.02, f, c), (a - 0.62, f - 1.0, c), (a - 0.62, f - 1.0, d), (a - 0.02, f, d)], B + "boiler", (1, -1, 0)); put(p, [(a - 0.62, f - 1.0, c), (a - 0.70, f - 0.98, c), (a - 0.70, f - 0.98, d), (a - 0.62, f - 1.0, d)], O + "machine_l", (0, -1, 0)); put(p, [(a - 0.62, f - 1.0, d), (a - 0.70, f - 0.98, d), (a - 0.06, f, d), (a - 0.02, f, d)], O + "machine_l", (0, 0, 1))
            if k >= 1:
                m0 = a if k == 1 else (a + b) / 2; p.box(m0, b, f - 0.10, f, c, d, B + "boiler", right=O + "machine_e", skip="k"); [p.box(m0 + 0.06, b - 0.02, f - 0.13, f - 0.10, q, q + 0.10, O + "machine_e") for q in (c + 0.14, d - 0.24)]
                fires += [(rounded(m0 + 0.18, b - 0.20, q, q + 0.07, 0.03), f - 0.105, B + "fire") for q in (c + 0.42, c + 0.57, c + 0.72)]; p.tube([(m0 + 0.10, f - 0.16, c + 0.45), (m0 + 0.10, f - 0.2, c + 0.72)], 0.035, B + "brass", 7)
    with S.part("boiler, its fires", sun=0, cast=0, clean=1) as p:
        [p.mark(L, d, m) for L, d, m in fires]
    with S.part("boiler, pipes", sun=0, cast=0) as p:
        pipe(p, [(58.9, cy - 0.1, cz + R + 0.4), (58.9, cy - 0.1, -1.95)], 0.17, O + "pipe_red"); y = 3.5
        pipe(p, [(47.9, y, -2.95), (55.9, y, -2.95), (55.9, y, -2.0)], 0.13, O + "pipe", 0.3, [((x, y, -2.95), (1, 0, 0)) for x in (49.4, 51.8, 54.2)]); pipe(p, [(61.9, y, -2.0), (61.9, y, -2.95), (75.2, y, -2.95), (75.2, y, -6)], 0.13, O + "pipe", 0.3, [((x, y, -2.95), (1, 0, 0)) for x in (63.6, 66.0, 68.6, 71.2, 73.8)])
        for x, z in ((53.1, -2.95), (64.8, -2.95)):                         # wheels one turns to let the water go
            p.cyl((x, y - 0.12, z), (x, y - 0.42, z), 0.05, O + "machine_l", 8); p.tube([(x + 0.30 * math.cos(math.tau * i / 18), y - 0.42, z + 0.30 * math.sin(math.tau * i / 18)) for i in range(19)], 0.045, O + "rust", 7, caps=False); [p.tube([(x - 0.28 * math.cos(t), y - 0.42, z - 0.28 * math.sin(t)), (x + 0.28 * math.cos(t), y - 0.42, z + 0.28 * math.sin(t))], 0.025, O + "rust", 6) for t in (0.4, 0.4 + math.pi / 3, 0.4 + 2 * math.pi / 3)]
        x = 63.62; p.box(x - 0.10, x + 0.10, 3.9, 4.1, -4.9, -4.72, B + "brass"); p.box(x - 0.10, x + 0.10, 3.9, 4.1, -3.3, -3.12, B + "brass"); p.box(x - 0.05, x + 0.05, 3.95, 4.05, -4.72, -3.3, B + "glaze"); p.mark(rect(x - 0.045, x + 0.045, -4.72, -3.85), 3.94, O + "amber_e")      # how high the water stands in it
    with S.part("boiler, what lies before it", sun=0, cast=0) as p:
        p.tube([(60.15, 2.3, -6.98), (60.35, 2.62, -5.05)], 0.035, O + "crate_b", 7); p.extrude([(59.98, -7.0), (60.28, -7.0), (60.30, -6.62), (60.16, -6.52), (60.0, -6.62)], "xz", 2.22, 2.28, O + "machine_l", back=False)      # a shovel
        p.lathe(57.5, 2.0, [(0.22, -7.0), (0.30, -6.55)], O + "machine", 16); p.extrude([(57.24, -6.58), (57.30, -6.46), (57.44, -6.42), (57.52, -6.34), (57.66, -6.40), (57.76, -6.58)], "xz", 1.9, 2.1, B + "coal2", back=False)
    with S.part("fire light", sun=0, cast=0, line=0) as p:
        for x, a in ((56.0, 1.30), (61.1, 1.05)):                            # in the air only close to the two open doors, so that the wall behind stays calm
            glow(p, x, -6.12, 2.38, a, 0.86, B + "fire_p", 4); flat(p, [(x - 0.8, 2.5), (x + 0.8, 2.5), (x + 1.9, -1.42), (x - 1.9, -1.42)], -6.994, B + "fire_f")
        flat(p, [(55.2, 2.5), (54.52, 1.60), (49.0, -0.60), (49.0, -1.42), (54.1, -1.42)], -6.995, B + "fire_w")      # past the leaf of the open door a wedge of it falls across the floor, as far as the foot of the slope
    S.figure("steam from the valve", "bathhouse_steam_curl_a", 62.9, 3.3, -3.0, 0.34, dict(deep=B + "puff_a", mid=B + "puff_b"))


def workbench(S):
    """Where steel arms are mended: a bench, a good lamp over it, tools on a board, arms that wait."""
    r = random.Random(52)
    with S.part("repair bench", sun=0, cast=0) as p:
        x0, x1, y = 49.9, 53.6, 3.5; z = -5.92; p.box(x0, x1, y, y + 1.2, z - 0.14, z, O + "crate_b", front=O + "crate", skip="k")
        for x in (x0 + 0.1, x1 - 0.26):
            p.box(x, x + 0.16, y + 0.05, y + 0.2, -7, z - 0.14, O + "crate_s", skip="kb")
        p.box(x0 + 0.3, x0 + 1.5, y + 0.06, y + 0.9, -6.62, z - 0.14, O + "crate_s"); [p.box(x0 + 0.8, x0 + 1.0, y + 0.0, y + 0.06, q, q + 0.05, B + "brass") for q in (-6.28, -6.5)]; p.mark(rect(x0 + 0.34, x0 + 1.46, -6.40, -6.37), y + 0.06, O + "crate_d")
        p.box(x1 - 1.9, x1 - 0.3, y + 0.1, y + 0.9, -7, -6.5, B + "red", top=B + "red_f", right=B + "red_f"); p.box(x1 - 1.2, x1 - 1.0, y + 0.06, y + 0.1, -6.72, -6.64, B + "brass")
        lying_arm(p, 50.9, y + 0.45, z, 0.95); p.box(50.25, 50.55, y + 0.1, y + 0.45, z, z + 0.22, O + "machine_d"); p.box(50.15, 50.65, y + 0.06, y + 0.5, z + 0.22, z + 0.30, O + "machine"); p.box(53.1, 53.3, y + 0.4, y + 0.6, z, z + 0.34, O + "amber_b"); p.box(53.36, 53.5, y + 0.3, y + 0.45, z, z + 0.24, B + "brass")
    with S.part("board with tools", sun=0, cast=0, line=0.8) as p:
        y = 5.9; p.box(49.9, 53.6, y, y + 0.1, -5.55, -3.75, O + "loft_s", skip="k"); T = lambda L: p.mark(L, y, O + "machine_l")
        T([(50.25, -5.2), (50.36, -5.2), (50.36, -4.3), (50.48, -4.12), (50.40, -4.02), (50.32, -4.14), (50.25, -4.02), (50.14, -4.12), (50.25, -4.3)]); T([(50.95, -5.1), (51.04, -5.1), (51.04, -4.32), (51.25, -4.32), (51.25, -4.10), (50.74, -4.10), (50.74, -4.32), (50.95, -4.32)]); T([(51.7, -4.2), (51.85, -4.06), (52.35, -5.0), (52.25, -5.12)]); T([(52.7, -5.1), (52.78, -5.1), (52.78, -4.5), (52.86, -4.4), (52.86, -4.1), (52.62, -4.1), (52.62, -4.4), (52.7, -4.5)]); T([(53.1, -4.9), (53.16, -4.9), (53.3, -4.1), (53.2, -4.1), (53.13, -4.5), (53.06, -4.1), (52.98, -4.1)])
    with S.part("arms that wait", sun=0, cast=0) as p:
        arm(p, 49.3, 3.3, -3.30, 1.0); arm(p, 54.05, 3.4, -3.30, 0.72, True, False); arm(p, 65.7, 3.3, -3.30, 0.92); arm(p, 66.35, 3.3, -3.30, 0.72, False, False)
    with S.part("lamp of the bench", sun=0, cast=0, line=0.85) as p:
        x, d, z = 51.7, 3.7, -3.95; p.box(x - 0.014, x + 0.014, d, d + 0.03, z + 0.4, -2.0, B + "beam", skip="kt"); p.lathe(x, d, [(0.46, z), (0.44, z + 0.05), (0.26, z + 0.22), (0.09, z + 0.32), (0.07, z + 0.46)], B + "enamel", 20, caps=False); p.extrude(circle(x, z - 0.02, 0.13, 14), "xz", d - 0.05, d + 0.02, O + "tube", back=False)
    with S.part("lamp of the bench, light", sun=0, cast=0, line=0) as p:
        glow(p, 51.7, -4.1, 3.3, 1.9, 1.4, O + "glow_hot", 9); p.mark([(51.25, -3.98), (52.15, -3.98), (53.7, -5.9), (49.8, -5.9)], 3.3, B + "beam_w"); p.mark([(51.35, -3.98), (52.05, -3.98), (53.2, -5.9), (50.3, -5.9)], 3.29, B + "beam_w")


def truck(S, x, y, z):
    """A small three wheeled car of the quarter, its bed full of coal sacks. It looks the way out."""
    with S.part("small truck", clean=1) as p:
        W = lambda u: p.extrude(circle(x + u, z + 0.42, 0.42, 20), "xz", y - 0.16, y + 0.12, O + "tyre", back=False, front=O + "tyre_s"); [W(u) for u in (0.9, 4.15)]; [p.extrude(circle(x + u, z + 0.42, 0.20, 14), "xz", y - 0.19, y - 0.16, O + "tyre_p", back=False) for u in (0.9, 4.15)]
        p.box(x, x + 3.15, y, y + 2.0, z + 0.62, z + 0.78, B + "post"); p.box(x, x + 3.15, y - 0.02, y + 0.06, z + 0.78, z + 1.25, O + "wash_b", skip="k"); p.box(x, x + 0.08, y, y + 2.0, z + 0.78, z + 1.25, O + "wash_b"); p.mark(rect(x + 0.06, x + 3.09, z + 1.0, z + 1.04), y - 0.02, O + "wash_bd")
        p.extrude([(x + 3.25, z + 0.5), (x + 4.95, z + 0.5), (x + 5.05, z + 1.1), (x + 4.85, z + 1.28), (x + 4.45, z + 2.2), (x + 3.25, z + 2.2)], "xz", y, y + 1.9, O + "wash_b", side=O + "wash_b", back=False); p.mark([(x + 3.45, z + 1.3), (x + 4.6, z + 1.3), (x + 4.3, z + 2.02), (x + 3.45, z + 2.02)], y, O + "frame"); p.mark([(x + 3.53, z + 1.36), (x + 4.47, z + 1.36), (x + 4.24, z + 1.95), (x + 3.53, z + 1.95)], y - 0.008, B + "dusk_c"); p.mark([(x + 3.7, z + 1.36), (x + 3.95, z + 1.36), (x + 4.15, z + 1.95), (x + 3.9, z + 1.95)], y - 0.014, B + "glaze"); p.box(x + 4.84, x + 5.02, y - 0.05, y + 0.3, z + 0.82, z + 1.05, B + "sheet", front=B + "pane_b", skip="k")
        for a, b, h, e in ((0.15, 1.05, 0.55, 0.16), (0.95, 1.95, 0.5, 0.30), (1.9, 2.95, 0.6, 0.16), (0.6, 1.5, 0.95, 0.46), (1.5, 2.5, 0.92, 0.60)):      # each sack lies a hand behind the next, so that no outline runs through another
            p.extrude(rounded(x + a, x + b, z + 1.0 + (0.35 if h > 0.8 else 0), z + 0.85 + h + (0.05 if h > 0.8 else 0.25), 0.13), "xz", y + e, y + 1.6, O + ("board_d" if h > 0.8 else "board_s"), back=False)


# ================================================================== what one sees in the ground when she runs in the basement: dark, still, never brighter than the edge of the floor
def ash_pit(S):
    """Under the boiler: what falls through the fires. A low arch with an iron grating, in it ash that still glows."""
    r = random.Random(61); y = -1.506; x0, x1, z0, z1 = 56.0, 60.2, -8.95, -7.72; top = lambda e: [(x0 + e + (x1 - x0 - 2 * e) * i / 14, z1 - 0.42 - e * 0.4 + 0.42 * math.sin(math.pi * i / 14) ** 0.6) for i in range(15)]; L = lambda e: [(x1 - e, z0 + e * 0.6), *top(e)[::-1], (x0 + e, z0 + e * 0.6)][::-1]
    with S.part("ash pit", sun=0, cast=0, line=0.8) as p:
        p.mark(L(-0.30), y, B + "arch_r"); M = L(-0.30); N = L(0.0)
        for a, b in zip(top(-0.30)[1:-1:2], top(0.0)[1:-1:2]):
            p.wire([(a[0], y - 0.014, a[1]), (b[0], y - 0.014, b[1])], 0.35)
        p.wire([(u, y - 0.014, v) for u, v in M + M[:1]], 0.5); p.mark(N, y - 0.006, B + "ash_a")
        p.mark([(x0 + 0.06, z0 + 0.05)] + [(x0 + 0.06 + (x1 - x0 - 0.12) * i / 16, z0 + 0.30 + 0.20 * math.sin(math.pi * i / 16) + r.uniform(-0.05, 0.05)) for i in range(17)] + [(x1 - 0.06, z0 + 0.05)], y - 0.012, B + "ash_b")
        p.mark([(x0 + 0.5, z0 + 0.05)] + [(x0 + 0.5 + (x1 - x0 - 1.0) * i / 12, z0 + 0.14 + 0.15 * math.sin(math.pi * i / 12) + r.uniform(-0.03, 0.03)) for i in range(13)] + [(x1 - 0.5, z0 + 0.05)], y - 0.018, B + "ash_c")
        for _ in range(15):                                                 # embers
            x, z, s = r.uniform(x0 + 0.5, x1 - 0.5), r.uniform(z0 + 0.10, z0 + 0.34), r.uniform(0.03, 0.06); p.mark([(x - s, z), (x - s * 0.2, z + s * 0.7), (x + s, z + s * 0.2), (x + s * 0.3, z - s * 0.6)], y - 0.024, B + "ember")
        for i in range(1, 11):                                              # the bars stand before it
            x = x0 + (x1 - x0) * i / 11; (a, b), = within(N, z0, z1 + 1, x, True) or ((z0, z1),); p.box(x - 0.035, x + 0.035, y - 0.11, y - 0.05, a, b, O + "iron_u", skip="ktb")
        p.box(x0, x1, y - 0.13, y - 0.05, z0 + 0.62, z0 + 0.70, O + "iron_u", skip="k"); p.box(x0 - 0.36, x1 + 0.36, y - 0.20, y, z0 - 0.16, z0, O + "dam_stone", top=O + "dam_light", skip="k")
    with S.part("ash pit, its light", sun=0, cast=0, line=0) as p:
        glow(p, (x0 + x1) / 2, z0 + 0.3, y - 0.16, 1.9, 0.62, B + "fire_p", 3)


def hot_pipes(S):
    """The hot water of the bath goes through the old wall: two thick pipes in a channel, a valve that drips."""
    r = random.Random(62); y = -1.506; x0, x1, z0, z1 = 64.3, 69.9, -8.72, -7.62
    with S.part("hot water pipes in the ground", sun=0, cast=0, line=0.85) as p:
        p.mark(rect(x0 - 0.14, x1 + 0.14, z0 - 0.14, z1 + 0.14), y, B + "arch_r"); p.wire([(u, y - 0.014, v) for u, v in rect(x0 - 0.14, x1 + 0.14, z0 - 0.14, z1 + 0.14) + rect(x0 - 0.14, x1 + 0.14, z0 - 0.14, z1 + 0.14)[:1]], 0.45); p.mark(rect(x0, x1, z0, z1), y - 0.006, O + "hole")
        pipe(p, [(x0, y - 0.02, z1 - 0.28), (x1, y - 0.02, z1 - 0.28)], 0.20, O + "pipe_red", 0.2, [((x, y - 0.02, z1 - 0.28), (1, 0, 0)) for x in (65.1, 68.9)]); pipe(p, [(x0, y - 0.02, z0 + 0.26), (x1, y - 0.02, z0 + 0.26)], 0.15, O + "pipe", 0.2, [((x, y - 0.02, z0 + 0.26), (1, 0, 0)) for x in (66.0, 69.3)])
        for a, b, m in ((65.6, 66.7, 0.212), (67.9, 68.6, 0.212)):          # old cloth wound round it
            p.tube([(a, y - 0.02, z1 - 0.28), (b, y - 0.02, z1 - 0.28)], m, O + "dam_stone", 13); [p.wire([(u, y - 0.25, z1 - 0.09), (u + 0.07, y - 0.25, z1 - 0.47)], 0.4) for u in [a + 0.12 + 0.2 * i for i in range(round((b - a - 0.1) / 0.2))]]
        x, z = 67.3, z1 - 0.28; p.box(x - 0.16, x + 0.16, y - 0.27, y, z - 0.24, z + 0.24, O + "pipe", skip="k"); p.cyl((x, y - 0.25, z), (x, y - 0.44, z), 0.045, O + "machine_l", 8); p.tube([(x + 0.25 * math.cos(math.tau * i / 16), y - 0.44, z + 0.25 * math.sin(math.tau * i / 16)) for i in range(17)], 0.036, O + "rust", 7, caps=False); [p.tube([(x - 0.24 * math.cos(t), y - 0.44, z - 0.24 * math.sin(t)), (x + 0.24 * math.cos(t), y - 0.44, z + 0.24 * math.sin(t))], 0.02, O + "rust", 6) for t in (0.3, 0.3 + math.pi / 3, 0.3 + math.tau / 3)]
        run(p, r, x + 0.02, z0, 1.1, 0.16, y - 0.004, O + "dam_wet"); run(p, r, x - 0.05, z0, 0.6, 0.08, y - 0.008, O + "dam_rust")
    S.figure("steam from the pipes in the ground", "bathhouse_steam_curl_a", 67.55, y - 0.42, z1 - 0.10, 0.28, dict(deep=B + "puff_a", mid=B + "puff_a"))


def old_arch(S):
    """Under the yard: an arch that led somewhere once. Somebody has bricked it up, the roots of a tree that is long gone hang over it."""
    r = random.Random(63); y = -1.409; cx, R, zf, zs = 88.2, 1.75, -8.4, -7.1; ring = lambda R: [(cx + R * math.cos(math.pi * i / 18), zs + R * 0.86 * math.sin(math.pi * i / 18)) for i in range(19)]
    with S.part("old arch under the yard", sun=0, cast=0, line=0.85) as p:
        out, inn = [(cx + R + 0.36, zf)] + ring(R + 0.36) + [(cx - R - 0.36, zf)], [(cx + R, zf)] + ring(R) + [(cx - R, zf)]; p.mark(out, y, B + "arch_r"); p.mark(inn, y - 0.006, B + "arch_c"); z, k = zf, 0
        while z < zs + R:                                                   # bricks of three ages, laid badly
            h = 0.24; x = cx - R - 0.3 + 0.26 * (k % 2)
            while x < cx + R:
                q = [(max(a, x + 0.02), min(b, x + 0.50)) for a, b in within(inn, cx - 9, cx + 9, z + h * 0.94)]
                if q and q[0][1] - q[0][0] > 0.1 and r.random() < 0.42 and within(inn, cx - 9, cx + 9, z + 0.02):
                    p.mark(rect(q[0][0], q[0][1], z + 0.02, z + h - 0.02), y - 0.008, B + r.choice(("arch_b", "arch_b", "arch_d" if r.random() < 0.16 else "arch_b")))
                x += 0.52
            [p.wire([(a, y - 0.022, z), (b, y - 0.022, z)], 0.28) for a, b in within(inn, cx - 9, cx + 9, z + 0.001)]; z += h; k += 1
        for a, b in zip(out[1:-1:2], inn[1:-1:2]):
            p.wire([(a[0], y - 0.014, a[1]), (b[0], y - 0.014, b[1])], 0.42)
        p.wire([(u, y - 0.020, v) for u, v in inn], 0.5); p.wire([(u, y - 0.014, v) for u, v in out], 0.5)
        for x, z, L in ((cx - 1.1, -5.22, ((0.05, -0.55), (-0.20, -0.62), (0.06, -0.58), (-0.12, -0.5))), (cx - 0.35, -5.15, ((0.16, -0.45), (0.05, -0.60), (0.22, -0.55), (0.02, -0.72), (0.10, -0.4))), (cx + 0.9, -4.85, ((-0.12, -0.6), (0.10, -0.62), (-0.18, -0.5), (0.04, -0.55))), (cx + 2.3, -4.35, ((0.1, -0.5), (-0.14, -0.7), (0.05, -0.6)))):
            P = [(x, z)]; [P.append((P[-1][0] + a, P[-1][1] + b)) for a, b in L]; P = curve(P, 4, False); n = len(P) - 1; w = lambda i: 0.085 * (1 - i / n) ** 0.8 + 0.008
            p.mark([(a - w(i), b) for i, (a, b) in enumerate(P)] + [(a + w(i), b) for i, (a, b) in reversed(list(enumerate(P)))], y - 0.03, B + "root")
            for i, s in ((n // 3, 1), (n // 2, -1), (2 * n // 3, 1)):       # finer ones branch off
                a, b = P[i]; q = curve([(a, b), (a + 0.16 * s, b - 0.16), (a + 0.24 * s, b - 0.42), (a + 0.36 * s, b - 0.56)], 3, False); p.mark([(u - 0.026 * (1 - j / len(q)), v) for j, (u, v) in enumerate(q)] + [(u + 0.026 * (1 - j / len(q)), v) for j, (u, v) in reversed(list(enumerate(q)))], y - 0.03, B + "root")


def culvert(S):
    """Under the street: a low vault in which the water of the gutters stands, a grille before it."""
    y = -1.406; cx, R, zf, zs = 7.0, 1.7, -2.75, -2.2; ring = lambda R, n=16: [(cx + R * math.cos(math.pi * i / n), zs + R * 0.62 * math.sin(math.pi * i / n)) for i in range(n + 1)]
    with S.part("vault under the street", sun=0, cast=0, line=0.85) as p:
        out, inn = [(cx + R + 0.3, zf)] + ring(R + 0.3) + [(cx - R - 0.3, zf)], [(cx + R, zf)] + ring(R) + [(cx - R, zf)]; p.mark(out, y, B + "arch_r"); [p.wire([(a[0], y - 0.014, a[1]), (b[0], y - 0.014, b[1])], 0.4) for a, b in zip(out[1:-1:2], inn[1:-1:2])]; p.wire([(u, y - 0.014, v) for u, v in out], 0.5)
        p.mark(inn, y - 0.006, B + "cul_d"); p.mark(rect(cx - R, cx + R, zf, zf + 0.34), y - 0.012, B + "cul_w"); [p.mark([(cx + a, zf + b), (cx + a + w * 0.3, zf + b + 0.02), (cx + a + w, zf + b + 0.005), (cx + a + w * 0.6, zf + b - 0.02)], y - 0.018, B + "cul_l") for a, b, w in ((-1.4, 0.27, 0.9), (-0.2, 0.30, 1.2), (0.3, 0.20, 0.8), (-0.9, 0.14, 0.7), (0.7, 0.10, 0.6))]
        for i in range(1, 9):
            x = cx - R + 2 * R * i / 9; (a, b), = within(inn, zf, zs + R, x, True) or ((zf, zs),); p.box(x - 0.03, x + 0.03, y - 0.10, y - 0.04, a, b, O + "iron_u", skip="ktb")
        p.box(cx - R, cx + R, y - 0.12, y - 0.04, zs - 0.02, zs + 0.05, O + "iron_u", skip="k"); p.box(cx - R - 0.36, cx + R + 0.36, y - 0.18, y, zf - 0.15, zf, O + "dam_stone", top=O + "dam_light", skip="k")
