# ================================================================== the glass lift
def lift():
    x0, x1, top = 72, 76, 12.6
    with S.part("lift shaft") as p:
        for x in (x0 + 0.12, x1 - 0.30):                                   # two rails, the cross beams between them, and the wheel on top
            p.box(x, x + 0.18, 3.35, 3.65, 0, top, "navy")
        for z in (0.2, 2.6, 5.0, GAL + 0.2, GAL + 2.6, top - 0.2):
            p.box(x0 + 0.12, x1 - 0.12, 3.42, 3.58, z, z + 0.16, "navy")
        for a, b in ((0.2, 2.6), (2.6, 5.0), (GAL + 0.2, GAL + 2.6)):
            p.tube([(x0 + 0.3, 3.5, a + 0.1), (x1 - 0.3, 3.5, b + 0.05)], 0.035, "navy", 5); p.tube([(x1 - 0.3, 3.5, a + 0.1), (x0 + 0.3, 3.5, b + 0.05)], 0.035, "navy", 5)
        p.box(x0 + 0.1, x1 - 0.1, 2.9, 3.9, top, top + 0.3, "navy")
        c = (x0 + x1) / 2
        for s in (-0.5, 0.5):
            p.wire([(c + s, 3.15, top - 0.5), (c + s, 3.15, 4.4)], 1.1)
    with S.part("plate over the lift", sun=0) as p:                        # which floors it goes to
        c, z, y = (x0 + x1) / 2, 11.66, 2.78
        p.extrude(rounded(c - 1.15, c + 1.15, z, z + 1.0, 0.14, 4), "xz", y, y + 0.16, "hall_gold"); p.mark(rounded(c - 1.03, c + 1.03, z + 0.12, z + 0.88, 0.08, 3), y, "hall_cream", 0.01)
    with S.part("floors over the lift", sun=0, reads=1) as p:
        letters(p, "1F", [c - 0.5], z + 0.26, 0.48, y - 0.03, "navy", 0.14); letters(p, "2F", [c + 0.5], z + 0.26, 0.48, y - 0.03, "hall_red", 0.14)
    with S.part("lift", lift=0) as p:
        a, b, y0, y1 = x0 + 0.06, x1 - 0.06, F, 2.7
        p.box(a, b, y0, y1, -RIM, 0, "lab_lip", top="lab_floor", skip="lrkb"); p.box(a, b, y0 + 0.02, y1, -0.64, -RIM, "lab_edge", bottom="hall_dark", skip="lrkt")
        house_edge(p, [(a, 0), (b, 0)], y=y0 + 0.02)
        p.wire([(a + 0.2, y0 + 0.3, 0.005), (b - 0.2, y0 + 0.3, 0.005), (b - 0.2, y1 - 0.2, 0.005), (a + 0.2, y1 - 0.2, 0.005), (a + 0.2, y0 + 0.3, 0.005)], 0.5)
        for x in (a + 0.04, b - 0.18):                                     # brass posts at the back, nothing at the sides
            p.box(x, x + 0.14, y1 - 0.16, y1, 0, 4.0, "hall_gold")
        p.box(a, b, y1 - 0.12, y1, 0.0, 0.95, "ring"); p.box(a, b, y1 - 0.18, y1, 0.95, 1.07, "hall_gold")
        n = 7
        for i in range(1, n):
            x = a + (b - a) * i / n
            p.box(x - 0.03, x + 0.03, y1 - 0.09, y1 - 0.03, 1.07, 3.6, "hall_gold", skip="tb")
        p.box(a, b, y1 - 0.12, y1, 3.55, 3.72, "hall_gold")
        for i in range(n):                                                 # a fan in every pane, as everywhere in this house
            c, r = a + (b - a) * (i + 0.5) / n, (b - a) / n / 2
            p.wire([(c + r * math.cos(math.radians(g)), y1 - 0.10, 3.2 + r * 0.8 * math.sin(math.radians(g))) for g in range(0, 181, 20)], 0.6)
        p.box(a, b, 0.7, y1, 3.95, 4.12, "hall_gold", bottom="warm_glare"); p.box(a + 0.3, b - 0.3, 0.9, y1 - 0.2, 4.12, 4.36, "navy")
        p.box(b - 0.62, b - 0.40, y1 - 0.24, y1 - 0.12, 1.3, 1.9, "hall_gold")
        for z in (1.45, 1.72):
            p.mark(circle(b - 0.51, z, 0.05, 10), y1 - 0.24, "lamp", 0.01)
    with S.part("light of the lift", lift=0) as p:
        p.mark(rect(x0 + 0.12, x1 - 0.12, 1.07, 3.55), 2.62, "store_glass", 0.0)
        shine(p, 74, 1.2, 3.95, 0.02, 3.2, 3.7)


street(); hall(); well(); rain_column(); right_wing(); carriage(); torn_end()
glass_roof(); plates(); terrace(); right_roof(); resting_train(); lift()
show_window(); street_sign(); umbrella_stand(); hall_things(); well_things(); right_things(); terrace_things(); crew_things(); neighbours(); crew_crane()

if __name__ == "__main__":
    S.save()
