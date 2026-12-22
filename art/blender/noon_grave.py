"""Room 1 of the Noon Grave: scenery for each parallax layer, composed by hand around the grid.

Everything is placed relative to line(x), the height where the walkable floor crosses that layer on screen.
Anything below it is hidden by the ground, so that is where each layer's composition starts.
"""
import json
import math
import os
import random

import inkmat as im
import terrain

HERE = os.path.dirname(os.path.abspath(__file__))
ROOM = json.load(open(os.path.join(HERE, "../../game/rooms/noon_grave_01.json")))
GRID = ROOM["grid"]
W, H = len(GRID[0]), len(GRID)
VIEW_W, VIEW_H = 1920 / 72, 15.0   # the view everything is composed for
WIDEST = 2560 / 72                 # the widest window the painting still fills; wider ones get bars
FEET = 0.70                        # the camera keeps the floor this far down the screen
CAM_MAX = ROOM.get("cam_bottom", H) - VIEW_H


def size(sx, sy):
    return VIEW_W + (W - VIEW_W) * sx, VIEW_H + (H - VIEW_H) * sy


def extra(sx):
    """Cells a layer is painted past each end of its composition. Slow layers need more, because they hardly scroll."""
    return max(0.0, (WIDEST - VIEW_W) * (1 - sx) / 2)


def line(name):
    """x in a layer -> z in that layer where the floor line sits when x is mid-screen."""
    _, sx, sy, _ = LAYERS[name]
    h = size(sx, sy)[1]

    def f(x):
        wx = (x - VIEW_W / 2) / max(sx, 0.01) + VIEW_W / 2
        row = ROOM["floor"][int(max(0, min(W - 1, wx)))]
        cam = max(0.0, min(CAM_MAX, row - FEET * VIEW_H))
        return h - (row - cam + cam * sy)
    return f


def main(x):
    return H - ROOM["floor"][int(x)]


def sun(K, w, h):
    K.dead_sun(w * 0.56, h * 0.60, 6.3, 0.0, wound=-0.62)


def far(K, w, h):
    r = random.Random(5)
    g = line("far")
    x = -1.0
    while x < w + 1:
        near_sun = math.exp(-((x - w * 0.56) / 5.0) ** 2)
        hh = r.uniform(5.0, 9.0) * (1 - 0.50 * near_sun)
        K.spire(x, g(x) - 1.6, hh, r.uniform(1.0, 2.0), r.uniform(2, 6))
        x += r.uniform(1.0, 2.3)
    # a broken aqueduct of rings
    b = g(w / 2) - 1.4
    for k in range(7):
        K.arch(1.5 + k * 5.4, b, 4.6, 3.3 + 0.3 * math.sin(k), 0.5, 1.4, 0.32, "stoneD", 9)
    K.put(im.box(-1, w * 0.42, 0.45, 1.5, b + 3.55, b + 4.0), "stone")
    K.put(im.box(w * 0.70, w + 1, 0.45, 1.5, b + 3.55, b + 4.0), "stone")


