import sys; sys.path.insert(0, 'pics')
from ed import Ed
a = Ed('pics/part1.py'); b = Ed('pics/part2.py')

# the left wall of the shaft comes to the front, as far as the picture is cut open
a.rep('''        p.extrude([[(4.4, LOW), (CY, LOW), (CY, DRUM), (4.4, DRUM)], arch(5.6, 8.6, *WIN, 1), arch(9.4, 12.4, *WIN, 1)], "yz", x0 - 0.7, x0, "cistern_wall", side="hall_post", back=False)''',
'''        p.extrude([[(F + 0.2, LOW), (CY, LOW), (CY, DRUM), (4.4, DRUM), (4.4, 0.05), (F + 0.2, 0.05)], arch(5.6, 8.6, *WIN, 1), arch(9.4, 12.4, *WIN, 1)], "yz", x0 - 0.7, x0, "cistern_wall", side="hall_post", back=False,
                  sides=["", "", "hall_post", "hall_post", "", "under"])''')
b.rep('''foundation("earth, left", STREET, -9, 14, -8, 5.5, 1.0)''', '''foundation("earth, left", STREET, -9, CX - RAD - 0.7, -8, 5.5, 1.0)''')
a.rep('''        p.poly([(*c, z0), (*e, z0), (*e, z1), (*c, z1)], mat); p.poly([(*c, z1), (*e, z1), (*b, z1), (*a, z1)], mat); p.poly([(*a, z0), (*b, z0), (*e, z0), (*c, z0)], mat)
    weld(p)''', '''        p.poly([(*c, z0), (*e, z0), (*e, z1), (*c, z1)], mat); p.poly([(*c, z1), (*e, z1), (*b, z1), (*a, z1)], mat); p.poly([(*a, z0), (*b, z0), (*e, z0), (*c, z0)], mat)
        if k == -1:
            p.poly([(*a, z0), (*c, z0), (*c, z1), (*a, z1)], mat)          # its end, where the picture is cut open
    weld(p)''')

# the heads of the near pillars in small steps, or the light on them has teeth
b.rep('''    prof = [(min(a, head), b) for a, b in prof]
    if not near:''', '''    if near:
        prof = prof[:4] + [(1.5 * k + 2.85 * k * t ** 2.6, -7.2 + 5.2 * t) for t in [i / 12 for i in range(1, 13)]]
    prof = [(min(a, head), b) for a, b in prof]
    if not near:''')
b.rep('''pillar(p, x, y, n=20 if i < 2 else 12, near=i < 2,''', '''pillar(p, x, y, n=(44, 30, 12)[min(i, 2)], near=i < 2,''')

# day from the shaft on the first pillar
b.rep('''            on_pillar(p, x, y, 1.54, -205, 25, flat(-8.35), flat(-8.0), "hall_line", 18)''', '''            on_pillar(p, x, y, 1.565, -205, 25, flat(-8.35), flat(-8.0), "hall_line", 18)
        on_pillar(p, 49, 4.5, 1.545, -210, -118, flat(-13.55), lambda t: -6.9 - 4.6 * t, "cistern_sun", 16)''')

# the scaffold is carried by brackets: no posts before her
b.rep('''        for x in (55.35, 58.0, 60.65):
            for y in (-0.55, 2.05):
                if x == 58.0 and y < 0:
                    continue
                p.box(x - 0.24, x + 0.24, y - 0.24, y + 0.24, LOW, WATER + 0.06, "frame"); p.tube([(x, y, LOW), (x, y, z - 0.1 if y < 0 else z + 1.25)], 0.055, "unit", 8)
        for y in (-0.55, 2.05):
            p.tube([(55.1, y, -13.0), (60.9, y, -13.0)], 0.045, "unit", 6)''', '''        for x in (55.35, 58.0, 60.65):                                     # the boards rest on brackets, so nothing stands before her
            p.box(x - 0.24, x + 0.24, 1.81, 2.29, LOW, WATER + 0.06, "frame"); p.tube([(x, 2.05, LOW), (x, 2.05, z + 1.25)], 0.055, "unit", 8)
            p.tube([(x, 2.05, z - 1.7), (x, -0.65, z - 0.46)], 0.05, "unit", 6); p.tube([(x, 2.05, z - 0.46), (x, -0.8, z - 0.46)], 0.05, "unit", 6)
        p.tube([(55.1, 2.05, -13.0), (60.9, 2.05, -13.0)], 0.045, "unit", 6)''')
b.rep('''((51.6, 3.1, LOW, 1), (55.1, 3.5, LOW, 1))''', '''((51.6, 3.1, LOW, 1), (54.35, 5.0, LOW, 1))''')
b.rep('''sag(p, (54.4, 3.3, -13.5), (55.0, 3.45, -12.2), 0.15, 0.9, 8)''', '''sag(p, (54.3, 3.9, -13.5), (54.35, 4.9, -12.4), 0.15, 0.9, 8)''')

# the drain of the gallery
b.rep('''def pipe_end():''', '''def rain_pipe():
    """The drain of the upper gallery. It is broken off half way down the pillar, and its water falls into the basin."""
    x, y, z = 25.12, 2.05, -8.1
    with S.part("rain pipe") as p:
        p.tube([(x, y, 0.1), (x, y, z)], 0.1, "hall_teal", 10)
        for h in (-0.55, -3.0, -5.5, z + 0.3):
            p.cyl((x, y, h - 0.07), (x, y, h + 0.07), 0.145, "frame", 10, cap="frame"); p.box(x, 25.6, y - 0.05, y + 0.05, h - 0.05, h + 0.05, "frame")
        S.spout(p, x, y, z, -1, "hall_teal")


def pipe_end():''')
b.rep('''gallery_lamps(); pipe_end();''', '''gallery_lamps(); rain_pipe(); pipe_end();''')

# light in the cabin of the hoist, and under its two lamps
b.rep('''    with S.part("lamps of the hoist", sun=0) as p:''', '''    with S.part("lift, light", lift=0) as p:
        lit_floor(p, m, 0.6, WATER, 1.36, 1.8)
    with S.part("lift, light in the air", lift=0) as p:
        clear(p, [(x0 + 0.24, WATER + 0.02), (x1 - 0.24, WATER + 0.02), (m + 0.34, WATER + 3.27), (m - 0.34, WATER + 3.27)], 2.3, "hall_cone")
    with S.part("lamps of the hoist, light in the air", sun=0) as p:
        for z, foot in ((-4.3, MID), (-12.0, WATER)):
            clear(p, [(m - 1.45, foot + 0.02), (m + 1.45, foot + 0.02), (m + 0.55, z - 0.01), (m - 0.55, z - 0.01)], HY - 0.05, "hall_cone")
    with S.part("lamps of the hoist", sun=0) as p:''')
a.save(); b.save()
c = Ed('pics/colours.py')
c.rep('''"cistern_glow": {"rain": PIL,''', '''"cistern_glow": {"rain": ["#98997c", "#666b57", "#494e42", "#151d1a"],''')
c.save()
