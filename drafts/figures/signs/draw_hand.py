"""hand: the glowing mechanical hand in the window of the limb shop (picture 'oldtown'), without its plinth.
Fingers are drawn from their middle lines and cut at the joints; the ink lies under everything and shows in the gaps."""
from lib import *
resolution(103)                                         # height in the picture: how finely curves are cut
ROWS = {"deep": ["#87705c", 1], "mid": ["#d2a27a", 1], "light": ["#f6d8a0", 1], "line": ["#2c1b10", 1]}
GLASS = "#99673a"

FINGERS = {  # middle line from the base to the tip with the width, and where the joints cut it (height, slant); the lowest cut is the end of the finger
    "little": ([(1322.35, 654.0, 3.5), (1322.75, 646.0, 3.9), (1323.6, 636.0, 3.9), (1325.0, 630.0, 3.5), (1326.4, 626.7, 2.7)], [(651.3, -.12), (646.2, -.2), (635.3, -.2)]),
    "ring": ([(1329.4, 646.0, 4.3), (1330.3, 635.0, 4.1), (1331.9, 627.0, 3.8), (1333.9, 620.0, 3.3), (1335.1, 616.9, 2.5)], [(643.6, -.05), (633.8, -.1), (626.4, .1)]),
    "middle": ([(1335.6, 645.0, 4.5), (1336.9, 634.0, 4.3), (1338.6, 627.0, 4.0), (1341.0, 620.0, 3.6), (1342.2, 617.3, 2.8)], [(642.7, .06), (633.5, .1), (626.7, .2)]),
    "index": ([(1342.1, 646.0, 4.1), (1343.4, 635.0, 3.9), (1344.9, 629.0, 3.6), (1346.6, 624.0, 3.2), (1347.4, 622.4, 2.7)], [(643.6, .1), (634.4, .15), (628.6, .3)]),
    "thumb": ([(1348.6, 656.6, 3.9), (1350.0, 650.6, 4.0), (1351.6, 645.0, 3.8), (1353.2, 640.0, 3.1), (1353.8, 638.3, 2.5)], [(653.9, .55), (645.7, .15)])}

def finger(line_, joints, gap=.86):
    whole = soften(stroke(line_, ends="round"), .5); P = np.array([p[:2] for p in line_]); cuts = []
    for n, (y, s) in enumerate(joints):
        x = float(np.interp(-y, -P[:, 1], P[:, 0])); cuts.append(stroke([(x - 4, y - 4 * s, gap), (x, y + (.5 if n else .2), gap * 1.05), (x + 4, y + 4 * s, gap)]))
        if n == 0: end = Polygon([(x - 6, y - 6 * s), (x + 6, y + 6 * s), (x + 6, y + 40), (x - 6, y + 40)])
    return whole.difference(end), whole.difference(shapely.union_all(cuts + [end]))

