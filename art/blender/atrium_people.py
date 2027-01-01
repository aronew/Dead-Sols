"""The people of the place atrium. Nobody here only stands about: one leans on a rail, two talk, one waters the plants, one looks up at the wings, one
reads, one carries a folder, one wipes the glass. Each is a handful of flat shapes, one behind the other, made from where the joints are. All sizes are
shares of the height; x 0 is where somebody stands, and everybody looks to the right (way=-1: to the left).

draw(POSE, …) gives the shapes as [(what it is made of, outline)], the farthest first; somebody(S, …) puts them into the place."""
import math

ROWS = dict(skin="skin", hair="hair", coat="coat", legs="trousers", shoe="shoe", shirt="shirt", thing="case_l")       # the rows of the palette behind the words


def _plain(q):
    """A shape without the small loop that a sharp bend leaves on its inner side: a shape that crosses itself is not filled."""
    n = len(q); side = lambda a, b, c: (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    for i in range(n):
        for j in range(i + 2, n - (i == 0)):
            a, b, c, d = q[i], q[i + 1], q[j], q[(j + 1) % n]; u, v, r, s = side(a, b, c), side(a, b, d), side(c, d, a), side(c, d, b)
            if u * v < 0 and r * s < 0:
                t = r / (r - s); x = (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
                return _plain(q[:i + 1] + [x] + q[j + 1:] if j - i < n / 2 else [x] + q[i + 1:j + 1])
    return q


def _off(L, w0, w1=None, mid=None):
    """A band along a few points, w0 half as wide at its beginning, w1 at its end, mid in between, with round ends."""
    w1 = w0 if w1 is None else w1
    P = [L[0]]
    for a, b, c in zip(L, L[1:], L[2:]):                                     # the knee and the elbow are bows, no corners
        p, q = [tuple(b[i] + (v[i] - b[i]) * .30 for i in (0, 1)) for v in (a, c)]
        P += [tuple((1 - t) ** 2 * p[i] + 2 * t * (1 - t) * b[i] + t * t * q[i] for i in (0, 1)) for t in (0, .25, .5, .75, 1)]
    P.append(L[-1]); n = len(P) - 1; A, B = [], []
    run = [0.0]
    for a, b in zip(P, P[1:]):
        run.append(run[-1] + math.dist(a, b))
    for i, p in enumerate(P):
        a, b = P[max(0, i - 1)], P[min(n, i + 1)]; l = math.dist(a, b) or 1; t = run[i] / run[-1]
        w = w0 + (w1 - w0) * t if mid is None else w0 * (1 - t) * (1 - 2 * t) + 4 * mid * t * (1 - t) + w1 * t * (2 * t - 1)
        nx, ny = -(b[1] - a[1]) / l * w, (b[0] - a[0]) / l * w
        A.append((p[0] + nx, p[1] + ny)); B.append((p[0] - nx, p[1] - ny))
    end = lambda c, a, w, s: [(c[0] + w * math.cos(a + s * t), c[1] + w * math.sin(a + s * t)) for t in (math.pi * .25, math.pi * .5, math.pi * .75)]
    u = math.atan2(A[-1][1] - P[-1][1], A[-1][0] - P[-1][0]); v = math.atan2(B[0][1] - P[0][1], B[0][0] - P[0][0])
    return _plain(A + end(P[-1], u, w1, -1) + B[::-1] + end(P[0], v, w0, -1))


def _round(q, n=2):
    for _ in range(n):
        q = [v for a, b in zip(q, q[1:] + q[:1]) for v in ((a[0] * .75 + b[0] * .25, a[1] * .75 + b[1] * .25), (a[0] * .25 + b[0] * .75, a[1] * .25 + b[1] * .75))]
    return q


def _spun(q, c, degrees):
    a = math.radians(degrees); s, k = math.sin(a), math.cos(a)
    return [(c[0] + (x - c[0]) * k - (y - c[1]) * s, c[1] + (x - c[0]) * s + (y - c[1]) * k) for x, y in q]


def _put(q, at, turn=0.0):
    return [(x + at[0], y + at[1]) for x, y in _spun(q, (0, 0), turn)]


# a head from the side, its neck at 0, 0
FACE = [(-.035, -.01), (-.040, .05), (-.042, .09), (-.005, .125), (.040, .112), (.050, .080), (.066, .060), (.052, .048), (.050, .030), (.044, .012), (.014, .008), (.014, -.02), (-.018, -.03)]
HAIR = dict(
    short=[(.052, .098), (.040, .128), (.0, .142), (-.045, .130), (-.066, .092), (-.062, .045), (-.045, .028), (-.030, .050), (-.018, .070), (.004, .088), (.030, .092)],
    bob=[(.054, .096), (.040, .130), (-.005, .144), (-.052, .130), (-.074, .085), (-.072, .020), (-.050, -.005), (-.022, .006), (-.014, .060), (.006, .086), (.032, .092)],
    bun=[(.052, .098), (.038, .130), (.0, .142), (-.040, .134), (-.060, .145), (-.090, .135), (-.098, .105), (-.082, .082), (-.060, .078), (-.052, .045), (-.034, .040), (-.018, .070), (.004, .088), (.030, .092)],
    cap=[(.098, .086), (.050, .100), (.040, .130), (-.010, .145), (-.054, .128), (-.062, .088), (-.050, .074), (.020, .088), (.094, .078)],
    long=[(.052, .096), (.040, .130), (-.005, .144), (-.052, .130), (-.074, .085), (-.082, .010), (-.092, -.070), (-.060, -.085), (-.030, -.050), (-.018, .060), (.004, .086), (.032, .092)])
TORSO = [(.0, .076), (.25, .068), (.55, .083), (.80, .088), (.95, .060), (1.0, .030)]       # how wide a jacket is from the hip up to the neck


class Body:
    """Somebody. hip, neck: where they are. head: how far it is turned up. hem: how far the coat reaches down below the hip."""

    def __init__(self, hip, neck, head=0, hem=.06, hair="short", flare=1.0, wide=1.0):
        self.hip, self.neck, self.tilt, self.hem, self.style, self.flare, self.wide = hip, neck, head, hem, hair, flare, wide
        self.L = []

    def add(self, mat, q, n=0):
        self.L.append((mat, _round(q, n) if n else q)); return self

    def leg(self, knee, ankle, toe=0, back=False, off=0.0, wide=1.0):
        h = (self.hip[0] + off, self.hip[1])
        self.add("shoe", _put([(-.032, .030), (-.036, -.026), (.085, -.028), (.090, -.012), (.055, .010), (.030, .034)], ankle, toe), 1)
        return self.add("legs_d" if back else "legs", _off([h, knee, (ankle[0], ankle[1] + .012)], .058 * wide, .034 * wide))

    def torso(self, mat="coat", turn=0.0):
        """The jacket, and the side of it that lies in the shade."""
        h, n = self.hip, self.neck; d = (n[0] - h[0], n[1] - h[1]); l = math.hypot(*d); u = (d[0] / l, d[1] / l); v = (-u[1], u[0])
        at = lambda t, s: (h[0] + d[0] * t + v[0] * s * self.wide, h[1] + d[1] * t + v[1] * s * self.wide)
        down = -self.hem / l; rows = [(down, .080 * self.flare)] + TORSO
        q = [at(t, w) for t, w in rows] + [at(t, -w * (1.08 if .5 < t < .9 else 1)) for t, w in rows[::-1]]
        self.add(mat, _round(q, 2)); inner = [(t, w - .006) for t, w in rows[:-1]]
        m = [at(t, w) for t, w in inner] + [at(t, (.030 if t > .3 else .046) * self.flare - .02 * (t > .7)) for t, _ in inner[::-1]]
        return self.add(mat + "_d~", _round(m, 1))

    def collar(self, mat="shirt"):
        n = self.neck; return self.add(mat, _put([(-.030, -.012), (.034, -.018), (.030, .014), (-.026, .018)], n, 0), 1)

    def head(self):
        n = (self.neck[0] + .006, self.neck[1] + .018); small = lambda L: [(x * .92, y * .92) for x, y in L]
        self.add("skin", _round(_put(small(FACE), n, self.tilt), 1)); return self.add("hair", _round(_put(small(HAIR[self.style]), n, self.tilt), 1))

    def arm(self, elbow, hand, mat="coat", back=False, off=0.0, sleeve=1.0, bare=False):
        n, h = self.neck, self.hip; l = math.dist(n, h); s = (n[0] + (h[0] - n[0]) * .05 / l + off, n[1] + (h[1] - n[1]) * .05 / l)
        a = math.atan2(hand[1] - elbow[1], hand[0] - elbow[0])
        self.add("skin", _put([(-.020, -.018), (-.020, .018), (.018, .022), (.042, .010), (.046, -.006), (.016, -.022)], hand, math.degrees(a)), 1)
        if bare:                                                             # a short sleeve
            self.add("skin", _off([s, elbow, hand], .030, .019)); m = tuple(s[i] + (elbow[i] - s[i]) * .62 for i in (0, 1)); return self.add(mat + ("_d" if back else ""), _off([s, m], .040, .036))
        return self.add(mat + ("_d" if back else ""), _off([s, elbow, hand], .039, .026))


def draw(pose):
    """The shapes of one pose, from the farthest to the nearest."""
    if pose == "lean":                                                       # with both arms on a rail as high as .60, one foot behind the other
        b = Body((-.085, .505), (.055, .800), -16, hair="bob"); b.arm((.150, .640), (.255, .630), back=True, off=.02)
        b.leg((-.005, .285), (.045, .030), -14, True).leg((-.120, .275), (-.130, .030)).torso().collar().head()
        return b.arm((.105, .628), (.225, .622)).L
    if pose == "look":                                                       # from behind: both arms on a rail as high as .60, looks out over it
        b = Body((.0, .505), (.0, .790), hair="bob"); b.add("shoe", [(-.105, .0), (-.100, .045), (-.030, .045), (-.022, .0)], 1).add("shoe", [(.035, .0), (.040, .045), (.105, .045), (.112, .0)], 1)
        b.add("legs", _off([(-.040, .50), (-.055, .28), (-.062, .045)], .060, .036)).add("legs_d", _off([(.040, .50), (.062, .28), (.070, .045)], .060, .036))
        b.add("skin", [(-.030, .76), (-.030, .84), (.030, .84), (.030, .76)])
        b.add("coat", [(-.095, .44), (-.098, .55), (-.085, .64), (-.118, .735), (-.085, .785), (.085, .785), (.118, .735), (.085, .64), (.098, .55), (.095, .44)], 1)
        b.add("coat_d~", [(.030, .445), (.036, .60), (.030, .76), (.080, .770), (.106, .735), (.074, .64), (.088, .55), (.084, .445)], 1)
        b.add("coat", _off([(-.088, .748), (-.128, .690), (-.150, .612)], .036, .028)).add("coat_d", _off([(.088, .748), (.128, .690), (.150, .612)], .036, .028))
        return b.add("hair", [(-.050, .815), (-.062, .88), (-.048, .945), (.0, .968), (.048, .945), (.062, .88), (.050, .815), (.0, .800)], 1).L
    if pose == "talk":                                                       # explains something with one open hand, the other one in a pocket
        b = Body((.0, .505), (.012, .812), 3, hair="short"); b.arm((.120, .655), (.215, .735), back=True, off=.015)
        b.leg((.045, .275), (.060, .030), 0, True).leg((-.025, .275), (-.045, .030)).torso().collar().head()
        return b.arm((-.075, .640), (.010, .520)).L
    if pose == "cup":                                                        # listens, with a cup before the chest
        b = Body((-.010, .505), (.0, .812), -2, hem=.16, hair="bun", flare=1.12); b.leg((.030, .280), (.055, .030), 0, True, wide=.86).leg((-.030, .280), (-.030, .030), wide=.86)
        b.torso().collar().head(); b.add("thing", [(.128, .655), (.172, .655), (.178, .725), (.122, .725)])
        return b.arm((.035, .610), (.120, .680)).L
    if pose == "folder":                                                     # walks, a folder under the arm
        b = Body((.0, .495), (.022, .805), 0, hair="short"); b.arm((.095, .670), (.165, .590), back=True)
        b.leg((-.045, .290), (-.165, .105), -52, True).leg((.070, .285), (.115, .030), 6).torso().collar().head()
        b.add("thing", [(-.085, .470), (.085, .500), (.060, .670), (-.110, .640)]).add("thing_d", [(-.085, .470), (.085, .500), (.082, .516), (-.088, .486)])
        return b.arm((-.075, .650), (.040, .555)).L
    if pose == "water":                                                      # bends a little over the plants, a can with a long neck in one hand
        b = Body((-.050, .500), (.030, .795), -22, hem=.02, hair="bun"); b.arm((.085, .640), (.180, .640), back=True, off=.01)
        b.leg((.010, .280), (.040, .030), 0, True).leg((-.085, .275), (-.100, .030)).torso().collar().head()
        b.add("thing", [(.165, .505), (.275, .520), (.268, .620), (.172, .610)], 1).add("thing", [(.262, .545), (.385, .655), (.405, .640), (.425, .665), (.385, .690), (.365, .668), (.262, .580)])
        return b.arm((.055, .610), (.195, .640)).L
    if pose == "up":                                                         # the head far back, one hand shades the eyes
        b = Body((.0, .505), (-.018, .812), 34, hair="long"); b.leg((.030, .275), (.055, .030), 0, True).leg((-.030, .275), (-.045, .030))
        b.torso().collar().head()
        return b.arm((.090, .830), (.060, .935)).L
    if pose == "wait":                                                       # stands with the hands on the back and looks a little up
        b = Body((.0, .505), (-.006, .812), 16, hair="short"); b.leg((.030, .275), (.050, .030), 0, True).leg((-.030, .275), (-.035, .030)).torso().collar().head()
        return b.arm((-.100, .660), (-.060, .530)).L
    if pose == "sit":                                                        # on a bench .26 high, one leg over the other, with a tablet
        b = Body((-.045, .290), (-.030, .600), -24, hair="bob"); b.leg((.155, .300), (.150, .030), 0, True, wide=.95)
        b.leg((.150, .345), (.255, .150), -18, wide=.95).torso().collar().head(); b.add("light", [(.118, .400), (.190, .520), (.202, .512), (.130, .392)])
        return b.arm((.030, .430), (.118, .440)).L
    if pose == "rest":                                                       # sits and looks out, leaning back on both hands
        b = Body((.0, .290), (-.065, .595), 12, hair="short"); b.leg((.190, .315), (.215, .030), 0, True).leg((.180, .300), (.160, .030)).torso().collar().head()
        return b.arm((-.135, .430), (-.140, .285)).L
    if pose == "desk":                                                       # behind a desk as high as .58, both hands on it
        b = Body((-.020, .500), (.0, .812), -10, hair="bun"); b.arm((.095, .665), (.165, .600), back=True).torso().collar().head()
        return b.arm((.055, .645), (.130, .600)).L
    if pose == "wipe":                                                       # reaches up with a wiper, the other hand on the rail
        b = Body((-.030, .505), (.010, .808), 20, hair="cap", hem=.02); b.arm((-.120, .700), (-.170, .600), back=True)
        b.leg((.055, .280), (.060, .030), 0, True).leg((-.045, .275), (-.075, .030)); b.torso("coat").head()
        b.add("belt", _off([(-.095, .500), (.045, .500)], .014)).add("belt", _off([(-.070, .505), (-.020, .810)], .011))
        return b.L                                                           # its other arm moves, see reach()
    if pose == "kneel":                                                      # on one knee, cuts grass
        b = Body((-.060, .300), (.060, .570), -20, hair="cap"); b.arm((.140, .420), (.225, .290), back=True)
        b.leg((.110, .290), (.105, .030), 0, True).add("shoe", _put([(-.020, .030), (-.024, -.026), (.060, -.024), (.050, .020)], (-.165, .050), -70), 1)
        b.add("legs", _off([(.020, .052), (-.150, .050)], .040, .032)).add("legs", _off([b.hip, (.002, .062)], .060, .052))      # shin and thigh of the leg he kneels on
        b.torso().collar().head()
        return b.arm((.095, .400), (.205, .270)).L
    raise SystemExit(f"no pose called {pose}")


def reach():
    """The arm of the one who wipes: from his shoulder (.006, .76) up to the glass, with the wiper in his hand."""
    b = Body((-.030, .505), (.010, .808)); b.add("belt", _off([(.160, .905), (.250, 1.060)], .009)).add("thing", _off([(.175, 1.105), (.325, 1.020)], .012))
    return b.arm((.115, .800), (.165, .915)).L


def colours(coat="coat", legs="trousers", hair="hair", skin="skin", thing="case_l", thing_d=None, belt="shoe", light="board_l"):
    dark = {"trousers": "trousers", "trousers_b": "trousers_b", "coat": "coat_d", "yellow": "yellow_d", "coat_g": "coat_g_d"}
    return dict(coat=coat, coat_d=dark.get(coat, coat + "_d"), legs=legs, legs_d=dark.get(legs, legs), hair=hair, skin=skin, shoe="shoe", shirt="shirt", thing=thing, thing_d=thing_d or thing, belt=belt, light=light)


def clip(q, low):
    """Only what of a shape is above a height: for people behind a desk or a wall."""
    out = []
    for a, b in zip(q, q[1:] + q[:1]):
        if a[1] >= low:
            out.append(a)
        if (a[1] - low) * (b[1] - low) < 0:
            t = (low - a[1]) / (b[1] - a[1]); out.append((a[0] + (b[0] - a[0]) * t, low))
    return out


def _within(q, x, y):
    """Is a point inside a shape?"""
    n = False
    for (ax, ay), (bx, by) in zip(q, q[1:] + q[:1]):
        if (ay > y) != (by > y) and x < ax + (y - ay) / (by - ay) * (bx - ax):
            n = not n
    return n


def _ink(L, step=.008):
    """The outlines of the shapes, but only what no nearer shape covers. A shape whose name ends with ~ is a shade on another one: it has no outline."""
    out = []; box = [(min(x for x, _ in q), max(x for x, _ in q), min(y for _, y in q), max(y for _, y in q)) for _, q in L]
    for i, (m, q) in enumerate(L):
        if m.endswith("~"):
            continue
        near = [j for j in range(i + 1, len(L)) if not L[j][0].endswith("~")]; run = []
        for a, b in zip(q, q[1:] + q[:1]):
            n = max(1, math.ceil(math.dist(a, b) / step))
            for k in range(n):
                u, v = ([a[c] + (b[c] - a[c]) * t for c in (0, 1)] for t in (k / n, (k + 1) / n)); x, y = (u[0] + v[0]) / 2, (u[1] + v[1]) / 2
                if any(box[j][0] < x < box[j][1] and box[j][2] < y < box[j][3] and _within(L[j][1], x, y) for j in near):
                    if len(run) > 1:
                        out.append((i, run))
                    run = []
                elif not run:
                    run = [u, v]
                elif k:
                    run[-1] = v                                              # still the same straight piece
                else:
                    run.append(v)
        if len(run) > 1:
            out.append((i, run))
    return out


def somebody(S, name, pose, x, y, z, k, way=1, foot=0.0, row="towers_", line=.5, shade=.30, **how):
    """Somebody in this pose, k high, the feet at x, y, z. foot: only what is above this share of the height. shade: how wide the soft patch under the feet is,
    0 for somebody in the air. In how: the colours, and whatever S.part takes."""
    c = colours(**{u: how.pop(u) for u in ("coat", "legs", "hair", "skin", "thing", "thing_d", "belt", "light") if u in how}); own = {**dict(sun=0, cast=0, clean=1), **how}        # what is spilled never stays on somebody who only looks on
    L = [(m, clip(q, foot) if foot else q) for m, q in (reach() if pose == "reach" else draw(pose))]
    L = [(m, [v for n, v in enumerate(q) if math.dist(v, q[n - 1]) > 2e-3]) for m, q in L]; L = [(m, q) for m, q in L if len(q) > 2]
    at = lambda a, b: (x + way * k * a, z + k * b)
    with S.part(name, **dict(own, line=0)) as p:
        for i, (m, q) in enumerate(L):
            p.mark([at(*v) for v in q], y - i * .010, row + c[m.rstrip("~")])
    with S.part(name + ", ink", **dict(own, line=1)) as p:
        p.face(p.pts([(0, 60, -30), (0.01, 60, -30), (0, 60, -29.99)]), row + "shoe")          # lines take the ink of the first face of their part: this one is too small to be seen
        for i, run in _ink(L):
            p.wire([(at(*v)[0], y - i * .010 - .012, at(*v)[1]) for v in run], line)
    if shade and not foot and pose != "reach":
        with S.part(name + ", patch", sun=0, cast=0, line=0, **{u: v for u, v in how.items() if u in ("when", "goes", "ride", "lift")}) as p:
            p.poly([(x + way * k * .03 + k * shade * math.cos(t * math.tau / 20), y + .05 + .16 * k * math.sin(t * math.tau / 20), z + .006) for t in range(20)], row + "shade")
