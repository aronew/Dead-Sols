import re
D='/tmp/claude-0/s/214224207069/scratchpad/sw/store/'
s=open(D+'part1.py').read()
def once(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)

# ---- the ragged edges
once('''TILT = math.atan2(7, 21)
''','''# The ragged ends of the floors at the two gaps, from the front edge into the depth (x, y). Every one leans back along the line of sight of
# somebody who stands on the other side: so in the picture the floor ends where she can stand, and nothing behind it seems to reach further.
STUB_END = [(49, F), (49, 0.0), (48.55, 1.0), (48.45, 1.7), (48.0, 2.5), (47.9, 3.4), (47.45, LANE)]
GAL_END = [(53, F), (53, 0.1), (53.4, 1.0), (53.42, 1.8), (53.85, 2.6), (53.85, 3.5), (54.2, LANE)]
LINE_END = [(57, F), (57, 0.0), (57.35, 0.8), (57.45, 1.7), (57.85, 2.5), (57.9, 3.5), (58.05, 4.4)]
BED_END = [(58.05, 4.4), (58.6, 5.3), (58.65, 6.3), (59.2, 7.2), (59.3, 8.3), (59.9, 9.8)]
TILT = math.atan2(7, 21)
''')

# ---- the light through the hole ends on the gallery
once('''            k = 0.13 * (top + 1)
            p.mark([(x, POOL + 0.1), (x + w, POOL + 0.1), (x + w + k, top), (x + k, top)], 3.2, "store_shaft", 0.02 * w)
''','''            k = 0.13 * (top + 1)
            on, g = k * (GAL - POOL - 0.1) / (top - POOL - 0.1), GAL_END[4][0]                      # how far it has moved to the right where it meets the gallery
            foot = [(x, POOL + 0.1), (x + w, POOL + 0.1)] if x + w + on < g else [(x, POOL + 0.1), (g - on, POOL + 0.1), (g, GAL), (x + w + on, GAL)] if x + on < g else [(x + on, GAL), (x + w + on, GAL)]
            p.mark(foot + [(x + w + k, top), (x + k, top)], 3.2, "store_shaft", 0.02 * w)
''')
once('((52, 0.9, 13.35, 1), (52, 2.4, 13.5, 1), (57, 3.1, 13.3, -1), (57, 0.6, 13.35, -1))','((51.45, 0.9, 13.35, 1), (51.15, 1.95, 13.5, 1), (58.2, 3.9, 13.35, -1))')

