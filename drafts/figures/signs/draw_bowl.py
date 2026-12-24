"""bowl: the sign on the red cloth of the noodle stand (picture 'oldtown'): a bowl on its foot, three lines of steam."""
from lib import *
ROWS = {"mid": ["#cf9b6c", 1], "light": ["#e6a883", 1]}
CLOTH = "#7f352d"
MID = 181.7

def steam(x, y):                                                     # one line, used three times; x, y: its lower end
    return stroke([(x, y, 2.2), (x + .1, y - 2.1, 2.7), (x + 1.75, y - 4.7, 2.8), (x + 2.95, y - 7.6, 2.65), (x + 1.75, y - 10.8, 2.45), (x + .95, y - 13.6, 2.3), (x + 1.95, y - 16.2, 1.7), (x + 3.7, y - 18.3, .8)], ends="round")

def bowl():
    f = Fig("bowl", "noodle bowl with three lines of steam, the print on the red cloth of the noodle stand in the picture 'oldtown'")
    w, h = 21.55, 20.75
    f.paint("light", shape([(MID - w, 579.7, .5), (MID + w, 579.7, .5), (MID + w - .75, 583.2, .5), (MID - w + .75, 583.2, .5)]))
    f.paint("mid", shape([(MID - h, 584.8, "c"), (MID + h, 584.8, "c"), (MID + 18.2, 590.2), (MID + 13.6, 595.5), (MID + 7.7, 599.2, "c"), (MID - 7.7, 599.2, "c"), (MID - 13.6, 595.5), (MID - 18.2, 590.2)]))
    f.paint("light", shape([(MID - 9.2, 600.6, 1.35), (MID + 9.2, 600.6, 1.35), (MID + 9.2, 603.7, 1.35), (MID - 9.2, 603.7, 1.35)]))
    f.paint("light", steam(171.9, 575.0), steam(181.2, 574.6), steam(190.1, 575.0))
    f.make(MID, 603.7, 603.7 - 555.4, fine=.06); return f

if __name__ == "__main__":
    f = bowl(); compare(f, "oldtown", (152, 212, 550, 610), 16, ROWS, CLOTH, os.path.join(HERE, "compare_bowl.png")); show("bowl", ROWS, CLOTH)
    im = picture("oldtown"); print("rim", im[581, 180], "body", im[591, 182], "foot", im[602, 182], "steam", im[572, 172], "cloth", im[590, 150])
