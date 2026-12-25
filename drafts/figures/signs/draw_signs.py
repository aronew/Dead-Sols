"""The two upright signs of the harbour: rain_moon (cream, 雨月電機) and sea_city (teal, 海上都市), slanted as in the picture,
and *_front: the same signs seen from the front, for a wall that faces us."""
import sys
from lib import *
resolution(322)                                         # height in the picture: how finely curves are cut
import letters as A

CREAM_ROWS = {"deep": ["#44474d", 1], "mid": ["#5d626a", 1], "light": ["#fbc283", 1], "line": ["#3b3733", 1]}
TEAL_ROWS = {"deep": ["#2c6288", 1], "mid": ["#7ccfdd", 1], "light": ["#a9e7ec", 1], "line": ["#8fe0f0", 1]}
CREAM_WALL, TEAL_WALL = "#26394b", "#17334a"

def move(g, f): return shapely.transform(g, lambda p: np.stack(f(p[:, 0], p[:, 1]), 1))
def about(g, cx, cy, sx, sy, dx=0, dy=0): return affinity.translate(affinity.scale(g, sx, sy, origin=(cx, cy)), dx, dy)

def cream_letters():
    L = {k: A.letter(v) for k, v in A.CREAM.items()}
    L["雨"] = about(L["雨"], 677.7, 153.0, .95, .94, 0, -1.5)
    L["月"] = about(L["月"], 675.5, 216.0, .93, .91, 1.0, -.6)
    return L
def teal_letters(): return {k: A.letter(v) for k, v in A.TEAL.items()}

def rain_moon(extra=.10):
    f = Fig("rain_moon", "upright shop sign, cream with dark letters 雨月電機 (rain moon electric), slanted as on the tower in the picture 'harbour'")
    f.paint("deep", shape([(643.5, 68.4, "c"), (709.0, 93.6, "c"), (709.0, 413.6, "c"), (643.5, 392.0, "c")]))
    f.paint("mid", shape([(643.5, 68.4, "c"), (645.3, 69.1, "c"), (645.3, 392.6, "c"), (643.5, 392.0, "c")]))
    f.paint("light", shape([(660.2, 81.8, "c"), (697.4, 96.0, "c"), (697.4, 104.4, "c"), (660.2, 90.2, "c")]),
            shape([(651.0, 95.8, "c"), (704.0, 115.8, "c"), (704.0, 389.2, "c"), (651.0, 371.2, "c")]),
            shape([(656.1, 383.8, "c"), (699.4, 398.4, "c"), (699.4, 408.2, "c"), (656.1, 393.9, "c")]))
    f.paint("line", *[move(g, lambda x, y: (x, y + extra * (x - 677.5))) for g in cream_letters().values()])
    f.make(676.2, 413.6, 413.6 - 68.4, fine=.05); return f

def sea_city():
    f = Fig("sea_city", "upright sign of blue glass with bright letters 海上都市 (city on the sea), slanted as on the tower in the picture 'harbour'")
    f.paint("deep", shape([(1566.8, 126.4, "c"), (1623.2, 95.0, "c"), (1629.0, 489.8, "c"), (1571.2, 494.6, "c")]))
    f.paint("line", shape([(1566.8, 126.4, "c"), (1568.0, 125.7, "c"), (1571.4, 494.6 - .02, "c"), (1569.0, 494.8, "c")]))
    f.paint("mid", shape([(1573.0, 135.6, "c"), (1617.2, 109.6, "c"), (1617.2, 118.4, "c"), (1573.0, 146.4, "c")]))
    f.paint("light", *teal_letters().values(), shape([(1577.0, 446.0, "c"), (1622.6, 404.0, "c"), (1622.8, 416.2, "c"), (1577.2, 457.8, "c")]),
            shape([(1577.3, 469.8, "c"), (1623.0, 427.6, "c"), (1623.2, 439.4, "c"), (1577.5, 481.2, "c")]))
    f.paint("mid", shape([(1593.6, 487.2, "c"), (1623.4, 462.2, "c"), (1623.6, 477.4, "c")]))
    f.make(1598.0, 494.7, 494.7 - 95.0, fine=.05); return f

WIDER = 1.28                                       # the picture sees the signs from the side; from the front they are so much wider

def rain_moon_front():
    f = Fig("rain_moon_front", "the shop sign 雨月電機 of rain_moon seen from the front, for a wall that faces us")
    X = lambda x: (x - 677.5) * WIDER
    f.paint("deep", box(X(643.5), 81.0, X(709.0), 403.0)); f.paint("mid", box(X(643.5), 81.0, X(644.6), 403.0))
    f.paint("light", box(X(660.0), 88.8, X(695.0), 97.2), box(X(651.0), 105.8, X(704.0), 380.2), box(X(658.0), 390.8, X(697.0), 400.6 - 3.2 + 2.2))
    f.paint("line", *[move(g, lambda x, y: (X(x) + 1.0, y - .14 * (x - 677.5) + 0.6)) for g in cream_letters().values()])
    f.make(0, 403.0, 322.0, fine=.05); return f

def sea_city_front():
    f = Fig("sea_city_front", "the glass sign 海上都市 of sea_city seen from the front, for a wall that faces us")
    X = lambda x: (x - 1598.0) * WIDER; lean = {"海": .53, "上": .47, "都": .485, "市": .43}
    f.paint("deep", box(X(1569.4), 110.0, X(1626.6), 492.0)); f.paint("line", box(X(1569.4), 110.0, X(1571.0), 492.0))
    f.paint("mid", box(X(1576.0), 121.6, X(1620.0), 131.0))
    f.paint("light", *[move(g, lambda x, y, k=lean[n]: (X(x) + .6, y + k * (x - 1598.0))) for n, g in teal_letters().items()])
    up = lambda pts: Polygon([(X(x), y + .36 * (x - 1598.0)) for x, y in pts])
    f.paint("light", up([(1576.0, 446.9), (1620.0, 406.4), (1620.0, 418.6), (1576.0, 458.9)]), up([(1576.0, 471.0), (1620.0, 430.4), (1620.0, 442.2), (1576.0, 482.6)]))
    f.paint("mid", up([(1590.6, 487.2 + 1.5), (1620.0, 464.8 - 1.9), (1620.0, 478.1)]))
    f.make(0, 492.0, 382.0, fine=.05); return f

if __name__ == "__main__":
    f = rain_moon(); g = sea_city(); rain_moon_front(); sea_city_front()
    compare(f, "harbour", (632, 720, 60, 420), 4, CREAM_ROWS, CREAM_WALL, os.path.join(HERE, "compare_rain_moon.png"))
    compare(g, "harbour", (1556, 1640, 88, 500), 4, TEAL_ROWS, TEAL_WALL, os.path.join(HERE, "compare_sea_city.png"))
    show("rain_moon", CREAM_ROWS, CREAM_WALL); show("sea_city", TEAL_ROWS, TEAL_WALL)
    show("rain_moon_front", CREAM_ROWS, CREAM_WALL); show("sea_city_front", TEAL_ROWS, TEAL_WALL)
