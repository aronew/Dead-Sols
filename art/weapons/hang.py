"""Hanging in the air on her own fire (the drink Hang Time): her body with the red SMG pointing down ahead of her, bent out of finished drawings.

  python3 art/weapons/hang.py                                   her body: art/paintover/hero_smg/body/hang*.png
  python3 art/weapons/arm.py hero_smg hang_far,hang,hang_near   lays the gun in, as always

The legs, the back and the raised hand are those of the end of a jump and the beginning of a fall. The arm with the gun is cut out along its own lines, turned
down about the shoulder and laid on again, and her head looks after it. The joints of the 3D pose (art/blender/clips_hero_smg.py: _hang) say how far. How a
drawing is cut and bent: low.py.
"""
import json

import cv2
import numpy as np

import arm
import low
from low import BODIES, ROOT, WIN, about, bent, bones, cut, fill, px, smooth, spec_of, stiff, stroke, turned

WHO = "hero_smg"
FROM = [("apex", 2, (0, -4), (7, 5)), ("fall", 0, (0, 0), (0, 0)), ("fall", 1, (4, -5), (2, 2))]      # the drawings, and how far collar and shoulder are off in each of them
num = {n: k + 2 for k, n in enumerate(spec_of(WHO)["colours"])}
NAPE = 99                                              # her neck behind the collar, until it is known what of it shows
low.ROOM = 700, 380, 1700, 1740                        # where on the sheet there is anything of her

# Where the pieces are cut in the second of them, in pixels of the sheet.
SLEEVE = [(1106, 726), (1150, 724), (1172, 724), (1188, 716), (1230, 725), (1300, 725), (1560, 650), (1620, 900), (1300, 862), (1200, 846), (1166, 837), (1130, 832), (1114, 822), (1106, 806)]
COLLAR = [(1010, 650), (1030, 649), (1062, 650), (1098, 660), (1128, 675), (1160, 689), (1186, 703), (1182, 721), (1166, 724), (1100, 721), (1060, 716), (1020, 712), (1010, 705)]
HEAD = [(820, 400), (1260, 400), (1260, 700), (1200, 692), (1150, 686), (1136, 681), (1124, 676), (1098, 664), (1062, 654), (1040, 652), (1000, 652), (900, 640), (890, 600)]
ARM = [(700, 380), (912, 380), (912, 640), (960, 700), (940, 860), (700, 860)]                  # the raised hand comes close to her hair: it does not belong to it


def off(line, by):
    return [(x + by[0], y + by[1]) for x, y in line]


def tidy(m, seam):
    """Her neck gets a line where nothing covers it; threads of the old line along the seam under the collar and crumbs beside her go away."""
    there = (m > 0).astype(np.uint8)
    near = cv2.dilate(1 - there, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (17, 17))) > 0
    m[near & (m == NAPE)] = 1
    m[m == NAPE] = num["skin_shade"]
    at = np.zeros_like(m)
    fill(at, seam, 1)
    whole = cv2.morphologyEx(there, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))
    m[(at > 0) & (whole == 0)] = 0
    n, part, about_it, _ = cv2.connectedComponentsWithStats((m > 0).astype(np.uint8), connectivity=8)
    for i in range(1, n):
        if about_it[i, cv2.CC_STAT_AREA] < 4000:
            m[part == i] = 0
    return m


def drawing(k, J):
    clip, i, neck, shoulder = FROM[k]
    m = arm.body(BODIES % WHO, f"{clip}_{i:02d}", WIN)
    r = {n: px(v) for n, v in json.load(open(f"{ROOT}/build/raw/{WHO}/{clip}.json"))["anchors"][i]["joints"].items()}
    j = {n: px(v) for n, v in J.items()}
    sleeve, collar = cut(m, off(SLEEVE, shoulder)), cut(m, off(COLLAR, neck))
    head = cut(m, off(HEAD, neck), [ARM])
    body = m.copy()
    body[(sleeve > 0) | (head > 0)] = 0
    # her side, where the sleeve lay before it, and her neck, all the way down into the collar
    fill(body, off([(1100, 724), (1150, 726), (1160, 760), (1160, 836), (1128, 838), (1100, 810)], shoulder), num["cream"])
    nape = np.zeros_like(m)
    fill(nape, off([(1040, 640), (1100, 640), (1165, 650), (1160, 700), (1090, 706), (1050, 690)], neck), NAPE)
    # the round of her shoulder goes on under the collar
    stroke(sleeve, off([(1112, 725), (1140, 722), (1164, 722), (1178, 726), (1190, 738)], shoulder), 6, (0.3, 1.0))
    # the arm: still at the shoulder, turned as a whole from the middle of the sleeve on
    a, t = r["shoulderN"], turned(r["wristN"] - r["shoulderN"], j["wristN"] - j["shoulderN"])
    x0 = a[0] - 24
    out = np.zeros_like(m)

    def put(piece):
        out[piece > 0] = piece[piece > 0]
    put(body)
    look = turned(r["top"] - r["neck"], j["top"] - j["neck"])
    put(nape)
    put(bent(head, stiff(about(look, r["neck"], j["neck"]))))
    put(collar)
    put(bent(sleeve, bones([about(0, a, a), about(t, a, a)], lambda x, y: [1 - (w := smooth(x, x0, x0 + 92)), w])))
    put(collar)
    return tidy(out, off([(1108, 690), (1210, 690), (1210, 750), (1108, 750)], neck))


def main():
    for clip in ("hang_far", "hang", "hang_near"):
        for i, a in enumerate(json.load(open(f"{ROOT}/build/raw/{WHO}/{clip}.json"))["anchors"][:len(FROM)]):
            arm.keep(BODIES % WHO, f"{clip}_{i:02d}", drawing(i, a["joints"]), WIN)
    print("bodies: ok")


if __name__ == "__main__":
    main()
