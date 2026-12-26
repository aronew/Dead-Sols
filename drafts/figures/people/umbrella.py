#!/usr/bin/env python3
"""umbrella.py: the man and the woman under umbrellas, walking and waiting. From the reference's harbour picture (four people on the promenade).

python3 umbrella.py [man|woman|man_waits|woman_waits ...]   writes the files and their pictures"""
import sys
from body import *

N = 64
def lagging(f, late=.04, gains=((2, 1.0), (4, .45))):
    """A signal over the cycle (N even times) -> what cloth makes of it: only its slow swings, and a little later."""
    c = np.fft.rfft(np.asarray(f, float)) / len(f)
    return lambda ph: c[0].real + sum(2 * g * (c[h] * np.exp(2j * np.pi * h * (ph - late))).real for h, g in gains)

def reach(legs, z, side):
    """How far the legs stand out in front (side 1) or behind (-1) at height z, over the whole cycle."""
    b = [g.intersection(box(-1, z - .012, 1, z + .012)).bounds for g in legs]; return [q[2] if side > 0 else q[0] for q in b]

def canopy(at, deg, R=.4445, D=.250, e=.026, sag=.014, rib=.0042, tip=.034, steep=51, dark=True):
    """An umbrella from the side and a little from above. at: the middle of its rim. -> layers"""
    r = (R * R + D * D) / (2 * D); b0 = math.asin(R / r); T = [(-R, 0), (-R * .707, -e * .72), (0, -e), (R * .707, -e * .72), (R, 0)]
    dome = lambda q, k=1.0, drop=0.0: (r * math.sin(b0 * q) * k, D - r + r * math.cos(b0 * q) - drop * (math.sin(b0 * q) / math.sin(b0)) ** 2)
    low = []
    for i in (4, 3, 2, 1):
        a, b = T[i], T[i - 1]; low.append(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + sag)); low += [(*b, "c")] if i > 1 else []
    out = shape([(-R, 0, None, steep), *[dome(q) for q in (-.74, -.36, 0, .36, .74)], (R, 0, -steep, None), *low]); L = [("mid", out)]
    ribs = {k: [dome(q, k, d) for q in np.linspace(0, 1, 7)] for k, d in ((-.707, e * .72), (0, e), (.707, e * .72))}
    if dark: L.append(("deep", both(out, Polygon(np.r_[curve(ribs[-.707]), [(-R * .72, -.2), (-R * 1.2, -.2), (-R * 1.2, D * 1.2), (0, D * 1.2)]]).buffer(0))))
    for q in ribs.values(): L.append(("line", both(ink(q, rib, taper=(.8, .3), swell=.75), out)))
    for x, z in T[1:4]: L.append(("line", shape([(x - .0022, z + .011, "c"), (x - .0044, z - .003), (x, z - .008), (x + .0044, z - .003), (x + .0022, z + .011, "c")])))
    L.append(("line", shape([(-.0085, D - .004, "c"), (-.006, D + .009), (-.0042, D + tip, "c"), (.0042, D + tip, "c"), (.006, D + .009), (.0085, D - .004, "c")])))
    return [(t, move(turn(g, deg, (0, 0)), *at)) for t, g in L]

# ---- heads: 1 = from the chin to the crown; x 0 stands over the front of the ear, the face looks to the right
FACE = [(.20, .92), (.355, .835), (.415, .735), (.434, .655), (.413, .585), (.466, .488), (.533, .405), (.511, .363), (.452, .342, "c"), (.473, .292), (.447, .249, "c"), (.465, .209), (.436, .160), (.449, .093), (.392, .020), (.27, -.004), (.13, .050), (.0, .19), (-.20, .30), (-.20, .80)]
EAR = [(-.036, .395), (-.098, .455), (-.120, .555), (-.062, .628), (.004, .590), (-.004, .500)]
MAN = [(.365, .790, "c"), (.405, .880), (.290, .985), (.06, 1.035), (-.18, .990), (-.360, .865), (-.436, .690), (-.424, .500), (-.372, .330), (-.315, .205, "c"), (-.180, .270), (-.128, .400), (-.125, .560), (-.055, .655), (.022, .590), (.030, .470), (.050, .385, "c"), (.100, .530), (.150, .665), (.250, .725)]

