"""The laser cannon, its battery, and what comes out of the other two guns, as exact shapes traced from the approved drawings in
their pixels. See traced.py for the rules.

A part is filled, then shaded, then gets its line; the next part lies on top of it. The line around the whole weapon is taken off
again by plates.py ("rim") and added by lay.py, so that it is equally thick however the weapon is turned.
"""
import math

from traced import INK, bar, bent, moved, oval, rounded

CREAM, CREAM2 = "#eedfc5", "#cdb997"
STEEL, STEEL2, EDGE, WHITE = "#5b606b", "#444955", "#a6a9ab", "#dfe0dc"
DARK, DARK2, GREY = "#343944", "#232732", "#747982"
COIL, COIL2, COIL3 = "#4d8582", "#79b3ab", "#2d5152"
LENS, LENS2 = "#3fa597", "#c4f2e4"
LAMP, LAMP2, OFF = "#f4512f", "#ffd49a", "#2b2e38"
LEATHER, LEATHER2 = "#70503f", "#503629"
LINE = 2.7


def line(points, wide=LINE, closed=False):
    pts = list(points) + ([points[0]] if closed else [])
    out = [(INK, bar(a, b, wide)) for a, b in zip(pts, pts[1:]) if math.dist(a, b) > 0.01]
    return out + [(INK, oval(x, y, wide / 2, wide / 2, 10)) for x, y in pts]


def part(colour, shape, *tones, wide=LINE):
    return [(colour, shape), *tones, *line(shape, wide, True)]


def bolt(x, y, r, colour=GREY):
    return part(colour, oval(x, y, r, r, 20), wide=1.9)


