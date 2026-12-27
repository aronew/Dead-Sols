"""One mechanical hand, exact: a broad back of cream plate, a dark palm, three fingers of three joints and a thumb. The Sparehand walks on
three of them. Machines are inked straight from the model (art/ink/machine.py), so what is built here is what the player sees.

The hand's own frame: the wrist is the origin, x runs along it to the fingers, z out of its back. side: 1 has the thumb at +y, -1 at -y.
Fingers bend towards -z. Lengths are in cells for size 1; a larger hand is the same one with another size.
"""
import math

from mathutils import Matrix, Vector

import inkmat as im

# lit, shadow
COLOURS = dict(cream=("#E9DABE", "#766770"), worn=("#BFA68C", "#52495C"), palm=("#766770", "#171926"), joint=("#434861", "#1B1D2C"), dark=("#2A2D42", "#171926"),
               seam=("#766770", "#766770"), black=("#171926", "#171926"))

LONG = 0.285                                    # wrist to knuckles
# where each digit begins, which way it points (degrees from x, towards the thumb), how long its joints are, half as wide as it is, how its bends
# share out, and the colour of its last joint
DIGITS = dict(
    a=dict(root=(0.274, 0.110, -0.004), way=9, long=(0.176, 0.182, 0.170), wide=0.047, share=(1.0, 0.62), tip="cream"),
    b=dict(root=(0.285, 0.000, 0.004), way=0, long=(0.182, 0.190, 0.172), wide=0.047, share=(1.0, 0.62), tip="cream"),
    c=dict(root=(0.262, -0.110, -0.006), way=-11, long=(0.166, 0.176, 0.166), wide=0.045, share=(1.0, 0.62), tip="worn"),
    t=dict(root=(0.112, 0.128, -0.058), way=62, long=(0.134, 0.158, 0.158), wide=0.046, share=(1.0, 0.70), tip="worn", up=(0.0, 0.62, 0.78)),
    u=dict(root=(0.100, -0.118, -0.056), way=-66, long=(0.128, 0.150, 0.150), wide=0.038, share=(1.0, 0.70), tip="dark", up=(0.0, -0.62, 0.78)),
)


def materials(prefix="h_", colours=COLOURS, near=0.09, bias=-0.10):
    """Every face says itself which piece it belongs to, so the colours are shared by all hands. near: only what is closer than this throws a
    shadow. The fingers stay two clean tones, and a hand does not black out the ones that hang under it. bias: below 0 the light reaches round."""
    return {k: im.ink_material(prefix + k, *v, id_attr=True, crease=False, shadow_len=near, bias=dict(cream=bias, worn=2.5 * bias).get(k, 0.05), emissive=v[0] == v[1]) for k, v in colours.items()}


def eight(w, h, c=0.013, d=0.016):
    """A plate seen from its end: flat on top, straight sides, small bevels."""
    return [(-w + c, h), (w - c, h), (w, h - c), (w, -h + d), (w - d, -h), (-w + d, -h), (-w, -h + d), (-w, h - c)]


def bar(stations, c=0.013, d=0.016):
    """stations: (x, half width, half height[, how far its middle is lifted])"""
    return im.loft([[(x, y, z + (q[0] if q else 0)) for y, z in eight(w, h, min(c, w * .5), min(d, h * .7))] for x, w, h, *q in stations])


def barrel(r, half, at=(0, 0, 0), n=22, edge=0.008):
    """A drum across the finger."""
    x, y, z = at
    ring = lambda s, r: [(x + r * math.cos(t), y + s, z + r * math.sin(t)) for t in (math.tau * k / n for k in range(n))]
    return im.loft([ring(-half, r - edge), ring(-half + edge, r), ring(half - edge, r), ring(half, r - edge)])


def ringed(profile, n=44):
    """profile: (x, radius), turned round the x axis."""
    return im.loft([[(x, r * math.cos(t), r * math.sin(t)) for t in (math.tau * k / n for k in range(n))] for x, r in profile])