HAND = [(-.025, .014, "c"), (.024, .014, "c"), (.029, -.010), (.037, -.030), (.037, -.052), (.028, -.056), (.024, -.044, "c"), (.027, -.070), (.021, -.092), (.004, -.099), (-.010, -.086), (-.022, -.062), (-.030, -.034)]     # hanging down, the thumb in front; 0 = the wrist
FIST = [(-.024, -.020), (-.025, .008), (-.012, .027), (.010, .031), (.025, .021), (.0285, .000), (.024, -.022), (.006, -.033), (-.012, -.031)]     # closed round a handle that stands upright
def fist(at, deg, k=1.0, tone="light", fine=False):
    """The hand round the handle: knuckles in front, the fingers as three short strokes, the thumb over them."""
    P = lambda q: place(q, k, at, deg); return [(tone, shape(P(FIST)))] + [("line", ink(P([(.0275, z), (.016, z + .001), (.004, z - .002)]), .0030 * k, taper=(.2, 1), swell=.3)) for z in ((.012, -.003, -.018) if fine else (-.003,))] + ([("line", ink(P([(-.014, .012), (.000, .017), (.012, .024)]), .0030 * k, taper=(1, .5), swell=.6))] if fine else [])

def near_arm(S, up, low, lu=.176, lf=.142, r=(.026, .0465, .049, .0425, .0405, .039), tone="mid", hand=HAND, k=.95, fine=False):
    """A coat sleeve from the shoulder down, with its hand. The shoulder starts narrow, so that it grows out of the coat."""
    e, w = arm(S, up, low, lu, lf); d = math.degrees(math.atan2(*(w - e)[::-1])) + 90; L = lu / (lu + lf)
    g = tube(bent([S, e, w], .05), [(0, r[0]), (L * .22, r[1]), (L * .5, r[2]), (L, r[3]), (L + (1 - L) * .55, r[4]), (1, r[5])], ends=(True, False)); n = rot([1, 0], d); a = (w - e) / np.hypot(*(w - e))
    out = [("light", shape(place(hand, k, w, d + 3))), (tone, g)]; b = max(0.0, low - up)
    out.append(("line", both(ink([w - a * .026 - n * .045, w - a * .022, w - a * .026 + n * .045], .0036, taper=(.2, .2)), g)))                                   # the seam of the cuff
    for i, (q, l) in enumerate(((.000, .040), (.020, .027))[:2 if fine else 0]): out.append(("line", both(ink([e + a * q + n * .044, e + a * (q - .004) + n * (.044 - l * .5), e + a * (q - .014) + n * (.044 - l)], .0040, taper=(.1, 1), swell=.2), g)))      # two folds in the bend
    return out

class Coat:
    """How the coat goes with the legs: worked out once for a walk."""
    def __init__(s, W, r=(.062, .056, .045, .041, .038), hem=.165, front=(.112, .124, .134), back=(-.120, -.130, -.140), lag=1.0, room=.012):
        s.W, s.hem = W, hem; legs = [join(*[trouser(*W.leg(i / N, near)[:3], r) for near in (False, True)]) for i in range(N)]; sm = lambda a, b, q=.012: q * np.logaddexp(np.asarray(a) / q, b / q)
        z = s.z = (.42, .29, hem + .006); f = [sm(np.array(reach(legs, q, 1)) + room, front[i]) for i, q in enumerate(z)]; b = [sm(-np.array(reach(legs, q, -1)) + room * 1.3, -back[i]) for i, q in enumerate(z)]
        f[2] = np.maximum(f[2], f[1] + .006); f[1] = np.minimum(f[1], (f[0] + f[2]) / 2 + .010); b[2] = np.maximum(b[2], b[1] + .006)
        s.f = [lagging(q, l * lag) for q, l in zip(f, (.01, .025, .045))]; s.b = [lagging(-q, l * lag) for q, l in zip(b, (.015, .035, .060))]
    def at(s, ph): return [g(ph) for g in s.f], [g(ph) for g in s.b]

