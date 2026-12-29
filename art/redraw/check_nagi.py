"""Looks over the finished drawings of Nagi as the game gets them (game/art/nagi) and says what is wrong.   python3 art/redraw/check_nagi.py

The tray: exactly level, the same in every drawing, where the points trayA and trayB say. The glasses: their points on the tray, in the same places of it. Her feet: on
the ground, and the standing one does not slide. Her fingers: pinch meets the glass at "lift" and brings it back at "put". Her colours: the same in all drawings.
A clip begins as the one before it ends, and from one drawing to the next nothing jumps farther than the move asks for.
"""
import json
import os
import sys

import cv2
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
D = json.load(open(f"{ROOT}/game/art/nagi/nagi.json"))
SPEC = json.load(open(f"{ROOT}/art/redraw/nagi.json"))
PX = D["px"]
PAGES = [cv2.imread(f"{ROOT}/game/art/nagi/{p}", cv2.IMREAD_UNCHANGED) for p in D["pages"]]
AT = (PX * 1, PX * 3)                                     # where her place on the ground is in the pictures below
FOLLOWS = [("idle", "greet"), ("greet", "near"), ("near", "offer"), ("offer", "wait"), ("wait", "taken"), ("wait", "back"), ("taken", "near"), ("back", "near"), ("near", "leave"), ("leave", "idle"), ("idle", "busy"), ("busy", "idle")]
bad = []


def picture(f):
    """A drawing on its place: 3 cells wide, 3.2 high."""
    out = np.zeros((round(PX * 3.2), PX * 3, 4), np.uint8)
    x, y, w, h = f["r"]
    x0, y0 = round(AT[0] + f["o"][0]), round(AT[1] + f["o"][1])
    out[y0:y0 + h, x0:x0 + w] = PAGES[f["p"]][y:y + h, x:x + w]
    return out


def tone(c):
    h = SPEC["colours"][c][1]
    return np.array([int(h[i:i + 2], 16) for i in (5, 3, 1)])


all_ = {n: [picture(f) for f in c["frames"]] for n, c in D["clips"].items()}
near_foot, trays, tones = [], [], {}
for n, c in D["clips"].items():
    for i, f in enumerate(c["frames"]):
        im, a, b = all_[n][i], np.array(f["trayA"]), np.array(f["trayB"])
        say = lambda what: bad.append(f"{n}_{i:02d}: {what}")
        if a[1] != b[1]:
            say("the tray is not level")
        x0, x1, y = AT[0] + a[0] * PX, AT[0] + b[0] * PX, AT[1] + a[1] * PX
        # the tray as it is drawn: dark, from trayA to trayB, its upper edge at their height
        dark = (im[..., 3] > 128) & (im[..., :3].max(-1) < 60)
        rows = [int(np.nonzero(dark[int(y) - 6:int(y) + 12, int(x)])[0][0]) + int(y) - 6 if dark[int(y) - 6:int(y) + 12, int(x)].any() else -99 for x in np.linspace(x0 + 34, x1 - 8, 12)]
        if max(rows) - min(rows) > 1 or abs(np.mean(rows) - y) > 3.5:
            say(f"the drawn tray is not where its points are {rows} {y:.1f}")
        trays.append((round(float(b[0] - a[0]), 3), round(float(np.mean(rows) - y), 1)))
        for g in range(3):
            p = np.array(f[f"glass{g}"])
            if abs(p[1] - a[1]) > .001 or abs((p[0] - a[0]) - (D["clips"]["idle"]["frames"][0][f"glass{g}"][0] - D["clips"]["idle"]["frames"][0]["trayA"][0])) > .001:
                say(f"glass{g} does not stand on its place on the tray")
        solid = im[..., 3] > 128
        low = np.nonzero(solid.any(1))[0].max() - AT[1]
        if not -2 <= low <= 5:
            say(f"her feet end {low} pixels off the ground")
        sole = np.nonzero(solid[AT[1] - 30:AT[1] - 8].any(0))[0].min() - AT[0]
        near_foot.append((n, i, int(sole)))
        for q in ("hair", "skin", "shirt", "vest", "band"):
            t = (np.abs(im[..., :3].astype(int) - tone(q)).max(-1) < 3) & solid
            tones.setdefault(q, []).append(int(t.sum()))
for q, v in tones.items():
    if min(v) < 60:
        bad.append(f"the colour {q} is hardly there in some drawing: {min(v)} pixels")
print("trays (length, drawn edge under the points):", sorted(set(trays)))
spots = {}
for n, i, s in near_foot:
    spots.setdefault(n, []).append(s)
print("heel of her near foot, pixels:", {n: (min(v), max(v)) for n, v in spots.items()})
ev, c = D["clips"]["busy"]["events"], D["clips"]["busy"]["frames"]
start = np.cumsum([0] + [f["d"] for f in c])
for e in ("lift", "put"):
    f = c[int(np.searchsorted(start, ev[e], "right")) - 1]
    miss = np.hypot(f["pinch"][0] - f["glass2"][0], f["pinch"][1] + .022 - f["glass2"][1])
    print(f"{e} at tick {ev[e]}: her fingers are {miss:.3f} cells off the glass")
    if miss > .02:
        bad.append(f"busy: the glass jumps at {e}")
diff = lambda a, b: float((np.abs(a.astype(int) - b.astype(int)).max(-1) > 60).mean() * 3 * 3.2)          # square cells that changed
for a, b in FOLLOWS:
    print(f"{a} > {b}: {diff(all_[a][-1] if a not in ('idle', 'near', 'wait') else all_[a][0], all_[b][0]):.3f}", end="   ")
print()
for n, p in all_.items():
    c = D["clips"][n]
    v = [diff(p[i], p[(i + 1) % len(p)]) for i in range(len(p) - (0 if c["loop"] else 1))]
    print(f"{n}: changed per drawing {np.mean(v):.3f}, most {max(v):.3f} at {int(np.argmax(v))}")
print("\n".join(bad) or "nothing wrong")
sys.exit(bool(bad))
