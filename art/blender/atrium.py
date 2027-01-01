"""The second place of the White Towers: one white tower that is hollow. It stands in still water. One goes in through its hall, up past offices behind
glass, up its outer wall on the hanging platform of the window cleaners, over a garden on its roof, and falls sixteen cells through the shaft of
light in its middle, past long feathers that hang still on threads, to a round pool. REBUILD=1 art/place.sh atrium

Its grid is game/rooms/atrium_01.json. x and height are the cells of the room, height 0 is the white floor over the water.
  atrium_hall.py   the hall               atrium_shaft.py   the shaft of light      atrium_wings.py  what hangs in it
  atrium_far.py    the towers and the globe   atrium_people.py  the people          atrium_trees.py  the trees
  atrium_desk.py   the people at work         atrium_parts.py  the tools
"""
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from place_kit import Place
import atrium_parts as K
import atrium_people as P
import atrium_trees as T
from atrium_parts import C, F, N, circle, flat, lamp, lift_arrows, lines, offices, rect, roof

S = Place("atrium", seed=92, palette="towers")
S.wide(100)
S.doors(1, 100, 2)
WATER = -0.25
K.use(S)
import atrium_far
import atrium_hall
import atrium_shaft

GAL = 7                                                                    # the gallery of the offices
BACK = 9.0                                                                 # how deep the lower tower is


def who(*a, **how):
    P.somebody(S, *a, **how)


def way_in():
    """The white bridge over the still water, and the porch under the hanging platform."""
    how = dict(top=C + "deck", side=C + "front", lip=C + "edge", ramp=C + "deck_m")
    with S.part("bridge", floor=1) as p:
        p.ground([(-34, 1), (21, 1), (24, 0), (26, 0)], F, 2.4, deep=.62, **how)
    lines("bridge, joints", C + "front", [([(x, F + .13, 1.004), (x, 2.38, 1.004)], .45) for x in range(-20, 20, 5)], floor=1)
    with S.part("bridge, feet", cast=0) as p:
        for x in range(-30, 20, 6):
            p.box(x - .3, x + .3, -.9, 1.9, -.6, .36, C + "grey", skip="tblrk")
    with S.part("lamps of the bridge", cast=0) as p:
        for x in (4.4, 11.0, 17.4):
            lamp(p, x, 2.05, 1)
    K.pane_rail("rail of the bridge", 7.6, 15.2, 2.28, 1)
    who("one looks at the globe", "look", 9.2, 2.1, 1, 1.80, 1, coat="coat_t", legs="trousers", hair="hair_b", skin="skin_c")
    who("two on the bridge, one tells", "talk", 13.2, 1.9, 1, 1.84, 1, coat="coat_s", legs="trousers", hair="hair", skin="skin"); who("two on the bridge, one listens", "cup", 14.5, 1.9, 1, 1.70, -1, coat="coat_v", legs="trousers", hair="hair_g", skin="skin_b")
    with S.part("porch", floor=1) as p:
        p.box(19, 24.0, F, 3.2, 6, 7, C + "white", bottom=C + "belly", top=C + "deck", skip="r")
    with S.part("porch, light", sun=0, cast=0, line=0) as p:
        p.box(19.1, 33, F - .01, F, 6.12, 6.22, C + "cyan", skip="k")
    with S.part("mast", tuck=1) as p:                                      # the platform climbs along a slim white tower of its own, with a strip of windows
        p.box(19.08, 19.92, F, -.6, 7, 34, C + "white", left=C + "shade_w", right=C + "wall_l", skip="b")
    K.window_slot("mast, windows", 19.36, 19.66, 7.9, 34, every=1.15, seed_=14, much=.5, lit=(5, 11, 12))
    with S.part("mast, foot", cast=0) as p:
        p.box(19.2, 19.8, 1.9, 2.35, 1, 6, C + "white", left=C + "shade_w", skip="tb")


