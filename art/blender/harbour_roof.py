"""Over the hall: lift 1 with its shaft, the balcony, the wet roof that winds round the glass, the photo spot, the bow, the line of lanterns, and
the terrace with lift 2 under the bow. Everything stands where plan.md says."""
import math
import random

from place_kit import bend, circle, rect, rounded
from harbour_hall import CX, CY, F, H, Near, line_on, oval, ring, sign, crane_flat

RIDGE = [(30, 17), (33, 17), (33, 16), (41, 16), (45, 17), (53, 17), (65, 13)]
LOOK = dict(top=H + "roof", ramp=H + "roof", side=H + "front", bevel=0.05)


def high(x):
    return 17 if x < 33 else 16 if x <= 41 else 16 + (x - 41) / 4 if x < 45 else 17 if x <= 53 else 17 - (x - 53) / 3


def up_down(p, c, z, y, up="mark_a", down="mark_a", k=1.0):
    """Two arrows of light, one up, one down: that is what a lift does, wherever it stands."""
    p.mark([(c - 0.17 * k, z + 0.07 * k), (c + 0.17 * k, z + 0.07 * k), (c, z + 0.30 * k)], y, H + up)
    p.mark([(c - 0.17 * k, z - 0.07 * k), (c, z - 0.30 * k), (c + 0.17 * k, z - 0.07 * k)], y, H + down)


def cabin(S, i, x0, x1, z, tall, glass, dark=False):
    """A lift as one knows it: a plate with a striped edge between two rails, a glass back, a roof with a lamp, a board with two arrows.
    dark: in the normal room nobody needs it, there it has a shut back, a small lamp and a dim board."""
    a, b = x0 + 0.06, x1 - 0.06
    with S.part(f"lift {i + 1}", lift=i, floor=1) as p:
        p.ground([(a, z), (b, z)], F, 1.2, deep=0.26, ends="ab", top=H + "lift_floor", ramp=H + "lift_floor", side=H + "lift", bevel=0.05)
        p.box(a + 0.05, b - 0.05, -0.95, 1.22, z + tall, z + tall + 0.2, H + "lift")
        p.box(a + 0.35, b - 0.35, -0.55, 0.85, z + tall + 0.2, z + tall + 0.34, H + "lift_dark")
        for x in (a + 0.09, b - 0.09):
            p.box(x - 0.05, x + 0.05, 1.10, 1.22, z, z + tall, H + "lift")
        for x in (a + (b - a) / 3, b - (b - a) / 3):
            p.box(x - 0.022, x + 0.022, 1.16, 1.21, z + 0.34, z + tall, H + "lift")
        p.box(a + 0.1, b - 0.1, 1.12, 1.22, z, z + 0.34, H + "lift_dark")
        p.box(a + 0.1, b - 0.1, 1.0, 1.06, z + 1.02, z + 1.08, H + "steel_b")
    with S.part(f"stripes of lift {i + 1}", lift=i, cast=0, line=0) as p:
        n = 7
        for u, v in ((a + 0.05, a + 0.62), (b - 0.62, b - 0.05)):
            w = (v - u) / 5
            for k in range(3):
                p.mark([(u + 2 * k * w, z - 0.24), (u + 2 * k * w + w, z - 0.24), (min(v, u + 2 * k * w + w * 1.6), z - 0.07), (min(v, u + 2 * k * w + w * 0.6), z - 0.07)], F, H + "hazard")
        p.poly([(a + 0.08, F + 0.09, z + 0.006), (b - 0.08, F + 0.09, z + 0.006), (b - 0.08, F + 0.19, z + 0.006), (a + 0.08, F + 0.19, z + 0.006)], H + "hazard")
    c = (a + b) / 2
    if dark:
        with S.part(f"shut back of lift {i + 1}", lift=i, when=1) as p:
            p.box(a + 0.14, b - 0.14, 1.02, 1.10, z + 0.34, z + tall, H + "pier_low", skip="ktb")
            for k in range(1, 9):
                p.wire([(a + 0.14, 1.01, z + 0.34 + k * (tall - 0.34) / 9), (b - 0.14, 1.01, z + 0.34 + k * (tall - 0.34) / 9)], 0.45)
        with S.part(f"dim light in lift {i + 1}", lift=i, line=0.4, sun=0, cast=0, when=1) as p:
            p.box(c - 0.35, c + 0.35, -0.2, 0.1, z + tall - 0.05, z + tall - 0.005, H + "lamp_dim", skip="t")
            up_down(p, c, z + 1.82, 1.0, "mark_low", "mark_low", 0.8)
    way = dict(when=2) if dark else {}
    with S.part(f"light in lift {i + 1}", lift=i, line=0.5, sun=0, cast=0, **way) as p:
        p.box(a + 0.7, b - 0.7, -0.3, 0.5, z + tall - 0.06, z + tall - 0.005, H + "lamp_near", skip="t")
        p.poly([(a + 0.12, 1.14, z + 0.35), (b - 0.12, 1.14, z + 0.35), (b - 0.12, 1.14, z + tall), (a + 0.12, 1.14, z + tall)], H + "lift_glass")
        # the board: two arrows of light, up and down
        p.mark(rounded(c - 0.24, c + 0.24, z + 1.42, z + 2.22, 0.05, 3), 1.10, H + "mark_board")
        up_down(p, c, z + 1.82, 1.09)
    with S.part(f"glow in lift {i + 1}", lift=i, line=0, sun=0, cast=0, **way) as p:
        p.poly([(a + 0.75, 1.08, z + tall - 0.06), (a + 0.12, 1.08, z + 0.35), (b - 0.12, 1.08, z + 0.35), (b - 0.75, 1.08, z + tall - 0.06)], H + "lift_glow")


