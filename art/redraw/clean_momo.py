"""Before fit.py: brings the finished sheets of Momo to one hair. Violet at the tips of her hair becomes her pink, darker violet its shade.
  python3 art/redraw/clean_momo.py finished.png clean.png"""
import sys

import cv2
import numpy as np

im = cv2.imread(sys.argv[1]).astype(np.float32) / 255
L = cv2.cvtColor(im, cv2.COLOR_BGR2Lab)
turn, strong = np.degrees(np.arctan2(L[..., 2], L[..., 1])), np.hypot(L[..., 1], L[..., 2])
pink = (turn > -8) & (turn < 25) & (strong > 45)
violet = np.clip((-turn - 2) / 10, 0, 1) * np.clip((strong - 8) / 14, 0, 1) * (turn > -100)
hue = np.array([strong[pink].mean() * np.cos(np.radians(turn[pink].mean())), strong[pink].mean() * np.sin(np.radians(turn[pink].mean()))])
k = np.clip(L[..., 0] / np.median(L[..., 0][pink]), 0, 1)[..., None]          # near the ink it fades into the ink
L[..., 1:] = L[..., 1:] * (1 - violet[..., None]) + hue * k * violet[..., None]
out = cv2.cvtColor(L, cv2.COLOR_Lab2BGR)
cv2.imwrite(sys.argv[2], (np.clip(out, 0, 1) * 255 + 0.5).astype(np.uint8))
print("violet taken out:", int((violet > 0.5).sum()), "pixels")