def mid(K, w, h):
    r = random.Random(11)
    g = line("mid")
    # Colossal broken ring crossing the whole layer
    cx, cz, R = w * 0.40, 3.4, 11.0
    K.ring(cx, cz, R - 0.55, R + 0.10, 1.2, 1.9, "stoneD", 0.30, math.pi - 0.16)
    K.ring(cx, cz, R - 0.42, R - 0.02, 1.0, 1.3, "stone", 0.32, math.pi - 0.18)
    for k in range(46):
        a = 0.34 + (math.pi - 0.54) * k / 45
        big = k % 5 == 0
        K.ring(cx, cz, R - 0.55 - (0.46 if big else 0.22), R - 0.50, 1.1, 1.3, "brass" if big else "stoneD", a - (0.009 if big else 0.0045), a + (0.009 if big else 0.0045))
    # towers with dials
    towers = ((3.0, 6.2, 3.4), (17.6, 2.4, 4.0), (31.6, 5.2, 3.2), (40.6, 7.6, 3.6))
    for x, up, ww in towers:
        z, hh = g(x) - 1.5, g(x) + up
        while z < hh:
            bh = r.uniform(0.9, 1.5)
            K.block(x - ww / 2, x + ww / 2, 0.2, 2.2, z, min(z + bh, hh), "stone" if r.random() < 0.6 else "stoneD", 0.03)
            z += bh
        K.frieze(x - ww * 0.58, x + ww * 0.58, hh, 0.85, 0.0, 2.2, "stone", "stoneD", "brass")
        if up > 3:
            K.dial(x, hh - ww * 0.62, ww * 0.38, 0.12, hand=r.uniform(0, 6))
        for s in (-1, 1):
            K.block(x + s * ww * 0.42 - 0.16, x + s * ww * 0.42 + 0.16, 0.0, 0.3, g(x) - 1.5, hh, "stoneD", 0.0)
        K.armillary(x, hh + 2.0, 0.95, 1.0, "brass", 3, 0.5)
        K.put(im.cylinder((x, 1.0, hh + 0.8), (x, 1.0, hh + 1.4), 0.12, n=10), "iron")
    # a distant twin of the great statue
    K.statue(10.4, 0.6, g(10.4) - 1.2, 7.4, 1)
    K.statue(25.2, 0.6, g(25.2) - 1.2, 6.4, -1, head=False)
    for a, b, za, zb, s in ((3.0, 17.6, 4.8, 3.6, 1.2), (17.6, 31.6, 3.4, 4.6, 1.3), (31.6, 40.6, 4.4, 5.6, 1.0)):
        za, zb = g(a) + za, g(b) + zb
        K.cable((a, 0.4, za), (b, 0.4, zb), s, 0.035)
        for k in range(1, 6):
            t = k / 6
            if r.random() < 0.85:
                K.prop("lantern", a + (b - a) * t, za + (zb - za) * t - s * 4 * t * (1 - t), 0.8, 0.4, speed=0.8)
    for x, dz, rr, t in ((7.0, -0.2, 1.7, 22), (14.0, 0.2, 1.3, 14), (22.6, -0.1, 1.5, 24), (28.4, 0.1, 1.1, 14), (36.2, 0.0, 1.8, 20)):
        K.prop("gear_b" if t < 20 else "gear_a", x, g(x) + dz, rr / 1.7, 0.4, order="back", speed=(0.10 if t % 4 else -0.10) * 1.7 / rr)


def near(K, w, h):
    r = random.Random(23)
    g = line("near")
    top = 12.4
    for i, x in enumerate((1.0, 7.6, 14.0, 27.0, 33.4, 46.0, 52.4)):
        broken = i in (2,)
        K.column(x, 1.0, g(x) - 0.6, g(x) + 3.4 if broken else top, 0.62, broken=broken)
    for a, b in ((1.0, 7.6), (27.0, 33.4), (46.0, 52.4)):
        K.arch((a + b) / 2, 7.2, b - a - 1.3, 4.6, 0.7, 1.6, 0.42, "stone", 13, legs=False)
        K.frieze(a - 1.0, b + 1.0, top, 1.4, 0.5, 2.0)
        K.prop("lantern", (a + b) / 2, 11.4, 1.45, 0.9, speed=0.6)
    K.frieze(9.4, 12.8, top, 1.4, 0.5, 2.0)
    for x, z, sc in ((8.95, 11.7, 1.0), (34.8, 11.8, 0.92), (44.6, 11.8, 0.92), (25.7, 11.8, 0.85)):
        K.prop("banner", x, z, sc, 0.6, speed=0.7)
    # the last of the giants, standing guard before the shrine
    K.statue(39.8, 2.6, g(39.8) - 1.1, 9.6, 1)
    # pipe runs and a low parapet with ring openings
    K.pipe([(-1, g(3) + 1.5), (10.6, g(3) + 1.5), (10.6, g(12) + 0.35), (36, g(12) + 0.35)], 0.17, "copper", y=1.9)
    K.pipe([(-1, g(3) + 1.0), (11.3, g(3) + 1.0), (11.3, g(12) - 0.1), (36, g(12) - 0.1)], 0.11, "iron", y=1.8)
    for a, b in ((-1, 14.6), (26.2, 35.0), (45.0, w + 1)):
        n = max(1, round((b - a) / 1.5))
        for k in range(n):
            x0, x1 = a + (b - a) * k / n, a + (b - a) * (k + 1) / n
            z = g((x0 + x1) / 2)
            K.ring((x0 + x1) / 2, z + 0.42, 0.40, 0.55, 0.7, 1.0, "stoneD")
            K.block(x0 - 0.09, x0 + 0.09, 0.68, 1.02, z - 0.6, z + 1.02, "stoneD", 0)
            K.put(im.box(x0, x1, 0.6, 1.1, z + 0.99, z + 1.20), "stone")
            K.put(im.box(x0, x1, 0.6, 1.1, z - 0.4, z - 0.16), "stoneD")
    for x, dz, sc, sp, k in ((20.0, 0.1, 1.35, 0.07, "a"), (23.4, 0.9, 0.85, -0.11, "b"), (17.0, -0.3, 0.9, -0.10, "b"), (36.6, 0.0, 1.1, -0.08, "a")):
        K.prop("gear_" + k, x, g(x) + dz, sc, 1.4, order="back", speed=sp)
    for a, za, b, zb, s in ((7.6, 11.6, 14.0, 7.6, 0.5), (14.0, 7.6, 27.0, 11.0, 1.6), (12.6, 13.0, 27.0, 12.8, 2.0), (33.4, 12.6, 46.0, 12.6, 1.5)):
        K.cable((a, 0.9, za), (b, 0.9, zb), s, 0.045)


