"""What the coaches of the train and the red door share (train.py, train_door.py): the far wall, a leaf of a door, and the rain on a pane."""
from place_kit import rect, rounded

BACK = 2.6                                                 # so deep in the picture stands the far wall. It is 0.16 thick
LOW, HIGH = 1.58, 3.34                                     # the windows
DOOR = (76.9, 79.5)                                        # the red door, the one she gets off by


def wide_of(q):
    return min(a for a, _ in q), max(a for a, _ in q)


def door_panes(a, b, n):
    """The panes of a door from a to b with n leaves."""
    w = (b - a) / n
    return [rounded(a + w * i + 0.26, a + w * (i + 1) - 0.26, 1.30, HIGH, 0.16, 4) for i in range(n)]


def leaf(p, u, v, q, y, mat, rail, left, tuck=0.0):
    """One leaf from u to v with the pane q, its front at the depth y. left: its handle is on the left. tuck: so far it goes on behind the wall on its other side."""
    p.extrude([rect(u + 0.02 - (0 if left else tuck), v - 0.02 + (tuck if left else 0), 0.04, 3.52), q], "xz", y, y + 0.05, mat, side="train_frame")
    s, t = wide_of(q)
    p.wire([(s, y - 0.01, 0.26), (t, y - 0.01, 0.26), (t, y - 0.01, 1.08), (s, y - 0.01, 1.08), (s, y - 0.01, 0.26)], 0.5)
    k = u + 0.13 if left else v - 0.13
    p.box(k - 0.035, k + 0.035, y - 0.07, y, 1.05, 1.75, rail, skip="k")


def pane(p, q, r, y=BACK + 0.10):
    """The glass q at the depth y, and the rain on it: the wind drives the drops back over it. A wide one shines a little."""
    a, b = wide_of(q)
    lo, hi = min(z for _, z in q), max(z for _, z in q)
    if b - a > 1.5:
        for u, w in ((0.35, 0.42), (0.95, 0.14)):
            x = a + (b - a) * 0.42 + u
            p.mark([(x - 0.95, lo + 0.04), (x - 0.95 + w, lo + 0.04), (x + w, hi - 0.52), (x, hi - 0.52)], y, "ride_glare")
    for _ in range(round((b - a) * (hi - lo) * 1.7)):
        x, z, k = r.uniform(a + 0.12, b - 0.5), r.uniform(lo + 0.25, hi - 0.12), r.uniform(0.25, 0.8)
        if x + k > b - 0.06:
            continue
        p.mark([(x, z - 0.30 * k), (x + 0.03, z - 0.30 * k - 0.022), (x + k, z - 0.012), (x + k + 0.02, z + 0.012), (x + k, z + 0.014)], y - 0.01, "ride_wet")
