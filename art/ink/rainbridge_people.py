"""The people of the rain bridge: whom only the water shows. python3 art/ink/rainbridge_people.py writes art/source/holo/rainbridge_*.json (needs shapely).

They are seen for two seconds by somebody who runs the other way, upside down and through ripples. So each has one outline of its own: a yoke with two
baskets, an umbrella, a bundle on the back, a cape of straw, a child with a windmill. Their legs are long and dark, their feet pale, and a step is wide.
Six drawings are two steps, and they change with the ripples: one every sixth of a second. One round takes somebody 1.7 high .96 of a cell on.
Each comes twice, to the left and to the right, because the crowd always walks against her. The tools are those of village_people.py.
"""
import json
import math

from village_people import INK, ROOT, Pile, ring, smooth

LONG = .24                                                                 # half a step


def legs(p, i, up, z0=.80, w=.17, long=LONG):
    """Both legs of a wide step: a knee that bends, a pale foot."""
    for near in (0, 1):
        u = (i / 6 + .5 * (1 - near)) % 1
        if u < .5:
            x, z, knee = long - 4 * long * u, 0, .02
        else:
            s = (u - .5) * 2
            x, z, knee = -long + 2 * long * s * s * (3 - 2 * s), .13 * math.sin(math.pi * s), .15 * math.sin(math.pi * s) + .02
        hip, mid, foot = (.02 + x * .12, z0 + up), (.02 + x * .62 + knee, .42 + z * .8), (x, .09 + z)
        p.limb([hip, mid, foot], w, "dark")
        p.shape([(x - .09, z + .0), (x - .07, z + .10), (x + .07, z + .10), (x + .18, z + .045), (x + .17, z)], "light", INK * .8)


def head(p, X, hat=False, bun=True, face=1):
    p.shape([X(x, z) for x, z in ring(.03, 1.56, .125, .15, 9)], "light")
    if hat:
        p.shape([X(-.47, 1.58), X(.0, 1.93), X(.06, 1.93), X(.50, 1.55), X(.28, 1.53), X(-.24, 1.54)], "light")
        p.shape([X(-.47, 1.58), X(.0, 1.93), X(-.10, 1.57), X(-.24, 1.54)], "mid", 0)
        return
    p.shape(smooth([X(.13, 1.69), X(-.02, 1.76), X(-.15, 1.68), X(-.17, 1.50), X(-.09, 1.42), X(-.02, 1.56), X(.04, 1.65), X(.15, 1.64)], 2), "dark", INK * .6)
    if bun:
        p.shape([X(x, z) for x, z in ring(-.15, 1.74, .085, n=7)], "dark", INK * .6)


def coat(p, X, hem=.60, wide=.25, swing=0.0):
    """A short coat to over the knee, its edge lit, its back in the shade."""
    p.shape([X(-.13, 1.40), X(-.22, 1.22), X(-.21, .96), X(-wide - .03 * swing, hem), X(wide + .03 * swing, hem), X(.19, .96), X(.20, 1.22), X(.12, 1.40)], "mid")
    p.shape([X(-.13, 1.38), X(-.21, 1.20), X(-.20, .96), X(-wide - .03 * swing + .01, hem + .01), X(-.09, hem + .01), X(-.06, .96), X(-.05, 1.30)], "deep", 0)
    p.pen([X(-.20, .96), X(.18, .96)], .085, "dark")


def turn(i):
    return .018 * math.cos(2 * math.tau * i / 6), math.sin(math.tau * i / 6)


def yoke(i):
    """A man with a yoke: two deep baskets that swing against his step."""
    p = Pile()
    up, s = turn(i)
    X = lambda x, z: (x, z + up)
    bend = lambda x: 1.40 - .10 * (x / 1.05) ** 2
    legs(p, i, up)
    for c in (-1, 1):
        x = c * 1.0 + .05 * s
        for o in (-.19, .19):
            p.pen([X(c * 1.0, bend(1.0)), (x + o, .80 + up * 2)], .035, "line")
        p.shape([(x - .29, .82 + up * 2), (x + .29, .82 + up * 2), (x + .23, .34 + up * 2), (x - .23, .34 + up * 2)], "light")
        p.shape([(x - .29, .82 + up * 2), (x - .08, .82 + up * 2), (x - .06, .34 + up * 2), (x - .23, .34 + up * 2)], "mid", 0)
        p.pen([(x - .25, .58 + up * 2), (x + .25, .58 + up * 2)], .03, "line")
        p.shape([(x + .25 * math.cos(t), .82 + up * 2 + .15 * math.sin(t)) for t in (0, .6, 1.2, 1.9, 2.5, math.pi)], "deep", INK * .7)
    coat(p, X, swing=s)
    p.pen([X(x, bend(x)) for x in (-1.06, -.6, 0, .6, 1.06)], .075, "light", INK * .7)
    p.limb([X(-.02, 1.26), X(.24, 1.14), X(.36, 1.36)], .12, "mid")
    head(p, X, hat=True)
    return p