def play(K, w, h):
    terrain.build(K, GRID)
    r = random.Random(31)
    # entry hall back wall
    x0, x1, z0, z1 = 0, 11, main(5), H - 5
    x = x0
    while x < x1:
        ww = r.uniform(0.9, 1.5)
        z = z0
        while z < z1:
            hh = r.uniform(0.6, 1.0)
            if not (3.2 < x + ww / 2 < 9.4 and z < z0 + 6.2):
                K.block(x, min(x + ww, x1), 2.7, 3.2, z, min(z + hh, z1), "wall" if r.random() < 0.7 else "wallD", 0.01)
            z += hh
        x += ww
    a, b, rr, zc = 2.9, 9.7, 2.75, main(6) + 6.2 - 2.7      # wall with an arched opening
    hole = [(6.3 - rr, z0 - 0.5), (6.3 - rr, zc)] + [(6.3 - rr * math.cos(t), zc + rr * math.sin(t)) for t in [math.pi * k / 24 for k in range(1, 24)]] + [(6.3 + rr, zc), (6.3 + rr, z0 - 0.5)]
    K.put(im.prism([(a, z0 - 0.5), *hole, (b, z0 - 0.5), (b, z0 + 7.2), (a, z0 + 7.2)], 3.0, 3.3), "wallD")
    K.arch(6.3, main(6), 5.4, 6.2, 2.3, 3.2, 0.5, "wall", 13)
    K.column(10.6, 2.0, main(10), H - 5, 0.42, "wall", "wallD")
    K.prop("lantern", 2.9, H - 7.0, 1.1, 1.6)
    K.prop("lantern", 9.6, H - 7.0 + 0.0, 1.0, 1.2) if GRID[6][9] == "#" else None
    # right shrine: the great dial
    b = main(65)
    K.block(61.6, 68.4, 1.2, 2.6, b, b + 0.34, "pillar", 0)
    K.block(62.4, 67.6, 1.5, 2.6, b + 0.34, b + 0.64, "stoneD", 0)
    K.dial(65.0, b + 3.75, 3.1, 2.4, hand=None)      # the game draws the hand, because it moves
    K.rivets(65.0, b + 3.75, 3.1 * 0.93, 12, 0.10, 2.27, "brass")
    for k in range(24):       # rays around the rim
        a = 2 * math.pi * k / 24
        K.ring(65.0, b + 3.75, 3.12, 3.38 if k % 2 else 3.55, 2.5, 2.7, "brass", a - 0.022, a + 0.022)
    K.arch(65.0, b, 7.6, 7.7, 2.8, 3.3, 0.50, "stone", 15)
    K.prop("lantern", 61.2, H - 3.0, 1.1, 1.4)
    K.prop("lantern", 68.8, H - 3.0, 1.0, 1.4)
    # free-standing columns behind the arena
    K.column(20.4, 2.5, main(19), main(19) + 9.6, 0.50, "pillar", broken=True)
    K.column(31.8, 2.5, main(32), main(32) + 6.0, 0.50, "pillar", broken=True)
    K.column(46.6, 2.5, main(47), main(47) + 9.0, 0.50, "pillar", broken=True)
    # posts with lamps along the walkway
    for x in (12.9, 39.5, 55.4):
        z = main(x)
        K.put(im.cylinder((x, 2.0, z), (x, 2.0, z + 3.1), 0.055, n=10), "iron")
        K.block(x - 0.22, x + 0.22, 1.8, 2.2, z, z + 0.28, "iron", 0)
        K.ring(x + 0.36, z + 3.05, 0.30, 0.37, 1.95, 2.05, "iron", 0, math.pi)
        K.prop("lantern", x + 0.70, z + 3.08, 0.72, 2.0)
    # dead garden
    for i, (x, sc, fl) in enumerate(((11.9, 1.05, 0), (12.5, 0.8, 1), (15.8, 0.75, 0), (21.3, 1.1, 1), (30.6, 0.9, 0), (31.1, 1.2, 0), (33.0, 0.75, 1),
                                     (40.6, 1.0, 1), (41.3, 0.8, 0), (47.6, 1.05, 0), (48.2, 0.8, 1), (54.2, 0.95, 0), (57.1, 0.7, 1), (59.4, 1.0, 0))):
        K.prop("sunflower_" + "abcd"[i % 4], x, main(x), sc, 1.4 + r.random() * 0.8, bool(fl), "front", 0.8 + r.random() * 0.5)
    for k in range(52):
        x = r.uniform(2.2, 69)
        yy = r.choice((-0.5, 1.3, 1.9))
        K.prop("tuft_" + "abc"[k % 3], x, main(x), r.uniform(0.6, 1.1), yy, r.random() < 0.5, "over" if yy < 0 else "front", 1.2)
    for x in (14.6, 21.2, 32.4, 40.2, 45.0, 57.6, 47.0):
        K.rubble(x, 1.4, main(x), r.uniform(0.8, 1.3))


