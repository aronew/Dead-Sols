"""Turns a collision grid into drawn ground. Any room template works: '#' solid, '=' one-way, '.' air.

No tiles: caps, mouldings, pilasters and engraved motifs are laid out along whole runs of floor,
so two rooms with the same blocks still come out as different drawings.
"""
import math

import inkmat as im

FRONT, BACK = -0.62, 3.0


def solid(g, x, y):
    h, w = len(g), len(g[0])
    if x < 0 or x >= w or y >= h or y < 0:
        return True
    return g[y][x] == "#"


def runs(g):
    """Exposed floor, ceiling and wall runs: (kind, x0, x1, y) or (kind, y0, y1, x)."""
    h, w = len(g), len(g[0])
    out = []
    for y in range(h):
        for kind, dy in (("floor", -1), ("ceil", 1)):
            x = 0
            while x < w:
                if g[y][x] == "#" and 0 <= y + dy < h and not solid(g, x, y + dy):
                    x0 = x
                    while x < w and g[y][x] == "#" and not solid(g, x, y + dy):
                        x += 1
                    out.append((kind, x0, x, y if kind == "floor" else y + 1))
                else:
                    x += 1
    for x in range(w):
        for kind, dx in (("left", -1), ("right", 1)):
            y = 0
            while y < h:
                if g[y][x] == "#" and 0 <= x + dx < w and not solid(g, x + dx, y):
                    y0 = y
                    while y < h and g[y][x] == "#" and not solid(g, x + dx, y):
                        y += 1
                    out.append((kind, y0, y, x if kind == "left" else x + 1))
                else:
                    y += 1
    return out


def rects(g, ch="#"):
    """Greedy merge into rectangles (x0, y0, x1, y1)."""
    h, w = len(g), len(g[0])
    used = [[False] * w for _ in range(h)]
    out = []
    for y in range(h):
        for x in range(w):
            if g[y][x] != ch or used[y][x]:
                continue
            x1 = x
            while x1 < w and g[y][x1] == ch and not used[y][x1]:
                x1 += 1
            y1 = y + 1
            while y1 < h and all(g[y1][i] == ch and not used[y1][i] for i in range(x, x1)):
                y1 += 1
            for j in range(y, y1):
                for i in range(x, x1):
                    used[j][i] = True
            out.append((x, y, x1, y1))
    return out