def lift_one(S):
    cabin(S, 0, 26, 30, 7, 4.2, 1.2)
    with S.part("shaft of lift 1") as p:
        for x in (26.12, 29.88):                                              # two rails with teeth, a cross every few cells
            p.box(x - 0.06, x + 0.06, 1.28, 1.44, 6.4, 21.4, H + "steel"); p.box(x - 0.025, x + 0.025, 1.24, 1.28, 7.0, 21.2, H + "steel_b")
        for z in (12.0, 15.0, 18.4):
            p.box(26.12, 29.88, 1.36, 1.42, z - 0.05, z + 0.05, H + "steel")
        p.box(25.7, 30.3, F + 0.1, 2.5, 21.4, 21.52, H + "steel"); p.box(27.4, 28.6, -0.1, 0.9, 21.52, 21.95, H + "front")
        for x in (27.7, 28.3):
            p.cyl((x, 1.6, 7.0), (x, 1.6, 21.4), 0.018, H + "steel_b", 6, caps=False)
        for x in (25.86, 30.14):
            p.box(x - 0.05, x + 0.05, 1.2, 1.34, 17.0, 21.4, H + "steel")
        c = [(27.99 + 0.42 * math.cos(math.tau * i / 14), 21.02 + 0.42 * math.sin(math.tau * i / 14)) for i in range(14)]
        p.extrude([c], "xz", 1.52, 1.68, H + "lift"); p.box(27.86, 28.12, 1.42, 1.50, 20.9, 21.4, H + "steel")          # the wheel the cables run over
    with S.part("light in the shaft of lift 1", line=0.5, sun=0, cast=0) as p:    # one sees from the roof that something hangs in here
        p.box(26.6, 29.4, -0.5, 0.4, 21.33, 21.395, H + "lamp_near", skip="t")
        for x in (27.7, 28.3):
            p.mark([(x - 0.012, 17.0), (x + 0.022, 17.0), (x + 0.022, 20.9), (x - 0.012, 20.9)], 1.56, H + "lamp_near")
    with S.part("glow in the shaft of lift 1", line=0, sun=0, cast=0) as p:
        p.poly([(26.7, 1.25, 21.33), (26.2, 1.25, 17.0), (29.8, 1.25, 17.0), (29.3, 1.25, 21.33)], H + "lift_glow")
    with S.part("board beside lift 1", cast=0, when=2) as p:
        p.extrude([rounded(30.52, 31.08, 18.15, 19.2, 0.05, 3)], "xz", 1.3, 1.37, H + "mark_board", front=H + "mark_board", side=H + "mark_side"); p.box(30.76, 30.84, 1.33, 1.41, 17.0, 18.15, H + "steel")
    with S.part("board beside lift 1, light", line=0.35, sun=0, cast=0, when=2) as p:
        up_down(p, 30.8, 18.67, 1.29)
    with S.part("stripes at the stop of lift 1", floor=1, line=0, cast=0) as p:
        for k in range(8):
            y = F + 0.16 + 0.32 * k
            p.poly([(30.06, y, 17.008), (30.26, y, 17.008), (30.26, y + 0.17, 17.008), (30.06, y + 0.17, 17.008)], H + "hazard")
    with S.part("glass over lift 1", line=0, sun=0, cast=0) as p:
        p.poly([(26.2, 1.5, 7.0), (29.8, 1.5, 7.0), (29.8, 1.5, 21.4), (26.2, 1.5, 21.4)], H + "lift_glass_b")
        p.poly([(26.6, 1.49, 7.4), (27.0, 1.49, 7.4), (28.8, 1.49, 14.6), (28.4, 1.49, 14.6)], H + "glint"); p.poly([(26.9, 1.49, 15.6), (27.1, 1.49, 15.6), (28.4, 1.49, 21.0), (28.2, 1.49, 21.0)], H + "glint")
    sign(S, "sign in the shaft", 27.95, 1.62, 12.5, -1, 1, hang=14.95)


