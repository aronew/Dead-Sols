"""Architecture kit for the first biome, the Noon Grave: a clockwork cathedral grown around a dead sun.

Shape language: circles, rings and rays (time, suns), cut by verticals. Everything is built from
primitives through inkmat.Builder so each block gets its own ink line.
Coordinates: x right, z up, y into the screen. The play plane is y = 0.
"""
import math
import random

from mathutils import Matrix, Vector

import inkmat as im

# name: (lit, shadow, interior line)
E = dict(
    stone=("#86B5AB", "#4F8489", "#1F3F4C"), stoneD=("#5F9196", "#3A6573", "#18323F"), pale=("#DCE6C8", "#95B7AB", "#3A5C66"),
    brass=("#D9A96C", "#9D6C55", "#4A2E35"), copper=("#B4654E", "#7C4146", "#3B2030"), iron=("#48627C", "#2D415C", "#121E2F"),
    cloth=("#B6574D", "#7D3740", "#3A1A29"), clothD=("#944348", "#6B2F3C", "#3A1A29"), void=("#2A4A5C", "#223D50", "#122332"),
    sunA=("#5FA09B", "#437F84", "#2B5E68"), sunB=("#4F9094", "#3A7480", "#275864"),
    glow=("#FFF2CC", "#FFF2CC", "#F0B98A"), lamp=("#FFE3A3", "#FFE3A3", "#D98A55"),
    # the ground you stand on: near-black with lines a little lighter than the fill
    mass=("#1A1630", "#1A1630", "#2C2749"), relief=("#262143", "#1C1833", "#3D376A"), relief2=("#2F2A52", "#201C3A", "#4A437C"),
    cap=("#A9D6BF", "#4B7C86", "#16283A"), capF=("#3E5F72", "#2C4258", "#131F31"), trim=("#6E8F92", "#3C5768", "#16283A"),
    plant=("#4A3F63", "#2F2847", "#17132A"), petal=("#C98B52", "#85514A", "#3A2230"), seed=("#5B3A4C", "#3C2639", "#1F1426"),
    # indoors: dark enough that walking out into the light is an event
    wall=("#3C5C74", "#294258", "#152537"), wallD=("#2F4A62", "#20354B", "#11202F"),
    pillar=("#6FA39F", "#3E6E79", "#18323F"), rust=("#9C7063", "#6E4F55", "#33222E"), shade=("#120E24", "#120E24", "#120E24"),
)
# How far a cast shadow may reach, in cells. Long ones paint big dark slabs across the floor.
SHADOW = dict(cap=0.9, capF=0.9, pillar=1.2, petal=0.3, plant=0.3)


