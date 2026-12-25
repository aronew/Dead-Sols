"""The lower hatch, second go. Exact replacements in ferry.py and plan.py; every old text has to be there exactly once."""
R = '/tmp/claude-0/s/214224207069/scratchpad/sw/ferry/'
s = open(R + 'ferry_before5.py').read()

def put(old, new, n=1):
    global s
    assert s.count(old) == n, (s.count(old), old[:120])
    s = s.replace(old, new)

# ---------------------------------------------------------------- numbers
put('''F, CUT, BACK = -1.5, 3.0, 9.0                                              # the front of all floors, how deep the lower hatch is, the far side of the ship
''', '''F, CUT, BACK = -1.5, 3.0, 9.0                                              # the front of all floors, how deep the sun falls in through a hatch, the far side of the ship
LOW0, LOW1 = 37.0, 42.0                                                    # the hatch in the passenger deck, 5 cells. It goes right through to the side of the ship: a walkway
                                                                           # behind it looked like the floor that joins both halves, and one ran into the hole
''')
put('CAR_RIBS = (18.6, 22.0, 25.4, 28.8, 38.0, 41.4, 44.8, 48.2, 51.6, 55.0, 58.4)\nTOP_RIBS = (31.0, 37.2, 40.6, 44.0, 49.6, 53.4, 57.2)\n',
    'CAR_RIBS = (18.6, 22.0, 25.4, 28.8, 44.8, 48.2, 51.6, 55.0, 58.4)\nTOP_RIBS = (31.0, 37.2, 40.6, 44.0, 49.6, 53.4, 57.2)\nWELL_RIBS = (37.2, 40.6)                                                   # behind the lower hatch they run from the car deck to the boat deck in one piece\n')

# ---------------------------------------------------------------- the decks
put('''    with S.part("passenger deck, lounge", floor=1) as p:                   # hall and lounge are one floor, with the hatch cut out of it
        plate_deck(p, [(door, F, "lip"), (37, F, "gap"), (37, CUT, "face"), (43, CUT, "gap"), (43, F, "lip"), (61, F, "rim"), (61, BACK + 0.2, ""), (door, BACK + 0.2, "")], LOUNGE, "wood")
''', '''    with S.part("passenger deck, lounge", floor=1) as p:                   # hall and lounge are one floor, with the hatch between them
        plate_deck(p, [(door, F, "lip"), (LOW0, F, "gap"), (LOW0, BACK + 0.2, ""), (door, BACK + 0.2, "")], LOUNGE, "wood")
        plate_deck(p, [(LOW1, F, "lip"), (61, F, "rim"), (61, BACK + 0.2, ""), (LOW1, BACK + 0.2, "gap")], LOUNGE, "wood")
''')
put('''        edge_line(p, [(44.8, LOUNGE), (60.96, LOUNGE)]); rim_bars(p, 35.35, 36.85, LOUNGE); rim_bars(p, 43.06, 44.56, LOUNGE); seams(p, 43, 61, 6.45, 6.86, F, 4.4)
        for y in (0.2, 1.7, 3.2, 4.7, 6.2, 7.7):
            for a, b in ((door + 0.1, 36.6), (43.4, 60.8)) if y < CUT else ((door + 0.1, 60.8),):
                p.wire([(a, y, LOUNGE + 0.004), (b, y, LOUNGE + 0.004)], 0.28)
        p.stripes(37.0, 42.86, 6.56, 6.92, CUT, "hazard", 8, 0.5)
''', '''        edge_line(p, [(LOW1 + 1.8, LOUNGE), (60.96, LOUNGE)]); rim_bars(p, LOW0 - 1.65, LOW0 - 0.15, LOUNGE); rim_bars(p, LOW1 + 0.06, LOW1 + 1.56, LOUNGE); seams(p, LOW1, 61, 6.45, 6.86, F, 4.4)
        for y in (0.2, 1.7, 3.2, 4.7, 6.2, 7.7):
            for a, b in ((door + 0.1, LOW0 - 0.4), (46.1 if y < 1.5 else LOW1 + 0.4, 60.8)):
                p.wire([(a, y, LOUNGE + 0.004), (b, y, LOUNGE + 0.004)], 0.28)
''')
put('(37.0, CUT, LOUNGE, 1), (43.0, CUT, LOUNGE, -1), (GAP0,', '(LOW0, BACK, LOUNGE, 1), (LOW1, BACK, LOUNGE, -1), (GAP0,')
put('''        p.poly([(GAP0, CUT, 14.42), (GAP1, CUT, 14.42), (GAP1, WELL, 14.42), (GAP0, WELL, 14.42)], "hall_dark")
''', '''        p.poly([(GAP0, CUT, 14.42), (GAP1, CUT, 14.42), (GAP1, WELL, 14.42), (GAP0, WELL, 14.42)], "hall_dark")
        p.poly([(LOW0, CUT, 6.42), (LOW1, CUT, 6.42), (LOW1, BACK, 6.42), (LOW0, BACK, 6.42)], "hall_dark")
''')
put('''    ceiling("under the passenger deck, aft", 16.0, 36.9, 6.0, [x for x in CAR_RIBS if x < 37]); ceiling("under the passenger deck, forward", 43.1, 60.9, 6.0, [x for x in CAR_RIBS if 43.2 < x < 61])
    ceiling("under the passenger deck, middle", 36.9, 43.1, 6.0, (38.0, 41.4), CUT + 0.1)
''', '''    ceiling("under the passenger deck, aft", 16.0, LOW0 - 0.1, 6.0, [x for x in CAR_RIBS if x < LOW0]); ceiling("under the passenger deck, forward", LOW1 + 0.1, 60.9, 6.0, [x for x in CAR_RIBS if LOW1 < x < 61])
''')