def balcony(S):
    with S.part("balcony, floor", floor=1) as p:
        p.ground([(20, 16), (26, 16)], F, 1.4, deep=0.6, ends="ab", rim=H + "front", **LOOK)
    with S.part("joints of the balcony", floor=1, cast=0) as p:
        for x in (22.0, 24.0):
            p.wire([(x, F + 0.05, 16.006), (x, 1.4, 16.006)], 0.35); p.wire([(x, F - 0.006, 15.93), (x, F - 0.006, 15.42)], 0.4)
        p.poly([(24, 1, 15.6), (24.1, 1, 15.6), (24, 1, 15.61)], H + "roof")
    with S.part("bushes in the trough", cast=0, line=0.7) as p:
        r = random.Random(6)
        p.box(20.14, 20.86, F + 0.35, 1.0, 17.0, 17.015, H + "soil", skip="b")
        for i in range(9):
            x, y = 20.24 + 0.52 * (i % 3) / 2, -0.7 + 0.18 * i
            for k in range(7):
                a = math.radians(30 + 20 * k + r.uniform(-8, 8)); l = r.uniform(0.22, 0.42)
                tip = (x + math.cos(a) * l, y - 0.01 * k, 17.02 + math.sin(a) * l); s = (0.03 * math.sin(a), 0.03 * math.cos(a))
                p.poly([(x - s[0], y - 0.01 * k, 17.02 + s[1]), (x + s[0], y - 0.01 * k, 17.02 - s[1]), tip][::1], H + ("leaf" if k % 2 else "leaf_b"))


