"""The harbour of light: a water bus harbour on a rainy night, under a giant woman of light. REBUILD=1 art/place.sh harbour

Its grid is game/rooms/harbour_01.json. x and height are the cells of the room, height 0 is the steel deck at the left door. The open water
stands at -7.6, the promenade on the other side of the basin at -7. One goes along the deck, through a round hall, back over a lit bridge past
her face, over the roof, and leaps down to the quay.
What stands in the first picture was measured in the picture this district was made from: own() turns a point of that picture into a point of the
room at any depth, so a true body stands exactly where the drawing had it. The tools for that are in harbour_parts.py.
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from place_kit import Place, bend, circle, rect, rounded
from harbour_parts import (PAV, PIER, ROUND, SIGN, WOMAN, Flat, Mist, Room, Round, bar, evenly, flat_ring, ladder, own, palm, pane, person, post, seam, spot, wall)

import harbour_hall
import harbour_quay
import harbour_roof

S = Place("harbour", seed=11, palette="harbour")
S.wide(90)
S.mirror(-34, 98, -8, 32, deep=50)
S.doors(0, 90, -7)
WATER, PROM, F = -7.6, -7.0, -1.5
LOW = WATER + 0.03                                                          # the feet of what stands over there: not in the water
S.pool(-60, 150, WATER, 41.9)
H = "harbour_"
COLD = (H + "cold", H + "cold_b", H + "cold")


# ================================================================== left, close: the pier one comes out of
def pier():
    P = lambda px, py, y=0.9: spot(px, py, y, PIER)
    X = lambda px, y=0.9: own(px, 0, y, PIER)[0]
    Z = lambda py, y=0.9: own(0, py, y, PIER)[1]
    LEFT, TOP, LOW = -6.0, 20.0, -8.4
    with S.part("pier", when=1) as p:
        def q(mat, *ps):
            p.poly(ps, mat)
        xu, yu, xl, yl = X(195), 1.785, X(218), 1.97                      # the right edge of its front above and below, and how deep the side goes that turns to us
        su, sl = own(231, 0, yu, PIER)[0], own(260, 0, yl, PIER)[0]
        zc, zo, zl = Z(165), Z(300), Z(474)                               # the seam, the upper edge of the block that stands out, the top of the lower wall
        # upper wall, with its paler side
        q(H + "pier", (LEFT, 0.9, zo), (xu, 0.9, zo), (xu, 0.9, TOP), (LEFT, 0.9, TOP))
        q(H + "pier_side", (xu, 0.9, Z(272)), P(231, 304, yu), (su, yu, TOP), (xu, 0.9, TOP))
        # lower wall and its side
        d0, d1, dz = X(34), X(144), Z(539)
        q(H + "pier", (LEFT, 0.9, LOW), (d0, 0.9, LOW), (d0, 0.9, zl), (LEFT, 0.9, zl))
        q(H + "pier", (d1, 0.9, LOW), (xl, 0.9, LOW), (xl, 0.9, zl), (d1, 0.9, zl))
        q(H + "pier", (d0, 0.9, dz), (d1, 0.9, dz), (d1, 0.9, zl), (d0, 0.9, zl))
        q(H + "pier_side", (xl, 0.9, LOW), (sl, yl, LOW), P(260, 477, yl), (xl, 0.9, Z(455)))
        # the block that stands out over the door: front, sloping foot, side, black underneath
        yf = 0.42
        G = lambda px, py: P(px, py, yf)
        q(H + "pier_low", (LEFT, yf, G(0, 424)[2]), G(178, 424), G(197, 395), G(196, 304), (LEFT, yf, G(0, 304)[2]))
        q(H + "pier_dark", (LEFT, 0.9, zl), P(122, 474), G(178, 424), (LEFT, yf, G(0, 424)[2]))
        q(H + "pier_dark", P(122, 474), (xl, 0.9, zl), G(178, 424)); q(H + "pier_black", (xl, 0.9, zl), P(258, 476, yl), G(178, 424))
        q(H + "pier_black", G(178, 424), P(258, 476, yl), P(284, 445, 1.9)); q(H + "pier_black", G(178, 424), P(284, 445, 1.9), G(197, 395))
        q(H + "pier_side", G(197, 395), P(284, 445, 1.9), P(284, 348, 1.9), G(196, 272))
        q(H + "pier_side", G(196, 304), G(196, 272), P(196, 272, 0.9), P(196, 304, 0.9))
        q(H + "pier_low", G(196, 272), P(284, 348, 1.9), P(231, 304, yu), P(195, 272))
        q(H + "pier_low", (LEFT, yf, G(0, 304)[2]), G(196, 304), P(196, 300), (LEFT, 0.9, zo))
    with S.part("panels of the pier", when=1, cast=0) as p:
        def plate(px0, px1, py0, py1, mat, y0, y1=0.9):
            x0, z1 = P(px0, py0, y0)[0], P(px0, py0, y0)[2]
            x1, z0 = P(px1, py1, y0)[0], P(px1, py1, y0)[2]
            p.box(x0, x1, y0, y1, z0, z1, mat, skip="b")
        plate(33, 112, -260, 164, H + "pier_b", 0.72); plate(33, 112, 167, 291, H + "pier_b", 0.72); plate(33, 112, 292, 304, H + "pier_low", 0.62)
        plate(-60, 29, 233, 298, H + "pier_b", 0.5); plate(-60, 22, -260, 232, H + "pier_dark", 0.8)
        plate(101, 111, 306, 344, H + "pier_low", 0.32, 0.42); plate(36, 98, 317, 344, H + "pier_dark", 0.38, 0.42)
        plate(36, 100, 383, 417, H + "pier", 0.36, 0.42)
    with S.part("seams of the pier", when=1, cast=0) as p:
        L = lambda y, w, *ps: p.wire([(q[0], y - 0.012, q[2]) for q in (P(a, b, y) for a, b in ps)], w)
        L(0.9, 0.8, (112, 165), (195, 165)); L(0.9, 0.8, (0, 497), (218, 497)); L(0.9, 0.7, (145, 497), (145, 539)); L(0.9, 0.7, (54, 480), (54, 497))
        L(0.9, 0.7, (0, 570), (32, 570)); L(0.9, 0.5, (11, 571), (11, 722)); L(0.9, 0.8, (0, 723), (32, 723)); L(0.9, 0.8, (145, 727), (218, 727)); L(0.9, 0.5, (186, 728), (186, 780)); L(0.9, 0.4, (146, 780), (218, 780))
        L(0.42, 0.6, (0, 418), (196, 418)); L(0.42, 0.5, (100, 345), (100, 418))

        def side(w, *ps):                                                 # on the sides that turn to us: a point is given by how far it is from the front edge
            p.wire([(xu + (own(231, 0, yu, PIER)[0] - xu) * t + 0.006, 0.9 + (yu - 0.9) * t - 0.01, z) for t, z in ps], w)
        side(0.9, (0, Z(165)), (1, Z(190, yu)))
    with S.part("stains on the pier", when=1, cast=0) as p:
        r = random.Random(71)
        for px, py, y, hang, w in ((118, 170, 0.70, 1.6, 0.03), (128, 300, 0.86, 0.0, 0.0), (150, 166, 0.88, 2.2, 0.035), (171, 166, 0.88, 1.1, 0.025), (186, 166, 0.88, 1.7, 0.03), (52, 168, 0.70, 0.9, 0.03), (78, 168, 0.70, 1.4, 0.025),
                                   (24, 310, 0.40, 1.2, 0.03), (118, 310, 0.40, 0.9, 0.03), (168, 310, 0.40, 1.5, 0.035), (182, 310, 0.40, 0.7, 0.025), (70, 390, 0.34, 0.35, 0.02), (90, 390, 0.34, 0.5, 0.02),
                                   (12, 500, 0.88, 1.1, 0.03), (160, 500, 0.88, 1.5, 0.03), (176, 500, 0.88, 0.8, 0.025), (204, 500, 0.88, 2.0, 0.035), (22, 726, 0.88, 0.5, 0.02), (196, 730, 0.88, 0.6, 0.025)):
            if w:
                q_ = P(px, py, y)
                p.drip(q_[0], q_[2], y - 0.004, hang * r.uniform(0.9, 1.1), H + "pier_stain", w)
        for px, py, y in ((116, 172, 0.70), (116, 284, 0.70), (38, 172, 0.70), (106, 172, 0.70), (38, 284, 0.70), (106, 284, 0.70), (150, 505, 0.88), (212, 505, 0.88), (150, 718, 0.88), (212, 718, 0.88), (8, 505, 0.88), (28, 505, 0.88), (28, 564, 0.88), (8, 578, 0.88), (28, 578, 0.88), (6, 312, 0.40), (190, 312, 0.40), (190, 412, 0.40), (110, 412, 0.40), (6, 412, 0.40)):
            q_ = P(px, py, y)
            p.mark(circle(q_[0], q_[2], 0.032, 8), y - 0.006, H + "pier_black")
    with S.part("cable on the pier", when=1, cast=0) as p:
        q_ = [P(212, 166, 0.86), P(212, 260, 0.86), P(212, 268, 0.86)]
        x, zt, zl_ = P(205, 0, 0.84)[0], 19.0, Z(500, 0.84)
        p.tube(bend([(X(150, 0.86), 0.86, Z(516, 0.86)), (X(208, 0.86), 0.86, Z(516, 0.86)), (X(208, 0.86), 0.86, -7.9)], 0.12, 5), 0.015, H + "pier_dark", 6)
        for py in (560, 640, 720):
            p.box(X(208, 0.86) - 0.05, X(208, 0.86) + 0.05, 0.82, 0.9, Z(py, 0.86) - 0.03, Z(py, 0.86) + 0.03, H + "steel")
    with S.part("door of the pier", when=1) as p:
        y = 1.12
        x0, x1, z0, z1 = X(42, y), X(136, y), -0.02, Z(551, y)
        p.box(d0, d0 + 0.10, 0.84, y, 0, dz, H + "frame"); p.box(d1 - 0.10, d1, 0.84, y, 0, dz, H + "frame"); p.box(d0, d1, 0.84, y, dz - 0.10, dz, H + "frame")
        w0, w1, h0, h1 = X(89, y), X(104, y), Z(638, y), Z(574, y)
        p.extrude([rect(x0, x1, z0, z1), rect(w0, w1, h0, h1)], "xz", y, y + 0.06, H + "steel")
        p.box(w0, w1, y + 0.04, y + 0.05, h0, h1, H + "pier_black", skip="lrtb")
        a, b, c, d = X(120, y), X(131, y), Z(700, y), Z(663, y)
        p.box(a, b, y - 0.05, y, c, d, H + "steel_b"); p.cyl((0.5 * (a + b), y - 0.07, d - 0.12), (0.5 * (a + b), y - 0.05, d - 0.12), 0.022, H + "pier_black", 10); p.box(a + 0.03, b - 0.03, y - 0.12, y - 0.09, c + 0.05, c + 0.24, H + "steel_b"); p.box(a + 0.045, b - 0.045, y - 0.09, y - 0.05, c + 0.2, c + 0.24, H + "steel_b")
        for za, zb in ((585, 568), (788, 770)):
            p.box(X(41, y), X(47, y), y - 0.03, y, Z(za, y), Z(zb, y), H + "steel_b")
    with S.part("lamp over the door", when=1) as p:
        a, b, c, d = X(58, 0.7), X(138, 0.7), Z(527, 0.7), Z(507, 0.7)
        p.extrude([rounded(a, b, c, d, 0.07), rounded(a + 0.05, b - 0.05, c + 0.045, d - 0.045, 0.05)], "xz", 0.80, 0.9, H + "frame")
    with S.part("tube of the lamp over the door", when=1, line=0, sun=0, cast=0) as p:
        p.extrude([rounded(a + 0.05, b - 0.05, c + 0.045, d - 0.045, 0.05)], "xz", 0.815, 0.9, H + "lamp_near", side=H + "lamp_near")
    with S.part("light of the lamp over the door", when=1, line=0, cast=0, sun=0) as p:
        for i in range(11):
            g = 0.03 + 0.045 * i
            p.mark(rounded(a - g, b + g, c - g * 1.5, d + g * 0.7, min(0.25, g + 0.02)), 0.888 - i * 0.002, H + "glow_c")
    with S.part("stripes on the corner", when=1, cast=0) as p:
        at = lambda t, z: (xl + (sl - xl) * t + 0.012, 0.9 + (yl - 0.9) * t - 0.012, z)
        za, zb, zc_, zd = Z(727), Z(663), Z(733, yl), Z(671, yl)
        lo, hi = (lambda t: za + (zc_ - za) * t), (lambda t: zb + (zd - zb) * t)
        p.poly([at(0, lo(0)), at(1, lo(1)), at(1, hi(1)), at(0, hi(0))], H + "pier_side_b")
        s = 0.62
        for i in range(-2, 4):                                            # each stripe leans to the right
            t0 = i * 0.5 + 0.08
            q = [(t0, 0.0), (t0 + 0.25, 0.0), (t0 + 0.25 + s, 1.0), (t0 + s, 1.0)]
            for side_, keep in ((0.0, 1), (1.0, -1)):
                out = []
                for u, v in zip(q, q[1:] + q[:1]):
                    e, f = (u[0] - side_) * keep, (v[0] - side_) * keep
                    if e >= 0:
                        out.append(u)
                    if e * f < 0:
                        k = e / (e - f)
                        out.append((u[0] + (v[0] - u[0]) * k, u[1] + (v[1] - u[1]) * k))
                q = out
                if len(q) < 3:
                    break
            if len(q) > 2:
                p.poly([(lambda c_: (c_[0] + 0.003, c_[1] - 0.003, c_[2]))(at(t, lo(t) + (hi(t) - lo(t)) * h)) for t, h in q], H + "hazard")
    with S.part("pipes of the pier", when=1) as p:
        for px, py, y in ((129, 351, 0.30), (161, 380, 0.22)):
            x, z = X(px, y), Z(py, y)
            p.tube(bend([(x, y, 17.0), (x, y, z), (LEFT, y, z)], 0.40, 8), 0.074, H + "copper", 14)
            for za, zb in (((z + 0.5, 7.6), (7.75, 9.2), (9.3, 17.0)) if px < 140 else ((9.0, 9.35),)):
                p.poly([(x + 0.005, y - 0.076, za), (x + 0.045, y - 0.066, za), (x + 0.045, y - 0.066, zb), (x + 0.005, y - 0.076, zb)], H + "copper_hot")
            for xa, xb in (((x - 0.62, x - 0.42),) if px < 140 else ((X(66, y), X(85, y)), (X(95, y), x - 0.42), (X(-20, y), X(28, y)))):
                p.poly([(xa, y - 0.074, z + 0.012), (xb, y - 0.074, z + 0.012), (xb, y - 0.058, z + 0.05), (xa, y - 0.058, z + 0.05)], H + "copper_hot")
        for px, py, y in ((131, 234, 0.30), (158, 293, 0.22)):
            x, z = X(px, y), Z(py, y)
            p.box(x - 0.17, x + 0.17, y - 0.11, y + 0.60, z - 0.07, z + 0.07, H + "copper_b")
        for px, py, y, r in ((64, 351, 0.30, 0.10), (90, 380, 0.22, 0.10), (33, 380, 0.22, 0.10)):
            x, z = X(px, y), Z(py, y)
            p.cyl((x - 0.045, y, z), (x + 0.045, y, z), r, H + "copper_b", 14)


# ================================================================== the round house on the left, in three tiers, with its glass hall
def round_house():
    r = random.Random(5)
    m = Mist(S, "round house", 12.0, -8.0, 0.0, 0.48, steps=34, soft=1.3, lamps=0.25)
    A = Round(-16, 62, 11.3, tx=-0.085, ty=-0.12)
    ax = lambda px, py: A.px(px, py, ROUND)
    # the top tier: parapet with a strip of small windows, the band of windows, the wall under it
    wall(m, A, 13.13, 16.5, H + "house"); wall(m, A, 5.0, 9.45, H + "house")
    flat_ring(m, A, 16.5, H + "house_top", -11, 0.0)
    seam(m, A, *A.ends, 16.5, 1.0); seam(m, A, *A.ends, 13.13, 0.8); seam(m, A, *A.ends, 9.45, 0.8); seam(m, A, *A.ends, 16.05, 0.35)
    post(m, A, A.long, 5.0, 16.5, 1.0)
    s0, s1 = ax(200, 380)[0], A.long
    q = Room(m, A, s0, s1, 9.45, 13.13, r, deep=2.4, tones=("in", "in_mid", "in", "in_hot"), shine="hot")
    q.things(12, tall=(0.10, 0.22), wide=(0.6, 1.8), mats=[H + "in_dim", H + "in_mid", H + "in_dark"]); q.things(5, tall=(0.34, 0.6), wide=(0.3, 0.7), mats=[H + "in_mid", H + "in_dim"])
    q.lamps(20, high=0.09, long=(0.8, 2.2), below=0.10, spread=0.34)
    q.light(9.9, 12.6, H + "warm_air", n=3, soft=0.12); q.glass(12.35, 13.13, H + "glass")
    for px, h, t in ((411, 2.35, 0.2), (396, 1.3, 0.5), (428, 1.5, -0.3), (454, 1.1, 0.4)):
        q.palm(ax(px, 420)[0], h, 0.6, t)
    big = [ax(px, 400)[0] for px in (284, 366, 428, 481, 520, 545, 577, 599)]
    posts = sorted(big + [ax(px, 400)[0] for px in (222, 243, 264, 302, 325, 346, 398, 455, 499, 508, 532, 561, 588, 604)])
    q.frame(posts, (12.35, 10.5), thick=0.26, thin=0.09, strong=[posts.index(b) for b in big])
    for a, b in ((517, 534), (538, 554), (557, 573), (577, 588), (591, 601)):
        pane(m, A, ax(a, 335)[0], ax(b, 345)[0], 15.05, 15.5, H + "in_hot", 0.05)
    # a lower block that leans on it in front
    e0, e1, e2 = ax(200, 400)[0], ax(331, 400)[0], ax(355, 400)[0]
    for a, b, z, o in ((e0, e1, 11.25, 0.9), (e1, e2 - 0.45, 10.75, 0.7), (e2 - 0.45, e2, 10.05, 0.7)):
        pane(m, A, a, b, 6.4, z, H + "house_b", o); seam(m, A, a, b, z, 0.8, o)
        m.poly([A.at(b, 6.4, o), A.at(b, 6.4, 0.0), A.at(b, z, 0.0), A.at(b, z, o)], H + "house"); post(m, A, b, 6.4, z, 0.8, o)
    # the second tier, wider: its edge, a low strip of windows right round it, the wall under it
    B = Round(-15, 61, 13.2, tx=-0.05, ty=-0.16)
    bx = lambda px, py: B.px(px, py, ROUND)
    top = 7.9
    wall(m, B, 4.82, top, H + "house"); wall(m, B, 2.9, 4.0, H + "house")
    flat_ring(m, B, top, H + "house_top", -4, 0.0)
    seam(m, B, *B.ends, top, 1.0); seam(m, B, *B.ends, 2.9, 0.9); seam(m, B, *B.ends, 6.9, 0.3); post(m, B, B.long, 2.9, top, 1.0)
    flat_ring(m, B, 2.9, H + "house_low", -0.8, 0.0, up=False)
    q = Room(m, B, bx(215, 510)[0], B.long, 4.0, 4.82, r, deep=1.6, tones=("in", "in_mid", "in", "in_hot"), wide=(0.8, 3.0), shine="hot")
    q.lamps(11, high=0.06); q.light(4.05, 4.7, H + "warm_air", n=2, soft=0.2)
    posts = [bx(px, 530)[0] for px in (228, 245, 262, 283, 312, 342, 346, 371, 394, 397, 418, 438, 461, 465, 483, 501, 520, 525, 543, 560, 573, 576, 590, 603, 615, 618, 628, 637, 645)]
    q.frame(posts, (), thick=0.22, thin=0.07, strong=[2, 6, 9, 13, 17, 21, 25])
    # the third, set back a little. An upright strip of windows, a room with palms
    C = Round(-15, 61, 12.5, tx=-0.03, ty=-0.10)
    cx = lambda px, py: C.px(px, py, ROUND)
    u0, u1, v0, v1 = cx(468, 600)[0], cx(505, 600)[0], cx(567, 600)[0], cx(637, 600)[0]
    ua, ub, va, vb = LOW, cx(486, 558)[1], cx(600, 625)[1], cx(600, 574)[1]
    wall(m, C, LOW, 3.2, H + "house", holes=[(u0, u1, ua, ub), (v0, v1, va, vb)])
    post(m, C, C.long, LOW, 3.0, 1.0)
    for px in (330, 368, 412, 440, 530, 552):
        post(m, C, cx(px, 620)[0], LOW, 2.6, 0.22)
    seam(m, C, 0, u0, -2.2, 0.2); seam(m, C, u1, v0, -2.2, 0.2)
    q = Room(m, C, u0, u1, ua, ub, r, deep=1.0, tones=("in_dim", "in_mid"), wide=(3, 4))
    levels = evenly(ua, ub, 8)
    for a, b in zip(levels, levels[1:]):                                   # a stair: every floor has its own light
        for s, e in ((u0, 0.5 * (u0 + u1)), (0.5 * (u0 + u1), u1)):
            pane(m, C, s, e, a + r.uniform(0.0, 0.5), b - r.uniform(0.05, 0.45), H + r.choice(("in", "in_mid", "in", "in_dim")), -0.8)
        pane(m, C, u0 + 0.1, u0 + r.uniform(0.6, 1.7), b - 0.3, b - 0.2, H + "hot", -0.5); pane(m, C, u0, u1, b - 0.09, b + 0.05, H + "in_shape", -0.3)
    q.light(ua, ub, H + "warm_air", n=1); q.frame([u0, u0 + 0.36 * (u1 - u0), u0 + 0.54 * (u1 - u0), u0 + 0.60 * (u1 - u0), u1], levels, thick=0.2, thin=0.06, strong=(0, 2, 4))
    q = Room(m, C, v0, v1, va, vb, r, deep=1.8, tones=("in", "in_mid", "in", "in_hot"), shine="hot")
    q.lamps(5); q.light(va + 0.5, vb - 0.6, H + "warm_air", n=2, soft=0.15)
    for px, h, t in ((596, 2.5, 0.1), (574, 2.0, 0.5), (606, 1.6, -0.4)):
        q.palm(cx(px, 600)[0], h, 0.5, t, foot=va - 0.25)
    q.frame([v0, cx(585, 600)[0], cx(607, 600)[0], cx(624, 600)[0], cx(630, 600)[0], v1], (vb - 1.0,), thick=0.16, thin=0.07, strong=(0, 2, 5))
    pane(m, Flat((-40, 44.4), (own(565, 0, 44.4, ROUND)[0], 44.4)), 0, own(565, 0, 44.4, ROUND)[0] + 40, LOW, -6.4, H + "house", 0.0)
    # what stands on the roofs: a cabin behind the parapet, a stair with a lamp
    x0, x1, z = own(231, 0, 60, ROUND)[0] - 2, own(282, 0, 60, ROUND)[0], own(0, 245, 60, ROUND)[1]
    m.box(x0, x1, 60, 65, 13, z, H + "house", side=H + "house_b")
    f = Flat((x0, 60), (x1, 60))
    a, b = f.px(276, 0, ROUND)[0], f.px(281, 0, ROUND)[0]
    pane(m, f, a, b, 14.5, z - 0.35, H + "in_dim", 0.05); pane(m, f, f.px(249, 0, ROUND)[0], f.px(257, 0, ROUND)[0], z - 2.2, z - 1.6, H + "in_mid", 0.05)
    m.done()


def glass_hall():
    """The low building in front of the round house: a hall of glass by the water, and the plain part beside it with its chimney."""
    r = random.Random(8)
    m = Mist(S, "glass hall", 1.0, -8.0, 0.08, 0.44, steps=16, lamps=0.25)
    y = 48.0
    X = lambda px, d=y: own(px, 0, d, ROUND)[0]
    Z = lambda py, d=y: own(0, py, d, ROUND)[1]
    x0, x1, x2, x3 = X(565), X(757), X(800), X(828)
    top, step, low = Z(632), Z(655), LOW
    f = Flat((x0, y), (x3, y))
    at = lambda px: X(px) - x0
    z0, z1 = LOW, Z(664)
    wall(m, f, low, top, H + "house_c", 0, at(800), holes=[(0.0, at(757), z0, z1)]); wall(m, f, low, step, H + "house_c", at(800), f.long)
    m.poly([(x3, y, low), (x3, 60, low), (x3, 60, step), (x3, y, step)], H + "house_d"); m.poly([(x2, y, step), (x2, 60, step), (x2, 60, top), (x2, y, top)], H + "house_d")
    m.poly([(x0, y, top), (x2, y, top), (x2, 60, top), (x0, 60, top)], H + "house_c"); m.poly([(x2, y, step), (x3, y, step), (x3, 60, step), (x2, 60, step)], H + "house_c")
    m.poly([(x0, y, low), (x0, y, top), (x0, 60, top), (x0, 60, low)], H + "house_c")
    m.ink([(x0, y, top), (x2, y, top), (x2, y, step), (x3, y, step), (x3, y, low)], 0.9); m.ink([(x3, 60, step), (x3, 60, low)], 0.6)
    seam(m, f, 0, f.long, step - 0.0, 0.35); post(m, f, at(780), low, step, 0.4); post(m, f, at(815), low, step, 0.35)
    for a, b in ((721, 727), (729, 735), (738, 744), (747, 753)):
        pane(m, f, at(a), at(b), Z(640), Z(635.5), H + "in_hot", 0.05)
    q = Room(m, f, 0.0, at(757), z0, z1, r, over=0.0, deep=3.6, tones=("in", "in_mid", "in", "in_dim"), wide=(1.0, 2.4), shine="hot")
    pane(m, f, 0.0, 0.16, z0, z1, H + "house_c", 0.0)
    q.lamps(12, high=0.10, long=(1.0, 2.6), below=0.10, spread=0.3)
    q.light(z0 + 1.0, z0 + 3.6, H + "warm_air", out=-1.6, n=2, soft=0.3); q.glass(z1 - 1.5, z1, H + "glass"); q.glass(z1 - 0.7, z1, H + "glass")
    for px, w, a, b, t in ((676, 13, 664, 682, "in_hot"), (568, 20, 722, 773, "in_dim"), (600, 26, 700, 773, "in"), (664, 30, 690, 716, "in_mid"), (700, 20, 742, 773, "in_dark"), (590, 14, 752, 773, "in_dark"), (728, 26, 746, 773, "in_mid"), (645, 40, 716, 721, "in_hot"), (690, 60, 688, 691, "in_hot")):
        q.shelf(at(px), at(px + w) - at(px), max(z0, Z(b)), Z(a), H + t, back=2.4)
    q.things(6, tall=(0.10, 0.2), wide=(0.6, 1.2))
    q.palm(at(664), 2.7, 1.2, 0.2, mat=H + "in_dark"); q.palm(at(645), 1.7, 1.2, -0.3, mat=H + "in_dark"); q.palm(at(684), 1.6, 1.0, 0.5, mat=H + "in_dark")
    big = [at(px) for px in (565, 607, 631, 703, 740, 757)]
    posts = sorted(big + [at(px) for px in (584, 612, 636, 672)])
    q.frame(posts, (Z(690), Z(721), Z(746)), thick=0.2, thin=0.06, strong=[posts.index(b) for b in big])
    m.box(X(754, 51), X(777, 51), 51, 53.5, top, own(0, 598, 51, ROUND)[1], H + "house_c", side=H + "house_d"); m.box(X(806, 50), X(809, 50), 50, 50.3, step, Z(645, 50), H + "house_c", w=0.5); m.box(X(819, 50), X(821, 50), 50, 50.3, step, Z(643, 50), H + "house_c", w=0.5)
    m.done()


# ================================================================== the tower with the cream sign, and the high bridge that comes out of it
def sign_tower():
    r = random.Random(3)
    m = Mist(S, "sign tower", 12.0, -8.0, 0.0, 0.36, steps=24, lamps=0.3)
    P = lambda px, py, y: own(px, py, y, SIGN)
    L, B, C = (P(616, 0, 60)[0], 60), (P(725, 0, 57)[0], 57), (P(740, 0, 60)[0], 60)
    zl, zb, zc, top = P(0, 424, 60)[1], P(0, 457, 57)[1], P(0, 448, 60)[1], 40.0
    m.poly([(*L, zl), (*B, zb), (*B, top), (*L, top)], H + "house"); m.poly([(*B, zb), (*C, zc), (*C, top), (*B, top)], H + "house_b")
    m.poly([(*L, zl), (*C, zc), (*B, zb)], H + "house_low")
    m.ink([(*L, top), (*L, zl), (*B, zb), (*C, zc), (*C, top)], 1.0); m.ink([(*B, zb), (*B, top)], 0.9)
    f, g = Flat(L, B), Flat(B, C)
    fx, gx = (lambda px, py=200: f.px(px, py, SIGN)), (lambda px, py=50: g.px(px, py, SIGN))
    # the column of windows at its left edge, with a few of them dark
    s0, s1 = fx(617)[0], fx(627)[0]
    for py, h, t in ((-190, 26, "in"), (-150, 22, "in_mid"), (-112, 28, "in"), (-60, 24, "in_mid"), (-2, 28, "in_mid"), (72, 16, "wall_c"), (98, 18, "in_dim"), (119, 19, "in_mid"), (140, 18, "in"), (161, 18, "in_mid"), (182, 21, "in_dim"), (208, 18, "in"), (229, 18, "in"), (250, 18, "in_mid"), (274, 17, "in_dim"), (293, 21, "in"), (318, 20, "wall_c"), (345, 18, "in_mid"), (372, 16, "in"), (395, 18, "in_dim")):
        pane(m, f, s0, s1, fx(622, py + h)[1], fx(622, py)[1], H + t, 0.06)
    post(m, f, fx(642)[0], zl - 0.4, top, 0.45); post(m, f, fx(632)[0], zl, top, 0.3)
    # warm slats on the side that turns away
    for py in (-120, -92, -64, 12, 34, 56):
        for a, b in ((711, 717), (718.5, 728)):
            q = [gx(a + 15.5, 0)[0], gx(b + 11, 0)[0]]
            u0, u1 = max(0.12, min(q)), min(g.long - 0.1, max(q))
            z = lambda u, d: g.px(726, py + d, SIGN)[1] - 1.05 * u
            m.poly([g.at(u0, z(u0, 11), 0.06), g.at(u1, z(u1, 11), 0.06), g.at(u1, z(u1, 0), 0.06), g.at(u0, z(u0, 0), 0.06)], H + "in_mid")
    # below the block that stands out, the shaft goes down behind the houses
    a, b = P(622, 0, 61)[0], P(740, 0, 61)[0]
    h = m.box(a, b, 61, 66, LOW, 10.5, H + "house", side=H + "house_b", ends="r")
    for px in (672, 690, 722):
        post(m, h, h.px(px, 0, SIGN)[0], -8, 9, 0.35)
    for py in (452, 474, 494):
        pane(m, h, h.px(646, 0, SIGN)[0], h.px(652, 0, SIGN)[0], h.px(0, py + 16, SIGN)[1], h.px(0, py, SIGN)[1], H + "in_dim", 0.05)
    m.done()
    with S.part("light in the cream sign", line=0, sun=0, cast=0, reads=1) as p:
        at = lambda px, py: spot(px, py, 56.12, SIGN)
        slope = lambda px: (px - 655) * 22 / 50
        for px0, px1, py0, py1, mat in ((651, 709, 86, 382, "sign_lit"), (662, 703, 76, 93, "sign_lit"), (658, 705, 375, 389, "sign_lit"), (641, 718, 52, 412, "sign_glow"), (635, 722, 46, 418, "sign_glow")):
            p.poly([at(px0, py1 + slope(px0)), at(px1, py1 + slope(px1)), at(px1, py0 + slope(px1)), at(px0, py0 + slope(px0))], H + mat)
    S.figure("rain moon", "rain_moon", 1.83, 56, 10.1, 18.6, {"deep": H + "sign_edge", "mid": H + "sign_frame", "light": H + "sign", "line": H + "sign_ink"}, reads=1)


def skybridge():
    r = random.Random(21)
    m = Mist(S, "high bridge", 7.0, -2.0, 0.10, 0.36, steps=8, lamps=0.25)
    y = 56.0
    P = lambda px, py: own(px, py, y, SIGN)
    (x0, zt0), (x1, zt1) = P(697, 482), P(968, 500)
    slope = (zt1 - zt0) / (x1 - x0)
    f = Flat((x0, y), (x1, y), slope)
    z = lambda py: P(697, py)[1]
    b = Flat((x0, y + 2.6), (x1, y + 2.6), slope)
    # roof, floor
    for a, c, mat, out in ((z(491), z(482), H + "house", 0.15), (z(541), z(522), H + "house", 0.15)):
        wall(m, f, a, c, mat, out=out)
        m.poly([f.at(0, c, out), f.at(f.long, c, out), b.at(b.long, c), b.at(0, c)], H + "house_top"); m.poly([b.at(0, a), b.at(b.long, a), f.at(f.long, a, out), f.at(0, a, out)], H + "house_low")
        e = Flat((x1, y - out), (x1, y + 2.6))
        m.poly([(x1, y - out, a + slope * f.long), (x1, y + 2.6, a + slope * f.long), (x1, y + 2.6, c + slope * f.long), (x1, y - out, c + slope * f.long)], H + "house_b")
        seam(m, f, 0, f.long, c, 0.9, out); seam(m, f, 0, f.long, a, 0.8, out); post(m, f, f.long, a, c, 0.8, out)
    seam(m, f, 0, f.long, z(526), 0.35, 0.17)
    # behind the glass: a lit wall as high as the breast, over it one looks right through; people, bars
    lo, hi, mid = z(522), z(491), z(503.5)
    s = 0.0
    while s < f.long:
        e = min(f.long, s + r.uniform(0.8, 1.7))
        pane(m, b, s, e, lo, mid + r.choice((0, 0, 0.12, -0.16)), H + r.choice(("in_hot", "in", "in", "in_mid")), 0.0)
        s = e
    pane(m, b, 0, b.long, lo, mid + 0.1, H + "warm_air", 0.1); pane(m, b, 0, b.long, lo + 0.25, mid - 0.25, H + "warm_air", 0.2)
    pane(m, f, 0, f.long, mid - 0.2, hi, H + "glass", -0.4)
    for u, h, w in ((0.115, 1.25, 1), (0.165, 1.05, 1), (0.215, 1.45, -1), (0.262, 1.15, 1), (0.372, 1.0, 1), (0.392, 1.05, -1), (0.515, 1.25, 1), (0.60, 1.0, 1), (0.705, 1.4, 1), (0.86, 1.1, -1)):
        person(m, f, u * f.long, lo, h, H + "folk", out=-0.9, way=w)
    n = 14
    for i in range(n + 1):
        bar(m, f, f.long * i / n, lo, hi, 0.13, H + "house", 0.05)
        if i < n:
            bar(m, f, f.long * (i + 0.5) / n, lo, hi, 0.05, H + "mull", 0.04); bar(m, b, f.long * (i + 0.3) / n, mid, hi, 0.07, H + "house", 0.0)
    pane(m, f, 0, f.long, z(508), z(507.3), H + "mull", 0.045)
    # the strut that holds it, from the tower
    (ax, az), (bx, bz), (cx, cz), (dx, dz) = P(738, 566), P(772, 543), P(790, 543), P(738, 580)
    m.poly([(ax, y, dz), (cx, y, cz), (bx, y, bz), (ax, y, az)], H + "house"); m.ink([(ax, y, az), (bx, y, bz)], 0.8); m.ink([(dx, y, dz), (cx, y, cz)], 0.8)
    m.done()


# ================================================================== right: the round pavilion with its wide leaning roof
def pavilion():
    r = random.Random(13)
    m = Mist(S, "pavilion", 7.0, -8.0, 0.02, 0.36, steps=24, lamps=0.2)
    cx, cy, rx, ry, zc, lean, rim = 52.0, 49.0, 20.9, 6.6, 0.0, -0.47, 2.15      # the roof: a disc that leans, its near edge the highest
    X = lambda px, y: own(px, 0, y, PAV)[0]
    D = lambda a, k=1.0, dz=0.0: (cx + rx * k * math.cos(math.radians(a)), cy + ry * k * math.sin(math.radians(a)), zc + lean * ry * k * math.sin(math.radians(a)) + dz)

    def under(px, py):
        """A point of the picture on the underside of the roof."""
        (x0, z0), (x1, z1) = own(px, py, 40, PAV), own(px, py, 60, PAV)
        t = (zc + lean * (40 - cy) - z0) / (z1 - z0 - lean * 20)
        return (x0 + (x1 - x0) * t, 40 + 20 * t, z0 + (z1 - z0) * t)
    ring = [4 * i for i in range(90)]
    cut = [under(*p) for p in ((1337, 630), (1339, 624), (1346, 618), (1357, 612.5), (1372, 607.5), (1390, 604), (1412, 601.5), (1421, 601.5), (1436, 608), (1451, 616.5), (1470, 628), (1480, 645), (1462, 653), (1440, 653), (1415, 650.5), (1392, 647), (1370, 642.5), (1350, 637))]
    bx, by, br = 53.4, 55.2, 9.8                                           # the round body under it: there the underside is cut out
    C = Round(bx, by, br)
    a0 = 180 + math.degrees(C.px(1490, 700, PAV)[0] / C.r)                 # it begins behind the thick pillar
    body = [(bx + br * math.cos(math.radians(a)), by + br * math.sin(math.radians(a))) for a in [a0 + (338 - a0) * i / 16 for i in range(17)]]
    body = [(body[0][0] + 0.6 * (54.3 - body[0][1]), 54.3)] + body + [(body[-1][0] - 0.3, 54.3)]
    body = [(x, y, zc + lean * (y - cy)) for x, y in body]
    m.plate([[D(a) for a in ring][::-1], cut, body], H + "soffit")
    # right of the thick pillar the underside lies in shadow
    edge = lambda y: 11.55 + 0.546 * (16 + y)                              # a line of sight of the first view, hidden by the pillar
    dark = [D(a, 0.985, -0.03) for a in range(230, 360, 4)]
    dark = [q_ for q_ in dark if q_[0] > edge(q_[1]) and q_[1] < 54.45]
    ya = dark[0][1] + 0.2
    dark = [(edge(ya), ya, zc + lean * (ya - cy) - 0.03)] + dark + [(dark[-1][0], 54.45, zc + lean * (54.45 - cy) - 0.03), (edge(54.45), 54.45, zc + lean * (54.45 - cy) - 0.03)]
    m.plate([dark[::-1], [(x, y, z - 0.03) for x, y, z in body]], H + "soffit_b")
    for px0, px1, py0, py1 in ((1482, 1504, 552.5, 550), (1507, 1533, 549.5, 546.5), (1537, 1573, 546, 542), (1584, 1609, 541, 538), (1642, 1690, 535, 531), (1700, 1735, 530, 528)):
        q_ = [under(px0, py0), under(px1, py1), under(px1, py1 - 4), under(px0, py0 - 4)]
        m.poly([(x, y, z - 0.07) for x, y, z in q_], H + "hot")
    for a in ring:
        b = a + 4
        if a >= 172:
            m.poly([D(a), D(b), D(b, dz=rim), D(a, dz=rim)], H + "house")
            m.poly([D(a, 0.965, rim), D(b, 0.965, rim), D(b, 0.965, rim + 0.22), D(a, 0.965, rim + 0.22)], H + "house")
        m.poly([D(a, dz=rim), D(b, dz=rim), (cx, cy, zc + rim)], H + "house_top")
    front = [a for a in range(172, 361, 4)]
    m.ink([D(a, dz=rim) for a in front], 1.0); m.ink([D(a) for a in front], 0.9); m.ink([D(a) for a in range(120, 173, 4)], 0.7); m.ink([D(a, 0.965, rim + 0.22) for a in front], 0.5)
    m.ink(cut + cut[:1], 0.8)
    # the light in the cut: the walls of the floor above, its bright ceiling
    up = lambda p, z: (p[0], p[1], p[2] + z)
    tones = ("in", "in_hot", "in", "in_mid", "in", "in_hot")
    for i, (p, q) in enumerate(zip(cut, cut[1:] + cut[:1])):
        c = [up(p, 0), up(q, 0), up(q, 1.5), up(p, 1.5)]
        m.poly(c, H + tones[i % 6]); m.poly(c[::-1], H + tones[i % 6])
    for l in (cut, cut[::-1]):
        m.plate([[up(p, 1.5) for p in l]], H + "in"); m.plate([[up(p, 1.42) for p in l]], H + "warm_air"); m.plate([[up(p, 1.36) for p in l]], H + "warm_air")
    for px in (1364, 1386, 1415, 1438):                                   # the bars of its glass
        (xa, ya, za), t = under(px, 645 if px > 1370 else 638), 0.06 if px != 1415 else 0.2
        m.poly([(xa - t, ya, za), (xa + t, ya, za), (xa + t, ya, za + 2.4), (xa - t, ya, za + 2.4)], H + "mull")
    for px, py in ((1353, 584), (1437, 562), (1290, 628), (1262, 604)):     # small lamps in the underside
        (xa, ya, za), (xb, yb, zb) = under(px - 3, py), under(px + 3, py)
        m.poly([(xa, ya, za - 0.03), (xb, yb, zb - 0.03), (xb, yb - 0.25, zb + 0.09), (xa, ya - 0.25, za + 0.09)][::-1], H + "hot")
    # pillars, the glass between the roof and the ground
    T = lambda y: zc + lean * (y - cy)
    for px0, px1, py in ((1342, 1370, 647), (1448, 1512, 553)):
        y = under(0.5 * (px0 + px1), py)[1]
        x0, x1 = X(px0, y), X(px1, y)
        m.poly([(x0, y, LOW), (x1, y, LOW), (x1, y, T(y)), (x0, y, T(y))], H + "house"); m.poly([(x0, y + 0.7, LOW), (x0, y, LOW), (x0, y, T(y)), (x0, y + 0.7, T(y + 0.7))], H + "house_b"); m.poly([(x1, y, LOW), (x1, y + 0.7, LOW), (x1, y + 0.7, T(y + 0.7)), (x1, y, T(y))], H + "house_b")
        for u in (0.0, 0.3, 0.72, 1.0):
            m.ink([(x0 + (x1 - x0) * u, y - 0.02, -8), (x0 + (x1 - x0) * u, y - 0.02, T(y))], 0.9 if u in (0.0, 1.0) else 0.35)
        m.ink([(x0, y - 0.02, T(y)), (x1, y - 0.02, T(y))], 0.6)
        if y > 45:                                                         # its shade on the wet ground in front of it
            n_ = 43.02; g0, g1 = [11.55 + (x - 11.55) * (16 + n_) / (16 + y) for x in (x0, x1)]
            m.poly([(g0, n_, LOW + 0.01), (g1, n_, LOW + 0.01), (x1, y, LOW + 0.01), (x0, y, LOW + 0.01)], H + "house")
    y = under(1430, 651)[1]
    x0, x1 = X(1409, y), X(1452, y)
    g = Flat((x0, y), (x1 + 1.0, y))
    q = Room(m, g, 0.0, g.long, LOW, T(y), r, over=0.0, deep=2.0, tones=("in", "in_mid", "in"), wide=(0.8, 1.4), shine="hot")
    q.lamps(3); q.things(3); q.shelf(1.1, 1.3, -1.6, -1.3, H + "hot"); q.shelf(0.3, 1.0, -4.6, -4.3, H + "in_hot"); q.light(-7.7, -2.0, H + "warm_air", n=2, soft=0.1)
    q.frame([0.0, 0.36 * g.long, 0.72 * g.long, g.long], (-3.4, -5.6), thick=0.24, thin=0.07, strong=(0,))
    for i in range(9):                                                     # and its light on the wet street
        a, b = r.choice((0.0, 0.1, 0.2, -0.1)), r.choice((0.0, 0.1, -0.15))
        ya, yb = 43.05 + (y - 43.05) * i / 9, 43.05 + (y - 43.05) * (i + 0.8) / 9
        q0, q1 = (lambda x, d: 11.55 + (x - 11.55) * (16 + d) / (16 + y)), LOW + 0.02
        m.poly([(q0(x0 + a, ya), ya, q1), (q0(x1 + b, ya), ya, q1), (q0(x1 + b, yb), yb, q1), (q0(x0 + a, yb), yb, q1)], H + ("in_dim" if i % 3 else "in_mid"))
    # the round body with two floors of windows
    C = Round(bx, by, br, a0=a0, a1=354)
    c = lambda px, py: C.px(px, py, PAV)
    s0 = c(1512, 700)[0]
    za, zb, zd, ze = LOW, c(1580, 656)[1], c(1580, 623)[1], c(1580, 575)[1]
    wall(m, C, LOW, T(46) - 0.2, H + "house", holes=[(s0, C.long, za, zb), (s0, C.long, zd, ze)])
    big = [c(px, 700)[0] for px in (1512, 1574, 1643)]
    big += [big[-1] + 3.0 * i for i in range(1, 9) if big[-1] + 3.0 * i < C.long]
    posts = sorted(big + [a + k * (b - a) for a, b in zip(big, big[1:]) for k in (0.27, 0.62)])
    for lo, hi, n in ((za, zb, 1), (zd, ze, 2)):
        q = Room(m, C, s0, C.long, lo, hi, r, deep=3.0, tones=("in", "in_hot", "in", "in_hot"), wide=(1.0, 2.6), shine="hot")
        q.lamps(16, high=0.09, long=(1.0, 3.0)); q.light(lo + 0.3 * (hi - lo), hi, H + "warm_air", n=3, soft=0.3); q.things(12 if n == 1 else 6, tall=(0.12, 0.40), mats=[H + "in_mid", H + "in_dim", H + "in"])
        q.frame(posts, (hi - 0.42,) if n == 1 else (hi - 0.35, lo + 0.62), thick=0.24, thin=0.07, strong=[posts.index(b) for b in big])
    m.done()


def right_towers():
    r = random.Random(17)
    m = Mist(S, "towers on the right", 30.0, -8.0, 0.04, 0.34, steps=22, lamps=0.3)
    X = lambda px, y: own(px, 0, y, PAV)[0]
    Z = lambda py, y: own(0, py, y, PAV)[1]
    # the one with the teal sign
    x0, x1 = X(1542, 59), X(1542, 59) + 17
    f = m.box(x0, x1, 59, 69, LOW, 42, H + "house", side=H + "house_b")
    s = lambda px: f.px(px, 0, PAV)[0]
    for py, h, t in ((-160, 24, "in"), (-124, 26, "in_mid"), (-92, 30, "in"), (-50, 24, "in"), (0, 13, "in_mid"), (28, 17, "in"), (47, 22, "in"), (72, 18, "in_mid"), (91, 10, "in"), (102, 12, "in"), (130, 14, "in"), (147, 22, "in_mid"), (170, 14, "in"), (187, 14, "in_mid"), (205, 9, "in"), (217, 13, "in"), (232, 6, "in_dark"), (240, 13, "in_mid"), (257, 20, "in"), (281, 22, "in_mid"), (352, 24, "in_dark"), (380, 28, "in_dark"), (412, 26, "in_dark")):
        pane(m, f, s(1642), s(1655), Z(py + h, 59), Z(py, 59), H + t, 0.06)
    for u in (0.6, 6.4, 9.3, 13.0):
        post(m, f, s(1642) + u, -4, 42, 0.35)
    # beside it, stepping down to the water
    m.box(X(1500, 64), x0 + 1, 64, 66.6, LOW, 42, H + "house", side=H + "house_b")
    m.box(X(1488, 64), X(1500, 64), 64.6, 66.6, LOW, Z(58, 64), H + "house", side=H + "house_b", w=0.7)
    f = m.box(X(1512, 62), x0 + 1, 62, 64, LOW, Z(196, 62), H + "tower", side=H + "house_b", w=0.7)
    for i, (py, n) in enumerate(((2, 3), (18, 3), (28, 3))):
        g = Flat((X(1539, 58.9), 58.9), (X(1580, 58.9), 58.9), 0.24)
        for j in range(n):
            pane(m, g, j * 1.55, j * 1.55 + 1.4, Z(py + 12, 58.9), Z(py + 4, 58.9), H + "cold_b", 0.0)
    f = m.box(X(1466, 60), X(1545, 60), 60.5, 63, LOW, Z(402, 60.5), H + "house", side=H + "house_b", w=0.8)
    f = m.box(X(1440, 60), X(1545, 60), 60, 62, LOW, Z(460, 60), H + "house", side=H + "house_b", w=0.8)
    g = Flat((X(1466, 59.9), 59.9), (X(1500, 59.9), 59.9), 0.2)
    for a, b in ((0.0, 0.62), (0.74, 1.0), (1.12, 1.7)):
        pane(m, g, a, b, Z(505, 59.9), Z(496, 59.9), H + "in_hot", 0.0)
    pane(m, f, f.px(1492, 0, PAV)[0], f.px(1501, 0, PAV)[0], Z(488, 60), Z(444, 60), H + "in_dim", 0.05)
    pane(m, Flat((X(1470, 63.9), 63.9), (X(1480, 63.9), 63.9)), 0.0, 0.1, Z(362, 63.9), Z(330, 63.9), H + "in_hot", 0.0)
    m.done()
    S.figure("sea city", "sea_city", 58.8, 57, 5.9, 21.7, {"deep": H + "teal_edge", "mid": H + "teal_frame", "light": H + "teal_light", "line": H + "teal"}, reads=1)


# ================================================================== the towers behind it all
def towers():
    X = lambda px, y, an=WOMAN: own(px, 0, y, an)[0]
    Z = lambda py, y, an=WOMAN: own(0, py, y, an)[1]
    warm = (H + "in_mid", H + "in", H + "in_mid")
    # the wide one behind her: only ribs, and a few windows
    r = random.Random(31)
    m = Mist(S, "wall behind her", 38.0, -4.0, 0.22, 0.44, steps=26, line=0.7, ink=H + "dusk")
    y, x0, x1 = 72.0, X(911, 72), X(1399, 72, PAV)
    m.box(x0, x1, y, 80, LOW, 46, H + "dusk", side=H + "house_b")
    f = Flat((x0, y), (x1, y))
    for px0, px1 in ((930, 934), (1000, 1002), (1106, 1110), (1290, 1296), (1352, 1360)):
        pane(m, f, X(px0, y) - x0, X(px1, y) - x0, -8, 46, H + "dusk_rib", 0.05)
    for px in (921, 960, 1040, 1180, 1240, 1326, 1372):
        post(m, f, X(px, y) - x0, -8, 46, 0.35)
    for i in range(4):
        a = X(927, y) - x0 + i * 0.62
        m.poly([f.at(a, 32.6 + i * 0.32, 0.1), f.at(a + 0.42, 32.8 + i * 0.32, 0.1), f.at(a + 0.42, 33.4 + i * 0.32, 0.1), f.at(a, 33.2 + i * 0.32, 0.1)], H + "cold")
    ladder(m, f, r, X(1375, y) - x0, X(1382, y) - x0, 45, 31.5, 1.15, 0.95, warm, 1, 0.12)
    for a, b in ((133, 150), (155, 166), (168, 180)):
        pane(m, f, X(1351, y) - x0, X(1354, y) - x0, Z(b, y), Z(a, y), H + "coral_far", 0.1)
    for px, py, w, h in ((1100, 40, 2, 16), (1212, -20, 3, 30), (1020, 330, 2, 14), (1310, 420, 2, 22), (1262, 470, 2, 12)):
        pane(m, f, X(px, y) - x0, X(px + w, y) - x0, Z(py + h, y), Z(py, y), H + "cold_b", 0.1)
    m.done()
    # the one behind the crane rises out of the round house; the light of the crane lies on it
    m = Mist(S, "wall behind the crane", 32.0, 8.0, 0.0, 0.16, steps=16, line=0.7, ink=H + "tower")
    y = 58.0
    x0, x1 = X(231, y, ROUND) - 14, X(616, y, ROUND)
    m.box(x0, x1, y, 65, 14.2, 46, H + "tower", side=H + "house_b"); m.box(x0, X(640, 66, ROUND), 66, 70, LOW, 30, H + "tower", w=0)
    f = Flat((x0, y), (x1, y))
    at = lambda px: X(px, y, ROUND) - x0
    for a, b in ((262, 268), (296, 299), (360, 363), (430, 440), (490, 493), (590, 596)):
        pane(m, f, at(a), at(b), 14.2, 46, H + "rib", 0.05)
    for py, n in ((-60, 3), (-28, 3), (-6, 3), (8, 3), (33, 3)):
        for i in range(n):
            a = at(519) + i * 1.24
            m.poly([f.at(a + s * 1.09, Z(py + dy, y, ROUND) + 0.16 * (a + s * 1.09 - at(519)), 0.1) for s, dy in ((0, 7), (1, 7), (1, 0), (0, 0))], H + "in_mid")
    for px, py, w, h in ((262, 15, 5, 10), (254, 232, 3, 5), (330, -40, 3, 22), (404, 60, 2, 20)):
        pane(m, f, at(px), at(px + w), Z(py + h, y, ROUND), Z(py, y, ROUND), H + "cold_b", 0.1)
    xa, xb, xc, zt, zu = X(231, 57.5, ROUND) - 3, X(274, 57.5, ROUND), X(284, 57.5, ROUND), Z(243, 57.5, ROUND), Z(262, 57.5, ROUND)
    m.done()
    m = Mist(S, "cabin on the round house", 20.0, 12.0, 0.0, 0.06, steps=2)
    m.box(xa, xb, 56.6, 57.6, 13, zt, H + "house", side=H + "house_b", w=0.9); g = Flat((xa, 56.6), (xb, 56.6)); at = lambda px: X(px, 56.6, ROUND) - xa
    m.box(xb, xc + 6.5, 56.9, 57.6, 13, Z(284, 57, ROUND), H + "house", side=H + "house_b", w=0.7)
    pane(m, g, at(266), at(272), Z(284, 56.6, ROUND), Z(247, 56.6, ROUND), H + "in_dim", 0.05)
    for px in (248, 253):
        pane(m, g, at(px), at(px + 3.6), Z(277, 56.6, ROUND), Z(271, 56.6, ROUND), H + "in_hot", 0.05)
    m.done()
    with S.part("light of the crane", line=0, sun=0, cast=0) as p:
        xa, xb, z0 = X(238, 57.7, ROUND), X(549, 57.7, ROUND), 14.0
        for i in range(18):                                                # what it throws on the wall: soft, without an edge
            k = 1.0 - i / 18.5
            c_, zc_ = 0.5 * (xa + xb), z0 + 3.5
            p.mark([(c_ + 13.0 * k * math.cos(a), zc_ + 14.0 * k * math.sin(a)) for a in [j * math.pi / 30 for j in range(60)]], 57.9 - 0.008 * i, H + "cyan_air")
        for i in range(16):                                                # the column it stands in, thinner towards its top
            p.mark([(xa, z0), (xb, z0), (xb, z0 + 0.8 * (i + 1)), (xa, z0 + 0.8 * (i + 1))], 57.7 - 0.008 * i, H + "cyan_column")
        q = random.Random(4)
        for i in range(34):
            x, w, h = xa + (xb - xa) * (i + q.uniform(0.1, 0.9)) / 34, q.choice((0.03, 0.05, 0.09)), q.uniform(5, 17)
            for j in range(3):
                p.mark([(x - w, z0), (x + w, z0), (x + w, z0 + h * (1 - 0.28 * j)), (x - w, z0 + h * (1 - 0.28 * j))], 57.55 - 0.01 * j, H + "cyan_streak")
        for x in (xa, xb):
            p.mark([(x - 0.05, z0), (x + 0.05, z0), (x + 0.05, z0 + 9), (x - 0.05, z0 + 9)], 57.5, H + "cyan_streak"); p.mark([(x - 0.05, z0), (x + 0.05, z0), (x + 0.05, z0 + 5), (x - 0.05, z0 + 5)], 57.49, H + "cyan_streak")
    # between the two of them: towers in the haze, one behind the other
    m = Mist(S, "towers in the haze", 34.0, 0.0, 0.42, 0.84, steps=20, line=0.55, ink=H + "tower")
    x0, xm, x1 = X(795, 77), X(812, 77), X(912, 77)
    f = m.box(xm, x1 + 3, 77, 81, LOW, Z(118, 77), H + "tower", w=0.8); m.box(x0, xm, 77.6, 81, LOW, Z(152, 77.6), H + "tower", w=0.7)
    m.box(X(834, 77), X(886, 77), 78, 80, 30, Z(97, 78), H + "tower", w=0.6); m.box(X(842, 77), X(858, 77), 78.4, 79.6, 30, Z(80, 78), H + "tower", w=0.6)
    m.box(X(847.4, 77), X(850.6, 77), 79, 79.3, 34, Z(58, 78), H + "cold_t", w=0); m.box(X(848.5, 77), X(849.5, 77), 79, 79.2, 34, Z(18, 78), H + "cold_t", w=0)
    m.box(X(875.5, 77), X(877, 77), 79, 79.2, 30, Z(38, 78), H + "tower", w=0); m.box(X(896.5, 77), X(898.5, 77), 79, 79.2, 30, Z(35, 78), H + "tower", w=0); m.box(X(895, 77), X(900, 77), 79, 79.2, 30, Z(86, 78), H + "tower", w=0.5)
    s = lambda px: X(px, 77) - xm
    ladder(m, f, r, s(862), s(895), Z(120, 77), Z(235, 77), 0.72, 0.42, COLD, 5, 0.12, 0.10)
    ladder(m, f, r, s(824), s(834), Z(129, 77), Z(134, 77), 0.7, 0.5, COLD, 2, 0)
    ladder(m, f, r, s(822), s(825.5), Z(186, 77), Z(312, 77), 1.3, 1.05, COLD, 1, 0.1); ladder(m, f, r, s(838), s(841.5), Z(276, 77), Z(306, 77), 1.2, 1.1, COLD, 1, 0)
    m.done()
    m = Mist(S, "slim towers", 29.0, -2.0, 0.44, 0.82, steps=20, line=0.55, ink=H + "tower")
    f = m.box(X(738, 78), X(786, 78), 78, 81, LOW, Z(196, 78), H + "tower", w=0.8); m.box(X(756, 78), X(777, 78), 78.4, 80, 25, Z(182, 78), H + "tower", w=0.6)
    m.box(X(765, 78), X(769, 78), 79, 79.3, 26, Z(156, 78), H + "coral_t", w=0); m.box(X(766.3, 78), X(767.7, 78), 79, 79.2, 26, Z(100, 78), H + "cold_t", w=0)
    s = lambda px: X(px, 78) - X(738, 78)
    ladder(m, f, r, s(755), s(770), Z(218, 78), Z(425, 78), 0.95, 0.42, COLD, 2, 0.12, 0.08)
    m.box(X(784, 80), X(804, 80), 80, 81.5, LOW, Z(296, 80), H + "tower", w=0.6); m.box(X(738, 76), X(764, 76), 76, 77.5, LOW, Z(428, 76), H + "tower", w=0.6)
    m.done()
    m = Mist(S, "dark tower in the haze", 26.0, -2.0, 0.16, 0.70, steps=20, line=0.6, ink=H + "tower")
    a, b, c, d = X(850, 74), X(862, 74), X(880, 74), X(914, 74)
    m.poly([(a, 74, LOW), (d, 74, LOW), (d, 74, Z(197, 74)), (c, 74, Z(204, 74)), (b, 74, Z(219, 74)), (a, 74, Z(236, 74))], H + "tower"); m.ink([(a, 74, -8), (a, 74, Z(236, 74)), (b, 74, Z(219, 74)), (c, 74, Z(204, 74)), (d, 74, Z(197, 74))], 0.8); post(m, Flat((a, 74), (d, 74)), c - a, -8, Z(204, 74), 0.4)
    f = Flat((a, 74), (d, 74), 0.32)
    s = lambda px: X(px, 74) - a
    for py, q in ((252, ((866, 875), (878, 889))), (283, ((858, 872), (875, 879))), (296, ((859, 862),)), (306, ((859, 873), (876, 888)))):
        for u, v in q:
            n = 2 if v - u > 6 else 1
            for i in range(n):
                w = (s(v) - s(u) + 0.1) / n
                pane(m, f, s(u) + i * w, s(u) + (i + 1) * w - 0.1, Z(py + 5, 74) - 0.6, Z(py, 74) - 0.6, H + "cold", 0.1)
    f = Flat((a, 74), (d, 74))
    ladder(m, f, r, s(868), s(878), Z(382, 74), Z(400, 74), 0.9, 0.7, COLD, 2, 0); ladder(m, f, r, s(864), s(872), Z(440, 74), Z(612, 74), 0.95, 0.55, COLD, 2, 0.2)
    m.done()
    m = Mist(S, "small tower in the haze", 15.0, -4.0, 0.45, 0.78, steps=14, line=0.6, ink=H + "tower")
    f = m.box(X(808, 71), X(852, 71), 71, 73, LOW, Z(378, 71), H + "tower", w=0.8)
    s = lambda px: X(px, 71) - X(808, 71)
    ladder(m, f, r, s(829), s(842), Z(396, 71), Z(456, 71), 1.02, 0.5, COLD, 3, 0.1, 0.08); ladder(m, f, r, s(829), s(831.5), Z(460, 71), Z(560, 71), 1.5, 1.2, COLD, 1, 0.1)
    for px, py, w, mat in ((817, 366, 1.6, "coral_t"), (825, 362, 1, "tower"), (829, 363, 1, "tower"), (838, 346, 1, "tower")):
        m.box(X(px, 71.5), X(px + w, 71.5), 71.5, 71.7, 12, Z(py, 71.5), H + mat, w=0)
    m.box(X(792, 70), X(812, 70), 70, 72, LOW, Z(590, 70), H + "tower", w=0.5)
    m.done()
    with S.part("blue light in the streets", line=0, sun=0, cast=0) as p:
        for i in range(14):
            p.mark([(X(770, 63), -7.5), (X(1420, 63), -7.5), (X(1420, 63), -3.0 + 1.5 * i), (X(770, 63), -3.0 + 1.5 * i)], 63 - 0.01 * i, H + "blue_air")
    # right of her: the pale one with eight sides, and what steps down to the pavilion
    m = Mist(S, "towers right of her", 34.0, -2.0, 0.55, 0.80, steps=20, line=0.6, ink=H + "tower")
    a, b, c = X(1402, 76, PAV), X(1426, 74.5, PAV), X(1444, 76, PAV)
    za, zb = Z(95, 76, PAV), Z(92, 74.5, PAV)
    m.poly([(a, 76, LOW), (b, 74.5, LOW), (b, 74.5, zb), (a, 76, za)], H + "house_b"); m.poly([(b, 74.5, LOW), (c, 76, LOW), (c, 76, za - 0.4), (b, 74.5, zb)], H + "tower")
    m.ink([(a, 76, -8), (a, 76, za), (b, 74.5, zb), (c, 76, za - 0.4), (c, 76, -8)], 0.8); m.ink([(b, 74.5, zb), (b, 74.5, -8)], 0.5)
    f = Flat((a, 76), (b, 74.5))
    pane(m, f, 0.5, 1.5, za - 1.35, za - 0.95, H + "cold", 0.08); pane(m, f, 0.5, 1.5, za - 0.8, za - 0.55, H + "cold", 0.08)
    g = m.box(c - 0.3, X(1458, 77, PAV), 77, 80, LOW, Z(157, 77, PAV), H + "tower", w=0.6); m.box(X(1456, 78, PAV), X(1482, 78, PAV), 78, 80.5, LOW, Z(186, 78, PAV), H + "tower", w=0.6)
    ladder(m, g, r, 1.0, 1.25, Z(172, 77, PAV), Z(206, 77, PAV), 0.8, 0.6, (H + "in_mid",), 1, 0)
    m.box(X(1458, 72, PAV), X(1482, 72, PAV), 72, 74, LOW, Z(384, 72, PAV), H + "tower", w=0.6)
    m.done()


def low_houses():
    """The far bank: low dark houses along the promenade, all the way."""
    r = random.Random(23)
    m = Mist(S, "low houses", 1.0, -8.0, 0.30, 0.58, steps=16, line=0.6)
    X = lambda px, y: own(px, 0, y, WOMAN)[0]
    Z = lambda py, y: own(0, py, y, WOMAN)[1]

    def lamps(f, rows, much=0.6):
        for z, high, wide, u0, u1 in rows:
            u = u0
            while u < u1 - 0.3:
                w = r.choice((0.42, 0.5, 0.62)) * wide
                if r.random() < much:
                    pane(m, f, u, min(u1, u + w), z, z + high, r.choice(COLD), 0.05)
                u += w + r.choice((0.09, 0.09, 0.09, 0.4))
    f = m.box(X(690, 53), X(1092, 53), 53, 58, LOW, Z(683, 53), H + "house_c", side=H + "house_d")
    at = lambda px: X(px, 53) - X(690, 53)
    lamps(f, ((Z(701, 53), 0.2, 1.2, at(745), at(800)), (Z(716, 53), 0.28, 1.0, at(738), at(812)), (Z(738, 53), 0.32, 1.0, at(752), at(790))), 0.75)
    m.box(X(778, 53.5), X(803, 53.5), 53.5, 56, -5, Z(668, 53.5), H + "house_c", w=0.7); m.box(X(716, 53.5), X(720, 53.5), 53.5, 53.7, -5, Z(664, 53.5), H + "house_c", w=0)
    lamps(f, ((Z(699, 53), 0.2, 1.4, at(842), at(898)), (Z(712, 53), 0.30, 1.0, at(912), at(1054)), (Z(730, 53), 0.36, 1.0, at(912), at(982)), (Z(729, 53), 0.4, 1.0, at(830), at(856))), 0.8)
    post(m, f, at(910), -8, Z(706, 53), 0.4); seam(m, f, at(910), f.long, Z(706, 53), 0.35)
    m.box(X(945, 54), X(964, 54), 54, 56, -5, Z(660, 54), H + "house_c", w=0.7)
    for px in (905, 922):
        m.box(X(px, 54), X(px + 2.5, 54), 54, 54.2, -5, Z(676, 54), H + "house_c", w=0)
    f = m.box(X(1087, 51), X(1162, 51), 51, 57, LOW, Z(667, 51), H + "house_c", side=H + "house_d", top=H + "house_c"); lamps(f, ((Z(700, 51), 0.4, 0.7, 2.6, 4.2), (Z(716, 51), 0.4, 0.7, 2.4, 4.4), (Z(742, 51), 0.4, 0.5, 2.6, 3.4)), 0.9)
    y = 57.6
    f = m.box(X(1157, y), X(1400, y), y, 59.2, LOW, Z(646, y), H + "house_c"); m.box(X(1157, y), X(1190, y), y - 0.05, 59, -5, Z(638, y), H + "house_c", w=0.8)
    at = lambda px: X(px, y) - X(1157, y)
    lamps(f, ((Z(664, y), 0.26, 0.7, at(1200), at(1244)), (Z(679, y), 0.4, 0.7, at(1200), at(1246)), (Z(705, y), 0.5, 0.35, at(1220), at(1232))), 0.85)
    for a, b, c, d in ((1306, 1310, 691, 716), (1328, 1329.5, 664, 686), (1213, 1215, 700, 721), (1262, 1264, 744, 760), (1286, 1287, 640, 666)):
        pane(m, f, at(a), at(b), Z(d, y), Z(c, y), H + "cold", 0.05)
    for i, (x0, x1, top) in enumerate(((68, 78, -2.6), (78, 85, -4.0), (85, 95, -1.6), (95, 99, -3.6), (120, 131, -2.4), (131, 146, -3.6), (146, 170, -2.2), (-74, -58, -3.4), (-58, -44, -1.8), (-44, -28, -3.2))):
        f = m.box(x0, x1, 50 + i % 2, 57, LOW, top, H + "house_c", side=H + "house_d")
        lamps(f, ((top - 0.9, 0.3, 1.0, 0.8, f.long * 0.6), (top - 1.9, 0.36, 0.8, f.long * 0.3, f.long * 0.8), (top - 2.7, 0.3, 0.6, 1.0, f.long * 0.5)), 0.6)
        if i % 3 == 0:
            m.box(x0 + 2, x0 + 3.4, 52, 54, top - 1, top + 1.5, H + "house_c", w=0.7)
    pane(m, Flat((8.2, 44.4), (33.0, 44.4)), 0, 24.8, LOW, -6.35, H + "house_c", 0.0); pane(m, Flat((64, 44.4), (175, 44.4)), 0, 111, LOW, -6.35, H + "house_c", 0.0)
    # the lit tower blocks that look over them
    n = Mist(S, "lit blocks", 3.0, -5.0, 0.62, 0.82, steps=4, line=0.4)
    for px0, px1, py, w0, w1, a, b in ((886, 922, 628, 893, 917, 633, 676), (986, 1024, 626, 991, 1017, 648, 684)):
        f = n.box(X(px0, 66), X(px1, 66), 66, 68, LOW, Z(py, 66), H + "house_c", w=0.5)
        ladder(n, f, r, X(w0, 66) - X(px0, 66), X(w1, 66) - X(px0, 66), Z(a, 66), Z(b, 66), 0.62, 0.42, COLD, 3, 0)
    n.box(X(1003, 66), X(1004.4, 66), 66.5, 66.7, 0, Z(590, 66), H + "cold_t", w=0)
    n.done()
    m.done()


# ================================================================== the promenade on the other side of the basin
LAMPS = [-13, -3.1, 8.9, 17.9, 28.0, 44.3, 53, 62, 71, 80, 89, 98, 107, 116, 125]


def promenade():
    m = Mist(S, "promenade", 0.0, -8.0, 0.06, 0.16, steps=2, line=0.8)
    x0, x1 = -70.0, 180.0
    m.poly([(x0, 42, LOW), (x1, 42, LOW), (x1, 42, PROM), (x0, 42, PROM)], H + "prom"); m.poly([(x0, 42, PROM), (x1, 42, PROM), (x1, 43.0, PROM), (x0, 43.0, PROM)], H + "prom_top")
    for i, (a, b) in enumerate(((43.0, 47), (47, 51), (51, 56), (56, 62), (62, 72))):
        with S.part(f"street behind the promenade {i}", fog=0.42 + 0.06 * i, line=0, cast=0) as p:
            p.poly([(x0, a, LOW), (x1, a, LOW), (x1, b, LOW), (x0, b, LOW)], H + "house_c")
    m.ink([(x0, 42, PROM), (x1, 42, PROM)], 0.8); m.ink([(x0, 41.98, PROM - 0.22), (x1, 41.98, PROM - 0.22)], 0.3)
    f = Flat((x0, 42.6), (x1, 42.6))
    for z, t in ((-6.34, 0.085), (-6.66, 0.045)):
        m.poly([f.at(0, z, 0), f.at(f.long, z, 0), f.at(f.long, z + t, 0), f.at(0, z + t, 0)], H + "far_rail")
    s = 0.7
    while s < f.long:
        bar(m, f, s, PROM, -6.3, 0.07, H + "far_rail", 0.0); s += 1.42
    for x in LAMPS:
        m.poly([(x - 0.31, 41.95, PROM), (x + 0.31, 41.95, PROM), (x + 0.31, 41.95, -5.22), (x - 0.31, 41.95, -5.22)], H + "lamp_case")
        m.poly([(x - 0.17, 41.93, PROM + 0.14), (x + 0.17, 41.93, PROM + 0.14), (x + 0.17, 41.93, -5.42), (x - 0.17, 41.93, -5.42)], H + "lamp")
        m.ink([(x - 0.31, 41.95, PROM), (x - 0.31, 41.95, -5.22), (x + 0.31, 41.95, -5.22), (x + 0.31, 41.95, PROM)], 0.6)
        m.poly([(x - 0.17, 41.90, -6.5), (x + 0.17, 41.90, -6.5), (x + 0.17, 41.90, -5.5), (x - 0.17, 41.90, -5.5)], H + "hot"); m.poly([(x - 0.24, 41.95, -5.30), (x + 0.24, 41.95, -5.30), (x + 0.24, 41.95, -5.24), (x - 0.24, 41.95, -5.24)], H + "in")
    m.done()
    with S.part("light on the basin", line=0, sun=0, cast=0) as p:         # broken strokes that lie on the water under every light
        r = random.Random(77)
        z = WATER + 0.02
        lay = lambda x, w, y, d, mat: p.poly([(x - w, y - d, z), (x + w, y - d, z), (x + w, y + d, z), (x - w, y + d, z)], H + mat)
        for x in LAMPS:
            p.poly([(x - 0.15, 41.96, -7.56), (x + 0.15, 41.96, -7.56), (x + 0.15, 41.96, -7.10), (x - 0.15, 41.96, -7.10)], H + "lamp_wall")      # a small light in the quay wall under every lamp: the water draws it out
            p.poly([(x - 0.10, 41.95, -7.56), (x + 0.10, 41.95, -7.56), (x + 0.10, 41.95, -7.30), (x - 0.10, 41.95, -7.30)], H + "hot")
        for a, b, mat, n in ((-3.6, 5.4, "warm_wet", 22), (LOW, -6.8, "warm_wet", 7), (43.0, 62.0, "warm_wet", 34), (24.0, 38.0, "coral_wet", 22), (70, 96, "pale_wet", 16), (98, 122, "warm_wet", 26), (6, 24, "pale_wet", 16)):
            for i in range(n):
                y = r.uniform(38.4, 41.6)
                lay(r.uniform(a, b), r.uniform(0.3, 1.3), y, r.uniform(0.04, 0.12), mat)
    rows = {"deep": H + "coat", "mid": H + "umbrella", "light": H + "face", "line": H + "coat_line"}
    WEST, EAST = -44.0, 128.0                                              # who walks comes from beyond what any camera sees, and goes there
    for i, (x, high, who, way) in enumerate(((5.6, 2.8, "man", 0), (23.2, 2.8, "woman", 1), (35.5, 2.15, "man", -1), (50.0, 3.1, "woman", 0), (66, 2.7, "man", 0), (79.5, 2.7, "woman", 1), (93, 2.7, "man", 0), (101, 2.5, "woman", 0))):
        if way:
            dx = EAST - WEST
            t = dx / ({"man": 0.418, "woman": 0.368}[who] * high)
            S.figure(f"walks under an umbrella {i}", f"umbrella_{who}_far" + ("_left" if way < 0 else ""), WEST if way > 0 else EAST, 42.2 + 0.12 * i, PROM, high, rows,
                     goes=[dx * way, 0, t, 4, t * abs(x - (WEST if way > 0 else EAST)) / dx])
        else:
            S.figure(f"under an umbrella {i}", f"umbrella_{who}_waits", x, 42.2, PROM, high, rows)


# ================================================================== the way, and the ground of the rest as plain pieces
def deck():
    line = S.floor(-9, 35, top=26)
    a, b = [q for q in line if q[0] <= 27.001], [q for q in line if q[0] >= 26.999]
    look = dict(deep=0.95, top=H + "deck", ramp=H + "deck", side=H + "front", bevel=0.045)
    with S.part("deck", floor=1) as p:
        p.ground([q for q in line if q[0] <= 24.001], F, 0.75, lip=H + "lip", rim=H + "front", **look)
        p.ground([q for q in line if 23.999 <= q[0] <= 27.001], F, 0.75, **look)
        p.ground(b, F, 3.0, **look)
    with S.part("low curb along the water", cast=0) as p:
        for (xa, za), (xb, zb) in zip(line, line[1:]):
            y = 0.64 if xb < 27.01 else 2.89
            p.extrude([[(xa, za - 0.02), (xb, zb - 0.02), (xb, zb + 0.05), (xa, za + 0.05)]], "xz", y, y + 0.1, H + "curb")
    with S.part("under the deck") as p:                                    # a dark beam set back under the front; below it the piles stand in open water
        for (xa, za), (xb, zb) in zip(line, line[1:]):
            p.extrude([[(xa, za - 1.34), (xb, zb - 1.34), (xb, zb - 0.95), (xa, za - 0.95)]], "xz", -1.18, 0.6, H + "front_dark")
    with S.part("marks on the front of the deck", cast=0) as p:
        r = random.Random(41)
        for x in (4.4, 9.9, 16.3, 22.1):
            p.wire([(x, F - 0.012, -0.08), (x, F - 0.012, -0.93)], 0.45)
        for i in range(34):
            x = r.uniform(-0.5, 24)
            if all(abs(x - q) > 0.5 for q in (2.1, 7.1, 13.2, 19.6)):
                p.drip(x, -0.05, F - 0.004, r.uniform(0.10, 0.55), H + "front_stain", r.uniform(0.012, 0.04))
        for i in range(16):
            x, w = r.uniform(-0.5, 24), r.uniform(0.05, 0.22)               # chips out of the edge
            p.poly([(x - w, F - 0.056, -0.055), (x - w * 0.3, F - 0.056, -0.085), (x + w * 0.8, F - 0.056, -0.075), (x + w, F - 0.056, -0.052)], H + "front_stain")
    with S.part("light on the deck", line=0, sun=0, cast=0, floor=1) as p:     # under the lamp of the door: a torn column of light
        r = random.Random(19)
        for x_, w, mat in ((1.45, 0.62, "deck_warm"), (1.45, 0.40, "deck_hot"), (3.05, 0.20, "deck_warm")):
            n, y0, y1 = 13, -1.42, 0.60
            for i in range(n):
                if r.random() < 0.10:
                    continue
                a, b = [w * r.choice((0.55, 0.7, 0.8, 0.95, 1.1, 1.5)) for _ in range(2)]
                y, d = y0 + (y1 - y0) * (i + 0.5) / n, 0.5 * (y1 - y0) / n
                x = 11.55 + (x_ - 11.55) * (16 + y) / 16                       # upright as one sees it when one comes out of the door
                p.poly([(x - a, y - d * 0.5, 0.012), (x - a * 0.8, y - d, 0.012), (x + b * 0.8, y - d, 0.012), (x + b, y + d * 0.3, 0.012), (x + b * 0.7, y + d, 0.012), (x - a * 0.7, y + d, 0.012)], H + mat)
    with S.part("light on the rim", line=0, sun=0, cast=0) as p:
        r = random.Random(29)
        for x, w in ((0.9, 1.5), (2.6, 0.5), (6.75, 1.2), (9.7, 1.0), (13.4, 1.3), (15.0, 0.8), (17.3, 1.6), (19.4, 0.8), (21.8, 1.6)):
            for k in range(3):
                a = r.uniform(0.2, 0.6) * w; b = x + r.uniform(-0.6, 0.6) * w
                p.poly([(b - a, F - 0.045, -0.046), (b + a, F - 0.045, -0.046), (b + a * 0.9, F - 0.006, -0.004), (b - a * 0.9, F - 0.006, -0.004)], H + "deck_hot")
    with S.part("seams of the deck", floor=1, cast=0) as p:
        for x in (3.3, 8.2, 13.9, 19.0, 23.6):
            p.wire([(x, F + 0.06, 0.006), (x, 0.74, 0.006)], 0.45)
        p.wire([(-9, 0.42, 0.006), (24, 0.42, 0.006)], 0.35); p.wire([(-9, F + 0.17, 0.006), (24, F + 0.17, 0.006)], 0.3)
        p.poly([(-9, 0.7, -0.4), (-8.9, 0.7, -0.4), (-9, 0.7, -0.39)], H + "deck")
    h = lambda x: next(za + (zb - za) * (x - xa) / (xb - xa) for (xa, za), (xb, zb) in zip(line, line[1:]) if xa <= x <= xb)
    with S.part("plates on the deck") as p:
        for x in (2.1, 7.1, 13.2, 19.6, 25.6, 31.4):
            z = h(x)
            p.box(x - 0.36, x + 0.36, F - 0.12, F, z - 0.76, z - 0.06, H + "plate")
            for u in (-0.25, 0.25):
                for v in (-0.17, -0.65):
                    p.cyl((x + u, F - 0.15, z + v), (x + u, F - 0.12, z + v), 0.045, H + "plate", 10)
            p.box(x - 0.40, x + 0.40, -1.32, -0.42, z - 1.72, z - 0.90, H + "front_low")
            p.cyl((x, -0.86, WATER - 1.4), (x, -0.86, z - 1.72), 0.31, H + "front_low", 18, caps=False)
            p.cyl((x, -0.86, z - 2.02), (x, -0.86, z - 1.90), 0.35, H + "front_low", 18)


def shade_on_water():
    """The deck lies over the water like a lid: under it the water is darker, so that what it mirrors stays low and quiet."""
    r = random.Random(83)
    with S.part("shade of the deck on the water", line=0, sun=0, cast=0) as p:
        z = WATER + 0.05
        p.poly([(-12, -1.0, z), (46, -1.0, z), (46, 27.0, z), (-12, 27.0, z)], H + "water_shade")
        x = -12.0                                                          # its far edge is torn: bands of different length
        while x < 46:
            w = r.uniform(1.6, 5.0); y = r.uniform(14.0, 17.5)
            p.poly([(x, y, z + 0.01), (min(46, x + w), y, z + 0.01), (min(46, x + w), 27.0, z + 0.01), (x, 27.0, z + 0.01)], H + "water_shade_b"); x += w


# The picture for wet floors has room for the first 255 rows of the palette only; others would be swapped for some row that looks a little like them.
WET = dict(wet_dark="theatre_sea_c", wet_plum="theatre_sea_c", wet_blue="mist_b", wet_sky="mist_a", wet_pale="neon_a", wet_warm="cistern_orange", wet_low="cistern_orange",
           wet_lamp="clock", wet_coral="neon_b", wet_ember="lantern", wet_rose="lantern")


def wet_picture():
    """What the deck mirrors. It shows only what stands 9 to 13 cells high at depth 50, so that strip is drawn here by hand: under every light a torn
    column of its colour. These sheets look away from the viewer: the game never draws them, only the picture for wet floors takes them in."""
    r = random.Random(61)
    at = lambda X: 11.55 + (X - 960) * 66 / (16 * 83.07)                   # from a point of the first picture to a point at depth 50
    LO, HI = 8.4, 13.8
    with S.part("what the wet deck mirrors", line=0, sun=0, cast=0) as p:
        def sheet(x0, x1, z0, z1, mat, y):
            p.poly([(x1, y, z0), (x0, y, z0), (x0, y, z1), (x1, y, z1)], WET[mat])
        hers = (at(1048), at(1512))                                        # here nothing is drawn: her own light lies on the deck, as strong as it is
        sheet(-34, hers[0], LO, HI, "wet_dark", 1.95); sheet(hers[1], 74, LO, HI, "wet_dark", 1.95)
        sheet(hers[0] - 1, hers[1] + 1, LO, HI, "wet_plum", 71.6)          # what lies behind her light: a wall in its colour, with fuller columns in it
        for X0, X1, mat in ((300, 440, "wet_sky"), (440, 500, "wet_blue"), (590, 640, "wet_blue"), (850, 960, "wet_blue"), (1015, 1048, "wet_blue"), (1512, 1540, "wet_blue")):
            sheet(at(X0), at(X1), LO, HI, mat, 1.9)

        def column(x, w, mat, gaps=0.10, step=0.42, y=1.7):
            z = LO
            while z < HI:
                a, b = [w * r.choice((0.6, 0.75, 0.9, 1.0, 1.15, 1.5)) for _ in range(2)]
                if r.random() > gaps:
                    sheet(x - a, x + b, z, z + step + 0.02, mat, y)
                z += step
        for X, w, mat in ((561, 20, "wet_warm"), (690, 9, "wet_low"), (797, 24, "wet_warm"), (985, 17, "wet_pale"), (1578, 14, "wet_ember"), (1632, 14, "wet_ember"), (1792, 13, "wet_warm"), (1838, 13, "wet_warm"), (1905, 20, "wet_warm")):
            column(at(X), w * 0.04966, mat)
        for X, w in ((1110, 34), (1212, 17), (1262, 14), (1322, 24), (1436, 52)):
            column(at(X), w * 0.04966, "wet_coral", 0.06, y=71.0)
        for x in LAMPS:                                                    # they stand nearer than the rest: right for the first view
            column(11.55 + (x - 11.55) * 66 / 58, 0.30, "wet_lamp", 0.0, y=1.6)
        for x in (60.5, 63, 66.5):
            column(x, 0.8, "wet_warm")


def stand():
    """The lit stand in the dip: somebody lends umbrellas. Its awning of sheet metal is something to stand on."""
    L, B = -1.0, H + "stand"
    with S.part("awning of the stand", floor=1) as p:
        p.ground([(28, 2), (32, 2)], -1.1, 2.9, deep=0.22, ends="ab", side=H + "front", top=H + "roof", ramp=H + "roof")
    with S.part("under the awning") as p:
        for x in (28.35, 29.45, 30.55, 31.65):
            p.box(x - 0.05, x + 0.05, -1.0, 2.8, 1.68, 1.78, H + "front_dark")
        for x in (28.6, 31.4):                                             # two struts carry what stands out to the front
            p.tube([(x, 1.32, 0.95), (x, -0.55, 1.72)], 0.045, H + "steel", 8)
    with S.part("stand") as p:
        x0, x1, y0, y1 = 28.5, 31.5, 1.3, 2.8
        w0, w1, wz, wt = 28.78, 31.22, 0.06, 1.36
        p.extrude([rect(x0, x1, L, 1.72), rect(w0, w1, wz, wt)], "xz", y0, y0 + 0.09, B)
        p.poly([(x0, y1, L), (x0, y0, L), (x0, y0, 1.72), (x0, y1, 1.72)], H + "stand_b"); p.poly([(x1, y0, L), (x1, y1, L), (x1, y1, 1.72), (x1, y0, 1.72)], H + "stand_b")
        p.box(28.24, 31.76, 1.0, 1.5, -0.05, 0.06, H + "wood"); p.box(28.4, 31.6, 1.26, 1.3, L, L + 0.12, H + "front_dark")
        for x in (29.58, 30.42):
            p.box(x - 0.025, x + 0.025, y0 + 0.02, y0 + 0.07, wz, wt, H + "front_dark")
        p.box(w0, w1, y0 + 0.02, y0 + 0.07, wt - 0.20, wt - 0.16, H + "front_dark")
        for x in (29.35, 30.2, 31.0):
            p.wire([(x, y0 - 0.008, L + 0.12), (x, y0 - 0.008, -0.05)], 0.4)
        p.bolts([(x, z) for x in (28.6, 31.4) for z in (-0.72, -0.2, 0.4, 1.0, 1.55)], y0, r=0.03, w=0.4)
    with S.part("light in the stand", line=0, sun=0, cast=0) as p:
        y = 2.5
        p.poly([(x0 + 0.04, y, L), (x1 - 0.04, y, L), (x1 - 0.04, y, 1.7), (x0 + 0.04, y, 1.7)], H + "st_in"); p.poly([(x0 + 0.04, y - 0.01, 0.95), (x1 - 0.04, y - 0.01, 0.95), (x1 - 0.04, y - 0.01, 1.7), (x0 + 0.04, y - 0.01, 1.7)], H + "st_hot")
        p.poly([(w1 - 0.05, y, L), (w1 - 0.05, y0 + 0.1, L), (w1 - 0.05, y0 + 0.1, 1.7), (w1 - 0.05, y, 1.7)][::-1], H + "st_dim"); p.poly([(w0, y0 + 0.1, L), (w0, y, L), (w0, y, 1.7), (w0, y0 + 0.1, 1.7)], H + "st_dim")
        for z in (0.42, 0.86):                                             # shelves with small things
            p.box(28.9, 30.1, y - 0.16, y - 0.01, z - 0.03, z, H + "st_dark")
            r = random.Random(int(z * 100)); x = 28.95
            while x < 30.0:
                w, h = r.uniform(0.05, 0.13), r.uniform(0.10, 0.26)
                p.mark(rect(x, x + w, z, z + h), y - 0.1, H + r.choice(("st_dark", "st_dim", "um_teal", "um_cream", "st_dim"))); x += w + r.uniform(0.02, 0.09)
        # who sits there
        cx, yy = 30.78, 1.95
        p.mark([(cx - 0.33, 0.0), (cx + 0.33, 0.0), (cx + 0.31, 0.34), (cx + 0.22, 0.47), (cx + 0.09, 0.53), (cx - 0.09, 0.53), (cx - 0.22, 0.47), (cx - 0.31, 0.34)], yy, H + "st_coat")
        p.mark([(cx - 0.07, 0.48), (cx + 0.07, 0.48), (cx + 0.06, 0.60), (cx - 0.06, 0.60)], yy - 0.01, H + "st_skin_b")
        p.mark([(cx - 0.12, 0.72), (cx - 0.10, 0.62), (cx - 0.03, 0.56), (cx + 0.04, 0.56), (cx + 0.10, 0.62), (cx + 0.12, 0.74), (cx + 0.11, 0.86), (cx - 0.11, 0.86)], yy - 0.02, H + "st_skin")
        p.mark([(cx - 0.145, 0.70), (cx - 0.12, 0.74), (cx - 0.08, 0.80), (cx + 0.05, 0.80), (cx + 0.115, 0.76), (cx + 0.14, 0.70), (cx + 0.15, 0.86), (cx + 0.08, 0.95), (cx - 0.07, 0.95), (cx - 0.15, 0.86)], yy - 0.03, H + "st_hair")
        p.mark([(cx - 0.09, 0.53), (cx - 0.02, 0.44), (cx + 0.05, 0.53)], yy - 0.02, H + "um_cream")
        p.mark([(cx - 0.36, 0.0), (cx - 0.12, 0.0), (cx - 0.12, 0.10), (cx - 0.30, 0.16)], yy - 0.03, H + "st_coat_b")
        p.mark(rounded(28.95, 31.05, 1.24, 1.30, 0.03), 1.5, H + "lamp_near")
    with S.part("umbrellas to hire", cast=0) as p:
        for i, c in enumerate(("um_red", "um_cream", "um_teal", "um_red", "um_grey", "um_cream")):
            x, y, t = 28.74 + 0.135 * i, 1.2, -0.10
            p.wire([(x + 0.03, y, t - 0.03), (x + 0.045, y, t + 0.02), (x + 0.015, y, t + 0.045), (x, y, t + 0.01), (x, y, t - 0.12)], 0.9)
            p.extrude([[(x - 0.035, t - 0.12), (x - 0.05, t - 0.24), (x - 0.02, t - 0.62), (x + 0.02, t - 0.62), (x + 0.05, t - 0.24), (x + 0.035, t - 0.12)][::-1]], "xz", y, y + 0.05, H + c)
            p.wire([(x + 0.012, y - 0.01, t - 0.13), (x + 0.004, y - 0.01, t - 0.6)], 0.35); p.wire([(x, y, t - 0.62), (x, y, t - 0.69)], 0.8)
        p.tube([(28.6, 1.24, -0.115), (29.56, 1.24, -0.115)], 0.012, H + "steel_b", 6)
        p.box(29.78, 30.9, 1.27, 1.29, -0.72, -0.24, H + "board"); 
        r = random.Random(12)
        for i in range(4):
            p.mark(rect(29.86, 29.86 + r.uniform(0.35, 0.6), -0.33 - 0.10 * i, -0.30 - 0.10 * i), 1.268, H + "um_cream"); p.mark(rect(30.62, 30.62 + r.uniform(0.10, 0.2), -0.33 - 0.10 * i, -0.30 - 0.10 * i), 1.268, H + "um_teal")
    with S.part("light of the stand on the wet deck", line=0, sun=0, cast=0, floor=1) as p:
        r = random.Random(37)
        for x_, w, mat in ((30.0, 1.18, "deck_warm"), (30.0, 0.75, "deck_hot")):
            n, ya, yb = 17, -1.42, 1.22
            for i in range(n):
                if r.random() < 0.14:
                    continue
                a, b = [w * r.choice((0.5, 0.7, 0.8, 0.95, 1.05, 1.25)) for _ in range(2)]
                y, d = ya + (yb - ya) * (i + 0.5) / n, 0.5 * (yb - ya) / n
                p.poly([(x_ - a, y - d * 0.5, L + 0.012), (x_ - a * 0.8, y - d, L + 0.012), (x_ + b * 0.8, y - d, L + 0.012), (x_ + b, y + d * 0.3, L + 0.012), (x_ + b * 0.7, y + d, L + 0.012), (x_ - a * 0.7, y + d, L + 0.012)], H + mat)


def pylon():
    """What the bridge and the balcony hang on: the pylon out of the water, the end wall of the bridge, two brackets."""
    with S.part("pylon") as p:
        p.box(25.6, 27.0, 1.6, 3.0, -9, 15.4, H + "pier", skip="tb"); p.box(25.45, 27.15, 1.5, 3.1, -1.6, -0.9, H + "pier_b")
        for z in (1.2, 3.8, 11.2):
            p.wire([(25.6, 1.59, z), (27.0, 1.59, z)], 0.7); p.wire([(25.59, 1.6, z), (25.59, 3.0, z)], 0.5)
        p.bolts([(x, z + d) for x in (25.75, 26.85) for z in (1.2, 3.8) for d in (-0.16, 0.16)], 1.6, r=0.04, w=0.5)
        p.box(26.05, 26.55, 1.52, 1.6, 0.3, 1.0, H + "pier_b"); p.tube([(26.3, 1.55, 1.0), (26.3, 1.55, 6.0)], 0.035, H + "copper", 8)
        for z in (2.2, 3.4, 4.9):
            p.box(26.2, 26.4, 1.5, 1.6, z - 0.04, z + 0.04, H + "copper_b")
    with S.part("end wall of the bridge") as p:
        p.box(25.0, 26.0, F + 0.1, 2.4, 6.0, 16.0, H + "pier")
        y = F + 0.1
        p.box(25.12, 25.88, y - 0.05, y, 7.3, 11.0, H + "pier_b"); p.box(25.12, 25.88, y - 0.05, y, 11.2, 14.9, H + "pier_b"); p.box(24.96, 26.0, y - 0.07, y, 6.0, 6.22, H + "front")
        p.bolts([(x, z) for x in (25.2, 25.8) for z in (7.42, 10.88, 11.32, 14.78)], y - 0.05, r=0.035, w=0.45)
        for z in (9.2, 12.6):
            p.wire([(24.99, -1.4, z), (24.99, 2.4, z)], 0.6)
        for x, z, h, w in ((25.3, 11.2, 1.5, 0.03), (25.62, 11.2, 0.8, 0.025), (25.72, 7.3, 0.9, 0.03), (25.4, 15.4, 0.6, 0.03)):
            p.drip(x, z, y - 0.054, h, H + "pier_stain", w)
        for z in (9.2, 11.4, 13.6):                                        # the side the lift runs along: panels, a duct, the box one calls it with
            p.wire([(26.008, -1.4, z), (26.008, 2.4, z)], 0.5)
        p.wire([(26.008, 0.2, 7.0), (26.008, 0.2, 16.0)], 0.5)
        p.box(26.0, 26.10, 1.45, 1.85, 7.0, 15.9, H + "pier_low", skip="l"); p.box(26.0, 26.07, 0.55, 0.95, 8.0, 8.75, H + "plate", skip="l")
    with S.part("light of the call box", line=0.4, sun=0, cast=0) as p:
        p.poly([(26.075, 0.62, 8.42), (26.075, 0.88, 8.42), (26.075, 0.88, 8.66), (26.075, 0.62, 8.66)], H + "mark_a"); p.poly([(26.075, 0.68, 8.12), (26.075, 0.82, 8.12), (26.075, 0.82, 8.28), (26.075, 0.68, 8.28)], H + "lamp_near")
    with S.part("lamp at the end wall", line=0, sun=0, cast=0) as p:       # an upright lamp on the side that looks to the deck
        p.poly([(24.985, 0.5, 6.9), (24.985, 0.36, 6.9), (24.985, 0.36, 8.9), (24.985, 0.5, 8.9)], H + "lamp_near")
    with S.part("her light on pylon and wall", line=0, sun=0, cast=0) as p:      # the edges that look to her are coral and wet, those to the cranes blue
        r = random.Random(53)
        def edge(x, w, y, z0, z1, mat, gaps=0.16):                         # a torn bright line down an edge
            z = z0
            while z < z1:
                h = min(z1 - z, r.uniform(0.25, 1.5))
                if r.random() > gaps:
                    a = w * r.choice((0.7, 1.0, 1.0, 1.3))
                    p.poly([(x - a, y, z), (x, y, z), (x, y, z + h - 0.04), (x - a, y, z + h - 0.04)] if a > 0 else [(x, y, z), (x - a, y, z), (x - a, y, z + h - 0.04), (x, y, z + h - 0.04)], H + mat)
                z += h
        def side(x, y0, y1, z0, z1, mat):                                  # and a wash on the side itself
            p.poly([(x, y0, z0), (x, y1, z0), (x, y1, z1), (x, y0, z1)], H + mat)
        edge(27.0, 0.075, 1.59, -0.85, 6.35, "coral_edge"); edge(27.0, 0.075, 1.59, 7.1, 15.3, "coral_edge"); side(27.008, 1.62, 3.0, -7.5, 15.3, "coral_wash"); side(27.012, 1.62, 1.95, -0.85, 15.3, "coral_wash")
        edge(26.0, 0.055, -1.408, 6.25, 6.9, "coral_edge"); edge(26.0, 0.055, -1.408, 7.1, 15.9, "coral_edge"); side(26.008, -1.38, 0.2, 7.0, 15.95, "coral_wash")
        edge(25.6, -0.045, 1.588, -0.85, 5.95, "pale_edge", 0.4); edge(25.0, -0.04, -1.408, 6.3, 15.3, "pale_edge", 0.45)
        for x, z, h in ((26.72, 5.2, 2.6), (26.62, 2.1, 1.7), (25.92, 1.0, 1.3)):          # wet streaks that catch some of it
            p.poly([(x - 0.03, 1.587, z), (x + 0.03, 1.587, z), (x + 0.012, 1.587, z - h), (x - 0.012, 1.587, z - h)][::-1], H + ("coral_edge" if x > 26.3 else "pale_edge"))
    with S.part("balcony") as p:
        for y in (-0.7, 0.7):
            p.extrude([[(25.0, 14.4), (25.0, 15.4), (22.4, 15.4)]], "xz", y - 0.12, y + 0.12, H + "front_dark")
        p.box(20.1, 25.0, 0.95, 1.05, 15.32, 15.4, H + "front_dark")
        p.railing(21.2, 24.6, 1.25, 16, H + "steel", h=1.1, step=1.13)
    with S.part("trough on the balcony", floor=1) as p:
        p.ground([(20, 17), (21, 17)], F + 0.15, 1.2, deep=1.0, ends="ab", side=H + "pier_b", top=H + "pier_low", ramp=H + "roof")


def figures():
    S.hologram("giant", "woman_lifts", 34.95, 60, -5.73, 38.9, "coral")
    S.hologram("crane far", "crane_still", -12.2, 50, 16.3, 10.5, "cyan")
    S.hologram("crane next", "crane_still", 109, 55, 10.2, 12.5, "cyan")


pier()
round_house()
glass_hall()
sign_tower()
skybridge()
pavilion()
right_towers()
towers()
low_houses()
promenade()
deck()
shade_on_water()
harbour_hall.build(S)
harbour_roof.build(S)
harbour_quay.build(S)
figures()
wet_picture()
stand()
pylon()
S.save()