class Hang:
    """A coat on somebody who stands."""
    def __init__(s, hem, f, b): s.hem, s.f, s.b, s.z = hem, f, b, (.42, .29, hem + .006)
    def at(s, ph): return s.f, s.b

def man(ph, W=Walk(), coat=None, late=.10, fine=False, still=False):
    """The man: collar up, coat to the shins; the far hand holds the umbrella, the near one swings."""
    C = coat or man.coat; dz = W.height(ph) - W.hip; dl = W.height(ph - .06) - W.hip; lean = math.tan(math.radians(1.0 if still else 3.5)); up = lambda x, z, *r: (x + max(0.0, z - .53) * lean, z + dz, *r); L = []
    # the far arm with the umbrella; it follows the body a little later
    du = W.height(ph - late) - W.hip; grip = V(.137 + lean * .2, .722 + .35 * dz + .5 * du); tilt = -2.6 + (0 if still else wave(ph, 0, .9, late + .06, 2))
    top = lambda d: grip + rot([0, d], tilt)
    handle = curve([tuple(top(-.030)), tuple(top(-.055)), tuple(top(-.074) + rot([.012, 0], tilt)), tuple(top(-.058) + rot([.026, 0], tilt)), tuple(top(-.046) + rot([.026, 0], tilt))])
    L += [("line", tube(np.r_[[top(.30)], handle], [(0, .0042), (.72, .0042), (.80, .0062), (1, .0058)], n=80))]
    e, w = V(*up(.030, .655)), grip + V(-.028, -.014); L += [("line", tube(bent([up(.0, .80), e, w], .03), [(0, .045), (.6, .040), (1, .031)], ends=(True, False))), *fist(grip, tilt, fine=fine)]
    # legs
    for near in (False, True):
        h, k, a, p, b = W.leg(ph, near); t = "deep" if near else "line"; leg = fill(join(shoe(a, p, b), trouser(h, k, a)), .010); L.append((t, leg))
    # head
    at = up(.013, .868); nod = -4 + wave(ph, 0, .8, .12, 2); hd = lambda P: place(P, .138, at, nod, (-.05, .25)); L += [("light", shape(hd(FACE))), ("light", shape(hd([(-.32, .35, "c"), (.22, .10, "c"), (.20, -.35, "c"), (-.36, -.35, "c")])))]
    L += [("deep", shape(hd(MAN))), ("light", shape(hd(EAR))), ("line", ink(hd([(.300, .575), (.355, .560), (.405, .568)]), .0040, taper=(.6, .9), swell=.4)), *([("line", ink(hd([(.285, .665), (.350, .690), (.415, .668)]), .0048, taper=(.9, .8), swell=.5))] if fine else [])]
    # the coat: hangs from the shoulders, is pushed by the legs, swings after them
    f, b = C.at(ph); z = C.z; hf, hb = wave(ph, C.hem + .006, .009, .05, 2), wave(ph, C.hem + .005, .007, .10, 2); mid = lambda q: b[2] + (f[2] - b[2]) * q
    body = soft(shape([up(-.050, .868, "c"), up(-.088, .812), up(-.107, .730), up(-.102, .620), up(-.109, .510), (b[0], z[0] + dl), (b[1], z[1] + dl), (b[2], hb + dl, "c"),
                  (mid(.30), C.hem - .006 + dl), (mid(.68), C.hem - .007 + dl), (f[2], hf + dl, "c"), (f[1], z[1] + dl), (f[0], z[0] + dl), up(.113, .530), up(.101, .640), up(.090, .745), up(.070, .820), up(.052, .848, "c")]), .005); L += [("line", both(move(body, .004, -.024), leg)), ("deep", body)]                      # the coat throws a narrow shadow on the leg
    # the lit edge of its front, and two folds that start at the hip
    lit = shape([up(.068, .812, "c"), up(.070, .745), up(.072, .640), up(.074, .530), (f[0] - .050, z[0] + dl), (f[1] - .062, z[1] + dl), (f[2] - .066, C.hem - .02 + dl, "c"), (f[2] + .05, C.hem - .02 + dl, "c"), (f[2] + .05, .5, "c"), up(.14, .80, "c")]); L.append(("mid", both(lit, body)))
    for q, s0, s1 in ((.16, .50, .0), (.47, .42, .0)):
        L.append(("line", both(ink([up(-.070 + .085 * q * 2, s0), (mid(q) * .55 + (-.03 + .06 * q) * .45, .33 + dl), (mid(q + .02), C.hem + dl)], .0050, taper=(1, .3), swell=.75), body)))
    # collar
    L.append(("deep", shape([up(-.058, .838, "c"), up(-.066, .880), up(-.056, .922, "c"), up(-.008, .903), up(.046, .876, "c"), up(.062, .850), up(.072, .815, "c")])))
    L.append(("line", ink([up(-.048, .870), up(.000, .852), up(.048, .846), up(.070, .818)], .0042, taper=(1, 1), swell=.5)))
    # the near arm swings against the near leg, or its hand is in the pocket
    if still:
        S = V(*up(-.018, .812)); A = near_arm(S, -13, 24, lu=.172, lf=.128, fine=True)[1:]; A = A[:1] + A[2:]; w = arm(S, -13, 24, .172, .128)[1]; slit = shape([(-.2, .9, "c"), (.3, .9, "c"), (w[0] + .034, w[1] + .020, "c"), (w[0] - .040, w[1] + .002, "c")])
        A = [(t, both(g, slit)) for t, g in A]; L.append(("deep", both(A[0][1].buffer(.0085, 24), body))); L += A; L.append(("line", ink([(w[0] - .046, w[1] + .001), (w[0] - .002, w[1] + .010), (w[0] + .040, w[1] + .022)], .0062, taper=(.7, .7))))
        L += canopy(top(.247), tilt); return L
    sw = wave(ph - .5, 0, 15, .03); el = 10 + max(0, sw) * .9; A = near_arm(V(*up(-.018, .812)), sw - 3, sw - 3 + el, fine=fine)
    L.append(("deep", both(join(A[0][1], A[1][1]).buffer(.0085, 24), body))); L += A
    # the umbrella
    L += canopy(top(.247), tilt); return L
