"""People at work behind the glass of the place atrium, as dark shapes before a warm room: one types, one leans back with a telephone, one bends over the screen of somebody
else, one stands with a cup, one stretches, two talk. Somewhere the chair is empty and a coat hangs over it. All of them are drawn from their joints, like the
people on the way (atrium_people.py), but in one tone, so that only their outline tells what they do.

thing(WHAT, way) gives one of these small scenes as [(row, outline)] round its own middle, in cells, its floor at height 0. way=-1: turned round.
SCENES says what stands in which window: what, how far from the left end of the room, which way. Uneven, and never the same one twice in one window."""
import math

from atrium_people import Body, draw, _off, _put, _round

WHO, DESK, FAR, GLOW = "people_n", "desk_n", "room_s", "room_l"              # who works there, what stands there, what stands at the back of the room, light
TALL = 1.74


def _sits(pose):
    b = None
    if pose == "type":                                                       # upright, both hands on the keys
        b = Body((-.085, .295), (-.035, .600), -9, hair="bob"); b.arm((.050, .440), (.190, .452), back=True, off=.012).leg((.145, .310), (.120, .030), 0, True).leg((.130, .300), (.165, .030)).torso().collar().head(); b.arm((.030, .425), (.170, .446))
    if pose == "phone":                                                      # leans far back, a telephone at the ear, one leg over the other
        b = Body((-.030, .290), (-.165, .575), 10, hair="short"); b.leg((.190, .320), (.205, .030), 0, True).leg((.180, .375), (.325, .245), 12).torso().collar().head(); b.arm((.020, .530), (-.088, .668))
    if pose == "stretch":                                                    # both hands behind the head, the elbows out
        b = Body((-.040, .290), (-.130, .590), 16, hair="bun"); b.leg((.170, .330), (.265, .030), 4, True).leg((.160, .300), (.215, .030), 2).torso().collar().head()
        b.add("coat", _off([(-.120, .575), (-.010, .705), (-.120, .712)], .030, .022)).add("coat", _off([(-.140, .575), (-.262, .668), (-.165, .712)], .030, .022))
    if pose == "writes":                                                     # bent over a sheet, the head propped on one hand
        b = Body((-.085, .295), (.030, .570), -26, hair="long"); b.leg((.145, .310), (.110, .030), 0, True).leg((.130, .300), (.160, .030)).torso().collar().head(); b.arm((.120, .425), (.098, .565)).arm((.060, .430), (.215, .440))
    return b.L


def _stands(pose):
    if pose == "bends":                                                      # a hand on the back of the other one's chair, looks over the shoulder at the screen
        b = Body((-.120, .500), (.075, .722), -10, hair="short"); b.leg((-.055, .280), (-.030, .030), 0, True).leg((-.140, .275), (-.185, .030)).torso().collar().head(); b.arm((.070, .575), (.165, .560))
        return b.L
    return draw(pose)


def _body(L, x=0.0, way=1, k=TALL):
    return [(WHO, [(x + way * k * a, k * b) for a, b in q]) for m, q in L if not m.endswith("~")]


def _desk(x, way=1, long=1.10, lamp=False, papers=True, screen=True):
    """A thin table top on a frame of steel, a flat screen on a foot, seen a little from the side. x: where its near end is, where somebody sits."""
    q = lambda a, b, c, d, m=DESK: (m, [(x + way * a, c), (x + way * b, c), (x + way * b, d), (x + way * a, d)])
    o = [q(.0, long, .715, .765), q(.10, .14, 0, .715), q(long - .12, long - .08, 0, .715), q(.05, .22, 0, .035), q(long - .20, long - .01, 0, .035), q(long - .46, long - .16, .36, .715)]
    if screen:
        a = long * .58; o += [(DESK, [(x + way * u, v) for u, v in ((a, .86), (a + .17, .90), (a + .17, 1.30), (a, 1.26))]), (GLOW, [(x + way * u, v) for u, v in ((a + .02, .885), (a + .05, .892), (a + .05, 1.245), (a + .02, 1.238))]), q(a + .07, a + .12, .765, .92), q(a - .02, a + .20, .765, .79)]
    if papers:
        o += [q(long - .24, long - .03, .765, .80), q(long - .22, long - .02, .80, .825)]
    if lamp:
        o += [(DESK, [(x + way * u, v) for u, v in _off([(long - .10, .77), (long - .02, 1.16), (long - .30, 1.36)], .014)]), (DESK, [(x + way * u, v) for u, v in ((long - .42, 1.26), (long - .22, 1.33), (long - .26, 1.42), (long - .34, 1.41))]), (GLOW, [(x + way * u, v) for u, v in ((long - .43, 1.235), (long - .20, 1.315), (long - .22, 1.33), (long - .42, 1.262))])]
    return o