def hand():
    f = Fig("hand", "glowing mechanical hand on its forearm, back of the hand to us, from the window of the limb shop in the picture 'oldtown'")
    F = {k: finger(*v) for k, v in FINGERS.items()}
    palm = shape([(1320.62, 651.6, "c"), (1320.6, 656.4), (1321.5, 662.0), (1323.2, 667.2), (1325.1, 671.0, "c"), (1327.8, 669.4), (1331.4, 668.5), (1335.2, 669.4), (1338.0, 671.2, "c"), (1343.9, 671.2, "c"),
                  (1347.2, 666.0), (1349.75, 660.3), (1350.85, 655.55, "c"), (1347.2, 653.6, "c"), (1346.9, 655.4), (1346.75, 657.7, "c"), (1345.8, 654.8), (1345.0, 651.8), (1344.5, 648.4), (1343.8, 646.0), (1341.2, 644.3), (1339.0, 645.0), (1337.6, 647.0, "c"),
                  (1336.5, 644.8), (1333.9, 643.4), (1331.7, 644.4), (1330.8, 646.6, "c"), (1329.9, 645.0), (1328.0, 644.3), (1326.0, 645.4), (1325.2, 648.0), (1324.9, 651.3, "c")])
    arm = Polygon([(1324.7, 681.3), (1342.9, 681.3), (1345.2, 709.8), (1320.8, 709.8)])
    band = shape([(1324.2, 671.6, 1.0), (1344.4, 671.6, 1.4), (1345.0, 680.6, 1.4), (1323.6, 680.6, 1.4)]).union(ellipse(1325.0, 675.7, 2.6, 3.7)).union(ellipse(1341.9, 676.6, 3.3, 4.3))
    # ink: an even contour, a little heavier to the right and below on the outer side
    heavy = lambda g: g.buffer(1.0).union(affinity.translate(g, .4, .25).buffer(1.05))
    inner = [F[k][0].buffer(1.0) for k in ("little", "ring", "middle")]
    web = Polygon([(1321, 640), (1327, 628), (1337, 628), (1341.5, 630), (1344.6, 642), (1345.2, 653), (1322, 653)])
    ink = shapely.union_all(inner + [heavy(F["index"][0]), heavy(F["thumb"][0]), heavy(shapely.union_all([palm, arm, band])), web])
    side = shape([(1344.0, 640.0, "c"), (1346.2, 640.0, "c"), (1345.95, 645.0), (1346.3, 650.4, "c"), (1344.0, 650.0, "c")]); base = shape([(1319.72, 709.0, "c"), (1346.7, 709.0, "c"), (1346.85, 711.6, .7), (1319.5, 711.6, .7)])
    ink = shapely.union_all([ink, side, base])
    ink = soften(max(polys(Polygon(ink.buffer(.62).buffer(-.62).exterior).buffer(-.35).buffer(.35)), key=lambda g: g.area), .3); f.paint("line", ink)
    # back of the hand
    f.paint("mid", palm)
    f.paint("deep", shape([(1353.0, 655.2, "c"), (1348.7, 658.4, "c"), (1345.2, 661.4), (1341.6, 666.2), (1338.4, 671.6, "c"), (1345.0, 672.4, "c"), (1352.0, 662.0, "c")]).intersection(palm))
    f.paint("light", shape([(1320.0, 651.0, "c"), (1324.1, 651.0, "c"), (1323.4, 656.0), (1324.0, 662.6), (1325.9, 669.0), (1326.0, 671.4, "c"), (1322.0, 671.4, "c"), (1319.0, 660.0, "c")]).intersection(palm))
    f.paint("light", shape([(1346.6, 652.0, "c"), (1352.0, 655.0, "c"), (1350.6, 657.0, "c"), (1348.5, 658.0), (1346.75, 659.6, "c")]).intersection(palm))                                              # base of the thumb
    # the row of knuckles: one light piece with three bumps, creases below it
    knuckles = shape([(1324.0, 650.8, "c"), (1324.0, 641.0, "c"), (1346.0, 641.0, "c"), (1346.0, 651.6, "c"), (1341.2, 652.4, "c"), (1340.4, 650.4), (1338.4, 649.0), (1335.0, 649.0), (1331.6, 648.7), (1328.4, 649.4)])
    f.paint("light", knuckles.intersection(palm))
    f.paint("line", stroke([(1326.6, 650.3, .1), (1328.6, 650.2, .95), (1330.6, 649.2, .1)]), stroke([(1332.4, 649.1, .1), (1335.0, 649.8, .9), (1338.2, 649.8, 1.0), (1340.4, 651.3, .9), (1342.2, 652.9, 1.05), (1344.6, 652.6, .1)]),
            stroke([(1330.85, 643.9, 1.1), (1330.85, 645.6, .72), (1330.95, 648.5, .08)]), stroke([(1337.5, 644.2, 1.3), (1337.5, 645.9, .8), (1337.6, 648.5, .08)]))
    f.paint("deep", stroke([(1325.75, 652.2, .08), (1326.6, 656.6, .95), (1327.6, 661.0, .9), (1328.9, 665.4, .1)]), stroke([(1333.95, 651.4, .08), (1333.3, 656.4, .95), (1332.7, 661.0, .9), (1331.7, 665.4, .1)]),
            stroke([(1340.5, 653.2, .08), (1338.4, 657.0, .95), (1336.6, 660.6, .9), (1335.0, 664.8, .1)]))
    # fingers: light, with a narrow shaded side to the right
    for k, (whole, g) in F.items():
        far = soften(stroke([(x, y, w) for x, y, w in FINGERS[k][0]], ends="round"), .5); f.paint("mid", g); f.paint("light", g.intersection(affinity.translate(far, -1.05, -.1)))
    # wrist: collar, plate, two pins
    f.paint("light", stroke([(1326.9, 671.7, .1), (1329.0, 670.5, 1.0), (1331.5, 670.0, 1.25), (1334.0, 670.5, 1.0), (1336.2, 671.7, .1)]))
    f.paint("light", shape([(1327.4, 673.0, 1.1), (1335.5, 672.8, 1.1), (1334.5, 679.3, 1.5), (1328.5, 679.4, 1.5)]))
    f.paint("mid", stroke([(1329.3, 677.8, .12), (1331.4, 675.8, .9), (1333.6, 677.8, .12)]))
    f.paint("light", ellipse(1324.9, 675.7, 1.35, 2.25)); f.paint("deep", shape([(1336.9, 672.8, .5), (1339.0, 672.8, .5), (1338.2, 679.6, .5), (1336.1, 679.6, .5)]))
    f.paint("light", ellipse(1341.8, 676.6, 1.9, 2.75)); f.paint("mid", ellipse(1342.1, 677.2, 1.05, 1.6))
    # forearm: four facets, slot, two marks
    f.paint("mid", arm)
    f.paint("light", Polygon([(1324.7, 681.3), (1326.2, 681.3), (1323.9, 709.8), (1320.8, 709.8)]))
    f.paint("deep", Polygon([(1336.3, 681.3), (1342.9, 681.3), (1345.2, 709.8), (1335.9, 709.8)]))
    f.paint("mid", Polygon([(1340.0, 687.4), (1343.2, 684.8), (1345.2, 709.8), (1341.0, 709.8), (1340.2, 700.0)]))
    f.paint("line", stroke([(1342.9, 684.4, .3), (1339.9, 686.9, 1.3, "c"), (1339.9, 694.0, 1.4), (1340.2, 700.0, 1.2), (1340.7, 706.4, .1)]), ellipse(1327.0, 685.9, .62), stroke([(1326.7, 700.9, .3), (1327.4, 702.4, .95), (1327.9, 703.8, .2)]))
    x0, y0, x1, y1 = ink.bounds; f.make(1334.0, y1, y1 - y0, fine=.06, crumb=20, thin=.4); return f

if __name__ == "__main__":
    f = hand(); compare(f, "oldtown", (1310, 1364, 608, 718), 11, ROWS, GLASS, os.path.join(HERE, "compare_hand.png")); show("hand", ROWS, GLASS)