def umbrella(i):
    """A woman under an open umbrella, in a long robe; she carries a lamp low before her."""
    p = Pile()
    up, s = turn(i)
    X = lambda x, z: (x, z + up)
    legs(p, i, up, long=LONG * .82)
    p.shape([X(-.12, 1.40), X(-.20, 1.20), X(-.17, .98), X(-.31 - .05 * s, .26), X(.27 + .05 * s, .24), X(.17, .98), X(.18, 1.20), X(.11, 1.40)], "mid")
    p.shape([X(-.12, 1.38), X(-.19, 1.20), X(-.16, .98), X(-.30 - .05 * s, .27), X(-.12, .265), X(-.05, .98), X(-.05, 1.3)], "deep", 0)
    p.shape([X(-.18, 1.10), X(.17, 1.10), X(.17, .88), X(-.18, .88)], "dark", INK * .6)
    p.shape([X(-.17, 1.12), X(-.34, 1.10), X(-.33, .84), X(-.17, .88)], "light", INK * .8)           # the bow of her sash
    p.limb([X(.0, 1.26), X(.16, 1.02), X(.40, .98)], .12, "mid")
    p.shape([X(x, z) for x, z in ring(.42, .98, .055, n=6)], "light", INK * .7)
    head(p, X)
    p.pen([X(.13, 1.08), X(.02, 2.06)], .045, "line")
    p.limb([X(-.10, 1.26), X(-.02, 1.04), X(.13, 1.14)], .11, "deep")
    c = [(-.86, 1.86), (-.62, 2.12), (-.28, 2.29), (.0, 2.34), (.28, 2.27), (.60, 2.07), (.82, 1.79), (.55, 1.80), (.28, 1.87), (-.02, 1.89), (-.34, 1.90), (-.62, 1.87)]
    p.shape([X(x, z) for x, z in c], "light")
    p.shape([X(x, z) for x, z in ((-.86, 1.86), (-.62, 2.12), (-.28, 2.29), (.0, 2.34), (-.34, 1.90), (-.62, 1.87))], "mid", 0)
    for x, z in ((-.34, 1.90), (.28, 1.87)):
        p.pen([X(.0, 2.33), X(x, z)], .028, "line")
    return p


def bundle(i):
    """A man with a huge bundle on his back. He leans forward and holds a stick with a lamp."""
    p = Pile()
    up, s = turn(i)
    X = lambda x, z: (x + .16 * max(0, z - .6), z + up)
    legs(p, i, up)
    p.limb([X(.04, 1.24), X(.22, 1.06), X(.44, 1.14)], .12, "deep")
    p.pen([X(.34, 1.04), X(.84, 1.56)], .045, "light", INK * .6)
    coat(p, X, swing=s)
    p.shape([X(-.06, 1.52), X(-.24, 1.64), X(-.54, 1.56), X(-.70, 1.28), X(-.64, .98), X(-.42, .82), X(-.16, .84), X(-.04, 1.1)], "light")
    p.shape([X(-.54, 1.56), X(-.70, 1.28), X(-.64, .98), X(-.42, .82), X(-.34, 1.1), X(-.38, 1.4)], "mid", 0)
    p.pen([X(-.30, 1.62), X(-.34, 1.2), X(-.24, .84)], .03, "line")
    p.shape([X(-.20, 1.60), X(-.30, 1.80), X(-.16, 1.72), X(-.02, 1.78), X(-.08, 1.58)], "light", INK * .8)     # its knot
    p.limb([X(-.05, 1.28), X(.16, 1.10), X(.05, 1.30)], .11, "mid")
    head(p, X)
    return p


def cape(i):
    """A farmer in a cape of straw under a wide hat, with a staff, a lamp in his hand."""
    p = Pile()
    up, s = turn(i)
    X = lambda x, z: (x, z + up)
    legs(p, i, up)
    p.pen([(.52 + .10 * s, .02), (.44 + .05 * s, 1.52)], .05, "light", INK * .6)
    p.shape([X(-.10, 1.44), X(-.30, 1.16), X(-.46 - .03 * s, .62), X(-.34, .69), X(-.25, .58), X(-.14, .67), X(-.03, .56), X(.07, .66), X(.18, .57), X(.28, .68), X(.38 + .03 * s, .62), X(.26, 1.16), X(.10, 1.44)], "light")
    p.shape([X(-.10, 1.44), X(-.30, 1.16), X(-.46 - .03 * s, .62), X(-.34, .69), X(-.25, .58), X(-.14, .67), X(-.12, 1.1)], "mid", 0)
    for x in (-.24, .0, .19):
        p.pen([X(x * .45, 1.2), X(x * 1.1, .78)], .028, "line")
    p.limb([X(.14, 1.18), X(.30, 1.04), X(.46, 1.06)], .11, "deep")
    head(p, X, hat=True)
    return p


