"""What fit.py cannot know about the finished drawings of the Afterimage, put right in every one of them (after.json: "mend").

It works on the numbers of the colours, four times finer than the finished sprite: 0 ground, 1 ink, 2... the rows of the colour file.
"""
import cv2
import numpy as np

SPECK = dict(coat=0.0045, hair=0.0060, cloth=0.0035, dark=0.0012, lining=0.0022, lining_shade=0.004, hair_shade=0.0020, belt=0.0008,
             bronze=0.0006, skin=0.0006, skin_shade=0.0012, red=9, glint=9, mark=0.0004)      # smaller islands of a colour are slips, in square cells
WIRE = 0.0115                                          # half as thick as the wire at his neck, in cells


def near_of(lb, bad, good):
    """Every pixel of bad gets the colour of the nearest one that is good."""
    _, at = cv2.distanceTransformWithLabels((~good).astype(np.uint8), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
    table = np.zeros(at.max() + 1, np.uint8)
    table[at[good]] = lb[good]
    out = lb.copy()
    out[bad] = table[at[bad]]
    return out


def islands(m):
    n, comp, stat, mid = cv2.connectedComponentsWithStats(m.astype(np.uint8), connectivity=4)
    return n, comp, stat, mid


def specks(lb, rows, k):
    for turn in range(2):
        bad = np.zeros(lb.shape, bool)
        for j, name in enumerate(rows):
            n, comp, stat, _ = islands(lb == j + 2)
            small = stat[:, 4] < SPECK[name] * k * k
            small[0] = False
            bad |= small[comp]
        n, comp, stat, _ = islands(lb == 1)            # a crumb of ink that hangs on no line
        small = stat[:, 4] < 0.0011 * k * k
        small[0] = False
        bad |= small[comp]
        # only what lies within the figure and has a fill beside it; a finger between two lines keeps its colour
        good = ~bad & (lb > 1)
        far = cv2.distanceTransform((~good).astype(np.uint8), cv2.DIST_L2, 5)
        n, comp, stat, _ = islands(bad)
        close = np.full(n, 1e9)
        np.minimum.at(close, comp.ravel(), far.ravel())
        bad &= (close < 0.012 * k)[comp]
        lb = near_of(lb, bad, good)
    return lb


def eye(lb, rows, k, head, two=False):
    """The red in the slit of the mask: the image model has put it into every face, but it is smaller than what fit.py lets through."""
    skin = 2 + rows.index("skin")
    face = np.isin(lb, [skin, 2 + rows.index("mark"), 2 + rows.index("skin_shade")])
    n, comp, stat, mid = islands(face)
    best, at = 0, 0
    for j in range(1, n):
        if stat[j, 4] > 0.006 * k * k and np.hypot(*(mid[j] - head)) < 0.42 * k and stat[j, 4] > best:
            best, at = stat[j, 4], j
    if not at:
        return lb
    one = (comp == at) if not two else np.isin(comp, [j for j in range(1, n) if np.hypot(*(mid[j] - head)) < 0.25 * k and stat[j, 4] > 0.003 * k * k])
    pts = np.column_stack(np.nonzero(one)[::-1]).astype(np.int32)
    hull = np.zeros(lb.shape, np.uint8)
    cv2.fillConvexPoly(hull, cv2.convexHull(pts), 1)
    hull = cv2.erode(hull, np.ones((5, 5), np.uint8))
    slit = cv2.morphologyEx(((hull > 0) & ~one & (lb > 0)).astype(np.uint8), cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (11, 11)))
    n, comp, stat, mid = islands(slit)
    if two:                                               # seen from the front: the line that splits the brow is no eye
        slit[np.isin(comp, [j for j in range(1, n) if abs(mid[j][0] - pts[:, 0].mean()) < 0.028 * k])] = 0
        n, comp, stat, mid = islands(slit)
    order = sorted(range(1, n), key=lambda j: -stat[j, 4])[:2 if two else 1]
    out = lb.copy()
    for j in order:
        q = np.column_stack(np.nonzero(comp == j)[::-1]).astype(np.float32)
        c = q.mean(0)
        w, v = np.linalg.eigh(np.cov((q - c).T))
        turn = float(np.degrees(np.arctan2(v[1, 1], v[0, 1])))
        size = (0.027 * k, 0.0115 * k)
        m = np.zeros(lb.shape, np.uint8)
        cv2.ellipse(m, (round(c[0] * 16), round(c[1] * 16)), (round(size[0] * 16), round(size[1] * 16)), turn, 0, 360, 1, -1, cv2.LINE_8, 4)
        out[(m > 0) & ~one] = 2 + rows.index("red")
    return out