def _chair(x, way=1, coat=False):
    put = lambda L: [(x + way * u, v) for u, v in L]
    o = [(DESK, put(_off([(-.24, .30 * TALL - .07), (.16, .30 * TALL - .07)], .035))), (DESK, put(_off([(-.22, .46), (-.34, .72), (-.36, 1.04)], .030, .024))), (DESK, put([(-.05, .10), (-.01, .10), (-.01, .45), (-.05, .45)])), (DESK, put([(-.27, .035), (-.03, .11), (.21, .035), (.21, 0), (.17, 0), (-.03, .07), (-.23, 0), (-.27, 0)]))]
    if coat:                                                                 # somebody's coat hangs over it
        o += [(WHO, put([(-.46, 1.05), (-.38, 1.11), (-.30, 1.09), (-.22, .96), (-.20, .74), (-.25, .72), (-.26, .46), (-.31, .44), (-.33, .30), (-.50, .33), (-.52, .62), (-.49, .88)]))]
    return o


def thing(what, way=1):
    if what == "type":
        return _chair(way * -.30, way) + _body(_sits("type"), way * -.16, way) + _desk(way * .02, way)
    if what == "writes":
        return _chair(way * -.30, way) + _body(_sits("writes"), way * -.16, way) + _desk(way * .02, way, 1.0, lamp=True, papers=False, screen=False)
    if what == "phone":
        return _chair(way * -.34, way) + _body(_sits("phone"), way * -.20, way) + _desk(way * .22, way, 1.05, lamp=True)
    if what == "stretch":
        return _chair(way * -.38, way) + _body(_sits("stretch"), way * -.22, way) + _desk(way * .18, way, .98, papers=False)
    if what == "shows":                                                      # one sits, one bends over the screen of the other
        return _body(_stands("bends"), way * -.90, way, 1.80) + _chair(way * -.20, way) + _body(_sits("type"), way * -.06, way) + _desk(way * .12, way, 1.04, papers=False)
    if what == "empty":
        return _chair(way * -.52, way, True) + _desk(way * .0, way, 1.12, lamp=True)
    if what in ("cup", "talk", "folder", "wait"):
        return _body(draw(what), 0, way, 1.70 if what == "cup" else 1.82)
    if what == "plant":                                                      # a tall plant in a pot
        o = [(DESK, [(-.17, 0), (.17, 0), (.21, .42), (-.21, .42)])]
        for a, l in ((158, .62), (132, .92), (104, 1.08), (80, 1.14), (56, .96), (28, .66), (118, .70), (68, .74)):
            t = math.radians(a); c, s = math.cos(t), math.sin(t); o.append((DESK, [(0 - s * .03, .42), (c * l * .5 - s * .085, .42 + s * l * .55 + c * .03), (c * l, .42 + s * l - abs(c) * .22), (c * l * .5 + s * .085, .42 + s * l * .5)]))
        return o
    if what == "hang":                                                       # a lamp on a long wire
        return [(DESK, [(-.012, 2.12), (.012, 2.12), (.012, 3.4), (-.012, 3.4)]), (DESK, [(-.26, 1.98), (.26, 1.98), (.10, 2.16), (-.10, 2.16)]), (GLOW, [(-.25, 1.94), (.25, 1.94), (.26, 1.98), (-.26, 1.98)])]
    if what == "shelf":                                                      # folders on a shelf, far back in the room
        o = [(FAR, [(-.75, 1.52), (.75, 1.52), (.75, 1.56), (-.75, 1.56)]), (FAR, [(-.75, 1.06), (.75, 1.06), (.75, 1.10), (-.75, 1.10)])]; u = -.68
        for i, (w, h) in enumerate(((.10, .30), (.07, .26), (.11, .31), (.06, .28), (.30, 0), (.09, .27), (.12, .30), (.07, .24))):
            if h:
                o.append((FAR, [(u, 1.56), (u + w, 1.56), (u + w, 1.56 + h), (u, 1.56 + h)]))
                if i % 3: o.append((FAR, [(u + .22, 1.10), (u + .22 + w, 1.10), (u + .22 + w, 1.10 + h), (u + .22, 1.10 + h)]))
            u += w + .03
        return o
    if what == "chart":                                                      # a sheet with lines on it, pinned to the back wall
        return [(FAR, [(-.5, 1.12), (.5, 1.12), (.5, 1.78), (-.5, 1.78)])] + [(GLOW, [(-.40 + .19 * i, 1.20), (-.30 + .19 * i, 1.20), (-.30 + .19 * i, 1.20 + h), (-.40 + .19 * i, 1.20 + h)]) for i, h in enumerate((.16, .26, .20, .38, .46))]
    raise SystemExit(f"nothing called {what}")