def roof(S):
    with S.part("roof", floor=1) as p:
        p.ground([(33, 16), *RIDGE[3:]], F, 2.6, deep=0.6, ends="b", smooth=True, rim=H + "front", **LOOK)
        p.ground([(30, 17), (33, 17)], F, 2.6, deep=1.6, ends="ab", rim=H + "front", **LOOK)
    with S.part("roof seen from below", line=0.8) as p:                      # ribs across, a duct along: calm, dark
        for x in (35.7, 38.75, 47.5, 50.5):
            z = high(x) - 0.6
            p.box(x - 0.06, x + 0.06, F + 0.55, 2.5, z - 0.10, z, H + "front_dark", skip="t")
        for x in (56.2, 62.4):
            z = high(x) - 0.6
            p.extrude([[(x - 0.07, z - 0.13), (x + 0.07, z - 0.17), (x + 0.07, z - 0.02), (x - 0.07, z + 0.02)]], "xz", F + 0.6, 2.5, H + "front_dark")
    with S.part("joints of the roof", floor=1, cast=0) as p:
        for x in (36.6, 41.0, 45.0, 49.0, 53.0, 57.0, 61.0):
            z = high(x)
            p.wire([(x, F + 0.05, z + 0.007), (x, 2.55, z + 0.007)], 0.4); p.wire([(x, F - 0.006, z - 0.07), (x, F - 0.006, z - 0.58)], 0.42)
        for a, b in ((33.05, 41), (41, 45), (45, 53), (53, 64.9)):
            p.wire([(a, 1.95, high(a) + 0.007 if a > 33.1 else 16.007), (b, 1.95, high(b) + 0.007)], 0.35)
        for x0, x1, z in ((30, 33, 16.2),):
            p.wire([(x0 + 0.05, F - 0.006, z), (x1 - 0.05, F - 0.006, z)], 0.5)
        p.bolts([(x, z) for x in (30.3, 32.7) for z in (15.62, 16.0, 16.4, 16.75)], F, r=0.032, w=0.45)
        p.poly([(41, 1, 15.6), (41.1, 1, 15.6), (41, 1, 15.61)], H + "roof")
    with S.part("wheel of the lift", cast=0) as p:                            # behind a grate in the block: what pulls lift 1
        p.mark(rect(30.62, 32.38, 15.66, 16.16), F - 0.002, H + "front_dark")
        for i in range(1, 8):
            p.wire([(30.62 + 0.22 * i, F - 0.012, 15.66), (30.62 + 0.22 * i, F - 0.012, 16.16)], 0.5)
    with S.part("rail of the roof") as p:
        xs = [33.3 + (64.2 - 33.3) * i / 22 for i in range(23)]
        for h, w in ((1.0, 0.036), (0.52, 0.02)):
            p.tube([(x, 2.52, high(x) + h) for x in sorted(xs + [41.0, 45.0, 53.0])], w, H + "rail_dark", 6)
        for x in xs:
            p.box(x - 0.03, x + 0.03, 2.49, 2.55, high(x) - 0.05, high(x) + 0.98, H + "rail_dark", skip="tb")
        p.railing(30.1, 32.9, 2.5, 17, H + "rail_dark", h=1.0, step=1.4, r=0.036)
    with S.part("glass roof, frame") as p:
        ring(p, 0, 180, -0.12, 0.16, 16.34, 16.56, H + "mast")
        for a in range(10, 180, 20):
            (x0, y0), (x1, y1) = oval(a, 0.1), (49.9 + 1.75 * math.cos(math.radians(a)), 6 + 1.35 * math.sin(math.radians(a)))
            p.tube([(x0, y0, 16.45), (x1, y1, 16.5)], 0.045, H + "mast", 5, caps=False)
        ring_ = lambda k: [(CX + (11 * k) * math.cos(math.radians(a)), CY + 10 * k * math.sin(math.radians(a)), 16.47) for a in range(6, 176, 6)]
        p.tube(ring_(0.62), 0.03, H + "mast", 5, caps=False)
        q = [math.tau * i / 28 for i in range(28)]
        e = lambda k, z, a: (49.9 + 1.75 * k * math.cos(a), 6 + 1.35 * k * math.sin(a), z)
        for a, b in zip(q, q[1:] + q[:1]):
            p.face(p.pts([e(1.06, 16.4, a), e(1.06, 16.4, b), e(1.06, 16.66, b), e(1.06, 16.66, a)]), H + "mast", True)
            p.poly([e(1.06, 16.66, a), e(1.06, 16.66, b), e(0.94, 16.66, b), e(0.94, 16.66, a)], H + "mast"); p.poly([e(0.94, 16.4, a), e(0.94, 16.4, b), e(1.06, 16.4, b), e(1.06, 16.4, a)], H + "mast")
    with S.part("light of the glass roof", line=0, sun=0, cast=0) as p:         # lit from below, flat like a pond
        def pond(k, mat, z, cx=CX, cy=CY, n=5):
            p.poly([(cx + 11 * k * math.cos(math.radians(a)), max(2.62, cy + 10 * k * math.sin(math.radians(a))), z) for a in range(0, 181, n)], H + mat)
        pond(0.985, "roof_glow", 16.46); pond(0.80, "roof_glow", 16.465); pond(0.55, "roof_glow", 16.47)
        p.poly([(CX + 10.8 * math.cos(math.radians(a)), max(2.62, CY + 9.8 * math.sin(math.radians(a))), 16.42) for a in range(180, -1, -5)], H + "roof_dim")      # from below: a little darker than the sky
    with S.part("ring of the beam", line=0.5, sun=0, cast=0) as p:
        for a, b in zip(q, q[1:] + q[:1]):
            p.poly([e(0.99, 16.67, a), e(0.99, 16.67, b), e(0.92, 16.67, b), e(0.92, 16.67, a)], H + "cyan_lit"); p.poly([e(0.90, 16.385, a), e(0.90, 16.385, b), e(1.0, 16.385, b), e(1.0, 16.385, a)], H + "cyan_lit")
    with S.part("beam over the roof", line=0, sun=0, cast=0) as p:
        for r0, r1, y in ((1.45, 2.75, 6.06), (0.95, 1.9, 6.04)):                # it fades out upwards in steps
            w = lambda z: r0 + (r1 - r0) * (z - 16.7) / 9.5
            for za, zb, m in ((16.7, 19.3, "beam_b"), (19.3, 22.4, "beam_c"), (22.4, 26.2, "beam_d")):
                p.poly([(49.9 - w(za), y, za), (49.9 + w(za), y, za), (49.9 + w(zb), y, zb), (49.9 - w(zb), y, zb)], H + m)
    S.hologram("crane", "crane_still", 49.23, 6, 19.85, 3.8, "cyan", column=False)
    for x, when in ((49.0, 1), (52.8 - 0.6, 2)):                                # the plate one stands on to take the picture
        with S.part(f"photo spot {when}", when=when, line=0.6, sun=0, cast=0, floor=1) as p:
            z = 17.008
            o = lambda k, a: (x + 0.85 * k * math.cos(a), 0.35 + 0.62 * k * math.sin(a), z)
            p.poly([(c[0], c[1], z) for c in (o(1.0, a) for a in q)], H + "spot_plate")
            for a, b in zip(q, q[1:] + q[:1]):
                p.poly([(*o(0.92, a)[:2], z + 0.004), (*o(0.92, b)[:2], z + 0.004), (*o(0.80, b)[:2], z + 0.004), (*o(0.80, a)[:2], z + 0.004)][::1], H + "cyan_line")
            for d in (-0.17, 0.17):                                             # two feet
                p.poly([(x + d + 0.085 * math.cos(a), 0.44 + 0.13 * math.sin(a), z + 0.006) for a in q[::3]], H + "cyan_line"); p.poly([(x + d + 0.065 * math.cos(a), 0.17 + 0.07 * math.sin(a), z + 0.006) for a in q[::3]], H + "cyan_line")


