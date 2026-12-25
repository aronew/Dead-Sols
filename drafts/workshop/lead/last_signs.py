"""The last small things the first-time players stumbled over (aquarium, theatre, palm house). Repeatable: does nothing where it is done already."""
import os, sys
SW = "/tmp/claude-0/s/214224207069/scratchpad/sw/"


def change(path, pairs):
    p = SW + path
    s = t = open(p, encoding="utf-8").read()
    for old, new in pairs:
        if new in s:
            continue
        assert s.count(old) == 1, (path, s.count(old), old[:80])
        s = s.replace(old, new)
    if s != t:
        q = p + ".new"
        open(q, "w", encoding="utf-8").write(s); os.replace(q, p)
    print(path, "changed" if s != t else "as it was")


A = "aquarium/art/blender/aquarium.py"
change(A, [
    # every sign that leads is one of the lit cream ones, also at night
    ('def board_of_signs(name, x0, x1, z0, z1, y, up=(), down=(), only=None, mat="hall_teal", hang=None, ink="hall_line"):',
     'def board_of_signs(name, x0, x1, z0, z1, y, up=(), down=(), only=None, mat="vend_glow", hang=None, ink="vend_b"):'),
    ('((11.08, 5.57, 0.72, -1), ((10.16, 5.92), (9.56, 5.92))), only=2, mat="vend_glow", ink="vend_b")',
     '((11.08, 5.57, 0.72, -1), ((10.16, 5.92), (9.56, 5.92))), only=2)\n'
     '    # beyond the open hatch, for those who go up: over there it goes on\n'
     '    with S.part("post beyond the hatch", when=1) as p:\n'
     '        x, y, z = 71.0, 2.3, 16\n'
     '        p.box(x - 0.07, x + 0.07, y + 0.16, y + 0.28, z, z + 3.35, "deck"); p.box(x - 0.24, x + 0.24, y + 0.02, y + 0.42, z, z + 0.14, "deck")\n'
     '    board_of_signs("sign beyond the hatch", 69.8, 72.2, 18.20, 19.18, 2.3, ((70.04, 18.33, 0.72, 1), ((70.96, 18.68), (71.56, 18.68))), (), only=1)'),
    # coming down one goes on underneath: an arrow straight down instead of a hook
    ('((55.95, 8.13), (56.62, 8.13), (56.62, 7.80), (56.44, 7.80))', '((56.30, 8.14), (56.30, 8.05), (56.30, 7.97))'),
    ('((61.74, 7.80), (61.36, 7.80))),\n                   mat="vend_glow", ink="vend_b", hang=z - 0.02)', '((61.74, 7.80), (61.36, 7.80))), hang=z - 0.02)'),
])
T = "theatre/art/blender/theatre.py"
change(T, [
    ('        s = 1 if way[-1][0] >= way[0][0] else -1\n',
     '        if way is None:                                                    # only a name: here it is\n'
     '            text(f"{name}, words {when}", what, x, z + 0.30, 0.56, y - 0.02, "neon_c", 0.145, when)\n'
     '            continue\n'
     '        s = 1 if way[-1][0] >= way[0][0] else -1\n'),
    ('        p.box(50.25, 54.9, 0.66, 0.78, 20.44, 20.54, "frame")\n', '        p.box(50.25, 53.7, 0.66, 0.78, 20.44, 20.54, "frame")\n'),
    ('    lit_sign("sign beyond the skylight", 52.55, 0.62, 19.30, 20.44, "FINALE", None, RIGHT, None, w=4.5, h=1.10)',
     '    lit_sign("sign beyond the skylight", 51.95, 0.62, 19.30, 20.44, "FINALE", None, None, None, w=3.3, h=1.10)      # no arrow: from the lighting bridge one sees it together with ACT 3, which points the other way'),
])
P = "palmhouse/art/blender/palmhouse.py"
change(P, [
    ('            p.stripes(x0, x1, z - .44, z - RIM - .02, F, RED, 3, .5)\n',
     '            p.stripes(x0, x1, z - .44, z - RIM - .02, F, RED, 3, .5)\n'
     '        s, foot = 1.07 / 6, .42 - RIM                                      # and where the gallery begins, over the bough. It climbs there\n'
     '        for x in (22.03 + 2 * i * s for i in range(3)):\n'
     '            p.mark([(u, at(LEFT, u) - d) for u, d in ((x, .44), (x + s, .44), (x + s + .5 * foot, RIM + .02), (x + .5 * foot, RIM + .02))], F, RED)\n'),
])