def wire(lb, rows, k, lamp, head):
    """On some sheets the wire from his ear to the lamp came out as a strip of bare neck: it is a wire again."""
    skin = [2 + rows.index("skin"), 2 + rows.index("skin_shade"), 2 + rows.index("bronze")]
    n, comp, stat, mid = islands(cv2.dilate(np.isin(lb, skin).astype(np.uint8), np.ones((3, 3), np.uint8)))
    out = lb.copy()
    dark, line = 2 + rows.index("dark"), 2 + rows.index("bronze")
    way = np.array(head, float) - lamp
    long = np.hypot(*way)
    way /= long
    for j in range(1, n):
        if stat[j, 4] < 0.0008 * k * k or stat[j, 4] > 0.022 * k * k:
            continue
        q = np.column_stack(np.nonzero(comp == j)[::-1]).astype(np.float32)
        u, side = (q - lamp) @ way, np.abs((q - lamp) @ np.array([-way[1], way[0]]))
        if u.mean() < 0.12 * k or u.mean() > 0.40 * k or side.mean() > 0.16 * k or np.ptp(u) < 0.11 * k:
            continue
        m = comp == j
        if (lb[m] == skin[2]).sum() > 0.35 * np.isin(lb[m], skin).sum():       # it is a wire already
            continue
        out[m & np.isin(lb, skin)] = dark
        c = q.mean(0)
        steps = np.linspace(u.min(), u.max(), 9)
        path = [q[np.abs(u - s) < 0.02 * k].mean(0) for s in steps if (np.abs(u - s) < 0.02 * k).any()]
        path = np.array(path, np.float32)
        if len(path) < 4:
            continue
        pen = np.zeros(lb.shape, np.uint8)
        cv2.polylines(pen, [np.round(path * 16).astype(np.int32)], False, 1, round(WIRE * 2 * k), shift=4)
        pen &= (cv2.dilate(m.astype(np.uint8), np.ones((9, 9), np.uint8)) & (~np.isin(lb, [0]))).astype(np.uint8)
        out[pen > 0] = line
    return out


def glove(lb, rows, k, hand):
    """The fist round the knife is dark, never the blue of the coat."""
    coat = 2 + rows.index("coat")
    n, comp, stat, mid = islands(lb == coat)
    out = lb.copy()
    for j in range(1, n):
        if stat[j, 4] < 0.035 * k * k and np.hypot(*(mid[j] - hand)) < 0.17 * k:
            out[comp == j] = 2 + rows.index("cloth")
    return out


def calm(lb, rows, k):
    """The coral side of the coat has one tone in all drawings, so that it does not flicker."""
    out = lb.copy()
    coral = 2 + rows.index("lining")
    out[lb == 2 + rows.index("lining_shade")] = coral
    # nor are there crumbs and frayed ends of ink in it
    r = round(0.030 * k)
    m = cv2.copyMakeBorder((out == coral).astype(np.uint8), r, r, r, r, cv2.BORDER_CONSTANT)
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1)))[r:-r, r:-r] > 0
    out[m & (out != 0) & ~np.isin(out, [2 + rows.index(n) for n in ("skin", "bronze", "belt")])] = coral
    return out


def fill(lb, rows, k, at, name, most):
    """A hole in the figure that is no hole: the ground shut in round this point."""
    n, comp, stat, _ = islands(lb == 0)
    j = comp[round(at[1]), round(at[0])]
    out = lb.copy()
    if j and stat[j, 4] < most * k * k:
        out[comp == j] = 2 + rows.index(name)
    return out


def mend(whole, clip, i, mark, win, k, rows):
    """whole: the drawing. mark: the named points of the pose. win, k: its window and how many pixels a cell has."""
    yy, xx = np.nonzero(whole.any(1))[0], np.nonzero(whole.any(0))[0]
    y0, y1, x0, x1 = max(yy[0] - 9, 0), yy[-1] + 10, max(xx[0] - 9, 0), xx[-1] + 10
    lb = whole[y0:y1, x0:x1]                              # only the part with the figure on it: nine times faster
    px = lambda p: np.array([(p[0] - win[0]) * k - x0, (win[3] - p[1]) * k - y0])
    lb = calm(lb, rows, k)
    lb = glove(specks(lb, rows, k), rows, k, px(mark["hand"]))
    if clip not in ["high", "turn"]:
        lb = wire(lb, rows, k, px(mark["lamp"]), px(mark["head"]))
    lb = eye(lb, rows, k, px(mark["head"]), two=(clip, i) == ("turn", 0))
    n, comp, stat, _ = islands(lb == 0)                 # gaps so small that nothing shows through them but a pale dot
    small = stat[:, 4] < 0.0045 * k * k
    small[0] = False
    lb = near_of(lb, small[comp], lb > 0)
    if (clip, i) == ("hurt", 1):
        for x, y in [(p[0], p[1]) for p in np.column_stack([mark["neck"][0] + np.linspace(-0.45, -0.1, 15), np.full(15, mark["neck"][1] + 0.12)])]:
            lb = fill(lb, rows, k, px((x, y)), "coat", 0.05)
    out = whole.copy()
    out[y0:y1, x0:x1] = lb
    return out
