"""She drinks out of a glass (game/src/sip.gd): her upper body with an arm lifted, for the drawings in which she stands with her weapon hanging down.

  python3 art/ink/sips.py

There is no drawing of it. There are the ones in which she drinks from her flask ("heal"): in them her near hand is at her belt, and what she carries lies elsewhere.
So the arm and the head are taken out of those, without the flask, and laid on the drawing in which she stands. Everything below her belt stays the drawing it is,
and nothing she has in her hand moves by a dot. All of it comes from the finished sheets in game/art, so this has to run again when "heal" or "idle" is painted anew.
It writes game/art/sip/sip.png and sip.json. The numbers are dots of those sheets, 144 to a cell, on a paper on which her feet are at 400, 480.
"""
import json
import os

import cv2
import numpy as np

import godot

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FEET = (400, 480)
INK = (12, 16, 22)
AROUND = 2.2                              # so much of the ink around the arm belongs to it. The rest was the flask

# Where the arm is in each of the four: palm up before her, at her lips, her head thrown back, and lowered again.
# seeds: a dot of every light patch it is made of. left: from here on it is behind her chest. arm, head: how far they go to where she stands. head 0: hers stays as it is.
# foot, turn: where the foot of the glass is, and how far it is tilted
FLASK = [
    dict(i=1, seeds=[(430, 296)], left=420, arm=(9, 4), head=0, foot=(444.5, 291.0), turn=0),
    dict(i=2, seeds=[(432, 256), (418, 270), (426, 285), (413, 285)], left=409, arm=(17, 2), head=(18, 2), foot=(443.0, 238.0), turn=-78,
         cut=[(330, 170), (424, 170), (424, 214), (416.5, 219), (416, 224), (413.6, 226.5), (413.2, 229), (412.6, 231), (413.2, 234), (412.6, 240.6), (401, 241.3), (396, 243),
              (388, 243.2), (383, 244.6), (378, 246), (330, 262)]),
    dict(i=3, seeds=[(424, 246), (424, 268), (408, 280)], left=403, arm=(25, 3), head=(28, 3), foot=(432.0, 224.5), turn=-91,
         cut=[(320, 150), (410, 160), (410, 205), (393, 208), (399.6, 212), (399.6, 218), (400.8, 222), (400.8, 231.5), (396, 234.8), (390, 237), (388.8, 239.5), (380, 240.4),
              (375, 243.8), (372, 246), (369, 248.8), (330, 262)]),
    dict(i=4, seeds=[(430, 290)], left=420, arm=(10, 4), head=0, foot=(440.0, 276.0), turn=0),
]
# The drawings she stands in. seam: below this line they stay as they are. far: her other arm, hanging behind her, which is lifted now: it goes. back: the ink that was
# hidden under it. top: her own head. arm, head: how much further than above
CALM = dict(clip="heal", seam=319, arm=(0, 0), head=(0, 0),
            far=[(385.4, 256), (383.2, 268), (381.8, 276), (380.8, 284), (380.6, 297.5), (384.6, 300), (384.6, 319.5), (330, 319.5), (330, 256)],
            back=[(2.2, [(387.0, 262.0), (385.4, 265.5), (384.0, 272), (383.0, 284), (382.6, 297.5)]), (2.2, [(385.6, 299), (385.6, 319.5)]), (2.2, [(377.5, 319.6), (385.2, 319.6)])],
            top=[(355, 170), (460, 170), (460, 243.5), (424, 243.5), (420, 242.0), (412, 241.6), (404, 242.5), (397, 243.5), (392, 246), (355, 246)])
WHIP = dict(clip="idle", seam=350, arm=(-14, -13), head=(-15, -13),
            far=[(384.0, 244), (379.0, 256), (376.4, 264), (376.4, 284.5), (385.0, 286.5), (385.0, 300), (381.5, 304), (381.5, 316), (376, 326), (370.5, 338), (367.5, 350.5), (330, 350.5),
                 (330, 244)],
            back=[(2.2, [(384.8, 247.5), (381.0, 254), (378.8, 262), (378.0, 284.5)]), (2.2, [(386.0, 287), (386.0, 301)])],
            top=[(340, 160), (440, 160), (440, 231), (410.5, 231), (406, 229.6), (395, 228.8), (391, 229.5), (388, 231), (340, 231)])
