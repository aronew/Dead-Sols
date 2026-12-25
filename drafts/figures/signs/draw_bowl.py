"""bowl: the sign on the red cloth of the noodle stand (picture 'oldtown'): a bowl on its foot, three lines of steam."""
from lib import *
resolution(48.3)                                         # height in the picture: how finely curves are cut
ROWS = {"mid": ["#cf9b6c", 1], "light": ["#e6a883", 1]}
CLOTH = "#7f352d"
MID = 181.7

# three lines of steam: lower end, then the middle line as steps from it (right, down, width), measured in the picture
STEAM = [((171.9, 575.0), [(-.17, 0.0, 2.3), (-.3, -2.0, 2.42), (.7, -4.6, 2.48), (2.68, -7.7, 2.35), (1.6, -10.5, 2.25), (.9, -12.8, 2.12), (1.7, -14.8, 1.8), (3.5, -17.9, .62)]),
         ((181.2, 574.6), [(-.1, 0.1, 2.3), (.1, -1.4, 2.42), (1.4, -3.5, 2.45), (2.45, -5.8, 2.4), (1.5, -8.5, 2.35), (.62, -11.5, 2.25), (1.45, -14.5, 1.95), (3.3, -18.15, .62)]),
         ((190.1, 575.0), [(-.2, 0.1, 2.28), (.2, -1.0, 2.36), (1.35, -3.1, 2.42), (2.18, -5.5, 2.4), (1.25, -8.4, 2.32), (.38, -11.4, 2.2), (1.2, -14.5, 1.9), (3.3, -17.9, .62)])]

def steam(end, steps): return soften(stroke([(end[0] + x, end[1] + y, w) for x, y, w in steps], ends="round"), .42)       # softened: the ends run into the line without an angle

def bowl():
    f = Fig("bowl", "noodle bowl with three lines of steam, the print on the red cloth of the noodle stand in the picture 'oldtown'")
    w, h = 21.55, 20.75
    f.paint("light", shape([(MID - w, 579.7, .5), (MID + w, 579.7, .5), (MID + w - .75, 583.2, .5), (MID - w + .75, 583.2, .5)]))
    f.paint("mid", shape([(MID - h, 584.8, "c"), (MID + h, 584.8, "c"), (MID + 18.2, 590.2), (MID + 13.6, 595.5), (MID + 7.7, 599.2, "c"), (MID - 7.7, 599.2, "c"), (MID - 13.6, 595.5), (MID - 18.2, 590.2)]))
    f.paint("light", shape([(MID - 9.2, 600.6, 1.35), (MID + 9.2, 600.6, 1.35), (MID + 9.2, 603.7, 1.35), (MID - 9.2, 603.7, 1.35)]))
    steam_ = [steam(*v) for v in STEAM]; f.paint("light", *steam_)
    f.make(MID, 603.7, 603.7 - min(g.bounds[1] for g in steam_), fine=.06); return f

if __name__ == "__main__":
    f = bowl(); compare(f, "oldtown", (152, 212, 550, 610), 16, ROWS, CLOTH, os.path.join(HERE, "compare_bowl.png")); show("bowl", ROWS, CLOTH); compare(f, "oldtown", (166, 198, 553, 579), 28, ROWS, CLOTH, os.path.join(WORK, "b_steam.png"))
    im = picture("oldtown"); print("rim", im[581, 180], "body", im[591, 182], "foot", im[602, 182], "steam", im[572, 172], "cloth", im[590, 150])