def mast_signs():
    for when, way, z in ((1, "up", 11.2), (2, "down", 19.4)):
        K.arrow_sign(f"mast, sign {way}", 19.5, z, way, when, F, .62)
    K.arrow_sign("pier, sign up", 24.5, 12.5, "up", 1, F, .62); K.arrow_sign("pier, sign to the offices", 24.5, 12.5, "right", 2, F, .62)


def platform():
    """The window cleaners' platform: a white cradle on two cables."""
    with S.part("platform", lift=0, sun=0, cast=0) as p:
        p.box(20.06, 23.985, F, 1.5, GAL - .26, GAL, C + "white_b", left=C + "wall_l", bottom=C + "grey", skip="r")
        p.wires.append((len(p.v) - 3, len(p.v) - 1, 5e-4))                   # no ink on the edge it pushes against the floors: it would show through their rim
    lift_arrows("platform", 0, (21.1, 22.0, 22.9), GAL, .22, 1)
    with S.part("platform, rail", lift=0, sun=0, cast=0, line=.7, clean=1) as p:
        p.railing(20.2, 23.8, 1.4, GAL, C + "steel_p", 1.15, 1.8, .045)
    with S.part("platform, cables", lift=0, sun=0, cast=0, line=0, clean=1) as p:
        for x in (20.4, 23.6):
            p.box(x - .03, x + .03, 1.38, 1.42, GAL + 1.1, 34, C + "rib", skip="tb")
    with S.part("platform, bucket", lift=0, sun=0, cast=0, line=.6, clean=1) as p:  # what the cleaners left on it
        p.cyl((20.75, 1.05, GAL), (20.75, 1.05, GAL + .42), .17, C + "yellow", 14, r2=.21)
        p.box(21.20, 21.84, 1.20, 1.30, GAL, GAL + .09, C + "coat_t"); p.tube([(21.52, 1.25, GAL + .09), (21.70, 1.35, GAL + 1.42)], .034, C + "white_b", 8)          # a wiper with a long handle, leaning against the rail


def globe_in_the_glass(a, b, lo, hi):
    """The globe over the water as the clean panes show it: narrower, most of its light lost in the blue of the glass, and broken where one pane ends and the next begins, because no two stand quite alike."""
    here = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "source", "holo"); d = json.load(open(os.path.join(here, "globe.json"))); pts = d["points"]
    cx, cz, r, wide = 27.42, 14.13, .80, .80; joint = [a + (b - a) * i / 4 for i in range(3)]

    def put(p, q, y, mat):                                                   # q: an outline in shares of the radius
        for n, (u, v) in enumerate(zip(joint, joint[1:])):
            o = K.inside([(cx - wide * r * x, cz + r * z + (.05 if n % 2 else -.05)) for x, z in q], rect(u + .02, v - .02, lo + .02, hi - .02))
            if len(o) > 2:
                p.mark(o if sum(o[i - 1][0] * o[i][1] - o[i][0] * o[i - 1][1] for i in range(len(o))) > 0 else o[::-1], y, mat, 0)
    with S.part("glass of the cleaner, globe", sun=0, cast=0, line=0) as p:
        for f in d["faces"]:
            v = [K.Vector(pts[i]) for i in f["at"]]; n = K.Vector()
            for i in range(len(v)):
                n += v[i].cross(v[(i + 1) % len(v)])
            if n.y < -1e-7:
                put(p, [(2 * w.x, 2 * (w.z - .5)) for w in v], F - .016, N + dict(deep="glow_d", mid="glow_m", light="glow", line="glow_l")[f["tone"]])
        ring = json.load(open(os.path.join(here, "globe_ring.json")))["points"]; m = [tuple(sum(q[i] for q in ring[j:j + 6]) / 6 for i in range(3)) for j in range(0, len(ring), 24)]; m = [(2 * x, y, 2 * (z - .5)) for x, y, z in m]
        for i, (xb, yb, zb) in enumerate(m):
            xa, ya, za = m[i - 1]; l = math.dist((xa, za), (xb, zb)) / .030 or 1; u, w = -(zb - za) / l, (xb - xa) / l
            if not (ya > 0 and xa * xa + za * za < 1.0 and xb * xb + zb * zb < 1.0):
                put(p, [(xa + u, za + w), (xa - u, za - w), (xb - u, zb - w), (xb + u, zb + w)], F - .019, N + "glow_w")
    with S.part("glass of the cleaner, stripes", sun=0, cast=0, line=0) as p:
        for u, w in ((25.9, .20), (26.35, .07), (27.5, .42), (28.15, .09)):
            p.mark(K.inside([(u, lo), (u + w, lo), (u + w + .8, hi), (u + .8, hi)], rect(a, b, lo, hi)), F - .022, N + "sheen", 0)


