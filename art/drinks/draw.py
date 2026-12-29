"""Nagi's fifteen glasses. Each is one picture with an ink line around it, as the weapons are.

  python3 art/drinks/draw.py            writes game/art/drinks/<id>.png, <id>_small.png, <id>_tray.png and drinks.json
  python3 art/drinks/draw.py hops sake  only these

The large one is for the card. The small one, with fewer things on it and a stronger line, is for the corner of the picture. They all have the same scale, and
every one stands on the same line. The light comes from the upper right. The third is a few flat shapes, for Nagi's tray: there a glass is some twelve pixels high.
drinks.json has the same shapes as numbers, and the colours.
"""
import json
import math
import os
import sys

import cv2
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from cel import INK, SIDE, Picture, Turned, affinity, arc, blob, box, flat, oval, ribbon, rod, rounded, smooth, unary_union  # noqa: E402

OUT = f"{os.path.dirname(os.path.dirname(HERE))}/game/art/drinks"
FOOT = (168, 312)                                      # where they stand, and the middle of each picture
SMALL = 96
TRAY = (48, 64, 54)                                    # the tiny one for the tray: how wide and high its picture is, and how high the glass in it. Its foot stands 4 over the lower edge

WHITE = "#ffffff"
CREAM = ("#fbf0dc", "#dcc6a4")
STEEL = ("#8b97a3", "#565f6d", "#d5dde3")
DARK = ("#4a5262", "#2c3240", "#78839a")
# a glass is never quite white: it has a little of the mood in it. In the light, in shadow, inside
GLASS = {"BOLD": ("#fbeedb", "#d9bf9f", "#ecd8bc"), "COOL": ("#e6f3fa", "#a9c6db", "#cbdfec"), "STRANGE": ("#fbe8f0", "#d9b3c7", "#edd0de")}
# a drink: in the light, in shadow, its surface
ORANGE = ("#ff8f3d", "#d65f29", "#ffc286")
AMBER = ("#fba94a", "#dd7a2c", "#ffd08a")
RUST = ("#d9572a", "#a23a1d", "#f58b52")
COFFEE = ("#6a3a26", "#45241a", "#b36a3c")
ICE = ("#8fd3ff", "#4f9ddb", "#d2f0ff")
DEEP = ("#4a94d8", "#2c66a8", "#8fd3ff")
PINK = ("#ff77b7", "#d1468c", "#ffbfdd")
PLUM = ("#a63d82", "#742a60", "#e07ab6")


def vessel(p, t, mood, low, level, drink, wall=5.0):
    """A glass from the lathe and what is in it: the wall, the inside, the drink up to its level, one shadow on the left, one light on the right."""
    light, shade, inside = GLASS[mood]
    body = t.shape()
    p.part(body, light)
    p.on(t.front(t.top, t.foot, -1, -.60), shade, body)
    room = t.thinner(wall)
    p.on(room.shape(t.top, low), inside, body)
    p.on(room.front(t.top, low, -1, -.50), shade, body)
    if level:
        full = room.shape(level, low)
        p.on(full, drink[0])
        p.on(room.front(level, low, -1, -.36), drink[1], full)
        p.on(room.ring(level), drink[2])
    return body


def shines(p, t, a, b, u=.56, v=.74):
    """The light on a glass: a broad stripe with slanting ends, and a thin one beside it."""
    w = (v - u) * .30
    for a, b, u, v in ((a, b, u, v), (a + (b - a) * .08, a + (b - a) * .60, u - w * 2.2, u - w * 1.2))[:1 if p.small else 2]:
        slant = -9 / .18
        p.on(t.front(a - slant * (u + v) / 2, b - slant * (u + v) / 2, u, v, slant), WHITE)


def mouth(p, t):
    """The line of the rim that is nearest."""
    p.line(t.rim(t.top), .9)


def cube(p, x, y, s, lean, colour=("#ffffff", "#cfe9fa", "#a5d2f0")):
    """A piece of ice."""
    a = [(-s, -s * .8), (s * .2, -s * 1.15), (s, -s * .55), (s * .95, s * .75), (-s * .15, s * 1.15), (-s, s * .6)]
    turn = lambda q: affinity.translate(affinity.rotate(q, lean, (0, 0)), x, y)
    p.part(turn(flat(*a)), colour[1], 2.0 if not p.small else 4.0)
    p.on(turn(flat(a[0], a[1], a[2], (-s * .1, -s * .3))), colour[0])
    p.on(turn(flat(a[0], (-s * .1, -s * .3), a[4], a[5])), colour[2])


def straw(p, points, w, colours, bands, window, out=True):
    """A straw along these points, with stripes round it, as far as it is seen in this window. out: it is outside of the glass there."""
    line = rod(points, w, "flat").intersection(window)
    if out:
        p.part(line, colours[0])
    else:
        p.seen(rod(points, w, "flat"), colours[0], window)
    if not p.small:
        c = np.array(points, float)
        far = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(c, axis=0).T))])
        for s in np.arange(bands * .5, far[-1], bands):
            q = [np.array([np.interp(s + o, far, c[:, i]) for i in (0, 1)]) for o in (-1, 0, 1)]
            d = (q[2] - q[0]) / max(np.hypot(*(q[2] - q[0])), 1e-6)
            nrm = np.array([-d[1], d[0]]) * w
            h = d * bands * .23
            sk = d * w * .45
            p.on(flat(q[1] - nrm - h - sk, q[1] + nrm - h + sk, q[1] + nrm + h + sk, q[1] - nrm + h - sk), colours[1], line)
    return line


