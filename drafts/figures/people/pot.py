#!/usr/bin/env python3
"""pot.py: the cook's pot with the ladle in it and the box of chopsticks beside it (cook_pot.json), and the steam over it (steam.json).
All points are read off the reference picture oldtown.png: x and y in its pixels, counted from pixel (36, 630), y down. The counter lies at y 82.5."""
import sys
from lib import *
import cook
X0, Y0, FOOT, MID = 36, 630, 82.5, 54.0
POT, STEAM = 48.0, 48.0                              # their heights in its pixels (the cook has 82)
def kit(xm, yf, high):
    u = 1 / high; P = lambda x, y, *r: ((x - xm) * u, (yf - y) * u, *[(-v if isinstance(v, (int, float)) else v) for v in r])
    return u, P, (lambda *p: shape([P(*q) for q in p])), (lambda *p: curve([P(*q) for q in p]))
OUT, IN, FINE = 1.05, .78, .5

def pot():
    U, P, A, C = kit(MID, FOOT, POT); c, l, t = [], [], []
    def hide(g): l.append((None, g)); t.append((None, g))
    def put(tone, g, w=OUT):
        c.append((tone, g)); hide(g)
        if w: l.append(("line", outline(g, w * U)))
        return g
    tint = lambda tone, g, on: c.append((tone, both(g, on))); R = lambda x0, y0, x1, y1: box(*P(x0, y1), *P(x1, y0))
    # ---- ladle: its bowl is in the soup, the handle leans on the rim
    way = curve([P(*q) for q in ((70.0, 62.0), (72.6, 52.0), (75.2, 42.6), (76.6, 38.2), (78.6, 36.3), (80.6, 37.4), (80.6, 39.4))]); h = tube(way, [(0, 1.0 * U), (.7, .95 * U), (.86, 1.05 * U), (1, .9 * U)]); put("light", h); tint("deep", less(h, move(h, -.55 * U, .35 * U)), h)
    # ---- chopsticks in their box
    for a, b, tone in (((8.0, 70), (5.6, 54.6), "mid"), ((10.0, 70), (9.3, 53.6), "light"), ((12.4, 70), (12.4, 53.0), "mid"), ((14.4, 70), (15.2, 53.6), "light"), ((16.4, 70), (18.8, 53.4), "mid")): put(tone, tube(np.array([P(*a), P(*b)]), [(0, .62 * U), (1, .82 * U)]), .66)
    b = put("mid", A((5.4, 65.4, "c"), (19.8, 65.4, "c"), (19.4, 90, "c"), (5.8, 90, "c"))); tint("deep", R(4, 67.6, 14.2, 90), b); tint("light", R(4, 60, 21, 67.0), b); t.append(("trace", both(pen(C((4, 67.6), (12, 67.6), (21, 67.6)), FINE * U), b)))
    # ---- the pot: handle, body in vertical bands as steel shines, neck, rim
    hd = tube(bent([P(*q) for q in ((82, 62.2), (89.6, 62.2), (91.6, 64.8), (89.6, 67.4), (82, 67.4))], 2.2 * U), [(0, 1.0 * U), (1, 1.0 * U)]); put("light", hd); tint("deep", less(hd, move(hd, 0, .7 * U)), hd)
    body = put("deep", A((26.0, 57.5, "c"), (84.5, 57.5, "c"), (84.5, 90, "c"), (26.0, 90, "c")))
    for x0, x1, tone in ((25, 28.9, "light"), (31.4, 38.2, "mid"), (52.8, 62.2, "mid"), (62.2, 70.4, "light"), (70.4, 75.2, "mid"), (81.9, 86, "light")): tint(tone, R(x0, 50, x1, 95), body)
    tint("deep", R(20, 55, 90, 60.4), body); t.append(("trace", both(pen(C((24, 60.4), (55, 60.4), (87, 60.4)), FINE * U), body)))
    rim_ = put("light", fill(only(R(22.6, 54.4, 85.6, 57.7).buffer(-1.0 * U).buffer(1.0 * U, 24)), .1 * U)); tint("mid", less(rim_, move(rim_, 0, 1.15 * U)), rim_)
    ground = box(-3, 0, 3, 3); T = cut([(k, both(g, ground)) for k, g in c], tol=.00012); d = cut([(k, both(g, ground)) for k, g in l], tol=.00016)["line"]; s = cut([(k, both(g, ground)) for k, g in t], tol=.00016).get("trace", [])
    return cut([(k, g) for k, v in T.items() for g in v] + [("line", less(shapely.union_all(s), shapely.union_all(d)))] + [("line", g) for g in d], tol=.00012)

