# what stands where, for view.py (read by exec). Points of the owner's picture in its pixels (1672 x 941) through P(); all else in cells
GAL, BACK, TIP, HALL, LIP, SHOP, APRON, OUT = 13, 21, 20, 22, 19, 7, -2, -1
P = lambda q, y: [px(a, b, y) for a, b in q]
GX, GZ, GR, GY = 23.0, 22.2, 7.27, 50                                   # the globe: middle, radius, depth
def up(a, b, t): return a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
def far(v):
    for a, b, h, c in ((-60, 0, 3, '#b3b1d2'), (-30, -6, 7, '#a9a7cb'), (0, 26, -3, '#a7a5ca'), (30, 48, 6, '#b0aed0'), (52, 62, 12, '#b2b0d3'), (66, 74, 2, '#a9a7cb'), (80, 92, 8, '#b1afd1'), (96, 130, 4, '#abaacd'), (132, 150, 14, '#b3b1d2'), (150, 230, 5, '#abaacd')): v.box(a, b, -90, h, 90, 95, c, '#bdbbd9', '#9c9ac2')
    for q, c in (([(945, 640), (945, 540), (1050, 540), (1050, 640), (1240, 640), (1240, 770), (590, 770), (590, 656), (795, 656), (795, 684), (850, 684), (850, 710), (945, 710)], '#9a9bc2'),): v.poly(P(q, 64), 64, c)
    for x in (988, 1145, 1157): v.line3([(px(x, 500, 70)[0], 70, px(x, 500, 70)[1]), (px(x, 560, 70)[0], 70, px(x, 560, 70)[1])], '#7f7ea8', 2)
def globe(v):
    v.poly([(GX + GR * math.cos(a * .1), GZ + GR * math.sin(a * .1)) for a in range(63)], GY, (240, 180, 96, 215), '#ffdf9a', 2)
    s = GR / 146
    for q in ([(945, 105), (1000, 98), (1000, 145), (945, 147)], [(1040, 180), (1040, 150), (1070, 130), (1098, 90), (1098, 180)], [(1022, 212), (1140, 222), (1090, 250), (1022, 248)]): v.poly([(GX + (a - 1037) * s, GZ - (b - 160) * s) for a, b in q], GY, '#ffd98a', None)
    v.line3([(GX + 186 * s * math.cos(a * .1), GY, GZ + (-4 + 68 * math.cos(a * .1) + 20 * math.sin(a * .1)) * s) for a in range(64)], 'white', 3)
def towers(v):
    a = P([(1178, 297), (1215, 288), (1250, 292), (1215, 299)], 50); v.poly(a, 50, '#6d7294')                          # aircraft
    L0, L1, R0, R1 = P([(368, 790), (540, 0), (945, 790), (770, 0)], 36); v.poly([L0, R0, up(R0, R1, 1.42), up(L0, L1, 1.48)], 36, PALE)
    g = P([(850, 700), (898, 700), (770, 0), (715, 0)], 36); v.poly([g[0], g[1], up(g[1], g[2], 1.5), up(g[0], g[3], 1.52)], 36, GLASS)
    g = P([(520, 290), (595, 290), (600, 620), (560, 620)], 35.9); v.poly(g, 35.9, GLASS)
    v.poly(P([(368, 790), (608, 790), (517, 318), (480, 325), (368, 372)], 34), 34, SHADE); v.poly(P([(530, 770), (608, 770), (517, 318), (480, 325)], 34), 34, WHITE)
    for i in range(5): v.line3([(a, 35.8, b) for a, b in P([(625 + 24 * i, 545 + 9 * i), (640 + 18 * i, 400), (690 + 14 * i, 290), (752 + 3 * i, 222 + 14 * i)], 35.8)], CYAN, 2)
    a = P([(1185, 790), (1395, 0), (1690, 790), (1640, 0)], 36); v.poly([a[0], a[2], up(a[2], a[3], 1.33), up(a[0], a[1], 1.4)], 36, PALE)
    g = P([(1366, 720), (1415, 720), (1560, 0), (1505, 0)], 36); v.poly([g[0], g[1], up(g[1], g[2], 1.36), up(g[0], g[3], 1.36)], 36, GLASS)
    for i in range(8): v.line3([(a, 35.8, b) for a, b in P([(1455, 495 - 9 * i), (1530, 440 - 13 * i), (1610, 320 + 10 * i - 140 * (i > 3))], 35.8)], CYAN, 1)
    (x0, z1), (x1, z0) = P([(525, 387), (1370, 464)], 31); v.box(x0, x1, z0, z1, 31, 34, (110, 190, 200, 150)); v.box(x0, x1, z0, z0 + .7, 31, 34, '#5a6a80')
    for q in (550, 603, 708, 846, 964, 1115, 1240, 1350): x = px(q, 387, 31)[0]; v.line3([(x, 31, z0), (x, 31, z1)], '#3c4a60', 2)
    for q in (684, 920, 1030, 1160, 1176, 1297): x = px(q, 0, 32)[0]; v.line3([(x, 32, z0 + .8), (x, 32, z0 + 1.7)], '#26324a', 4)
    for q, c in (([(1460, 660), (1700, 660), (1700, 770), (1460, 770)], '#8b90b4'), ([(1490, 615), (1700, 615), (1700, 662), (1490, 662)], '#7e84aa'), ([(1553, 570), (1700, 570), (1700, 615), (1553, 615)], '#8b90b4')): v.poly(P(q, 30), 30, c)
    for a in (1580, 1597): v.poly(P([(a, 645), (a + 9, 645), (a + 9, 747), (a, 747)], 30), 30, CYAN, None)