class Hand:
    def __init__(self, name, m, side=1, size=1.0, digits="abct", own=None):
        """digits: which of DIGITS it has. own: {digit: what is different there}"""
        self.name, self.m, self.side, self.size = name, m, side, size
        self.digits = {k: dict(DIGITS[k], **(own or {}).get(k, {})) for k in digits}
        self.parts = {}

    # ------------------------------------------------------------ the model
    def _done(self, name, b):
        ob = b.build(f"{self.name}_{name}", smooth_angle=0)
        ob.data.transform(Matrix.Scale(self.size, 4))
        ob.rotation_mode = "QUATERNION"
        self.parts[name] = ob

    def _new(self):
        Hand.pid = getattr(Hand, "pid", 0) + 50
        b = im.Builder()
        b.pid = Hand.pid
        return b

    def build(self):
        s, m = self.side, self.m
        b = self._new()
        # the back: round at the wrist, flat and broad at the knuckles
        shape = [(0.016, .098, .080, .032, -.064), (0.038, .114, .091, .036, -.064), (0.090, .134, .090, .032, -.056), (0.170, .154, .078, .022, -.044),
                 (0.236, .162, .060, .010, -.038), (0.268, .157, .044, .000, -.032)]

        def cut(x, w, c, e, low):
            return [(x, -w * .93, low), (x, -w, low + .012), (x, -w, e), (x, -w * .74, e + (c - e) * .72), (x, -w * .30, c), (x, w * .30, c), (x, w * .74, e + (c - e) * .72), (x, w, e), (x, w, low + .012), (x, w * .93, low)]
        back = b.group()
        b.add(im.loft([cut(*q) for q in shape]), m["cream"], pid=back)

        def top(x, y):
            for p, q in zip(shape, shape[1:]):
                if p[0] <= x <= q[0]:
                    k = (x - p[0]) / (q[0] - p[0])
                    w, c, e = (p[i] + (q[i] - p[i]) * k for i in (1, 2, 3))
                    y = abs(y)
                    edge = e + (c - e) * .72
                    return c if y <= w * .3 else c + (edge - c) * (y - w * .3) / (w * .44) if y <= w * .74 else edge + (e - edge) * (y - w * .74) / (w * .26)
            return shape[-1][2]
        # the furrows between the knuckles: painted, no ink of their own
        for y0, y1, x0, wide in ((.057, .042, .130, .0054), (-.057, -.040, .155, .0048), (.112, .086, .205, .0036)):
            path = [(x0 + (.262 - x0) * k / 8, s * (y1 + (y0 - y1) * (k / 8) ** 1.5), k / 8) for k in range(9)]
            v, f = [], []
            for x, y, k in path:
                w = wide * (.25 + .75 * k)
                v += [(x, y - w, top(x, y - w) + .002), (x, y + w, top(x, y + w) + .002)]
            f = [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(8)]
            b.add((v[:10], f[:4]), m["seam"], pid=back)
            b.add((v[8:], f[:4]), m["black"], pid=back)
        # the palm: a heel and a pad with a dip between them
        w = lambda x, d, k: [(x, -k, -.030), (x, -k, -.030 - d * .55), (x, -k * .72, -.030 - d), (x, k * .72, -.030 - d), (x, k, -.030 - d * .55), (x, k, -.030)]
        b.add(im.loft([w(.018, .020, .080), w(.060, .058, .106), w(.140, .080, .124), w(.166, .076, .132), w(.264, .010, .142)]), m["palm"], pid=back)
        # knuckles, and what the thumb hangs in
        for k, d in self.digits.items():
            x, y, z = d["root"]
            if k in "tu":
                turn = Matrix.Translation((x, s * y, z)) @ Matrix.Rotation(math.radians(s * d["way"]), 4, "Z")
                b.add(im.ellipsoid((-.020, 0, .006), (.042, .050, .040), 12, 8), m["dark"], turn)
            else:
                turn = Matrix.Translation((x, s * y, z)) @ Matrix.Rotation(math.radians(s * d["way"]), 4, "Z")
                b.add(barrel(.037, d["wide"] - .003), m["joint"], turn)
        self._done("palm", b)
        # the cuff it turns in
        b = self._new()
        b.add(ringed([(-.215, .070), (-.105, .088), (-.100, .060)], 36), m["dark"])
        b.add(ringed([(-.112, .096), (-.104, .112), (-.092, .1175), (-.030, .1175), (-.020, .112), (-.014, .098)]), m["cream"])
        b.add(ringed([(-.040, .099), (.014, .099), (.024, .090)]), m["dark"])
        self._done("cuff", b)
        for k, d in self.digits.items():
            n, W = len(d["long"]), d["wide"]
            for i, L in enumerate(d["long"]):
                b = self._new()
                h, last = W * .88, i == n - 1
                if i:
                    b.add(barrel(h * .86, W * .86), m["dark"])
                a = .009 if i else .012
                if last:
                    e, tone = L - .014, m[d["tip"]]
                    pid = b.add(bar([(a, W * .82, h * .80), (a + .012, W * .98, h * .98), (L * .42, W, h), (e - .004, W * .82, h * .80), (e, W * .80, h * .77)]), tone)
                    b.add(bar([(e, W * .80, h * .77), (L - .005, W * .76, h * .72), (L, W * .62, h * .56)]), m["dark"] if d.get("pad", True) else tone, pid=pid)
                else:
                    b.add(bar([(a, W * .82, h * .80), (a + .014, W, h), (L - .024, W * .98, h * .98), (L - .008, W * .84, h * .84)]), m["cream"])
                self._done(f"{k}{i}", b)
        return self

    # ------------------------------------------------------------ how it is held
    def root(self, k):
        x, y, z = self.digits[k]["root"]
        return Vector((x, self.side * y, z)) * self.size

    def reach(self, k):
        return sum(self.digits[k]["long"]) * self.size

    def bent(self, k, spread, *bends):
        """A digit by its joints: how far it is spread away from its own direction, then every bend, plus is towards the palm. -> [(along, outward)] in the hand's frame."""
        d, s = self.digits[k], self.side
        a = math.radians(d["way"] + spread)
        up = Vector(d.get("up", (0, 0, 1)))
        up = Vector((up.x, s * up.y, up.z)).normalized()
        x = Vector((math.cos(a), s * math.sin(a), 0))
        x = (x - up * x.dot(up)).normalized()
        out, z = [], up
        for i in range(len(d["long"])):
            t = math.radians(bends[i] if i < len(bends) else bends[-1])
            x, z = (x * math.cos(t) - z * math.sin(t)).normalized(), (z * math.cos(t) + x * math.sin(t)).normalized()
            out.append((x.copy(), z.copy()))
        return out

    def to(self, k, target, bow):
        """A digit that ends at a point (in the hand's frame), its joints pushed out towards bow. The bends share out as DIGITS says."""
        d = self.digits[k]
        L = [v * self.size for v in d["long"]]
        go = Vector(target) - self.root(k)
        far = min(max(go.length, .12 * sum(L)), sum(L) * .9995)
        e = go.normalized()
        o = Vector(bow) - e * Vector(bow).dot(e)
        o = o.normalized() if o.length > 1e-4 else e.orthogonal().normalized()

        def chain(b):
            t, x, y, ts = 0.0, L[0], 0.0, [0.0]
            for l, w in zip(L[1:], d["share"]):
                t -= b * w
                x, y = x + l * math.cos(t), y + l * math.sin(t)
                ts.append(t)
            return x, y, ts
        lo, hi = 0.0, math.radians(175) / max(d["share"])
        for _ in range(40):
            mid = (lo + hi) / 2
            x, y, _t = chain(mid)
            lo, hi = (mid, hi) if math.hypot(x, y) > far else (lo, mid)
        x, y, ts = chain((lo + hi) / 2)
        a = -math.atan2(y, x)
        return [(e * math.cos(a + t) + o * math.sin(a + t), o * math.cos(a + t) - e * math.sin(a + t)) for t in ts]

    def places(self, M, held, cuff):
        """M: the hand in the world. held: {digit: [(along, outward), ...]}. cuff: where its sleeve is. -> {part: matrix}, {digit: its end}"""
        out, ends = {"palm": M, "cuff": cuff}, {}
        for k, segs in held.items():
            p = self.root(k)
            for i, (x, z) in enumerate(segs):
                R = Matrix((x, z.cross(x), z)).transposed().to_4x4()
                out[f"{k}{i}"] = M @ Matrix.Translation(p) @ R
                p = p + x * self.digits[k]["long"][i] * self.size
            ends[k] = M @ p
        return out, ends