def steam():
    """Three depths of haze: the whole cloud, its thicker inside, the bright foot over the pot."""
    U, P, A, C = kit(57.0, 54.0, STEAM)
    all_ = [A((34.6, 56, "c"), (34.8, 50.5), (36.6, 46.4), (40.6, 42.0), (45.5, 38.6), (48.6, 35.0), (52.6, 32.6), (55.2, 29.6), (55.6, 25.6), (56.6, 21.0), (59.0, 15.0), (61.4, 10.4), (65.6, 7.6), (70.4, 6.6), (74.6, 8.2), (75.6, 11.4), (74.2, 14.8), (72.8, 18.0), (73.0, 21.6), (75.6, 26.0), (76.0, 32.0), (72.0, 37.2), (67.6, 38.6), (64.6, 41.6), (63.6, 45.4), (65.6, 49.0), (67.8, 56, "c")),
            A((46.0, 18.8), (47.8, 14.8), (52.0, 12.7), (57.0, 13.6), (61.0, 17.0), (59.6, 22.0), (55.0, 24.8), (49.6, 24.0)), A((72.4, 22.4), (76.4, 23.0), (80.2, 26.0), (82.0, 30.4), (80.6, 35.0), (76.6, 38.2), (72.0, 37.6), (69.0, 33.0), (69.4, 26.4)),
            A((31.6, 42.6), (32.8, 38.2), (36.6, 35.2), (41.0, 35.0), (44.4, 38.0), (45.2, 43.0), (42.6, 48.6), (37.6, 50.6), (33.4, 47.6)), A((62.6, 46.8), (65.4, 44.6), (68.4, 45.2), (69.4, 48.2), (68.6, 52.0), (66.4, 54.0), (63.4, 52.4))]
    big = fill(join(*all_), .22 * U)
    mid = join(A((33.0, 56, "c"), (34.0, 50.0), (37.6, 45.2), (42.4, 41.0), (47.0, 37.6), (51.4, 34.4), (55.4, 31.4), (57.0, 26.4), (58.4, 21.0), (61.4, 16.4), (65.8, 14.6), (69.6, 16.6), (71.0, 21.0), (72.4, 26.6), (71.4, 32.6), (67.2, 36.6), (63.6, 40.4), (62.4, 45.0), (64.4, 49.8), (69.0, 56, "c")), A((70.0, 27.0), (73.8, 25.0), (78.0, 26.8), (79.6, 31.0), (77.2, 35.0), (72.6, 35.4), (69.6, 32.0)))
    light = A((34.0, 56, "c"), (36.6, 50.6), (40.4, 46.0), (45.6, 42.2), (50.6, 38.8), (55.0, 35.4), (59.2, 34.0), (61.6, 36.4), (60.6, 41.0), (59.6, 45.6), (61.6, 50.0), (66.0, 56, "c"))
    g = box(-3, 0, 3, 3); return cut([("deep", both(big, g)), ("mid", both(fill(mid, .3 * U), both(big, g))), ("light", both(light, both(mid, g)))], tol=.00025)