def airfield(v):                                                        # the apron runs on into the depth: a runway with pale cyan lights, and the next white tower
    v.poly3([(62, 0, APRON), (104, 0, APRON), (118, 62, APRON), (72, 62, APRON)], '#c9c2c9')
    for x in (70, 77.5):
        for y in range(8, 62, 6): v.poly3([(x, y, APRON), (x + .5, y, APRON), (x + .5, y + 1.6, APRON), (x, y + 1.6, APRON)], '#bff7f2', None)
    v.poly3([(70.8, 5, APRON), (77.2, 5, APRON), (77.2, 62, APRON), (70.8, 62, APRON)], '#a9a5b4', None)
    v.poly([(88, APRON), (116, APRON), (109, 54), (99, 54)], 30, PALE)
    face = lambda t, z: (88 - 7 * t + 11 * (z + 2) / 56, 30 + 12 * t, z)                                             # its left side is dark mirror glass, turned so that it really shows the globe
    v.poly3([face(0, -2), face(0, 54), face(1, 54), face(1, -2)], '#3a5468')
    w = lambda z: math.sqrt(max(0, 3.7 ** 2 - (z - 10.3) ** 2))
    for i in range(9):                                                                                               # the globe's picture in it, turned round: a circle, r 3.7, cut by the panes into nine strips
        lo, hi = 6.6 + 7.4 * i / 9, 6.6 + 7.4 * (i + 1) / 9; m = face(.5, (lo + hi) / 2)[0] - .1 + (.16 if i % 2 else -.16); v.poly([(m - w(lo), lo), (m - w(hi), hi), (m + w(hi), hi), (m + w(lo), lo)], 36, '#f0b86e', None)
    for x, y, s in ((90, 13, 1.0), (96, 20, 1.0), (66.5, 24, 1.0)): v.poly([(x - 2.6 * s, APRON + .7), (x - .8, APRON + 1.5), (x + .4, APRON + 2.4), (x + 1, APRON + 1.5), (x + 2.8, APRON + 1), (x + 1, APRON + .6)], y, '#eceaf2')
CX, CY, CR, CZ0, CZ1 = -8.33, 14.0, 15.5, 10.63, 12.0                     # the round canopy; the glass lobby under it
def beam(v):
    A = lambda t, s: (6 + (GX - 6) * t, 4 + 46 * t, 29.5 + (GZ - 29.5) * t + s * (1.4 + 4.4 * t))
    for i in range(5): v.poly3([A(i / 10, -1), A((i + 1) / 10, -1), A((i + 1) / 10, 1), A(i / 10, 1)], (255, 206, 120, 120 - 18 * i), None)