def facade():
    """The band of offices over the gallery, the wall one rides up along. One of the cleaners is at work on it: behind him the glass is clear again and the amber globe
    stands in it, before him it is still white with dust."""
    with S.part("band of offices", tuck=1) as p:
        p.box(24, 58, F, BACK, 13, 15.2, C + "white", left=C + "shade_w", bottom=C + "belly", skip="tk"); p.box(24, 25, F, 4.4, 12, 13, C + "white", left=C + "shade_w", bottom=C + "belly", skip="tk")
    offices("band of offices, windows", 34.6, 57, 13.4, 14.9, F, ((2, 3), (7, 7), (9, 10)), 2.0, .7, 5, ("band 0", "band 1", "band 2"), 13.2, .92)
    lines("band of offices, joints", C + "front", [([(x, F - .005, 13.02), (x, F - .005, 15.12)], .5) for x in (25.3, 34.3, 57.5)], sun=0)
    a, b, lo, hi = 25.7, 33.9, 13.22, 15.0
    with S.part("glass of the cleaner", sun=0, cast=0, line=.7) as p:
        p.mark(rect(a, b, lo, hi), F - .01, C + "far_glass", 0)
    globe_in_the_glass(a, b, lo, hi)
    edge = [(29.05 + 1.15 * math.cos(t), 13.95 + 1.15 * math.sin(t)) for t in (math.radians(-44 + 9 * i) for i in range(12))]          # as far as his arm has come
    edge = [(edge[0][0], lo)] + [(u, v) for u, v in edge if lo < v < hi] + [(edge[-1][0], hi)]
    with S.part("glass of the cleaner, dusty", sun=0, cast=0, line=0) as p:
        p.mark([(b, lo), (b, hi)] + edge[::-1], F - .024, C + "mir_t", 0)
        for i, (u, z, w) in enumerate(((30.6, 14.55, 1.3), (32.1, 13.75, 1.2), (30.9, 13.5, .7), (32.7, 14.6, .9))):
            p.mark([(u, z), (u + w, z + .10), (u + w - .1, z + .17), (u + .1, z + .07)], F - .026, C + "tube_b", 0)
    lines("glass of the cleaner, bars", N + "glass", [([(a + (b - a) * i / 4, F - .03, lo), (a + (b - a) * i / 4, F - .03, hi)], .6) for i in range(1, 4)], sun=0)
    x0, x1, z = 28.25, 31.05, 12.52                                          # his cradle
    with S.part("cradle", sun=0, cast=0, line=.7, clean=1) as p:
        p.box(x0, x1, -2.55, -1.75, z - .14, z, C + "white_b", bottom=C + "belly", left=C + "shade_w", right=C + "wall_l", skip="k")
        for x in (x0 + .12, x1 - .12):
            p.box(x - .014, x + .014, -1.82, -1.78, z, 15.9, C + "steel_p", skip="tb"); p.box(x - .09, x + .09, -1.95, F + .1, 15.84, 15.97, C + "steel_p", skip="k")
    with S.part("cradle, bucket", sun=0, cast=0, line=.6, clean=1) as p:
        p.cyl((x1 - .45, -2.2, z), (x1 - .45, -2.2, z + .36), .15, C + "coat_t", 14, r2=.18)
    who("cleaner", "wipe", 29.05, -2.05, z, 1.76, 1, shade=0, coat="yellow", legs="trousers", hair="yellow_d", skin="skin")
    who("cleaner, his arm", "reach", 29.05, -2.20, z, 1.76, 1, coat="yellow", skin="skin", swing=(z + 1.34, .42, 3.2, 0))
    with S.part("cradle, rail", sun=0, cast=0, line=.6, clean=1) as p:
        p.box(x0, x1, -2.57, -2.52, z + .78, z + .84, C + "white_b", skip="k")
        for x in (x0 + .03, (x0 + x1) / 2, x1 - .03):
            p.box(x - .02, x + .02, -2.56, -2.53, z, z + .78, C + "steel_p", skip="ktb")


