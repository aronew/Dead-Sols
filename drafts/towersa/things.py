# what stands where, for view.py (read by exec). Owner's picture points in pixels of 1672 x 941 through px(); everything else in cells
def px(q, y): return [share(a / 1672, b / 941, y) for a, b in q]
def far(v):
    for a, b, h, c in ((-60, 0, 2, '#b3b1d2'), (-30, -6, 6, '#a9a7cb'), (0, 26, -4, '#a7a5ca'), (30, 48, 5, '#b0aed0'), (52, 62, 12, '#aeacd0'), (66, 74, 1, '#a5a3c8'), (80, 92, 8, '#b1afd1'), (96, 130, 3, '#a7a5ca'), (132, 150, 14, '#b3b1d2'), (150, 230, 4, '#a9a7cb')):
        v.box(a, b, -90, h, 90, 95, c, '#bdbbd9', '#9c9ac2')
    for x, h in ((20, 5), (57, 18), (59, 17), (86, 13), (141, 21)): v.line3([(x, 90, 0), (x, 90, h)], '#8a88b0', 2)
    v.poly(px([(1178, 297), (1215, 288), (1250, 292), (1215, 299)], 50), 50, '#6d7294')                                   # aircraft
    x, z = px([(1037, 160)], 42)[0]; r = 146 / 1672 * WIDE * .8276 * (16 + 42) / 16 * 1672 / 941 / (WIDE / HIGH)
    v.poly([(x + r * math.cos(a * .1), z + r * math.sin(a * .1)) for a in range(63)], 42, (240, 180, 90, 215), '#ffdf9a', 2)
    v.d.line([v.p(x + 1.28 * r * math.cos(a * .1), 42, z + .33 * r * math.cos(a * .1) + .12 * r * math.sin(a * .1)) for a in range(64)], fill='white', width=3)
    for q in ([(945, 100), (1000, 98), (1000, 145), (945, 147)], [(1040, 150), (1070, 120), (1100, 90), (1100, 180), (1040, 180)], [(1022, 212), (1140, 222), (1090, 250), (1022, 246)]): v.poly([(x + (a - 1037) / 146 * r, z - (b - 160) / 146 * r) for a, b in q], 42, '#ffd98a', None)
    up = lambda a, b, t: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
    # left far tower
    L0, L1, R0, R1 = px([(368, 790), (540, 0), (945, 790), (770, 0)], 36); t = 1.45
    v.poly([L0, R0, up(R0, R1, t), up(L0, L1, t + .06)], 36, PALE)
    g = px([(850, 700), (898, 700), (770, 0), (715, 0)], 36); v.poly([g[0], g[1], up(g[1], g[2], 1.5), up(g[0], g[3], 1.52)], 36, GLASS)
    w = px([(535, 790), (608, 790), (517, 318), (480, 325)], 36); v.poly(w, 36, WHITE)
    for i in range(5): v.d.line([v.p(a, 36, b) for a, b in px([(625 + 24 * i, 545 + 9 * i), (640 + 18 * i, 400), (690 + 14 * i, 290), (752 + 3 * i, 222 + 14 * i)], 36)], fill=CYAN, width=2)
    # right far tower
    a = px([(1185, 790), (1395, 0), (1690, 790), (1640, 0)], 36); v.poly([a[0], a[2], up(a[2], a[3], 1.35), up(a[0], a[1], 1.42)], 36, PALE)
    g = px([(1366, 720), (1415, 720), (1560, 0), (1505, 0)], 36); v.poly([g[0], g[1], up(g[1], g[2], 1.4), up(g[0], g[3], 1.4)], 36, GLASS)
    for i in range(8): v.d.line([v.p(a, 36, b) for a, b in px([(1455, 495 - 9 * i), (1530, 440 - 13 * i), (1610, 320 + 10 * i - 140 * (i > 3))], 36)], fill=CYAN, width=1)
    # far tube
    (x0, z1), (x1, z0) = px([(525, 387), (1370, 464)], 31); v.box(x0, x1, z0, z1, 31, 34, (110, 190, 200, 150)); v.box(x0, x1, z0, z0 + .7, 31, 34, '#5a6a80')
    for i in range(11): v.line3([(x0 + (x1 - x0) * i / 10, 31, z0), (x0 + (x1 - x0) * i / 10, 31, z1)], '#3c4a60', 2)
    for i in (2, 5, 6.4, 8): v.line3([(x0 + (x1 - x0) * i / 11, 31, z0 + .8), (x0 + (x1 - x0) * i / 11, 31, z0 + 2.2)], '#26324a', 4)
    for q, c in (([(1460, 660), (1700, 660), (1700, 770), (1460, 770)], '#8b90b4'), ([(1490, 615), (1700, 615), (1700, 662), (1490, 662)], '#7e84aa'), ([(1553, 570), (1700, 570), (1700, 615), (1553, 615)], '#8b90b4')): v.poly(px(q, 30), 30, c)
    for a in (1580, 1597): v.poly(px([(a, 645), (a + 9, 645), (a + 9, 747), (a, 747)], 30), 30, CYAN, None)