# ---------------------------------------------------------------- the red line stops at the hatch on both sides
put('''        p.mark(rect(36.0, 58.0, high - w / 2, high + w / 2), y, "hall_red", 0.012)
''', '''        for a, b in ((36.0, LOW0 - 0.05), (LOW1 + 0.05, 58.0)):            # it stops at the hatch: whatever lies level behind the hole looks like something to walk on
            p.mark(rect(a, b, high - w / 2, high + w / 2), y, "hall_red", 0.012)
''')
put('(62.2, high, 180), (43.6, high, 180), (37.3, high, 180)) if s > 0 else ((62.2, high, 180), (43.6, high, 180), (37.3, high, 0))', '(62.2, high, 180), (49.0, high, 180), (36.2, high, 180)) if s > 0 else ((62.2, high, 180), (49.0, high, 180), (36.2, high, 0))')

# ---------------------------------------------------------------- the far side
put('''        p.extrude([[(30.5, LOUNGE), (61, LOUNGE), (61, 6.0), (BOW, 6.0), (BOW, 14.0), (30.5, 14.0)]] + holes, "xz", y, y + 0.25, "ferry_cream", side="ring_side")
        p.box(30.5, 61.0, y - 0.05, y, LOUNGE, 7.72, "wood_dark", skip="kb"); p.box(30.5, 61.0, y - 0.09, y, 7.72, 7.80, "wood_lip", skip="k")
        for i in range(27):
            x = 31.2 + 1.12 * i
            p.wire([(x, y - 0.055, LOUNGE), (x, y - 0.055, 7.72)], 0.35)
        for x, h in ((39.4, 1.4), (45.2, 0.7),''', '''        a, b = LOW0 - 0.05, LOW1 + 0.05
        p.extrude([[(30.5, LOUNGE), (a, LOUNGE), (a, 6.0), (b, 6.0), (b, LOUNGE), (61, LOUNGE), (61, 6.0), (BOW, 6.0), (BOW, 14.0), (30.5, 14.0)]] + holes, "xz", y, y + 0.25, "ferry_cream", side="ring_side")
        for u, v in ((30.5, a), (b, 61.0)):
            p.box(u, v, y - 0.05, y, LOUNGE, 7.72, "wood_dark", skip="kb"); p.box(u, v, y - 0.09, y, 7.72, 7.80, "wood_lip", skip="k")
        for i in range(27):
            x = 31.2 + 1.12 * i
            if not a - 0.05 < x < b + 0.05:
                p.wire([(x, y - 0.055, LOUNGE), (x, y - 0.055, 7.72)], 0.35)
        for x, h in ((45.2, 0.7),''')