def build(K, g, seed=0):
    H = len(g)
    r = K.rng
    mass = K.group()
    for x0, y0, x1, y1 in rects(g):
        K.put(im.box(x0 - 0.001, x1 + 0.001, FRONT, BACK, H - y1 - 0.001, H - y0 - 0.02), "mass", pid=mass)

    for run in runs(g):
        kind = run[0]
        if kind == "floor":
            _, x0, x1, y = run
            z = H - y
            # Cap stones: the bright line the player runs on.
            x = x0
            while x < x1 - 0.01:
                w = min(r.uniform(1.4, 3.1), x1 - x)
                if x1 - x - w < 0.7:
                    w = x1 - x
                a, b = x + (0.014 if x > x0 else -0.07), x + w - (0.014 if x + w < x1 - 0.01 else -0.07)
                K.put(im.box(a, b, FRONT - 0.10, BACK, z - 0.055, z), "cap")
                K.put(im.box(a, b, FRONT - 0.10, BACK, z - 0.27, z - 0.055), "capF")
                if r.random() < 0.5:
                    s = r.uniform(a + 0.15, max(a + 0.2, b - 0.3))   # a crack
                    K.put(im.prism([(s, z - 0.06), (s + 0.05, z - 0.06), (s - 0.02 + K.j(0.08), z - 0.25)], FRONT - 0.115, FRONT - 0.09), "mass")
                x += w
            for q in range(int(x0 * 4), int(x1 * 4)):
                xx = q / 4 + 0.125
                if x0 + 0.1 < xx < x1 - 0.1:
                    big = q % 12 == 0
                    K.put(im.box(xx - (0.030 if big else 0.012), xx + (0.030 if big else 0.012), FRONT - 0.125, FRONT - 0.09,
                                 z - (0.235 if big else 0.175 if q % 4 == 0 else 0.135), z - 0.075), "brass" if big else "trim")
            K.put(im.box(x0 - 0.03, x1 + 0.03, FRONT - 0.05, FRONT, z - 0.37, z - 0.29), "trim")
            K.put(im.box(x0, x1, FRONT - 0.03, FRONT, z - 0.43, z - 0.37), "relief2")
            # Pilasters and engraved panels below
            depth = 0
            while y + depth < H and all(g[y + depth][i] == "#" for i in range(x0, x1)):
                depth += 1
            deep = min(depth, 5)
            if deep >= 2 and x1 - x0 >= 2:
                n = max(1, round((x1 - x0) / r.uniform(3.4, 4.6)))
                pw = (x1 - x0) / n
                zb = z - deep + 0.05
                for k in range(n + 1):
                    px = x0 + pw * k
                    if 0 < k < n:
                        K.put(im.box(px - 0.24, px + 0.24, FRONT - 0.07, FRONT, zb, z - 0.45), "relief")
                        K.put(im.box(px - 0.30, px + 0.30, FRONT - 0.10, FRONT, z - 0.66, z - 0.45), "relief2")
                        K.put(im.box(px - 0.12, px + 0.12, FRONT - 0.10, FRONT, zb, z - 0.80), "relief2")
                for k in range(n):
                    a, b = x0 + pw * k + 0.42, x0 + pw * (k + 1) - 0.42
                    cx, w = (a + b) / 2, b - a
                    t = r.random()
                    R = min(w * 0.46, (deep - 0.6) * 0.5)
                    cz = z - 0.62 - R
                    if R < 0.42:
                        for q in range(int(w / 0.34)):
                            K.put(im.box(a + q * 0.34 + 0.06, a + q * 0.34 + 0.20, FRONT - 0.04, FRONT, z - deep * 0.8, z - 0.62), "relief")
                    elif t < 0.38:
                        K.ring(cx, cz, R * 0.84, R, FRONT - 0.08, FRONT, "relief2")
                        K.ring(cx, cz, R * 0.50, R * 0.56, FRONT - 0.06, FRONT, "relief")
                        for q in range(16):
                            aa = 2 * math.pi * q / 16
                            K.ring(cx, cz, R * 0.60, R * 0.78, FRONT - 0.05, FRONT, "relief", aa - 0.03, aa + 0.03)
                        K.disc(cx, cz, R * 0.18, FRONT - 0.10, FRONT, "relief2", 22)
                    elif t < 0.66:
                        K.gear(cx, cz, R * 0.92, 18, FRONT - 0.09, FRONT, "relief", spokes=5, hub="relief2")
                    else:
                        K.ring(cx, z - 0.62 - w * 0.5, w * 0.44, w * 0.5, FRONT - 0.07, FRONT, "relief2", 0, math.pi)
                        for q in range(5):
                            xx = a + w * (q + 0.5) / 5
                            K.put(im.box(xx - 0.05, xx + 0.05, FRONT - 0.05, FRONT, zb, z - 0.62 - w * 0.5 + math.sqrt(max(0.0, (w * 0.43) ** 2 - (xx - cx) ** 2))), "relief")
        elif kind == "ceil":
            _, x0, x1, y = run
            z = H - y
            K.put(im.box(x0 - 0.05, x1 + 0.05, FRONT - 0.09, 2.0, z - 0.02, z + 0.24), "capF")
            K.put(im.box(x0 - 0.02, x1 + 0.02, FRONT - 0.05, 2.0, z + 0.24, z + 0.33), "relief2")
            x = x0 + 0.25
            while x < x1 - 0.25:   # dentils
                K.put(im.box(x, x + 0.20, FRONT - 0.04, 1.0, z - 0.17, z), "relief2")
                x += 0.44
            for k in range(int((x1 - x0) / 3.4)):
                cx = x0 + 1.7 + k * 3.4 + K.j(0.4)
                K.ring(cx, z + 1.3, 0.50, 0.62, FRONT - 0.06, FRONT, "relief2")
                K.disc(cx, z + 1.3, 0.24, FRONT - 0.08, FRONT, "relief", 24)
        else:
            _, y0, y1, x = run
            s = -1 if kind == "left" else 1
            z, zt = H - y1, H - y0
            if y1 - y0 <= 2:
                a, b = sorted((x + s * 0.03, x - s * 0.36))
                K.put(im.box(a, b, FRONT - 0.05, 2.4, z, zt - 0.27), "relief2")
                K.put(im.box(a + 0.10, b - 0.10, FRONT - 0.08, FRONT, z, zt - 0.44), "relief")
                continue
            alt = 0
            while z < zt - 0.05:   # quoins
                hh = min(r.uniform(0.55, 0.9), zt - z)
                if zt - z - hh < 0.35:
                    hh = zt - z
                w = 0.62 if alt % 2 else 0.40
                a, b = sorted((x + s * 0.045, x - s * w))
                K.put(im.box(a, b, FRONT - 0.06, 2.4, z + 0.012, z + hh - 0.012), "capF" if alt % 2 else "relief2")
                z += hh
                alt += 1

    # One-way platforms: slim slabs on brackets
    h, w = len(g), len(g[0])
    for y in range(h):
        x = 0
        while x < w:
            if g[y][x] != "=":
                x += 1
                continue
            x0 = x
            while x < w and g[y][x] == "=":
                x += 1
            platform(K, x0, x, H - y, H + 1)


def platform(K, x0, x1, z, top):
    yf, yb = -0.52, 1.7
    K.put(im.box(x0 - 0.04, x1 + 0.04, yf, yb, z - 0.05, z), "cap")
    K.put(im.box(x0 - 0.04, x1 + 0.04, yf, yb, z - 0.20, z - 0.05), "capF")
    K.put(im.box(x0 + 0.05, x1 - 0.05, yf + 0.04, yb, z - 0.27, z - 0.20), "trim")
    n = max(1, round((x1 - x0) / 1.6))
    for k in range(n + 1):
        cx = x0 + 0.22 + (x1 - x0 - 0.44) * k / n
        K.disc(cx, z - 0.125, 0.045, yf - 0.03, yf, "trim", 12)
    # arc underneath, like a slice of a sundial
    R = (x1 - x0) * 0.62
    cx = (x0 + x1) / 2
    a = math.asin(min(0.98, (x1 - x0) * 0.40 / R))
    drop = R * math.cos(a)
    K.ring(cx, z - 0.27 + drop, R - 0.02, R + 0.10, yf + 0.10, yf + 0.40, "iron", -math.pi / 2 - a, -math.pi / 2 + a)
    m = max(3, int((x1 - x0) * 0.8))
    for k in range(1, m):
        t = -math.pi / 2 - a + 2 * a * k / m
        xx = cx + R * math.cos(t)
        zz = z - 0.27 + drop + R * math.sin(t)
        if z - 0.27 - zz > 0.05:
            K.put(im.box(xx - 0.03, xx + 0.03, yf + 0.14, yf + 0.34, zz, z - 0.25), "iron")
    for s in (x0 + 0.35, x1 - 0.35):   # hung from above
        K.chain(s, 1.2, z + 0.10, top)
        K.put(im.cylinder((s, 1.2, z), (s, 1.2, z + 0.14), 0.13, 0.08, n=14), "iron")