# ---- gallery and stub
once('p.slab([(54, F), (72, F), (72, 3.95), (76, 3.95), (76, SHOP), (60, SHOP), (60, LANE), (54.5, LANE), (54.15, 3.2), (54.5, 2.1), (54.05, 0.9)], GAL,','p.slab([(72, F), (72, 3.95), (76, 3.95), (76, SHOP), (60, SHOP), (60, LANE)] + GAL_END[::-1], GAL,')
once('house_edge(p, [(54.3, GAL), (71.95, GAL)], gone=[(54.2, 54.7), (55.4, 55.8)])','house_edge(p, [(53.3, GAL), (54.3, GAL)], gone=[(53.2, 53.65)]); house_edge(p, [(54.3, GAL), (71.95, GAL)], gone=[(55.4, 55.8)])')
once('''            p.wire([(x, F + 0.12, GAL + 0.004), (x, LANE - 0.1 if x < 60 else SHOP, GAL + 0.004)], 0.35)
        for y in (0.4, 2.3):
            p.wire([(55.0, y, GAL + 0.004), (72, y, GAL + 0.004)], 0.35)
''','''            p.wire([(x, F + 0.12, GAL + 0.004), (x, LANE - 0.1 if x < 60 else SHOP, GAL + 0.004)], 0.35)
        for x, y in ((53.3, 0.4), (53.85, 2.3)):
            p.wire([(x, y, GAL + 0.004), (72, y, GAL + 0.004)], 0.35)
        p.wire([(54, F + 0.12, GAL + 0.004), (54, 3.7, GAL + 0.004)], 0.35)
''')
once('''        for x in (54.15, 54.3, 54.2):
            pass
        for y, a, b in ((-1.1, -0.9, -0.25), (-0.2, -0.7, 0.1), (0.8, -1.1, -0.5), (2.6, -0.8, 0.0), (3.7, -0.6, -0.5)):      # bent rods in the broken edge
            p.tube(bend([(54.3, y, 6.5), (54.3 + a * 0.6, y, 6.5), (54.3 + a, y, 6.5 + b)], 0.2), 0.04, "navy_edge", 6)
''','''        for x, y, a, b in ((53.0, -1.1, -0.12, -0.40), (53.0, -0.2, -0.28, 0.10), (53.31, 0.8, -0.30, -0.45), (53.63, 2.2, -0.30, -0.30), (53.97, 3.9, -0.30, -0.50)):
            rod(p, x, y, a, b)
''')
once('p.slab([(45.2, F), (49, F), (48.8, 0.4), (49.0, 1.5), (48.6, 2.7), (48.9, LANE), (45.2, LANE)], GAL,','p.slab([(45.2, F)] + STUB_END + [(45.2, LANE)], GAL,')
once('''        for y, a, b in ((-1.0, 0.9, -0.5), (0.1, 0.7, 0.15), (1.0, 1.0, -0.2), (3.4, 0.8, -0.6)):
            p.tube(bend([(48.7, y, 6.5), (48.7 + a * 0.6, y, 6.5), (48.7 + a, y, 6.5 + b)], 0.2), 0.04, "navy_edge", 6)
    ceiling("under the platform", 57, 75.96, 13.0, 9.4, ((58.5, 3.0), 64.0, 69.5), 0.55)                            # the first one ends behind the sign, or it hides it from above
''','''        for x, y, a, b in ((49.0, -1.0, 0.28, -0.45), (48.87, 0.3, 0.25, 0.12), (48.5, 1.3, 0.30, -0.35), (47.95, 3.0, 0.26, -0.50)):
            rod(p, x, y, a, b)
    stripes()
    with S.part("under the platform") as p:                                # as ceiling() does it, but it ends along the break
        out = [(x - 0.03, y) for x, y in [(57, F + 0.04)] + LINE_END[1:] + BED_END[1:-1]] + [(59.71, 9.4)]
        p.extrude([(75.99, F + 0.04), (75.99, 9.4)] + out[::-1], "xy", 12.9, 13.25, "hall_dark")
        for x0, x1, y0, y1 in ((58.15, 58.85, 3.0, 4.55), (63.65, 64.35, F + 0.4, 9.4), (69.15, 69.85, F + 0.4, 9.4)):      # the first one is only the head of the column, behind the sign, or it hides it from above
            p.box(x0, x1, y0, y1, 12.45, 12.9, "hall_dark", skip="t")
''')
once('''def iron_column(p, x, y, foot, top, r=0.24):
''','''def rod(p, x, y, a, b):
    """A bent bar out of the broken side of the gallery at x: it sticks out by a, no more than 0.3, and hangs down by b."""
    p.tube(bend([(x - a, y, 6.5), (x + a * 0.7, y, 6.5), (x + a, y, 6.5 + b)], 0.12), 0.04, "navy_edge", 6)


def stripes():
    """Red paint where she has to jump. Not in the turned room: there both ways lead down through the gap, not across it."""
    with S.part("stripes at the gaps", floor=1, when=1) as p:
        for z, some in ((ROOF, ((50.0, 1.86, 1.86), (50.5, 1.86, 1.86), (51.0, 1.86, 1.86), (51.5, 0.16, 0.16))),
                        (GAL, ((53.26, 0.37, 0.91), (53.76, 1.86, 1.86), (54.26, 1.86, 1.86), (54.76, 1.86, 1.86), (47.5, 1.86, 1.86), (48.0, 1.86, 1.7), (48.5, 0.8, 0.27)))):
            for u, a, b in some:
                p.poly([(u, F + 0.14, z + 0.007), (u + 0.24, F + 0.14, z + 0.007), (u + 0.24, b, z + 0.007), (u, a, z + 0.007)], "hazard")


def break_off(p, x, y1, z, low, line, side, rim):
    """The left end of a floor that p.ground() has just made at x is broken off along a line, which goes from its front edge to its back."""
    b = RIM
    find = lambda *q: next(i for i, v in enumerate(p.v) if max(abs(m - n) for m, n in zip(v, q)) < 1e-4)
    foot, out, inn, back = find(x, F, low), find(x, F, z - b), find(x + b, F + b, z), find(x + b, y1, z)
    for k in reversed(range(len(p.f))):                                    # the straight end goes
        if all(p.v[i][0] < x + b + 1e-4 for i in p.f[k]):
            del p.f[k], p.mat[k], p.smooth[k]
    n = [((d - b_) / math.hypot(c - a, d - b_), -(c - a) / math.hypot(c - a, d - b_)) for (a, b_), (c, d) in zip(line, line[1:])]      # into the floor
    inner = []
    for k, (u, v) in enumerate(line[1:-1], 1):
        m = (n[k - 1][0] + n[k][0], n[k - 1][1] + n[k][1]); q = b / max(0.3, m[0] * n[k][0] + m[1] * n[k][1])
        inner.append((u + m[0] * q, v + m[1] * q, z))
    inner.append((line[-1][0] + b / n[-1][0], line[-1][1], z))
    foot = [foot] + p.pts([(u, v, low) for u, v in line[1:]]); out = [out] + p.pts([(u, v, z - b) for u, v in line[1:]]); inn = [inn] + p.pts(inner)
    for k in range(len(line) - 1):
        p.face((out[k + 1], out[k], inn[k], inn[k + 1]), rim); p.face((foot[k], out[k], out[k + 1], foot[k + 1]), side)
    k = next(k for k, f in enumerate(p.f) if inn[0] in f and back in f)
    j = p.f[k].index(back)
    p.f[k] = p.f[k][:j] + tuple(inn[:0:-1]) + p.f[k][j + 1:]


def iron_column(p, x, y, foot, top, r=0.24):
''')