put('''    with S.part("round windows") as p:
''', '''    with S.part("lining of the lower hatch", sun=0) as p:                  # behind the hatch the side of the ship goes down from deck to deck, darker than the walls beside it
        p.mark(rect(LOW0 - 0.05, LOW1 + 0.05, 6.0, 14.0), y, "hall_teal", 0.005); p.box(LOW0 - 0.05, LOW1 + 0.05, y - 0.10, y, 5.90, 6.10, "hall_dark", skip="k")
    with S.part("round windows") as p:
''')
put('''    ribs("ribs of the lounge", [x for x in TOP_RIBS if x != 44.0], 7.8, 14.0, mat="hall_post");''', '''    ribs("ribs behind the lower hatch", WELL_RIBS, CAR, 14.0)
    ribs("ribs of the lounge", [x for x in TOP_RIBS if x != 44.0 and x not in WELL_RIBS], 7.8, 14.0, mat="hall_post");''')
put('''        slanted(p, 36.0, 1.6, y, 36.2, 45.7, 0.66, 5.9)
''', '''        slanted(p, 32.6, 2.9, y, 36.2, 45.7, 0.66, 5.9)
''')
put('''        slanted(p, 38.0, 2.6, y, 36.2, 45.9, 7.8, 13.6); slanted(p, 41.6, 0.6, y, 36.2, 45.9, 7.8, 13.6)
''', '''        slanted(p, 38.0 - SUN * 1.65, 2.6, y, LOW0 - 0.05, 45.9, 6.15, 13.6); slanted(p, 41.6 - SUN * 1.65, 0.6, y, LOW0 - 0.05, 45.9, 6.15, 13.6)
''')