def lobby(v):
    v.box(1, 5.9, 12, 42, 8, 11, '#2a3a52', side='#1d2838')                                                        # dark shaft of the lobby tower, stands on the canopy
    for i in range(4): v.line3([(1.8 + i, 8, 12), (1.8 + i, 8, 42)], '#4b6584', 2)
    lx, ly, lr = -3.7, 8.4, 5.0; cyl = sorted(q for q in v.ring(lx, ly, 0, lr) if q[1] <= ly + 1.9)
    v.poly3([(x, y, 0) for x, y, _ in cyl] + [(x, y, CZ0) for x, y, _ in cyl[::-1]], '#2b4458')
    v.poly([(-2.1, 0), (-.1, 0), (-.1, 3.8), (-2.1, 3.8)], 5.5, '#b9a68c'); v.line3([(-1.1, 5.5, 0), (-1.1, 5.5, 3.8)], '#5b4f45', 2); v.poly([(.3, 1.7), (.7, 1.7), (.7, 2.4), (.3, 2.4)], 5.4, '#141c26')
    for x, y, _ in cyl[::7]: v.line3([(x, y, 0), (x, y, CZ0)], '#16202e', 3)
    if v.cz < CZ0:
        v.poly3(v.ring(CX, CY, CZ0, CR), '#978c89'); v.poly3(v.ring(-12.84, 19.24, CZ0, 12.35), '#232b3a')
        q = sorted(q for q in v.ring(-9.73, 16.7, CZ0, 12.07, n=240) if q[1] < 13); v.line3(q, CYAN, 5)
    rim = sorted((q for q in v.ring(CX, CY, 0, CR, n=240) if q[0] > CX and q[1] < CY + 3), key=lambda q: q[1]); v.poly3([(x, y, CZ0) for x, y, _ in rim] + [(x, y, CZ1) for x, y, _ in rim[::-1]], WHITE)
    if v.cz > CZ1: v.poly3(v.ring(CX, CY, CZ1, CR), '#e4deea')
def decks(v, turned):
    v.box(-30, 38, -20, -.95, -1.3, 0, '#474a5e'); v.poly([(17.5, -1), (18.8, -1), (18.8, -20), (17.5, -20)], -1.35, '#1f3546'); v.poly([(18.8, -.95), (38, -.95), (38, -20), (18.8, -20)], -1.36, '#343b50')
    v.poly3([(17.2, -1.4, -1), (19, -1.4, -1), (20.4, 3.4, -1), (17.7, 3.4, -1)], '#5c6c7c')
    for x in (18.0, 18.25): v.poly([(x, -1.4), (x + .12, -1.4), (x + .12, -4), (x, -4)], -1.37, CYAN, None)
    for y in (.6, 2.6): v.line3([(17.4, y, -.45), (19.6, y, -.45)], '#2a3446', 5)
    v.poly3([(20.05, 3.6, -.95), (20.05, 3.6, 0), (18.75, -1.5, 0), (18.75, -1.5, -.95)], '#565d72')
    v.poly3([(-30, -1.5, 0), (17.45, -1.5, 0), (18.16, 3.4, 0), (-30, 3.4, 0)], SLAB); v.poly([(-30, -.95), (17.45, -.95), (17.45, 0), (-30, 0)], -1.5, '#b7aeb0')
    v.poly3([(18.75, -1.5, 0), (38, -1.5, 0), (38, 3.6, 0), (20.05, 3.6, 0)], SLAB); v.poly([(18.75, -.95), (38, -.95), (38, 0), (18.75, 0)], -1.5, '#3c4356')
    for x in (7.7, 14.1, 16.5, 23.5, 29): v.line3([(x, -1.5, 0), (x, 3.4, 0)], '#8f8a93', 1)
    v.poly([(20.4, -.45), (21.3, -.45), (21.3, -.35), (20.4, -.35)], -1.51, CYAN, None)
    v.box(21, 27.8, 0, .35, 3.7, 5.5, '#8c8a99')
    for x in (9, 15.7, 22.1, 27): v.box(x - .2, x + .2, .02 if x < 20 else .1, .27 if x < 20 else .33, 3.2, 3.5, AMBER)
    if not turned:
        v.poly3(v.ring(-2.82, -.93, 0, 6.84, ry=2.61), '#d5ccca'); v.poly3(v.ring(-1.48, -.84, 0.01, 5.08, ry=1.88), '#23404e')
        q = sorted(a for a in v.ring(-2.82, -.93, 0, 6.84, ry=2.61, n=240) if a[1] < -.93); v.poly3(q + [(x, y, -.75) for x, y, _ in q[::-1]], '#8d868c')