# ------------------------------------------------------------------ BOLD
def pinwheel(p):
    """The drink turns in its glass, and a paper wheel turns on top."""
    t = Turned(134, [(142, 54), (162, 48), (190, 39), (222, 48), (246, 50), (270, 36), (281, 13, 1), (291, 12), (296, 40, 1), (303, 42)])
    vessel(p, t, "BOLD", 270, 166, ORANGE)
    room = t.thinner(5)
    full = room.shape(166, 270)
    for y, w in ((174, 12), (212, 14), (246, 12)):
        p.on(room.front(y, y + w, -1, 1, 15), ORANGE[2], full)
        p.on(room.front(y, y + w, -1, -.36, 15), ORANGE[0], full)
    p.on(room.ring(166), ORANGE[2])
    stick = rod([(146, 194), (198, 82)], 9)
    p.seen(stick, CREAM[0], room.shape(142, 168))
    p.part(stick.intersection(t.opening()), CREAM[0])
    shines(p, t, 176, 264, .60, .78)
    mouth(p, t)
    x, y, r = 198, 84, 72
    for i in range(4):
        with p.turned(i * 90 + 39, (x, y)):
            sail = blob((x, y, 1), (x + 8, y - r * .55), (x - 2, y - r, 1), (x + r * .44, y - r * .84), (x + r * .72, y - r * .52, 1), (x + r * .42, y - r * .16))
            p.part(sail, ORANGE[0])
            p.on(blob((x, y, 1), (x + r * .42, y - r * .16), (x + r * .72, y - r * .52, 1), (x + r * .40, y - r * .36)), ORANGE[1], sail)
            p.part(blob((x, y, 1), (x + 8, y - r * .55), (x - 2, y - r, 1), (x + r * .28, y - r * .62)), CREAM[0], p.inner * .8)
    p.part(oval(x, y, 8), CREAM[0])


def hops(p):
    """A mug of beer. Its foam has ears."""
    t = Turned(142, [(152, 62), (290, 60, 1), (303, 57)])
    light, shade, _ = GLASS["BOLD"]
    ring = blob((200, 178), (250, 176), (266, 196), (264, 246), (248, 268), (198, 270)).difference(blob((200, 197), (238, 196), (247, 206), (245, 238), (236, 249), (200, 251)))
    p.part(ring, light)
    p.on(ring.difference(affinity.translate(ring, 5, -9)), shade, ring)
    body = vessel(p, t, "BOLD", 284, 156, AMBER, 6)
    room = t.thinner(6)
    for u in (-.62, -.02, .56):                        # the flutes of the mug
        p.on(rounded(room.front(196, 274, u - .20, u + .20), 6), AMBER[2] if u > -.3 else AMBER[0], body)
    p.on(t.front(290, 304, -1, 1), light, body)
    p.on(t.front(290, 304, -1, -.5), shade, body)
    # foam: over the rim, down the left side, a round head, two ears
    ears = [blob((106, 104), (90, 66), (88, 34), (100, 18), (114, 32), (122, 66), (130, 100)), blob((148, 100), (158, 62), (176, 34), (196, 32), (196, 50), (184, 78), (172, 108))]
    head = blob((74, 156), (72, 138), (84, 122), (98, 102), (124, 89), (152, 89), (176, 101), (190, 120), (207, 134), (212, 154), (204, 172), (188, 176), (176, 167), (160, 177), (140, 175), (126, 171), (117, 188), (110, 207), (97, 206), (92, 186), (82, 176))
    p.part(unary_union([head] + ears), CREAM[0])
    p.on(head.difference(affinity.translate(head, 12, -9)), CREAM[1])
    for e in ears:
        p.on(affinity.translate(affinity.scale(e, .42, .64), 0, 3), ORANGE[2])
    if p.small:
        p.on(oval(120, 130, 8, 10), INK)
        p.on(oval(164, 130, 8, 10), INK)
        return
    p.on(oval(122, 129, 5, 7.5), INK)
    p.on(oval(162, 129, 5, 7.5), INK)
    p.on(blob((136, 138), (148, 138), (142, 145)), ORANGE[1])
    for x, y, r in ((192, 150, 6), (178, 156, 3.5), (100, 158, 4)):
        p.on(oval(x, y, r).difference(oval(x + 1.5, y - 2, r)), CREAM[1])


def express(p):
    """A small coffee on wheels, under steam."""
    t = Turned(186, [(140, 72), (176, 66), (208, 52), (226, 36, 1), (232, 36)], .17)
    steam = unary_union([oval(a, b, r, r * .86) for a, b, r in ((150, 106, 25), (112, 82, 28), (66, 66, 31))]
                        + [oval(134, 118, 14, 12), oval(88, 92, 18, 14), oval(36, 74, 17, 14), oval(94, 60, 17, 14)])
    p.part(steam, CREAM[0])
    p.on(steam.difference(affinity.translate(steam, 7, -10)), CREAM[1])
    p.part(blob((126, 156), (92, 152), (76, 170), (86, 194), (118, 208), (140, 206)).difference(blob((124, 170), (102, 167), (94, 176), (100, 188), (118, 194), (134, 192))), ORANGE[1])
    # what it runs on, with a plough in front
    frame = flat((92, 236), (270, 236), (302, 294), (260, 294), (254, 256), (92, 256))
    p.part(frame, DARK[2])
    p.on(flat((92, 246), (262, 246), (262, 294), (254, 256), (92, 256)), DARK[0], frame)
    if not p.small:
        for q in ((279, 254, 271, 293), (287, 268, 284, 293)):
            p.line([q[:2], q[2:]], .9)
    body = t.shape()
    p.part(body, ORANGE[0])
    p.on(t.front(140, 233, -1, -.38), ORANGE[1], body)
    p.on(t.front(170, 184, -1, 1), CREAM[0], body)
    p.on(t.front(170, 184, -1, -.38), CREAM[1], body)
    coffee = t.ring(140, 5)
    p.on(coffee, COFFEE[1])
    p.on(affinity.translate(coffee, 0, 5), COFFEE[2], coffee)
    mouth(p, t)
    shines(p, t, 156, 212, .54, .72)
    r, y = 31, FOOT[1] - 31
    for x in (124, 204):
        p.part(oval(x, y, r), STEEL[0])
        p.on(oval(x, y, r).difference(oval(x + 6, y - 6, r)), STEEL[1])
        p.on(oval(x, y, r - 8), CREAM[0])
        for a in range(20, 200, 45) if not p.small else ():
            c, s = math.cos(math.radians(a)) * 23, math.sin(math.radians(a)) * 23
            p.line([(x - c, y - s), (x + c, y + s)])
        p.line(arc(x, y, 23, 23, 0, 360), .9)
    p.part(rod([(124, y + 10), (204, y + 10)], 8), ORANGE[0])
    for x in (124, 204):
        p.on(oval(x, y + 10, 2.4), INK)


