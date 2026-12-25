"""android_small: the pale, bald android on the small pink screen (picture 'oldtown'), head in profile to the right, long neck, shoulders, narrow waist.
In the picture she is 115 pixels high and only a pale silhouette with five soft lines. The silhouette here is the measured one;
cap line, earpiece, closed eye, neck joints and the jointed waist are drawn into it in the manner of the large android."""
from lib import *
resolution(115)                                         # height in the picture: how finely curves are cut
ROWS = {"deep": ["#b892ad", 1], "mid": ["#d9b9ce", 1], "light": ["#e3c7da", 1], "line": ["#f3deeb", 1]}
FOOT = 706.0
xy = lambda L: [(p[0], p[1]) for p in L]
# ---- outer contour, measured (edge of the pale shape), from the notch behind the ear over the skull to the front arm
SKULL = [(1018.95, 613.3), (1018.6, 609.2), (1018.6, 604.8), (1019.4, 600.4), (1021.2, 596.2), (1024.4, 592.7), (1029.4, 591.0), (1034.4, 591.9), (1038.8, 594.9), (1041.6, 599.8), (1042.85, 605.2)]
FACE = [(1042.95, 609.0), (1043.25, 611.3), (1044.35, 613.2), (1045.6, 615.0), (1046.3, 616.5), (1046.0, 617.9), (1045.1, 619.5), (1044.75, 620.9), (1045.0, 622.2), (1044.95, 623.2), (1044.5, 624.05), (1044.85, 624.95), (1044.6, 626.1), (1044.05, 627.5), (1044.1, 629.4), (1044.2, 631.2), (1043.5, 633.0), (1041.8, 633.95), (1039.2, 634.1)]
THROAT = [(1036.9, 634.2), (1035.4, 635.7), (1034.5, 638.8), (1033.9, 642.4), (1033.65, 646.2), (1033.95, 650.0), (1034.95, 653.6), (1036.7, 656.8), (1038.8, 659.2), (1040.8, 661.8), (1042.4, 665.0), (1043.6, 669.0), (1044.2, 673.6), (1044.45, 680.0), (1044.5, 690.0), (1044.6, 700.0), (1044.65, 712.0)]
SHELL = [(1017.05, 614.35), (1017.5, 617.0), (1018.5, 620.6), (1019.8, 623.6), (1021.3, 625.05), (1023.0, 624.9), (1024.2, 624.3)]
NAPE = [(1024.4, 627.2), (1024.95, 630.6), (1025.2, 634.4), (1025.0, 638.4), (1024.2, 642.6), (1022.9, 646.8), (1021.3, 650.8), (1019.6, 654.8), (1018.1, 658.8), (1016.9, 662.8), (1016.35, 667.0), (1016.4, 671.6), (1017.0, 677.0)]
ARM_L = [(1019.75, 677.6), (1020.75, 671.6), (1021.5, 665.4), (1021.95, 660.4), (1022.45, 655.6)]                        # inner side of the back arm, upwards
WAIST_L = [(1022.7, 656.0), (1022.75, 660.2), (1023.2, 665.4), (1024.3, 671.2), (1025.7, 676.6), (1027.2, 682.0), (1028.4, 688.0), (1028.9, 695.0)]
WAIST_R = [(1033.9, 695.0), (1034.4, 689.0), (1035.7, 684.2), (1037.6, 679.8), (1039.4, 675.6), (1040.1, 671.2), (1039.8, 667.0), (1038.8, 663.2)]        # upwards
ARM_R = [(1039.05, 663.0), (1040.15, 667.0), (1040.7, 671.6), (1041.0, 677.0), (1041.3, 684.0), (1041.4, 694.0)]                                            # inner side of the front arm, downwards

def edge(points, *widths, close=False):
    n = len(points) - 1; s, w = zip(*widths); return stroke([(p[0], p[1], float(np.interp(i / n, s, w))) for i, p in enumerate(points)])