def front(K, w, h):
    """Near-black shapes that slide past in front of the action and frame the shot."""
    g = line("front")
    hang = lambda x: g(x) + FEET * VIEW_H      # z of the top edge of the screen
    for x, d in ((6.3, 1.7), (6.9, 1.0), (27.0, 1.5), (27.7, 2.3), (47.0, 1.4), (69.0, 2.0), (69.7, 1.2)):
        K.chain(x, 0, hang(x) - d, hang(x) + 8, "mass", 0.26)
    for x, dz, rr, t in ((13.0, 1.9, 3.0, 22), (57.5, 1.7, 2.7, 20)):
        K.gear(x, hang(x) + dz, rr, t, 0, 0.5, "mass", spokes=6, hub="mass")
    # a few tall dead flowers rooted below the screen; thin stems, so nothing important hides behind them
    for i, (x, up, sc, fl) in enumerate(((17.2, 1.5, 1.0, 0), (18.5, 0.75, 0.82, 1), (19.4, 1.15, 0.9, 0), (43.4, 1.3, 1.0, 1), (44.6, 0.7, 0.85, 0), (71.4, 1.5, 1.0, 1), (72.6, 0.8, 0.85, 1))):
        K.prop("tall_" + "ab"[i % 2], x, g(x) + up - 7.6 * sc, sc, 0, bool(fl), "front", 0.7)


def ends(K, name, w):
    """Scenery past both ends, for wide windows. Drawn last, so the composed part never changes because of it."""
    r = random.Random(41)
    e = extra(LAYERS[name][1]) + 1.0
    g = line(name)
    if name == "far":
        for x, step in ((-2.3, -1), (w + 2.1, 1)):
            while -e - 1 < x < w + e + 1:
                K.spire(x, g(x) - 1.6, r.uniform(5.0, 9.0), r.uniform(1.0, 2.0), r.uniform(2, 6))
                x += step * r.uniform(1.0, 2.3)
        b = g(w / 2) - 1.4
        for k in (-1, 7):
            K.arch(1.5 + k * 5.4, b, 4.6, 3.3 + 0.3 * math.sin(k), 0.5, 1.4, 0.32, "stoneD", 9)
        K.put(im.box(-e, -1, 0.45, 1.5, b + 3.55, b + 4.0), "stone")
        K.put(im.box(w + 1, w + e, 0.45, 1.5, b + 3.55, b + 4.0), "stone")
    elif name == "mid":
        for x, up, ww, to in ((-2.2, 7.4, 2.8, 3.0), (45.6, 4.6, 3.0, 40.6)):
            K.block(x - ww / 2, x + ww / 2, 0.2, 2.2, g(x) - 1.5, g(x) + up, "stone", 0.0)
            for z in range(1, int(up) + 1):
                K.block(x - ww / 2 - 0.03, x + ww / 2 + 0.03, 0.15, 2.2, g(x) + z - 0.05, g(x) + z + 0.03, "stoneD", 0.0)
            K.frieze(x - ww * 0.58, x + ww * 0.58, g(x) + up, 0.85, 0.0, 2.2, "stone", "stoneD", "brass")
            K.cable((x, 0.4, g(x) + 4.0), (to, 0.4, g(to) + 4.6), 0.6, 0.035)
    elif name == "near":
        K.frieze(-e - 0.6, -0.05, 12.4, 1.4, 0.5, 2.0)
        for z, rr, mat, y in ((g(3) + 1.5, 0.17, "copper", 1.9), (g(3) + 1.0, 0.11, "iron", 1.8)):
            K.pipe([(-e - 0.6, z), (-1, z)], rr, mat, y=y)
        for a, step in ((-1.0, -1.5), (w + 1, 1.5)):
            for k in range(2):
                x0, x1 = sorted((a + step * k, a + step * (k + 1)))
                z = g((x0 + x1) / 2)
                K.ring((x0 + x1) / 2, z + 0.42, 0.40, 0.55, 0.7, 1.0, "stoneD")
                K.block(x0 - 0.09, x0 + 0.09, 0.68, 1.02, z - 0.6, z + 1.02, "stoneD", 0)
                K.put(im.box(x0, x1, 0.6, 1.1, z + 0.99, z + 1.20), "stone")
                K.put(im.box(x0, x1, 0.6, 1.1, z - 0.4, z - 0.16), "stoneD")