def nospill(p):
    """It leans as far as it can, brim full, and one drop holds on."""
    lean, about = 23, (150, 306)
    t = Turned(104, [(92, 92), (194, 6), (206, 5), (292, 5, 1), (299, 46, 1), (304, 48)], .17)
    body = t.shape()
    light, shade, inside = GLASS["BOLD"]
    with p.turned(lean, about):
        p.part(body, light)
        p.on(t.front(92, 306, -1, -.55), shade, body)
        p.on(t.front(288, 306, -1, -.3), shade, body)
    room = affinity.rotate(t.thinner(6).shape(92, 190), lean, about)
    p.on(affinity.rotate(t.thinner(3).ring(92), lean, about), inside)
    # the drink is level, whatever the glass does
    edge = np.array(affinity.rotate(oval(104, 92, 90, 90 * .17), lean, about).exterior.coords)
    x, y = edge[edge[:, 0].argmax()]
    full = room.intersection(box(0, y, SIDE, SIDE))
    left = full.bounds[0]
    p.on(full, ORANGE[0])
    p.on(full.difference(affinity.translate(full, 26, -10)), ORANGE[1])
    p.on(oval((left + x) / 2, y, (x - left) / 2, 9), ORANGE[2])
    p.line(arc((left + x) / 2, y, (x - left) / 2, 9, 0, 180), .8)
    with p.turned(lean, about):
        p.line(t.rim(92, -1, .97), .9)
        shines(p, t, 116, 168, .52, .72)
        p.on(rod([(105.5, 214), (105.5, 280)], 2.6), WHITE)
    # an orange berry on a pick lies over the rim
    p.part(rod([(146, 85), (258, 47)], 5), CREAM[0])
    berry = oval(202, 66, 21)
    p.part(berry, AMBER[0])
    p.on(berry.difference(affinity.translate(berry, 6, -6)), AMBER[1])
    p.on(oval(209, 58, 5), WHITE)
    p.part(blob((x - 7, y - 3), (x, y - 7), (x + 6, y), (x + 7, y + 12), (x + 13, y + 25), (x + 10, y + 37), (x + 1, y + 40), (x - 7, y + 33), (x - 6, y + 22), (x - 3, y + 11)), ORANGE[0])
    p.on(oval(x + 7, y + 27, 2.6, 5), WHITE)


def onme(p):
    """One is put down hard, and there is some for everybody."""
    for x, by in ((40, 17), (296, -17)):
        t = Turned(x, [(232, 32), (302, 25, 1), (306, 25)])
        with p.turned(by, (x + (20 if by > 0 else -20), 308)):
            vessel(p, t, "BOLD", 292, 250, ORANGE, 5)
            shines(p, t, 256, 290, .34, .60)
    t = Turned(168, [(180, 57), (290, 49, 1), (303, 47)])
    # what jumps out of it goes to the small ones
    jets = [ribbon(smooth([(146, 190), (132, 130), (106, 84), (78, 92), (66, 150), (64, 236)], n=12), [30, 24, 20, 17, 13, 11]),
            ribbon(smooth([(190, 190), (204, 130), (230, 84), (258, 92), (270, 150), (272, 236)], n=12), [30, 24, 20, 17, 13, 11])]
    spout = blob((126, 186), (140, 150), (152, 122), (158, 84), (168, 70), (178, 84), (184, 122), (196, 150), (210, 186))
    jump = rounded(unary_union(jets + [spout]), 5)
    p.part(jump, ORANGE[0])
    p.on(jump.difference(affinity.translate(jump, 5, -5)), ORANGE[1])
    p.on(ribbon(smooth([(171, 86), (175, 120), (182, 150)], n=12), [4, 7, 3]), ORANGE[2])
    p.on(ribbon(smooth([(222, 92), (238, 82), (254, 90)], n=12), [2, 5, 2]), ORANGE[2])
    p.on(ribbon(smooth([(120, 100), (106, 82), (92, 80)], n=12), [2, 5, 2]), ORANGE[2])
    for x, y, r in ((168, 40, 10), (128, 52, 8), (208, 52, 8)):
        p.part(oval(x, y, r, r * 1.15), ORANGE[0])
    for x, by in ((40, 17), (296, -17)):                # it falls into them, behind the near side of their rims
        s = Turned(x, [(232, 32), (302, 25, 1), (306, 25)])
        with p.turned(by, (x + (20 if by > 0 else -20), 308)):
            p.on(s.shape(233, 256).difference(s.ring(232)), GLASS["BOLD"][0])
            p.on(s.front(233, 256, -1, -.56), GLASS["BOLD"][1])
            p.on(s.thinner(5).front(250, 264, -1, 1), ORANGE[0])
            p.on(s.thinner(5).front(250, 264, -1, -.36), ORANGE[1])
            mouth(p, s)
    vessel(p, t, "BOLD", 280, 184, ORANGE, 6)
    p.on(jump, ORANGE[0], t.ring(180, 5))
    p.on(jump.difference(affinity.translate(jump, 5, -5)), ORANGE[1], t.ring(180, 5))
    shines(p, t, 198, 282, .54, .72)
    mouth(p, t)


# ------------------------------------------------------------------ COOL
def barrel(p):
    """A little barrel on its side, loaded."""
    t = Turned(0, [(-116, 54), (-58, 73), (0, 79), (58, 73), (116, 54)], .26)
    lay = lambda g: affinity.translate(affinity.rotate(g, 90, (0, 0)), 162, 231)          # its lid looks to the right
    whole = lay(t.shape())
    p.part(whole, ICE[0])
    p.on(lay(t.front(-116, 116, .30, 1)), ICE[1], whole)
    p.on(lay(t.front(-116, 116, -.70, -.46)), ICE[2], whole)
    for u in (-.92, -.70, -.28, .12, .52, .80) if not p.small else (-.28, .30):
        p.line([lay(oval(*t.at(u, y), 1)).centroid.coords[0] for y in np.linspace(-115, 115, 40)], .8, INK, whole)
    for y in (-92, -34, 40, 98):
        ring = [lay(t.front(y - 7, y + 7, *q)).intersection(whole) for q in ((-1, 1), (.30, 1), (-.70, -.46))]
        p.part(ring[0], DARK[0], p.inner * .8)
        p.on(ring[1], DARK[1])
        p.on(ring[2], STEEL[0])
    lid = lay(t.ring(-116))
    p.part(lid, STEEL[0], p.inner * .8)
    p.on(affinity.scale(lid, .78, .84), ICE[2])
    p.on(affinity.scale(lid, .78, .84).difference(affinity.translate(affinity.scale(lid, .78, .84), 2, -14)), ICE[0])
    # what is loaded stands in the hole on top
    c = Turned(150, [(146, 34), (162, 34)])
    p.part(c.shape(), DARK[0])
    p.on(c.front(146, 162, -1, -.4), DARK[1])
    p.on(c.ring(146, 4), INK)
    straw(p, smooth([(158, 150), (190, 76), (200, 60), (218, 52), (250, 48)], n=10), 11, (CREAM[0], ICE[1]), 17, c.opening())
    for x, by in ((133, -16), (158, 3)):
        with p.turned(by, (x, 150)):
            shell(p, x, 112, affinity.rotate(c.opening(), -by, (x, 150)))
    mouth(p, c)