def android():
    f = Fig("android_small", "pale bald android, head in profile to the right, long neck with joints, shoulders, narrow jointed waist; from the small pink screen in the picture 'oldtown'")
    frame = box(900, 500, 1200, FOOT)
    body = shape([(1018.95, 613.7, "c")] + SKULL[1:] + FACE + THROAT [:-1] + [(1044.65, FOOT + 6, "c"), (1041.4, FOOT + 6, "c")] + ARM_R[::-1] + [(1037.0, 659.8, "c")] + WAIST_R[::-1] + [(1033.8, FOOT + 2, "c"), (1029.0, FOOT + 2, "c")] + WAIST_L[::-1] + [(1023.5, 651.2, "c")]
                 + ARM_L[::-1] + [(1018.5, 684.8, "c")] + NAPE[::-1] + [(1024.2, 624.3, "c")] + SHELL[-2:0:-1] + [(1017.05, 614.3, "c")])
    f.paint("mid", body)
    # ---- face plate lighter than the cap; its edge runs from the brow over the temple to the ear and down the jaw
    face = shape([(1042.3, 602.4, "c"), (1050.0, 602.0, "c"), (1050.0, 640.0, "c"), (1036.6, 634.15, "c"), (1033.0, 632.55), (1030.0, 630.4), (1027.4, 627.9), (1025.6, 625.4, "c"), (1026.9, 621.8), (1028.8, 618.6, "c"), (1030.6, 615.6, "c"), (1031.25, 614.6, "c"), (1031.75, 612.0), (1033.6, 608.2), (1037.0, 604.2)])
    f.paint("light", face.intersection(body))
    # ---- neck: lit front, arms lit
    f.paint("light", shape([(1036.9, 634.0, "c"), (1034.1, 635.4), (1032.8, 639.2), (1032.2, 643.6), (1032.2, 647.8), (1033.1, 652.0), (1035.0, 655.7), (1037.4, 658.0, "c"), (1040.0, 656.0, "c"), (1038.0, 640.0, "c")]).intersection(body))
    f.paint("light", shape([(1040.4, 671.6, "c"), (1039.95, 667.0), (1038.9, 663.1), (1037.0, 659.8), (1035.8, 657.6, "c"), (1050.0, 656.0, "c"), (1050.0, 712.0, "c"), (1040.0, 712.0, "c"), (1040.6, 684.0)]).intersection(body))
    f.paint("light", shape([(1022.3, 660.0, "c"), (1022.6, 655.8), (1023.5, 651.8), (1024.0, 648.2), (1024.4, 644.6), (1024.75, 640.0, "c"), (1012.0, 640.0, "c"), (1012.0, 690.0, "c"), (1020.6, 690.0, "c"), (1022.0, 668.0)]).intersection(body))
    # ---- soft dark lines of the picture: jaw, neck, collar; and the seams beside the arms
    f.paint("deep", stroke([(1024.9, 625.0, .1), (1027.0, 627.7, .4), (1029.8, 630.3, .65), (1033.0, 632.55, .7), (1036.6, 634.1, .2)]),
            stroke([(1032.9, 636.6, .1), (1031.9, 641.0, .5), (1031.7, 646.0, .6), (1032.3, 650.6, .45), (1033.6, 654.2, .1)]),
            stroke([(1023.6, 649.7, .1), (1026.8, 650.7, .45), (1030.2, 652.9, .75), (1033.2, 655.5, .75), (1036.0, 657.5, .4), (1037.6, 658.3, .1)]),
            stroke([(1022.6, 655.6, .3), (1023.1, 652.6, .35), (1024.0, 650.4, .1)]), stroke([(1038.8, 662.8, .3), (1037.4, 660.2, .35), (1035.8, 658.2, .1)]))
    # ---- cap: front edge and side line; edge of the shell behind the ear
    f.paint("deep", stroke([(1042.7, 602.2, .1), (1040.0, 602.9, .4), (1037.0, 604.2, .45), (1033.6, 608.2, .45), (1031.75, 612.0, .42), (1031.2, 614.6, .36)]), stroke([(1019.3, 609.6, .1), (1022.6, 607.0, .4), (1027.0, 605.2, .4), (1031.4, 604.7, .35), (1035.6, 605.2, .1)]),
            stroke([(1019.0, 613.6, .1), (1020.6, 615.8, .4), (1022.3, 619.0, .45), (1023.6, 622.4, .35), (1024.3, 624.6, .1)]))
    # ---- earpiece, as much turned as the head
    E = (1027.9, 615.6)
    f.paint("deep", ellipse(*E, 3.55, 4.75)); f.paint("light", ellipse(*E, 3.2, 4.4)); f.paint("deep", ellipse(*E, 2.3, 3.2)); f.paint("light", ellipse(*E, 1.9, 2.7))
    # ---- closed eye, brow, nostril, mouth
    f.paint("deep", stroke([(1035.1, 608.6, .1), (1037.0, 607.7, .35), (1039.2, 607.5, .45), (1041.2, 608.2, .1)]), stroke([(1036.7, 611.3, .1), (1038.0, 612.2, .4), (1039.7, 612.6, .55), (1041.2, 612.2, .45), (1042.1, 611.5, .1)]),
            ellipse(1044.8, 618.75, .2, .36, 30), stroke([(1042.0, 625.0, .1), (1043.0, 624.5, .35), (1044.0, 624.2, .25), (1044.7, 624.05, .1)]))
    # ---- joints: three rings on the lit front of the neck, two cables, the waist
    f.paint("deep", *[stroke([(x0, y, .1), ((x0 + x1) / 2, y + .55, .35), (x1, y + 1.0, .2)]) for x0, x1, y in ((1032.6, 1035.0, 640.0), (1032.3, 1034.4, 643.6), (1032.3, 1034.3, 647.2))],
            stroke([(1026.9, 629.6, .1), (1027.4, 636.0, .35), (1027.1, 643.0, .35), (1026.2, 649.6, .1)]), stroke([(1029.4, 632.2, .1), (1029.6, 638.4, .35), (1029.6, 645.0, .35), (1030.0, 651.6, .1)]))
    f.paint("deep", *[stroke([(1028.0, y, .3), (1031.4, y + .5, .4), (1035.0, y, .3)]).intersection(body) for y in (690.4, 693.8, 697.2, 700.6, 704.0)])
    # ---- bright rim
    f.paint("line", *[g.intersection(body) for g in (edge(SKULL + FACE[:1], (0, .1), (.2, .5), (.5, .8), (.85, .8), (1, .7)), edge(SKULL[-1:] + FACE, (0, .7), (.3, .6), (.7, .6), (1, .1)))])
    f.paint("line", edge(NAPE + [(1018.5, 684.8)], (0, .1), (.3, .7), (.7, .9), (1, .1)).intersection(body), edge(THROAT[1:], (0, .1), (.2, .6), (.6, .9), (1, .9)).intersection(body), edge([(1017.1, 614.4)] + SHELL[1:], (0, .3), (.4, .7), (1, .1)).intersection(body))
    inside = body.intersection(frame); f.coat = [(t, g.intersection(inside)) for t, g in f.coat]
    f.make(1031.2, FOOT, FOOT - 591.0, fine=.07, crumb=10, thin=.4,
           bends=[{"what": "head", "at": [-0.015, 0.5], "way": [0.05, 1], "long": 0.35, "degrees": 0.8, "seconds": 13, "late": 0.3}]); return f

