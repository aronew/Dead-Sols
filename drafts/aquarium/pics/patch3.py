"""Second pass, mending after the first build."""
f = '/tmp/claude-0/s/214224207069/scratchpad/sw/aquarium/art/blender/aquarium.py'
s = open(f).read()


def sub(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:90])
    s = s.replace(a, b)


# the light over the grating: beams that go on as far as one sees, and a halo at their foot, instead of splinters
a, b = s.index('        with S.part(f"light through the grating {when}", sun=0, line=0, when=when) as p:'), s.index('    with S.part("open hatch of the grating", when=2) as p:')
s = s[:a] + '''        with S.part(f"light through the grating {when}", sun=0, line=0, when=when) as p:
            half = lambda r, y, mat: p.mark([(67.5 + r * math.cos(math.pi * i / 24), z + r * math.sin(math.pi * i / 24)) for i in range(25)], y, mat)
            fan = lambda u, h: (67.5 + (u - 67.5) * (1 + h / 12.0), z + h)      # it fans out, as it comes from below
            half(1.7, 2.46, "aquarium_ray")
            if open_:
                half(2.5, 2.50, "aquarium_glow"); half(1.7, 2.44, "hall_sun"); half(1.15, 1.30, "aquarium_ray")
                for u, v in ((65.20, 65.75), (66.36, 67.24), (67.72, 68.06), (68.62, 69.60)):
                    p.mark([fan(u, 0.0), fan(v, 0.0), fan(v, 11.5), fan(u, 11.5)], 2.54, "aquarium_ray")
''' + s[b:]
sub('''    a, b, c = 66.28, 68.72, 0.50 ''', '''    a, b, c = 66.28, 68.72, 0.38 ''')
sub('''            bar(u - 0.035, u + 0.035, 0.15, 1.39, "hall_gold", 0.06)
''', '''            bar(u - 0.045, u + 0.045, 0.15, 1.39, "deck", 0.06)
''')
sub('''(u, 0.62, z + 0.02)], 0.9)
''', '''(u, 0.5, z + 0.02)], 0.9)
''')

# the plate on the rock hangs on the lamp of the cove, which gets a second arm. Nothing stands before it any more, neither from the rock nor from the sand
a, b = s.index('def turning_point():'), s.index('# ================================================================== everything')
s = s[:a] + '''def turning_point():
    """Where the way up turns round: the lamp of the cove has a second arm over the edge of the rock, and under it hangs a lit plate.
    On the way back the same plate shows the way out."""
    x, y, z = 60.3, 4.25, 9.0
    with S.part("lamp on the rock") as p:
        p.tube([(x, y, 6.4), (x, y, z + 0.16)], 0.07, "deck", 8); p.box(x - 0.12, 63.45, y - 0.06, y + 0.06, z + 0.10, z + 0.20, "deck")
        p.box(60.72, 63.40, y - 0.32, y + 0.32, z - 0.02, z + 0.12, "hall_teal"); p.box(60.86, 63.26, y - 0.22, y + 0.22, z - 0.12, z - 0.02, "lamp")
    with S.part("lamp on the rock, light", sun=0, floor=1, line=0) as p:
        lit_floor(p, 62.4, 1.2, 5.0, 1.36, 1.7)
    with S.part("lamp on the rock, light in the air", sun=0, line=0) as p:
        shine(p, 62.4, y + 0.1, z - 0.12, 5.0, 2.2, 2.72)
    board_of_signs("sign on the rock", 60.68, 63.44, 7.30, 8.30, 4.0, (("2F", 62.68, 7.50, 0.60), ((62.0, 7.80), (61.34, 7.80))), (("EXIT", 62.56, 7.55, 0.50), ((61.74, 7.80), (61.36, 7.80))),
                   mat="vend_glow", ink="vend_b", hang=z - 0.02)


''' + s[b:]
sub('''([(64.02, 9.0), (64.36, 9.0), (64.10, 8.42)], [(64.40, 9.0), (64.72, 9.0), (64.62, 8.05)], [(64.74, 9.0), (64.98, 9.0), (64.93, 8.62)])''',
    '''([(64.02, 9.0), (64.36, 9.0), (64.10, 8.64)], [(64.40, 9.0), (64.72, 9.0), (64.62, 8.50)], [(64.74, 9.0), (64.98, 9.0), (64.93, 8.72)])''')
sub('''(65.0, 5.38), (64.86, 5.30), (64.66, 5.92), (64.50, 5.55), (64.30, 5.70), (64.12, 6.25), (64.0, 6.05)]''', '''(65.0, 5.34), (64.86, 5.28), (64.66, 5.74), (64.50, 5.46), (64.30, 5.58), (64.12, 6.02), (64.0, 5.86)]''')
sub('''[(64.60, 5.05), (64.72, 5.05), (64.70, 5.62), (64.62, 5.70)]''', '''[(64.60, 5.05), (64.71, 5.05), (64.69, 5.52), (64.63, 5.60)]''')
sub('''(65.0, 6.25), (64.80, 6.95), (64.62, 6.35), (64.40, 6.60), (64.22, 7.50), (64.0, 7.20)]''', '''(65.0, 5.85), (64.80, 6.40), (64.62, 5.95), (64.40, 6.15), (64.22, 6.85), (64.0, 6.60)]''')
sub('''[(64.70, 5.4), (64.86, 5.4), (64.84, 6.60), (64.76, 6.62)]''', '''[(64.72, 5.3), (64.86, 5.3), (64.84, 6.12), (64.77, 6.16)]''')

# arrows that go round a corner are drawn thinner, so that one sees the corner
sub('''                    turn_back(p, list(w), y, 0.15, ink)
''', '''                    turn_back(p, list(w), y, 0.15 if len(w) == 2 else 0.12, ink)
''')
sub('''((18.86, 3.44), (19.62, 3.44), (19.62, 3.68))''', '''((18.86, 3.47), (19.62, 3.47), (19.62, 3.79))''')
sub('''((16.95, 13.58), (16.2, 13.58), (16.2, 13.73))''', '''((16.95, 13.60), (16.2, 13.60), (16.2, 13.84))''')
sub('''((17.25, 21.28), (16.5, 21.28), (16.5, 21.12))''', '''((17.25, 21.26), (16.5, 21.26), (16.5, 21.03))''')
sub('''((55.95, 8.12), (56.62, 8.12), (56.62, 7.72), (56.45, 7.72))''', '''((55.95, 8.13), (56.62, 8.13), (56.62, 7.80), (56.44, 7.80))''')
open(f, 'w').write(s)