CX, CY, CR = -5.3, 8.1, 13.1                         # the round canopy, and the glass lobby under it
def beam(v):                                           # from the mirror over the lamp to the globe; it dissolves on its way
    if v.cz < 14: return
    gx, gz = share(1037 / 1672, 160 / 941, 42); A = lambda t, s: (6 + (gx - 6) * t, 4 + 38 * t, 28.5 + (gz - 28.5) * t + s * (1.6 + 3.6 * t))
    for i in range(7): v.poly3([A(i / 10, -1), A((i + 1) / 10, -1), A((i + 1) / 10, 1), A(i / 10, 1)], (255, 206, 120, 120 - 16 * i), None)
def lobby(v):
    v.box(3, 7.6, 10, 40, 4.5, 8, '#2a3a52', side='#1d2838')                                                       # dark shaft of the lobby tower, behind the lamp
    for i in range(5): v.line3([(3.4 + i, 4.5, 10), (3.4 + i, 4.5, 40)], '#4b6584', 2)
    cyl = [q for q in v.ring(CX, CY, 0, 6.6, 1.0, 120)]
    lo = v.p; a = [q for q in cyl if q[1] <= CY + 1]; a.sort()
    v.d.polygon([lo(x, y, 0) for x, y, _ in a] + [lo(x, y, 8.8) for x, y, _ in a[::-1]], fill='#2b4458')
    for x, y, _ in a[::6]: v.line3([(x, y, 0), (x, y, 8.8)], '#16202e', 2)
    v.poly([(-.6, 0), (1.1, 0), (1.1, 3.9), (-.6, 3.9)], 2.2, '#b9a68c'); v.line3([(.25, 2.2, 0), (.25, 2.2, 3.9)], '#5b4f45', 2)
    if v.cz < 8.8:
        v.poly3(v.ring(CX, CY, 8.8, CR, -1.5), '#8d8790'); v.poly3(v.ring(CX, CY, 8.8, 7.9, -1.5), '#232b3a')
        q = [q for q in v.ring(CX, CY, 8.8, 9.3, -1.5, 180) if q[1] < CY and q[1] > -1.4]; q.sort(); v.d.line([v.p(*a) for a in q], fill=CYAN, width=5)
    rim = [q for q in v.ring(CX, CY, 0, CR, -1.5, 180) if q[1] <= (CY + 2 if v.cz < 10 else CY + 13) and q[0] > CX]
    rim.sort(key=lambda q: q[1]); v.d.polygon([v.p(x, y, 8.8) for x, y, _ in rim] + [v.p(x, y, 10) for x, y, _ in rim[::-1]], fill=WHITE, outline='#22283a')
    if v.cz > 10: v.poly3(v.ring(CX, CY, 10, CR, -1.5), '#e4deea')
