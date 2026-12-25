"""sheet.py AREA TOP BOTTOM same ground higher [front front ...] : the sheet of a city for out/cities. TOP, BOTTOM: which part of the owner's picture, in rows of 720.
same: mine from the owner's place, ground / higher: other places, front: with a room before it."""
import sys, os
import cv2, numpy as np
SW = "/tmp/claude-0/s/214224207069/scratchpad/sw"
area, a, b = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
rd = lambda f: cv2.imread(f if f.startswith("/") else f"{SW}/cities/pics/{f}")


def label(im, text):
    im = im.copy()
    w = cv2.getTextSize(text, cv2.FONT_HERSHEY_DUPLEX, 0.6, 1)[0][0]
    cv2.rectangle(im, (0, 0), (w + 20, 28), (24, 20, 16), -1)
    cv2.putText(im, text, (10, 20), cv2.FONT_HERSHEY_DUPLEX, 0.6, (235, 235, 235), 1, cv2.LINE_AA)
    return im


own = cv2.resize(rd(f"{SW}/../loc/{area}.png"), (1280, 720), interpolation=cv2.INTER_AREA)[a:b]
f = sys.argv[4:]
up = int(os.environ.get("UP", 0))                                     # the owner stands lower in the picture than our rooms do: so many rows of 720
line = np.zeros((8, 1280, 3), np.uint8)
rows = [label(own, "the owner's picture"), line, label(rd(f[0])[a - up:b - up], "far city alone, same scale"), line, label(rd(f[1]), "from the ground"), line, label(rd(f[2]), "20 cells higher")]
two = [cv2.resize(rd(x), (636, 358), interpolation=cv2.INTER_AREA) for x in f[3:]]
for i in range(0, len(two) - 1, 2):
    rows += [line, np.hstack([label(two[i], "behind a room, first hour"), np.zeros((358, 8, 3), np.uint8), label(two[i + 1], "behind a room, second hour")])]
os.makedirs(f"{SW}/out/cities", exist_ok=True)
cv2.imwrite(f"{SW}/out/cities/{area}.png", np.vstack(rows))
print(np.vstack(rows).shape)
