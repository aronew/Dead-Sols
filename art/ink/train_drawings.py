"""What moves inside the train, drawing by drawing: the fire of the forge, the small sun of the engine, steam over a cup, and what blows back from the chimneys.
python3 art/ink/train_drawings.py writes art/source/holo/train_*.json (needs shapely).

Every one of them is a loop: the last drawing leads back to the first. And every drawing is as large and as bright as the one before it, so the light in the coach
stays the same: only the shapes move. All is a share of a height, as art/ink/figures.py wants it.
"""
import json
import math
import os

import shapely
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
wave = lambda t: math.sin(math.tau * t)


def smooth(pts, n=6, closed=True):
    P, m, out = list(pts), len(pts), []
    for i in range(m if closed else m - 1):
        a, b, c, d = (P[(i + k) % m] if closed else P[min(max(i + k, 0), m - 1)] for k in (-1, 0, 1, 2))
        for j in range(n):
            t = j / n
            out.append(tuple(0.5 * (2 * b[k] + (c[k] - a[k]) * t + (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k]) * t * t + (3 * b[k] - a[k] - 3 * c[k] + d[k]) * t ** 3) for k in (0, 1)))
    return out if closed else out + [tuple(P[-1])]


def whole(pts):
    g = Polygon(pts)
    return g if g.is_valid else g.buffer(0)


def shares(g, high, fine=0.004):
    out = []
    for p in shapely.get_parts(g.simplify(fine)):
        if p.geom_type == "Polygon" and p.area > 0.0006:
            out.append([[[round(x / high, 5), round(z / high, 5)] for x, z in list(r.coords)[:-1]] for r in (p.exterior, *p.interiors) if Polygon(r).area > 0.0006])
    return out


def write(name, about, high, beat, poses, fine=0.004):
    """poses: for every drawing {tone: shape}, in cells. A tone lies under the next one, so what is see-through never lies twice."""
    done = []
    for q in poses:
        tones = {}
        for t in list(q):
            over = unary_union([q[u] for u in list(q)[list(q).index(t) + 1:]]) if list(q).index(t) + 1 < len(q) else Polygon()
            tones[t] = shares(q[t].difference(over), high, fine)
        done.append({"tones": tones})
    with open(f"{ROOT}/art/source/holo/{name}.json", "w") as f:
        json.dump({"about": f"{about}, drawn by art/ink/train_drawings.py", "kind": "flat", "beat": beat, "poses": done, "rings": [], "foot": 0, "bends": []}, f, separators=(",", ":"))
    print(name, len(done), "drawings,", sum(len(r) for q in done for v in q["tones"].values() for s in v for r in s), "corners")


# ------------------------------------------------------------ the fire
def tongue(x, h, w, lean, curl=0.0):
    """One flame: a broad foot, hollow flanks, a tip that bends and curls. lean, curl: in cells."""
    wide = ((0.0, 0.92), (0.10, 1.04), (0.22, 0.96), (0.36, 0.72), (0.50, 0.47), (0.64, 0.30), (0.78, 0.18), (0.90, 0.08))
    mid = lambda v: x + lean * v ** 1.8 + curl * math.sin(2.6 * v) * v
    l = [(mid(v) - w * k, h * v) for v, k in wide]; r = [(mid(v) + w * k * 0.94, h * v) for v, k in wide]
    return whole(smooth([(x - 0.8 * w, -0.05)] + l + [(mid(1.0), h)] + r[::-1] + [(x + 0.8 * w, -0.05)], 6))


FLAMES = [(-1.36, 0.40, 0.24, 0.16, 0.0), (-0.98, 0.78, 0.31, 0.24, 0.35), (-0.52, 0.52, 0.27, -0.18, 0.7), (-0.08, 1.05, 0.40, -0.22, 0.15), (0.42, 0.60, 0.28, 0.26, 0.55), (0.82, 0.88, 0.33, 0.20, 0.9), (1.28, 0.44, 0.25, -0.20, 0.4)]