# ---------------------------------------------------------------- mail, net, hook
put('''    """Mail, right under the hatches: a low crate in the lane, a heap behind it, and a full net on the hook of the crane."""
''', '''    """Mail, right under the hatches: a low crate in the lane and a heap behind it. In the turned room, where the way goes down here, a full net hangs
    on the hook of the crane. In the normal room there is no net: whoever had fallen took it for the way back up, and nothing holds her there. The hook
    is drawn up under the tip of the crane."""
''')
a = s.index('    with S.part("net on the hook") as p:\n'); b = s.index('def sack(p, x, y, z, k, r):')
s = s[:a] + '''    x, y, h = 41.6, 2.2, 1.60                                              # the net: its middle, and its lowest point
    top = h + 3.95                                                         # the wheel of the block
    with S.part("net on the hook", when=2, cast=0) as p:
        r = random.Random(3)
        for u, v, d, k in ((-0.05, 0.95, 0.30, 1.35), (-0.62, 0.45, 0.14, 1.30), (0.66, 0.50, 0.14, 1.30), (0.02, 0.0, 0.0, 1.45)):
            sack(p, x + u, y + d, h + v, k, r)
        for i, u in enumerate((-1.36, -0.98, -0.52, 0.0, 0.52, 0.98, 1.36)):                                                 # thin ropes that meet at the hook
            foot = -0.02 + 0.30 * (abs(u) / 1.36) ** 2
            p.wire([(x + u * 0.72, y - 0.62, h + foot), (x + u * 0.96, y - 0.64, h + 0.45), (x + u, y - 0.62, h + 0.95), (x + u * 0.78, y - 0.55, h + 1.65), (x + u * 0.36, y - 0.40, h + 2.35), (x, y - 0.1, top - 1.0)], 1.0)
        for v, w in ((0.32, 1.24), (0.78, 1.36), (1.24, 1.24), (1.70, 1.0)):
            p.wire([(x + w * (i / 6 - 1), y - 0.63, h + v - 0.10 * (1 - (i / 6 - 1) ** 2)) for i in range(13)], 0.8)
        hook(p, x, y, top)
    with S.part("lamp on the hook", when=2, cast=0) as p:                  # two spots on a bar across the block: the net hangs in their light
        p.box(x - 0.86, x + 0.86, y - 0.06, y + 0.06, top - 0.04, top + 0.06, "frame")
        for u in (-0.78, 0.78):
            p.extrude([(x + u - 0.25, top - 0.41), (x + u + 0.25, top - 0.41), (x + u + 0.13, top - 0.04), (x + u - 0.13, top - 0.04)], "xz", y - 0.22, y + 0.22, "hall_cab"); p.box(x + u - 0.20, x + u + 0.20, y - 0.18, y + 0.18, top - 0.48, top - 0.41, "lamp")
    with S.part("lamp on the hook, light in the air", when=2, sun=0) as p:
        shine(p, x, 3.02, top - 0.45, CAR, 1.9, 5.0)
    with S.part("light on the crate", sun=0, floor=1) as p:                # from the spots on the hook, in the normal room from the lamp at the rim of the hatch
        lit_floor(p, 41.5, -0.05, 0.0, 1.42, 1.22)
    with S.part("ropes through the hatches", when=2) as p:                 # both hatches lie over each other only between x 41 and 42
        for s in (-0.12, 0.12):
            p.cyl((x + s, y, top + 0.15), (41.9 + s, y, 24.35), 0.035, "frame", 6)
    with S.part("hook of the crane, drawn up", when=1, cast=0) as p:
        hook(p, 42.13, y, 23.25); p.wire([(42.13, y, 23.55), (42.13, y, 24.3)], 0.9)


def hook(p, x, y, z):
    """The block of the crane and its hook. z: the middle of the wheel."""
    p.tube([(x, y, z - 0.30), (x + 0.02, y, z - 0.63), (x + 0.2, y, z - 0.83), (x, y, z - 1.03), (x - 0.18, y, z - 0.89)], 0.07, "frame", 6)
    p.extrude(circle(x, z, 0.34, 18), "xz", y - 0.16, y + 0.16, "hall_cab"); p.mark(circle(x, z, 0.12, 12), y - 0.16, "frame")


''' + s[b:]

# ---------------------------------------------------------------- lamps and light of the car deck
put('''    with S.part("lamps of the car deck", sun=0) as p:
''', '''    with S.part("lamps of the car deck", sun=0, cast=0) as p:              # no shadow: the sun that falls in through the hatch would throw a dish on the red trunk
''')
put('for x in (18.2, 25.4, 37.2, 49.8, 57.6):', 'for x in (18.2, 25.4, 36.2, 49.8, 57.6):')
put('((18.2, CAR), (25.4, CAR), (37.2, CAR), (49.8, 0.27), (57.6, 2.0))', '((18.2, CAR), (25.4, CAR), (36.2, CAR), (49.8, 0.27), (57.6, 2.0))')
put('        for x in (18.2, 37.2):\n', '        for x in (18.2, 36.2):\n')
put('''        p.poly([(37.9, F + 0.2, CAR + 0.014), (41.0, F + 0.2, CAR + 0.014), (42.2, 3.0, CAR + 0.014), (39.1, 3.0, CAR + 0.014)], "ferry_shaft")
    with S.part("light through the hatches", sun=0) as p:
        for (a, b), y in (((40.1, 43.2), 2.7), ((40.5, 41.4), 0.4)):
            q = cut([(a - 2.4, CAR), (b - 2.4, CAR), (b + SUN * 4.0, 7.0), (a + SUN * 4.0, 7.0)], 37.0, 43.0, CAR, 6.98)
            p.mark(q, y, "ferry_shaft")
''', '''        p.poly([(31.3, 1.0, CAR + 0.014), (34.4, 1.0, CAR + 0.014), (35.4, 4.2, CAR + 0.014), (32.3, 4.2, CAR + 0.014)], "ferry_shaft")
    with S.part("lamp at the rim of the hatch", when=1, sun=0, cast=0) as p:                                                  # in the turned room the lamps on the hook do its work
        dish(p, 42.9, 1.9, 4.75, 6.0)
    with S.part("lamp at the rim of the hatch, light", when=1, sun=0) as p:
        shine(p, 42.9, 1.9, 4.68, CAR)
    with S.part("light through the hatches", sun=0) as p:                  # it comes in between the two rims, slanted like all light here
        for a, b in ((38.0, 41.0), (41.3, 41.7)):
            p.mark([(a - SUN * 8, CAR), (b - SUN * 8, CAR), (b, 7.0), (a, 7.0)], 2.7, "ferry_shaft")
''')