def laser(lamps=0):
    """Pointing right. lamps: how many of the five are lit; the coil glows with them."""
    out = []
    stock = [(243.5, 67), (248, 62.5), (272, 62.5), (352, 78), (352, 118), (324, 118), (278, 142), (271, 151.5), (266, 153.5), (250, 153.5), (247, 150), (247, 87), (243.5, 77)]
    out += part(DARK, stock, (DARK2, [(343, 118), (324, 118), (278, 142), (271, 151.5), (266, 153.5), (250, 153.5), (247, 150), (247, 143), (266, 143), (322, 110), (343, 110)]))
    hole = [(267, 90), (271.5, 86), (273.5, 80.5), (321, 89.5), (321, 104.5), (271.5, 129.5), (267, 126)]
    out += [(None, hole)] + line(hole, LINE, True) + bolt(257.5, 76, 4.0)

    # the two rails, and what holds the lens between them
    out += part(STEEL2, [(560, 92.5), (640, 92.5), (640, 110.5), (560, 110.5)])
    up = [(530, 64.5), (889, 64.5), (909.5, 80.5), (901.5, 89), (646, 89), (636, 93), (530, 93)]
    out += part(STEEL, up, (EDGE, [(530, 64.5), (889, 64.5), (893, 67.6), (882, 70), (530, 70)]), (STEEL2, [(530, 84.6), (898, 84.6), (901.5, 89), (646, 89), (636, 93), (530, 93)]),
                (WHITE, [(880, 65), (889, 65), (909.5, 80.5), (897.5, 80.5)]), (EDGE, [(897.5, 80.5), (909.5, 80.5), (901.5, 89)]))
    low = [(530, 110.5), (636, 110.5), (645, 118.5), (901.5, 118.5), (909.5, 126.5), (889, 141.5), (530, 141.5)]
    out += part(STEEL, low, (EDGE, [(645, 118.5), (901.5, 118.5), (904, 121), (896, 124), (650, 124)]), (STEEL2, [(530, 136), (886, 136), (893, 138.6), (889, 141.5), (530, 141.5)]),
                (WHITE, [(897.5, 126.5), (909.5, 126.5), (889, 141.5), (879, 138.5)]), (EDGE, [(901.5, 118.5), (909.5, 126.5), (897.5, 126.5)]))
    out += part(DARK2, [(664, 98), (690, 89), (650, 89)]) + part(DARK2, [(664, 110), (688, 118.5), (650, 118.5)])
    out += part(DARK, [(637.5, 95.5), (645, 88.5), (663.5, 88.5), (670.5, 97), (670.5, 110.5), (663.5, 118.5), (645, 118.5), (637.5, 111)],
                (DARK2, [(637.5, 107), (670.5, 107), (670.5, 110.5), (663.5, 118.5), (645, 118.5), (637.5, 111)]))
    out += part(LENS, oval(657.5, 103.5, 6.6, 12.2), (LENS2, oval(656.3, 99.5, 3.0, 5.4) if lamps < 5 else oval(657.5, 103.5, 5.0, 10.2)), wide=2.2)

    # under them the coil in its brackets, and the grip for her other hand
    out += part(DARK, [(642, 141.5), (678.5, 141.5), (678.5, 150), (659, 170.5), (656.5, 179), (651, 181.5), (642, 181.5)]) + bolt(662, 152, 4.6)
    hot = lamps >= 5
    a, b, c = (COIL2, "#c9f3e6", COIL) if hot else (COIL, COIL2, COIL3)
    ring = [(541, 142), (644, 142), (650.5, 160), (650.5, 180), (643, 200.5), (541, 200.5), (535, 190), (535, 152)]
    out += [(a, ring), (b, [(536.5, 149), (646.5, 149), (650.5, 160), (535, 160)]), (c, [(535, 182), (650.2, 182), (643, 200.5), (541, 200.5), (535, 190)])]
    for x in (551.5, 566, 581.5, 597.5, 614, 630.5):
        out += line([(x, 142), (x, 200.5)], 2.4)
    out += line(ring, closed=True)
    hold = [(496, 126), (590, 126), (590, 141.5), (537, 141.5), (537, 202), (519, 202), (508.5, 187.5), (499, 187.5), (496, 170)]
    out += part(STEEL2, hold, (DARK, [(537, 184), (537, 202), (519, 202), (508.5, 187.5), (499, 187.5), (499, 168), (507, 168), (512, 184)]), (DARK, [(496, 126), (590, 126), (590, 133), (496, 133)]))
    out += bolt(523, 147, 5.2) + bolt(521.5, 171.5, 5.2)
    fore = [(683.5, 141.5), (725, 141.5), (725, 151.5), (715.5, 160.5), (715, 169), (719.5, 174), (719.5, 236), (713.5, 244.5), (694.5, 244.5), (688.5, 236), (688.5, 174), (693, 169), (692.5, 160.5), (683.5, 152)]
    out += part(DARK, fore, (DARK2, [(683.5, 152), (725, 151.5), (715.5, 160.5), (715, 169), (693, 169), (692.5, 160.5)]), (DARK2, [(688.5, 235), (719.5, 235), (713.5, 244.5), (694.5, 244.5)]),
                (DARK2, [(709, 172), (718, 172), (719.5, 174), (719.5, 236), (709, 236)]))

    # the grip with the trigger
    grip = [(372, 146), (456, 144), (472, 167), (466, 169.5), (460, 181), (455, 185), (419.5, 185), (414, 187), (398.5, 223), (402, 232.5), (399, 239), (362, 237), (357, 230), (359.5, 221),
            (387, 175), (388.5, 164), (384, 156), (376, 151)]
    out += part(DARK, grip, (DARK2, [(414, 187), (398.5, 223), (402, 232.5), (399, 239), (362, 237), (357.5, 231), (389, 231), (394, 214), (408, 182), (419.5, 185)]), (DARK2, [(376, 146), (456, 144), (462, 153), (378, 153)]))
    hole = [(422, 156), (452.5, 156), (455, 160), (454, 172.5), (449.5, 178.5), (426, 178.5), (422, 174)]
    out += [(None, hole)] + line(hole, LINE, True) + part(GREY, [(425.5, 154), (435, 154), (434, 163), (437.5, 176), (430.5, 172), (426.5, 163)], wide=2.0)

    # the body
    shell = [(342, 86.5), (362, 65.5), (385, 65.5), (408, 50.5), (490, 50.5), (498.5, 58), (541.5, 58), (581.5, 83.5), (581.5, 126.5), (499, 126.5), (499, 168), (471, 168), (456.5, 145.5), (397, 145.5), (395, 150), (358, 150), (342, 133)]
    chip = lambda *p: (STEEL2, list(p))
    out += part(CREAM, shell,
                (CREAM2, [(342, 126), (351, 141), (395.5, 141), (395.5, 150), (358, 150), (342, 133)]), (CREAM2, [(395.5, 136.5), (462, 136.5), (469, 147.5), (469, 164.5), (456.5, 145.5), (395.5, 145.5)]),
                (CREAM2, [(469, 126.5), (499, 126.5), (499, 135), (469, 135)]), (CREAM2, [(469, 160), (499, 160), (499, 168), (469, 168)]),
                (CREAM2, [(470, 115.5), (581.5, 115.5), (581.5, 126.5), (469, 126.5), (460, 118.5)]), (CREAM2, [(482, 50.5), (490, 50.5), (498.5, 58), (492, 58)]),
                ("#fbf3e2", [(362, 66.5), (384, 66.5), (384, 69.5), (363, 69.5), (346.5, 86), (343, 86.5)]), ("#fbf3e2", [(404, 73), (560, 73), (560, 76.5), (406, 76.5)]),
                chip((342, 87), (352, 85), (346.5, 91), (345, 97), (342, 98)), chip((388, 65.5), (394, 65.5), (391, 72), (389, 76)), chip((395.5, 109), (400, 113), (399, 118), (395.5, 118)),
                chip((395.5, 137), (399, 141), (407, 145.5), (395.5, 145.5)), chip((416, 50.5), (424, 50.5), (420, 55)), chip((573, 126.5), (578, 119), (581.5, 112), (581.5, 126.5)), chip((547, 73), (560, 73), (556, 67.4)))
    out += line([(345, 85), (395.5, 85)], 2.4) + line([(395.5, 82), (395.5, 150)], 2.4) + line([(395.5, 82), (404, 72.5), (560, 72.5)], 2.4) + line([(385, 65.5), (404, 65), (411, 60), (498.5, 58.5)], 2.0)
    out += line([(404, 72.5), (418, 51.5)], 2.0) + line([(395.5, 115.5), (455.5, 115.5), (469, 126.5), (499, 126.5)], 2.4) + line([(469, 126.5), (469, 166)], 2.4) + line(shell, closed=True)

    # where the cable goes in, and the lamps
    out += part(STEEL2, oval(363, 125, 15.0, 16.0)) + part(GREY, [(348, 119), (363, 115.5), (369.5, 122), (369, 130), (362, 135.5), (352, 137.5)], (STEEL2, [(352, 137.5), (350.5, 131), (369, 127.5), (369, 130), (362, 135.5)]), wide=2.2)
    for i in range(5):
        x, y = 438 + 22.1 * i, 93.5
        out += [(INK, oval(x, y, 9.3, 9.3))] + ([(LAMP, oval(x, y, 7.3, 7.3)), (LAMP2, oval(x - 1.4, y - 1.6, 3.4, 3.4))] if i < lamps else [(OFF, oval(x, y, 7.0, 7.0))])
    return out


