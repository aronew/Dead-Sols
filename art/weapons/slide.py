"""The knee slide of all her other weapons, out of the seven drawings the red SMG has (art/paintover/hero_smg/body/slide_*.png).

  python3 art/weapons/slide.py bodies          her body for everybody: art/paintover/hero/body/slide_*.png, and for the twin blades a second one,
                                               whose trailing hand is closed: art/paintover/hero_twin/body/slide_*.png
  python3 art/weapons/arm.py hero_giant slide  lays a weapon in, as always
  python3 art/weapons/slide.py katana          the same for the katana, which has no plate of its own size and colours in this set
  python3 art/weapons/slide.py katana low      the same for the clip `low`, whose bodies come from low.py

In those seven drawings she holds an upright rod. A gun hides what it leaves behind above and below her fist, a sword does not: here the rod
goes with its whole outline. The closed hand comes from another finished drawing of the twin blades. Nothing is drawn anew.
"""
import json
import os
import sys

import cv2
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path[:0] = [HERE, f"{ROOT}/art/ink", f"{ROOT}/art/redraw"]
import arm  # noqa: E402
import ink  # noqa: E402
import lay  # noqa: E402
from layout import meta, spec_of  # noqa: E402

N = 7
BODIES = f"{ROOT}/art/paintover/%s/body"
LINE = 9                                               # how wide the line around a hand is, in pixels of a body (576 to a cell)
# The hand that trails behind her, for the twin blades. Drawing: (the drawing of hero_twin the fist comes from, there its wrist and the middle of
# her cuff, here the same two places). All in pixels of a body on the sheet of the render.
FISTS = {
    0: ("atk1_00", (1211, 1182), (1119, 1118), (1168, 1253), (1073, 1208)),
    1: ("run_stop_02", (886, 1157), (896, 1047), (679, 1479), (689, 1383)),
    2: ("run_stop_00", (778, 1113), (824, 1035), (535, 1526), (605, 1416)),
    3: ("run_stop_00", (778, 1113), (824, 1035), (527, 1533), (596, 1429)),
    4: ("run_stop_00", (778, 1113), (824, 1035), (541, 1530), (606, 1425)),
    5: ("run_stop_02", (886, 1157), (896, 1047), (883, 1384), (894, 1274)),
}


def numbers(spec):
    return {n: k + 2 for k, n in enumerate(spec["colours"])}


def bare_fist(marks, at, num, r):
    """No rod in this fist any more, and no trace of it: around her hand only what is hers, with an even line."""
    yy, xx = np.ogrid[:marks.shape[0], :marks.shape[1]]
    here = (xx - at[0]) ** 2 + (yy - at[1]) ** 2 < r * r
    out = marks.copy()
    out[here & np.isin(out, [num["hilt"], num["guard"]])] = 1
    hand = np.isin(out, [num["skin"], num["skin_shade"]]).astype(np.uint8)
    n, comp, stat, mid = cv2.connectedComponentsWithStats(hand, connectivity=8)
    big = (stat[:, 4] > 700) | (stat[:, 4] > 40) & (mid[:, 0] > at[0] + 15)            # specks of skin on the rod go with it, her fingertips stay
    big[0] = False
    hand = big[comp]
    others = (out > 1) & ~np.isin(out, [num["skin"], num["skin_shade"]])
    n, comp, stat, _ = cv2.connectedComponentsWithStats(others.astype(np.uint8), connectivity=8)
    others &= (stat[:, 4] > 700)[comp]
    near = cv2.dilate((hand | others).astype(np.uint8), lay.disc(LINE)) > 0
    out[here & (out > 0) & ~hand & ~others] = 1
    out[here & ~near] = 0
    return out