def screen(x0, x1, y0, y1, k):
    H, W = int((y1 - y0) * k), int((x1 - x0) * k); g = np.empty((H, W, 3), np.float32); g[:] = (116, 118, 148); y = np.linspace(y0, y1, H)[:, None, None]; t = np.clip((y - 590) / 105, 0, 1); v = np.float32([177, 138, 172]) * (1 - t) + np.float32([210, 168, 198]) * t
    m = np.zeros((H, W), np.uint8); P = [(1013.0, 561.6), (1050.4, 565.6), (1050.4, 706.4), (1013.0, 706.4)]; cv2.fillPoly(m, [np.int32([((x - x0) * k, (y - y0) * k) for x, y in P])], 1)
    return np.where(m[..., None] > 0, np.broadcast_to(v, g.shape), g).astype(np.float32)

if __name__ == "__main__":
    f = android(); W = os.path.join(WORK, "s_{}.png").format
    B = (1008, 1056, 582, 708); compare(f, "oldtown", B, 14, ROWS, screen(*B, 14), os.path.join(HERE, "compare_android_small.png"))
    B = (1014, 1050, 588, 640); compare(f, "oldtown", B, 22, ROWS, screen(*B, 22), W("head"))
    B = (1024, 1040, 602, 626); compare(f, "oldtown", B, 44, ROWS, screen(*B, 44), W("ear"))
    show(f.name, ROWS, "#b98fb2", 1400)