man.coat = Coat(Walk())

FACE_W = [(.20, .92), (.350, .840), (.402, .745), (.408, .665), (.390, .590), (.424, .494), (.478, .424), (.464, .384), (.420, .356, "c"), (.440, .304), (.421, .262, "c"), (.435, .222), (.410, .172), (.412, .108), (.352, .032), (.24, .004), (.11, .06), (.0, .19), (-.20, .30), (-.20, .80)]
BOB = [(.350, .800, "c"), (.398, .890), (.285, .992), (.05, 1.045), (-.205, 1.000), (-.392, .855), (-.462, .650), (-.455, .420), (-.420, .210), (-.372, .055, "c"), (-.200, .030), (-.028, .075, "c"), (.012, .230), (.052, .430), (.118, .590), (.225, .715)]

def woman(ph, W=Walk(step=.31, thigh=.25, shin=.25, hip=.5385, bob=.0065), coat=None, late=.12, fine=False, still=False):
    """The woman: belted coat, bob, a scarf whose tail flutters; the near hand holds the umbrella."""
    C = coat or woman.coat; dz = W.height(ph) - W.hip; dl = W.height(ph - .06) - W.hip; lean = math.tan(math.radians(.5 if still else 2.5)); up = lambda x, z, *r: (x + max(0.0, z - .53) * lean, z + dz, *r); L = []
    du = W.height(ph - late) - W.hip; e, w = arm(V(*up(-.012, .800)), 7 + wave(ph, 0, 1.5, .1, 2), 119 + wave(ph, 0, 2, .1, 2), .160, .134); grip = V(.143, .716 + .4 * dz + .5 * du); w = grip + V(-.016, -.012); tilt = 3.0 if still else 1.8 + wave(ph, 0, 1.0, late + .06, 2)
    top = lambda d: grip + rot([0, d], tilt)
    # the tail of the scarf: a wave runs along it, once a cycle
    q = [V(*up(-.040, .868))]; n = 9
    if still: q = [V(*up(*p)) for p in ((-.040, .868), (-.078, .846), (-.103, .805), (-.112, .750), (-.128, .690))]
    else:
      for i in range(1, n): a = math.radians(214 - 10 * i / n + 26 * (i / n) * math.sin(2 * math.pi * (ph - .62 * i / n))); q.append(q[-1] + .0215 * V(math.cos(a), math.sin(a)))
    L.append(("mid", tube(curve(q), [(0, .013), (.35, .016), (1, .021)], ends=(True, False))))
    # the far arm swings behind the coat
    sw = wave(ph, 0, 13, .03); fe, fw = arm(V(*up(.004, .795)), sw, sw + 14 + max(0, sw) * .8, .158, .134); d = math.degrees(math.atan2(*(fw - fe)[::-1])) + 90
    if not still: L += [("light", shape(place(HAND, .80, fw, d))), ("line", sleeve(up(.004, .795), fe, fw, (.036, .037, .034, .033, .031)))]
    L.append(("line", tube(np.r_[[top(.30)], [top(-.050)]], [(0, .0038), (.80, .0038), (.90, .0062), (1, .0064)], n=40)))
    for near in (False, True):
        h, k, a, p, b = W.leg(ph, near); t = "deep" if near else "line"; leg = fill(join(shoe(a, p, b, BOOT), trouser(h, k, a, (.052, .046, .038, .037, .028))), .016); L.append((t, leg))
    at = up(.010, .866); nod = -3 + wave(ph, 0, .8, .12, 2); hd = lambda P, m=0: place(P, .137, at, nod + m, (-.05, .25)); L += [("light", shape(hd([(-.25, .35, "c"), (.17, .10, "c"), (.16, -.35, "c"), (-.28, -.35, "c")]))), ("light", shape(hd(FACE_W)))]
    f, b = C.at(ph); z = C.z; hf, hb = wave(ph, C.hem + .006, .010, .06, 2), wave(ph, C.hem + .006, .009, .13, 2); mid = lambda q: b[2] + (f[2] - b[2]) * q
    body = soft(shape([up(-.044, .866, "c"), up(-.076, .806), up(-.091, .738), up(-.077, .650), up(-.071, .612), up(-.090, .555), up(-.108, .490), (b[0], z[0] + dl), (b[1], z[1] + dl), (b[2], hb + dl, "c"),
                  (mid(.30), C.hem - .008 + dl), (mid(.68), C.hem - .009 + dl), (f[2], hf + dl, "c"), (f[1], z[1] + dl), (f[0], z[0] + dl), up(.093, .520), up(.073, .612), up(.078, .680), up(.083, .748), up(.064, .820), up(.046, .850, "c")]), .005); L += [("line", both(move(body, .004, -.024), leg)), ("deep", body)]                      # the coat throws a narrow shadow on the leg
    lit = shape([up(.058, .812, "c"), up(.062, .748), up(.054, .680), up(.047, .612), up(.056, .520), (f[0] - .052, z[0] + dl), (f[1] - .066, z[1] + dl), (f[2] - .072, C.hem - .03 + dl, "c"), (f[2] + .06, C.hem - .03 + dl, "c"), (f[2] + .06, .5, "c"), up(.14, .80, "c")]); L.append(("mid", both(lit, body)))
    for q0, s0 in ((.10, .555), (.42, .560)):
        L.append(("line", both(ink([up(-.066 + .20 * q0, s0), (mid(q0 + .04) * .55 + (-.04 + .10 * q0) * .45, .37 + dl), (mid(q0 + .06), C.hem - .01 + dl)], .0050, taper=(1, .3), swell=.75), body)))
    L.append(("line", both(tube(curve([up(-.10, .607), up(-.02, .616), up(.10, .611)]), [(0, .0095)], ends=(False, False), n=30), body)))
    L.append(("deep", shape(hd(BOB, wave(ph, 0, 1.6, .20, 2)))))
    L += [("line", ink(hd([(.270, .572), (.325, .556), (.378, .565)]), .0042, taper=(.6, .9), swell=.4)), *([("line", ink(hd([(.262, .672), (.322, .694), (.384, .674)]), .0038, taper=(.9, .8), swell=.5))] if fine else [])]
    L.append(("mid", shape([up(-.050, .846), up(-.056, .874), up(-.030, .892), up(.012, .888), up(.047, .874), up(.060, .852), up(.050, .832), up(.004, .824), up(-.034, .830)])))
    L.append(("line", ink([up(-.047, .866), up(.004, .857), up(.052, .862)], .0036, taper=(1, .6), swell=.6)))
    # the near arm
    S = V(*up(-.012, .800)); g = tube(bent([S, e, w], .032), [(0, .024), (.14, .041), (.30, .043), (.54, .0405), (.80, .036), (1, .033)], ends=(True, False)); a = (w - e) / np.hypot(*(w - e)); m = V(-a[1], a[0])
    L.append(("deep", both(g.buffer(.0085, 24), body))); L += fist(grip, tilt, .90, fine=fine); L.append(("mid", g)); L.append(("line", both(ink([w - a * .022 - m * .04, w - a * .019, w - a * .022 + m * .04], .0034, taper=(.2, .2)), g)))
    for u, v, s in ((.004, .030, 1), (.020, .021, 1))[:2 if fine else 0]: L.append(("line", both(ink([e + a * (.018 + u) + m * .040, e + a * (.012 + u) + m * (.040 - v * .5), e + a * (.001 + u) + m * (.040 - v)], .0036, taper=(.1, 1), swell=.2), g)))
    L += canopy(top(.246), tilt, R=.405, D=.272, e=.028, sag=.017, steep=58, tip=.026); return L