def foot(v):                                                             # the tall hall at the foot of the tower
    v.poly([(30, 0), (38, 0), (38, 12), (30, 12)], 9, '#c9a777'); v.poly3([(30, -1.5, 12), (38, -1.5, 12), (38, 9, 12), (30, 9, 12)], '#6a5a55') if v.cz < 12 else None
    v.box(31, 36, 0, 1.1, 6.5, 7.5, '#8a7a6c'); v.poly([(30.5, 7.6), (33, 8.6), (36.5, 9.1), (37.2, 8.6), (35, 7.9), (32, 7.4)], 5, '#efe3cd'); v.line3([(33.5, 5, 8.6), (33.5, 5, 12)], '#4b4550', 2)
    v.poly([(29, 0), (30, 0), (30, 12), (28.4, 12)], 3.5, WHITE)
    for x in (34, 38): v.line3([(x, 2.4, 0), (x, 2.4, 17)], '#3a4a60', 4)
    v.box(29.6, 30, 5, 12, 3.5, 9, WHITE); v.box(28, 30, 5, 12, -1.5, 3.5, WHITE); v.line3([(28.2, -1.5, 5.3), (29.8, -1.5, 5.3)], CYAN, 4); v.poly([(28.25, 6.3), (29.75, 6.3), (29.75, 9), (28.25, 9)], -1.52, '#22344e')
def bridge(v):
    v.poly([(8, GAL), (16, GAL), (18, 19.5), (8, 19.5)], 4, (150, 215, 225, 50), None); v.poly([(21, GAL), (38, GAL), (38, 19.5), (23, 19.5)], 4, (150, 215, 225, 50), None)
    for x in (9, 13, 24, 28, 32, 36): v.line3([(x, 4, GAL), (x, 3.9, GAL + 4), (x, 3.2, GAL + 5.4), (x, 1, GAL + 6)], '#465672', 4)
    for a, b in ((8, 16), (21, 34)): v.line3([(a, 4, GAL + 1.1), (b, 4, GAL + 1.1)], '#5b6c88', 2)
    if v.cz < 19:                                                        # the hull is thinner at the back, so that the globe stays free over the gallery
        for a, b, c in ((8, 20, 19), (25, 38, 19)): v.poly3([(a, 1, c), (b, 1, c), (b, 5.6, 20.3), (a, 5.6, 20.3)], UNDER)
        for a, b in ((2, 16), (21, 34)): v.poly3([(a, -1.5, 12), (b, -1.5, 12), (b, 4, 12), (a, 4, 12)], UNDER) if v.cz < 12 else None
    for a, b in ((2, 16), (21, 34)):
        v.poly3([(a, -1.5, GAL), (b, -1.5, GAL), (b + (1.2 if b == 16 else 0), 4, GAL), (a + (1.2 if a == 21 else 0), 4, GAL)], '#e2dbe0') if v.cz > GAL else None; v.box(a, b, 12, GAL, -1.5, -1.4, '#8f93ac')
        x = b if b == 16 else a; v.poly3([(x, -1.5, 12), (x, -1.5, GAL), (x + 1.2, 4, GAL), (x + 1.2, 4, 12)], '#22384a')
    for y in (2.6, 4): v.line3([(16.6, y, GAL - .4), (22, y, GAL - .4)], '#2a3446', 5); v.line3([(20.6, y, BACK - .5), (26, y, TIP - .4)], '#2a3446', 5)
    L = [(8, BACK), (20, BACK)]; Rr = [(25, TIP), (28, BACK), (35, BACK), (38, HALL)]
    for line in (L, Rr):
        n = len(line); e = 1.2 if line is L else 0; f = 1.2 if line is Rr else 0
        if v.cz > BACK: v.poly3([(x, -1.5, z) for x, z in line] + [(x + (e if i == 0 else 0) + (f if i == n - 1 else 0), 5.6, z) for i, (x, z) in enumerate(line[::-1])], '#e6dfe2')
        v.poly(line + [(line[-1][0], 19), (line[0][0], 19)], -1.5, '#e9e2e4')
    v.poly3([(20, -1.5, 19), (20, -1.5, BACK), (21.2, 5.6, BACK), (21.2, 5.6, 19.8)], '#22384a') if v.cx > 20 else v.poly3([(25, -1.5, 19), (25, -1.5, TIP), (26.2, 5.6, TIP), (26.2, 5.6, 19.4)], '#22384a')
    for x in (19.6, 25.2): z = BACK if x < 20 else TIP; v.box(x - .15, x + .15, z, z + .3, 5, 5.3, AMBER)
    v.line3([(36.6, 5.2, HALL - .4), (36.6, 5.2, HALL + 5.6)], '#4a5470', 4); v.poly([(36.6, HALL + 5.5), (36.6, HALL + 4.5), (33.8, HALL + 4.8), (33.8, HALL + 5.2)], 5.2, '#f6ead8')      # windsock
    v.poly3(v.ring(34.6, 10.5, BACK - .1, 3.7, ry=3.2), '#d8d2dc') if v.cz > BACK else None; v.poly([(32, BACK + .5), (33.6, BACK + 1.3), (35.2, BACK + 2.2), (36, BACK + 1.4), (37.6, BACK + 1), (36, BACK + .4)], 10, '#f1eef4')