# ---- the torn end of the carriage hangs further in
once('    x, y, z = 47.7, 1.95, 6.0\n','    x, y, z = 46.55, 1.95, 6.0                                             # so far in that nothing of it shows beyond the edge of the stub\n')

# ---- the roof
once('p.box(26, 57, y1 - 0.1, y1 + 0.4, ROOF - 0.05, ROOF + 0.3, "navy")','p.box(26, 60.4, y1 - 0.1, y1 + 0.4, ROOF - 0.05, ROOF + 0.3, "navy")')
once('''    with S.part("broken ribs over the hole") as p:                         # what hangs from the two broken ends
        p.tube(smooth([(57.2, 2.2, ROOF - 0.35), (56.4, 2.2, ROOF - 0.45), (55.9, 2.2, ROOF - 1.2), (56.1, 2.2, ROOF - 2.4), (55.8, 2.2, ROOF - 3.5)], 4), 0.09, "navy", 6)
        p.tube(smooth([(51.8, 1.72, ROOF - 0.4), (52.4, 1.72, ROOF - 0.6), (52.75, 1.72, ROOF - 1.6), (52.6, 1.72, ROOF - 2.9), (52.9, 1.72, ROOF - 3.9)], 4), 0.08, "navy", 6)
''','''    with S.part("broken rib over the hole") as p:                          # it hangs from the end of the plates. On the other side the torn rails hang down
        p.tube(smooth([(50.7, 1.72, ROOF - 0.4), (51.25, 1.72, ROOF - 0.6), (51.55, 1.72, ROOF - 1.6), (51.4, 1.72, ROOF - 2.9), (51.7, 1.72, ROOF - 3.9)], 4), 0.08, "navy", 6)
''')
once('''        p.box(41, 52, F, 1.9, z - RIM, z, "deck_lip", top="deck", bottom="deck_low", right="deck", left="deck")
        p.box(41.0, 52, F + 0.06, F + 0.18, z - 0.62, z - RIM, "deck"); p.box(47.2, 52, 1.6, 1.8, z - 0.62, z - RIM, "deck", bottom="deck_low")
''','''        # two rows of plates. The far one ends sooner: seen from the platform it would seem to reach further than one can stand
        p.extrude([(41, F), (52, F), (52, 0.3), (51.45, 0.3), (51.45, 1.9), (41, 1.9)], "xy", z - RIM, z, "deck_low", front="deck", sides=["deck_lip", "deck", "deck", "deck", "deck_lip", "deck"])
        p.box(41.0, 52, F + 0.06, F + 0.18, z - 0.62, z - RIM, "deck"); p.box(47.2, 51.45, 1.6, 1.8, z - 0.62, z - RIM, "deck", bottom="deck_low")
''')
once('''        for i in range(4):
            u = 50.0 + 0.5 * i
            p.poly([(u, F + 0.14, z + 0.007), (u + 0.24, F + 0.14, z + 0.007), (u + 0.24, 1.86, z + 0.007), (u, 1.86, z + 0.007)], "hazard")
''','')
once('for x in (47.6, 49.8, 51.8):','for x in (47.6, 49.8, 51.3):')
once('((45.9, 49.7), (46.6, 51.6)):','((45.9, 49.7), (46.6, 51.2)):')
once('''smooth=True, ends="a", rim="stone")
        red_line(p, piece(line, 57.1, 90))''','''smooth=True, ends="a", rim="stone")
        break_off(p, 57, 4.4, z, 13.0, LINE_END, "edge", "stone")
        red_line(p, piece(line, 57.1, 90))''')
