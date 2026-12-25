"""noclocks.py : nothing that looks like a clock, in the three drafts that have such a thing. Edits their sources; can be run twice."""
import os, py_compile, sys
WHO = sys.argv[1:] or ['cistern', 'aquarium', 'store', 'store/part2.py']
SW = '/tmp/claude-0/s/214224207069/scratchpad/sw/'
def edit(name, pairs, file=None):
    if (f'{name}/{file}' if file else name) not in WHO: return
    f = f'{SW}{name}/{file}' if file else f'{SW}{name}/art/blender/{name}.py'; s = open(f).read(); n = 0
    for old, new in pairs:
        if new in s: continue
        assert s.count(old) == 1, (name, s.count(old), old[:60]); s = s.replace(old, new); n += 1
    open(f + '.new', 'w').write(s); py_compile.compile(f + '.new', cfile='/tmp/claude-0/s/214224207069/scratchpad/dr/x.pyc', doraise=True); os.replace(f + '.new', f); print(name, n, 'changes')

edit('cistern', [
("""        for i, x in enumerate((9.75, 10.65, 11.55, 12.4)):                 # dials
            p.mark(circle(x, 3.85, 0.33, 22), 8.3, "warm_glare"); c = circle(x, 3.85, 0.33, 22); p.wire([(u, 8.29, v) for u, v in c + c[:1]], 0.7)
            t = math.radians((130, 70, 100, 40)[i]); p.wire([(x, 8.28, 3.85), (x + 0.25 * math.cos(t), 8.28, 3.85 + 0.25 * math.sin(t))], 0.9)
""", """        for i, x in enumerate((9.75, 10.2, 10.65, 11.1, 11.55, 12.0, 12.4)):        # glass tubes: how high the water stands in every shaft
            c = rounded(x - 0.12, x + 0.12, 3.40, 4.30, 0.1, 3); p.mark(c, 8.3, "warm_deep"); p.mark(rect(x - 0.07, x + 0.07, 3.46, (3.9, 4.1, 3.75, 4.16, 3.84, 3.7, 4.0)[i]), 8.3, "neon_a", 0.01); p.wire([(u, 8.28, v) for u, v in c + c[:1]], 0.7)
"""),
("""        for i, (u, v) in enumerate(((65.75, -8.8), (66.35, -8.8), (66.05, -9.45))):
            p.mark(circle(u, v, 0.25, 20), y - 0.22, "clock"); a = math.radians((120, 60, 200)[i])
            p.wire([(u, y - 0.235, v), (u + 0.19 * math.cos(a), y - 0.235, v + 0.19 * math.sin(a))], 0.9)
            c = circle(u, v, 0.25, 20); p.wire([(a_, y - 0.23, b_) for a_, b_ in c + c[:1]], 0.7)
""", """        for i, u in enumerate((65.65, 66.05, 66.45)):                      # glass tubes with the level in them
            c = rounded(u - 0.12, u + 0.12, -9.7, -8.55, 0.1, 3); p.mark(c, y - 0.22, "frame"); p.mark(rect(u - 0.07, u + 0.07, -9.64, (-8.95, -8.75, -9.2)[i]), y - 0.22, "neon_a", 0.01); p.wire([(a_, y - 0.235, b_) for a_, b_ in c + c[:1]], 0.7)
"""),
])
edit('aquarium', [
("""p.cyl((50.4, y - 0.12, z + 2.98), (50.4, y + 0.05, z + 2.98), 0.24, "frame", 18, cap="clock"); p.wire([(50.4, y - 0.13, z + 2.98), (50.5, y - 0.13, z + 3.12)], 0.9); p.box(50.36, 50.44,""",
 """p.cyl((50.4, y - 0.12, z + 2.98), (50.4, y + 0.05, z + 2.98), 0.2, "hall_gold", 18); p.box(50.36, 50.44,"""),
])
STORE = [
("""    with S.part("dial over the lift", sun=0) as p:                         # half a clock that counts the floors
        c, z, y = (x0 + x1) / 2, 11.72, 2.78
        half = lambda r, n=20: [(c + r * math.cos(math.pi * i / n), z + r * math.sin(math.pi * i / n)) for i in range(n + 1)]
        p.extrude([(c - 1.12, z - 0.12)] + [(c + 1.12, z - 0.12)] + half(1.12), "xz", y, y + 0.16, "hall_gold"); p.mark(half(0.98), y, "hall_cream", 0.01)
        for g in (22, 56, 90, 124, 158):
            e = (math.cos(math.radians(g)), math.sin(math.radians(g)))
            p.wire([(c + e[0] * 0.80, y - 0.02, z + e[1] * 0.80), (c + e[0] * 0.93, y - 0.02, z + e[1] * 0.93)], 1.2)
        p.mark([(c - 0.05, z + 0.02), (c + 0.06, z - 0.01), (c + 0.46, z + 0.62)], y, "hall_red", 0.02); p.mark(circle(c, z + 0.04, 0.12, 14), y, "navy", 0.026)
""", """    with S.part("plate over the lift", sun=0) as p:                        # which floors it goes to
        c, z, y = (x0 + x1) / 2, 11.66, 2.78
        p.extrude(rounded(c - 1.15, c + 1.15, z, z + 1.0, 0.14, 4), "xz", y, y + 0.16, "hall_gold"); p.mark(rounded(c - 1.03, c + 1.03, z + 0.12, z + 0.88, 0.08, 3), y, "hall_cream", 0.01)
    with S.part("floors over the lift", sun=0, reads=1) as p:
        letters(p, "1F", [c - 0.5], z + 0.26, 0.48, y - 0.03, "navy", 0.14); letters(p, "2F", [c + 0.5], z + 0.26, 0.48, y - 0.03, "hall_red", 0.14)
"""),
]
edit('store', STORE); edit('store', STORE, 'part2.py')
