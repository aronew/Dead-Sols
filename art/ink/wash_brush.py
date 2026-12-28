"""What moves in the tram wash: the brush while it turns, and a bubble. python3 art/ink/wash_brush.py writes art/source/holo/wash_brush.json and wash_bubble.json
(needs shapely).

An upright roll of bristles, skirt over skirt, every fourth one pale. It is drawn POSES times, and in every drawing the strands stand a little further round.
Four strands on it looks as it did before, so the last drawing leads back to the first. All is a share of its height, as art/ink/figures.py wants it.
"""
import json
import math
import os
import random

import shapely
from shapely.geometry import Polygon

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
HIGH, WIDE = 4.10, 0.56                                  # in cells, as it hangs in the hall
SKIRTS, STRANDS = 13, 40                                 # one over the other, and once round
POSES, BEAT = 6, 8
INK = 0.016


def brush(turned):
    """turned: by so many strands."""
    h = HIGH / SKIRTS
    tones = {"light": Polygon(), "mid": Polygon(), "line": Polygon()}
    for i in range(SKIRTS):                              # from below: the next one hangs over it
        q = random.Random(i * 7 + 3)
        low, high = i * h - 0.05 * h, (i + 1) * h + 0.34 * h
        long = [q.uniform(-0.035, 0.035) for _ in range(4)]
        from_ = q.uniform(0, 4)
        edge, strokes = [], []
        for k in range(-STRANDS // 4 - 5, STRANDS // 4 + 6):
            at = k + (turned + from_) % 1.0
            mine = (k - math.floor(turned + from_)) % 4
            t = math.tau * at / STRANDS
            if abs(t) >= math.pi / 2:
                continue
            x = WIDE * math.sin(t)
            edge.append((x * (1.03 if mine % 2 else 0.97), low + (0.0 if mine % 2 else 0.26 * h) + long[mine]))
            if mine == 1 and abs(t) < 1.25:              # a stroke that runs up from there
                a, b = 0.24, 0.52 + 3.0 * abs(long[0])
                strokes.append([(x * (1 - 0.2 * w), low + (high - low) * w) for w in (a, b)])
        body = Polygon([(-WIDE * 0.98, low + 0.10 * h), *edge, (WIDE * 0.98, low + 0.10 * h), (WIDE * 0.80, high), (-WIDE * 0.80, high)])
        body = body if body.is_valid else body.buffer(0)
        rim = body.buffer(INK, join_style="mitre", mitre_limit=1.8)
        ink = rim.difference(body)
        for (x, a), (u, b) in strokes:
            ink = ink.union(Polygon([(x - 0.009, a), (x + 0.009, a), (u, b)]))
        for t in tones:
            tones[t] = tones[t].difference(rim)
        tones["line"] = tones["line"].union(ink)
        t = "light" if i % 4 == 2 else "mid"
        tones[t] = tones[t].union(body.difference(ink))
    return {t: shares(g) for t, g in tones.items()}


def shares(g):
    out = []
    for p in shapely.get_parts(g.simplify(0.004)):
        if p.geom_type == "Polygon" and p.area > 0.0002:
            out.append([[[round(x / HIGH, 5), round(z / HIGH, 5)] for x, z in list(r.coords)[:-1]] for r in (p.exterior, *p.interiors) if Polygon(r).area > 0.0002])
    return out


def bubble():
    """A thin ring, a film one can see through, and the window of the hall in it."""
    ring = lambda r, a, b, n: [(round(r * math.cos(math.radians(a + (b - a) * i / n)), 4), round(0.5 + r * math.sin(math.radians(a + (b - a) * i / n)), 4)) for i in range(n + 1)]
    out, inside = ring(0.50, 0, 360, 24)[:-1], ring(0.45, 0, 360, 24)[:-1]
    glint = ring(0.36, 100, 165, 5) + ring(0.24, 165, 100, 5)
    return {"line": [[out, inside]], "light": [[inside, glint]], "mid": [[glint]]}


def write(name, about, **what):
    with open(f"{ROOT}/art/source/holo/{name}.json", "w") as f:
        json.dump({"about": f"{about}, drawn by art/ink/wash_brush.py", "kind": "flat", **what, "rings": [], "foot": 0, "bends": []}, f, separators=(",", ":"))


if __name__ == "__main__":
    poses = [{"tones": brush(4 * i / POSES)} for i in range(POSES)]
    write("wash_brush", "a brush of the tram wash", beat=BEAT, poses=poses)
    write("wash_bubble", "a bubble of soap", tones=bubble())
    print(sum(len(r) for p in poses for v in p["tones"].values() for s in v for r in s), "corners in", POSES, "drawings")