# ---------------------------------------------------------------- the lounge
a = s.index('    with S.part("folded cover of the hatch", floor=1) as p:\n'); b = s.index('    with S.part("tatami", floor=1) as p:')
s = s[:a] + s[b:]
put('''    with S.part("rails of the hatch below") as p:
        ship_rail(p, 37.0, 43.0, CUT + 0.12, z)
''', '')
put('''        for a, b in ((41.3, 43.8), (44.2, 44.6)):                         # it comes in between the two rims and goes on to the floor
''', '''        for a, b in ((41.05, 41.35), (41.7, 43.85)):                       # it comes in between the two rims and goes on to the floor beyond the lower hatch
''')
put('    vending(); deckhouse()\n', '    ramp(); vending(); boards_below(); deckhouse()\n')
put('''def globe(p, x, y, z, hang, r=0.36):
''', '''def ramp():
    """The cover of the lower hatch lies at its rim as a ramp, h 7 to 8: one runs up it and jumps from its upper end. Yellow chevrons and an arrow point to
    the hatch: across it in the normal room, into it in the turned one."""
    z, y0, ya, yb, foot = LOUNGE, F + 0.2, F + 0.2 + RIM, 1.5, 45.64       # the grid's ramp ends at 46; the last bit of it would lie in the deck
    ym, up = (ya + yb) / 2, lambda x: min(z + 1.0, z + (46.0 - x) / 3)
    low = lambda x: z - 0.12 * max(0.0, 1 - (x - LOW1) / 0.36)             # the rim of the deck below it is bevelled
    with S.part("ramp at the hatch", floor=1) as p:
        pool = {}

        def at_(*q):
            k = tuple(round(u, 4) for u in q)
            if k not in pool:
                pool[k] = p.pts([q])[0]
            return pool[k]

        def quad(mat, *q):
            i = [at_(*k) for k in q]
            i = [k for n, k in enumerate(i) if k != i[n - 1]]
            if len(i) > 2:
                p.face(i, mat)
        lines, mats = [(43.0, 43.0)], ["deck"]                             # chevrons: at the sides, in the middle. They are pieces of the plate, not paint on it
        for c in (43.30, 44.02, 44.74):
            lines += [(c + 0.42, c), (c + 0.70, c + 0.28)]; mats += ["hall_cab", "deck"]
        lines.append((foot, foot))
        quad("deck", (LOW1 + RIM, ya, z + 1), (43.0, ya, z + 1), (43.0, ym, z + 1), (43.0, yb, z + 1), (LOW1 + RIM, yb, z + 1))
        for (a, am), (b, bm), m in zip(lines, lines[1:], mats):
            quad(m, (a, ya, up(a)), (b, ya, up(b)), (bm, ym, up(bm)), (am, ym, up(am))); quad(m, (am, ym, up(am)), (bm, ym, up(bm)), (b, yb, up(b)), (a, yb, up(a)))
        side = [LOW1, LOW1 + 0.36] + [a for a, _ in lines]
        for a, b in zip(side, side[1:]):                                   # the pale lip along the front, and the front below it
            c = max(a, LOW1 + RIM)
            quad("deck_lip", (a, y0, up(a) - RIM), (b, y0, up(b) - RIM), (b, ya, up(b)), (c, ya, up(c)))
            quad("hall_teal", (a, y0, low(a)), (b, y0, low(b)), (b, y0, up(b) - RIM), (a, y0, up(a) - RIM))
        quad("deck_lip", (LOW1, yb, z + 1 - RIM), (LOW1, y0, z + 1 - RIM), (LOW1 + RIM, ya, z + 1), (LOW1 + RIM, yb, z + 1))
        quad("hall_teal", (LOW1, yb, low(LOW1)), (LOW1, y0, low(LOW1)), (LOW1, y0, z + 1 - RIM), (LOW1, yb, z + 1 - RIM))
        quad("deck_lip", (foot, y0, z), (foot, yb, z), (foot, yb, up(foot)), (foot, ya, up(foot)))
    with S.part("ramp at the hatch, its arrow") as p:                      # not in the part one walks on: there thin things shine through each other
        arrow_on(p, 43.04, z + 0.43, 0.60, y0, 180)


def globe(p, x, y, z, hang, r=0.36):
''')
put('''    """Between the lounge and the door: two machines, a bin, and the trunk of the funnel."""
''', '''    """Two machines and a bin on the near side of the lower hatch, never behind it. The lamp beyond it lights the place where she lands; in the turned room it
    is not there, for then one is meant to go down, and the light is over the hole (boards_below)."""
''')
a = s.index('        shadow(p, 37.9, 40.9, 4.9, 6.4, z)\n'); b = s.index('    plate("sign over the hatch", 46.9')
s = s[:a] + '''        shadow(p, 42.95, 45.95, 4.9, 6.4, z)
        drinks(p, 43.15, 5.4, 6.3, z, "stripe", "vend_a"); drinks(p, 44.55, 5.4, 6.3, z)
        p.cyl((46.25, 5.9, z), (46.25, 5.9, z + 0.8), 0.25, "unit", 16); p.cyl((46.25, 5.9, z + 0.8), (46.25, 5.9, z + 0.87), 0.27, "frame", 16)
    with S.part("machines, light", sun=0, floor=1) as p:
        lit_floor(p, 44.45, 4.4, z, 2.0, 0.9)
    with S.part("lamp beyond the lower hatch", when=1, sun=0, cast=0) as p:
        dish(p, 35.2, 1.9, 12.5, 14.0)
    with S.part("lamp beyond the lower hatch, light", when=1, sun=0) as p:
        p.mark([(32.7, z), (LOW0 - 0.05, z), (35.55, 12.42), (34.85, 12.42)], 1.9, "hall_cone")
    with S.part("lamp beyond the lower hatch, on the floor", when=1, sun=0, floor=1) as p:
        p.poly([(min(LOW0 - 0.02, 34.7 + 2.6 * math.cos(math.tau * i / 28)), 1.2 + 1.9 * math.sin(math.tau * i / 28), z + 0.014) for i in range(28)], "hall_pool")
''' + s[b:]