def gallery_and_ramp():
    """The gallery and the ramp that hangs from its edge, as one body: as thick as the gallery where it leaves it, and thinner all the way down, until it ends in a
    point on the floor of the hall. So there is no joint to see, only the bend."""
    x0, x1, x2, y1, y2, b = 24.0, 33.0, 51.0, 1.5, 4.4, .12; up = lambda x: GAL - (x - x1) * (GAL - 1) / (x2 - x1); low = lambda x: GAL - 1 - (x - x1) * (GAL - 2 + b) / (x2 - x1)
    eye = (42, -16, 9)
    with S.part("gallery and hanging ramp", floor=2) as p:
        k = K.Skin(p, eye); beside = K.Skin(p, (80, -16, 9)); before = K.Skin(p, (-20, -16, 9)); under = K.Skin(p, (42, -16, -40))
        k.face([(x0, F + b, GAL), (x1, F + b, GAL), (x1, y1, GAL), (x1 - b, y1, GAL), (x1 - b, y2, GAL), (x0, y2, GAL)], C + "deck"); k.face([(x1, F + b, GAL), (x2, F + b, 1), (x2, y1, 1), (x1, y1, GAL)], N + "ramp")
        k.face([(x0, F, GAL - b), (x1, F, GAL - b), (x1, F + b, GAL), (x0, F + b, GAL)], C + "edge"); k.face([(x1, F, GAL - b), (x2, F, 1 - b), (x2, F + b, 1), (x1, F + b, GAL)], C + "edge")
        k.face([(x1 - b, y1, GAL), (x1, y1, GAL - b), (x1, y2, GAL - b), (x1 - b, y2, GAL)], C + "deck")
        k.face([(x0, F, GAL - 1), (x1, F, GAL - 1), (x2, F, 1 - b), (x1, F, GAL - b), (x0, F, GAL - b)], C + "white")
        beside.face([(x1, y1, GAL - 1), (x1, y2, GAL - 1), (x1, y2, GAL - b), (x1, y1, GAL - b)], C + "white"); before.face([(x0, F, GAL - 1), (x0, y2, GAL - 1), (x0, y2, GAL), (x0, F + b, GAL), (x0, F, GAL - b)], C + "white")
        under.face([(x0, F, GAL - 1), (x1, F, GAL - 1), (x1, y2, GAL - 1), (x0, y2, GAL - 1)], C + "belly"); under.face([(x1, F, GAL - 1), (x2, F, 1 - b), (x2, y1, 1 - b), (x1, y1, GAL - 1)], C + "belly")
    with S.part("gallery, front beside the platform", cast=0, line=0) as p:      # a moving part is drawn a hair before floors. This keeps the platform's underside from showing through the gallery
        K.Skin(p, eye).face([(x0 + .015, F - .002, GAL - .985), (x0 + 5, F - .002, GAL - .985), (x0 + 5, F - .002, GAL - b - .015), (x0 + .015, F - .002, GAL - b - .015)], C + "white")
    with S.part("gallery and hanging ramp, foot", floor=1, sun=0, cast=0, line=.5) as p:          # a strip of dark steel where the ramp begins
        flat(p, [(x2 - .02, F + b, 1.008), (x2 + .15, F + b, 1.008), (x2 + .15, y1, 1.008), (x2 - .02, y1, 1.008)], C + "steel_c")
    lines("hanging ramp, joints of its front", C + "white", [([(x, F - .005, low(x) + .01), (x, F - .005, up(x) - b - .01)], .5) for x in (33.0, 37.5, 42, 46.5)], floor=2, sun=0)
    lines("gallery, joint of its front", C + "white", [([(28.6, F - .008, GAL - .98), (28.6, F - .008, GAL - .14)], .5)], sun=0)
    with S.part("hanging ramp, rods", sun=0, cast=0, line=0, clean=1) as p:
        for x in (37.5, 42, 46.5):
            p.box(x - .025, x + .025, y1 - .08, y1 - .02, up(x) - .04, 13, C + "shade_w", skip="tb"); p.box(x - .09, x + .09, y1 - .14, y1, up(x) - .06, up(x) + .06, C + "steel_p", skip="tkb")


