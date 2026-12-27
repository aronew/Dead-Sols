"""What fit.py cannot know about the finished drawings of the Pole Ferryman, put right in every one of them (ferryman.json: "mend").

It works on the numbers of the colours, four times finer than the finished sprite: 0 ground, 1 ink, 2... the rows of the colour file.
fit.py leaves the untouched numbers in build/redraw/ferryman/labels, with what is needed of the 3D pose, so that the mends can be laid on again,
and the pole with them, without cutting anything out anew and without the renders:

  python3 art/redraw/mend_ferryman.py idle_00 walk        no names: all of them
"""
import glob
import json
import os
import shutil
import sys
from concurrent.futures import ProcessPoolExecutor

import cv2
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
KEPT = f"{ROOT}/build/redraw/ferryman/labels"


def keep(name, whole, win, k):
    import fit
    p = fit.passes(f"{ROOT}/build/raw/ferryman/{name}.body.exr")
    os.makedirs(KEPT, exist_ok=True)
    np.savez_compressed(f"{KEPT}/{name}.npz", out=whole, A=(p["A"] * 255 + 0.5).astype(np.uint8), Z=p["Z"].astype(np.float32).round(3),
                        flat=(fit.ink.to_srgb(p["flat"]) * 255 + 0.5).astype(np.uint8))


def disc(r):
    return cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))


# His head, one for all drawings (they show it in profile in every one but turn_00), traced from walk_00: its outline and what lies in it, in fine pixels
SIZE = 576                                             # of the picture it is traced in; the middle of it lies on the head, neck to top points upwards
HEAD = [(131, 252), (134, 240), (141, 229), (150, 219), (162, 212), (174, 209), (186, 210), (197, 215), (205, 223), (210, 233), (212, 243), (221, 243), (229, 234),
        (241, 225), (258, 217), (280, 212), (300, 212), (318, 215), (333, 220), (346, 229), (359, 238), (371, 250), (381, 264), (389, 279), (395, 293), (399, 309),
        (393, 302), (387, 290), (383, 291), (382, 300), (387, 311), (392, 320), (397, 328), (395, 334), (386, 337), (384, 345), (384, 355), (381, 362), (379, 374),
        (378, 390), (374, 398), (366, 402), (332, 402), (318, 399), (306, 392), (295, 382), (288, 370), (283, 360), (276, 353), (270, 356), (264, 368), (259, 385),
        (257, 398), (249, 398), (247, 384), (241, 376), (233, 369), (223, 381), (214, 395), (208, 399), (208, 391), (215, 376), (226, 362), (214, 350), (206, 338),
        (200, 322), (198, 312), (191, 316), (184, 328), (182, 338), (181, 349), (177, 349), (176, 334), (180, 318), (187, 304), (196, 290), (184, 293), (170, 297),
        (156, 295), (146, 290), (140, 278), (134, 264)]