def lamp(v):
    if v.cz > 6:
        v.box(2.6, 8, GAL, 27.2, 5, 7.5, '#2a3a52', side='#1d2838')                                                # dark back wall of the lamp, ends under the mirror: the beam goes out over its white cap
        for i in range(5): v.line3([(3.2 + i, 5, GAL), (3.2 + i, 5, 27.2)], '#4b6584', 2)
        v.box(2.3, 8.25, 27.2, 27.75, 4.8, 7.7, WHITE); v.line3([(3.6, 5, 27.7), (4.4, 4.5, 30.9)], '#4d5870', 4); v.line3([(7.9, 5, 27.7), (8.4, 4.5, 31.9)], '#4d5870', 4)
    v.box(-2, 4, GAL, 42, -1.5, 5, '#b7b2c6', side='#2a3a52'); v.poly([(4.2, GAL), (7.8, GAL), (7.8, 29.5), (4.2, 28.5)], 1.5, (255, 196, 96, 110), None)
    v.poly3([(4, .5, 27.6), (8, .5, 28.6), (8.4, 4.4, 32), (4.4, 4.4, 31)], '#f3e6cf', INK, 3)
    sx, sy, sz, sr = 6, 2.2, 23.9, .65                                   # the small original: a child's paper globe on a thread, in the light under the mirror
    v.line3([(sx, sy, sz + sr), (sx, sy, 29.2)], '#f4f0ea', 1); v.poly([(sx + sr * math.cos(a * .1), sz + sr * math.sin(a * .1)) for a in range(63)], sy, '#f0a848', '#fff0c8', 2)
    for q in ([(-.42, .18), (-.12, .22), (-.12, .42), (-.4, .38)], [(.02, 0), (.02, .16), (.2, .24), (.34, .42), (.34, 0)], [(-.08, -.2), (.42, -.24), (.22, -.38), (-.08, -.36)]): v.poly([(sx + a, sz + b) for a, b in q], sy - .01, '#ffe9b0', None)
    v.line3([(sx + 1.27 * sr * math.cos(a * .1), sy - .02, sz + (-.03 + .47 * math.cos(a * .1) + .14 * math.sin(a * .1)) * sr) for a in range(64)], 'white', 2)
    for z in range(14, 28, 3): v.poly3([(6 + 2.3 * math.cos(a * .2), 1.2 + 1.6 * math.sin(a * .2), z) for a in range(32)], (255, 220, 140, 20), '#ffe3a3', 2)