def tower():
    """The lower tower: the hall, the gallery, the ramp that hangs between them."""
    how = dict(top=C + "deck_l", side=C + "front", lip=C + "edge", ramp=C + "deck_m")
    with S.part("floor of the hall", floor=1) as p:
        p.ground([(26, 0), (41, 0), (44, 1), (58, 1)], F, 3.0, deep=.62, **how)
    gallery_and_ramp()
    with S.part("offices of the gallery", sun=0, cast=0) as p:
        p.box(24, 33, 4.4, 4.6, GAL, 13, C + "wall_l", right=C + "wall_l", skip="kb")
    offices("offices of the gallery, glass", 24.9, 32.5, GAL + .02, GAL + 3.9, 4.4, ((1, 2),), 1.9, .8, 3, ("gallery",))
    with S.part("offices of the gallery, light", sun=0, cast=0, line=0) as p:
        p.mark(rect(24.9, 32.5, GAL + 4.35, GAL + 4.45), 4.38, C + "cyan", 0)
    who("two in the gallery, one tells", "talk", 32.15, 3.5, GAL, 1.84, -1, coat="coat_v", legs="trousers", hair="hair", skin="skin_b"); who("two in the gallery, one listens", "folder", 30.9, 3.5, GAL, 1.76, 1, coat="coat_g", legs="trousers", hair="hair_b", skin="skin_c", thing="coat_s", thing_d="coat_s_d")
    with S.part("lamps of the hall", cast=0) as p:
        for x, y, z in ((27.6, 2.75, 0), (34.2, 2.75, 0), (40.2, 2.75, 0), (47.4, 2.75, 1), (53.6, 2.75, 1), (26.0, 4.1, GAL), (31.5, 4.1, GAL)):
            lamp(p, x, y, z)
    with S.part("outer wall", sun=1, cast=1) as p:                         # its left side, seen from the platform
        p.box(23.94, 24.06, 3.2, 9.4, WATER - .05, 16, C + "shade_w", skip="kbr")
    with S.part("outer wall, pier", tuck=1, cast=0) as p:
        p.box(24, 24.5, 1.6, 4.4, 0, 6, C + "white", left=C + "shade_w", skip="tbk"); p.box(24, 24.5, 1.6, 4.4, WATER - .05, 0, C + "white", left=C + "shade_w", skip="tbkrf"); p.box(24, 24.5, 1.8, 4.4, 7, 13, C + "white", left=C + "shade_w", skip="tbk")