def fire(t):
    out, mid, core = [], [], []
    for x, h, w, l, s in FLAMES:
        h1, l1 = h * (1 + 0.13 * wave(t + s)), l + 0.13 * wave(t + s + 0.2)
        c = 0.16 * wave(t + s + 0.45)
        out.append(tongue(x, h1, w, l1, c))
        mid.append(tongue(x + 0.02, h1 * 0.62, w * 0.62, l1 * 0.6, c * 0.6))
        if h > 0.6:
            core.append(tongue(x + 0.02, h1 * 0.34, w * 0.40, l1 * 0.3, c * 0.3))
    for x, s in ((-0.62, 0.1), (0.30, 0.45), (0.98, 0.8)):      # what comes loose and rises
        u = (t + s) % 1.0
        z, k = 0.66 + 0.62 * u, 0.13 * math.sin(math.pi * min(1.0, u * 1.15)) + 0.012
        a = x + 0.10 * wave(u + s)
        out.append(whole(smooth([(a - 0.5 * k, z), (a + 0.35 * k, z + 0.45 * k), (a - 0.2 * k, z + 1.5 * k), (a + 0.75 * k, z + 0.6 * k), (a + 0.5 * k, z - 0.2 * k)], 4)))
    ground = box(-3, 0, 3, 3)
    return {"deep": unary_union(out).intersection(ground), "mid": unary_union(mid).intersection(ground), "light": unary_union(core).intersection(ground)}


# ------------------------------------------------------------ the small sun: 1 high. Its edge boils, its heart is still
def sun(t):
    def edge(r, much, n, way):
        q = []
        for i in range(180):
            a = math.tau * i / 180
            k = r + much * math.sin(n * a + way * math.tau * t) * (0.75 + 0.25 * math.sin(2 * a))
            q.append((k * math.cos(a), 0.5 + k * math.sin(a)))
        return whole(q)
    heart = whole([(0.325 * math.cos(math.tau * i / 72), 0.5 + 0.325 * math.sin(math.tau * i / 72)) for i in range(72)])
    return {"mid": edge(0.460, 0.012, 10, 1), "light": heart}


# ------------------------------------------------------------ steam over a cup: 1 high
def wisp(t):
    out = []
    for x, z0, z1, w, s in ((0.0, 0.0, 1.0, 0.085, 0.0), (0.27, 0.16, 0.74, 0.060, 0.30)):
        n, l, r = 24, [], []
        for i in range(n + 1):
            u = i / n
            z = z0 + (z1 - z0) * u
            c = x + (0.03 + 0.075 * u) * wave(1.15 * u - t + s)
            k = w * math.sin(math.pi * u ** 0.75) + 0.001
            l.append((c - k, z)); r.append((c + k, z))
        out.append(whole(l + r[::-1]))
    return {"mid": unary_union(out)}


# ------------------------------------------------------------ what a chimney leaves behind while the train rides: round heads that run back, grow and thin out
def trail(long, k, step=0.62):
    """long: how far it reaches, to the left. k: how thick."""
    size = (1.0, 0.72, 1.16, 0.84)

    def one(t):
        body, heart = [], []
        n = math.ceil(long / (step * k)) + 5
        for i in range(-4, n):
            x = (i + 4 * t) * step * k
            if x < -0.1 or x > long:
                continue
            u = max(x, 0.0) / long
            grow = 0.30 + 0.32 * min(1.0, u * 2.4)
            r = k * grow * size[i % 4] * (1.0 - u ** 3)
            z = k * (0.10 + 1.05 * (1 - math.exp(-6 * u)) + 0.30 * u) + 0.05 * k * (1 if i % 2 else -1)
            if r < 0.03:
                continue
            body.append(shapely.affinity.scale(Point(-x, z).buffer(r, 10), 1.35, 1.0))
            if 0.05 < u < 0.62:
                heart.append(shapely.affinity.scale(Point(-x + 0.10 * r, z + 0.16 * r).buffer(r * 0.62 * (1 - (u / 0.62) ** 3) * min(1.0, (u - 0.05) / 0.12) + 0.001, 9), 1.5, 0.9))
        return {"deep": unary_union(body), "mid": unary_union(heart).intersection(unary_union(body))}
    return one


if __name__ == "__main__":
    write("train_fire", "the fire of the forge in the train", 1.2, 7, [fire(i / 7) for i in range(7)])
    write("train_sun", "the small sun of the engine of the train", 1.0, 6, [sun(i / 8) for i in range(8)], 0.0008)
    write("train_wisp", "steam over something hot", 1.0, 6, [wisp(i / 8) for i in range(8)], 0.002)
    write("train_smoke", "smoke of the forge that blows back over the train", 2.2, 12, [trail(13.0, 1.1)(i / 6) for i in range(6)], 0.012)
    write("train_steam", "steam of the engine that blows back over the train", 1.8, 12, [trail(8.0, 0.85)(i / 6) for i in range(6)], 0.012)