class Kit(im.Builder):
    def __init__(self, seed=1, prefix="e_"):
        super().__init__(seed)
        self.props, self.shear = [], 0.0
        self.m = {k: im.ink_material(prefix + k, *v[:2], line=v[2], id_attr=True, emissive=k in ("glow", "lamp"),
                                     bias=0.02, shadow_len=SHADOW.get(k, 7.0), ao=0.9 if k not in ("glow", "lamp", "mass") else 0.0,
                                     weight=0.55 if k in ("glow", "lamp") else 1.0)
                  for k, v in E.items()}

    def prop(self, name, x, z, s=1.0, y=0.0, flip=False, order="front", speed=1.0):
        """Leave this one out of the painting; the game places and animates it."""
        self.props.append(dict(name=name, x=x, z=z + self.shear * y, s=s, flip=flip, order=order, speed=round(speed, 3),
                               phase=round(self.rng.uniform(0, 6.28), 2)))

    def put(self, geo, mat, matrix=None, pid=None):
        return self.add(geo, self.m[mat], matrix, pid)

    def j(self, amt):
        return self.rng.uniform(-amt, amt)

    # ------------------------------------------------------------ small parts
    def block(self, x0, x1, y0, y1, z0, z1, mat, wob=0.012):
        """A cut stone: a box that is never quite square."""
        v, f = im.box(x0, x1, y0, y1, z0, z1)
        v = [(x + self.j(wob), y, z + self.j(wob)) for x, y, z in v]
        return self.put((v, f), mat)

    def disc(self, cx, cz, r, y0, y1, mat, n=40):
        return self.put(im.prism(im.circle(cx, cz, r, n), y0, y1), mat)

    def ring(self, cx, cz, r0, r1, y0, y1, mat, a0=0.0, a1=2 * math.pi, pid=None):
        return self.put(im.annulus(cx, cz, r0, r1, y0, y1, a0, a1), mat, pid=pid)

    def rivets(self, cx, cz, r, n, size, y, mat, a0=0.0, a1=2 * math.pi):
        for k in range(n):
            a = a0 + (a1 - a0) * (k + 0.5) / n
            self.disc(cx + r * math.cos(a), cz + r * math.sin(a), size, y - 0.03, y + 0.05, mat, 10)

    def pipe(self, pts, r, mat, flange=2.2, y=0.0):
        P = [Vector((p[0], p[2] if len(p) > 2 else y, p[1])) for p in pts]
        path = [P[0]]
        for i in range(1, len(P) - 1):   # round the corners
            a, b, c = P[i - 1], P[i], P[i + 1]
            k = min(r * 3.2, (a - b).length * 0.45, (c - b).length * 0.45)
            p, q = b + (a - b).normalized() * k, b + (c - b).normalized() * k
            path += [p.lerp(b, t).lerp(b.lerp(q, t), t) for t in (0, 0.25, 0.5, 0.75, 1)]
        path.append(P[-1])
        self.put(im.sweep(path, r, 12), mat)
        if flange:
            for a, b in zip(P, P[1:]):
                L = (b - a).length
                n = int(L / flange)
                d = (b - a).normalized()
                for k in range(1, n + 1):
                    c = a + d * (L * k / (n + 1))
                    self.put(im.cylinder(c - d * r * 0.35, c + d * r * 0.35, r * 1.38, n=14), mat)

    def cable(self, p0, p1, sag, r=0.03, mat="iron", n=18):
        a, b = Vector(p0), Vector(p1)
        self.put(im.sweep([a.lerp(b, t) - Vector((0, 0, sag * 4 * t * (1 - t))) for t in [k / n for k in range(n + 1)]], r, 6), mat)

    def chain(self, x, y, z0, z1, mat="iron", s=0.13):
        n = int((z1 - z0) / (s * 1.35))
        for k in range(n):
            z = z1 - (k + 0.5) * s * 1.35
            if k % 2:
                self.put(im.box(x - s * 0.14, x + s * 0.14, y - 0.05, y + 0.05, z - s * 0.86, z + s * 0.86), mat)
            else:
                pts = [(x + s * 0.42 * math.cos(t), z + s * 0.86 * math.sin(t)) for t in [2 * math.pi * i / 14 for i in range(14)]]
                hole = [(x + s * 0.20 * math.cos(t), z + s * 0.60 * math.sin(t)) for t in [2 * math.pi * i / 14 for i in range(14)]]
                self.put(im.holed(pts, [hole], y - 0.025, y + 0.025), mat)

    def gear(self, cx, cz, r, teeth, y0, y1, mat, spokes=6, phase=None, hub="iron"):
        ph = self.rng.random() if phase is None else phase
        holes = []
        r_in, r_out = r * 0.30, r * 0.78
        for k in range(spokes):
            a0 = ph + 2 * math.pi * (k + 0.13) / spokes
            a1 = ph + 2 * math.pi * (k + 0.87) / spokes
            m = 8
            loop = [(cx + r_out * math.cos(a0 + (a1 - a0) * i / m), cz + r_out * math.sin(a0 + (a1 - a0) * i / m)) for i in range(m + 1)]
            loop += [(cx + r_in * math.cos(a1 + (a0 - a1) * i / 4 - 0.0), cz + r_in * math.sin(a1 + (a0 - a1) * i / 4)) for i in range(5)]
            holes.append(loop)
        self.put(im.holed(im.gear_poly(cx, cz, r, teeth, r * 0.09, ph), holes, y0, y1), mat)
        self.ring(cx, cz, r * 0.86, r * 0.92, y0 - 0.04, y0 + 0.02, mat)
        self.disc(cx, cz, r * 0.20, y0 - 0.10, y0 + 0.05, hub, 24)
        self.disc(cx, cz, r * 0.09, y0 - 0.16, y0, mat, 16)

    def dial(self, cx, cz, r, y, mats=("stoneD", "stone", "brass"), ticks=24, a0=0.0, a1=2 * math.pi, hand=None):
        """Engraved sundial face: rim, hour ticks, inner ring."""
        self.ring(cx, cz, r * 0.86, r, y - 0.12, y + 0.10, mats[0], a0, a1)
        self.ring(cx, cz, r * 0.80, r * 0.86, y - 0.16, y + 0.10, mats[2], a0, a1)
        self.ring(cx, cz, r * 0.0 + 0.02, r * 0.80, y - 0.02, y + 0.10, mats[1], a0, a1)
        for k in range(ticks):
            a = a0 + (a1 - a0) * (k + 0.5) / ticks
            L, w = (0.20, 0.022) if k % 3 == 0 else (0.11, 0.013)
            M = Matrix.Translation((cx, 0, cz)) @ Matrix.Rotation(-a, 4, "Y")
            self.put(im.box(r * (0.77 - L), r * 0.77, y - 0.06, y, -w * r, w * r), mats[0], M)
        self.ring(cx, cz, r * 0.34, r * 0.38, y - 0.06, y + 0.05, mats[2], a0, a1)
        if hand is not None:
            M = Matrix.Translation((cx, 0, cz)) @ Matrix.Rotation(-hand, 4, "Y")
            self.put(im.prism([(-0.22 * r, -0.03 * r), (0.70 * r, 0), (-0.22 * r, 0.03 * r)], y - 0.20, y - 0.12), "iron", M)
            self.disc(cx, cz, r * 0.07, y - 0.26, y, mats[2], 20)

    def armillary(self, cx, cz, r, y, mat="brass", rings=3, tilt=0.4, w=0.09):
        for k in range(rings):
            rr = r * (1 - 0.13 * k)
            v, f = im.annulus(0, 0, rr - w * r, rr, -w * r * 0.55, w * r * 0.55, n=80)
            M = Matrix.Translation((cx, y, cz)) @ Matrix.Rotation(tilt * (k - 0.3) * 1.7, 4, "X") @ Matrix.Rotation(0.5 + 0.85 * k, 4, "Z")
            self.put((v, f), mat, M)
        self.put(im.ellipsoid((cx, y, cz), (r * 0.24,) * 3, 28, 16), "iron")
        self.put(im.cylinder((cx - r * 0.35, y, cz - r * 1.18), (cx + r * 0.35, y, cz + r * 1.18), r * 0.022, n=10), mat)

    def lantern(self, x, y, z, s=1.0, drop=1.0):
        """Hanging lamp: cap, glowing seed, finial."""
        self.put(im.cylinder((x, y, z + 0.30 * s), (x, y, z + drop), 0.016 * s, n=6), "iron")
        self.put(im.lathe([(0.02 * s, 0.34 * s), (0.07 * s, 0.30 * s), (0.20 * s, 0.17 * s), (0.215 * s, 0.13 * s), (0.02 * s, 0.13 * s)], 20,
                          (x, y, z)), "iron")
        self.put(im.ellipsoid((x, y, z), (0.125 * s, 0.125 * s, 0.155 * s), 20, 14), "lamp")
        self.put(im.lathe([(0.02 * s, -0.12 * s), (0.10 * s, -0.12 * s), (0.055 * s, -0.19 * s), (0.012 * s, -0.33 * s)], 16, (x, y, z)), "iron")

    # ------------------------------------------------------------ big parts
    def column(self, x, y, z0, z1, r, mat="stone", dark="stoneD", trim="brass", broken=False):
        h = z1 - z0
        for i, (k, hh) in enumerate(((1.55, 0.26), (1.34, 0.20))):
            self.block(x - r * k, x + r * k, y - r * k, y + r * k, z0 + (0 if i == 0 else 0.26) * r * 2, z0 + (0.26 + (0.20 if i else 0)) * r * 2, dark)
        zb = z0 + 0.92 * r
        self.put(im.lathe([(r * 1.22, 0), (r * 1.28, r * 0.10), (r * 1.20, r * 0.22), (r * 1.0, r * 0.30)], 28, (x, y, zb)), trim)
        # fluted drums
        top = z1 - (0 if broken else 1.25 * r)
        z = zb + r * 0.28
        n = max(1, int((top - z) / (r * 3.2)))
        for k in range(n):
            a, b = z + (top - z) * k / n, z + (top - z) * (k + 1) / n
            ring = []
            for q in range(48):
                t = 2 * math.pi * q / 48
                rr = r * (1.0 if q % 4 < 2 else 0.90) * (1 - 0.06 * (k / n))
                ring.append((rr * math.cos(t), rr * math.sin(t)))
            tip = [(x + p, y + q, b - 0.02 + (self.j(0.35) * r if broken and k == n - 1 else 0)) for p, q in ring]
            self.put(im.loft([[(x + p, y + q, a) for p, q in ring], tip]), mat)
        if not broken:
            self.put(im.lathe([(r * 0.98, 0), (r * 1.20, r * 0.14), (r * 1.02, r * 0.28), (r * 1.42, r * 0.75)], 28, (x, y, top)), trim)
            self.block(x - r * 1.6, x + r * 1.6, y - r * 1.5, y + r * 1.5, top + r * 0.72, z1, dark)

    def arch(self, cx, z0, w, h, y0, y1, thick, mat="stone", n=13, a0=0.0, a1=math.pi, legs=True, key="brass"):
        """Round arch of separate voussoirs. (cx, z0) is the middle of its foot line."""
        r = w / 2
        zc = z0 + h - r
        for k in range(n):
            a = a0 + (a1 - a0) * k / n
            b = a0 + (a1 - a0) * (k + 1) / n
            g = 0.010 / r
            mid = k == n // 2 and abs(a1 - a0 - math.pi) < 0.01
            self.put(im.annulus(cx, zc, r, r + thick * (1.35 if mid else 1), y0 - (0.08 if mid else self.rng.uniform(0, 0.05)), y1, a + g, b - g, 5),
                     key if mid else mat)
        self.ring(cx, zc, r - 0.10 * thick, r + 0.10 * thick, y0 - 0.09, y1, key, a0, a1)
        if legs:
            for s in (-1, 1):
                x0, x1 = sorted((cx + s * r, cx + s * (r + thick)))
                z = z0
                while z < zc - 0.05:
                    hh = min(self.rng.uniform(0.5, 0.95), zc - z)
                    self.block(x0, x1, y0 - self.rng.uniform(0, 0.05), y1, z + 0.01, z + hh - 0.01, mat, 0.006)
                    z += hh

    def frieze(self, x0, x1, z0, h, y0, y1, mat="stone", motif="stoneD", trim="brass"):
        """Entablature: two mouldings and a run of ring motifs."""
        self.put(im.box(x0, x1, y0 + 0.05, y1, z0, z0 + h), mat)
        self.put(im.box(x0 - 0.05, x1 + 0.05, y0 - 0.10, y1, z0 + h * 0.86, z0 + h), motif)
        self.put(im.box(x0 - 0.02, x1 + 0.02, y0 - 0.05, y1, z0, z0 + h * 0.12), motif)
        self.put(im.box(x0, x1, y0 - 0.06, y1, z0 + h * 0.80, z0 + h * 0.86), trim)
        r = h * 0.27
        n = max(1, int((x1 - x0) / (h * 0.95)))
        for k in range(n):
            cx = x0 + (x1 - x0) * (k + 0.5) / n
            cz = z0 + h * 0.46
            self.ring(cx, cz, r * 0.72, r, y0 - 0.03, y0 + 0.08, motif)
            self.disc(cx, cz, r * 0.34, y0 - 0.05, y0 + 0.08, trim if k % 2 == 0 else motif, 18)

    def banner(self, x, y, z, w, h, mat="cloth", emblem="brass"):
        """Hanging cloth with folds, a sun sign and a torn hem."""
        nx, nz = 14, 22
        ph = self.rng.uniform(0, 6)
        v, f = [], []
        cut = [self.rng.uniform(0, 0.10) + 0.12 * abs(((i + 1) % 5) - 2) / 2 for i in range(nx + 1)]
        for k in range(nz + 1):
            u = k / nz
            for i in range(nx + 1):
                t = i / nx
                zz = z - u * h * (1 - cut[i] * (u > 0.0))
                v.append((x + (t - 0.5) * w * (1 - 0.06 * math.sin(math.pi * u)), y + 0.06 * math.sin(t * 9 + ph) * (0.3 + u), zz))
        for k in range(nz):
            for i in range(nx):
                a = k * (nx + 1) + i
                f.append((a, a + nx + 1, a + nx + 2, a + 1))
        self.put((v, f), mat)
        self.put(im.cylinder((x - w * 0.58, y, z + 0.02), (x + w * 0.58, y, z + 0.02), 0.045, n=10), "iron")
        for q, (t, a, b) in enumerate(((0.20, 0.0, 0.62), (0.80, 0.0, 0.74), (0.32, 0.50, 0.90), (0.66, 0.56, 0.92), (0.50, 0.70, 0.88))):
            xx = x + (t - 0.5) * w
            self.put(im.prism([(xx - 0.030 * w, z - a * h), (xx + 0.030 * w, z - a * h), (xx + 0.004 * w, z - b * h)], y - 0.11, y - 0.09), "clothD")
        for q in (0.045, 0.075):
            self.put(im.box(x - w * 0.5, x + w * 0.5, y - 0.115, y - 0.09, z - h * (q + 0.012), z - h * q), emblem)
        cz = z - h * 0.40
        self.ring(x, cz, w * 0.20, w * 0.25, y - 0.12, y - 0.08, emblem)
        self.disc(x, cz, w * 0.105, y - 0.12, y - 0.08, emblem, 20)
        for k in range(12):
            M = Matrix.Translation((x, 0, cz)) @ Matrix.Rotation(-2 * math.pi * k / 12, 4, "Y")
            self.put(im.prism([(w * 0.28, -w * 0.022), (w * (0.40 if k % 2 == 0 else 0.35), 0), (w * 0.28, w * 0.022)], y - 0.12, y - 0.08), emblem, M)

    def statue(self, x, y, z0, h, face=1, mats=("stone", "stoneD", "brass"), head=True, hold="hand"):
        """A colossal sundial-bearer: pleated robe, bell sleeves, blank mask, a crown of rays."""
        base, dark, trim = mats
        r = self.rng
        self.block(x - 0.30 * h, x + 0.30 * h, y - 0.24 * h, y + 0.24 * h, z0, z0 + 0.045 * h, dark, 0)
        self.block(x - 0.26 * h, x + 0.26 * h, y - 0.21 * h, y + 0.21 * h, z0 + 0.045 * h, z0 + 0.08 * h, base, 0)
        zb = z0 + 0.08 * h

        def tube(prof, folds, amp, mat, n=96, turn=0.0):
            rings = []
            for t, rx, ry, dx in prof:
                rings.append([(x + face * dx * h + rx * h * (1 + amp * (1 - t) * math.cos(folds * a + turn)) * math.cos(a),
                               y + ry * h * (1 + amp * (1 - t) * math.cos(folds * a + turn)) * math.sin(a), zb + t * h) for a in [2 * math.pi * k / n for k in range(n)]])
            self.put(im.loft(rings), mat)
        tube([(0.0, 0.215, 0.165, 0), (0.10, 0.195, 0.150, 0), (0.30, 0.155, 0.125, 0), (0.46, 0.130, 0.105, 0.005), (0.56, 0.135, 0.10, 0.01)], 13, 0.12, base)
        # sash and hanging panel with an engraved dial
        tube([(0.445, 0.140, 0.112, 0.005), (0.475, 0.140, 0.112, 0.005)], 1, 0.0, trim)
        self.put(im.prism([(x - 0.052 * h, zb + 0.45 * h), (x + 0.052 * h, zb + 0.45 * h), (x + 0.066 * h, zb + 0.05 * h), (x, zb + 0.015 * h), (x - 0.066 * h, zb + 0.05 * h)],
                          y - 0.200 * h, y - 0.10 * h), dark)
        for q in (0.36, 0.27, 0.18):
            self.ring(x, zb + q * h, 0.018 * h, 0.028 * h, y - 0.212 * h, y - 0.19 * h, trim)
        # cape
        tube([(0.40, 0.200, 0.135, 0.0), (0.47, 0.190, 0.130, 0.0), (0.575, 0.150, 0.110, 0.008), (0.635, 0.088, 0.075, 0.016), (0.66, 0.055, 0.055, 0.02)], 11, 0.075, dark, turn=0.6)
        # sleeves meeting on the chest
        for s in (-1, 1):
            p0 = Vector((x + s * 0.135 * h, y - 0.02 * h, zb + 0.565 * h))
            p1 = Vector((x + s * 0.190 * h, y - 0.09 * h, zb + 0.400 * h))
            p2 = Vector((x + s * 0.050 * h, y - 0.205 * h, zb + 0.415 * h))
            path = [p0 * (1 - t) ** 2 + p1 * 2 * t * (1 - t) + p2 * t ** 2 for t in [k / 9 for k in range(10)]]
            self.put(im.sweep(path, [(0.050 + 0.016 * (k / 9) ** 1.5) * h for k in range(10)], 18), base)
            self.put(im.cylinder(path[-1] - (path[-1] - path[-2]) * 0.3, path[-1] + (path[-1] - path[-2]) * 0.10, 0.070 * h, 0.072 * h, 20), trim)
            self.put(im.ellipsoid((x + s * 0.016 * h, y - 0.225 * h, zb + (0.425 + 0.022 * s) * h), (0.028 * h, 0.024 * h, 0.026 * h), 14, 10), base)
        if hold == "hand":      # a clock hand held point-down, like a sword at rest
            self.put(im.prism([(x - 0.012 * h, zb + 0.50 * h), (x + 0.012 * h, zb + 0.50 * h), (x + 0.020 * h, zb + 0.13 * h), (x, zb + 0.0 * h), (x - 0.020 * h, zb + 0.13 * h)],
                              y - 0.262 * h, y - 0.240 * h), trim)
            self.ring(x, zb + 0.16 * h, 0.026 * h, 0.040 * h, y - 0.270 * h, y - 0.235 * h, trim)
            self.ring(x, zb + 0.53 * h, 0.018 * h, 0.032 * h, y - 0.265 * h, y - 0.235 * h, trim)
        if not head:
            return
        cx, cz = x + face * 0.030 * h, zb + 0.735 * h
        n = 18
        for k in range(n):
            a = 2 * math.pi * (k + 0.5) / n
            L = (0.185 if k % 2 == 0 else 0.150) * h
            if r.random() < 0.13:
                L *= 0.72
            c, s_ = math.cos(a), math.sin(a)
            w = 0.012 * h
            self.put(im.prism([(cx + 0.118 * h * c + w * s_, cz + 0.118 * h * s_ - w * c), (cx + L * c, cz + L * s_), (cx + 0.118 * h * c - w * s_, cz + 0.118 * h * s_ + w * c)],
                              y + 0.015 * h, y + 0.035 * h), trim)
        self.ring(cx, cz, 0.098 * h, 0.120 * h, y + 0.005 * h, y + 0.040 * h, trim)
        self.put(im.ellipsoid((cx - face * 0.012 * h, y + 0.004 * h, cz - 0.006 * h), (0.078 * h, 0.075 * h, 0.092 * h), 30, 20), dark)
        self.put(im.ellipsoid((cx + face * 0.010 * h, y - 0.042 * h, cz - 0.008 * h), (0.056 * h, 0.050 * h, 0.072 * h), 28, 18), "pale")
        for s in (-1, 1):
            ex = cx + face * 0.014 * h + s * 0.021 * h
            self.put(im.prism([(ex - 0.014 * h, cz + 0.000 * h + s * face * 0.002 * h), (ex, cz + 0.006 * h), (ex + 0.014 * h, cz), (ex, cz - 0.005 * h)], y - 0.105 * h, y - 0.075 * h), "void")
        self.put(im.prism([(cx + face * 0.014 * h - 0.004 * h, cz + 0.050 * h), (cx + face * 0.014 * h + 0.004 * h, cz + 0.050 * h), (cx + face * 0.014 * h, cz - 0.050 * h)], y - 0.106 * h, y - 0.080 * h), dark)

    def spire(self, x, z0, h, w, y, mats=("stone", "stoneD", "brass")):
        """Distant tower: stacked tapering tiers with slits, a crown ring and a needle."""
        z, ww = z0, w
        tiers = self.rng.randint(3, 5)
        for t in range(tiers):
            hh = h * 0.78 / tiers * self.rng.uniform(0.85, 1.15)
            nxt = ww * self.rng.uniform(0.70, 0.86)
            v = [(x - ww / 2, y - ww / 2, z), (x + ww / 2, y - ww / 2, z), (x + ww / 2, y + ww / 2, z), (x - ww / 2, y + ww / 2, z)]
            k = nxt * 1.08
            v2 = [(x - k / 2, y - k / 2, z + hh), (x + k / 2, y - k / 2, z + hh), (x + k / 2, y + k / 2, z + hh), (x - k / 2, y + k / 2, z + hh)]
            self.put(im.loft([v, v2]), mats[t % 2])
            self.put(im.box(x - k * 0.60, x + k * 0.60, y - k * 0.62, y + k * 0.6, z + hh - 0.02 * h, z + hh + 0.008 * h), mats[1])
            n = self.rng.randint(1, 3)
            for q in range(n):
                sx = x + (q - (n - 1) / 2) * ww * 0.24
                self.put(im.box(sx - ww * 0.035, sx + ww * 0.035, y - ww * 0.53, y - ww * 0.40, z + hh * 0.30, z + hh * 0.72), "void")
            for q in range(self.rng.randint(1, 3)):
                zz = z + hh * self.rng.uniform(0.1, 0.9)
                self.put(im.box(x - ww * 0.50, x + ww * 0.50, y - ww * 0.52, y, zz, zz + 0.006 * h), mats[1])
            z += hh
            ww = nxt
        self.put(im.cylinder((x, y, z), (x, y, z + h * 0.24), ww * 0.10, ww * 0.02, 8), mats[1])
        self.ring(x, z + h * 0.10, ww * 0.42, ww * 0.55, y - 0.05, y + 0.05, mats[2])

    def dead_sun(self, cx, cz, R, y=0.0, wound=-0.75):
        """The machine that used to be the sun. Ringed panels, some gone, light still leaking out."""
        r = self.rng
        self.disc(cx, cz, R * 0.97, y + 0.55, y + 0.60, "glow", 96)
        cuts = [0.085, 0.17, 0.27, 0.33, 0.45, 0.56, 0.61, 0.74, 0.86, 0.90, 1.0]
        for i, (a, b) in enumerate(zip(cuts, cuts[1:])):
            r0, r1 = a * R + 0.02, b * R - 0.02
            thin = (b - a) < 0.07
            n = max(5, int((a + b) * 0.5 * (13 if thin else 8.5))) * (2 if thin else 1)
            ph = r.uniform(0, 1)
            k = 0
            while k < n:
                span = 1 if thin else r.choice((1, 1, 2, 2, 3))
                a0 = ph + 2 * math.pi * k / n
                a1 = ph + 2 * math.pi * min(k + span, n) / n
                k += span
                mid = (a0 + a1) / 2
                d = abs((mid - wound + math.pi) % (2 * math.pi) - math.pi)
                gone = 0.05 + 0.80 * max(0, 1 - d / (0.34 + 0.40 * b)) * (0.35 + b)
                if r.random() < gone:
                    continue
                g = 0.022 / max(r0, 0.3) * 0.8
                yy = y + r.uniform(-0.14, 0.14)
                mat = "sunA" if r.random() < 0.6 else "sunB"
                self.put(im.annulus(cx, cz, r0, r1, yy, yy + 0.3, a0 + g, a1 - g), mat)
                w = r1 - r0
                if not thin and r.random() < 0.75:
                    g2 = min(0.10 / r0, (a1 - a0) * 0.18)
                    self.put(im.annulus(cx, cz, r0 + w * 0.18, r1 - w * 0.18, yy - 0.05, yy + 0.1, a0 + g2, a1 - g2), "sunB" if mat == "sunA" else "sunA")
                    style = r.random()
                    if style < 0.45:
                        for q in range(r.randint(3, 8)):
                            t = a0 + g2 + (a1 - a0 - 2 * g2) * (q + 1) / 9
                            self.put(im.annulus(cx, cz, r0 + w * 0.28, r1 - w * 0.28, yy - 0.08, yy, t, t + 0.018 / max(r0, 1) * 2), "sunB")
                    elif style < 0.75:
                        rr = w * 0.20
                        px, pz = cx + (r0 + r1) / 2 * math.cos(mid), cz + (r0 + r1) / 2 * math.sin(mid)
                        self.ring(px, pz, rr * 0.6, rr, yy - 0.09, yy, "sunB")
                        self.disc(px, pz, rr * 0.35, yy - 0.10, yy, "sunA", 14)
        # rim teeth
        for k in range(60):
            a = 2 * math.pi * k / 60
            d = abs((a - wound + math.pi) % (2 * math.pi) - math.pi)
            if d < 0.42 or r.random() < 0.06:
                continue
            self.put(im.annulus(cx, cz, R * 1.0, R * (1.045 if k % 5 else 1.085), y - 0.05, y + 0.3, a - 0.030, a + 0.030, 3), "sunB")
        # what broke off is still drifting
        for k in range(26):
            a = wound + r.gauss(0, 0.30)
            dd = R * r.uniform(1.02, 1.62)
            s = R * r.uniform(0.012, 0.055) * (1.7 - dd / R * 0.6)
            n = r.randint(4, 6)
            t0 = r.uniform(0, 6)
            pts = [(cx + dd * math.cos(a) + s * r.uniform(0.7, 1.35) * math.cos(t0 + 2 * math.pi * q / n),
                    cz + dd * math.sin(a) + s * r.uniform(0.7, 1.35) * math.sin(t0 + 2 * math.pi * q / n)) for q in range(n)]
            self.put(im.prism(pts, y - 0.1, y + 0.2), "sunB" if r.random() < 0.5 else "sunA")

    # ------------------------------------------------------------ plants
    def sunflower(self, x, y, z, h, lean=0.3, s=1.0, mat="plant", head="petal"):
        """Dead sunflower: bent neck, heavy head hanging."""
        pts = []
        for k in range(15):
            t = k / 14
            bend = max(0, t - 0.72) / 0.28
            pts.append((x + lean * h * t ** 2 + math.copysign(0.16 * s, lean) * bend ** 1.5, y, z + h * (t - 0.14 * bend ** 2)))
        self.put(im.sweep(pts, [0.034 * s * (1 - 0.45 * k / 14) for k in range(15)], 8), mat)
        tip = Vector(pts[-1])
        d = math.copysign(1, lean)
        c = tip + Vector((0.06 * s * d, -0.02, -0.07 * s))
        M = Matrix.Translation(c) @ Matrix.Rotation(d * 0.55, 4, "Y") @ Matrix.Rotation(-0.42, 4, "X") @ Matrix.Rotation(d * 0.45, 4, "Z")
        for layer, (n, L0, wd, off) in enumerate(((11, 0.33, 0.24, 0.2), (11, 0.27, 0.22, 0.48))):
            petals = []
            for k in range(n):
                a = 2 * math.pi * (k + off) / n
                L = L0 * s * self.rng.uniform(0.72, 1.12)
                r0 = 0.105 * s
                petals += [(r0 * math.cos(a - wd), r0 * math.sin(a - wd)), (L * 0.70 * math.cos(a - wd * 0.62), L * 0.70 * math.sin(a - wd * 0.62)),
                           (L * math.cos(a + 0.05), L * math.sin(a + 0.05)), (L * 0.70 * math.cos(a + wd * 0.62), L * 0.70 * math.sin(a + wd * 0.62)),
                           (r0 * math.cos(a + wd), r0 * math.sin(a + wd))]
            self.put(im.prism(petals, -0.010 - 0.03 * layer, 0.010 - 0.03 * layer), head, M)
        self.put(im.ellipsoid((0, -0.045, 0), (0.135 * s, 0.05 * s, 0.135 * s), 22, 12), "seed" if head == "petal" else mat, M)
        for k in range(self.rng.randint(1, 3)):
            i = self.rng.randint(4, 9)
            p = pts[i]
            sd = self.rng.choice((-1, 1))
            L = self.rng.uniform(0.20, 0.34) * s
            leaf = [(p[0], p[2]), (p[0] + sd * L * 0.45, p[2] + L * 0.20), (p[0] + sd * L, p[2] - L * 0.42), (p[0] + sd * L * 0.40, p[2] - L * 0.10)]
            self.put(im.prism(leaf, y - 0.01, y + 0.01), mat)

    def tuft(self, x, y, z, s=1.0, mat="plant", n=7):
        for k in range(n):
            a = self.rng.uniform(-0.75, 0.75)
            h = s * self.rng.uniform(0.22, 0.55) * (1 - 0.35 * abs(a))
            b = x + self.j(0.16) * s
            tip = (b + math.sin(a) * h * 1.15, z + h)
            m = (b + math.sin(a) * h * 0.35, z + h * 0.55)
            w = 0.026 * s
            yy = y + self.j(0.05)
            self.put(im.prism([(b - w, z), (b + w, z), (m[0] + w * 0.8, m[1]), tip, (m[0] - w * 0.8, m[1])], yy - 0.006, yy + 0.006), mat)

    def rubble(self, x, y, z, s=1.0, n=5, mat="stoneD"):
        for k in range(n):
            r = s * self.rng.uniform(0.07, 0.22)
            m = self.rng.randint(5, 7)
            px = x + self.j(0.6) * s
            pts = []
            for q in range(m):
                t = 2 * math.pi * q / m
                rr = r * self.rng.uniform(0.75, 1.15)
                pts.append((px + rr * math.cos(t), max(z, z + r * 0.6 + rr * math.sin(t))))
            self.put(im.prism(pts, y - r + self.j(0.2), y + r), mat)
