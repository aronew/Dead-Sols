import cv2, numpy as np, sys
im = cv2.imread("/tmp/claude-0/s/214224207069/scratchpad/loc/harbour.png")
# windows in crop-4 pixels: name, cx, cy
W = [("T2",102,72),("T1",58,803),("H",720,545),("W",675,573),("R",397,795),("S",372,735),("B1",455,775),("F1",815,760),("G",845,655),
     ("L1",683,940),("K",860,1005),("Nb",858,930),("Ht",1118,252),("Hb",1060,276),("Bk",1270,384),("Rt",1098,300)]
T, R = 16, 11      # enlargement of the reference's pixels, half window in reference's pixels
tiles = []
for n, cx, cy in W:
    px, py = cx/4 + 240 - .375, cy/4 + 25 - .375
    M = np.array([[1/T, 0, px - R], [0, 1/T, py - R]], float)
    S = 2*R*T; t = cv2.warpAffine(im, M, (S, S), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)
    for c in range(int(cx - R*4)//10*10, int(cx + R*4) + 1, 10):
        x = ((c/4 + 240 - .375) - (px - R))*T
        if 0 <= x < S:
            cv2.line(t, (int(x), 0), (int(x), S), (60, 60, 255) if c % 50 == 0 else (90, 90, 170), 1)
            if c % 20 == 0: cv2.putText(t, str(c), (int(x) + 1, 10), 0, .33, (255, 255, 255), 1, cv2.LINE_AA)
    for c in range(int(cy - R*4)//10*10, int(cy + R*4) + 1, 10):
        y = ((c/4 + 25 - .375) - (py - R))*T
        if 0 <= y < S:
            cv2.line(t, (0, int(y)), (S, int(y)), (60, 60, 255) if c % 50 == 0 else (90, 90, 170), 1)
            if c % 20 == 0: cv2.putText(t, str(c), (1, int(y) - 1), 0, .33, (255, 255, 255), 1, cv2.LINE_AA)
    cv2.putText(t, n, (S - 46, S - 8), 0, .6, (0, 255, 255), 1, cv2.LINE_AA); tiles.append(cv2.copyMakeBorder(t, 2, 2, 2, 2, cv2.BORDER_CONSTANT))
rows = [np.hstack(tiles[i:i+4]) for i in range(0, 16, 4)]
cv2.imwrite("work/corners_a.png", np.vstack(rows[:2])); cv2.imwrite("work/corners_b.png", np.vstack(rows[2:]))