SWAY = [dict(what="the whole cloud", at=[-.1, 0.0], way=[.12, 1], long=.95, degrees=3.6, seconds=9.5, late=0.0), dict(what="its upper half", at=[.02, .46], way=[.1, 1], long=.42, degrees=5.0, seconds=6.7, late=.3), dict(what="its crown", at=[.16, .72], way=[.25, 1], long=.28, degrees=4.0, seconds=5.3, late=.62)]
STEEL = {"deep": ["#7a5a3d", 1], "mid": ["#b9804a", 1], "light": ["#f6cb7f", 1], "line": [cook.INKS["line"], 1]}
HAZE = {"deep": ["#c79a6c", .34], "mid": ["#d2a273", .52], "light": ["#dfab7c", .70]}

if __name__ == "__main__":
    k = lambda c: ", ".join(f"{t} {v[0]}" + (f" alpha {v[1]}" if v[1] < 1 else "") for t, v in c.items())
    save("cook_pot", f"The cook's steel pot with the ladle in it and the box of chopsticks beside it (oldtown.png, x 0.022 to 0.078). z 0 is the counter's edge. In the picture it is {POT / 82:.3f} of the cook's height high and stands {(134 + 46 - X0 - MID) / 82:.3f} of his height to the left of him (middle to middle). Colours: {k(STEEL)}.", tones=pot())
    save("steam", f"Steam over the cook's pot (oldtown.png), see-through: deep is the thinnest haze, light the bright foot. It stands on the pot's rim: its height is {STEAM / 82:.3f} of the cook's, its foot {(FOOT - 54.0) / 82:.3f} of his height over the counter, its middle {(134 + 46 - X0 - 57) / 82:.3f} to the left of his; drawn behind the pot. Colours: {k(HAZE)}.", tones=steam(), bends=SWAY, foot=.03)
    def scene(img, X, Z, H, t=0.0, who=True):
        """X: the cook's middle, Z: the counter's edge, H: his height in pixels."""
        a = page(img.shape[1], img.shape[0], "#000000"); f = load("steam"); zf = Z - (FOOT - 54.0) / 82 * H; h = STEAM / 82 * H; b = img.copy(); paint(b, shapes(f, 0, t), HAZE, X - (134 + 46 - X0 - 57) / 82 * H, zf, h)
        fade = np.clip((zf - np.arange(img.shape[0]) - .5) / h / f["foot"], 0, 1)[:, None, None] ** .8; img += (b - img) * fade
        paint(img, shapes(load("cook_pot")), STEEL, X - (134 + 46 - X0 - MID) / 82 * H, Z, POT / 82 * H)
        if who: cook.show(img, X, Z, H, t)
        return img
    K = 11; x0, y0, w, h = X0 + 2, Y0 + 2, 96, 86; his = part("oldtown", x0 / 1672, (x0 + w) / 1672, y0 / 941, (y0 + h) / 941, K)[:h * K, :w * K]; ours = page(w * K, h * K, "#3a2f20"); Z = (Y0 + FOOT - y0) * K; scene(ours, (180 - x0) * K, Z, 82 * K, who=False); ours[int(Z):] = rgb("#c9953e")
    beside([his, ours], HERE + "/compare_pot.png")
    i = cv2.cvtColor(cv2.imread(LOC + "oldtown.png"), cv2.COLOR_BGR2RGB).astype(np.float32); m = i.copy(); m[636:713, 38:214] = np.array([57, 47, 31]); m[629:636, 185:214] = np.array([57, 47, 31]); scene(m, 180, 713, 82); m[713:] = i[713:]; big = lambda c: cv2.resize(np.clip(c, 0, 255), None, fx=5, fy=5, interpolation=cv2.INTER_CUBIC)
    beside([big(i[602:742, 30:285]), big(m[602:742, 30:285])], HERE + "/compare_cook_place.png")
    im = [page(1150, 760, "#3a2f20") for _ in range(4)]; [scene(q, 800, 740, 560, t=v) for q, v in zip(im, (0, 2.2, 4.4, 6.6))]; write(HERE + "/work/scene_times.png", np.vstack([np.hstack(im[:2]), np.hstack(im[2:])]))
    img = page(2000, 1130, "#3a2f20"); scene(img, 1430, 1070, 930); img[1070:] = rgb("#c9953e"); write(HERE + "/show_cook_scene.png", img)