def shell(p, x, y, window):
    """A shell for the double-barrel, brass up: paper and brass."""
    p.part(box(x - 12, y, x + 12, y + 60).intersection(window), DEEP[0])
    p.on(box(x - 12, y, x - 4, y + 60), DEEP[1], window)
    p.on(box(x + 3, y, x + 7, y + 60), ICE[2], window)
    p.part(rounded(box(x - 14, y - 16, x + 14, y + 4), 2), "#c9a45a")
    p.on(rounded(box(x - 14, y - 16, x - 3, y + 4), 2), "#93713a")


def chaser(p):
    """A small strong one and a long cold one, with a blade in it to stir."""
    t = Turned(206, [(94, 50), (288, 44, 1), (303, 43)])
    vessel(p, t, "COOL", 284, 124, ICE, 6)
    room = t.thinner(6)
    at, lean = (208, 176), 21
    x, y = at
    turn = lambda g: affinity.rotate(g, lean, at)
    blade = turn(flat((x - 6, y - 110), (x + 6, y - 110), (x + 6, y + 80), (x - 6, y + 94)))
    p.seen(blade, "#dcecf5", room.shape(94, 284))
    p.on(turn(box(x - 6, y - 110, x - 1.5, y + 90)), STEEL[0], blade.intersection(room.shape(94, 284)))
    for a, b, s, by in ((182, 142, 17, 12), (230, 168, 16, -14), (186, 184, 16, 30)) if not p.small else ((184, 150, 20, 12), (226, 186, 19, -14)):
        cube(p, a, b, s, by)
    up = t.opening()
    p.part(blade.intersection(up), "#eef4f7")
    p.on(turn(box(x - 6, y - 110, x - 1.5, y)), STEEL[0], blade.intersection(up))
    with p.turned(lean, at):
        p.part(rounded(box(x - 8, y - 158, x + 8, y - 104), 3), DARK[0])
        p.on(rounded(box(x - 8, y - 158, x - 3, y - 104), 2), DARK[1])
        for i in range(3) if not p.small else ():
            p.on(flat((x, y - 153 + i * 15), (x + 5, y - 146 + i * 15), (x, y - 139 + i * 15), (x - 5, y - 146 + i * 15)), CREAM[0])
        p.part(rounded(box(x - 18, y - 108, x + 18, y - 99), 3), "#a98a4e")
    shines(p, t, 112, 280, .60, .78)
    mouth(p, t)
    s = Turned(88, [(212, 40), (290, 32, 1), (303, 31)])
    vessel(p, s, "COOL", 282, 230, DEEP, 6)
    shines(p, s, 234, 280, .40, .62)
    mouth(p, s)


def coil(p, mid, r, turns, w, tones, flatness=.06, taper=None):
    """A wire wound round this curve: the far half of every turn first, then the near ones."""
    far = np.linspace(0, 1, int(70 * turns))
    c = np.column_stack([np.interp(far, np.linspace(0, 1, len(mid)), mid[:, i]) for i in (0, 1)])
    d = np.gradient(c, axis=0)
    d /= np.hypot(*d.T)[:, None]
    n = np.column_stack([-d[:, 1], d[:, 0]])
    a = far * turns * 2 * np.pi
    r = np.full(len(far), r) if taper is None else np.interp(far, *taper)
    q = c + n * (np.cos(a) * r)[:, None] + d * (np.sin(a) * r * flatness)[:, None]
    near = np.sin(a) < 0
    for want, tone in ((False, tones[1]), (True, tones[0])):
        i = 0
        while i < len(q):
            j = i
            while j + 1 < len(q) and near[j + 1] == near[i]:
                j += 1
            if near[i] == want and j - i > 3:
                p.part(rod(q[max(i - 1, 0):j + 2], w), tone, p.inner * .9)
            i = j + 1


def rebound(p):
    """Its stem is a spring."""
    plate = Turned(156, [(295, 58), (303, 58)])
    p.part(plate.shape(), STEEL[0])
    p.on(plate.ring(295), STEEL[2])
    p.line(plate.rim(295), .8)
    coil(p, smooth([(158, 290), (148, 264), (154, 238), (174, 214)], n=30), 27, 3.5, 9, (STEEL[2], STEEL[1]))
    lean, about = 20, (178, 214)
    t = Turned(178, [(108, 64), (140, 62), (182, 51), (204, 28), (214, 16)])
    room = t.thinner(6)
    back = lambda g: affinity.rotate(g, lean, about)
    # the drink is still on its way: it has run up on the left, and out
    wave = blob((214, 152), (190, 118), (182, 78), (164, 48), (136, 30), (108, 28), (100, 38), (110, 48), (134, 55), (151, 70), (161, 92), (166, 116), (160, 150), (176, 190))
    out = wave.intersection(back(t.opening()))
    with p.turned(lean, about):
        body = vessel(p, t, "COOL", 204, 108, DEEP, 6)
        p.on(room.ring(108), GLASS["COOL"][2])
    air = blob((184, 80), (196, 116), (218, 142), (252, 160), (290, 176, 1), (300, 100, 1)).intersection(back(room.shape(108, 204)))
    p.on(air, GLASS["COOL"][2])
    p.part(out, DEEP[0])
    p.on(out.difference(affinity.translate(out, 9, -7)), DEEP[1])
    p.on(wave.intersection(back(room.ring(108))), DEEP[0])
    p.on(ribbon(smooth([(126, 36), (156, 50), (176, 80), (187, 116), (210, 142), (248, 162), (270, 168)], n=12), [2, 6, 7, 8, 9, 8, 2]), DEEP[2], unary_union([out, back(room.shape(108, 204))]))
    with p.turned(lean, about):
        shines(p, t, 150, 200, .56, .76)
        mouth(p, t)
    for x, y, r in ((76, 38, 8), (92, 68, 6), (196, 42, 8)):
        p.part(oval(x, y, r), DEEP[0])


