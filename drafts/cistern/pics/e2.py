import sys; sys.path.insert(0,'pics')
from ed import Ed
e=Ed('pics/part2.py'); rep=e.rep
# island nearer, one layer of light behind it and one before it
rep('IX, IY = 22.3, 6.3','IX, IY = 22.3, 5.7')
rep('clear(p, fall(0, 1, 4.0), 4.0, "cistern_beam")\n        clear(p, fall(0.16, 0.86, 5.6), 5.6, "cistern_beam")','clear(p, fall(0, 1, 8.6), 8.6, "cistern_beam")\n        clear(p, fall(0.16, 0.86, 4.2), 4.2, "cistern_beam")')
rep('p.mark(fall(a, b, 4.8), 4.8, "cistern_beam")','p.mark(fall(a, b, 8.3), 8.3, "cistern_beam")')
# glow on the pillars: strongest on the side of the lamp
e.cut('        glow = lambda t','    edges = [F, 9','''        glow = lambda t, h: -13.55 + h * math.sqrt(max(0.0, 1 - t * t))
        on_pillar(p, 58, 4.5, 1.525, -192, -84, flat(-13.55), lambda t: glow(t, 5.4), "cistern_glow", 16)
        on_pillar(p, 49, 4.5, 1.525, -96, 12, flat(-13.55), lambda t: glow(1 - t, 4.6), "cistern_glow", 16)
''')
rep('''                    pillar(p, x, y, n=20 if i < 2 else 12''','''                    if i in (1, 2, 3) and (x // 9 + i) % 2 == 0 and x > 10:       # small lamps far back, so one sees at night how far it goes on
                        z = -8.6
                        p.box(x - 0.35, x + 0.35, y - 1.75, y - 1.4, z, z + 0.2, "frame", bottom="lamp", front="lamp")
                        on_pillar(p, x, y, 1.53, -150, -30, lambda t: -13.5, lambda t: z - 0.05 - 4.9 * (2 * t - 1) ** 2, "cistern_glow", 10)
                    pillar(p, x, y, n=20 if i < 2 else 12''')
# left wall of the basin, right wall over the pipe
e.cut('# ================================================================== the pillar hall','def pillar(','''def side_walls():
    """The two straight pieces of the shaft wall: an old outlet and its lamp on the left, a lamp over the pipe on the right."""
    x0, x1 = CX - RAD, CX + RAD
    y, z = 6.4, -12.4
    with S.part("old outlet", sun=0) as p:
        p.cyl((x0 - 0.1, y, z), (x0 + 0.42, y, z), 1.12, "flange", 26, cap="frame"); p.cyl((x0 + 0.40, y, z), (x0 + 0.43, y, z), 0.93, "ink", 26, caps=True)
        for i in range(-2, 3):                                             # bars in front of it
            h = math.sqrt(0.93 ** 2 - (0.34 * i) ** 2)
            p.box(x0 + 0.43, x0 + 0.49, y + 0.34 * i - 0.035, y + 0.34 * i + 0.035, z - h, z + h, "flange", skip="ltb")
        q = [(y + 0.55, LOW), (y - 0.5, LOW), (y - 0.36, z - 1.0), (y + 0.36, z - 1.0)]
        p.poly([(x0 + 0.05, a, b) for a, b in q[::-1]], "cistern_moss_b")
    with S.part("lamps on the side walls", sun=0) as p:
        for x, s, u, top, foot, w in ((x0, 1, 6.4, -9.6, -14.9, 3.0), (x1, -1, 5.7, -2.4, -7.35, 2.5)):
            q = [(x + s * 0.034, a, b) for a, b in lamp_arch(u, foot, top, w)]
            p.poly(q if s > 0 else q[::-1], "cistern_lit")
            p.box(min(x, x + s * 0.4), max(x, x + s * 0.4), u - 0.5, u + 0.5, top + 0.02, top + 0.2, "frame", bottom="lamp", **({"right": "lamp"} if s > 0 else {"left": "lamp"}))


# ================================================================== the pillar hall
''')
rep('island(); beam()\n','island(); beam(); side_walls()\n')
# the pump room, warmer at night
rep('''    with S.part("round mouth") as p:''','''        for x, a, b in ((66.05, 65, MX - 3.36), (74.3, MX + 3.36, 75)):
            for z0, z1 in ((PUMPS, PUMPS + 0.95), (PUMPS + 1.25, -6.7)):
                q = cut(lamp_arch(x, PUMPS, -6.8, 2.4), a, b, z0, z1)
                if len(q) > 2:
                    p.mark(q, MY, "cistern_lit", 0.002)
    with S.part("round mouth") as p:''')