once('p.box(57, 90, 4.4, 9.8, 13.0, z, "edge", top="asphalt", left="edge", skip="f"); p.box(57, 90, 9.6, 10.0, z, z + 0.7, "wall"); p.box(56.95, 90, 9.5, 10.1, z + 0.7, z + 0.85, "stone")',
     'p.extrude([BED_END[0], (90, 4.4), (90, 9.8)] + BED_END[:0:-1], "xy", 13.0, z, "edge", front="asphalt", sides=[""] + ["edge"] * 7); p.box(60, 90, 9.6, 10.0, z, z + 0.7, "wall"); p.box(59.95, 90, 9.5, 10.1, z + 0.7, z + 0.85, "stone")')
once('''        for k in (0.0, 1.45):                                              # torn off, they point at where the carriage went
            q = smooth([(61.2, 6.0 + k * 1.1, z + 0.2), (60.0, 5.3 + k, z + 0.12), (58.6, 4.0 + k * 0.9, z + 0.06), (57.4, 2.6 + k * 0.8, z + 0.05), (56.5, 1.9 + k * 0.8, z - 0.15), (55.7, 1.75 + k * 0.8, z - 0.75)], 4)
            p.tube(q, 0.085, "navy_edge", 6)
''','''        for q in ([(61.2, 6.0, 0.2), (60.2, 5.35, 0.12), (59.1, 4.1, 0.06), (58.3, 2.95, 0.05), (57.75, 2.25, 0.04), (57.45, 1.95, -0.2), (57.32, 1.85, -0.8), (57.3, 1.85, -1.25)],
                  [(61.2, 7.6, 0.2), (60.4, 6.8, 0.12), (59.5, 5.55, 0.06), (58.75, 4.3, 0.05), (58.15, 3.55, 0.04), (57.72, 3.15, -0.2), (57.6, 3.05, -0.85), (57.58, 3.05, -1.3)]):
            p.tube(smooth([(x, y, z + h) for x, y, h in q], 4), 0.085, "navy_edge", 6)      # torn off, they point at where the carriage went, and hang down over the break
''')
once('for x, y, h, a, b, l in ((59.9, 7.9, 1.05, -12, -13, 1.7), (58.6, 5.6, 0.62, 24, 21, 1.5)):','for x, y, h, a, b, l in ((60.85, 7.9, 1.05, -12, -13, 1.7), (59.55, 5.6, 0.62, 24, 21, 1.5)):')
i=s.index('    for a, b in (((60.5, 8.1, z), (60.2, 8.1, z + 1.3))'); j=s.index('p.tube([a, b], 0.075, "navy_edge", 6)',i)
t=s[i:j]; print(t); assert t.count('\n')==1
s=s[:i]+t+'p.tube([(x + 0.95, y, h) for x, y, h in (a, b)], 0.075, "navy_edge", 6)'+s[j+len('p.tube([a, b], 0.075, "navy_edge", 6)'):]
open(D+'part1.py','w').write(s)

# ================================================================== part 3: signs, lamps
s=open(D+'part3.py').read()
once('turn_back(p, [(x - way * 0.10, m + 0.22), (x - way * 0.98, m + 0.22), (x - way * 0.98, m - 0.14)] if bent else [(x - way * 0.05, m), (x - way * 0.98, m)], y, 0.17, "store_line")',
     'turn_back(p, [(x + way * 0.10, m + 0.30), (x + way * 0.95, m + 0.30), (x + way * 0.95, m)] if bent else [(x - way * 0.05, m), (x - way * 0.98, m)], y, 0.17, "store_line")')
once('letters(p, down, [x + way * 0.85], z + 0.23, 0.62, y, "store_line", 0.17)','letters(p, down, [x - way * 0.85 if bent else x + way * 0.85], z + 0.23, 0.62, y, "store_line", 0.17)')
once('''and another to somebody who comes down. way: -1 where up is to the left."""''','''and another to somebody who comes down. way: -1 where up is to the left.
    bent: down is through the gap that lies ahead, on the same side as up: an arrow there and down."""''')