STANDS = {"hero": CALM, "hero_smg": CALM, "hero_laser": CALM, "hero_whip": WHIP}
LIKE = {"hero_twin": "hero", "hero_long": "hero", "hero_motor": "hero", "hero_double": "hero"}      # over the belt these are the same drawing, dot by dot
UNDER = 8                                 # and so many more rows lie on the page and are not drawn: made small, the last row is mixed with them, and not with nothing
SAME = 160                                # or nearly: so many dots may differ, on edges

sheets = {}


def drawing(who, clip, i):
    """One finished drawing on the paper."""
    if who not in sheets:
        sheets[who] = (json.load(open(f"{ROOT}/game/art/{who}/{who}.json")), {})
    j, pages = sheets[who]
    f = j["clips"][clip]["frames"][i]
    if f["p"] not in pages:
        pages[f["p"]] = cv2.cvtColor(cv2.imread(f"{ROOT}/game/art/{who}/{j['pages'][f['p']]}", cv2.IMREAD_UNCHANGED), cv2.COLOR_BGRA2RGBA).astype(np.float32)
    x, y, w, h = f["r"]
    out = np.zeros((520, 1000, 4), np.float32)
    a, b = round(FEET[0] + f["o"][0]), round(FEET[1] + f["o"][1])
    x0, y0 = max(-a, 0), max(-b, 0)
    part = pages[f["p"]][y + y0:y + h, x + x0:x + w][:520 - b - y0, :1000 - a - x0]
    out[b + y0:b + y0 + part.shape[0], a + x0:a + x0 + part.shape[1]] = part
    return out


def inside(pts):
    m = np.zeros((520, 1000), np.uint8)
    cv2.fillPoly(m, [np.round(np.array(pts) * 16).astype(np.int32)], 255, cv2.LINE_AA, 4)
    return m.astype(np.float32) / 255


def masked(a, m):
    a = a.copy()
    a[..., 3] *= m
    return a


def moved(a, by):
    return np.roll(np.roll(a, by[1], 0), by[0], 1)


def over(a, b):
    """b on a."""
    p, q = a[..., 3:] / 255, b[..., 3:] / 255
    o = q + p * (1 - q)
    return np.dstack([(b[..., :3] * q + a[..., :3] * p * (1 - q)) / np.maximum(o, 1e-4), o * 255])