woman.coat = Coat(Walk(step=.31, thigh=.25, shin=.25, hip=.5385, bob=.0065), (.052, .046, .038, .037, .030), .200, (.108, .124, .142), (-.112, -.130, -.148), 1.25)

ABOUT = {"umbrella_man": "a man under an umbrella, walks to the right (from the harbour picture). 8 poses = two steps; one round takes him {stride:.3f} of his height forward: goes = [dx, 0, dx / ({speed:.3f} * high), rest, start]",
         "umbrella_woman": "a woman under an umbrella, belted coat, scarf; walks to the right (from the harbour picture). 8 poses = two steps; one round takes her {stride:.3f} of her height forward: goes = [dx, 0, dx / ({speed:.3f} * high), rest, start]",
         "umbrella_man_waits": "the man of umbrella_man.json, standing still, one hand in his pocket; sways a little",
         "umbrella_woman_waits": "the woman of umbrella_woman.json, standing still; sways a little"}
TONES = ". deep = coat, near leg, hair; mid = umbrella, sleeve, lit edge of the coat; light = face and hands (take the row of mid for flat silhouettes); line = far leg, shaft, thin strokes. x 0 is where the body stands"
SWAY = lambda grip, k: [{"what": "upper body", "at": [0, .40], "way": [0, 1], "long": .6, "degrees": .55, "seconds": 7.0, "late": 0.0}, {"what": "umbrella", "at": [round(grip[0] * k, 3), round(grip[1] * k, 3)], "way": [0, 1], "long": .35, "degrees": .8, "seconds": 5.2, "late": .3}]

def build(name):
    who = woman if "woman" in name else man
    if name.endswith("waits"):
        W = Stand(.026, -.030, .5425, .25, .25) if who is woman else Stand(.034, -.042); C = Hang(.200, (.108, .120, .130), (-.112, -.124, -.134)) if who is woman else Hang(.165, (.118, .126, .132), (-.122, -.128, -.134))
        L = who(.25, W, C, fine=True, still=True); T, k = fit([L], 1700); save(name, ABOUT[name] + TONES, T[0], bends=SWAY((.14, .72), k)); return [L], k
    W = Walk(step=.31, thigh=.25, shin=.25, hip=.5385, bob=.0065) if who is woman else Walk(); L = [who(i / 8) for i in range(8)]; T, k = fit(L); st = 2 * W.step * k
    about = ABOUT[name].format(stride=st, speed=st * 6 / 8) + TONES; save(name, about, poses=T); save(name + "_far", "the same, drawn plainer for people less than 150 pixels high: " + about, poses=far(L, k)); film(T, st, HERE + f"/work/film_{name}.png", high=520, cycles=1.6); return L, k

if __name__ == "__main__":
    for name in sys.argv[1:] or ABOUT: build(name)