BOARD = (((.85, .50), .55, 1.25), ((.55, .75), .75, .80), ((1.10, .40), .50, 1.45), ((.45, .45, .60), .70, .95), ((.70, .80), .60, 1.10))     # the bars of the five rows: cyan, cyan, amber
def board(v, x0=40.2, x1=47.8, z0=24.5, z1=28.5, y=7.2):                 # flight hall: the departures board, on two rods from the ceiling. No digits, no hands, no ring of ticks: nothing here may look like a clock
    for x in (x0 + 1.4, x1 - 1.4): v.line3([(x, y + .1, z1), (x, y + .1, HALL + 8)], INK, 2)
    v.box(x0, x1, z0, z1, y, y + .25, '#f3e9e4'); v.poly([(x0 + .13, z0 + .13), (x1 - .13, z0 + .13), (x1 - .13, z1 - .13), (x0 + .13, z1 - .13)], y - .01, '#14233a', None); v.line3([(x0 + .13, y - .02, z1 - .16), (x1 - .13, y - .02, z1 - .16)], CYAN, 2)
    bar = lambda u, w, z, c: v.poly([(u, z - .12), (u + w, z - .12), (u + w, z + .12), (u, z + .12)], y - .03, c, None)
    for i, (words, gate, state) in enumerate(BOARD):
        z = z1 - .30 - .708 * (i + .5); v.poly([(x0 + .26, z - .30), (x1 - .26, z - .30), (x1 - .26, z + .30), (x0 + .26, z + .30)], y - .02, '#21374f', None); u = x0 + 1.75
        v.poly([(x0 + a, z + b) for a, b in ((.42, .22), (.55, .22), (.68, .04), (1.12, .05), (1.42, -.05), (1.10, -.13), (.90, -.13), (.72, -.24), (.78, -.10), (.52, -.05))], y - .03, CYAN, None)      # small aircraft
        for w in words: bar(u, w, z, CYAN); u += w + .16
        bar(x0 + 4.15, gate, z, CYAN); bar(x0 + 5.55, state, z, AMBER)
def tower(v):
    v.poly([(39.5, 29), (58, 29), (60, 62), (47, 62)], 5, '#cbc6da')
    v.poly([(39, HALL), (49, HALL), (49, HALL + 8), (39, HALL + 8)], 8, '#ecd8b8'); v.poly3([(39, -1.5, HALL), (49, -1.5, HALL), (49, 8, HALL), (39, 8, HALL)], '#c9b9a8'); v.poly3([(39, -1.5, HALL + 8), (49, -1.5, HALL + 8), (49, 8, HALL + 8), (39, 8, HALL + 8)], DARK)
    board(v)
    v.poly([(38, -20), (38, HALL), (50, HALL), (52, HALL - .7), (52, -20)], -1.4, '#ddd7e2')
    v.poly([(39.4, .8), (44.6, .8), (49, HALL - 1.6), (43.8, HALL - 1.6)], -1.42, GLASS)
    for z in (1.6, 7.6, 14.4): x = 39.4 + (z - .8) * 4.4 / 19.6; v.poly([(x + .5, z), (x + 4.7, z), (x + 5.3, z + 2.6), (x + 1.1, z + 2.6)], -1.43, '#f0d6a4'); v.line3([(x + 2.4, -1.44, z), (x + 2.4, -1.44, z + 1.7)], '#26324a', 5)
    for z in (5.4, 11.8, 18.4): x = 39.4 + (z - .8) * 4.4 / 19.6; v.line3([(x, -1.44, z), (x + 5.2, -1.44, z)], CYAN, 3)
    for i in range(6): v.line3([(a, -1.43, b) for a, b in ((47.6, 5 + .5 * i), (49.4, 6.5 + .7 * i), (51.6, 11 + .55 * i))], CYAN, 3)
    v.poly([(41.6, 16.6), (41.6, 16), (39.9, 16), (39.9, 15.5), (38.9, 16.3), (39.9, 17.1), (39.9, 16.6)], -1.44, CYAN)
    v.poly([(38, HALL + 5), (39, HALL + 5), (39, HALL + 8), (49, HALL + 8), (49, HALL + 5), (50, HALL + 5), (53, 62), (45, 62)], -1.4, '#ddd7e2')