def hang(p):
    """It does not come down: it has a parasol."""
    s = Turned(168, [(290, 52), (296, 50), (302, 30)])
    p.part(s.shape(), CREAM[0])
    p.on(s.ring(290, 10), CREAM[1])
    p.on(oval(168, 291, 28, 5), "#9c8b74")
    p.line(s.rim(290), .8)
    with p.turned(-7, (168, 60)):
        t = Turned(168, [(162, 45), (192, 55), (218, 53), (238, 35), (244, 27)])
        vessel(p, t, "COOL", 238, 182, ICE, 5)
        stick = rod([(168, 70), (168, 230)], 9, "flat")
        p.seen(box(163.5, 70, 172.5, 226), "#7fa9c4", t.thinner(5).shape(182, 238), .8)
        p.on(affinity.translate(t.thinner(5).ring(182), 0, 0).difference(stick.buffer(p.inner)), ICE[2])
        p.seen(stick, "#b98457", t.thinner(5).shape(162, 184), .9)
        p.part(stick.intersection(t.opening()), "#b98457")
        p.on(box(163.5, 70, 167, 180), "#8a5a3a", stick.intersection(t.opening()))
        shines(p, t, 178, 232, .58, .78)
        mouth(p, t)
        top, w, y = (168, 23), 130, 95                 # the parasol, seen a little from above
        across = (-1, -.80, -.36, .20, .72, 1)
        rim = [(168 + w * u, y + 20 * math.sqrt(1 - u * u)) for u in across]
        hip = lambda q: ((q[0] - 168) * .56 + 168, top[1] + (q[1] - top[1]) * .34)
        roof = []
        for a, b in zip(rim, rim[1:]):
            m = ((a[0] + b[0]) / 2 * .95 + 168 * .05, (a[1] + b[1]) / 2 - 8 * min(1, (b[0] - a[0]) / 50))
            roof.append(flat(*smooth([(*top, 1), hip(a), (*a, 1)]), *smooth([(*a, 1), m, (*b, 1)]), *smooth([(*b, 1), hip(b), (*top, 1)])))
        p.part(unary_union(roof).buffer(.2), ICE[0])
        for i, g in enumerate(roof):
            p.on(g, (ICE, CREAM)[i % 2][0 if i > 1 else 1])
        for a in rim[1:-1]:
            p.line(smooth([(*top, 1), hip(a), (*a, 1)]), .9)
        p.part(oval(168, 21, 7), CREAM[0])


def corkscrew(p):
    """It goes in crooked and it comes out right."""
    t = Turned(168, [(112, 52), (160, 48), (232, 35), (276, 20), (284, 14, 1), (290, 14), (296, 42, 1), (303, 44)])
    vessel(p, t, "COOL", 276, 134, DEEP, 6)
    coil(p, np.array([(168, 268), (168, 138)], float), 0, 4.25, 8, (STEEL[2], STEEL[0]), .06, ([0, .3, .86, 1], [2, 19, 26, 0]))
    shaft = rod([(168, 60), (168, 144)], 11, "flat")
    p.part(shaft, STEEL[2])
    p.on(box(162.5, 60, 166, 144), STEEL[0])
    shines(p, t, 126, 262, .66, .84)
    mouth(p, t)
    grip = blob((92, 44), (98, 30), (124, 30), (150, 36), (168, 34), (186, 36), (212, 30), (238, 30), (244, 44), (238, 58), (212, 58), (186, 52), (168, 54), (150, 52), (124, 58), (98, 58))
    p.part(grip, "#a8683f")
    p.on(grip.difference(affinity.translate(grip, 3, -9)), "#77452a")
    p.on(ribbon([(200, 38), (228, 37)], [4, 5]), "#dba678")
    p.part(rounded(box(158, 26, 178, 64), 4), STEEL[2])
    p.on(rounded(box(158, 26, 165, 64), 3), STEEL[0])


# ------------------------------------------------------------------ STRANGE
def coupe(x):
    return Turned(x, [(110, 78), (132, 74), (156, 50), (172, 14), (184, 5), (290, 5, 1), (297, 42, 1), (303, 44)])


def double(p):
    """And how many do you see?"""
    g, line = coupe(110), "#e27fb3"
    p.pale(unary_union([g.shape(), rod([(132, 116), (168, 58)], 7), oval(168, 54, 16)]), "#ffdcea", line)
    p.on(g.thinner(5).shape(124, 168), "#ffb9d8")
    p.on(g.thinner(5).ring(124), "#ffeaf3")
    p.on(rod(g.rim(110), p.inner), line)
    t = coupe(212)
    vessel(p, t, "STRANGE", 168, 124, PINK, 5)
    pick = rod([(222, 131), (270, 56)], 6)
    p.seen(pick, CREAM[0], t.thinner(5).shape(110, 128))
    p.part(pick.intersection(t.opening()), CREAM[0])
    berry = oval(270, 54, 17)
    p.part(berry, PLUM[0])
    p.on(berry.difference(affinity.translate(berry, 5, -6)), PLUM[1])
    p.on(oval(276, 47, 4.5), WHITE)
    shines(p, t, 126, 152, .54, .72)
    p.on(rod([(213.5, 192), (213.5, 278)], 2.6), WHITE)
    mouth(p, t)