def battery():
    """The box at her hip. It hangs from her sash by two strips of leather; the origin is where they meet."""
    out = []
    for a, b in (((-9, -2), (-47, 60)), ((9, -2), (47, 60))):
        side = [bar(a, b, 17)]
        out += part(LEATHER, side[0], (LEATHER2, bar((a[0] + 5, a[1]), (b[0] + 5, b[1]), 6)))
    box = [(-68, 78), (-52, 58), (52, 58), (68, 78), (68, 176), (62, 183), (-62, 183), (-68, 176)]
    out += part(CREAM, box, (CREAM2, [(-68, 160), (68, 160), (68, 176), (62, 183), (-62, 183), (-68, 176)]), (CREAM2, [(46, 80), (68, 80), (68, 176), (46, 176)]),
                ("#fbf3e2", [(-52, 60), (52, 60), (54, 64), (-54, 64)]))
    out += line([(-68, 86), (68, 86)], 2.4)
    for x, y, u, v in ((-1, 0, 1, 1), (1, 0, -1, 1), (-1, 1, 1, -1), (1, 1, -1, -1)):
        cx, cy = 70 * x, 74 if y == 0 else 185
        out += part(DARK, [(cx, cy), (cx + 26 * u, cy), (cx + 26 * u, cy + 13 * v), (cx + 14 * u, cy + 26 * v), (cx, cy + 26 * v)])
    out += part(STEEL2, rounded(-19, 77, 9, 99, 3)) + [(INK, oval(34, 122, 11.5, 11.5)), (LAMP, oval(34, 122, 9, 9)), (LAMP2, oval(32, 119.5, 4, 4))]
    return out