def lanterns(S, name, A, B, sag, m, way, when=0):
    """A line of lanterns that hangs from A to B, with small cranes among them: it shows where a leap leads."""
    n = 2 * m
    at = lambda t: tuple(A[j] + (B[j] - A[j]) * t - (sag * 4 * t * (1 - t) if j == 2 else 0) for j in range(3))
    with S.part("line of lanterns" + name, cast=0, when=when) as p:
        p.wire([at(i / n) for i in range(n + 1)], 1.1)
        for i in range(1, m):
            if i % 6 != 3:
                x, y, z = at(i / m)
                p.box(x - 0.05, x + 0.05, y - 0.05, y + 0.05, z - 0.12, z, H + "lamp_cap"); p.box(x - 0.06, x + 0.06, y - 0.06, y + 0.06, z - 0.58, z - 0.54, H + "lamp_cap")
    with S.part("lanterns" + name, line=0.7, sun=0, cast=0, when=when) as p:
        for i in range(1, m):
            x, y, z = at(i / m)
            if i % 6 == 3:                                                      # among them small cranes: this is the way down
                p.wire([(x, y, z), (x, y, z - 0.2)], 0.6); crane_flat(p, x - 0.1 * way, y - 0.03, z - 1.05, 0.88, way)
            else:
                p.lathe(x, y, [(0.07, z - 0.54), (0.17, z - 0.45), (0.20, z - 0.33), (0.17, z - 0.21), (0.07, z - 0.12)], H + "lantern", 10, sides=[H + "lantern_b", H + "lantern", H + "lantern", H + "lantern_b"])
    with S.part("lanterns, glow" + name, line=0, sun=0, cast=0, when=when) as p:
        for i in range(1, m):
            if i % 6 != 3:
                x, y, z = at(i / m)
                for k in (0.42, 0.66):
                    p.mark(circle(x, z - 0.33, k, 16), y + 0.24, H + "glow_c")


def second_line(S):
    """Only in the turned room: from the balcony down to the deck, where that way leaps."""
    with S.part("mast on the balcony, post on the deck", when=2) as p:
        p.box(20.32, 20.48, 1.42, 1.58, 16.0, 19.0, H + "mast"); p.box(20.2, 20.6, 1.3, 1.7, 16.0, 16.12, H + "plate"); p.cyl((20.4, 1.5, 19.0), (20.4, 1.5, 19.1), 0.11, H + "mast", 10)
        p.box(15.13, 15.27, 0.52, 0.66, 0.0, 3.4, H + "mast"); p.box(15.02, 15.38, 0.42, 0.76, 0.0, 0.10, H + "plate")
    lanterns(S, ", turned", (20.4, 1.5, 18.95), (15.2, 0.6, 3.35), 0.9, 15, -1, 2)