def decks(v):
    v.box(-8, 17, -.95, 0, -1.5, 3.7, '#bdb6b8', '#d8d2d4'); v.box(19, 38, -.95, 0, -1.5, 3.7, '#454c60', '#d3cdd2')
    v.box(-8, 17, -20, -.95, -1.3, 0, '#474a5e'); v.box(17, 19, -20, -1, -1.2, 3, '#22384a'); v.box(19, 52, -20, -.95, -1.3, 0, '#343b50')
    for y in (.6, 2.6): v.line3([(16.8, y, -.45), (19.2, y, -.45)], '#2a3446', 5)
    for x in (9, 15.6, 22, 27): v.box(x - .2, x + .2, 0, .25, 3.2, 3.5, AMBER)
    e = v.ring(-.9, .8, .15, 4.6, -4.5); v.poly3([(x, .25 * (y - .8) - 1.4 if 0 else y * .55 - 1.6, z) for x, y, z in e], '#c9c2c8'); v.poly3([(-.9 + (x + .9) * .88, y * .47 - 1.6, z) for x, y, z in e], '#23404e')
def foot(v):                                           # the hall at the foot of the tower
    v.poly([(30, 0), (38, 0), (38, 11), (30, 7)], 9, '#c9a777'); v.box(31, 37, 0, 1.1, 6, 7, '#8a7a6c')
    v.poly([(28.6, 0), (30, 0), (30, 8), (28, 8)], 3.5, WHITE)
    for x in (34, 38): v.line3([(x, 2.2, 0), (x, 2.2, 14)], '#3a4a60', 4)
    v.box(28, 30, 5, 8, -1.5, 4, WHITE, under='#5a5560'); v.box(30, 34, 7, 8, -1.5, 9, '#d8d2d8', under='#5a5560'); v.line3([(28.2, -1.5, 5.3), (29.8, -1.5, 5.3)], CYAN, 4)
def bridge(v):
    for y0, y1, holes in ((GALZ - 1, GALZ, (16, 21)), (BACKZ - 2, BACKZ, (20, 25))):
        back = y1 == BACKZ; deep = 6.0 if back else 4.0; a, b = holes
        if back:                                       # glass of the gallery first, it stands behind
            v.poly([(8, GALZ), (34, GALZ), (34, 19.3), (8, 19.3)], 4.0, (150, 215, 225, 60), None)
            for x in range(9, 35, 4): v.line3([(x, 4, GALZ), (x, 3.9, GALZ + 4), (x, 3.2, GALZ + 5.4), (x, 1, GALZ + 6)], '#465672', 4)
            v.line3([(8, 4, GALZ + 1.1), (34, 4, GALZ + 1.1)], '#5b6c88', 2)
        lo = 2.6
        if back:                                       # the hull gets thinner to the back, so that the globe stays free over the gallery
            v.poly3([(8, lo, y0), (38, lo, y0), (38, deep, 19.3), (8, deep, 19.3)], '#565b74') if v.cz < y0 else None; v.box(8, 38, 19.3, y1, deep - .1, deep, SHADE); v.box(8, 38, y1 - .05, y1, lo, deep, SHADE, '#dcd6e0')
            if v.cz < y0: pass
        else:            v.box(8, 34, y0, y1, lo, deep, SHADE, '#dcd6e0', under='#565b74')
        for p0, p1 in ((8, a), (b, 38 if back else 34)): v.box(p0, p1, y0, y1, -1.5, lo, '#e6e0e6' if back else '#8f93ac', '#e6e1e8', under='#4a4f66')
        v.line3([(a, -1.5, y1), (a, lo, y1), (b, lo, y1), (b, -1.5, y1)], AMBER, 4)
    v.box(29, 29.3, BACKZ, BACKZ + 3, 3, 3.3, '#6a7490'); v.box(32.7, 33, BACKZ, BACKZ + 3, 3, 3.3, '#6a7490'); v.box(29, 33, BACKZ + 2.8, BACKZ + 3, -.8, 3.3, WHITE)
