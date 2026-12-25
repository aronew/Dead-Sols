D='/tmp/claude-0/s/214224207069/scratchpad/sw/store/'
s=open(D+'part1.py').read()
def once(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:90]); s=s.replace(a,b)
# the cross beams under the plates showed through the plates in front of her
once('''        for x in (47.6, 49.8, 51.3):
            p.box(x - 0.08, x + 0.08, F + 0.18, 1.6, z - 0.55, z - RIM, "deck_low", skip="t")
''','')
once('''    with S.part("beams under the plates") as p:
''','''    with S.part("cross beams under the plates", floor=2) as p:             # floor=2: else the game shows them through the plates in front of her
        for x in (47.6, 49.8, 51.3):
            p.box(x - 0.08, x + 0.08, F + 0.18, 1.6, z - 0.55, z - RIM, "deck_low", skip="t")
    with S.part("beams under the plates") as p:
''')
# a sliver of the red line beside the end of the girder
once('red_line(p, piece(line, 57.1, 90))','red_line(p, piece(line, 57.4, 90))')
# the lower end of the carriage's floor
once('''top="seat", ramp="wood", side="train", smooth=True, ends="b", rim="train_low")
''','''top="seat", ramp="wood", side="train", smooth=True, ends="b", rim="train_low")
        flush_end(p, whole, y0, 0.34)
''')
once('''        p.poly([(47, F - 0.004, z(47, 1.0)), (47, y0, z(47, 1.0)), (47, y0, z(47, 0.3)), (47, F - 0.004, z(47, 0.3))], "train")
''','')
once('''def carriage():
''','''def flush_end(p, line, y1, deep):
    """The lower end of the carriage's floor lies flush on the stub of the gallery: a flat strip of steel instead of a bevel, and nothing upright
    below it. The game lets everything that is under a floor, but in front of her, show through that floor, lines too."""
    x, z = line[-1]
    find = lambda *q: next(i for i, v in enumerate(p.v) if max(abs(m - n) for m, n in zip(v, q)) < 1e-4)
    a, c, d, e = find(x, F, z - RIM), find(x, y1, z - RIM), find(x, F, z - deep), find(x, y1, z - deep)
    u, w = p.pts([(x, F + RIM, z), (x, y1, z)])
    g, h = p.pts([(x - 1.7, y, at(line, x - 1.7) - deep) for y in (F, y1)])
    for k in reversed(range(len(p.f))):
        q = p.f[k]
        if set(q) == {a, c, d, e}:                                         # the upright end goes
            del p.f[k], p.mat[k], p.smooth[k]
        elif a in q and c in q:                                            # the bevel becomes the strip
            p.f[k] = tuple({a: u, c: w}.get(i, i) for i in q)
        elif d in q and e in q:                                            # the last bit of the underside, inside the stub, in a colour that has no outlines
            p.f[k] = tuple({d: g, e: h}.get(i, i) for i in q); p.face((h, e, d, g), "hall_red")
        elif d in q:
            j = q.index(d); p.f[k] = q[:j + 1] + (g,) + q[j + 1:] if q[j - 1] == a else q[:j] + (g,) + q[j:]
        elif a in q and p.mat[k] == "lip":
            j = q.index(a); p.f[k] = q[:j + 1] + (u,) + q[j + 1:]


def carriage():
''')
open(D+'part1.py','w').write(s)
