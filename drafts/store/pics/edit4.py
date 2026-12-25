D='/tmp/claude-0/s/214224207069/scratchpad/sw/store/'
def change(f,pairs):
    s=open(D+f).read()
    for a,b in pairs:
        assert s.count(a)==1,(f,s.count(a),a[:80]); s=s.replace(a,b)
    open(D+f,'w').write(s)
change('part1.py',[
('''                    c = circle(x + d, y, 0.05, 8)
                    p.wire([(a, b, z + 0.006) for a, b in c + c[:1]], 0.4)
        p.mark(rect(41.2, 51.95''','''                    c = circle(min(x + d, 51.3) if y > 0.3 else x + d, y, 0.05, 8)
                    p.wire([(a, b, z + 0.006) for a, b in c + c[:1]], 0.4)
        p.mark(rect(41.2, 51.95'''),
])
change('part3.py',[
('''    with S.part("light at the hole", when=1, sun=0) as p:
        lit_floor(p, 50.4, 0.3, z, 2.2, 1.3)
''','''    with S.part("light at the hole", when=1, sun=0) as p:                  # it ends where the plates end
        q = [(50.4 + 2.2 * math.cos(math.tau * i / 28), 0.3 + 1.3 * math.sin(math.tau * i / 28)) for i in range(28)]
        p.poly([(min(x, 51.97 if y < 0.301 else 51.42), y, z + 0.012) for x, y in q[:1] + [(52.6, 0.302)] + q[1:]], "hall_pool")
'''),
('globe(p, 57.44, 4.2, 11.0, 12.1, 0.42)      # the second one on an arm of the column, over it the platform is broken off','globe(p, 57.82, 4.2, 11.0, 12.1, 0.34)      # the second one on an arm of the column: over it the platform is broken off'),
('p.tube([(58.4, 4.2, 12.1), (57.41, 4.2, 12.1)], 0.035, "frame", 6); p.tube([(58.4, 4.2, 11.6), (57.95, 4.2, 12.1)], 0.028, "frame", 6)','p.tube([(58.4, 4.2, 12.1), (57.79, 4.2, 12.1)], 0.035, "frame", 6); p.tube([(58.4, 4.2, 11.75), (58.05, 4.2, 12.1)], 0.028, "frame", 6)'),
('turn_back(p, [(x + way * 0.10, m + 0.30), (x + way * 0.95, m + 0.30), (x + way * 0.95, m)] if bent else [(x - way * 0.05, m), (x - way * 0.98, m)], y, 0.17, "store_line")',
 'turn_back(p, [(x + way * 0.10, m + 0.33), (x + way * 0.95, m + 0.33), (x + way * 0.95, m + 0.03)] if bent else [(x - way * 0.05, m), (x - way * 0.98, m)], y, 0.15 if bent else 0.17, "store_line")'),
])