FACE = [('hair', [(138, 250), (141, 242), (147, 233), (155, 225), (164, 219), (175, 217), (187, 218), (196, 224), (202, 233), (204, 244), (203, 258), (198, 272), (189,
        283), (176, 290), (164, 290), (153, 285), (145, 276), (140, 264)]),
        ('hair_shade', [(139, 264), (150, 269), (165, 267), (180, 259), (192, 250), (205, 243), (204, 258), (198, 272), (189, 283), (176, 290), (164, 290), (153, 285),
        (145, 276)]),
        ('hair', [(204, 290), (205, 278), (210, 262), (219, 248), (231, 235), (246, 226), (262, 220), (280, 218), (300, 218), (314, 220), (320, 225), (313, 231), (305,
        239), (297, 249), (290, 262), (284, 277), (281, 289), (279, 295), (276, 295), (270, 289), (262, 287), (254, 290), (248, 296), (243, 305), (241, 316), (241,
        324), (225, 324), (213, 318), (205, 306)]),
        ('hair_shade', [(205, 304), (213, 316), (226, 322), (241, 322), (244, 332), (252, 341), (262, 347), (268, 350), (262, 358), (257, 368), (252, 378), (244, 370),
        (234, 360), (224, 350), (214, 338), (207, 322)]),
        ('ink', [(288, 243), (281, 250), (272, 264), (264, 280), (266, 283), (275, 268), (283, 254)]),
        ('skin', [(249, 313), (251, 303), (257, 297), (265, 294), (273, 297), (279, 304), (283, 314), (284, 324), (284, 333), (281, 338), (273, 340), (265, 336), (257,
        330), (251, 322)]),
        ('ink', [(256, 307), (262, 301), (270, 303), (275, 311), (271, 312), (266, 307), (262, 309), (265, 316), (270, 323), (276, 327), (274, 331), (266, 328), (260,
        320)]),
        ('skin', [(287, 308), (288, 292), (291, 278), (297, 264), (305, 252), (314, 243), (324, 238), (340, 238), (350, 243), (359, 251), (366, 261), (372, 270), (376,
        279), (376, 286), (372, 292), (374, 300), (378, 310), (384, 320), (388, 326), (386, 330), (379, 333), (379, 342), (378, 350), (376, 356), (375, 362), (373,
        369), (371, 378), (370, 387), (367, 391), (358, 387), (344, 380), (330, 375), (327, 366), (326, 351), (322, 341), (316, 330), (308, 321), (298, 316), (290,
        315)]),
        ('ink', [(320, 236), (338, 236), (334, 252), (331, 266), (325, 278), (316, 291), (307, 301), (309, 293), (315, 280), (319, 266), (321, 252)]),
        ('ink', [(329, 262), (342, 265), (354, 270), (364, 278), (371, 285), (367, 288), (357, 281), (347, 275), (337, 271), (326, 271)]),
        ('ink', [(324, 281), (336, 279), (347, 281), (357, 284), (366, 289), (363, 302), (357, 305), (346, 302), (338, 293), (333, 287)]),
        ('eye', [(344, 288), (353, 289), (361, 292), (359, 300), (352, 300), (347, 297), (344, 292)]),
        ('skin', [(334, 284), (341, 286), (341, 292), (337, 289)]),
        ('ink', [(353, 353), (367, 353), (380, 354), (380, 358), (366, 357), (353, 356)]),
        ('ink', [(374, 329), (380, 330), (382, 333), (376, 334)]),
        ('metal', [(290, 326), (300, 325), (308, 328), (315, 338), (318, 350), (321, 364), (323, 377), (313, 378), (303, 373), (296, 364), (292, 350), (290, 338)]),
        ('metal_shade', [(300, 381), (310, 384), (326, 383), (340, 386), (356, 392), (366, 395), (362, 397), (332, 397), (318, 394), (308, 390)])]
# the one drawing in which he looks at us, in fine pixels of turn_00
AT_US = [(1221, 1004), (1222, 985), (1226, 965), (1236, 945), (1252, 930), (1270, 922), (1290, 919), (1308, 921), (1325, 931), (1341, 946), (1352, 965), (1357, 985),
         (1358, 1007), (1366, 1016), (1365, 1035), (1358, 1050), (1349, 1062), (1348, 1078), (1345, 1090), (1343, 1078), (1341, 1072), (1328, 1090), (1312, 1103),
         (1295, 1108), (1275, 1106), (1258, 1095), (1246, 1080), (1238, 1064), (1225, 1055), (1214, 1042), (1210, 1022), (1213, 1011)]
OF_IT = [("hair", [(1229, 1000), (1230, 985), (1234, 968), (1243, 950), (1256, 937), (1268, 930), (1264, 937), (1256, 950), (1249, 966), (1242, 985), (1238, 1002)]),
         ("hair", [(1349, 1000), (1349, 985), (1345, 967), (1335, 950), (1324, 938), (1312, 930), (1315, 937), (1323, 950), (1330, 966), (1336, 985), (1341, 1002)]),
         ("skin", [(1243, 1004), (1248, 985), (1254, 968), (1260, 956), (1272, 948), (1290, 952), (1308, 948), (1319, 956), (1326, 968), (1331, 985), (1336, 1004),
                   (1337, 1020), (1335, 1034), (1328, 1045), (1322, 1060), (1318, 1074), (1309, 1086), (1298, 1093), (1282, 1093), (1270, 1084), (1262, 1072), (1257, 1057),
                   (1251, 1044), (1243, 1033)]),
         ("hair", [(1246, 954), (1256, 938), (1270, 930), (1290, 927), (1310, 930), (1323, 938), (1334, 954), (1326, 958), (1310, 942), (1290, 945), (1270, 942), (1253, 958)]),
         ("metal", [(1240, 1038), (1247, 1048), (1252, 1062), (1257, 1076), (1264, 1087), (1256, 1083), (1247, 1071), (1241, 1056)]),
         ("metal", [(1339, 1038), (1332, 1050), (1327, 1064), (1322, 1078), (1315, 1088), (1324, 1083), (1334, 1070), (1339, 1055)]),
         ("skin", [(1217, 1018), (1221, 1013), (1228, 1016), (1232, 1030), (1235, 1047), (1228, 1045), (1220, 1036)]),
         ("skin", [(1360, 1018), (1356, 1013), (1350, 1016), (1346, 1030), (1343, 1047), (1350, 1045), (1358, 1036)]),
         ("ink", [(1243, 978), (1256, 973), (1272, 979), (1285, 990), (1283, 996), (1270, 988), (1256, 983), (1243, 986)]),
         ("ink", [(1336, 981), (1323, 976), (1307, 982), (1294, 992), (1296, 997), (1309, 990), (1323, 985), (1336, 988)]),
         ("ink", [(1244, 990), (1256, 988), (1270, 991), (1280, 1001), (1276, 1006), (1262, 1009), (1252, 1007)]),
         ("ink", [(1335, 991), (1323, 989), (1309, 992), (1299, 1001), (1303, 1006), (1317, 1009), (1327, 1007)]),
         ("eye", [(1255, 994), (1268, 995), (1268, 1003), (1256, 1003)]), ("eye", [(1324, 995), (1311, 996), (1311, 1003), (1323, 1003)]),
         ("skin_shade", [(1296, 1006), (1300, 1006), (1301, 1034), (1296, 1036)]), ("ink", [(1286, 1043), (1299, 1041), (1300, 1046), (1288, 1048)]),
         ("ink", [(1270, 1069), (1290, 1064), (1310, 1069), (1310, 1073), (1290, 1069), (1270, 1073)])]