def magazine():
    """Of the red SMG, 600 pixels to a cell: a cream stick, slightly bent, a dark plate under it. The origin is where a fist holds it."""
    lean = lambda y: 0.0009 * (y + 62) ** 2 - 2 - 0.20 * y                          # its middle, from the mouth (-118) down to the plate (58)
    ys = [-112 + 17 * i for i in range(11)]
    side = lambda a, b: [(lean(y) + a, y) for y in ys] + [(lean(y) + b, y) for y in ys[::-1]]
    out = part(DARK, [(lean(-124) - 14, -126), (lean(-124) + 12, -122), (lean(-112) + 20, -108), (lean(-112) - 20, -112)], ("#f3b84f", [(lean(-124) - 9, -124), (lean(-124) + 9, -120), (lean(-114) + 12, -112), (lean(-114) - 10, -114)]))
    out += part("#f2e4cb", side(-23, 23), ("#c9b799", side(12, 23)), ("#fbf3e2", side(-23, -17)))
    out += line([(lean(y) - 6, y) for y in ys[1:8]], 2.2)
    return out + part(DARK, [(lean(58) - 29, 54), (lean(58) + 27, 62), (lean(74) + 26, 78), (lean(74) - 31, 70)], (DARK2, [(lean(70) - 30, 64), (lean(70) + 26, 72), (lean(74) + 26, 78), (lean(74) - 31, 70)]))


def shell():
    """Of the double-barrel, 600 pixels to a cell, standing on its brass."""
    out = part("#c0463c", [(-27, -52), (27, -52), (27, 24), (-27, 24)], ("#7c302b", [(11, -52), (27, -52), (27, 24), (11, 24)]), ("#e2796c", [(-19, -46), (-11, -46), (-11, 20), (-19, 20)]))
    out += line([(-27, -41), (27, -41)], 2.2)
    return out + part("#d9a441", [(-30, 22), (30, 22), (30, 50), (-30, 50)], ("#8f6426", [(12, 22), (30, 22), (30, 50), (12, 50)]), ("#f7dd92", [(-22, 26), (-12, 26), (-12, 46), (-22, 46)]))


def shells():
    """Two of them between her fingers. The origin is where her fist closes round the brass."""
    one = lambda x, turn: bent(moved(shell(), 1, (x, -44)), turn, (x, 0))
    return one(32, 9) + one(-30, -3)


def casing():
    """Of the red SMG, 600 pixels to a cell, lying. Dark copper: whatever lies there as yellow as gold would be gold."""
    return part("#95563a", [(-34, -13), (22, -13), (27, -9), (34, -9), (34, 9), (27, 9), (22, 13), (-34, 13)], ("#5a3226", [(-34, 4), (34, 4), (34, 9), (27, 9), (22, 13), (-34, 13)]), ("#c98f6c", [(-28, -9), (14, -9), (14, -4), (-28, -4)])) + line([(-24, -13), (-24, 13)], 2.2)


SHAPES = {"magazine": magazine, "shell": shell, "shells": shells, "round": shell, "casing": casing, **{"laser" + (f"_{n}" if n else ""): (lambda n=n: laser(n)) for n in range(6)}, "battery": battery}
