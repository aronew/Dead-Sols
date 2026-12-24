#!/usr/bin/env python3
"""body.py: how somebody walks, and the pieces of a body that all of them share.

All sizes here in shares of the PERSON's height (not of the file's: an umbrella stands higher). They walk to the right.
ph: 0 to 1, one full cycle = two steps. 0: the near foot sets down in front. The far leg is half a cycle later."""
import math
import numpy as np
from scipy.interpolate import CubicSpline, PchipInterpolator
from lib import *

def wave(ph, mean, amp, late=0.0, times=1):
    """A swing once (times=1: with the near leg) or twice (2: with every step) a cycle; at its most at ph = late."""
    return mean + amp * math.cos(2 * math.pi * times * (ph - late))

class Walk:
    """Feet that stand still on the ground while the body passes over them."""
    PITCH = [(0, 15), (.045, 6), (.09, 0), (.30, 0), (.40, -4), (.50, -15), (.57, -33), (.62, -47), (.69, -52), (.77, -34), (.85, -7), (.93, 13), (1, 15)]
    def __init__(s, step=.35, thigh=.246, shin=.246, hip=.5305, bob=.0075, heel=-.045, ball=.070, toe=.112, up=.047, sway=.022, high=0.0, spread=0.0):
        s.step, s.thigh, s.shin, s.hip, s.bob, s.heel, s.ball, s.toe, s.up, s.sway = step, thigh, shin, hip, bob, heel, ball, toe, up, sway
        s.pitch_ = PchipInterpolator(*np.array(s.PITCH, float).T); s.x0 = .5 * step + spread; e = 1e-4; s.off = .62
        a0, a1 = s._down(s.off), s._down(0); v0 = (s._down(s.off) - s._down(s.off - e)) / e; v1 = (s._down(e) - s._down(0)) / e
        x = lambda f: a0[0] + (a1[0] - a0[0]) * f
        s.sx = CubicSpline([s.off, .72, .80, .88, .95, 1], [a0[0], x(.235), x(.53), x(.82), x(.985), a1[0]], bc_type=((1, max(v0[0], .2)), (1, v1[0])))
        s.sz = PchipInterpolator([s.off, .68, .76, .85, .93, 1], [a0[1], a0[1] + .020 + high, .098 + high, .064 + high / 2, .063, a1[1]])
    def _down(s, ph):
        """The ankle while this foot stands: the ground takes it back evenly; it rolls over the heel, then over the ball."""
        x = s.x0 - 2 * s.step * ph; p = float(s.pitch_(ph)); c = s.heel if p > 0 else s.ball
        return V(x + c, 0) + rot([-c, s.up], p)
    def foot(s, ph):
        """-> ankle, pitch of the foot, bend of its toes (degrees)"""
        ph %= 1; p = float(s.pitch_(ph))
        a = s._down(ph) if ph <= s.off else V(float(s.sx(ph)), float(s.sz(ph)))
        b = -min(p, 0) * float(np.interp(ph, [0, .3, .60, .74, 1], [0, 1, 1, 0, 0]))
        if ph > s.off:                                                                                  # a swinging toe stays over the ground
            low = min(rot([x, -.047], p)[1] for x in (s.heel, s.ball)); low = min(low, (rot(rot([s.toe, -.047], b, (s.ball, -.035)), p))[1]); a[1] += max(0.0, .004 - (a[1] + low))
        return a, p, b
    def height(s, ph): return s.hip - s.bob * math.cos(4 * math.pi * (ph - .045))
    def leg(s, ph, near=True):
        """-> hip, knee, ankle, pitch, toes"""
        q = ph if near else ph + .5; a, p, b = s.foot(q); h = V(s.sway * math.cos(2 * math.pi * q), s.height(ph)); d = a - h; L = min(np.hypot(*d), (s.thigh + s.shin) * .9992)
        t = math.acos(np.clip((s.thigh ** 2 + L * L - s.shin ** 2) / (2 * s.thigh * L), -1, 1)); w = math.atan2(d[1], d[0]) + t
        return h, h + s.thigh * V(math.cos(w), math.sin(w)), a, p, b