GROWN = 0.945                                          # as large as this in all drawings: the sheets differ by five in a hundred


def solid(points, size, fine=4, corner=(0, 0)):
    m = np.zeros((size * fine, size * fine), np.uint8)
    cv2.fillPoly(m, [np.round((np.array(points, np.float64) - corner) * fine * 16).astype(np.int32)], 1, shift=4)
    return m


def head_of(rows, whole=HEAD, parts=FACE, corner=(0, 0)):
    """That head as numbers of colours."""
    lay = solid(whole, SIZE, corner=corner)
    for c, points in parts:
        lay[solid(points, SIZE, corner=corner) > 0] = 1 if c == "ink" else 2 + rows.index(c)
    best, out = np.full((SIZE, SIZE), -1, np.float32), np.zeros((SIZE, SIZE), np.uint8)
    for j in np.unique(lay):
        m = cv2.resize(cv2.GaussianBlur((lay == j).astype(np.float32), (0, 0), 3.2), (SIZE, SIZE), interpolation=cv2.INTER_AREA)
        t = m > best
        out[t], best[t] = j, m[t]
    return out


def onto(at):
    """From the picture of the head to the drawing. at: how far it is turned, how large, where its middle is, whether it looks left."""
    turn, big, x, y, left = at
    c, s = np.cos(turn), np.sin(turn)
    A = np.array([[-c if left else c, -s], [-s if left else s, c]]) * big
    h = SIZE / 2
    return np.float32([[A[0, 0], A[0, 1], x - A[0] @ [h, h]], [A[1, 0], A[1, 1], y - A[1] @ [h, h]]])