def bow(S):
    with S.part("mast at the bow") as p:
        p.box(64.62, 64.78, 1.82, 1.98, 12.9, 17.2, H + "mast"); p.box(64.5, 64.9, 1.7, 2.1, 13.0, 13.25, H + "plate"); p.cyl((64.7, 1.9, 17.2), (64.7, 1.9, 17.3), 0.11, H + "mast", 10)
    lanterns(S, "", (64.7, 1.9, 17.12), (78.95, 2.04, -1.75), 1.6, 22, 1)
    sign(S, "sign at the bow", 63.2, 2.58, 14.55, 1, 1, post_to=high(63.2) - 0.02)


def terrace(S):
    cabin(S, 1, 61, 65, -7, 2.7, 1.2, dark=True)
    with S.part("terrace under the bow", floor=1) as p:
        p.ground([(65, 9), (68, 9)], F, 1.6, deep=0.6, ends="ab", rim=H + "front", **LOOK)
        p.ground([(66, 10), (68, 10)], -1.3, 1.0, deep=1.0, ends="ab", rim=H + "bench", top=H + "bench_top", ramp=H + "bench_top", side=H + "bench", bevel=0.05)
        p.ground([(66.02, 11), (67, 11)], -1.22, 0.8, deep=1.0, ends="ab", rim=H + "crate", top=H + "crate_top", ramp=H + "crate_top", side=H + "crate", bevel=0.05)
    catch_cloth(S)
    with S.part("frame of lift 2") as p:
        for x in (61.13, 64.87):
            for y in (-1.14, 1.34):
                p.box(x - 0.06, x + 0.06, y - 0.06, y + 0.06, -7.0, 12.15 if y > 0 else 9.0, H + "steel")
        for z in (-3.0, 1.0, 5.0, 8.7, 12.1):
            p.box(61.13, 64.87, 1.30, 1.38, z - 0.05, z + 0.05, H + "steel")
        for z0, z1 in ((-3.0, 1.0), (1.0, 5.0), (5.0, 8.7)):
            p.tube([(61.13, 1.36, z0), (64.87, 1.36, z1)], 0.022, H + "steel", 5, caps=False)
        for z in (-3.0, 1.0, 5.0):
            for x in (61.13, 64.87):
                p.box(x - 0.03, x + 0.03, -1.14, 1.34, z - 0.04, z + 0.04, H + "steel", skip="kf")
        for y in (-0.9, 0.9):
            p.extrude([[(65.0, 7.4), (65.0, 8.4), (66.9, 8.4)]], "xz", y - 0.08, y + 0.08, H + "front_dark")
        p.box(67.5, 67.68, 1.62, 1.8, -7.0, 8.9, H + "mast"); p.box(67.36, 67.82, 1.5, 1.95, -7.0, -6.85, H + "plate")
        p.railing(65.2, 67.9, 1.5, 9, H + "rail_dark", h=1.05, step=1.3, r=0.036)
    with S.part("boards of the box bench", cast=0) as p:
        for z in (9.25, 9.5, 9.75):
            p.wire([(66.02, -1.308, z), (67.98, -1.308, z)], 0.45)
        for x in (66.1, 67.9):
            p.bolts([(x, z) for z in (9.12, 9.37, 9.62, 9.84)], -1.3, r=0.022, w=0.4)
        for z in (10.27, 10.52, 10.77):
            p.wire([(66.04, -1.228, z), (66.98, -1.228, z)], 0.42)
        for x in (66.13, 66.89):
            p.box(x - 0.055, x + 0.055, -1.26, -1.22, 10.03, 10.94, H + "crate_b", skip="k")
        crane_flat(p, 66.5, -1.265, 10.34, 0.40, -1, ("crate_ink", "crate_ink", "crate_ink"))
    with S.part("lamp under the terrace", line=0.5, sun=0, cast=0) as p:
        p.box(65.3, 67.7, -0.2, 0.0, 8.33, 8.39, H + "lamp_near", skip="t")