rep('''        lit_floor(p, 73.0, 2.4, PUMPS, 1.6, 2.2) if False else None
        lit_floor(p, 68.6, 1.6, PUMPS, 2.0, 1.9)''','''        lit_floor(p, 71.4, 1.4, PUMPS, 2.4, 2.0); lit_floor(p, 65.6, 1.4, 0, 2.2, 1.8, OUT)
    with S.part("lamps of the pump room, light in the air", sun=0) as p:
        for x in (67.2, 73.0):
            clear(p, [(x - 2.4, PUMPS), (x + 2.4, PUMPS), (x + 0.85, -7.2), (x - 0.85, -7.2)], 3.6, "hall_cone")''')
rep('''        lit_floor(p, 34.4, 0.6, 0, 2.2, 1.7, LOWER) if False else None
        lit_floor(p, 39.4, 0.7, SILL, 2.2, 1.9)''','''        lit_floor(p, 34.0, 0.7, 0, 2.2, 1.7, LOWER); lit_floor(p, 39.4, 0.7, SILL, 2.2, 1.9)
    with S.part("lamps over the threshold, light in the air", sun=0) as p:
        for x in (34.2, 39.2):
            clear(p, [(x - 2.3, at(LOWER, x) - 0.1), (x + 2.3, at(LOWER, x) - 0.1), (x + 0.8, -9.42), (x - 0.8, -9.42)], 1.6, "hall_cone")''')
# a lamp over the lower gallery, under the ramp
rep('''def pipe_end():''','''def gallery_lamps():
    with S.part("lamps under the ramp", sun=0) as p:
        for x in (32.2, 38.6):
            lamp(p, x, 2.7, -3.2 if x < 35 else -4.0, at(UPPER, min(x, 37.9)) - 1.3 if x < 38 else at(UPPER, 37.9) - 0.9, 1.7)
    with S.part("lamps under the ramp, light", sun=0, floor=1) as p:
        lit_floor(p, 32.6, 0.9, MID, 2.0, 1.8); lit_floor(p, 38.0, 0.9, MID, 1.9, 1.8)


def pipe_end():''')
rep('pipe_end(); hoist(); island()','gallery_lamps(); pipe_end(); hoist(); island()')
# a lamp in the street
rep('''    with S.part("fence of the works") as p:''','''    with S.part("street lamp") as p:
        x = 2.15
        p.box(x - 0.18, x + 0.18, 4.5, 4.86, 0.2, 0.62, "stone"); p.tube(bend([(x, 4.68, 0.5), (x, 4.68, 6.0), (x - 1.6, 4.68, 6.4)], 0.6), 0.085, "deck", 8); p.box(x - 2.2, x - 1.1, 4.48, 4.88, 6.34, 6.5, "deck", bottom="lamp"); p.box(x - 2.1, x - 1.2, 4.52, 4.84, 6.26, 6.34, "lamp")
    with S.part("street lamp, light", sun=0) as p:
        shine(p, 0.5, 4.68, 6.26, 0.2, 0.9, 5.0); lit_floor(p, 0.4, 2.0, 0, 2.7, 1.8)
    with S.part("fence of the works") as p:''')
e.save()
e=Ed('pics/part1.py'); rep=e.rep
rep('a, b = (24.6, 1.6, 7.7), (23.5, 1.9, 5.5)','a, b = (20.75, 1.6, 7.6), (21.75, 1.9, 5.5)')
rep('lamp(p, x, 2.2, 5.95, 7.0, 1.8)','lamp(p, x, 2.8, 5.95, 7.0, 1.8)'); rep('shine(p, x, 2.2, 5.84','shine(p, x, 2.8, 5.84')
e.save()
e=Ed('pics/part2.py'); rep=e.rep
rep('18.1, 2.55, 4.2','18.1, 2.2, 4.2'); rep('27.7, 2.55, 4.2','27.7, 2.2, 4.2')
e.save()