def looks(lb, rows):
    """What a head is known by: skin, hair with everything dark, nothing at all."""
    n = lambda *c: [2 + rows.index(q) for q in c]
    out = np.stack([np.isin(lb, n("skin", "eye")), np.isin(lb, n("hair", "hair_shade", "metal", "metal_shade") + [1]), lb == 0], -1).astype(np.float32)
    return cv2.resize(out, (SIZE // 4, SIZE // 4), interpolation=cv2.INTER_AREA)


def find_head(lb, rows, face, at):
    """Where the drawn head is: a search for the place where it differs least."""
    want = looks(face, rows)
    w = cv2.dilate((face > 0).astype(np.uint8), np.ones((25, 25)))
    w[392:] = 0
    w = cv2.resize(w.astype(np.float32), (SIZE // 4, SIZE // 4), interpolation=cv2.INTER_AREA)

    def off(p):
        c = cv2.warpAffine(lb, onto(p), (SIZE, SIZE), flags=cv2.INTER_NEAREST | cv2.WARP_INVERSE_MAP)
        return float((np.abs(looks(c, rows) - want).sum(-1) * w).sum())
    best, q = off(at), list(at)
    for a in range(-24, 25, 6):
        for x in (-24, -8, 8, 24):
            for y in (-24, -8, 8, 24):
                t = [at[0] + np.radians(a), at[1], at[2] + x, at[3] + y, at[4]]
                v = off(t)
                if v < best:
                    best, q = v, t
    step = [np.radians(4), 0, 8, 8]
    while step[2] > 0.4:
        better = False
        for j in (0, 2, 3):
            for s in (-1, 1):
                t = list(q)
                t[j] += s * step[j]
                v = off(t)
                if v < best - 1e-4:
                    best, q, better = v, t, True
        if not better:
            step = [x / 2 for x in step]
    return q


def beside(lb, rows, name, neck, top):
    """The one head from the side, laid where the drawn one is."""
    face, up = head_of(rows), top - neck
    mid = neck + up * 0.62
    at = [np.arctan2(up[0], -up[1]), GROWN, mid[0], mid[1], name in ("turn_01", "turn_02")]
    put = PLACE.get(name)
    if put:
        q = [at[0] + np.radians(put[0]), GROWN, at[2] + put[1], at[3] + put[2], at[4]]
    else:
        q = find_head(lb, rows, face, at)
        print(f'"{name}": ({np.degrees(q[0] - at[0]):.1f}, {q[2] - at[2]:.1f}, {q[3] - at[3]:.1f}),', flush=True)
    return cv2.warpAffine(face, onto(q), lb.shape[::-1], flags=cv2.INTER_NEAREST)


def new_head(lb, rows, name, k, neck, top):
    """The drawn head makes way for the one head. HANDS: where a hand is in front of it."""
    if name == "turn_00":
        new = np.zeros(lb.shape, np.uint8)
        new[800:800 + SIZE, 1000:1000 + SIZE] = head_of(rows, AT_US, OF_IT, (1000, 800))
    else:
        new = beside(lb, rows, name, neck, top)
    front = np.zeros(lb.shape, np.uint8)
    for points in HANDS.get(name, []):
        cv2.fillPoly(front, [np.round(np.array(points, np.float64) * 4 * 16).astype(np.int32)], 1, shift=4)
    if front.any():                                        # the hand with its own outline
        own = cv2.morphologyEx(np.isin(lb, [2 + rows.index(c) for c in ("wood", "wood_shade", "skin")]).astype(np.uint8) & front, cv2.MORPH_CLOSE, disc(6))
        front = cv2.dilate(own, disc(9)) & (lb > 0) & cv2.dilate(front, disc(9))
    here = (new > 0) & (front == 0)
    old = (cv2.dilate((new > 0).astype(np.uint8), disc(34)) > 0) & ~here & (front == 0)
    n = lambda *c: [2 + rows.index(q) for q in c]
    body = (lb > 1) & ~np.isin(lb, n("hair", "hair_shade", "metal", "metal_shade", "skin", "skin_shade", "eye"))
    q, comp, stat, _ = islands(body, 8)                    # crumbs of the old head are no body
    around = cv2.dilate((new > 0).astype(np.uint8), disc(30)) > 0
    out_ = np.bincount(comp[~around], minlength=q) > 0
    body &= out_[comp] | (stat[comp, 4] > 6000)
    by_body = cv2.distanceTransform((~body).astype(np.uint8), cv2.DIST_L2, 5) < 11
    bad = old & ~body & (lb > 0) & ~((lb == 1) & by_body)
    out = near_of(lb, bad | here, (body | (lb == 0)) & ~bad & ~here)
    out[here] = new[here]
    return out, here


def near_of(lb, bad, good):
    """Every pixel of bad gets the colour of the nearest one that is good."""
    if not bad.any() or not good.any():
        return lb.copy()
    _, at = cv2.distanceTransformWithLabels((~good).astype(np.uint8), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
    table = np.zeros(at.max() + 1, np.uint8)
    table[at[good]] = lb[good]
    out = lb.copy()
    out[bad] = table[at[bad]]
    return out


def islands(m, by=4):
    return cv2.connectedComponentsWithStats(m.astype(np.uint8), connectivity=by)


SPECK = dict(cape=3, cape_shade=26, cape_deep=26, inside=40, cloth=40, cloth_shade=50, moss=8, sash=4, sash_shade=30, wood=7, wood_shade=10, skin=12, skin_shade=12,
             metal=20, metal_shade=20, hair=20, hair_shade=20, eye=2)            # smaller islands of a colour are slips, in finished pixels


def tidy(lb, rows, but):
    """Crumbs, dots of the line, pinholes, holes in the moss. but: the head, which is as it should be."""
    n = lambda *c: [2 + rows.index(q) for q in c]
    lb = lb.copy()
    for c, d in (("cape_deep", "cape_shade"), ("skin", "wood"), ("skin_shade", "wood_shade")):       # two names for one tone
        lb[(lb == 2 + rows.index(c)) & ~but] = 2 + rows.index(d)
    q, comp, stat, _ = islands(lb > 0, 8)                  # crumbs in the air
    big = 1 + stat[1:, 4].argmax()
    small = stat[:, 4] < 0.03 * stat[big, 4]
    small[0] = False
    lb[small[comp]] = 0
    q, comp, stat, _ = islands(lb == 0)                    # pinholes
    small = stat[:, 4] < 50 * 16
    small[0] = False
    lb[small[comp] & (lb == 0)] = 1
    # puddles of ink in the dark lining and in the shaded folds are lining and shade: only a line stays around them
    dark = np.isin(lb, n("inside", "cloth_shade"))
    pale = (lb != 1) & ~dark
    deep = cv2.dilate(cv2.morphologyEx((lb == 1).astype(np.uint8), cv2.MORPH_OPEN, disc(8)), disc(3)) & (lb == 1)
    deep = (deep > 0) & (cv2.distanceTransform((~pale).astype(np.uint8), cv2.DIST_L2, 5) > 8) & ~but
    sure = dark | np.isin(lb, n("cloth"))
    sure = cv2.erode(sure.astype(np.uint8), disc(3)) > 0
    deep &= cv2.distanceTransform((~sure).astype(np.uint8), cv2.DIST_L2, 5) < 45
    lb = near_of(lb, deep, sure)
    lb[deep & (lb == n("cloth")[0])] = n("cloth_shade")[0]
    q, comp, stat, _ = islands(~np.isin(lb, n("moss")) & ~but)       # what is shut in by moss is moss
    ring = cv2.dilate(np.isin(lb, n("moss")).astype(np.uint8), disc(3)) > 0
    for j in np.nonzero(stat[:, 4] < 160 * 16)[0]:
        if j:
            x, y, w, h, size = stat[j]
            s = slice(max(y - 3, 0), y + h + 3), slice(max(x - 3, 0), x + w + 3)
            m = comp[s] == j
            edge = (cv2.dilate(m.astype(np.uint8), disc(2)) > 0) & ~m
            if np.isin(lb[s][edge], n("moss")).mean() > 0.9:
                lb[s][m] = n("moss")[0]
    for turn in range(2):
        bad = np.zeros(lb.shape, bool)
        for j, c in enumerate(rows):
            q, comp, stat, _ = islands(lb == j + 2)
            small = stat[:, 4] < SPECK[c] * 16
            small[0] = False
            bad |= small[comp] & ~but
        q, comp, stat, _ = islands(lb == 1, 8)             # dots and dashes that hang on no line
        small = stat[:, 4] < 30 * 16
        small[0] = False
        bad |= small[comp] & ~but
        lb = near_of(lb, bad, ~bad & (lb > 0))
    return lb


PLACE = {"back_00": (-0.9, -3.5, 10.8), "back_01": (-0.9, -3.5, 10.8), "back_02": (-0.9, -3.5, 10.8), "back_03": (-0.9, -3.5, 10.8), "hurt2_00": (8.5, 4.0, 16.0),
         "hurt2_01": (3.7, -9.0, 5.0), "hurt_00": (-12.5, -18.5, 21.0), "hurt_01": (0.3, -7.0, 0.0), "idle_00": (0.0, -7.5, 2.0), "rest_00": (1.0, -14.0, -10.0),
         "rise_00": (-0.3, 1.5, 13.0), "rise_01": (-8.2, -1.0, 7.0), "shift_00": (1.5, 0.0, 14.0), "shift_01": (2.0, -3.5, -1.0), "shift_02": (-4.0, -1.0, 8.0),
         "shift_03": (-5.0, -7.0, 16.0), "spent_00": (-5.0, -5.0, 8.0), "spent_01": (-5.0, -5.0, 8.0), "spent_02": (-5.0, -5.0, 8.0),
         "spent_03": (-5.0, -5.0, 8.0), "stagger_00": (-9.0, -20.0, 30.0), "stagger_01": (6.5, -14.0, 1.0), "stunned_00": (6.5, -14.0, 1.0),
         "stunned_01": (5.5, -14.0, -4.0), "stunned_02": (7.5, -16.0, -6.0), "sweep_00": (-9.2, -2.0, 10.0), "sweep_01": (-16.0, -2.0, 6.0),
         "sweep_02": (-14.5, 8.5, 8.0), "sweep_03": (-7.0, 6.0, 3.5), "sweep_04": (-8.2, -1.0, 7.0), "thrust_00": (-8.8, -1.0, 17.5),
         "thrust_01": (-9.2, 9.0, 12.0), "thrust_02": (-13.0, -12.0, 2.5), "turn_01": (-1.5, 15.0, 10.0), "turn_02": (-0.8, 10.0, 11.5),
         "walk_00": (-0.4, -0.8, -1.5), "walk_01": (-0.4, -0.8, -1.5), "walk_02": (-0.4, -0.8, -1.5), "walk_03": (-0.4, -0.8, -1.5),
         "walk_04": (-0.4, -0.8, -1.5), "walk_05": (-0.4, -0.8, -1.5), "walk_06": (-0.4, -0.8, -1.5), "walk_07": (-0.4, -0.8, -1.5),
         "walk_08": (-0.4, -0.8, -1.5), "walk_09": (-0.4, -0.8, -1.5), "walk_10": (-0.4, -0.8, -1.5), "walk_11": (-0.4, -0.8, -1.5),
         "walk_12": (-0.4, -0.8, -1.5), "walk_13": (-0.4, -0.8, -1.5), "walk_14": (-0.4, -0.8, -1.5), "walk_15": (-0.4, -0.8, -1.5),
         "wind_00": (-0.3, -9.5, -5.5), "wind_01": (2.2, -10.0, -0.5), "wind_02": (1.0, -13.0, 9.0), "wind_03": (-1.2, -22.5, 4.5), "wind_04": (-2.8, -29.0, 1.0)}      # name: how far the head is turned (degrees) and moved (fine pixels) against the model; one place for a whole loop
HANDS = {"stagger_00": [[(140, 252), (188, 252), (188, 335), (140, 335)]]}      # name: outlines in finished pixels


def dot(x, y, r):
    return [(x + r * np.cos(a), y + r * np.sin(a)) for a in np.linspace(0, 2 * np.pi, 16, endpoint=False)]


FOLD = lambda x, y: (2.4, 0.9, [(x - 11, y + 6), (x - 20, y + 14), (x - 31, y + 24)])
# name: (colour, outline in finished pixels, only over these colours) ...
PAINT = {
    "walk_04": [("cloth_shade", [(312, 451), (317, 442), (323, 437.5), (326, 446), (319, 457), (312.5, 457)], ("ink",))],
    "walk_05": [("none", [(299.2, 482.8), (306.7, 488.2), (311.3, 491.6), (309.5, 493.4), (299, 490.5), (297.5, 484)], ("ink",))],
    "walk_07": [("cloth", [(306, 411), (318.2, 412), (315.7, 423), (311.5, 431), (301.5, 438), (298, 436), (303, 428)], ("ink", "sash", "sash_shade"))],
    "walk_08": [("cloth", [(295, 437), (298, 442), (302.5, 443), (308.3, 433), (310.5, 424), (306, 424), (297.5, 432.5)], ("ink", "sash", "sash_shade"))],
    "walk_14": [("inside", [(354.5, 350), (361.5, 352), (362.5, 361), (359, 365), (354, 361)], ("wood", "wood_shade", "ink"))],
    "walk_03": [("sash", dot(333.3, 360, 3.2), ("ink",))],
    "wind_01": [("cloth_shade", [(247, 428), (268, 443.5), (265.5, 487), (242, 487), (241, 470), (245, 448)], ("cloth",))],
    "wind_04": [("moss", dot(192.2, 494.2, 3.4), None)],
    "thrust_00": [("cloth", [(280.5, 436.3), (295.5, 433.8), (295.5, 446), (291, 443.5)], ("ink", "sash", "sash_shade"))],
    "stunned_00": [("moss", dot(235.6, 525.6, 3), ("skin", "skin_shade", "wood", "wood_shade"))],
    "stunned_01": [("sash", [(308, 445), (312.8, 446), (314.4, 460), (316, 465), (315.4, 472), (310, 473), (306.5, 463), (306, 456)], ("ink", "sash_shade"))],
    "rest_00": [("moss", dot(323.5, 484.6, 3), ("skin", "skin_shade", "wood", "wood_shade"))],
    "spent_00": [("wood", [(264, 344.7), (280, 345.8), (282, 351.7), (270, 351.7), (264, 348.3)], ("none", "cape")),
                 ("wood", [(291, 347), (296, 346.8), (303, 344.2), (303, 349), (292, 350)], ("none",))],
    "shift_00": [("cloth_shade", dot(317.5, 458, 6), ("cloth",))],
    "hurt2_01": [("cloth_shade", dot(276, 404, 5), ("cloth",))]}
# name: (width at the start, at the end, points) ... of ink, in finished pixels
LINES = {
    "walk_00": [FOLD(330, 303)], "walk_13": [FOLD(339, 292)], "walk_14": [FOLD(335, 295)],
    "walk_04": [(2.2, 2.2, [(306.7, 455), (310.5, 451.5), (316.5, 440.8), (322, 437)]), (2.2, 2.2, [(310.5, 452), (312, 456), (304.5, 468)]), FOLD(333, 296)],
    "walk_05": [(2.2, 2.2, [(298, 480), (306.5, 486.7), (312.5, 490.7)]), FOLD(330, 292)],
    "walk_07": [(2.3, 2.3, [(319, 411.5), (316.7, 423), (312.5, 431.5), (303, 439.5)])],
    "walk_08": [(2.3, 2.3, [(310.5, 424), (307.5, 435), (301.7, 445.8)])],
    "thrust_00": [(2.2, 2.2, [(275, 436), (284, 437.8), (291, 442.7), (297, 451)])],
    "spent_00": [(2.2, 2.2, [(290, 346.8), (296, 346.4), (303, 344), (312, 342.8)])]}
for n in ("spent_01", "spent_02", "spent_03"):             # one drawing
    PAINT[n], LINES[n] = PAINT["spent_00"], LINES["spent_00"]
PAINT["stagger_01"], PAINT["stunned_03"], PLACE["stunned_03"] = PAINT["stunned_00"], PAINT["stunned_01"], PLACE["stunned_01"]
MOSS = {"walk_01": 2.4, "walk_02": 2.4, "walk_03": 2.4, "walk_04": 2.4, "walk_05": 1.6, "walk_06": 1.6, "walk_14": 1.4}      # drawn too narrow there: so many finished pixels wider
FLAT = ("walk",)                                           # the shade in the cape came and went from drawing to drawing here


def by_hand(lb, name, rows):
    """Small repairs."""
    number = lambda c: {"none": 0, "ink": 1}.get(c) if c in ("none", "ink") else 2 + rows.index(c)
    if name.rsplit("_", 1)[0] in FLAT:
        lb[np.isin(lb, [number("cape_shade"), number("cape_deep")])] = number("cape")
    if name in MOSS:
        lb[(cv2.dilate((lb == number("moss")).astype(np.uint8), disc(round(MOSS[name] * 4))) > 0) & (lb == number("cloth"))] = number("moss")
    for colour, points, over in PAINT.get(name, []):
        m = np.zeros(lb.shape, np.uint8)
        cv2.fillPoly(m, [np.round(np.array(points, np.float64) * 4 * 16).astype(np.int32)], 1, shift=4)
        m = m > 0
        if over:
            m &= np.isin(lb, [number(c) for c in over])
        lb[m] = number(colour)
    for w0, w1, points in LINES.get(name, []):
        p = np.array(points, np.float64) * 4
        d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(p, axis=0).T))])
        t = np.arange(0, d[-1], 1.0)
        c = np.polyfit(d, p, min(2, len(p) - 1)) if len(p) == 3 else None
        q = np.stack([np.polyval(c[:, j], t) for j in (0, 1)], 1) if c is not None else np.stack([np.interp(t, d, p[:, j]) for j in (0, 1)], 1)
        m = np.zeros(lb.shape, np.uint8)
        for (x, y), u in zip(q, t / d[-1]):
            cv2.circle(m, (round(x * 16), round(y * 16)), round((w0 + (w1 - w0) * u) * 2 * 16), 1, -1, shift=4)
        lb[m > 0] = 1
    return lb


def fist(out, g, k, rows):
    """The drawn hand that holds the pole at g: its fingers as one shape, without the slivers of thumb and palm behind the pole."""
    near, there = np.zeros(out.shape, np.uint8), np.zeros(out.shape, np.uint8)
    cv2.circle(near, (round(g[0]), round(g[1])), round(0.27 * k), 1, -1)
    cv2.circle(there, (round(g[0]), round(g[1])), round(0.10 * k), 1, -1)
    m = np.isin(out, [2 + rows.index("wood"), 2 + rows.index("wood_shade")]).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, disc(round(0.010 * k)))
    m = cv2.morphologyEx(m & near, cv2.MORPH_OPEN, disc(round(0.022 * k)))
    n, comp, stat, _ = cv2.connectedComponentsWithStats(m, connectivity=8)
    if n < 2:
        return m
    on = np.bincount(comp[there > 0], minlength=n)
    on[0] = 0
    return (comp == on.argmax()).astype(np.uint8)


