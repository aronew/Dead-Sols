"""gridview.py PICTURE X0 X1 Y0 Y1 K STEP OUT: a part of the reference picture enlarged, with a net of its own pixel coordinates."""
import sys
from lib import *
def gridview(pic, x0, x1, y0, y1, k, step, out, over=None, colour=(0, 255, 255)):
    a = crop(pic, x0, x1, y0, y1, k) if isinstance(pic, str) else pic
    a = a.astype(np.float32)
    for x in range(int(math.ceil(x0 / step)) * step, int(x1) + 1, step):
        i = int((x - x0) * k)
        if 0 <= i < a.shape[1]: a[:, i] = a[:, i] * (.45 if x % (5 * step) else .1) + np.array(colour) * (.55 if x % (5 * step) else .9) * (.6 if x % (5 * step) else 1)
    for y in range(int(math.ceil(y0 / step)) * step, int(y1) + 1, step):
        i = int((y - y0) * k)
        if 0 <= i < a.shape[0]: a[i, :] = a[i, :] * (.45 if y % (5 * step) else .1) + np.array(colour) * (.55 if y % (5 * step) else .9) * (.6 if y % (5 * step) else 1)
    a = np.clip(a, 0, 255).astype(np.uint8)
    for x in range(int(math.ceil(x0 / step)) * step, int(x1) + 1, step):
        if x % (5 * step) == 0 or k * step > 45: cv2.putText(a, str(x), (int((x - x0) * k) + 2, 11), cv2.FONT_HERSHEY_SIMPLEX, .36, (255, 255, 0), 1, cv2.LINE_AA)
    for y in range(int(math.ceil(y0 / step)) * step, int(y1) + 1, step):
        if y % (5 * step) == 0 or k * step > 45: cv2.putText(a, str(y), (1, int((y - y0) * k) - 2), cv2.FONT_HERSHEY_SIMPLEX, .36, (255, 255, 0), 1, cv2.LINE_AA)
    save(a, out)
if __name__ == "__main__":
    a = sys.argv; gridview(a[1], *[float(v) for v in a[2:6]], float(a[6]), int(a[7]), a[8])
