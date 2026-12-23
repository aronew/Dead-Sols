"""What hangs in the sky above the whole city: clouds and the moon. REBUILD=1 art/place.sh clouds"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from parts import heap, lens
from place_kit import Place, circle

S = Place("clouds", seed=11, palette="station")


def weather():
    """What hangs in the sky. Each hour shows its own: a colour that is see-through in the palette is not there."""
    r = random.Random(5)
    how = dict(line=0, cast=0, sun=0)
    big = [(-262, 150, 62), (-190, 118, 48), (-120, 134, 52), (-52, 112, 40), (16, 128, 44), (74, 176, 66), (150, 140, 50), (214, 116, 44), (290, 158, 60), (370, 128, 55)]
    far = [(x, 122 + 22 * math.sin(x * 0.021 + 1) + r.uniform(-12, 12), 46) for x in range(-340, 440, 46)]
    with S.part("clouds", **how) as p:
        p.mark([(-360, -140), (460, -140)] + heap(r, far, -360, 460, -140)[::-1], 446, "cloud_far")
        state = r.getstate()
        edge = heap(r, big, -340, 440, -140)
        p.mark([(-340, -140), (440, -140)] + edge[::-1], 440, "cloud")
        r.setstate(state)
        low = heap(r, big, -340, 440, -140, shift=(-0.24, -0.30), grow=0.97)
        p.mark([(-340, -140), (440, -140)] + [(x, min(z, e - 2.2)) for (x, z), (_, e) in zip(low, edge)][::-1], 436, "cloud_shade")
    with S.part("streaks", **how) as p:
        for x, z, w, h in ((-150, 150, 70, 9), (-105, 141, 52, 7), (-10, 164, 62, 9), (32, 156, 48, 6), (118, 128, 40, 6), (170, 172, 78, 11), (214, 163, 58, 7), (262, 136, 46, 7), (330, 160, 66, 9)):
            for k in range(3):
                p.mark(lens(x + r.uniform(-0.45, 0.45) * w, z - 3.4 * k + r.uniform(-1, 1), w * r.uniform(0.55, 1.0), h * r.uniform(0.55, 1.0), r), 430 - 0.4 * k, "streak")
    S.says["moon"] = [-14, 444, 133]                                      # the game moves it across the night
    with S.part("moon", **how) as p:
        p.mark(circle(-14, 133, 29, 96), 444, "moon")
        for x, z, w, h in ((-24, 143, 16, 12), (-5, 130, 20, 14), (-21, 121, 10, 8), (0, 147, 7, 6)):
            p.mark(p.blot(x, z, w, h, 22, 0.4), 443, "moon_mark")


weather()

if __name__ == "__main__":
    S.save()