def pole(done, out, name, a, win, px, spec, body):
    """The bamboo lies in front of everything but the fingers that close round it (and the leg he kneels or swings over it with, see BEHIND)."""
    import fit
    k, rows = px * fit.FINE, list(spec["colours"])
    fh, fw = out.shape
    at = lambda p: ((p[0] - win[0]) * k, (win[3] - p[1]) * k)
    hidden, line = np.zeros(out.shape, np.uint8), round(2.3 * fit.FINE)
    ring = np.zeros(out.shape, np.uint8)
    yy, xx = np.mgrid[0:fh, 0:fw].astype(np.float32)
    for h in spec["holds"]:
        w, g = np.array(a["joints"][h["wrist"]], np.float64)[:2], np.array(a[h["to"]], np.float64)[:2]
        if np.hypot(*(g - w)) > h["far"]:
            continue
        m = fist(out, at(g), k, rows)
        d = np.array(a["tip"], np.float64)[:2] - np.array(a["butt"], np.float64)[:2]
        d /= np.hypot(*d)
        along = (xx - at(g)[0]) * d[0] - (yy - at(g)[1]) * d[1]
        m[(along < -0.105 * k) | (along > 0.130 * k)] = 0          # the arm goes on behind the pole
        hidden |= m
        ring |= cv2.dilate(m, disc(line))
    for points in BEHIND.get(name, []):
        q = np.zeros(out.shape, np.uint8)
        cv2.fillPoly(q, [np.round(np.array(points, np.float64) * fit.FINE * 16).astype(np.int32)], 1, shift=4)
        hidden |= q
        ring |= cv2.dilate(q, disc(line))
    low = 0.0 if name.rsplit("_", 1)[0] in spec.get("stuck", []) else None
    for part, shape_ in a["exact"].items():
        look = spec["exact"][part]
        q = np.array(shape_["points"], np.float64)
        flat = np.stack(at(q.T), 1)
        shape = np.zeros((fh, fw), np.uint8)
        for f in shape_["faces"]:
            cv2.fillPoly(shape, [np.round(flat[f] * 16).astype(np.int32)], 1, shift=4)
        if low is not None:
            shape[round((win[3] - low) * k):] = 0
        ink_ = cv2.dilate(shape, disc(round(look["line"] * fit.FINE))) & (hidden == 0)
        fill = cv2.morphologyEx(shape & (ring == 0), cv2.MORPH_OPEN, disc(4))
        rgb_ = np.zeros((fh, fw, 3), np.float32)
        rgb_[...] = fit.rgb(spec["ink"][1])
        rgb_[fill > 0] = fit.rgb(look["colour"])
        if not look["line"]:
            ink_ = fill
        top = fit.ink.down(rgb_, (ink_ > 0).astype(np.float32), fit.FINE)
        al = top[..., 3:] + done[..., 3:] * (1 - top[..., 3:])
        done = np.dstack([(top[..., :3] * top[..., 3:] + done[..., :3] * done[..., 3:] * (1 - top[..., 3:])) / np.maximum(al, 1e-5), al])
    return done