def hisround(p):
    """A round one, and its straw points back."""
    y = np.linspace(142, 288, 40)
    t = Turned(172, [(a, math.sqrt(92 ** 2 - (a - 216) ** 2)) for a in y] + [(291, 50, 1), (302, 50)])
    way = smooth([(190, 262, 1), (222, 100), (222, 58), (194, 32), (148, 28), (100, 46), (68, 90)], n=20)
    vessel(p, t, "STRANGE", 286, 178, PINK, 6)
    room = t.thinner(6)
    p.seen(rod(way[:20], 14), PINK[2], room.shape(178, 262), .8)
    p.on(room.ring(178).difference(rod(way[:20], 14 + 2 * p.inner)), PINK[2])
    straw(p, way, 14, (CREAM[0], PINK[0]), 24, room.shape(142, 180), False)
    straw(p, way, 14, (CREAM[0], PINK[0]), 24, t.opening())
    head = rounded(flat((30, 80), (98, 106), (46, 150)), 3)
    p.part(head, PINK[0])
    p.on(flat((30, 80), (62, 92), (46, 150)), PINK[1], head)
    shines(p, t, 172, 262, .62, .78)
    mouth(p, t)


def sake(p):
    """Hot."""
    white, grey = "#fff3f4", "#dcbccb"
    for x, y, up, a in ((194, 94, 78, 9), (222, 90, 58, 7)):
        s = np.linspace(0, 1, 60)
        p.part(ribbon(np.column_stack([x + a * np.sin(s * 2 * np.pi * .95), y - s * up]), [2, 9, 11, 10, 7, 2]), CREAM[0])
    t = Turned(208, [(108, 34), (122, 22), (148, 20), (178, 38), (212, 62), (252, 69), (286, 55), (303, 49)])
    body = t.shape()
    p.part(body, white)
    p.on(t.front(108, 306, -1, -.34), grey, body)
    # the glaze has run down from below: it is dipped
    glaze = [t.at(u, 214 + 9 * math.sin(u * 7.5 + .6)) for u in np.linspace(-1, 1, 60)]
    dip = flat(*glaze, (SIDE, 214), (SIDE, SIDE), (0, SIDE), (0, 214))
    p.on(dip, PINK[0], body)
    p.on(t.front(190, 306, -1, -.34), PINK[1], body.intersection(dip))
    p.on(oval(218, 263, 19), white)
    if not p.small:
        p.on(oval(218, 263, 26).difference(oval(218, 263, 23)), white, body)
    p.on(t.ring(108, 5), "#8d4f6e")
    p.on(t.front(160, 200, .50, .68), WHITE)
    p.on(t.front(236, 268, .70, .84), PINK[2])
    mouth(p, t)
    c = Turned(84, [(250, 46), (276, 42), (294, 26), (303, 24)])
    cup = c.shape()
    p.part(cup, PINK[0])
    p.on(c.front(250, 306, -1, -.36), PINK[1], cup)
    p.on(c.ring(250), white)
    p.on(c.ring(253, 7), PINK[2])
    p.on(c.front(262, 280, .5, .7), PINK[2])
    mouth(p, c)


def swap(p):
    """Each has the other's straw."""
    a = Turned(88, [(158, 43), (290, 39, 1), (303, 38)])
    b = Turned(246, [(206, 56), (290, 48, 1), (303, 46)])
    one = smooth([(56, 272, 1), (174, 66), (200, 40), (234, 44), (250, 78), (254, 116)], n=16)
    two = smooth([(268, 272, 1), (150, 66), (124, 40), (92, 44), (77, 78), (73, 112)], n=16)
    vessel(p, a, "STRANGE", 280, 180, PLUM, 6)
    vessel(p, b, "STRANGE", 280, 226, PINK, 6)
    for t, way, tones, level in ((b, two, PLUM, 226), (a, one, PINK, 180)):
        room = t.thinner(6).shape(t.top, level + 3)
        line = rod(way, 12, "flat")
        p.seen(line, tones[0], room)
        out = line.intersection(t.opening())
        p.part(out, tones[0])
        p.on(out.difference(affinity.translate(line, 4, -1)), tones[1])
        for i in range(24, 40, 5) if not p.small else ():  # where it bends
            d = way[i + 1] - way[i - 1]
            d = np.array([-d[1], d[0]]) / np.hypot(*d) * 6
            p.line([way[i] - d, way[i] + d], .8)
    shines(p, a, 178, 276, .56, .76)
    shines(p, b, 224, 278, .56, .74)
    mouth(p, a)
    mouth(p, b)


def upside(p):
    """It stands on its head and keeps what is in it."""
    t = Turned(168, [(66, 56), (72, 56, 1), (80, 7, 1), (150, 6), (166, 20), (186, 54), (216, 74), (250, 76), (282, 66), (302, 58)])
    light, shade, inside = GLASS["STRANGE"]
    body = t.shape()
    p.part(body, light)
    p.on(t.front(66, 302, -1, -.55), shade, body)
    p.on(t.ring(66), light)
    room = t.thinner(6)
    p.on(room.shape(230, 302), inside, body)
    p.on(room.front(230, 302, -1, -.5), shade, body)
    full = room.shape(166, 230)
    p.on(full, PINK[0])
    p.on(room.front(160, 232, -1, -.36), PINK[1], full)
    p.on(room.ring(230), PINK[2])
    if not p.small:
        cube(p, 150, 235, 19, 14, ("#ffe9f3", "#ffcfe3", "#f3a3c8"))
    p.line(t.rim(66), .8)
    p.line(t.rim(302, back=True), .8)
    p.on(rod([(170, 92), (170, 150)], 3), WHITE)
    shines(p, t, 196, 290, .64, .80)
    # what belongs on the rim lies on the foot
    p.part(ribbon(smooth([(168, 38), (172, 26), (188, 17)], n=12), [4, 4, 5]), PLUM[1])
    berry = oval(166, 48, 17, 16)
    p.part(berry, PLUM[0])
    p.on(berry.difference(affinity.translate(berry, 5, -6)), PLUM[1])
    p.on(oval(172, 42, 4.5), WHITE)


# ------------------------------------------------------------------ on the tray
def bowl(x, a, b, low, high):
    """A plain glass: its middle, half its width at the foot and at the rim, where it begins and ends."""
    return flat((x - a, low), (x - b, high), (x + b, high), (x + a, low))