# name: (builder, scroll x, scroll y, shear for visible floor tops)
LAYERS = dict(sun=(sun, 0.05, 0.04, 0.0), far=(far, 0.15, 0.10, 0.0), mid=(mid, 0.36, 0.26, 0.03), near=(near, 0.66, 0.52, 0.06),
              play=(play, 1.0, 1.0, 0.16), front=(front, 1.24, 1.16, 0.0))

# Things that move. name: (width, height, pivot x, pivot z from bottom, builder drawing at a local origin on the pivot)
PROPS = dict(
    lantern=(1.0, 2.6, 0.5, 2.5, lambda K, x, z: K.lantern(x, 0, z - 2.0, 1.0, 2.0)),
    banner=(2.0, 6.2, 1.0, 6.0, lambda K, x, z: K.banner(x, 0, z, 1.35, 5.4)),
    gear_a=(4.2, 4.2, 2.1, 2.1, lambda K, x, z: K.gear(x, z, 1.7, 22, -0.1, 0.2, "stoneD", 6, 0.0)),
    gear_b=(4.2, 4.2, 2.1, 2.1, lambda K, x, z: K.gear(x, z, 1.7, 15, -0.1, 0.2, "rust", 5, 0.0)),
    sunflower_a=(2.6, 3.0, 1.0, 0.2, lambda K, x, z: K.sunflower(x, 0, z, 2.3, 0.22, 1.15)),
    sunflower_b=(2.6, 3.0, 1.0, 0.2, lambda K, x, z: K.sunflower(x, 0, z, 1.9, 0.34, 1.05)),
    sunflower_c=(2.6, 3.0, 1.0, 0.2, lambda K, x, z: K.sunflower(x, 0, z, 2.4, 0.12, 1.25)),
    sunflower_d=(2.6, 3.0, 1.0, 0.2, lambda K, x, z: K.sunflower(x, 0, z, 1.5, 0.30, 1.0)),
    tall_a=(4.2, 9.0, 1.2, 0.2, lambda K, x, z: K.sunflower(x, 0, z, 7.9, 0.13, 1.6)),
    tall_b=(4.2, 9.0, 1.2, 0.2, lambda K, x, z: K.sunflower(x, 0, z, 7.6, 0.17, 1.35)),
    tuft_a=(1.4, 1.0, 0.7, 0.15, lambda K, x, z: K.tuft(x, 0, z, 1.15, n=9)),
    tuft_b=(1.4, 1.0, 0.7, 0.15, lambda K, x, z: K.tuft(x, 0, z, 1.0, n=7)),
    tuft_c=(1.4, 1.0, 0.7, 0.15, lambda K, x, z: K.tuft(x, 0, z, 1.3, n=6)),
)


def props_sheet():
    """Lays every prop out in a row. Returns (sheet width, height, {name: rect and pivot})."""
    x, out, top = 0.0, {}, max(p[1] for p in PROPS.values())
    for n, (w, h, px_, pz, _) in PROPS.items():
        out[n] = dict(x=x, w=w, h=h, px=px_, pz=pz)
        x += w + 0.3
    return x, top, out


def props(K, w, h):
    _, _, slots = props_sheet()
    for n, sl in slots.items():
        PROPS[n][4](K, sl["x"] + sl["px"], sl["pz"])
