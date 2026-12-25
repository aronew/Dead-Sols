# the corrections after the first look at the lower hatch: reads ferry_before6.py, writes art/blender/ferry.py
R='/tmp/claude-0/s/214224207069/scratchpad/sw/ferry/'
s=open(R+'ferry_before6.py').read()
def swap(old,new,n=1):
    global s
    assert s.count(old)==n,(s.count(old),old[:90])
    s=s.replace(old,new)

# 1. the pale side of a hatch: not in the floor part. There everything low before the hero is pushed back, and the dark ceiling came through at the corner
swap('''    gap: the side of a hatch one jumps over: a broad pale rim. Its red bars are put on by side_bars()."""''',
'''    gap: the side of a hatch one jumps over: a broad pale rim. The upright part of it and its red bars are put on by side_bars()."""''')
swap('''        if k in ("lip", "rim", "gap"):
            p.face((A[i], A[j], B[j], B[i]), "hall_cream"); p.face((B[i], B[j], C[j], C[i]), "hall_cream" if k == "rim" else "deck_lip")''',
'''        if k in ("lip", "rim", "gap"):
            if k != "gap":
                p.face((A[i], A[j], B[j], B[i]), "hall_cream")
            p.face((B[i], B[j], C[j], C[i]), "hall_cream" if k == "rim" else "deck_lip")''')
swap('''    """The same bars along the side of the hatch. way: 1 its face looks to the right. They are paint on a whole face, for paint throws no shadow:
    if the face itself were made of them, the sun would shine through the deck."""
''',
'''    """The same bars along the side of the hatch. way: 1 its face looks to the right. They are paint on a whole face, for paint throws no shadow:
    if the face itself were made of them, the sun would shine through the deck. The face belongs here and not to the floor: low upright sides of a
    floor are pushed back a little before the hero, and then the dark ceiling below comes through at the front corner."""
    q = [(x, y0, z - 0.56), (x, y1, z - 0.56), (x, y1, z - RIM), (x, y0, z - RIM)]
    p.poly(q if way > 0 else q[::-1], "hall_cream")
''')

# 2. the lounge deck ends at the wall, not behind it: at the open hatch the ends of its lines stuck out of the wall
swap('''(LOW0, F, "gap"), (LOW0, BACK + 0.2, ""), (door, BACK + 0.2, "")], LOUNGE, "wood")''','''(LOW0, F, "gap"), (LOW0, BACK, ""), (door, BACK, "")], LOUNGE, "wood")''')
swap('''(61, F, "rim"), (61, BACK + 0.2, ""), (LOW1, BACK + 0.2, "gap")], LOUNGE, "wood")''','''(61, F, "rim"), (61, BACK, ""), (LOW1, BACK, "gap")], LOUNGE, "wood")''')

# 3. behind the hatch one tall panel from the car deck to the boat deck: no line and no change of colour at the height of the deck
swap('''    y = BACK
    with S.part("wall of the car deck") as p:
        p.extrude([rect(16, BOW, CAR, 6.0)] + [rounded(a, b, 1.75, 4.45, 0.75, 6) for a, b in CAR_PORTS], "xz", y, y + 0.25, "ferry_steel", side="ring_side")
''',
'''    y = BACK
    with S.part("wall of the car deck") as p:
        for u, v in ((16, PAN0), (PAN1, BOW)):
            p.extrude([rect(u, v, CAR, 6.0)] + [rounded(c, d, 1.75, 4.45, 0.75, 6) for c, d in CAR_PORTS if u < c < v], "xz", y, y + 0.25, "ferry_steel", side="ring_side")
''')
swap('''        a, b = LOW0 - 0.05, LOW1 + 0.05
        p.extrude([[(30.5, LOUNGE), (a, LOUNGE), (a, 6.0), (b, 6.0), (b, LOUNGE), (61, LOUNGE), (61, 6.0), (BOW, 6.0), (BOW, 14.0), (30.5, 14.0)]] + holes, "xz", y, y + 0.25, "ferry_cream", side="ring_side")
''',
'''        a, b = PAN0, PAN1
        p.extrude([rect(30.5, a, 6.0, 14.0)], "xz", y, y + 0.25, "ferry_cream", side="ring_side"); p.extrude([rect(b, BOW, 6.0, 14.0)] + holes, "xz", y, y + 0.25, "ferry_cream", side="ring_side")
''')
swap('''    with S.part("lining of the lower hatch", sun=0) as p:                  # behind the hatch the side of the ship goes down from deck to deck, darker than the walls beside it
        p.mark(rect(LOW0 - 0.05, LOW1 + 0.05, 6.0, 14.0), y, "hall_teal", 0.005); p.box(LOW0 - 0.05, LOW1 + 0.05, y - 0.10, y, 5.90, 6.10, "hall_dark", skip="k")
''',
'''    with S.part("lining of the lower hatch", sun=0) as p:                  # darker than the walls beside it, and in one piece: a joint at the height of the deck would look like something to walk on
        p.mark(rect(PAN0, PAN1, CAR, 14.0), y, "hall_teal", 0.005)
''')
swap('''        slanted(p, 32.6, 2.9, y, 36.2, 45.7, 0.66, 5.9)
''','')
swap('''        slanted(p, 38.0 - SUN * 1.65, 2.6, y, LOW0 - 0.05, 45.9, 6.15, 13.6); slanted(p, 41.6 - SUN * 1.65, 0.6, y, LOW0 - 0.05, 45.9, 6.15, 13.6)
''',
'''        for x, w in ((38.0, 2.6), (41.6, 0.6)):                            # they run down the tall panel without a break
            slanted(p, x - SUN * (7.8 - 0.66), w, y, 36.2, 45.9, 0.66, 13.6)
''')

# 4. the light through both hatches: one band from the roof to the car deck. The old ones began in the air at the height of the deck, with a straight upper edge
swap('''    with S.part("light through the hatches", sun=0) as p:                  # it comes in between the two rims, slanted like all light here
        for a, b in ((38.0, 41.0), (41.3, 41.7)):
            p.mark([(a - SUN * 8, CAR), (b - SUN * 8, CAR), (b, 7.0), (a, 7.0)], 2.7, "ferry_shaft")
''',
'''    with S.part("light through the hatches", sun=0) as p:                  # what passes between the lower corners of both rims, in one piece from the roof to the car deck
        a, b = lambda h: LOW0 - 0.1 + SUN * (h - 6.0), lambda h: GAP1 + 0.1 + SUN * (h - 14.0)
        p.mark([(a(CAR), CAR), (b(CAR), CAR), (b(14.9), 14.9), (a(14.9), 14.9)], 2.7, "ferry_shaft")
''')
swap('''        p.poly([(31.3, 1.0, CAR + 0.014), (34.4, 1.0, CAR + 0.014), (35.4, 4.2, CAR + 0.014), (32.3, 4.2, CAR + 0.014)], "ferry_shaft")
''',
'''        p.poly([(30.3, 1.0, CAR + 0.014), (31.55, 1.0, CAR + 0.014), (32.55, 4.2, CAR + 0.014), (31.3, 4.2, CAR + 0.014)], "ferry_shaft")
''')
swap('''GAP0, GAP1, WELL = ''','''PAN0, PAN1 = LOW0 - 0.05, LOW1 + 0.05                                      # behind that hatch the side of the ship is one tall panel, from the car deck to the boat deck
GAP0, GAP1, WELL = ''')
open(R+'art/blender/ferry.py','w').write(s)