once('''        for x in (57.3, 62.9):
            globe(p, x, 3.0, 11.0, 12.95, 0.42)
''','''        globe(p, 62.9, 3.0, 11.0, 12.95, 0.42); globe(p, 57.44, 4.2, 11.0, 12.1, 0.42)      # the second one on an arm of the column, over it the platform is broken off
        p.tube([(58.4, 4.2, 12.1), (57.41, 4.2, 12.1)], 0.035, "frame", 6); p.tube([(58.4, 4.2, 11.6), (57.95, 4.2, 12.1)], 0.028, "frame", 6)
''')
once('bulbs(p, (41.6, 2.1, 17.0), (51.8, 2.1, 16.9), 0.8, 12); bulbs(p, (51.8, 2.1, 16.9), (57.4, 2.4, 17.2), 0.7, 7)','''
    with S.part("bulbs at the hole", when=1, sun=0, line=0.8) as p:        # in the turned room the way does not go across, so nothing shines there
        bulbs(p, (41.6, 2.1, 17.0), (51.15, 2.1, 16.9), 0.8, 12); bulbs(p, (51.15, 2.1, 16.9), (57.8, 1.45, 17.2), 0.7, 7)''')
s=s.replace('0.9, 18); \n    with S.part("bulbs at the hole"','0.9, 18)\n    with S.part("bulbs at the hole"')
once('p.box(41.55, 41.65, 1.78, 1.88, ROOF, 17.1, "frame"); p.box(51.7, 51.8, 1.78, 1.88, ROOF, 17.0, "frame"); p.box(57.35, 57.47, 2.4, 2.52, ROOF, 17.3, "frame")','''p.box(41.55, 41.65, 1.78, 1.88, ROOF, 17.1, "frame")
    with S.part("poles of the bulbs at the hole", when=1) as p:
        p.box(51.05, 51.15, 1.78, 1.88, ROOF, 17.0, "frame"); p.box(57.75, 57.87, 1.30, 1.42, ROOF, 17.3, "frame")''')
once('    with S.part("small signs on the plates", sun=0) as p:\n','    with S.part("small sign on the plates", when=1, sun=0) as p:\n')
once('''    with S.part("way to the roof garden", when=2) as p:
        along(p, (46.95, 15.70), (46.45, 15.70), 0.11, 1.64, "store_line")
    with S.part("way to the roof garden, what", when=2, reads=1) as p:
        letters(p, "RF", [47.85], 15.48, 0.44, 1.64, "store_line", 0.16)
    with S.part("lamps on the plates") as p:
        for x in (43.6, 50.4):
            flood(p, x, 1.45, z, 1.9, 0.9)
        crate(''','''    with S.part("lamp at the hole", when=1) as p:
        flood(p, 50.4, 1.45, z, 1.9, 0.9)
    with S.part("light at the hole", when=1, sun=0) as p:
        lit_floor(p, 50.4, 0.3, z, 2.2, 1.3)
    with S.part("lamps on the plates") as p:
        flood(p, 43.6, 1.45, z, 1.9, 0.9)
        crate(''')
once('''        for x in (43.6, 50.4):
            lit_floor(p, x, 0.3, z, 2.2, 1.3)
''','''        lit_floor(p, 43.6, 0.3, z, 2.2, 1.3)
''')
once('''p.box(60.72, 60.88, 2.5, 2.66, z, 17.0, "frame"); p.cyl((60.8, 2.36, 17.2), (60.8, 2.54, 17.2), 0.95, "navy", 36, cap="lamp")
''','''p.box(60.72, 60.88, 2.5, 2.66, z, 18.4, "frame"); p.cyl((60.8, 2.36, 17.2), (60.8, 2.54, 17.2), 0.95, "navy", 36, cap="lamp")
        p.box(59.78, 61.82, 2.36, 2.54, 18.24, 19.02, "navy", front="lamp")
''')
once('''        along(p, (60.8, 17.78), (60.8, 17.12), 0.24, 2.36, "navy")
''','''        along(p, (60.8, 17.78), (60.8, 17.12), 0.24, 2.36, "navy")
    with S.part("sign at the hole, what", when=2, reads=1) as p:
        letters(p, "OUT", [60.8], 18.37, 0.52, 2.36, "navy", 0.15)
''')
open(D+'part3.py','w').write(s)