def lamp(v):                                           # the lamp of the globe, lift 2
    v.box(2, 8, 11, GALZ, -1.5, 4, '#d9d3dc', '#cfc9d6'); v.box(0, 4, GALZ, 40, -1.5, 4.5, '#b7b2c6', side='#2a3a52')
    v.poly([(4.2, GALZ), (7.8, GALZ), (7.8, 28), (4.2, 27)], 1.5, (255, 196, 96, 110), None)
    v.poly3([(4, .5, 26.4), (8, .5, 27.4), (8.4, 4.4, 31), (4.4, 4.4, 30)], '#f3e6cf', '#22283a', 3)
    for z in range(13, 27, 3): v.poly3([(6 + 2.3 * math.cos(a * .2), 1.2 + 1.6 * math.sin(a * .2), z) for a in range(32)], (255, 220, 140, 20), '#ffe3a3', 2)
def tower(v):
    v.poly([(39.5, 27), (56, 27), (58, 60), (46, 60)], 5, '#cbc6da')
    v.poly([(39, HALLZ), (47, HALLZ), (47, HALLZ + 6), (39, HALLZ + 6)], 8, '#e9d3b0'); v.poly3([(39, -1.5, HALLZ), (47, -1.5, HALLZ), (47, 8, HALLZ), (39, 8, HALLZ)], '#c9b9a8')
    v.poly([(43 + 2.2 * math.cos(a * .1), HALLZ + 3.4 + 2.2 * math.sin(a * .1)) for a in range(63)], 8, '#b9c6e4', '#4a4f66', 4)
    v.poly([(38, -4), (38, HALLZ), (48, HALLZ), (52, 16), (52, -20), (38, -20)], -1.4, '#ddd7e2')
    v.poly([(39.2, 0), (41, 0), (45, 20), (43, 20)], -1.42, GLASS)
    v.poly([(41.6, 15.1), (41.6, 14.5), (39.9, 14.5), (39.9, 14), (38.9, 14.8), (39.9, 15.6), (39.9, 15.1)], -1.44, CYAN) if ARROW else None
    for i in range(6): v.d.line([v.p(a, -1.43, b) for a, b in ((45.5, 6 + .5 * i), (48, 7.5 + .7 * i), (51, 12 + .55 * i))], fill=CYAN, width=3)
    v.poly([(38, HALLZ + 5), (39, HALLZ + 5), (39, HALLZ + 6), (47, HALLZ + 6), (47, HALLZ + 5), (48, HALLZ + 5), (51, 60), (44, 60)], -1.4, '#ddd7e2')
def ramp(v):
    v.poly3([(48, -1.5, HALLZ), (60, -1.5, 17), (60, 7, 17), (48, 7, HALLZ)], '#dfd9e0') if v.cz > 18 else v.poly3([(48, -1.5, HALLZ - 1.5), (60, -1.5, 15.2), (60, 7, 15.2), (48, 7, HALLZ - 1.5)], '#4a4f66')
    v.box(60, 62, 15.2, 17, -1.5, 7, WHITE, under='#4a4f66'); v.poly([(48, HALLZ), (60, 17), (60, 15.2), (48, HALLZ - 1.8)], -1.5, '#e6e0e6'); [v.poly3([(x, -.8, HALLZ - (x - 48) / 3), (x + 1, 2.2, HALLZ - (x - 47) / 3), (x, 5.2, HALLZ - (x - 48) / 3), (x + .8, 5.2, HALLZ - (x - 47.2) / 3), (x + 1.8, 2.2, HALLZ - (x - 46.2) / 3), (x + .8, -.8, HALLZ - (x - 47.2) / 3)], '#5a6078', None) for x in (50, 53, 56)]
    for x in range(49, 62, 3): z = max(17, HALLZ - (x - 48) / 3); v.box(x - .15, x + .15, z, z + .3, 6, 6.2, AMBER)
    v.poly([(52, 3), (52, 5), (60, 15.2), (61.5, 15.2)], 2.5, '#9094b0')
    v.poly([(52.5, HALLZ + .6), (57, HALLZ - .6), (60.5, HALLZ - 2), (57, HALLZ - 1.7), (53, HALLZ - .7)], 9, '#59627e')      # an aircraft beside the ramp
