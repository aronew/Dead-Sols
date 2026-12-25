D='/tmp/claude-0/s/214224207069/scratchpad/sw/store/'
s=open(D+'part1.py').read()
def once(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:90]); s=s.replace(a,b)
once('''    with S.part("cross beams under the plates", floor=2) as p:             # floor=2: else the game shows them through the plates in front of her
        for x in (47.6, 49.8, 51.3):
            p.box(x - 0.08, x + 0.08, F + 0.18, 1.6, z - 0.55, z - RIM, "deck_low", skip="t")
    with S.part("beams under the plates") as p:
''','''    with S.part("beams under the plates") as p:
''')
once('''        for a, b in ((45.9, 49.7), (46.6, 51.2)):                          # struts that stand on the roof of the carriage
''','''        # Cross beams. In front of her they are only a flat bar at the foot of the girder: what lies close under a wet floor there shows through it
        for x in (47.6, 49.8, 51.3):
            p.extrude([(F + 0.18, z - 0.66), (1.6, z - 0.66), (1.6, z - RIM), (0.06, z - RIM), (0.0, z - 0.60), (F + 0.18, z - 0.60)], "yz", x - 0.08, x + 0.08, "deck_low", sides=["deck_low", "deck_low", "", "deck_low", "deck_low", "deck_low"])
        for a, b in ((45.9, 49.7), (46.6, 51.2)):                          # struts that stand on the roof of the carriage
''')
open(D+'part1.py','w').write(s)