def child(i):
    """A child that holds up a windmill of paper."""
    p = Pile()
    up, s = turn(i)
    X = lambda x, z: (x, z + up)
    legs(p, i, up, .74, .19)
    coat(p, X, .58, .27, s)
    p.limb([X(.05, 1.22), X(.28, 1.22), X(.42, 1.44)], .13, "mid")
    p.pen([X(.38, 1.34), X(.56, 2.0)], .045, "light", INK * .6)
    a = math.tau * i / 6 / 4
    for k in range(4):                                                     # its four wings turn
        t = a + k * math.tau / 4
        q = lambda r, o: X(.57 + r * math.cos(t + o), 2.04 + r * math.sin(t + o))
        p.shape([X(.57, 2.04), q(.33, -.38), q(.30, .30)], ("light", "mid")[k % 2], INK * .7)
    m = 1.28
    H = lambda x, z: X(.02 + (x - .02) * m, 1.41 + (z - 1.41) * m)
    head(p, H)
    return p


def buyer(kind):
    """Somebody who stands before a stall, seen from behind."""
    p = Pile()
    for x in (-.12, .12):
        p.limb([(x, .8), (x, .05)], .17, "dark"); p.shape([(x - .10, 0), (x - .08, .09), (x + .08, .09), (x + .10, 0)], "light", INK * .8)
    long = .24 if kind == "sash" else .56
    p.shape([(-.14, 1.42), (-.30, 1.24), (-.25, .98), (-.31, long), (.31, long), (.25, .98), (.30, 1.24), (.14, 1.42)], "mid")
    p.shape([(-.14, 1.41), (-.29, 1.24), (-.24, .98), (-.30, long + .01), (-.10, long + .01), (-.08, 1.3)], "deep", 0)
    if kind == "sash":
        p.shape([(-.26, 1.12), (.26, 1.12), (.26, .88), (-.26, .88)], "dark", INK * .6)
        p.shape([(-.05, 1.0), (-.28, 1.20), (-.30, .88), (0, .96), (.30, .88), (.28, 1.20), (.05, 1.0), (.12, .66), (-.12, .66)], "light", INK * .8)
    else:                                                                  # a basket on his back
        p.shape([(-.25, 1.30), (.25, 1.30), (.20, .74), (-.20, .74)], "light")
        p.shape([(-.25, 1.30), (-.06, 1.30), (-.05, .74), (-.20, .74)], "mid", 0)
        for z in (.92, 1.11):
            p.pen([(-.22, z), (.22, z)], .03, "line")
    p.shape(ring(0, 1.57, .14, .16, 9), "dark")
    if kind == "sash":
        p.shape(ring(.02, 1.77, .10, n=7), "dark", INK * .8); p.pen([(-.12, 1.70), (.20, 1.82)], .03, "light")
    else:
        p.pen([(-.14, 1.60), (.14, 1.60)], .06, "light")
    return p


def write(name, about, poses, beat):
    for side, way in (("right", 1), ("left", -1)):
        tones = []
        for q in poses:
            q.way = way
            tones.append(q.tones())
        f = dict(about=f"{about}, to the {side}", kind="flat")
        f.update(dict(poses=[dict(tones=t) for t in tones], beat=beat) if len(tones) > 1 else dict(tones=tones[0]))
        f.update(bends=[], rings=[], foot=0)
        json.dump(f, open(f"{ROOT}/art/source/holo/rainbridge_{name}_{side}.json", "w"), separators=(",", ":"))
    print(name, len(poses), "drawings", sum(len(r) for t in tones for v in t.values() for s in v for r in s), "points")


if __name__ == "__main__":
    for name, draw in dict(yoke=yoke, umbrella=umbrella, bundle=bundle, cape=cape, child=child).items():
        write(name, draw.__doc__.split(".")[0].split(":")[0].lower(), [draw(i) for i in range(6)], 6)
    for kind in ("sash", "basket"):
        write("buyer_" + kind, "somebody who stands before a stall and waits", [buyer(kind)], 0)