BEHIND = {}                                            # name: outlines, in finished pixels, of what is in front of the pole besides the fingers


def mend(whole, clip, i, mark, win, k, rows, first=True):
    """whole: the drawing. mark: the named points of the pose. win, k: its window and how many pixels a cell has."""
    name = f"{clip}_{i:02d}"
    if first:
        keep(name, whole, win, k)
        return whole
    px = lambda p: np.array([(p[0] - win[0]) * k, (win[3] - p[1]) * k])
    j = mark["joints"]
    whole, head = new_head(whole, rows, name, k, px(j["neck"]), px(j["top"]))
    whole = tidy(whole, rows, head)
    face = whole.copy()
    whole = by_hand(whole, name, rows)
    whole[head] = face[head]
    return whole


def lay(name):
    import fit
    spec = fit.spec_of("ferryman")
    spec["model_rgb"] = {n: [int(v[j:j + 2], 16) for j in (1, 3, 5)] for n, v in json.load(open(f"{KEPT}/../colours.json")).items()}
    rows = list(spec["colours"])
    table = np.stack([np.zeros(3), fit.rgb(spec["ink"][1])] + [fit.rgb(r[1]) for r in spec["colours"].values()]).astype(np.float32)
    clip, i = name.rsplit("_", 1)
    mt = json.load(open(f"{KEPT}/../poses/{clip}.json"))
    a, z = mt["anchors"][int(i)], np.load(f"{KEPT}/{name}.npz")
    out = mend(z["out"].copy(), clip, int(i), a, mt["window"], mt["px"] * fit.FINE, rows, False)
    done = fit.ink.down(table[out], (out > 0).astype(np.float32), fit.FINE)
    fit.ink.save(f"{ROOT}/art/paintover/ferryman/{name}.png", pole(done, out, name, a, mt["window"], mt["px"], spec, z))
    return name


def main():
    os.makedirs(f"{KEPT}/../poses", exist_ok=True)
    raw = f"{ROOT}/build/raw/ferryman"
    if os.path.exists(f"{raw}/colours.txt"):               # what the renders said, for later
        shutil.copyfile(f"{raw}/colours.txt", f"{KEPT}/../colours.json")
        for f in glob.glob(f"{raw}/*.json"):
            shutil.copyfile(f, f"{KEPT}/../poses/{os.path.basename(f)}")
    every = sorted(f[:-4] for f in os.listdir(KEPT) if f.endswith(".npz"))
    wanted = [n for n in every if not sys.argv[1:] or n in sys.argv[1:] or n.rsplit("_", 1)[0] in sys.argv[1:]]
    with ProcessPoolExecutor(int(os.environ.get("JOBS") or 2)) as ex:
        print(*ex.map(lay, wanted))


if __name__ == "__main__":
    main()