# ---------------------------------------------------------------- the light of the crane goes on down through the lower hatch
put('''        p.mark(cut([(40.4, LOUNGE), (45.4, LOUNGE), (41.78, 22.33), (41.18, 22.33)], GAP0 + 0.02, GAP1 - 0.02, LOUNGE, 22.33), 2.6, "hall_cone")
''', '''        q = cut([(40.4, LOUNGE), (45.4, LOUNGE), (41.78, 22.33), (41.18, 22.33)], GAP0 + 0.02, GAP1 - 0.02, LOUNGE, 22.33)
        i = min(range(len(q)), key=lambda k: q[k][0] + q[k][1])            # its lower left corner hangs over the lower hatch: there the light goes on down to the car deck
        p.mark(q[:i] + [(GAP0 + 0.02, CAR), (LOW1 - 0.02, CAR), (LOW1 - 0.02, LOUNGE)] + q[i + 1:], 2.6, "hall_cone")
''')
put('''    """The deck crane stands on the house of its machine. Its cable hangs down through both hatches."""
''', '''    """The deck crane stands on the house of its machine. In the turned room its ropes hang down through both hatches."""
''')

# ---------------------------------------------------------------- the signs: one frame for all of them
a = s.index('def boards():\n'); b = s.index('def boat(p, x0, x1, yc, half, keel, top, n=14, m=8):')
s = s[:a] + '''def panel(p, x, y, low, high, w=1.25):
    """The frame of the signs at the hatches, w is half its width: pale, red at the top and at the bottom, with its own lamp on two arms."""
    k = w / 1.25
    p.box(x - w, x + w, y, y + 0.16, low, high, "hall_cream", left="ferry_red", right="ferry_red"); p.box(x - w - 0.07, x + w + 0.07, y - 0.03, y + 0.19, high, high + 0.12, "frame")
    for a, b in ((low, low + 0.28 * k), (high - 0.28 * k, high)):
        p.mark(rect(x - w, x + w, a, b), y, "ferry_red")
    for u in (-0.75 * k, 0.75 * k):
        p.box(x + u - 0.03, x + u + 0.03, y - 0.5, y, high + 0.06, high + 0.12, "frame")
    p.box(x - 0.95 * k, x + 0.95 * k, y - 0.60, y - 0.44, high + 0.04, high + 0.16, "frame", bottom="lamp", front="lamp")


def panel_lit(name, when, x, y, low, high, w=1.25):
    k = w / 1.25
    with S.part(f"{name}, lit", when=when, sun=0, cast=0) as p:
        p.mark(rect(x - w, x + w, low + 0.28 * k, high - 0.28 * k), y, "hall_pool", 0.010)


def panel_down(name, x, y, low):
    """What stands on the signs of the turned room: C, and straight down."""
    with S.part(f"{name}, down", when=2, sun=0, cast=0) as p:
        arrow_on(p, x - 0.45, low + 1.57, 1.08, y - 0.012, 270, "ferry_name")
    with S.part(f"{name}, what", when=2, reads=1, sun=0, cast=0) as p:
        letters(p, "C", [x + 0.68], low + 1.08, 1.0, y - 0.012, "ferry_name", 0.18)


def boards():
    """The sign at the open hatch, one frame and two places. For those who come up it stands beyond the gap, at the height of their eyes: a running
    figure and an arrow onwards. In the turned room, where one is meant to leap, it hangs in a yellow frame right over the gap: C, and straight down."""
    z = BOAT
    x, y, low, high = 46.4, 3.6, z + 0.70, z + 3.85
    with S.part("sign beyond the gap", when=1, sun=0, cast=0) as p:        # it throws no shadow: that would fall on the wall of the lounge, through the hatch
        for u in (x - 0.9, x + 0.9):
            p.box(u - 0.07, u + 0.07, y + 0.19, y + 0.32, z, high, "frame")
        panel(p, x, y, low, high)
    panel_lit("sign beyond the gap", 1, x, y, low, high)
    with S.part("sign beyond the gap, onwards", when=1, sun=0, cast=0) as p:
        arrow_on(p, x, low + 0.80, 0.86, y - 0.012, 0, "ferry_name"); runner(p, x - 0.62, low + 1.40, 1.36, y - 0.012, "ferry_name")

    x, y, low, high = 43.0, 1.88, z + 1.55, z + 4.70
    with S.part("sign over the gap", when=2, sun=0, cast=0) as p:
        for u, foot in ((GAP0 - 0.34, z + 3.0), (GAP1 + 0.10, z)):         # one post stands on the house of the crane, one on the deck
            p.box(u, u + 0.24, y, y + 0.22, foot, z + 5.0, "hall_cab"); p.box(u - 0.10, u + 0.34, y - 0.08, y + 0.30, foot, foot + 0.12, "ferry_steel")
        p.box(GAP0 - 0.46, GAP1 + 0.46, y, y + 0.22, z + 5.0, z + 5.28, "hall_cab")
        for u in (x - 0.8, x + 0.8):
            p.box(u - 0.04, u + 0.04, y + 0.06, y + 0.14, high, z + 5.0, "frame")
        panel(p, x, y, low, high)
    panel_lit("sign over the gap", 2, x, y, low, high); panel_down("sign over the gap", x, y, low)


def boards_below():
    """The same two signs at the lower hatch: for those who come from the bow the running figure beyond the hole, somewhat smaller, and in the turned room
    C and straight down over the hole itself, with a lamp that shines through it."""
    z = LOUNGE
    x, y, low, high, w = 35.75, 3.6, z + 0.85, z + 3.45, 1.0
    with S.part("sign beyond the lower hatch", when=1, sun=0, cast=0) as p:
        for u in (x - 0.72, x + 0.72):
            p.box(u - 0.06, u + 0.06, y + 0.19, y + 0.30, z, high, "frame")
        panel(p, x, y, low, high, w)
    panel_lit("sign beyond the lower hatch", 1, x, y, low, high, w)
    with S.part("sign beyond the lower hatch, onwards", when=1, sun=0, cast=0) as p:
        arrow_on(p, x, low + 0.70, 0.69, y - 0.012, 180, "ferry_name"); runner(p, x + 0.50, low + 1.17, 1.10, y - 0.012, "ferry_name", -1)

    x, y, low, high = 39.5, 1.88, z + 1.75, z + 4.90
    with S.part("sign over the lower hatch", when=2, sun=0, cast=0) as p:
        for u in (x - 0.8, x + 0.8):
            p.box(u - 0.04, u + 0.04, y + 0.06, y + 0.14, high, 14.0, "frame")
        panel(p, x, y, low, high)
    panel_lit("sign over the lower hatch", 2, x, y, low, high); panel_down("sign over the lower hatch", x, y, low)
    with S.part("lamp over the lower hatch", when=2, sun=0, cast=0) as p:
        dish(p, x, 2.75, 12.75, 14.0)
    with S.part("lamp over the lower hatch, light", when=2, sun=0) as p:
        shine(p, x, 2.75, 12.67, CAR, 0.8, 6.0)


''' + s[b:]
open(R + 'art/blender/ferry.py', 'w').write(s)

# ---------------------------------------------------------------- the ground
s = open(R + 'plan_before5.py').read()
put('''g.fill(14, 37, LOUNGE - 1, LOUNGE)                    # its hatch is one cell longer than the one above and lies further
                                                      # aft: who runs into the upper one falls through both, down to the car deck
g.fill(43, 61, LOUNGE - 1, LOUNGE)
g.fill(43, 45, LOUNGE, LOUNGE + 1)                    # the folded cover of that hatch: from here one jump is enough
''', '''g.fill(14, 37, LOUNGE - 1, LOUNGE)                    # its hatch, x 37-42, is one cell longer than the one above and lies
                                                      # further aft: who runs into the upper one falls through both, down to the car deck
g.fill(42, 61, LOUNGE - 1, LOUNGE)
g.fill(42, 43, LOUNGE, LOUNGE + 1)                    # the cover of that hatch lies at its rim as a ramp: one runs up it,
g.ramp(43, 46, LOUNGE + 1, LOUNGE, LOUNGE)            # and from its upper half one jump is enough
''')
put('[43, 70, R(6), R(-2)]', '[42, 70, R(6), R(-2)]')
open(R + 'plan.py', 'w').write(s)
print('written')