def terrace():
    """The garden on the roof: a white walk over a low mound, long grass that the wind moves, a channel of still water, benches, three trees, and behind them the towers."""
    how = dict(top=C + "deck", side=C + "white", lip=C + "edge", ramp=C + "deck_m")
    with S.part("terrace", floor=1) as p:
        p.ground([(24, 16), (34, 16), (37, 17), (48, 17), (51, 16), (60, 16)], F, 2.6, deep=.86, ends="ab", rim=C + "deck", **how)
    lines("terrace, joints of the walk", C + "front", [([(x, F + .13, z + .004), (x, 2.58, z + .004)], .45) for x, z in ((29, 16), (40.5, 17), (44.5, 17), (55, 16))], floor=1)
    with S.part("terrace, under the mound", sun=0, cast=0, line=0) as p:
        p.mark([(33.9, 15.1), (51.1, 15.1), (48, 16.5), (37, 16.5)], F + .04, C + "white_c", 0)
        p.mark(rect(38.2, 46.8, 15.74, 15.84), F + .03, C + "cyan", 0)                  # a slot of light under the mound
    with S.part("terrace, behind", line=.6) as p:
        p.box(24, 58, 2.6, 9.4, 15.2, 16, C + "white", top=C + "deck_l", skip="fkb")
    with S.part("channel", line=.5, sun=0, cast=0) as p:                    # the water lies as high as the floor
        flat(p, [(24.6, 6.3, 16.01), (34.6, 6.3, 16.01), (34.6, 7.6, 16.01), (24.6, 7.6, 16.01)], C + "mir_l"); flat(p, [(50.4, 6.3, 16.01), (57.6, 6.3, 16.01), (57.6, 7.6, 16.01), (50.4, 7.6, 16.01)], C + "mir_l")
    with S.part("channel, light", line=0, sun=0, cast=0) as p:
        for a, b in ((24.6, 34.6), (50.4, 57.6)):
            flat(p, [(a, 6.22, 16.014), (b, 6.22, 16.014), (b, 6.34, 16.014), (a, 6.34, 16.014)], C + "cyan")
            for u, v, y in ((.12, .40, 6.75), (.50, .92, 7.15)):
                flat(p, [(a + (b - a) * u, y, 16.014), (a + (b - a) * v, y, 16.014), (a + (b - a) * v, y + .07, 16.014), (a + (b - a) * u, y + .07, 16.014)], C + "tube_b")
    with S.part("garden", line=.8) as p:
        p.box(34.9, 50.1, 2.7, 6.4, 16, 17.35, C + "white", top=C + "leaf_d", skip="kb")
    K.grass("grass of the mound, behind", 35.2, 49.8, 4.6, 6.2, 17.3, 1.25, 84, 3); K.grass("grass of the mound", 35.1, 41.0, 2.95, 3.6, 17.3, .78, 48, 4); K.grass("grass of the mound, right", 45.6, 49.9, 2.95, 3.6, 17.3, .78, 36, 5)
    K.grass("grass along the edge", 24.8, 34.4, 8.3, 9.2, 15.95, 1.35, 54, 6); K.grass("grass along the edge, right", 50.8, 57.4, 8.3, 9.2, 15.95, 1.35, 39, 7)
    T.stand(S, "tree of the terrace, tall", "tall", 36.5, 4.9, 17.3, .98, 11); T.stand(S, "tree of the terrace, broad", "broad", 42.4, 4.2, 17.3, 1.34, 12, -1); T.stand(S, "tree of the terrace, leaning", "leaning", 48.9, 3.9, 17.3, .96, 13, -1)
    T.shade(S, "shade of the tall tree", "tall", 38.5, -.1, 17, .8, 11); T.shade(S, "shade of the broad tree", "broad", 41.4, .5, 17, 1.25, 12, -1)
    K.bench("bench of the terrace", 26.6, 29.6, 3.5, 16); K.folded_coat("somebody's coat on the bench", 28.72, 3.5, 16.46); who("somebody reads in the garden", "sit", 27.5, 3.55, 16, 1.74, 1, coat="coat_s", legs="trousers", hair="hair", skin="skin_c")
    who("she waters the garden", "water", 33.7, 3.3, 16, 1.74, 1, coat="coat_g", legs="coat", hair="hair_b", skin="skin", thing="coat_t"); who("the gardener", "kneel", 51.4, 3.4, 16, 1.80, -1, coat="coat_t", legs="trousers", hair="coat_s", skin="skin_b")
    who("one looks up at the tower", "up", 56.3, 3.6, 16, 1.76, 1, coat="coat_v", legs="trousers", hair="hair", skin="skin_c")
    lines("terrace, joints", C + "front", [([(x, F - .005, z - .84), (x, F - .005, z - .16)], .5) for x, z in ((29, 16), (40.5, 17), (44.5, 17), (55, 16))], sun=0)
    with S.part("slots beside the joints", sun=0, cast=0, line=0) as p:      # where the slabs are screwed together, and a small lamp: the eye needs something to rest on
        for x, z in ((29, 16), (40.5, 17), (55, 16), (28.6, GAL)):
            p.mark(rect(x - .44, x - .16, z - .36, z - .27), F - .002, C + "steel_c"); p.mark(rect(x + .15, x + .26, z - .37, z - .26), F - .002, C + "cyan")
    with S.part("lamps of the terrace", cast=0) as p:
        for x in (26.4, 31.0, 54.0, 57.0):
            lamp(p, x, 2.2, 16)