def shop(v):                                                             # workshop under the ramp, apron, tug
    v.poly3([(52, -1.5, SHOP), (62, -1.5, SHOP), (62, 9, SHOP), (52, 9, SHOP)], WHITE) if v.cz > SHOP else None
    v.box(52, 62, -20, SHOP, -1.5, 9, '#d3cdd8'); v.poly([(53, APRON + .6), (61, APRON + .6), (61, SHOP - 1.6), (53, SHOP - 1.6)], -1.52, '#33445a'); v.poly([(54, .5), (57, 1.6), (60, 2.1), (60.3, 1.4), (57, .6)], -1.53, '#aab4cc')
    for x in (55, 57, 59): v.line3([(x, -1.54, APRON + .6), (x, -1.54, SHOP - 1.6)], '#1c2838', 3)
    v.box(62, 81, -20, APRON - .9, -1.4, 0, '#343b50'); v.poly3([(62, -1.5, APRON), (81, -1.5, APRON), (81, 4, APRON), (62, 4, APRON)], SLAB); v.poly([(62, APRON - .9), (81, APRON - .9), (84, OUT - .9), (100, OUT - .9), (100, OUT), (84, OUT), (81, APRON), (62, APRON)], -1.5, '#b7aeb0')
    v.poly3([(81, -1.5, APRON), (84, -1.5, OUT), (100, -1.5, OUT), (100, 4, OUT), (84, 4, OUT), (81, 4, APRON)], '#e3dad7'); v.poly([(81, APRON - .9), (84, OUT - .9), (100, OUT - .9), (100, -20), (81, -20)], -1.4, '#343b50')
    for x in (74, 77.5, 81, 84.5, 88): z = OUT if x > 84 else APRON; v.box(x - .15, x + .15, z, z + .3, 3.6, 3.9, AMBER)
    v.box(67.2, 69.8, APRON + .4, APRON + 1.3, 1.4, 3.4, '#e9b04a'); v.box(67, 70, APRON + 1.7, APRON + 2, .9, 3.4, WHITE); v.box(69, 69.8, APRON + 1.2, APRON + 1.8, 1.4, 3.2, '#31465a')
def ramp(v, lift):
    top = [(50, HALL), (59, LIP), (62, LIP)]; v.poly3([(x, -1.5, z) for x, z in top] + [(x, 7, z) for x, z in top[::-1]], '#e0d9dd') if v.cz > LIP + 1 else None
    low = [(50, HALL - 2.6), (59, LIP - 1.9), (62, LIP - 1.9)]; v.poly3([(x, -1.5, z) for x, z in low] + [(x, 7, z) for x, z in low[::-1]], UNDER) if v.cz < LIP else None
    v.poly(top + low[::-1], -1.5, '#e9e2e4')
    z = lambda x: HALL - (x - 50) / 3 if x < 59 else LIP
    if v.cz > LIP + 1:
        for x in (52, 54.7, 57.4, 60): v.poly3([(x, -.6, z(x)), (x + 1, 2.2, z(x + 1)), (x, 5, z(x)), (x + .8, 5, z(x + .8)), (x + 1.8, 2.2, z(x + 1.8)), (x + .8, -.6, z(x + .8))], '#5a6078', None)
    for x in (50.5, 53.3, 56.1, 58.9, 61.6): v.box(x - .15, x + .15, z(x), z(x) + .3, 6.4, 6.7, AMBER); v.poly([(x - .2, z(x) - .7), (x + .2, z(x) - .7), (x + .2, z(x) - .4), (x - .2, z(x) - .4)], -1.52, AMBER)
    v.poly([(53, SHOP), (55, SHOP), (61, LIP - 1.9), (59.6, LIP - 1.9)], 2.5, '#9094b0')
    v.poly([(54, z(54) + .7), (57.6, z(57.6) + 1.5), (61, z(61) + 1.1), (57.6, z(57.6) + .5)], 11, '#eceaf2')
    for x in (62, 65): v.line3([(x, 3.2, APRON), (x, 3.2, LIP)], '#3a4460', 6)
    for h in range(APRON, LIP, 3): v.line3([(62, 3.2, h), (65, 3.2, h + 3)], '#3a4460', 2)
    v.box(62, 65, lift - .25, lift, -1.5, 6, '#c9c4d2')
def draw(v, x, h, turned=False):
    far(v); airfield(v) if v.cx > 40 else None; globe(v); towers(v); beam(v); lobby(v) if v.cx < 45 else None; decks(v, turned) if v.cx < 60 else None
    foot(v) if v.cx < 60 else None; ramp(v, h if 61 < x < 66 and turned else LIP - 9 if v.cx > 58 and not turned else APRON); shop(v); tower(v) if v.cx < 75 else None; lamp(v) if v.cx < 45 else None; bridge(v) if v.cx < 70 else None