def closed(marks, num, win, i):
    """Her trailing hand as a fist, cut off at the wrist and put on again from another drawing."""
    name, wrist, cuff, to_wrist, to_cuff = FISTS[i]
    other = arm.body(BODIES % "hero_twin", name, win)
    skin = [num["skin"], num["skin_shade"]]
    away = lambda a, b: np.array(a, float) - np.array(b, float)
    unit = lambda v: v / np.linalg.norm(v)

    def hand_of(m, wrist, cuff):
        """The hand beyond the wrist: its skin in one piece, every small one too, with its line."""
        d = unit(away(wrist, cuff))
        yy, xx = np.mgrid[:m.shape[0], :m.shape[1]].astype(np.float32)
        u, v = (xx - wrist[0]) * d[0] + (yy - wrist[1]) * d[1], np.hypot(xx - wrist[0], yy - wrist[1])
        s = np.isin(m, skin) & (u > 0) & (v < 125)
        n, comp, stat, _ = cv2.connectedComponentsWithStats(cv2.dilate(s.astype(np.uint8), lay.disc(6)), connectivity=8)
        first = np.bincount(comp[s & (v < 70)], minlength=n).argmax()
        return s & (comp == first), u
    old, u = hand_of(marks, to_wrist, to_cuff)
    out = marks.copy()
    gone = (cv2.dilate(old.astype(np.uint8), lay.disc(16)) > 0) & (u > 0) & ((marks == 1) | old)
    if i not in (0, 5):                                # nothing but air behind it, and between its fingers
        yy, xx = np.ogrid[:marks.shape[0], :marks.shape[1]]
        gone = (u > 0) & (np.hypot(xx - to_wrist[0], yy - to_wrist[1]) < 125)
        out[gone] = 0
    else:
        around = ~gone & (marks != 1)
        _, lab = cv2.distanceTransformWithLabels((~around).astype(np.uint8), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
        table = np.zeros(lab.max() + 1, np.uint8)
        table[lab[around]] = marks[around]
        out[gone] = table[lab][gone]
        edge = (cv2.dilate((out == 0).astype(np.uint8), lay.disc(5)) > 0) & (cv2.dilate((out > 1).astype(np.uint8), lay.disc(5)) > 0)
        out[gone & edge] = 1                           # the outline of what was behind it goes on
    new, _ = hand_of(other, wrist, cuff)
    a, b = away(wrist, cuff), away(to_wrist, to_cuff)
    t = np.arctan2(b[1], b[0]) - np.arctan2(a[1], a[0])
    c, s = np.cos(t), np.sin(t)
    M = np.array([[c, -s, to_wrist[0] - c * wrist[0] + s * wrist[1]], [s, c, to_wrist[1] - s * wrist[0] - c * wrist[1]]], np.float32)
    size = marks.shape[::-1]
    lit, dark = (cv2.warpAffine((new & (other == k)).astype(np.float32), M, size, flags=cv2.INTER_LINEAR) for k in skin)
    lines = cv2.warpAffine(((other == 1) & (cv2.dilate(new.astype(np.uint8), lay.disc(LINE)) > 0)).astype(np.float32), M, size, flags=cv2.INTER_LINEAR)
    hand = lit + dark > 0.5
    rim = (cv2.dilate(hand.astype(np.uint8), lay.disc(LINE)) > 0) & ~hand & (u > 0)
    out[rim | (lines > 0.5) & (u > 0)] = 1
    out[hand] = np.where(lit >= dark, *skin)[hand]
    return out


def bodies():
    spec, m = spec_of("hero_smg"), meta("hero", "slide")
    num, win = numbers(spec), meta("hero_twin", "slide")["window"]
    k = m["px"] * arm.FINE
    for i in range(N):
        name = f"slide_{i:02d}"
        was = arm.body(BODIES % "hero_smg", name, win)
        ys, xs = np.nonzero(was == num["hilt"])
        marks = bare_fist(was, (xs.mean(), ys.mean()), num, 0.20 * k)
        arm.keep(BODIES % "hero", name, marks, win)
        if i in FISTS:
            arm.keep(BODIES % "hero_twin", name, closed(marks, num, win, i), win)
    print("bodies: ok")


def katana_plate(spec, D):
    """The katana as this set draws it: the shapes of art/blender/hero.py, plain colours, one even line. Bigger, for lay.py."""
    k, tip, line = lay.PX, D["blade"], spec["exact"]["blade"]["line"] * lay.PX / 144
    bow = lambda x: 0.055 * ((x - 0.09) / (tip - 0.09)) ** 2
    xs = [0.09 + (tip - 0.09) * i / 14 for i in range(15)]
    blade = [(x, bow(x) - 0.036 + 0.046 * max(0, (x - tip + 0.12) / 0.12) ** 2) for x in xs] + [(x, bow(x) + 0.016) for x in xs[::-1]]
    parts = [("hilt", [(-0.215, -0.018), (0.07, -0.017), (0.07, 0.015), (-0.215, 0.012)]), ("guard", [(-0.235, -0.020), (-0.210, -0.020), (-0.210, 0.015), (-0.235, 0.013)]), ("blade", blade),
             ("guard", [(0.070, -0.048), (0.091, -0.048), (0.091, 0.048), (0.070, 0.048)])]
    colour = {"blade": spec["exact"]["blade"]["colour"], "guard": spec["exact"]["guard"]["colour"], "hilt": spec["colours"]["hilt"][1]}
    x0, z1 = -0.30, 0.15
    pic, solid = np.zeros((round(0.30 * k), round((tip + 0.36) * k), 3), np.float32), np.zeros((round(0.30 * k), round((tip + 0.36) * k)), np.uint8)
    pic[:] = lay.INK
    for name, shape in parts:
        m = np.zeros(solid.shape, np.uint8)
        cv2.fillPoly(m, [np.round(np.array([((x - x0) * k, (z1 - z) * k) for x, z in shape]) * 16).astype(np.int32)], 1, shift=4)
        pic[cv2.dilate(m, lay.disc(line)) > 0] = lay.INK
        pic[m > 0] = [int(colour[name][j:j + 2], 16) / 255 for j in (1, 3, 5)]
        solid |= m
    solid = cv2.morphologyEx(solid, cv2.MORPH_CLOSE, lay.disc(line * 0.9))        # the lines between its parts belong to it, the one around it comes from lay.py
    lay._kept["katana of hers"] = pic, solid > 0, {"plate": {"size": list(solid.shape[::-1]), "grip": [-x0 * k, z1 * k]}, "thick": 0.014, "line": spec["exact"]["blade"]["line"]}
    return "katana of hers"


def katana(clip="slide"):
    spec, m = spec_of("hero"), meta("hero", clip)
    win, k, num = m["window"], m["px"] * arm.FINE, numbers(spec)
    model = json.load(open(f"{ROOT}/build/raw/hero/colours.txt"))
    for i, a in enumerate(m["anchors"]):
        name = f"{clip}_{i:02d}"
        marks = arm.body(BODIES % "hero", name, win)
        p = ink.read_passes(f"{ROOT}/build/raw/hero/{name}.body.exr")
        solid, size = p["A"] > 0.5, marks.shape[::-1]
        away = cv2.resize(np.where(solid, p["Z"] - 60.0, 1e3).astype(np.float32), size, interpolation=cv2.INTER_NEAREST)
        flat = (ink.to_srgb(p["flat"]) * 255 + 0.5).astype(np.int32)
        skin = np.zeros(solid.shape, bool)
        for n in ("skin", "skinF"):
            skin |= solid & (np.abs(flat - np.array([int(model[n][j:j + 2], 16) for j in (1, 3, 5)])).sum(-1) < 7)
        skin = cv2.resize(skin.astype(np.uint8), size, interpolation=cv2.INTER_NEAREST) > 0
        # where it lies: from her fist through the tip, the back of the blade up
        hand, tip = (np.array(a[n]) for n in ("hand", "tip"))
        A = np.array([*(tip - hand) / m_blade(), 0.0])
        U = np.array([-A[1], A[0], 0.0]) / np.hypot(A[0], A[1])
        fist = [*hand, 0.057 if a["held"].get("other") else -0.05]                    # how deep it lies: as deep as the hand that holds it
        d = arm.slip(marks, skin, solid, [num["skin"], num["skin_shade"]], [fist], win, k)
        at = [hand[0] + d[0], hand[1] + d[1], fist[2]]
        colour, figure = lay.lay(arm.table_of(spec)[marks], marks, [(katana_plate(spec, hero_D()), [at, list(A), list(U)], -0.15, [at])], win, k, away)
        ink.save(f"{ROOT}/art/paintover/hero/{name}.png", ink.down(colour, figure.astype(np.float32), arm.FINE))
    f = f"{ROOT}/build/raw/hero/{clip}.json"            # its other clips know nothing of depths and joints: this one neither
    said = json.load(open(f))
    for a in said["anchors"]:
        a.pop("deep", None), a.pop("joints", None)
    json.dump(said, open(f, "w"))
    print("katana: ok")


def hero_D():
    return {"blade": 1.24}                             # art/blender/hero.py


def m_blade():
    return hero_D()["blade"]


if __name__ == "__main__":
    {"bodies": bodies, "katana": katana}[sys.argv[1]](*sys.argv[2:])