class Stand:
    """Somebody who stands: the same questions as Walk, always the same answer. near, far: where the two ankles are."""
    def __init__(s, near=.030, far=-.040, hip=.5365, thigh=.246, shin=.246, up=.047): s.n, s.f, s.hip, s.thigh, s.shin, s.up, s.step, s.sway = near, far, hip, thigh, shin, up, 0, 0
    def height(s, ph): return s.hip
    def leg(s, ph, near=True):
        a = V(s.n if near else s.f, s.up); h = V(.35 * a[0], s.hip); d = a - h; L = min(np.hypot(*d), (s.thigh + s.shin) * .9995); t = math.acos(np.clip((s.thigh ** 2 + L * L - s.shin ** 2) / (2 * s.thigh * L), -1, 1)); w = math.atan2(d[1], d[0]) + t
        return h, h + s.thigh * V(math.cos(w), math.sin(w)), a, 0.0, 0.0

def trouser(h, k, a, r=(.062, .056, .045, .041, .038), low=-.014, bend=.05):
    """A trouser leg from the hip to just over the shoe, cut straight at its foot."""
    d = (a - k) / np.hypot(*(a - k)); e = a - d * low; line = bent([h, k, e], bend); s = np.hypot(*(k - h)) / (np.hypot(*(k - h)) + np.hypot(*(e - k)))
    return tube(line, [(0, r[0]), (s * .55, r[1]), (s, r[2]), (s + (1 - s) * .45, r[3]), (1, r[4])], ends=(True, False))

SHOE = [(-.047, -.047, "c"), (-.049, -.030), (-.044, -.004), (-.034, .024, "c"), (.026, .026, "c"), (.036, .004), (.070, -.016), (.103, -.024), (.117, -.036), (.112, -.047, "c"), (.030, -.047, "c"), (.016, -.0405, "c"), (-.016, -.0405, "c"), (-.018, -.047, "c")]
BOOT = [(-.034, -.047, "c"), (-.038, -.026), (-.034, .000), (-.027, .026, "c"), (.022, .026, "c"), (.029, .003), (.054, -.015), (.086, -.028), (.100, -.039), (.094, -.047, "c"), (.034, -.047, "c"), (.004, -.033, "c"), (-.013, -.030, "c"), (-.018, -.047, "c")]

def shoe(a, p, b, pts=SHOE, k=1.0, ball=.070):
    """The shoe at ankle a, tipped by p; its toes bend by b round the ball."""
    q = []
    for u in pts:
        x, z = u[0] * k, u[1] * k; w = np.clip((x - (ball - .03) * k) / (.05 * k), 0, 1); w = w * w * (3 - 2 * w); x, z = rot([x, z], b * w, (ball * k, (-.047 + .012) * k)); q.append((*(V(*a) + rot([x, z], p)), *u[2:]))
    return shape(q)

def arm(s, up, low, lu=.165, lf=.150):
    """Shoulder s, angles from hanging straight down (forward is positive) of the upper arm and of the forearm -> elbow, wrist"""
    e = V(*s) + lu * V(math.sin(math.radians(up)), -math.cos(math.radians(up))); return e, e + lf * V(math.sin(math.radians(low)), -math.cos(math.radians(low)))

def sleeve(s, e, w, r=(.050, .046, .041, .038, .036), bend=.045, ends=(True, False)):
    L = np.hypot(*(e - V(*s))) / (np.hypot(*(e - V(*s))) + np.hypot(*(w - e)))
    return tube(bent([s, e, w], bend), [(0, r[0]), (L * .55, r[1]), (L, r[2]), (L + (1 - L) * .55, r[3]), (1, r[4])], ends=ends)

def place(pts, k, at, deg=0.0, about=(0, 0)):
    """Points of a piece (own units) -> onto the body: made k times as large, turned round `about`, set down at `at`."""
    out = []
    for u in pts:
        x, z = rot(V(u[0], u[1]) - V(*about), deg) * k + V(*at); r = list(u[2:]); out.append((x, z, *[v if v in ("c", None) else v + deg for v in r]))
    return out

def film(files_or_poses, stride, out, col=HARBOUR, on="#4a86ad", high=300, cycles=1.5, tall=1.0):
    """The flip-book as it goes over the ground: every pose set down where the figure has got to. A standing foot must stay on its spot."""
    P = files_or_poses; n = len(P); N = int(n * cycles); d = stride / n * high; w = round(d * N + 1.0 * high); img = page(w, round(high * 1.15), on); g = round(high * 1.08); img[g:g + 2] = rgb("#1d3347")
    for i in range(N): paint(img, rings(P[i % n]), {k: [c[0], .22] for k, c in col.items()}, .45 * high + d * i, g, high)
    write(out, img)