def tiny(n):
    """The same glass as it stands on Nagi's tray, some twelve pixels high: a few flat shapes. It is 1 high, its foot is at 0, up is up."""
    m = NAMES[n][1]
    g = GLASS[m][0]
    c, k = CREAM[0], DARK[0]
    return {
        "pinwheel": lambda: [(g, bowl(-.08, .15, .17, 0, .62)), (ORANGE[0], bowl(-.08, .13, .15, .10, .52)), (ORANGE[0], unary_union([affinity.rotate(flat((.10, .78), (.06, 1.0), (.22, .92)), 90 * i, (.10, .78)) for i in range(4)])), (c, oval(.10, .78, .05))],
        "hops": lambda: [(c, box(.10, .12, .36, .42).difference(box(.10, .21, .27, .33))), (g, bowl(-.04, .21, .21, 0, .58)), (AMBER[0], bowl(-.04, .20, .20, .08, .50)), (c, unary_union([oval(-.04, .60, .25, .14), oval(-.14, .84, .06, .18), oval(.08, .84, .06, .18)]))],
        "express": lambda: [(c, unary_union([oval(-.06, .82, .13, .09), oval(-.22, .92, .10, .07)])), (k, box(-.30, .20, .30, .28)), (STEEL[2], unary_union([oval(-.17, .12, .12), oval(.15, .12, .12)])), (ORANGE[0], bowl(0, .16, .30, .28, .66)), (c, box(-.24, .46, .24, .54)), (COFFEE[0], box(-.27, .62, .27, .68))],
        "nospill": lambda: [(q, affinity.rotate(affinity.translate(affinity.scale(v, .92, .93, origin=(0, 0)), -.19, 0), -20, (0, 0)))
                            for q, v in ((g, unary_union([box(-.17, 0, .17, .06), box(-.03, .04, .03, .55), flat((0, .45), (-.29, .95), (.29, .95))])), (ORANGE[0], flat((0, .52), (-.16, .79), (.26, .91))), (AMBER[0], oval(.02, 1.0, .07)))],
        "onme": lambda: [(ORANGE[0], unary_union([oval(0, .54, .27, .21)] + [oval(x, y, .055) for x, y in ((-.18, .86), (0, .95), (.18, .86))])),
                         (g, unary_union([bowl(0, .13, .16, 0, .52), bowl(-.28, .06, .08, 0, .34), bowl(.28, .06, .08, 0, .34)])), (ORANGE[0], unary_union([bowl(0, .11, .13, .08, .42), bowl(-.28, .05, .06, .06, .23), bowl(.28, .05, .06, .06, .23)]))],
        "barrel": lambda: [(c, rod([(.05, .5), (.13, .92), (.27, .96)], .07, "flat")), (ICE[0], smooth_barrel()), (ICE[1], smooth_barrel().intersection(box(-1, 0, 1, .20))), (k, box(-.22, 0, -.14, 1).union(box(.14, 0, .22, 1)).intersection(smooth_barrel()))],
        "chaser": lambda: [(k, rod([(.16, .7), (.25, 1.02)], .08, "flat")), (g, unary_union([bowl(-.20, .09, .12, 0, .42), bowl(.12, .13, .16, 0, .84)])), (DEEP[0], bowl(-.20, .08, .10, .07, .34)), (ICE[0], bowl(.12, .11, .14, .07, .70))],
        "rebound": lambda: [(STEEL[2], unary_union([box(-.20, 0, .16, .07), rod([(-.10, .06), (.08, .16), (-.10, .25), (.08, .36)], .06, "flat")])), (g, affinity.rotate(bowl(.02, .10, .24, .36, .86), -16, (.02, .36))), (DEEP[0], affinity.rotate(flat((-.07, .40), (-.18, .80), (.16, .64), (.11, .40)), -16, (.02, .36))), (DEEP[0], flat((-.10, .78), (-.26, 1.0), (.02, .84)))],
        "hang": lambda: [("#b98457", box(-.03, .3, .03, .8)), (c, flat((-.18, .05), (-.14, 0), (.14, 0), (.18, .05))), (g, oval(0, .33, .17, .16)), (ICE[0], oval(0, .33, .15, .14).intersection(box(-1, 0, 1, .38))), (ICE[0], flat((-.36, .66), (-.20, .90), (0, 1.0), (.20, .90), (.36, .66))), (c, unary_union([flat((-.22, .66), (0, 1.0), (-.06, .66)), flat((.10, .66), (0, 1.0), (.24, .66))]))],
        "corkscrew": lambda: [(STEEL[2], box(-.03, .6, .03, .95)), (g, unary_union([box(-.15, 0, .15, .06), box(-.04, 0, .04, .2), bowl(0, .07, .19, .14, .74)])), (DEEP[0], bowl(0, .06, .16, .17, .66)), (STEEL[2], rod([(-.09, .58), (.08, .50), (-.07, .42), (.05, .34)], .05, "flat")), ("#a8683f", box(-.28, .90, .28, 1.0))],
        "double": lambda: [("#ffc3dd", affinity.translate(tiny_coupe(), -.15, 0)), (g, affinity.translate(tiny_coupe(), .12, 0)), (PINK[0], flat((.10, .52), (-.06, .72), (.30, .72), (.14, .52))), (PLUM[0], oval(.27, .93, .07))],
        "hisround": lambda: [(c, rod([(.12, .5), (.16, .86), (.04, .97), (-.14, .90)], .07, "flat")), (g, oval(.02, .31, .29, .29).union(box(-.14, 0, .18, .08))), (PINK[0], oval(.02, .30, .26, .25).intersection(box(-1, 0, 1, .42))), (PINK[0], flat((-.31, .86), (-.06, .97), (-.24, .64)))],
        "sake": lambda: [(c, rod([(.08, .84), (.03, .92), (.09, 1.0)], .05, "flat")), ("#fff3f4", unary_union([box(0, .5, .16, .78), oval(.08, .32, .23, .30)]).intersection(box(-1, 0, 1, 1))), (PINK[0], oval(.08, .32, .23, .30).intersection(box(-1, 0, 1, .34))), (PINK[0], bowl(-.24, .05, .11, 0, .20))],
        "swap": lambda: [(PINK[0], rod([(-.12, .5), (.12, .96), (.26, .90), (.28, .72)], .06, "flat")), (PLUM[0], rod([(.10, .4), (-.12, .96), (-.26, .92), (-.28, .76)], .06, "flat")), (g, unary_union([bowl(-.17, .12, .14, 0, .62), bowl(.17, .14, .17, 0, .44)])), (PLUM[0], bowl(-.17, .10, .12, .07, .52)), (PINK[0], bowl(.17, .12, .15, .07, .36))],
        "upside": lambda: [(g, unary_union([box(-.19, .82, .19, .88), box(-.03, .5, .03, .85), flat((-.20, 0), (-.27, .22), (-.18, .42), (0, .54), (.18, .42), (.27, .22), (.20, 0))])), (PINK[0], flat((-.24, .26), (-.17, .41), (0, .51), (.17, .41), (.24, .26))), (PLUM[0], oval(0, .94, .09, .07))],
    }[n]()