# which scene stands in which window: (what, from the left end of the room, way)
SCENES = {
    "gallery": [("shelf", 2.75, 1), ("hang", 1.75, 1), ("chart", .80, 1), ("phone", .78, 1), ("writes", 3.28, -1)],
    "band 0": [("shelf", 2.95, 1), ("chart", 1.62, 1), ("type", .62, 1), ("cup", 2.52, 1)],
    "band 1": [("shelf", .9, 1), ("empty", .78, 1)],
    "band 2": [("shelf", .85, 1), ("chart", 3.15, 1), ("shows", 1.42, 1), ("writes", 3.72, -1)],
    "shaft 1.0": [("hang", .85, 1), ("stretch", .55, 1)], "shaft 1.1": [("shelf", 1.95, 1), ("type", .58, 1), ("cup", 2.55, -1)],
    "shaft 2.0": [("chart", 2.25, 1), ("shows", 1.30, 1)],
    "shaft 3.0": [("shelf", .75, 1), ("folder", .68, 1)], "shaft 3.1": [("hang", 1.35, 1), ("writes", .66, 1), ("talk", 2.55, 1), ("wait", 3.22, -1), ("plant", 4.05, 1)],
    "shaft 4.0": [("shelf", 1.95, 1), ("phone", .72, 1), ("plant", 2.62, 1)],
    "shaft 5.0": [("chart", 1.0, 1), ("plant", .36, 1), ("type", 2.45, -1)],
    "shaft 6.0": [("hang", .80, 1), ("empty", .70, 1)], "shaft 6.1": [("shelf", .9, 1), ("talk", .62, 1), ("stretch", 2.55, -1)],
    "door": [("shelf", 1.0, 1), ("hang", 1.9, 1), ("writes", 1.25, 1), ("folder", 3.2, -1)]}


def fill(scene, left, low, x0, x1, z0, z1, put, k=1.0, step=.003):
    """Hands the shapes of a scene to put(row, outlines, how far before the wall), those that lie in one plane together. left, low: where the room begins and its floor.
    Only what is between x0 and x1, z0 and z1 shows. k: how large everything is. step: how far one plane lies before the next."""
    out = step
    for what, at, way in SCENES[scene]:
        last, heap = None, []
        for m, q in [*thing(what, way), (None, None)]:
            if m != last and heap:
                put(last, heap, out); out += step; heap = []
            last = m
            if q:
                q = [(left + at + u * k, low + v * k) for u, v in q]
                for axis, at_, more in ((0, x0, 1), (0, x1, -1), (1, z0, 1), (1, z1, -1)):
                    q = _half(q, axis, at_, more)
                if len(q) > 2:
                    heap.append(q)


def _half(q, axis, at, more):
    """What of a shape lies on one side of a level or an upright line."""
    out = []
    for a, b in zip(q, q[1:] + q[:1]):
        u, v = (a[axis] - at) * more, (b[axis] - at) * more
        if u >= 0:
            out.append(a)
        if u * v < 0:
            t = u / (u - v); out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
    return out


if __name__ == "__main__":                                                   # python3 atrium_desk.py OUT.png : all rooms on one sheet
    import sys
    from PIL import Image, ImageDraw
    tone = {WHO: "#2d3a4e", DESK: "#6b6f80", FAR: "#dcc297", GLOW: "#fff1cd"}; A = 3; cell = 110; W, H = 1900, 1180; img = Image.new("RGB", (W * A, H * A), "#dad2dc"); d = ImageDraw.Draw(img); x, y = 20, 300
    for n, L in SCENES.items():
        w = dict(gallery=3.8, door=3.9).get(n, 4.07 if n in ("band 0", "band 2") else 2.04 if n == "band 1" else 1.55 if n in ("shaft 1.0", "shaft 3.0", "shaft 6.0") else 4.6 if n == "shaft 3.1" else 3.1)
        if x + w * cell > W - 10: x, y = 20, y + 290
        d.rectangle([x * A, (y - 2.4 * cell) * A, (x + w * cell) * A, y * A], fill="#f0dab0"); d.rectangle([x * A, (y - 1.0 * cell) * A, (x + w * cell) * A, y * A], fill="#d2b78c")
        fill(n, 0, 0, 0, w, 0, 2.4, lambda m, qs, o: [d.polygon([((x + u * cell) * A, (y - v * cell) * A) for u, v in q], fill=tone[m]) for q in qs])
        d.text((x * A, (y + 4) * A), n, fill="#000"); x += w * cell + 20
    img.resize((W, H), 1).save(sys.argv[1])