def catch_cloth(S):
    """Behind the edge a cloth hangs in a frame of pipes, two cells lower: whoever jumps too far over the crates falls into it and is up again with one leap."""
    y0, y1, z = F, 1.45, 7.0
    with S.part("catch cloth", floor=1) as p:
        p.ground([(68.05, z), (69.95, z)], y0 + 0.02, y1, deep=0.10, ends="ab", rim=H + "cloth_rim", top=H + "cloth", ramp=H + "cloth", side=H + "cloth_side", bevel=0.03)
    with S.part("stripes of the cloth", floor=1, cast=0, line=0) as p:
        for x in (68.34, 68.94, 69.54):
            p.poly([(x - 0.14, y0 + 0.12, z + 0.008), (x + 0.14, y0 + 0.12, z + 0.008), (x + 0.14, y1 - 0.06, z + 0.008), (x - 0.14, y1 - 0.06, z + 0.008)], H + "cloth_b")
    with S.part("frame of the cloth") as p:
        for y in (y0 + 0.02, y1 + 0.04):
            p.tube([(67.9, y, z - 0.14), (70.05, y, z - 0.14)], 0.045, H + "steel_b", 6, caps=False)
            p.tube([(70.0, y, z - 0.12), (67.95, y, 8.55)], 0.022, H + "steel_b", 5, caps=False)
            p.tube([(69.6, y, z - 0.16), (68.0, y, 5.7)], 0.03, H + "steel", 5, caps=False)
            p.box(67.86, 67.98, y - 0.05, y + 0.05, 5.6, 8.42, H + "steel", skip="kt")
        p.tube([(70.02, y0, z - 0.14), (70.02, y1 + 0.04, z - 0.14)], 0.045, H + "steel_b", 6, caps=False)
        for x in (68.35, 68.8, 69.25, 69.7):                                   # what it is laced on with
            p.wire([(x - 0.06, y0 - 0.03, z - 0.05), (x + 0.06, y0 - 0.03, z - 0.2)], 0.9)


def no_way(S):
    """Normal room: at the end of the ramp a closed wall stands before the lift, and on it the way: back, up to the left."""
    x0, x1, z0, z1, y = 61.0, 65.0, 4.35, 8.72, F - 0.12
    with S.part("shut front of lift 2", when=1) as p:
        p.box(x0, x1, y, y + 0.08, z0, z1, H + "office", skip="k")
        for x in (62.0, 63.0, 64.0):
            p.wire([(x, y - 0.005, z0), (x, y - 0.005, z1)], 0.5)
        p.box(x0, x1, y - 0.05, y, z0, z0 + 0.16, H + "plate", skip="k"); p.box(x0, x1, y - 0.05, y, z1 - 0.16, z1, H + "plate", skip="k")
        p.bolts([(x, z) for x in (61.2, 62.8, 63.2, 64.8) for z in (z0 + 0.08, z1 - 0.08)], y - 0.05, r=0.03, w=0.42)
        p.extrude([rounded(61.45, 64.35, 5.25, 7.65, 0.08, 3)], "xz", y - 0.12, y - 0.02, H + "mark_board", front=H + "mark_board", side=H + "mark_side")
        p.box(61.7, 64.1, y - 0.5, y, 8.02, 8.12, H + "plate", skip="k")
    with S.part("way on the shut front", when=1, line=0.4, sun=0, cast=0) as p:
        crane_flat(p, 63.45, y - 0.135, 5.68, 1.12, -1)
        for k in range(3):                                                       # three strokes that climb up to the left
            c, z = 62.48 - 0.34 * k, 6.36 + 0.34 * k
            p.mark([(c - 0.30, z + 0.30), (c - 0.30, z - 0.16), (c - 0.18, z - 0.16), (c - 0.18, z + 0.18), (c + 0.16, z + 0.18), (c + 0.16, z + 0.30)], y - 0.135, H + ("mark_c", "mark_b", "mark_a")[k])
        p.box(61.8, 64.0, y - 0.46, y - 0.2, 7.96, 8.02, H + "lamp_near", skip="t")
    with S.part("light on the shut front", when=1, line=0, sun=0, cast=0) as p:
        p.mark([(61.2, z0 + 0.17), (64.6, z0 + 0.17), (64.0, 7.98), (61.8, 7.98)], y - 0.008, H + "lift_glow")


def build(S):
    lift_one(S)
    balcony(S)
    roof(S)
    bow(S)
    second_line(S)
    terrace(S)
    no_way(S)