def line(a, wide, pts, k=8):
    m = np.zeros((520 * k // 2, 200 * k), np.uint8)                       # from 300, 160 on
    q = [(round((x - 300) * k), round((y - 160) * k)) for x, y in pts]
    for u, v in zip(q, q[1:]):
        cv2.line(m, u, v, 255, round(wide * k))
    for u in q:
        cv2.circle(m, u, round(wide * k / 2), 255, -1)
    b = np.zeros_like(a)
    b[160:420, 300:500, :3] = INK
    b[160:420, 300:500, 3] = cv2.resize(m, (200, 260), interpolation=cv2.INTER_AREA)
    return over(a, b)


def arm(d):
    """Her arm out of a drawing with the flask: every patch of skin and sleeve, and the ink right around it."""
    a = drawing("hero", "heal", d["i"])
    light = ((a[..., :3].max(2) > 105) & (a[..., 3] > 120)).astype(np.uint8)
    n, of = cv2.connectedComponents(light, connectivity=8)
    mine = {of[y, x] for x, y in d["seeds"]} - {0}
    if len(mine) != len(d["seeds"]):
        raise SystemExit(f"heal {d['i']} has been painted anew: at one of {d['seeds']} there is no skin and no sleeve any more")
    far = cv2.distanceTransform(1 - np.isin(of, list(mine)).astype(np.uint8), cv2.DIST_L2, 5)
    m = np.clip(AROUND + 0.5 - far, 0, 1)
    m[:, :d["left"]] = 0
    return masked(a, m)


def sum_(*them):
    return tuple(sum(q) for q in zip(*them))


def drinks(who, d):
    """She stands as she does with this weapon, and drinks."""
    s = STANDS[who]
    own = drawing(who, s["clip"], -1)
    body = masked(own, (1 - inside(s["far"])) * (1 - inside(s["top"])))
    for wide, pts in s["back"]:
        body = line(body, wide, pts)
    head = moved(masked(drawing("hero", "heal", d["i"]), inside(d["cut"])), sum_(d["head"], s["head"])) if d["head"] else masked(own, inside(s["top"]))
    out = over(over(moved(arm(d), sum_(d["arm"], s["arm"])), body), head)
    out[s["seam"] + 2 + UNDER:] = 0                                      # two rows more than she has lost, or the seam would show
    return out


def main():
    for who, to in LIKE.items():
        a, b = (drawing(n, "heal", -1)[:CALM["seam"]] for n in (who, to))
        n = int((np.abs(a - b).max(2) > 24).sum())
        if n > SAME:
            raise SystemExit(f"{who} stands there in another way than {to} by now: {n} dots differ. It needs pictures of its own")
    spec, pics = dict(px=144, sets={}, like=LIKE), []
    for who, s in STANDS.items():
        rows = []
        for d in FLASK:
            im = drinks(who, d)
            ys, xs = np.where(im[..., 3].max(1) > 1)[0], np.where(im[..., 3].max(0) > 1)[0]
            x0, y0, x1, y1 = xs[0], ys[0], xs[-1] + 1, s["seam"] + 2 + UNDER
            fx, fy = sum_(d["foot"], d["arm"], s["arm"])
            rows.append(dict(o=[int(x0) - FEET[0], int(y0) - FEET[1]], foot=[round((fx - FEET[0]) / 144, 4), round((fy - FEET[1]) / 144, 4)], turn=d["turn"]))
            pics.append((im[y0:y1, x0:x1], rows[-1]))
        spec["sets"][who] = dict(clip=s["clip"], cut=round((s["seam"] - FEET[1]) / 144, 5), frames=rows)
    # four in a row
    pad, y, wide, rows = 4, 0, 0, []
    for k in range(0, len(pics), 4):
        x = 0
        for im, row in pics[k:k + 4]:
            row["r"] = [x + pad, y + pad, im.shape[1], im.shape[0] - UNDER]
            x += im.shape[1] + pad * 2
        wide = max(wide, x)
        y += max(im.shape[0] for im, _ in pics[k:k + 4]) + pad * 2
    page = np.zeros((y, wide, 4), np.float32)
    for im, row in pics:
        x, y, w, h = row["r"][0], row["r"][1], im.shape[1], im.shape[0]
        blur = cv2.blur(np.dstack([im[..., :3] * im[..., 3:] / 255, im[..., 3] / 255]), (5, 5))      # the colour goes on under what cannot be seen, as in pack.py
        rgb = np.where(im[..., 3:] > 1, im[..., :3], blur[..., :3] / np.maximum(blur[..., 3:], 1e-4))
        page[y:y + h, x:x + w] = np.dstack([rgb, im[..., 3]])
    os.makedirs(f"{ROOT}/game/art/sip", exist_ok=True)
    cv2.imwrite(f"{ROOT}/game/art/sip/sip.png", cv2.cvtColor(np.clip(page + 0.5, 0, 255).astype(np.uint8), cv2.COLOR_RGBA2BGRA))
    json.dump(spec, open(f"{ROOT}/game/art/sip/sip.json", "w"), separators=(",", ":"))
    print("game/art/sip:", len(pics), "pictures on", page.shape[1], "x", page.shape[0])
    godot.refresh(f"{ROOT}/game/art/sip")


if __name__ == "__main__":
    main()