def rails(v):
    for y in (2.2, 3.4): v.line3([(66, y, -3.9), (67, y, -3.9), (70, y, -2.9), (95, y, -2.9)], '#9aa3c0', 2)
    for x in (71, 77.5, 84): v.box(x - .15, x + .15, -3, -2.75, 4.6, 4.9, AMBER)
def hangar(v):
    v.box(52, 67, -4.9, -4, -1.5, 12, '#2f374a', '#565c74'); v.box(70, 100, -3.9, -3, -1.5, 12, '#2f374a', '#565c74'); v.poly3([(67, -1.5, -4), (70, -1.5, -3), (70, 12, -3), (67, 12, -4)], '#565c74'); v.poly([(67, -4), (70, -3), (70, -3.9), (67, -4.9)], -1.5, '#2f374a'); v.box(52, 100, -30, -4.9, -1.4, 0, '#20283a')
    for x in (62, 66): v.line3([(x, 3.2, -4), (x, 3.2, 17)], '#3a4460', 6)
    for z in range(-4, 17, 3): v.line3([(62, 3.2, z), (66, 3.2, z + 3)], '#3a4460', 2)
    v.box(62, 66, 16.8, 17, -1.5, 3, '#e8e2ea') if LIFT3 else v.box(62, 66, -4, -3.8, -1.5, 3, '#e8e2ea')
    v.poly([(53.5, -2.6), (58, -1), (60.5, -2.4), (57, -3)], 3, '#7a819c'); v.box(54, 59, -1.2, -1, -1, 2, WHITE)
def deck3(v):                                          # the next white tower, and its deck over the way out
    v.poly([(90, 3), (112, 3), (104, 46), (98, 48)], 26, PALE); v.poly([(94, 3), (97, 3), (101.5, 47), (100, 47.4)], 26, GLASS)
    v.box(76, 110, 2, 3.4, 7, 22, '#cfc9d4', '#e2dce4', under='#3a4056'); v.box(78, 79.5, -4, 2, 9, 11, '#3a4460'); v.box(84, 85.5, -4, 2, 9, 11, '#3a4460')
    v.poly([(69, -3), (100, -3), (100, 2), (76, 2), (69, 0)], 14, '#39435a')
    for x in (75, 80.5, 86): v.box(x - .3, x + .3, -3, 2, 7.2, 13, '#4b566e'); v.poly([(x - .1, -2.4), (x + .1, -2.4), (x + .1, 1.4), (x - .1, 1.4)], 7.1, CYAN, None)
    for x in (77.8, 83.3): v.poly([(x - 1.9, -1.2), (x - .7, -.2), (x - .4, .8), (x + .4, .8), (x + .7, -.2), (x + 1.9, -1.2), (x + .6, -1.7), (x - .6, -1.7)], 9, '#cfd3e2'); v.poly([(x - .35, .1), (x + .35, .1), (x + .25, .55), (x - .25, .55)], 8.9, GLASS)
GALZ, BACKZ, HALLZ, LIFT3, ARROW = 12, 20, 21, 1, 1
def draw(v, x, h):
    far(v); beam(v)
    if v.cx < 75 or 1: deck3(v)
    lobby(v); decks(v); foot(v); hangar(v); tower(v); bridge(v); lamp(v); ramp(v); rails(v)
    v.box(87.75, 92.25, 1, 46, -1.8, 1.3, '#8d8a9a')