def garden_on_the_water():
    """Out of the shaft into the open: a white walk over the water, round white islands with trees and reeds, and the towers in the mirror."""
    how = dict(top=C + "deck", side=C + "front", lip=C + "edge", ramp=C + "deck_m")
    with S.part("walk", floor=1) as p:
        p.ground([(80, 0), (85, 0), (88, 1), (92, 1), (95, 2), (134, 2)], F, 2.4, deep=.62, **how)
    lines("walk, joints", C + "front", [([(x, F + .13, z + .004), (x, 2.38, z + .004)], .45) for x, z in ((82.5, 0), (90, 1), (98.5, 2), (103.5, 2), (108.5, 2), (113.5, 2))], floor=1)
    with S.part("walk, feet", cast=0) as p:
        for x in (90, 97, 103, 109):
            p.box(x - .3, x + .3, -.9, 1.9, -.6, .36 if x < 95 else 1.36, C + "grey", skip="tblrk")
    with S.part("islands", line=.8) as p:
        for x, y, r_ in ((83.5, 8.0, 2.0), (90.5, 12.5, 2.8), (97.5, 7.5, 2.2)):
            p.lathe(x, y, [(r_, WATER - .2), (r_, .55)], C + "white", 28); p.lathe(x, y, [(r_ * .86, .5), (r_ * .5, .95)], C + "leaf_d", 20)
    for i, (kind, x, y, k, way) in enumerate((("leaning", 83.4, 8.0, 1.16, 1), ("broad", 90.5, 12.5, 1.62, 1), ("tall", 97.2, 7.5, 1.12, -1))):
        T.stand(S, f"tree on the water, {kind}", kind, x, y, .85, k, 21 + i, way); r_ = (2.0, 2.8, 2.2)[i]
        K.grass(f"reeds on the water {i}", x - r_ * .8, x + r_ * .8, y - r_ * .75, y - r_ * .2, .5, 1.15, 33, 30 + i)
    with S.part("lamps of the walk", cast=0) as p:
        for x, z in ((81.4, 0), (89.0, 1), (96.4, 2)):
            lamp(p, x, 2.05, z)
    K.pane_rail("rail of the walk", 88.3, 91.7, 2.28, 1); who("one looks at the towers", "look", 90.6, 2.1, 1, 1.80, 1, coat="coat_s", legs="trousers", hair="hair", skin="skin")


way_in(); mast_signs(); platform(); facade(); tower(); atrium_hall.build(S); atrium_shaft.build(S); terrace(); garden_on_the_water(); atrium_far.build(S)
if __name__ == "__main__":
    S.save()
