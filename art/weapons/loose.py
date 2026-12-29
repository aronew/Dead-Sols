"""Single pictures of a weapon for the game: what it moves itself (the plates of the whip sword), what falls out of a gun, what hangs on
her back, what the cards in the corner show. They come from the same plates as the ones in her hands.

  python3 art/weapons/loose.py           writes game/art/arms/<name>.png and arms.json
"""
import json
import os
import sys

import cv2
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import lay  # noqa: E402

OUT = f"{ROOT}/game/art/arms"
SS = 4
WHAT = {n: 288 for n in ("whip_plate", "whip_tip", "magazine", "casing", "shell",                     # pixels per cell
                         "katana_shut", "giant", "twin", "long_closed", "whip_shut", "motor", "laser", "smg", "double")}
BARE = {"katana_bare": "katana", "long_bare": "long"}                                            # out of their sheaths, for the anvil on the train (game/src/forge.gd)


def picture(name, px):
    of, name = name, BARE.get(name, name)
    im, solid, spec = lay.plate(name)
    ys, xs = np.where(solid)
    gx, gy = spec["plate"]["grip"]
    m = 0.05
    win = ((xs.min() - gx) / lay.PX - m, (gy - ys.max()) / lay.PX - m, (xs.max() - gx) / lay.PX + m, (gy - ys.min()) / lay.PX + m)
    w, h = (int(np.ceil((win[i + 2] - win[i]) * px)) for i in (0, 1))
    colour, around, _ = lay.drawn(name, [(0, 0, 0), (1, 0, 0), (0, 1, 0)], win, px * SS, (h * SS, w * SS))
    a = cv2.resize(around.astype(np.float32), (w, h), interpolation=cv2.INTER_AREA)
    c = cv2.resize(colour * around[..., None].astype(np.float32), (w, h), interpolation=cv2.INTER_AREA)
    rgb = np.where(a[..., None] > 1e-3, c / np.maximum(a[..., None], 1e-3), lay.INK)
    out = np.dstack([np.clip(rgb, 0, 1), a])
    cv2.imwrite(f"{OUT}/{of}.png", cv2.cvtColor((out * 255 + 0.5).astype(np.uint8), cv2.COLOR_RGBA2BGRA))
    return dict(px=px, size=[w, h], grip=[round(-win[0] * px, 2), round(win[3] * px, 2)])


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    made = {n: picture(n, px) for n, px in (WHAT | dict.fromkeys(BARE, 288)).items()}
    with open(f"{OUT}/arms.json", "w") as f:
        json.dump(made, f, indent=1)
    print(made)