def smooth_barrel():
    return flat((-.30, .10), (-.12, .02), (.12, .02), (.30, .10), (.33, .30), (.30, .50), (.12, .58), (-.12, .58), (-.30, .50), (-.33, .30))


def tiny_coupe():
    return unary_union([box(-.13, 0, .13, .06), box(-.03, 0, .03, .5), flat((-.05, .46), (-.24, .74), (-.24, .82), (.24, .82), (.24, .74), (.05, .46))])


KIND = {"pinwheel": "tall", "hops": "mug", "express": "cup", "nospill": "martini", "onme": "three", "barrel": "barrel", "chaser": "two", "rebound": "spring", "hang": "parasol", "corkscrew": "flute",
        "double": "coupe", "hisround": "round", "sake": "flask", "swap": "two", "upside": "stands on its head"}
# the drink, and what is on it
HUES = {"pinwheel": (ORANGE, ORANGE[0]), "hops": (AMBER, CREAM[0]), "express": (COFFEE, ORANGE[0]), "nospill": (ORANGE, AMBER[0]), "onme": (ORANGE, ORANGE[2]), "barrel": (ICE, DARK[0]), "chaser": (ICE, DARK[0]),
        "rebound": (DEEP, STEEL[2]), "hang": (ICE, CREAM[0]), "corkscrew": (DEEP, "#a8683f"), "double": (PINK, PLUM[0]), "hisround": (PINK, CREAM[0]), "sake": (PINK, "#fff3f4"), "swap": (PLUM, PINK[0]), "upside": (PINK, PLUM[0])}
MOOD = {"BOLD": "#ff8f3d", "COOL": "#8fd3ff", "STRANGE": "#ff77b7"}
EDGE = .055                                            # the ink round a tiny one


def pieces(n):
    """Every shape of the tiny one as a closed line without a hole, the ink first."""
    parts = tiny(n)
    whole = unary_union([g for _, g in parts])
    out = []
    for colour, g in [(INK, whole.buffer(EDGE, 3))] + parts:
        for q in getattr(g, "geoms", [g]):
            for hole in list(q.interiors):               # it is cut open from the hole to the outside
                x, y = hole.centroid.coords[0]
                q = q.difference(box(x - .004, y, x + .004, y + 2))
                q = max(getattr(q, "geoms", [q]), key=lambda v: v.area)
            line = q.simplify(.008).exterior.coords[:-1]
            out.append([colour, [round(v, 3) for a, b in line for v in (a, -b)]])
    return out


def tray_picture(shapes, w=TRAY[0], h=TRAY[1], k=TRAY[2]):
    p = Picture()
    return p.flat([(c, flat(*[(w / 2 + x * k, h - 4 + y * k) for x, y in zip(q[::2], q[1::2])])) for c, q in shapes], w, h)


NAMES = {"pinwheel": ("Pinwheel", "BOLD"), "hops": ("Extra Hops", "BOLD"), "express": ("Express", "BOLD"), "nospill": ("No Spill", "BOLD"), "onme": ("Drinks on Me", "BOLD"),
         "barrel": ("Barrel Roll", "COOL"), "chaser": ("Chaser", "COOL"), "rebound": ("Rebound", "COOL"), "hang": ("Hang Time", "COOL"), "corkscrew": ("Corkscrew", "COOL"),
         "double": ("Double Vision", "STRANGE"), "hisround": ("His Round", "STRANGE"), "sake": ("Hot Sake", "STRANGE"), "swap": ("Swap Seats", "STRANGE"), "upside": ("Upside Down", "STRANGE")}


def write(name, im):
    cv2.imwrite(f"{OUT}/{name}.png", cv2.cvtColor(im, cv2.COLOR_RGBA2BGRA), [cv2.IMWRITE_PNG_COMPRESSION, 9])


def main(only):
    os.makedirs(OUT, exist_ok=True)
    table = {}
    if only:
        with open(f"{OUT}/drinks.json") as f:
            table = json.load(f)["drinks"]
    for n in only or NAMES:
        name, mood = NAMES[n]
        for small in (False, True):
            p = Picture(small)
            globals()[n](p)
            by = by if small else p.stand(*FOOT)
            im, reach = p.paint(SMALL if small else SIDE, by)
            write(n + "_small" * small, im)
            b = [math.floor(reach[0]), math.floor(reach[1]), math.ceil(reach[2]), math.ceil(reach[3])]
            if min(b) < 1 or max(b) > SIDE - 1:
                print("over the edge:", n, small, b)
            if not small:
                table[n] = dict(name=name, mood=mood, box=b)
        shapes = pieces(n)
        write(n + "_tray", tray_picture(shapes))
        drink, more = HUES[n]
        table[n] |= dict(kind=KIND[n], glass=GLASS[mood][0], glass_shade=GLASS[mood][1], drink=drink[0], drink_shade=drink[1], more=more, tray=shapes)
    k = SMALL / SIDE
    head = dict(size=[SIDE, SIDE], foot=list(FOOT), small=dict(size=[SMALL, SMALL], foot=[round(v * k, 2) for v in FOOT]),
                tray=dict(size=list(TRAY[:2]), foot=[TRAY[0] / 2, TRAY[1] - 4], high=TRAY[2]), ink=INK, moods=MOOD)
    with open(f"{OUT}/drinks.json", "w") as f:
        rows = ",\n".join(f'  "{n}": {json.dumps(table[n])}' for n in NAMES if n in table)
        f.write("{\n" + "".join(f' "{a}": {json.dumps(b)},\n' for a, b in head.items()) + ' "drinks": {\n' + rows + "\n }\n}\n")


if __name__ == "__main__":
    main(sys.argv[1:])
