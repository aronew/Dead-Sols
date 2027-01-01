"""Synthesises every sound in the game. No samples, no licences to track.

  python3 tools/make_sounds.py            all sounds, the rain and the music bed
  python3 tools/make_sounds.py hit1 warn  just these
"""
import os
import sys

import numpy as np
import soundfile as sf
from scipy.signal import butter, fftconvolve, lfilter, sosfilt

SR = 44100
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../game/sound")
rng = np.random.default_rng(7)
T = lambda d: np.arange(int(d * SR)) / SR


def noise(d):
    return rng.standard_normal(int(d * SR))


def band(x, lo, hi, order=2):
    return sosfilt(butter(order, [lo, hi], "band", fs=SR, output="sos"), x)


def low(x, f, order=2):
    return sosfilt(butter(order, f, "low", fs=SR, output="sos"), x)


def high(x, f, order=2):
    return sosfilt(butter(order, f, "high", fs=SR, output="sos"), x)


def env(n, a, d, p=1.0):
    t = np.arange(n) / SR
    return np.minimum(t / max(a, 1e-5), 1) * np.exp(-np.maximum(t - a, 0) / d) ** p


def sweep(d, f0, f1, curve=1.0):
    t = T(d)
    f = f0 + (f1 - f0) * (t / d) ** curve
    return np.sin(2 * np.pi * np.cumsum(f) / SR)


def moving_band(x, f0, f1, q=2.2, curve=1.0):
    """Noise through a sliding resonant band: the sound of something cutting the air."""
    n, hop = len(x), 256
    out, zi = np.zeros(n), np.zeros(2)
    for i in range(0, n, hop):
        f = f0 + (f1 - f0) * (i / n) ** curve
        w = 2 * np.pi * min(f, SR * 0.45) / SR
        al = np.sin(w) / (2 * q)
        b, a = np.array([al, 0, -al]) / (1 + al), np.array([1, -2 * np.cos(w) / (1 + al), (1 - al) / (1 + al)])
        out[i:i + hop], zi = lfilter(b, a, x[i:i + hop], zi=zi)
    return out


def bell(d, f, parts, decay):
    t = T(d)
    return sum(a * np.sin(2 * np.pi * f * r * t + p) * np.exp(-t / (decay * k)) for r, a, k, p in parts)


STEEL = [(1, 1, 1, 0), (2.76, .7, .6, 1), (5.40, .5, .4, 2), (8.93, .35, .25, .5), (13.3, .2, .15, 1.2)]
CHIME = [(1, 1, 1, 0), (2.0, .35, .7, .4), (3.01, .28, .5, 1), (4.2, .18, .35, 2), (6.8, .1, .2, 1)]


def room(x, d=0.9, mix=0.16, tone=3800):
    ir = low(noise(d) * np.exp(-T(d) / (d * 0.26)), tone)
    ir /= np.sqrt(np.sum(ir ** 2))
    wet = fftconvolve(x, ir)
    y = np.zeros(len(wet))
    y[:len(x)] = x
    return y + wet * mix


def pad(*xs):
    n = max(len(x) for x in xs)
    return sum(np.pad(x, (0, n - len(x))) for x in xs)


def at(x, t):
    return np.concatenate([np.zeros(int(t * SR)), x])


def tock(d, f, decay):
    """A piece of hard dry wood that is struck: a few overtones that do not fit together, and all of them gone at once."""
    t = T(d)
    return sum(v * np.sin(2 * np.pi * f * k * t + p) * np.exp(-t / (decay * q)) for k, v, q, p in ((1, 1, 1, 0), (2.57, .55, .6, 1), (4.21, .34, .42, 2), (6.3, .2, .3, .5))) * np.minimum(t / 0.0004, 1)


def swing(d, f0, f1, ring, body):
    x = moving_band(noise(d), f0, f1, 1.6, 0.6)
    n = len(x)
    e = np.sin(np.pi * np.minimum(np.arange(n) / n, 1) ** 0.55) ** 2
    s = bell(d, ring, STEEL, 0.07) * 0.05 * env(n, 0.02, 0.10)
    return x * e * 1.5 + s + low(noise(d), 260) * e * body


def hit(weight, crack, tone):
    d = 0.32
    thud = sweep(d, 170 * tone, 46, 0.35) * env(int(d * SR), 0.001, 0.055 * weight)
    c = band(noise(0.06), 900, 6500) * env(int(0.06 * SR), 0.0005, 0.010)
    flesh = band(noise(0.12), 240, 1500) * env(int(0.12 * SR), 0.001, 0.026 * weight)
    edge = bell(0.25, 1320 * tone, STEEL, 0.05) * 0.10
    return pad(thud * 1.15, c * crack, flesh * 0.9, edge)


def patter(n, a, b, loud=0.3):
    """Drops that fall one after another, thinning out: from a to b seconds."""
    out = []
    for _ in range(n):
        t = a + (b - a) * rng.random() ** 1.7
        d = 0.018 + 0.02 * rng.random()
        f = rng.uniform(420, 1500)
        x = band(noise(d), 700, 5200) * env(int(d * SR), 0.0006, 0.004) + sweep(d, f, f * 1.7) * env(int(d * SR), 0.002, 0.007) * 0.6
        out.append(at(x * loud * rng.uniform(0.25, 1.0), t))
    return pad(*out)


def squelch(d, deep, wet):
    """Something soft and wet that is torn: noise through a resonance that gulps up and down."""
    n = int(d * SR)
    t = T(d)
    gulp = 1 + 0.55 * np.sin(2 * np.pi * (19 * t + 14 * t * t)) * np.exp(-t / (d * 0.6))
    body = moving_band(noise(d), 260 * deep, 900 * deep, 3.2, 0.5) * gulp
    return body * env(n, 0.004, d * 0.24) * 2.2 + band(noise(d), 1300, 5200) * env(n, 0.001, d * 0.09) * wet


def loop(x, fade=0.12):
    """The ends meet: the last part is blended into the first, so it can go on for as long as it has to."""
    n = int(fade * SR)
    u = np.linspace(0, 1, n)
    y = x[:-n].copy()
    y[:n] = x[:n] * np.sqrt(u) + x[-n:] * np.sqrt(1 - u)
    return y


def glass(d):
    """Something small and exact that looks closely: two glass tones a fifth apart, each against its own echo, with a tick in it. Whole waves only, so
    that it has no seam."""
    t = T(d)
    k = lambda f: round(f * d) / d
    x = sum(a * np.sin(2 * np.pi * k(f) * t + p) for f, a, p in ((330, 1.0, 0), (333, .7, 1), (495, .55, 2), (499, .4, .4), (990, .28, 1), (1650, .16, 2), (2640, .08, 0)))
    x *= 0.72 + 0.28 * np.sin(2 * np.pi * k(27) * t) ** 3
    return x + np.sin(2 * np.pi * k(110) * t) * 0.5


def scrape(d, grit=1.0):
    """A heavy edge dragged over concrete: it catches and lets go, never evenly."""
    n = int(d * SR)
    catch = low(np.abs(noise(d)), 38) ** 1.6
    catch /= catch.max()
    x = band(noise(d), 1100, 6400) * (0.35 + catch) * grit + low(noise(d), 240) * (0.5 + catch) * 0.9
    ring = sum(a * np.sin(2 * np.pi * f * T(d) + p) for f, a, p in ((742, .5, 0), (1531, .4, 1), (2467, .3, 2), (3903, .2, 3)))
    return x + ring * catch * 0.16


def engine(d, rate, pipe, loose=0.1, rasp=1.0):
    """A small two-stroke: one bang a turn into a short pipe. rate: turns a second, or two of them if it runs up from one to the other;
    pipe: what the pipe rings at; loose: how unevenly it runs."""
    x, t, a, b = np.zeros(int(d * SR) + SR // 10), 0.0, *(rate if isinstance(rate, tuple) else (rate, rate))
    tt = T(0.045)
    while t < d:
        now = a + (b - a) * (t / d) ** 1.4
        bang = np.sin(2 * np.pi * pipe * tt) * np.exp(-tt / 0.009) + 0.55 * np.sin(2 * np.pi * pipe * 2.31 * tt + 0.6) * np.exp(-tt / 0.005)
        bang += low(noise(0.045), 1700) * env(len(tt), 0.0006, 0.004) * 1.5 * rasp
        i = int(t * SR)
        x[i:i + len(bang)] += bang * (1 + loose * rng.standard_normal())
        t += (1 + loose * 0.12 * rng.standard_normal()) / now
    return x[:int(d * SR)]


def chain(d, rate, bite=0.0):
    """The chain that runs round the bar: a hiss with a tooth in it `rate` times a second. bite: how much it has to work."""
    t = T(d)
    teeth = 0.55 + 0.45 * np.sin(2 * np.pi * rate * t) ** 3
    x = band(noise(d), 2300, 7600) * teeth * 0.42 + bell(d, 2 * rate, [(1, 1, 99, 0), (2.02, .5, 99, 1), (5.1, .3, 99, 2)], 99) * 0.05
    if bite:
        catch = low(np.abs(noise(d)), 26) ** 1.3
        x += band(noise(d), 380, 3300) * (0.35 + 0.9 * catch / catch.max()) * teeth * 1.5 * bite + low(noise(d), 200) * (0.4 + catch / catch.max()) * bite
    return x


LOOPS = ["rumble", "drag", "ratchet", "motor", "motor_rev", "motor_cut", "charge", "gaze", "rings", "racing", "choir", "rasp", "gouge", "slide_wet", "slide_dry"]                                       # these are cut to loop: no fade at their end

WOOD = [(1, 1, 1, 0), (1.62, .7, .7, 1), (2.41, .5, .45, 2), (3.88, .35, .3, .5), (5.6, .2, .2, 1)]


def woodrub(d, strokes, weight, tone):
    """A claw drawn over dry wood again and again: it does not glide, it catches and lets go, a few dozen times a stroke."""
    t = T(d)
    u = (t * strokes / d) % 1.0
    draw = np.sin(np.pi * np.clip(u / 0.78, 0, 1)) ** 0.7
    rate = np.interp(u, [0, 0.4, 0.78, 1], [34, 78, 46, 34])
    ph = np.cumsum(rate) / SR
    teeth = np.exp(-((ph % 1.0) * 5.5)) * (0.65 + 0.35 * np.sin(np.floor(ph) * 12.9898))
    x = band(noise(d), tone * 0.45, tone * 2.6) * 1.1 + band(noise(d), tone * 2.0, 7200) * 0.45 + band(noise(d), 210, 520) * 0.9
    return x * draw * (0.22 + teeth) * weight


def fibres(d, n):
    """Wood that tears: small dry snaps without any order."""
    return pad(np.zeros(int(d * SR)), *[at(band(noise(0.012), 1300, 7000) * env(int(.012 * SR), .0002, .002) * rng.uniform(0.3, 1.3), rng.uniform(0.0, d - 0.02)) for _ in range(n)])


def choir(d, notes=(220.0, 329.6, 440.0, 554.4)):
    """Voices that are none: every note three times, a hair apart, its overtones as strong as a mouth on "oo" lets them through. Whole waves only, so
    that it has no seam."""
    t = T(d)
    k = lambda f: round(f * d) / d
    mouth = lambda f: 1.0 * np.exp(-((f - 390) / 190) ** 2) + 0.42 * np.exp(-((f - 860) / 170) ** 2) + 0.10 * np.exp(-((f - 2500) / 420) ** 2) + 0.015
    x = np.zeros(len(t))
    for q, n in enumerate(notes):
        for v, off in enumerate((-0.0042, 0.0, 0.0051)):
            for h in range(1, 13):
                f = n * h * (1 + off)
                if f < 6000:
                    x += mouth(f) / h ** 0.35 * (0.8, 1.0, 0.6)[v] * (1.0, 0.85, 0.7, 0.36)[q] * np.sin(2 * np.pi * k(f) * t + 1.7 * h + q + 2.1 * v)
    return x * (0.90 + 0.10 * np.sin(2 * np.pi * k(2.5) * t))


def rings(d, turns):
    """Two big steel rings rolling over wet stone: a low roll, a seam in the rim that comes round `turns` times, and water in between."""
    t = T(d)
    seam = np.sin(2 * np.pi * np.round(turns * d) / d * t) ** 2
    x = low(noise(d), 230) * (0.7 + 0.8 * seam ** 6) * 2.4 + band(noise(d), 700, 4200) * (0.25 + 0.35 * seam ** 2) * 0.42
    return x + sum(a * np.sin(2 * np.pi * np.round(f * d) / d * t + p) for f, a, p in ((74, .30, 0), (147, .16, 1), (223, .07, 2)))


def gathering(d):
    """Everything is drawn in to one point: three voices a fifth apart that beat against each other, and air that is sucked past them."""
    t = T(d)
    n = lambda f, p=0.0: np.sin(2 * np.pi * np.round(f * d) / d * t + p)            # whole waves, so the loop has no seam
    x = n(110) * 0.75 + n(164.8, 1) * 0.50 + n(220, 2) * 0.42 + n(329.6) * 0.24 + n(332, 1) * 0.20 + n(659, 2) * 0.09
    x *= 0.74 + 0.26 * n(15)
    return x + band(noise(d), 420, 1500) * (0.10 + 0.20 * (0.5 + 0.5 * n(30)) ** 3) + low(noise(d), 170) * 0.55


def racing(d):
    """The same rings turning on the spot, faster than the floor lets them: a thin whine with a beat in it, and grit thrown off."""
    t = T(d)
    n = lambda f, p=0.0: np.sin(2 * np.pi * np.round(f * d) / d * t + p)            # whole waves, so the loop has no seam
    beat = 0.72 + 0.28 * n(23)
    x = (n(330) * 0.5 + n(495, 1) * 0.36 + n(662, 2) * 0.24 + n(990) * 0.15 + n(1324, 1) * 0.08) * beat
    return x + band(noise(d), 1800, 7000) * (0.10 + 0.16 * (0.5 + 0.5 * n(46)) ** 3) + low(noise(d), 180) * 0.7


def on_her_knees(d, wet):
    """What a knee slide sounds like for as long as it lasts. Wet: a broad hiss, the water that is pushed aside, and drops that fall back into it.
    Dry: cloth and leather over stone, darker, with a grain in it that comes from the joints between the slabs."""
    t = T(d)
    n = lambda f, p=0.0: np.sin(2 * np.pi * np.round(f * d) / d * t + p)            # whole waves, so the loop has no seam
    if wet:
        swell = 0.80 + 0.13 * n(7.1) + 0.07 * n(11.3, 1)
        x = band(noise(d), 1500, 7600) * 0.50 * swell + band(noise(d), 480, 1500) * 0.42 * (0.85 + 0.15 * n(17, 2)) + low(noise(d), 260) * 0.55
        for k in range(int(d * 34)):
            f, at_, long = rng.uniform(900, 2600), rng.uniform(0, d - 0.06), rng.uniform(0.012, 0.030)
            i, drop = int(at_ * SR), sweep(0.05, f, f * 1.5) * env(int(.05 * SR), .002, long * 0.5) * rng.uniform(0.05, 0.20)
            x[i:i + len(drop)] += drop
        return x
    grain = 0.62 + 0.38 * np.abs(n(19)) ** 3
    x = band(noise(d), 260, 1300) * 0.95 * grain + band(noise(d), 1500, 4600) * 0.26 * (0.7 + 0.3 * n(38, 1)) + low(noise(d), 190) * 0.95
    return x + band(noise(d), 2600, 3400) * 0.07 * (0.5 + 0.5 * n(9)) ** 2


def hum(d):
    """Current in a coil: a deep tone, a whine far above it, and the two beating against each other."""
    t = T(d)
    n = lambda f: np.sin(2 * np.pi * np.round(f * d) / d * t)                       # whole waves, so the loop has no seam
    x = n(98) * 0.9 + n(196.5) * 0.55 + n(294) * 0.22 + n(588) * 0.10
    x *= 1.0 + 0.22 * n(12)
    x += (n(1470) + 0.8 * n(1482)) * 0.075 * (1.0 + 0.6 * n(24)) + (n(2940) + n(2952)) * 0.020
    return x + band(noise(d), 1500, 5200) * 0.035 * (1.0 + 0.8 * n(49))


def creak(d, slow, fast, tone, wet=0.4):
    """A strap or a board under load: it sticks and lets go, a few dozen times a second, faster the harder it is pulled."""
    ph = np.cumsum(slow + (fast - slow) * (T(d) / d) ** 1.4 * (1 + 0.16 * np.sin(2 * np.pi * 7.3 * T(d)))) / SR
    teeth = np.exp(-(ph % 1.0) * 5.0) * (0.6 + 0.4 * np.sin(np.floor(ph) * 7.13))
    body = sum(a * np.sin(2 * np.pi * tone * r * T(d) * (1 + 0.10 * T(d) / d)) for r, a in ((1, 1.0), (2.31, .55), (3.87, .30), (6.2, .16)))
    return teeth * (body * 0.8 + band(noise(d), tone * 1.5, tone * 9) * wet)


def knock(f, hard=1.0):
    """One wet board that hits its beam."""
    return pad(bell(0.16, f, [(1, 1, 1, 0), (1.62, .7, .7, 1), (2.41, .5, .45, 2), (3.88, .35, .3, .5)], 0.024) * hard, band(noise(0.03), 700, 5200) * env(int(.03 * SR), .0003, .005) * 0.8 * hard, low(noise(0.07), 420) * env(int(.07 * SR), .0006, .015) * 1.5 * hard)


def pouring(d, n, lo=1100, hi=7200):
    """Water that falls on boards out of something large: a rush, and single gulps in it."""
    rush = band(noise(d), lo, hi) * (0.75 + 0.25 * low(np.abs(noise(d)), 14) * 3)
    gulps = [at(sweep(0.05, f, f * 1.9) * env(int(.05 * SR), .003, .012) * rng.uniform(0.2, 0.6), rng.uniform(0.0, d * 0.85)) for f in rng.uniform(300, 1100, n)]
    return pad(rush * 0.55, *gulps)[:int(d * SR)]
CANE = [(1, 1, 1, 0), (2.83, .62, .62, 1.1), (4.61, .36, .40, 2.3), (7.2, .20, .25, .4)]


def cane(d, slow, fast, tone, wear=0.35):
    """A hollow bamboo pole that is bent: its fibres stick and let go one after the other, and every one of them rings in the tube."""
    n = int(d * SR)
    t, x = 0.0, np.zeros(n + SR // 4)
    k = 0
    while t < d - 0.01:
        f = tone * (1 + 0.16 * t / d) * rng.uniform(0.97, 1.03)
        y = bell(0.085, f, CANE, 0.016) * (0.55 + 0.45 * np.sin(k * 7.13)) + band(noise(0.085), f * 2.2, f * 14) * env(int(.085 * SR), .0002, .0016) * wear * 2.2
        i = int(t * SR)
        x[i:i + len(y)] += y * rng.uniform(0.6, 1.1)
        t += 1.0 / (slow + (fast - slow) * (t / d) ** 1.3) * rng.uniform(0.72, 1.3)
        k += 1
    return x[:n]


def tok(f, hard=1.0):
    """The pole meets something: a dry hollow knock."""
    return pad(bell(0.20, f, CANE, 0.034) * hard, band(noise(0.02), 1100, 7000) * env(int(.02 * SR), .0002, .003) * 1.1 * hard)


def palm(d, f0, f1, grain):
    """A dry palm that runs along it: the nodes of the cane go by under the skin."""
    n = int(d * SR)
    ph = np.cumsum(np.interp(np.arange(n) / n, [0, .35, 1], [grain * 0.6, grain, grain * 0.5])) / SR
    ribs = 0.45 + 0.75 * np.exp(-((ph % 1.0) * 4.0))
    return (moving_band(noise(d), f0, f1, 1.5, 0.8) * 1.3 + band(noise(d), 260, 900) * 0.45) * ribs * np.sin(np.pi * np.minimum(np.arange(n) / n, 1) ** 0.6) ** 0.8


SOUNDS = dict(
    # the market: gold that lands in her hand, a chest that bursts open, and what runs on rails
    coin=lambda: room(pad(bell(0.34, 2090, CHIME, 0.055) * 0.55, bell(0.30, 3130, CHIME, 0.040) * 0.40, band(noise(0.012), 2500, 8000) * env(int(.012 * SR), .0002, .002) * 0.6), 0.5, 0.12),
    chest=lambda: room(pad(low(noise(0.10), 420) * env(int(.10 * SR), .0005, .020) * 2.6, band(noise(0.06), 600, 4200) * env(int(.06 * SR), .0004, .010) * 1.6, bell(0.30, 520, STEEL, 0.040) * 0.5,
                           *[at(bell(0.8, f, CHIME, 0.16) * v, t) for f, v, t in ((1046, .34, .05), (1318, .30, .11), (1568, .28, .17), (2093, .30, .23))]), 1.0, 0.2),
    rumble=lambda: loop(pad(low(noise(1.6), 160) * 2.4, hum(1.6) * 0.18, *[at(low(noise(0.07), 420) * env(int(.07 * SR), .001, .014) * 2.2, t) for t in (0.10, 0.22, 0.90, 1.02)])),
    # the laser cannon: a lamp that comes on, the coil filling up, and the beam
    lamp=lambda: room(pad(band(noise(0.02), 1500, 6500) * env(int(.02 * SR), .0002, .003) * 0.8, bell(0.34, 1175, CHIME, 0.075) * 0.5, bell(0.2, 2350, CHIME, 0.03) * 0.2), 0.5, 0.12),
    charge=lambda: loop(hum(1.5)),
    laser=lambda: room(pad(high(noise(0.05), 1800) * env(int(.05 * SR), .0002, .006) * 1.6,
                           sweep(0.62, 2900, 150, 0.32) * (0.55 + 0.45 * np.sin(2 * np.pi * 118 * T(0.62))) * env(int(.62 * SR), .001, .17) * 0.95,
                           sweep(0.62, 1450, 96, 0.36) * env(int(.62 * SR), .001, .20) * 0.6,
                           sweep(0.55, 120, 30, 0.4) * env(int(.55 * SR), .001, .15) * 1.5,
                           moving_band(noise(0.70), 6200, 700, 1.8, 0.6) * env(int(.70 * SR), .002, .19) * 1.1), 1.2, 0.22),
    # the red SMG: one shot of many, the magazine out and in, and nothing left in it
    shot=lambda: room(np.tanh(pad(high(noise(0.03), 1400) * env(int(.03 * SR), .0002, .0050) * 1.7, band(noise(0.16), 280, 2400) * env(int(.16 * SR), .0004, .030) * 2.6,
                          sweep(0.16, 230, 58, 0.4) * env(int(.16 * SR), .0004, .042) * 1.9, at(pad(bell(0.06, 2300, STEEL, 0.010) * 0.30, band(noise(0.02), 1500, 6000) * env(int(.02 * SR), .0003, .004) * 0.7), 0.034)) * 1.25), 0.35, 0.16, 3200),
    mag_out=lambda: room(pad(bell(0.10, 1650, STEEL, 0.010) * 0.5, band(noise(0.02), 1200, 6000) * env(int(.02 * SR), .0003, .003), at(moving_band(noise(0.10), 1400, 3200, 2.0) * env(int(.10 * SR), .02, .03) * 1.0, 0.02)), 0.4, 0.10),
    mag_in=lambda: room(pad(moving_band(noise(0.07), 2800, 1100, 2.0) * env(int(.07 * SR), .02, .02) * 0.9, at(pad(low(noise(0.05), 700) * env(int(.05 * SR), .0004, .010) * 2.4, bell(0.14, 1180, STEEL, 0.016) * 0.55,
                            band(noise(0.025), 900, 5600) * env(int(.025 * SR), .0003, .004) * 1.2), 0.05), at(pad(bell(0.10, 2050, STEEL, 0.010) * 0.42, band(noise(0.02), 1800, 7000) * env(int(.02 * SR), .0003, .003) * 0.8), 0.19)), 0.4, 0.10),
    dry=lambda: room(pad(bell(0.08, 2400, STEEL, 0.008) * 0.5, band(noise(0.015), 1800, 7000) * env(int(.015 * SR), .0002, .002)), 0.3, 0.08),
    # the double-barrel: the blast, broken open, brass on the floor, and shut again
    boom=lambda: room(pad(high(noise(0.04), 900) * env(int(.04 * SR), .0002, .006) * 2.2, band(noise(0.42), 90, 2600) * env(int(.42 * SR), .0005, .070) * 2.6,
                          sweep(0.6, 168, 27, 0.36) * env(int(.6 * SR), .0006, .14) * 2.0, low(noise(0.6), 240) * env(int(.6 * SR), .001, .12) * 2.0), 1.5, 0.30, 2600),
    unlock=lambda: room(pad(bell(0.16, 820, STEEL, 0.020) * 0.6, band(noise(0.03), 700, 4800) * env(int(.03 * SR), .0003, .005) * 1.2,
                            at(pad(bell(0.2, 560, STEEL, 0.03) * 0.5, low(noise(0.05), 600) * env(int(.05 * SR), .0004, .010) * 1.8), 0.075)), 0.5, 0.12),
    brass=lambda: room(pad(*[at(bell(0.26, f, CHIME, 0.035) * v, t) for f, v, t in ((3350, .5, .0), (3720, .42, .06), (3290, .3, .13), (3800, .22, .19), (3400, .16, .25))]), 0.6, 0.16),
    shut=lambda: room(pad(low(noise(0.06), 620) * env(int(.06 * SR), .0004, .012) * 2.6, bell(0.24, 690, STEEL, 0.030) * 0.6, bell(0.18, 1490, STEEL, 0.018) * 0.35,
                          band(noise(0.03), 700, 5200) * env(int(.03 * SR), .0003, .005) * 1.4), 0.5, 0.13),
    # a teleporter: its two halves spring apart and let go of their air; they slam shut, and the current rises until she is gone
    port_open=lambda: room(pad(low(noise(0.07), 560) * env(int(.07 * SR), .0004, .013) * 2.6, bell(0.30, 430, STEEL, 0.040) * 0.5, band(noise(0.03), 900, 5200) * env(int(.03 * SR), .0003, .004) * 1.1,
                               at(moving_band(noise(0.42), 5200, 1500, 1.5, 0.6) * env(int(.42 * SR), .006, .10) * 1.1, 0.012), at(pad(bell(0.9, 587.3, CHIME, 0.22) * 0.20, bell(0.9, 880, CHIME, 0.18) * 0.16), 0.035),
                               at(pad(bell(0.16, 760, STEEL, 0.018) * 0.30, low(noise(0.05), 480) * env(int(.05 * SR), .0005, .010) * 1.1), 0.115)), 0.9, 0.18),
    port_shut=lambda: room(pad(low(noise(0.10), 420) * env(int(.10 * SR), .0004, .020) * 3.2, bell(0.5, 262, STEEL, 0.070) * 0.65, bell(0.3, 611, STEEL, 0.035) * 0.40, band(noise(0.04), 600, 4600) * env(int(.04 * SR), .0003, .006) * 1.4,
                               at(sweep(0.46, 110, 1480, 2.4) * (0.62 + 0.38 * np.sin(2 * np.pi * 47 * T(0.46))) * np.sin(np.pi * (T(0.46) / 0.46) ** 1.9) ** 1.3 * 0.62, 0.03),
                               at(moving_band(noise(0.46), 500, 7200, 2.2, 2.0) * np.sin(np.pi * (T(0.46) / 0.46) ** 2.1) ** 1.4 * 1.5, 0.03),
                               at(pad(bell(1.0, 1174.7, CHIME, 0.24) * 0.24, bell(1.0, 1760, CHIME, 0.20) * 0.16), 0.43)), 1.1, 0.22),
    # the motor sword: ticking over, running free, in something, and the pull that starts it
    motor=lambda: loop(pad(engine(1.7, 25, 142, 0.30, 0.8), band(noise(1.7), 700, 2600) * 0.05)),
    motor_rev=lambda: loop(pad(engine(1.5, 88, 205, 0.07, 0.8), chain(1.5, 176))),
    motor_cut=lambda: loop(pad(engine(1.5, 66, 168, 0.22, 1.2), chain(1.5, 132, 1.0))),
    motor_on=lambda: room(pad(moving_band(noise(0.20), 500, 2600, 2.4) * env(int(.20 * SR), .05, .07) * 1.3, *[at(bell(0.05, 1900 + 50 * k, STEEL, 0.006) * 0.35, 0.016 * k) for k in range(9)],
                              at(engine(0.62, (24, 96), 176, 0.12, 1.0) * np.linspace(0.6, 1.0, int(.62 * SR)) * np.minimum(np.linspace(9, 0, int(.62 * SR)), 1), 0.17)), 0.5, 0.10),
    # the Sparehand: five fingers springing open, one finger tip on the floor, and down on all its knuckles
    fan=lambda: room(pad(*[at(pad(bell(0.12, 1250 * 1.17 ** k, STEEL, 0.013) * 0.5, band(noise(0.02), 1400, 6500) * env(int(.02 * SR), .0003, .003) * 0.9) * (0.6 + 0.1 * k), 0.013 * k + 0.002 * (k % 2)) for k in range(5)],
                         moving_band(noise(0.13), 900, 4600, 2.0, 0.6) * env(int(.13 * SR), .02, .035) * 1.1, at(bell(0.45, 1870, CHIME, 0.07) * 0.22, 0.056)), 0.5, 0.12),
    finger=lambda: room(pad(bell(0.05, 910, STEEL, 0.006) * 0.35, band(noise(0.02), 700, 4200) * env(int(.02 * SR), .0004, .003), low(noise(0.03), 420) * env(int(.03 * SR), .0006, .006) * 1.3), 0.25, 0.06),
    knuckles=lambda: room(pad(*[at(pad(low(noise(0.09), 330) * env(int(.09 * SR), .0008, .020) * 2.6, bell(0.16, 420 + 95 * k, STEEL, 0.022) * 0.34, band(noise(0.03), 600, 4200) * env(int(.03 * SR), .0003, .005) * 0.9) * v, t)
                                for k, (t, v) in enumerate(((0.0, 1.0), (0.016, .7), (0.030, .75), (0.055, .4)))], sweep(0.14, 130, 48) * env(int(.14 * SR), .001, .035) * 1.0), 0.5, 0.12),
    # the Socket Thug: one notch of the elbow; the pressure that gathers behind it, a hiss that climbs and shuts off just before the blow;
    # and the piston let go: a crack of air, the arm running out to its end, and the iron stop
    notch=lambda: room(pad(low(noise(0.07), 520) * env(int(.07 * SR), .0004, .013) * 2.8, bell(0.22, 292, STEEL, 0.032) * 0.62, bell(0.10, 1240, STEEL, 0.011) * 0.42, band(noise(0.025), 800, 5200) * env(int(.025 * SR), .0003, .004) * 1.3,
                           at(pad(bell(0.08, 1720, STEEL, 0.009) * 0.34, band(noise(0.015), 1500, 6500) * env(int(.015 * SR), .0002, .0025) * 0.7), 0.030)), 0.5, 0.13),
    pressure=lambda: pad(moving_band(noise(0.44), 1500, 7600, 2.6, 1.4) * (T(0.44) / 0.44) ** 1.5 * np.minimum((0.44 - T(0.44)) / 0.012, 1) * 1.7,
                         sweep(0.44, 560, 1650, 1.7) * (T(0.44) / 0.44) ** 2.2 * np.minimum((0.44 - T(0.44)) / 0.012, 1) * (0.7 + 0.3 * np.sin(2 * np.pi * 34 * T(0.44))) * 0.20,
                         low(noise(0.44), 240) * (T(0.44) / 0.44) * np.minimum((0.44 - T(0.44)) / 0.012, 1) * 1.1),
    ram=lambda: room(np.tanh(pad(high(noise(0.05), 1300) * env(int(.05 * SR), .0002, .007) * 2.0, moving_band(noise(0.50), 5200, 480, 1.7, 0.45) * env(int(.50 * SR), .001, .11) * 2.1, sweep(0.55, 190, 30, 0.4) * env(int(.55 * SR), .0006, .14) * 2.1,
                                 band(noise(0.20), 130, 1500) * env(int(.20 * SR), .0006, .040) * 1.8,
                                 at(pad(bell(0.55, 236, STEEL, 0.085) * 0.75, bell(0.30, 655, STEEL, 0.040) * 0.40, low(noise(0.08), 420) * env(int(.08 * SR), .0004, .018) * 2.4), 0.085)) * 1.1), 1.0, 0.20, 3000),
    # the Glass Duelist: the blade before her face, drawn through the air with a ring in it; a steel note that climbs while she aims and stops dead before
    # the blow; the needle; the point in the stone, and the blade that swings to and fro over it; one tug; it comes free; glass; and a heel
    salute=lambda: room(pad(moving_band(noise(0.24), 1400, 6800, 2.6, 0.8) * env(int(.24 * SR), .05, .05) * 0.9, at(bell(0.9, 1568, CHIME, 0.20) * 0.26, 0.05), at(bell(0.7, 3136, STEEL, 0.10) * 0.10, 0.06),
                            at(moving_band(noise(0.18), 5200, 1100, 2.0, 0.7) * env(int(.18 * SR), .03, .04) * 0.8, 0.17)), 0.9, 0.24),
    taut=lambda: pad(*[sweep(0.64, 392 * f, 784 * f, 1.5) * (T(0.64) / 0.64) ** 1.3 * np.minimum((0.64 - T(0.64)) / 0.010, 1) * a * (1 + 0.18 * np.sin(2 * np.pi * (9 + 16 * T(0.64)) * T(0.64))) for f, a in ((1, .34), (1.503, .20), (2.76, .13), (5.4, .05))],
                     moving_band(noise(0.64), 2600, 8200, 5.0, 1.2) * (T(0.64) / 0.64) ** 2 * np.minimum((0.64 - T(0.64)) / 0.010, 1) * 0.7),
    needle=lambda: room(pad(high(noise(0.03), 2600) * env(int(.03 * SR), .0002, .0035) * 2.4, moving_band(noise(0.26), 7800, 1300, 3.0, 0.4) * env(int(.26 * SR), .0008, .055) * 2.0, sweep(0.20, 3400, 620, 0.3) * env(int(.20 * SR), .0004, .030) * 0.42,
                            low(noise(0.09), 340) * env(int(.09 * SR), .0008, .020) * 2.2, at(bell(0.4, 2637, STEEL, 0.050) * 0.24, 0.012)), 0.7, 0.18),
    stick=lambda: room(pad(low(noise(0.07), 620) * env(int(.07 * SR), .0003, .012) * 3.0, band(noise(0.03), 1200, 6800) * env(int(.03 * SR), .0002, .0035) * 1.7, bell(0.16, 1870, STEEL, 0.014) * 0.5,
                           at(sum(a * np.sin(2 * np.pi * f * T(0.85) + 0.9 * np.sin(2 * np.pi * 21 * T(0.85))) for f, a in ((318, .42), (871, .30), (1720, .14))) * (0.55 + 0.45 * np.cos(2 * np.pi * 21 * T(0.85))) * np.exp(-T(0.85) / 0.17) * np.minimum(T(0.85) / 0.003, 1) * 0.9, 0.010)), 0.6, 0.15),
    tug=lambda: room(pad(scrape(0.15, 0.7) * env(int(.15 * SR), .012, .035) * 0.9, at(bell(0.22, 1130, STEEL, 0.028) * 0.30, 0.03)), 0.3, 0.08),
    free=lambda: room(pad(scrape(0.08, 0.9) * env(int(.08 * SR), .002, .020) * 1.2, at(pad(sweep(0.5, 1250, 1720, 0.5) * np.exp(-T(0.5) / 0.09) * 0.26, bell(0.6, 2093, STEEL, 0.085) * 0.42, moving_band(noise(0.18), 2200, 7600, 2.4, 0.5) * env(int(.18 * SR), .004, .035) * 1.2), 0.028)), 0.7, 0.18),
    splinter=lambda: room(pad(high(noise(0.03), 3000) * env(int(.03 * SR), .0002, .004) * 1.4, *[at(bell(0.22, f, CHIME, 0.026) * v, t) for f, v, t in ((3520, .42, 0), (4310, .34, .011), (2960, .30, .024), (5270, .24, .043), (3890, .20, .069), (4700, .14, .104), (3310, .10, .150))]), 0.7, 0.20),
    heel=lambda: room(pad(bell(0.05, 1480, STEEL, 0.005) * 0.28, band(noise(0.018), 900, 4600) * env(int(.018 * SR), .0003, .0030) * 1.0, low(noise(0.03), 380) * env(int(.03 * SR), .0005, .006) * 0.8), 0.35, 0.10),
    # the whip sword: loose plates running out one after another, the point breaking the air, the plates falling shut, a hook that bites, the crank
    rattle=lambda: room(pad(*[at(pad(bell(0.10, 1500 + 210 * ((k * 5) % 7), STEEL, 0.010) * 0.42, band(noise(0.03), 1800, 7000) * env(int(.03 * SR), .0004, .004) * 0.8) * (0.95 - 0.045 * k), 0.017 * k + 0.004 * ((k * 3) % 4))
                              for k in range(13)], moving_band(noise(0.30), 900, 3400, 2.0) * env(int(.3 * SR), .03, .08) * 0.8), 0.5, 0.10),
    crack=lambda: room(pad(high(noise(0.05), 1500) * env(int(.05 * SR), .0002, .0035) * 2.6, band(noise(0.12), 500, 3200) * env(int(.12 * SR), .0004, .014) * 1.5,
                           sweep(0.10, 1900, 240, 0.4) * env(int(.10 * SR), .0002, .012) * 0.9, bell(0.4, 2480, STEEL, 0.035) * 0.22), 0.9, 0.24),
    clack=lambda: room(pad(*[at(pad(bell(0.14, 980 + 130 * k, STEEL, 0.016) * 0.42, band(noise(0.02), 1200, 6200) * env(int(.02 * SR), .0003, .003) * 0.9) * (0.45 + 0.09 * k), 0.007 * k) for k in range(6)],
                           at(bell(0.5, 1310, STEEL, 0.055) * 0.36, 0.045), at(low(noise(0.05), 500) * env(int(.05 * SR), .0005, .010) * 2.0, 0.044)), 0.5, 0.12),
    hook=lambda: room(pad(hit(1.2, 1.3, 1.1), bell(0.5, 1120, STEEL, 0.060) * 0.34, at(moving_band(noise(0.14), 3200, 800, 2.4) * env(int(.14 * SR), .002, .03) * 1.2, 0.01)), 0.6, 0.14),
    ratchet=lambda: loop(pad(*[at(pad(bell(0.06, 2050 + 60 * (k % 3), STEEL, 0.007) * 0.5, band(noise(0.016), 1500, 6500) * env(int(.016 * SR), .0003, .0025)) * (0.8 + 0.2 * ((k * 7) % 5) / 4), 0.031 * k) for k in range(26)],
                             band(noise(0.90), 300, 1300) * 0.10)),
    drag=lambda: loop(scrape(1.6)),
    gash=lambda: room(pad(moving_band(noise(0.16), 5200, 900, 2.0, 0.6) * env(int(.16 * SR), .001, .035) * 1.3, at(squelch(0.22, 1.2, 0.5), 0.012), patter(7, 0.07, 0.30, 0.16)), 0.4, 0.08),
    burst=lambda: room(pad(sweep(0.5, 128, 30, 0.4) * env(int(.5 * SR), .001, .12) * 1.5, band(noise(0.22), 140, 1900) * env(int(.22 * SR), .001, .045) * 1.2,
                           squelch(0.42, 0.85, 0.7), at(squelch(0.30, 1.35, 0.4) * 0.6, 0.07), patter(34, 0.12, 0.95, 0.30)), 0.7, 0.14),
    thud=lambda: room(pad(low(noise(0.14), 210) * env(int(.14 * SR), .001, .030) * 3.2, sweep(0.12, 120, 52) * env(int(.12 * SR), .001, .030) * 0.9,
                          squelch(0.12, 0.9, 0.25) * 0.5), 0.3, 0.07),
    clank=lambda: room(pad(bell(0.4, 318, STEEL, 0.075) * 0.7, bell(0.3, 547, STEEL, 0.045) * 0.45, band(noise(0.05), 400, 3600) * env(int(.05 * SR), .0005, .010) * 0.9,
                           at(bell(0.2, 361, STEEL, 0.03) * 0.25, 0.07)), 0.6, 0.14),
    swing1=lambda: room(swing(0.20, 700, 3600, 1900, 0.5), 0.5, 0.08),
    swing2=lambda: room(swing(0.20, 3300, 800, 1700, 0.5), 0.5, 0.08),
    swing3=lambda: room(swing(0.30, 420, 2900, 1200, 1.1), 0.6, 0.12),
    axe=lambda: room(pad(swing(0.34, 300, 1700, 640, 1.6), hit(1.5, 0.35, 0.7) * 0.8), 0.8, 0.16),
    hit1=lambda: room(hit(1.0, 0.8, 1.0), 0.5, 0.10),
    hit2=lambda: room(hit(1.0, 0.9, 1.16), 0.5, 0.10),
    hit3=lambda: room(pad(hit(1.8, 1.0, 0.80), sweep(0.3, 90, 34) * env(int(.3 * SR), .001, .11) * 0.8), 0.7, 0.16),
    crit=lambda: room(pad(hit(1.8, 1.2, 0.9), bell(0.7, 1568, CHIME, 0.20) * 0.35, bell(0.7, 2349, CHIME, 0.16) * 0.2), 0.9, 0.18),
    die=lambda: room(pad(hit(2.2, 0.8, 0.7), at(moving_band(noise(0.55), 1500, 220, 2.0) * env(int(.55 * SR), .02, .16) * 1.6, 0.03),
                         *[at(bell(0.18, f, STEEL, 0.03) * 0.13, t) for f, t in ((2100, .07), (2600, .13), (1850, .2), (3100, .27))]), 1.0, 0.2),
    jump=lambda: moving_band(noise(0.14), 500, 1500, 1.4) * env(int(.14 * SR), .008, .04) * 1.4,
    jump2=lambda: room(pad(moving_band(noise(0.20), 700, 2600, 1.8) * env(int(.2 * SR), .01, .06) * 1.4, bell(0.3, 880, CHIME, 0.06) * 0.16), 0.5, 0.1),
    land=lambda: pad(low(noise(0.12), 420) * env(int(.12 * SR), .001, .026) * 2.6, band(noise(0.08), 1200, 4200) * env(int(.08 * SR), .002, .016) * 0.25),
    flap=lambda: room(pad(*[at(pad(band(noise(0.075), 260, 1500) * env(int(.075 * SR), .012, .020) * 1.5, low(noise(0.075), 240) * env(int(.075 * SR), .010, .022) * 1.6) * v, t)
                           for t, v in [(k * 0.062 + 0.017 * (j % 3) + 0.004 * ((k * 7 + j * 3) % 5), (0.95 - k * 0.055) * w) for j, w in ((0, 1.0), (1, 0.75), (2, 0.6)) for k in range(14)]]) * 0.5, 0.5, 0.10),
    step=lambda: pad(band(noise(0.07), 300, 1600) * env(int(.07 * SR), .001, .012) * 1.6, low(noise(0.07), 220) * env(int(.07 * SR), .001, .016) * 1.8),
    dodge=lambda: room(moving_band(noise(0.32), 380, 1900, 1.1, 0.5) * np.sin(np.pi * (T(0.32) / 0.32) ** 0.45) ** 2 * 1.7, 0.5, 0.08),
    perfect=lambda: room(pad(bell(1.1, 1174.7, CHIME, 0.32) * 0.5, at(bell(1.0, 1760, CHIME, 0.26) * 0.35, 0.05), sweep(0.5, 2600, 700) * env(int(.5 * SR), .001, .08) * 0.10), 1.4, 0.3),
    slam=lambda: room(pad(sweep(0.6, 130, 28, 0.4) * env(int(.6 * SR), .001, .16) * 1.5, band(noise(0.3), 120, 2400) * env(int(.3 * SR), .001, .055) * 1.3, bell(0.5, 420, STEEL, 0.09) * 0.10), 1.1, 0.22),
    hurt=lambda: room(pad(hit(1.6, 1.1, 0.85), sweep(0.35, 420, 120) * env(int(.35 * SR), .002, .09) * 0.5), 0.7, 0.14),
    # the Prism Orb: it measures her, a thin glass tone that the game lets climb (a whole number of waves in 1.2 seconds); its fins lock, dry and hard,
    # three catches almost at once; and its beam, shorter and colder than her cannon
    gaze=lambda: glass(1.2),
    fins=lambda: room(pad(*[at(pad(band(noise(0.018), 1600, 7200) * env(int(.018 * SR), .0002, .0028) * 1.1, bell(0.10, f, STEEL, 0.010) * 0.5) * v, t) for f, v, t in ((2480, .55, 0), (2090, .75, .016), (1660, 1.0, .031))],
                          at(pad(bell(0.34, 1245, STEEL, 0.040) * 0.42, low(noise(0.06), 700) * env(int(.06 * SR), .0003, .011) * 2.2, sweep(0.08, 240, 78, 0.4) * env(int(.08 * SR), .0003, .020) * 0.9), 0.033)), 0.45, 0.10),
    ray=lambda: room(pad(high(noise(0.05), 2200) * env(int(.05 * SR), .0002, .005) * 1.7, sweep(0.30, 3100, 420, 0.35) * env(int(.30 * SR), .0004, .055) * 0.8, sweep(0.30, 3127, 431, 0.35) * env(int(.30 * SR), .0004, .050) * 0.6,
                         moving_band(noise(0.34), 6200, 900, 2.0, 0.5) * env(int(.34 * SR), .001, .075) * 1.8, sweep(0.26, 150, 44, 0.4) * env(int(.26 * SR), .0006, .070) * 1.3,
                         at(bell(0.5, 1760, CHIME, 0.09) * 0.14, 0.01)), 0.7, 0.18),
    # the Relay Cantor: a chord that goes on as long as its pictures stand; its three panels snap out, one after the other, and the light comes on; a voice
    # with a chime in it when its pictures set off; and a picture that tears: dry, thin, nothing in it
    choir=lambda: choir(2.4),
    unfold=lambda: room(pad(*[at(pad(band(noise(0.02), 1100, 5200) * env(int(.02 * SR), .0003, .0035) * 0.9, bell(0.14, f, STEEL, 0.013) * 0.34, sweep(0.07, 260, 95, 0.4) * env(int(.07 * SR), .0004, .016) * 0.55) * v, t)
                              for f, v, t in ((1480, .7, .117), (1310, .85, .183), (1120, 1.0, .233))],
                            sum(a * sweep(0.62, f * 0.94, f, 0.5) for f, a in ((440, .30), (659, .24), (880, .16))) * np.interp(T(0.62), [0, .20, .30, .62], [0, .10, .85, 0]),
                            moving_band(noise(0.6), 700, 4200, 2.6, 0.7) * np.interp(T(0.6), [0, .24, .30, .6], [0, .30, .42, 0])), 1.2, 0.30),
    sung=lambda: room(pad(sum(a * sweep(0.55, f * 0.89, f, 0.28) for f, a in ((554.4, .42), (831.6, .30), (1108.7, .12))) * np.interp(T(0.55), [0, .03, .14, .55], [0, .8, .7, 0]),
                          bell(0.6, 1661, CHIME, 0.11) * 0.20, at(bell(0.5, 2217, CHIME, 0.08) * 0.12, 0.05)), 1.3, 0.34),
    tear=lambda: room(pad(*[at(band(noise(0.012), 2400 + 260 * (k % 4), 9500 - 300 * k) * env(int(.012 * SR), .0002, .0022) * (1.0 - 0.055 * k), 0.006 * k + 0.0011 * k * k * (0.8 + 0.4 * rng.random())) for k in range(13)],
                          high(noise(0.16), 3800) * env(int(.16 * SR), .002, .040) * 0.30, sweep(0.12, 2300, 620, 0.5) * env(int(.12 * SR), .001, .030) * 0.13), 0.35, 0.07),
    warn=lambda: room(pad(bell(0.5, 2217, STEEL, 0.10) * 0.45, bell(0.5, 3322, CHIME, 0.07) * 0.3), 0.8, 0.22),
    raise_=lambda: room(moving_band(noise(0.5), 180, 900, 2.0) * np.sin(np.pi * T(0.5) / 0.5) ** 2 * 1.6, 0.6, 0.1),
    notice=lambda: room(pad(bell(0.4, 330, STEEL, 0.07) * 0.5, at(bell(0.4, 247, STEEL, 0.09) * 0.5, 0.09)), 0.8, 0.2),
    breach=lambda: room(pad(bell(2.4, 196, [(1, 1, 1, 0), (2.02, .8, .8, 1), (2.4, .6, .7, 2), (3.0, .5, .5, .3), (4.5, .35, .35, 1), (6.7, .2, .2, 2)], 0.75) * 0.6, hit(2.0, 1.2, 0.8)), 2.0, 0.3),
    wisp=lambda: room(sweep(0.5, 520, 1240, 2.2) * np.sin(np.pi * T(0.5) / 0.5) ** 1.2 * (0.6 + 0.4 * np.sin(2 * np.pi * 31 * T(0.5))) * 0.6, 0.7, 0.18),
    dash=lambda: room(pad(moving_band(noise(0.35), 900, 3800, 3.0) * env(int(.35 * SR), .01, .10) * 1.6, sweep(0.35, 1300, 380) * env(int(.35 * SR), .004, .07) * 0.4), 0.6, 0.14),
    block=lambda: room(pad(bell(0.6, 610, STEEL, 0.13) * 0.55, bell(0.4, 1730, STEEL, 0.05) * 0.3, hit(0.8, 1.4, 1.1) * 0.7), 0.7, 0.16),
    deflect=lambda: room(pad(bell(0.9, 1980, STEEL, 0.17) * 0.45, bell(0.8, 2637, CHIME, 0.15) * 0.25, band(noise(0.05), 2500, 9000) * env(int(.05 * SR), .0004, .008)), 0.9, 0.2),
    splash=lambda: pad(band(noise(0.20), 700, 5200) * env(int(.2 * SR), .003, .035) * 1.0, low(noise(0.12), 380) * env(int(.12 * SR), .001, .022) * 1.8,
                       *[at(sweep(0.05, 700 + 260 * k, 1300 + 330 * k) * env(int(.05 * SR), .004, .012) * 0.22, 0.03 + 0.027 * k) for k in range(5)]),
    wet=lambda: pad(band(noise(0.09), 900, 4800) * env(int(.09 * SR), .002, .014) * 0.9, low(noise(0.07), 260) * env(int(.07 * SR), .001, .015) * 1.6,
                    at(sweep(0.04, 900, 1700) * env(int(.04 * SR), .003, .010) * 0.18, 0.022)),
    bow=lambda: room(pad(pluck(196, 0.30, 0.9) * env(int(.3 * SR), .001, .05) * 1.4, moving_band(noise(0.22), 1200, 4200, 1.8) * env(int(.22 * SR), .004, .05) * 1.2), 0.5, 0.12),
    draw=lambda: room(band(noise(0.45), 300, 1500) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * (26 + 30 * T(0.45)) * T(0.45)))) * np.sin(np.pi * T(0.45) / 0.45) * 0.8, 0.4, 0.1),
    wire=lambda: room(pad(moving_band(noise(0.30), 1400, 5200, 2.6) * env(int(.3 * SR), .006, .09) * 1.6, bell(0.4, 1480, STEEL, 0.06) * 0.25), 0.6, 0.14),
    reel=lambda: pad(*[at(bell(0.05, 1900 + 40 * k, STEEL, 0.008) * 0.6 + 0 * k, 0.024 * k) for k in range(16)]),
    stomp=lambda: room(pad(sweep(0.35, 96, 36, 0.5) * env(int(.35 * SR), .001, .09) * 1.4, band(noise(0.12), 160, 1800) * env(int(.12 * SR), .001, .024) * 0.9, bell(0.3, 268, STEEL, 0.05) * 0.16), 0.8, 0.18),
    steam=lambda: high(noise(0.7), 2600) * np.sin(np.pi * (T(0.7) / 0.7) ** 0.5) ** 1.5 * 0.7 + pad(sweep(0.7, 70, 118) * np.sin(np.pi * T(0.7) / 0.7) * 0.5),
    tick=lambda: room(pad(band(noise(0.05), 1800, 6000) * env(int(.05 * SR), .0004, .005), bell(0.2, 940, STEEL, 0.02) * 0.4), 1.2, 0.35),
    cutdown=lambda: room(pad(hit(2.2, 1.3, 0.8), bell(1.2, 830, STEEL, 0.24) * 0.32, at(moving_band(noise(0.5), 3800, 500, 2.2) * env(int(.5 * SR), .004, .12) * 1.3, 0.02),
                             *[at(bell(0.18, f, STEEL, 0.03) * 0.16, t) for f, t in ((1700, .16), (2300, .24), (1450, .33), (2800, .41))]), 1.2, 0.22),
    # the guard meets the mouth of the scabbard: wood, then a small hard ring
    click=lambda: room(pad(band(noise(0.03), 900, 5200) * env(int(.03 * SR), .0004, .004) * 1.5, sweep(0.07, 340, 170) * env(int(.07 * SR), .0004, .014) * 0.9,
                           at(bell(0.5, 2350, STEEL, 0.060) * 0.30, 0.004), at(bell(0.7, 3520, CHIME, 0.12) * 0.10, 0.006)), 0.6, 0.16),
    sheath=lambda: room(pad(bell(0.12, 1240, STEEL, 0.016) * 0.5, moving_band(noise(0.13), 260, 1500, 1.4) * env(int(.13 * SR), .05, .05) * 1.5), 0.3, 0.08),
    iai=lambda: room(pad(moving_band(noise(0.26), 6400, 700, 2.0, 0.5) * env(int(.26 * SR), .003, .07) * 2.0, sweep(0.30, 210, 44, 0.4) * env(int(.3 * SR), .002, .09) * 0.9,
                         bell(1.3, 2794, STEEL, 0.30) * env(int(1.3 * SR), .03, .40) * 0.24, bell(1.3, 2822, STEEL, 0.26) * env(int(1.3 * SR), .03, .36) * 0.16), 1.2, 0.26),
    sever=lambda: room(pad(hit(2.6, 1.5, 0.66), sweep(0.7, 118, 27, 0.4) * env(int(.7 * SR), .001, .17) * 1.2, moving_band(noise(0.42), 7000, 380, 2.2, 0.5) * env(int(.42 * SR), .002, .11) * 1.8,
                           bell(1.4, 1245, STEEL, 0.28) * 0.28, at(bell(1.1, 1865, CHIME, 0.24) * 0.20, 0.03)), 1.6, 0.28),
    # the Sweep Runner: its rings bite into the floor and the brakes fall in, it is let go, and it slides out with everything locked. rings and racing go on for as long as they turn
    rings=lambda: loop(rings(1.62, 7)),
    racing=lambda: loop(racing(1.32)),
    bite=lambda: room(pad(low(noise(0.12), 300) * env(int(.12 * SR), .0006, .026) * 3.0, bell(0.34, 232, STEEL, 0.050) * 0.50, band(noise(0.05), 500, 4200) * env(int(.05 * SR), .0004, .008) * 1.1,
                          *[at(pad(bell(0.07, 1180 + 90 * (k % 3), STEEL, 0.009) * 0.42, band(noise(0.018), 1100, 5600) * env(int(.018 * SR), .0003, .003) * 0.9) * (0.9 - 0.10 * k), 0.085 + 0.030 * k + 0.002 * k * k) for k in range(6)]), 0.6, 0.14),
    let_go=lambda: room(pad(moving_band(noise(0.55), 420, 3600, 1.5, 0.5) * env(int(.55 * SR), .012, .15) * 1.9, sweep(0.5, 250, 52, 0.45) * env(int(.5 * SR), .001, .13) * 1.3, low(noise(0.4), 300) * env(int(.4 * SR), .001, .09) * 2.0,
                            band(noise(0.5), 1500, 7600) * env(int(.5 * SR), .03, .14) * 0.55, bell(0.3, 415, STEEL, 0.05) * 0.18), 0.9, 0.18),
    skid=lambda: room(pad(moving_band(noise(0.85), 3300, 900, 3.4, 0.7) * env(int(.85 * SR), .010, .26) * (0.62 + 0.38 * np.abs(np.sin(2 * np.pi * 21 * T(0.85) * (1 - 0.35 * T(0.85))))) * 1.7,
                          (sweep(0.60, 1240, 690, 0.7) * 0.10 + sweep(0.60, 1865, 1020, 0.7) * 0.06) * env(int(.60 * SR), .02, .18), band(noise(0.9), 1400, 7000) * env(int(.9 * SR), .02, .24) * 0.45,
                          low(noise(0.7), 260) * env(int(.7 * SR), .004, .20) * 1.6), 0.6, 0.12),
    # the Gate Bailiff: pumps that heave a shield up behind his back; the shield in the floor; the floor letting go of it; and a sword on two hundredweight of plate
    heave=lambda: room(pad(engine(0.62, (17, 46), 88, 0.16, 0.7) * np.linspace(.5, 1.1, int(.62 * SR)) * 0.55, sweep(0.62, 44, 96, 0.8) * env(int(.62 * SR), .05, .9) * 0.8, moving_band(noise(0.70), 340, 2300, 2.6, 0.8) * env(int(.70 * SR), .22, .20) * 1.0,
                           at(pad(bell(0.6, 176, STEEL, 0.10) * 0.7, low(noise(0.10), 420) * env(int(.10 * SR), .0006, .020) * 2.2), 0.44), at(band(noise(0.30), 1800, 7200) * env(int(.30 * SR), .02, .08) * 0.34, 0.47)), 0.9, 0.18),
    gate=lambda: room(pad(sweep(1.1, 104, 24, 0.4) * env(int(1.1 * SR), .001, .30) * 1.7, low(noise(0.5), 380) * env(int(.5 * SR), .0008, .10) * 3.4, band(noise(0.16), 700, 5200) * env(int(.16 * SR), .0004, .022) * 1.7,
                          bell(1.4, 131, STEEL, 0.30) * 0.42, bell(1.0, 197, STEEL, 0.20) * 0.24, at(band(noise(0.7), 500, 3600) * env(int(.7 * SR), .02, .20) * 0.34, 0.05), patter(26, 0.10, 1.05, 0.55)), 1.6, 0.26),
    wrench=lambda: room(pad(scrape(0.30, 0.9) * env(int(.30 * SR), .012, .16) * 1.4, bell(0.7, 153, [(1, 1, 1, 0), (1.51, .7, .8, 1), (2.76, .5, .5, 2), (4.1, .3, .4, 0)], 0.12) * 0.5, sweep(0.34, 58, 150, 0.6) * env(int(.34 * SR), .10, .09) * 1.0,
                            at(low(noise(0.2), 700) * env(int(.2 * SR), .0008, .035) * 2.6, 0.10), patter(12, 0.14, 0.62, 0.5)), 0.9, 0.18),
    toll=lambda: room(pad(bell(1.3, 233, [(1, 1, 1, 0), (2.32, .75, .7, 1), (3.86, .5, .45, 2), (6.1, .32, .3, .5), (9.4, .2, .2, 1)], 0.24) * 0.62, hit(0.9, 1.3, 0.8) * 0.8, bell(0.3, 2090, STEEL, 0.03) * 0.22), 1.1, 0.20),
    # the Rackmother: a man's weight of iron comes off the stones and goes up; two china hands open on their rods, finger by finger; they shut, on her or
    # on the ground; and one of them breaks
    crowbar=lambda: room(pad(scrape(0.26, 0.8) * env(int(.26 * SR), .03, .12) * 1.2, at(bell(0.8, 196, [(1, 1, 1, 0), (2.76, .7, .7, 1), (5.40, .45, .5, 2), (8.93, .25, .3, 0)], 0.17) * 0.34, 0.16),
                             at(moving_band(noise(0.46), 220, 1500, 2.2, 0.8) * np.sin(np.pi * T(0.46) / 0.46) ** 2 * 1.3, 0.14), at(low(noise(0.10), 340) * env(int(.10 * SR), .001, .022) * 1.6, 0.52)), 0.9, 0.18),
    palms=lambda: room(pad(sum(a * sweep(0.44, f, f * 2.1, 0.6) for f, a in ((92, .40), (185, .26), (371, .13))) * np.interp(T(0.44), [0, .05, .34, .44], [0, 1, .8, 0]), band(noise(0.40), 1500, 4800) * np.interp(T(0.40), [0, .06, .32, .40], [0, .16, .10, 0]),
                           *[at(pad(bell(0.10, f, CHIME, 0.013) * 0.42, band(noise(0.012), 1800, 8200) * env(int(.012 * SR), .0002, .0022) * 0.8) * v, t)
                             for f, v, t in ((1870, .6, .21), (2230, .7, .245), (2050, .75, .275), (2480, .8, .30), (1760, .7, .36), (2360, .8, .39), (2120, .9, .415), (2610, 1.0, .44))]), 0.9, 0.20),
    clamp=lambda: room(pad(low(noise(0.20), 480) * env(int(.20 * SR), .0006, .040) * 3.4, sweep(0.40, 150, 34, 0.4) * env(int(.40 * SR), .001, .090) * 1.4,
                           *[at(pad(bell(0.22, f, CHIME, 0.020) * 0.50, band(noise(0.03), 1200, 7200) * env(int(.03 * SR), .0002, .005) * 1.3) * v, t) for f, v, t in ((1240, 1.0, .0), (1530, .8, .011), (1130, .7, .024))],
                           at(bell(0.6, 233, STEEL, 0.09) * 0.40, 0.02), patter(14, 0.06, 0.50, 0.34)), 0.9, 0.18),
    porcelain=lambda: room(pad(high(noise(0.09), 2100) * env(int(.09 * SR), .0002, .016) * 1.7, low(noise(0.16), 620) * env(int(.16 * SR), .0006, .030) * 2.0, bell(0.5, 247, STEEL, 0.10) * 0.34,
                               *[at(pad(bell(0.24, f, CHIME, 0.032) * 0.42, high(noise(0.012), 3000) * env(int(.012 * SR), .0002, .002) * 0.8) * v, t)
                                 for f, v, t in ((1690, 1.0, .0), (2470, .8, .014), (3110, .7, .031), (2090, .7, .07), (3530, .5, .115), (2810, .5, .17), (1930, .42, .235), (3300, .35, .30), (2590, .3, .39), (3720, .22, .50))],
                               at(squelch(0.22, 0.9, 0.35) * 0.5, 0.03)), 1.0, 0.20),
    # the Signal Marshal: the great blade goes into stone and stays there, ringing; the light that draws in, for as long as it does; and the pulse,
    # a blow of air with glass in it that goes out and takes the room along
    cleave=lambda: room(np.tanh(pad(sweep(1.0, 138, 25, 0.35) * env(int(1.0 * SR), .0008, .24) * 1.9, low(noise(0.5), 460) * env(int(.5 * SR), .0006, .075) * 3.2, band(noise(0.10), 900, 6200) * env(int(.10 * SR), .0003, .013) * 2.0,
                            bell(1.5, 147, [(1, 1, 1, 0), (1.505, .7, .8, 1), (2.74, .5, .6, 2), (4.07, .35, .4, 0), (6.3, .22, .25, 1)], 0.30) * (0.8 + 0.2 * np.sin(2 * np.pi * 11 * T(1.5))) * 0.55,
                            at(scrape(0.16, 1.0) * env(int(.16 * SR), .002, .045) * 1.3, 0.012), patter(22, 0.09, 0.95, 0.5))), 1.5, 0.24),
    gather=lambda: loop(gathering(1.4)),
    pulse=lambda: room(np.tanh(pad(high(noise(0.04), 1700) * env(int(.04 * SR), .0002, .006) * 1.4, sweep(0.9, 210, 27, 0.38) * env(int(.9 * SR), .0008, .20) * 2.2, moving_band(noise(0.75), 5200, 260, 1.5, 0.45) * env(int(.75 * SR), .002, .17) * 1.9,
                               sum(a * sweep(0.8, f, f * 0.42, 0.5) for f, a in ((659, .30), (988, .20), (1318, .11))) * env(int(.8 * SR), .002, .17),
                               at(pad(bell(1.1, 1318, CHIME, 0.18) * 0.16, bell(0.9, 1976, CHIME, 0.12) * 0.10), 0.02))), 1.6, 0.30),
    drink=lambda: room(pad(*[at(sweep(0.09, 380 + 90 * k, 620 + 120 * k) * env(int(.09 * SR), .006, .025) * 0.6, 0.12 * k) for k in range(4)]), 0.6, 0.14),
    # the Afterimage: a thin glass comes loose and swings away from him, with the crackle of a bad picture; his leap: wet stone, and a long blade behind it;
    # and his lamp when it is spent, a flame in a draught
    parted=lambda: room(pad(bell(0.7, 1318, CHIME, 0.12) * np.interp(T(0.7), [0, .004, .7], [0, 1, 1]) * 0.34, at(bell(0.6, 1976, CHIME, 0.09) * 0.22, 0.045), at(bell(0.5, 2637, CHIME, 0.06) * 0.15, 0.10),
                            sweep(0.34, 420, 1180, 0.6) * env(int(.34 * SR), .05, .07) * 0.16,
                            *[at(band(noise(0.007), 2600, 9000) * env(int(.007 * SR), .0002, .0016) * 0.30, 0.012 * k + 0.002 * (k * 5 % 7)) for k in range(12)]), 1.0, 0.26),
    lunge=lambda: room(pad(moving_band(noise(0.30), 1500, 5200, 2.6, 0.5) * env(int(.30 * SR), .050, .050) * 1.5, moving_band(noise(0.42), 4200, 1500, 1.5, 0.6) * env(int(.42 * SR), .004, .075) * 0.75,
                           sweep(0.20, 190, 64, 0.4) * env(int(.20 * SR), .001, .035) * 0.75, at(bell(0.30, 1760, STEEL, 0.045) * 0.15, 0.060), patter(9, 0.05, 0.36, 0.22)), 0.6, 0.14),
    # the Eave Widow: claws that go along a beam, soft, one after the other; claws that dig into it, wood that tears in fibres; one claw that bites; all of
    # them letting go at once; and three wooden shells and six legs on the boards
    rasp=lambda: loop(woodrub(1.92, 5, 0.55, 900)),
    gouge=lambda: loop(pad(woodrub(1.32, 13, 1.0, 1500), band(noise(1.32), 90, 420) * (0.55 + 0.45 * np.abs(np.sin(np.pi * 13 * T(1.32) / 1.32))) * 1.5, fibres(1.32, 60))),
    peg=lambda: room(pad(band(noise(0.03), 700, 4200) * env(int(.03 * SR), .0003, .0035) * 1.2, bell(0.12, 610, WOOD, 0.013) * 0.9, low(noise(0.05), 340) * env(int(.05 * SR), .0005, .010) * 1.8), 0.35, 0.10, 3000),
    unhook=lambda: room(pad(*[at(pad(band(noise(0.05), 800, 5600) * env(int(.05 * SR), .0002, .006) * 1.7, bell(0.16, f, WOOD, 0.018) * 0.8) * g, t) for t, f, g in ((0.0, 520, 1.0), (0.018, 700, .7), (0.030, 430, .9), (0.052, 810, .5))],
        fibres(0.22, 22) * 1.2, at(moving_band(noise(0.34), 700, 2600, 1.8, 0.8) * env(int(.34 * SR), .09, .08) * 1.3, 0.03)), 0.5, 0.14),
    shingles=lambda: room(np.tanh(pad(sweep(0.34, 118, 38, 0.4) * env(int(.34 * SR), .0008, .085) * 1.9, low(noise(0.20), 360) * env(int(.20 * SR), .0006, .045) * 2.2, band(noise(0.09), 500, 4200) * env(int(.09 * SR), .0003, .013) * 1.8,
        *[at(pad(bell(0.24, f, WOOD, 0.030) * 1.1, band(noise(0.03), 700, 5000) * env(int(.03 * SR), .0003, .004)) * g, t)
          for t, f, g in ((0.004, 372, .9), (0.017, 451, .8), (0.031, 318, .8), (0.060, 512, .5), (0.105, 402, .45), (0.118, 640, .30), (0.185, 356, .32), (0.262, 480, .20), (0.350, 560, .12))]) * 1.1), 0.8, 0.18, 3600),
    # the Continuity Clerk: one thin lacquered panel that finds its place, the wall that shuts like a stamp on a table, and all of them coming down
    panel=lambda: room(pad(bell(0.16, 2140, [(1, 1, 1, 0), (1.72, .6, .6, 1), (3.1, .35, .4, 2), (5.2, .2, .25, 0)], 0.022) * 0.6, band(noise(0.03), 2200, 7600) * env(int(.03 * SR), .0004, .004) * 0.7,
        bell(0.10, 640, [(1, 1, 1, 0), (2.4, .4, .5, 1)], 0.018) * 0.5), 0.35, 0.10, 5200),
    seal=lambda: room(pad(sweep(0.42, 132, 41, 0.4) * env(int(.42 * SR), .001, .10) * 1.5, band(noise(0.10), 500, 3600) * env(int(.10 * SR), .0004, .014) * 1.3,
        *[at(bell(0.12, f, STEEL, 0.02) * 0.22, t) for t, f in ((0.0, 1810), (0.011, 2130), (0.019, 1670), (0.028, 2390))],
        at(bell(1.1, 392, CHIME, 0.34) * 0.26 + bell(1.1, 587, CHIME, 0.24) * 0.14, 0.012), low(noise(0.30), 210) * env(int(.30 * SR), .002, .07) * 1.2), 0.9, 0.20, 3400),
    scatter=lambda: room(pad(band(noise(0.14), 1400, 8800) * env(int(.14 * SR), .0004, .030) * 1.0, sweep(0.20, 190, 70, 0.5) * env(int(.20 * SR), .001, .045) * 0.7,
        *[at(bell(0.20, f, [(1, 1, 1, 0), (1.72, .6, .6, 1), (3.1, .35, .4, 2)], 0.030) * g + np.pad(band(noise(0.02), 2000, 7000) * env(int(.02 * SR), .0004, .003) * g, (0, int(.20 * SR) - int(.02 * SR))), t)
          for t, f, g in ((0.00, 2350, .50), (0.03, 1790, .42), (0.07, 2620, .36), (0.13, 1510, .40), (0.24, 2080, .30), (0.36, 1690, .34), (0.41, 2440, .22), (0.52, 1420, .26), (0.61, 1930, .17), (0.70, 1600, .12))]), 0.8, 0.18, 4600),
    gutter=lambda: room(sum(a * sweep(0.42, f, f * 0.52, 0.7) for f, a in ((523, .5), (787, .28), (1310, .12))) * env(int(.42 * SR), .004, .13) * (0.45 + 0.55 * np.sign(np.sin(2 * np.pi * (23 * T(0.42) + 9 * T(0.42) ** 2)))) ** 2
                        + band(noise(0.42), 900, 3800) * env(int(.42 * SR), .002, .05) * 0.25, 0.7, 0.20),
    # the Backstreet Ronin: his soles on the stone as he sinks, and they stop dead; the thumb against the guard, dry and close; one long line through
    # everything, with nothing after it but the blade; and the blade that goes home for half a second, slower and slower, until the guard is shut
    soles=lambda: room(pad(moving_band(noise(0.23), 1900, 620, 1.6, 0.7) * np.interp(T(0.23), [0, .02, .15, .215, .23], [0, .7, 1.0, .5, 0]) * (0.72 + 0.28 * np.abs(np.sin(2 * np.pi * 34 * T(0.23)))) * 1.2,
                           low(noise(0.23), 300) * np.interp(T(0.23), [0, .03, .2, .23], [0, .7, .8, 0]) * 1.3, at(pad(low(noise(0.08), 260) * env(int(.08 * SR), .0008, .016) * 3.0, sweep(0.10, 118, 52) * env(int(.10 * SR), .0008, .022) * 1.0), 0.205)), 0.35, 0.08),
    guard=lambda: room(pad(band(noise(0.02), 1300, 7000) * env(int(.02 * SR), .0002, .0026) * 1.7, bell(0.16, 1530, STEEL, 0.014) * 0.55, sweep(0.05, 420, 190) * env(int(.05 * SR), .0003, .009) * 1.0,
                           at(moving_band(noise(0.10), 3400, 6800, 3.0) * env(int(.10 * SR), .012, .024) * 0.6, 0.006), at(pad(bell(1.1, 3136, STEEL, 0.22) * 0.30, bell(1.1, 3151, STEEL, 0.20) * 0.22), 0.016)), 1.4, 0.34),
    streak=lambda: room(np.tanh(pad(high(noise(0.03), 2600) * env(int(.03 * SR), .0002, .004) * 1.6, moving_band(noise(0.36), 9000, 900, 2.6, 0.38) * env(int(.36 * SR), .0008, .060) * 2.3, sweep(0.34, 320, 36, 0.32) * env(int(.34 * SR), .0006, .070) * 1.5,
                                    sweep(0.22, 4200, 1300, 0.4) * env(int(.22 * SR), .001, .040) * 0.30, at(pad(bell(1.7, 2489, STEEL, 0.42) * 0.22, bell(1.7, 2503, STEEL, 0.38) * 0.18, bell(1.7, 3729, CHIME, 0.24) * 0.07) * np.interp(T(1.7), [0, .10, 1.7], [0, 1, 1]), 0.05)) * 1.1), 1.8, 0.30),
    home=lambda: room(pad(moving_band(noise(0.47), 3000, 1250, 2.8, 0.7) * np.interp(T(0.47), [0, .03, .20, .44, .47], [0, .55, .42, .62, 0]) * 0.75, (bell(0.47, 1480, STEEL, 0.5) * 0.06) * np.interp(T(0.47), [0, .05, .44, .47], [0, 1, .4, 0]),
                          at(pad(band(noise(0.03), 700, 4600) * env(int(.03 * SR), .0004, .0045) * 1.7, sweep(0.09, 300, 120) * env(int(.09 * SR), .0004, .018) * 1.5, bell(0.30, 1240, STEEL, 0.030) * 0.45), 0.455)), 0.6, 0.15),
    # the Drowned Porter: wet leather that takes a hundredweight; all the water that was in the crate; both hands through the floor, and the boards that run away
    # from it to both sides, clapping; one hand that lets go of the boards; and the crate itself, when it bursts
    strap=lambda: room(pad(creak(0.66, 17, 58, 176) * np.interp(T(0.66), [0, .05, .40, .60, .66], [0, .7, 1.0, .55, 0]) * 0.9, at(creak(0.34, 34, 21, 262, 0.7) * np.interp(T(0.34), [0, .03, .2, .34], [0, .5, .35, 0]), 0.24),
                           low(noise(0.60), 170) * np.interp(T(0.60), [0, .2, .45, .6], [0, .9, .7, 0]) * 1.1), 0.7, 0.16, 3000),
    downpour=lambda: room(pad(pouring(0.95, 34) * np.interp(T(0.95), [0, .03, .12, .40, .95], [0, .8, 1.0, .42, 0]) * 1.3, low(noise(0.5), 340) * env(int(.5 * SR), .02, .11) * 1.4, patter(34, 0.20, 1.35, 0.55)), 1.0, 0.18),
    boards=lambda: room(np.tanh(pad(sweep(0.9, 128, 29, 0.36) * env(int(.9 * SR), .0008, .19) * 1.9, low(noise(0.45), 520) * env(int(.45 * SR), .0006, .065) * 3.2, band(noise(0.09), 700, 5200) * env(int(.09 * SR), .0003, .013) * 1.9,
                              at(knock(142, 1.3), 0.004), at(knock(187, 1.0), 0.016), at(creak(0.22, 60, 28, 210) * env(int(.22 * SR), .004, .06) * 0.8, 0.03), at(pouring(0.6, 16) * env(int(.6 * SR), .01, .15) * 1.0, 0.03),
                              *[at(knock(f * 1.0, g), t) for t, f, g in ((.07, 236, .80), (.105, 262, .74), (.14, 228, .66), (.175, 291, .58), (.21, 255, .50), (.245, 318, .42), (.28, 274, .34), (.315, 339, .26), (.35, 301, .18))])), 1.2, 0.22, 3600),
    prise=lambda: room(pad(creak(0.13, 48, 96, 240, 0.8) * env(int(.13 * SR), .02, .09) * 0.9, at(pad(squelch(0.18, 0.8, 0.5) * 0.9, sweep(0.07, 150, 420, 0.7) * env(int(.07 * SR), .001, .018) * 1.2, knock(205, 1.0), band(noise(0.05), 1600, 8000) * env(int(.05 * SR), .0002, .006) * 1.2), 0.11),
                           patter(10, 0.18, 0.55, 0.35)), 0.6, 0.15),
    crate=lambda: room(np.tanh(pad(high(noise(0.06), 1500) * env(int(.06 * SR), .0002, .009) * 1.9, low(noise(0.3), 460) * env(int(.3 * SR), .0006, .06) * 2.6, creak(0.12, 120, 60, 310, 1.0) * env(int(.12 * SR), .002, .04) * 1.2,
                             *[at(knock(f, g), t) for t, f, g in ((.0, 176, 1.2), (.03, 312, .8), (.075, 248, .9), (.13, 392, .55), (.20, 281, .6), (.27, 436, .4), (.36, 334, .42), (.47, 261, .30), (.60, 372, .22), (.74, 305, .14))],
                             at(pouring(0.7, 22) * env(int(.7 * SR), .03, .20) * 0.9, 0.02))), 1.0, 0.20),
    # the knee slide: she drops onto her knees, on wet ground or on dry; and what goes on under them for as long as she slides
    knees_wet=lambda: room(pad(low(noise(0.16), 240) * env(int(.16 * SR), .0008, .030) * 3.2, sweep(0.16, 132, 58, 0.5) * env(int(.16 * SR), .001, .040) * 0.9,
                               band(noise(0.34), 800, 6800) * env(int(.34 * SR), .010, .075) * 0.95, moving_band(noise(0.38), 900, 3600, 1.5, 0.6) * env(int(.38 * SR), .016, .085) * 1.1,
                               *[at(sweep(0.05, 760 + 230 * k, 1360 + 300 * k) * env(int(.05 * SR), .003, .012) * 0.16, 0.07 + 0.029 * k) for k in range(5)]), 0.4, 0.09),
    knees_dry=lambda: room(pad(low(noise(0.16), 280) * env(int(.16 * SR), .0008, .032) * 3.2, sweep(0.16, 138, 60, 0.5) * env(int(.16 * SR), .001, .042) * 1.0,
                               band(noise(0.32), 300, 1900) * env(int(.32 * SR), .008, .070) * 1.15, band(noise(0.10), 1800, 5200) * env(int(.10 * SR), .002, .018) * 0.45), 0.4, 0.09),
    slide_wet=lambda: loop(on_her_knees(1.52, True)),
    slide_dry=lambda: loop(on_her_knees(1.52, False)),
    # the Pole Ferryman: bamboo that is bent, a palm that rasps along it, the whole pole shot forward until its end cracks, the pole that reaps along the
    # boards, and the pole when it breaks
    bamboo=lambda: room(pad(cane(0.42, 26, 74, 262) * np.interp(T(0.42), [0, .04, .30, .42], [.3, .75, 1.0, .1]) * 1.1, low(noise(0.40), 210) * np.interp(T(0.40), [0, .15, .30, .4], [0, .8, .7, 0]) * 1.2), 0.5, 0.14, 3400),
    slides=lambda: room(pad(palm(0.36, 900, 3100, 34) * 1.1, at(cane(0.12, 40, 60, 330, 0.5) * 0.30, 0.03), at(tok(248, 0.55), 0.31)), 0.4, 0.12),
    pole=lambda: room(np.tanh(pad(moving_band(noise(0.17), 420, 3600, 1.3, 0.55) * env(int(.17 * SR), .012, .055) * 3.0, sweep(0.26, 190, 44, 0.4) * env(int(.26 * SR), .001, .060) * 1.5,
                              at(pad(high(noise(0.035), 1900) * env(int(.035 * SR), .0002, .005) * 2.1, tok(196, 1.5)), 0.040),
                              at(bell(0.52, 118, CANE, 0.10) * (1 + 0.8 * np.sin(2 * np.pi * 23 * T(0.52))) * 0.55, 0.05))), 0.8, 0.2, 3600),
    reaps=lambda: room(np.tanh(pad(moving_band(noise(0.34), 260, 1900, 1.4, 0.7) * np.sin(np.pi * np.minimum(T(0.34) / 0.34, 1) ** 0.5) ** 1.6 * 2.7, low(noise(0.32), 300) * env(int(.32 * SR), .03, .09) * 2.2,
                               at(cane(0.24, 58, 40, 176, 0.9) * env(int(.24 * SR), .02, .10) * 0.9, 0.05), *[at(tok(f, v), t) for t, f, v in ((.055, 171, .7), (.098, 204, .55), (.145, 158, .45))])), 0.7, 0.18, 3400),
    snapped=lambda: room(np.tanh(pad(high(noise(0.05), 1500) * env(int(.05 * SR), .0002, .007) * 2.4, tok(158, 1.9), at(tok(232, 1.2), 0.034), at(tok(301, 0.7), 0.075), at(cane(0.20, 150, 48, 390, 1.4) * env(int(.20 * SR), .001, .06) * 1.2, 0.006),
                                *[at(band(noise(0.012), 1300, 7500) * env(int(.012 * SR), .0002, .002) * v, t) for t, v in ((.05, 1.1), (.082, .8), (.11, .9), (.16, .5), (.19, .7), (.25, .4), (.33, .3))])), 0.8, 0.2),
    # the Lantern Keeper: two flat pieces of hard wood against each other, dry and near; the light that falls, a blow with no body and a pane of
    # glass over it, gone at once; the flame that goes out, and the flame that takes; and the wooden joints of a doll that nobody holds any more
    knock=lambda: room(pad(tock(0.20, 905, 0.021) * 1.0, tock(0.20, 968, 0.017) * 0.7, high(noise(0.012), 2500) * env(int(.012 * SR), .0001, .0016) * 1.2, sweep(0.05, 330, 190) * env(int(.05 * SR), .0003, .010) * 0.6,
                           at(tock(0.12, 1130, 0.010) * 0.22, 0.013)), 0.55, 0.17, 5200),
    lightfall=lambda: room(np.tanh(pad(high(noise(0.05), 3000) * env(int(.05 * SR), .0002, .008) * 1.5, sweep(0.60, 190, 36, 0.34) * env(int(.60 * SR), .0006, .13) * 1.9, low(noise(0.28), 700) * env(int(.28 * SR), .0008, .05) * 1.9,
                                       moving_band(noise(0.55), 9500, 2600, 2.4, 0.5) * env(int(.55 * SR), .0008, .12) * 1.5,
                                       sum(bell(0.9, f, CHIME, 0.16) * v for f, v in ((784, .34), (1174.7, .26), (1568, .20), (2349, .12))) * np.interp(T(0.9), [0, .13, .16, .9], [1, 1, .35, .1]))) * 1.1, 1.3, 0.24, 6000),
    snuff=lambda: room(pad(low(noise(0.16), 900) * np.interp(T(0.16), [0, .012, .05, .16], [0, 1, .35, 0]) * 2.2, sweep(0.12, 420, 90, 0.5) * env(int(.12 * SR), .003, .03) * 0.7,
                           at(high(noise(0.30), 4200) * env(int(.30 * SR), .02, .07) * 0.28, 0.03), at(patter(8, 0.02, 0.24, 0.16), 0.03), at(tock(0.08, 1480, 0.007) * 0.3, 0.004)), 0.5, 0.12),
    kindle=lambda: room(pad(*[at(high(noise(0.03), 3200) * env(int(.03 * SR), .001, .006) * v, t) for t, v in ((0.0, .5), (0.05, .7))],
                            at(pad(low(noise(0.34), 640) * np.interp(T(0.34), [0, .05, .13, .34], [0, 1, .45, 0]) * 2.0, sweep(0.22, 110, 310, 0.6) * env(int(.22 * SR), .03, .06) * 0.7), 0.085),
                            at(pad(bell(0.8, 1174.7, CHIME, 0.17) * 0.20, bell(0.8, 1762, CHIME, 0.12) * 0.10), 0.13)), 0.8, 0.18),
    clatter=lambda: room(pad(*[at(tock(0.16, f, 0.015) * v, t) for t, f, v in ((.0, 512, 1.0), (.021, 760, .8), (.060, 604, .9), (.088, 905, .6), (.135, 455, .85), (.171, 830, .5), (.232, 540, .6), (.300, 702, .42), (.352, 610, .36),
                                                                               (.440, 868, .24), (.505, 498, .26), (.61, 742, .15))], low(noise(0.10), 420) * env(int(.10 * SR), .0008, .022) * 1.8), 0.7, 0.17),
)


def whistle(d, f, loud, trill=0.0, breath=0.05):
    """One note of a bird: a clear tone whose height follows f, [(when, Hz), …], softly begun and ended, with a little air in it."""
    t = T(d)
    n = len(t)
    h = np.exp(np.interp(t, [q[0] for q in f], np.log([q[1] for q in f])))
    h = np.convolve(np.pad(h, 440, mode="edge"), np.hanning(881) / np.sum(np.hanning(881)), "same")[440:440 + n]      # it glides, it does not turn corners
    h = h * (1 + trill * np.sin(2 * np.pi * 6.3 * t) * np.clip((t - 0.10) / 0.18, 0, 1))
    p = 2 * np.pi * np.cumsum(h) / SR
    e = np.interp(t, [q[0] for q in loud], [q[1] for q in loud])
    e = np.convolve(np.pad(e, 330, mode="edge"), np.hanning(661) / np.sum(np.hanning(661)), "same")[330:330 + n]
    air = band(noise(d), 1500, 6500) * breath
    return (np.sin(p) + 0.13 * np.sin(2 * p + 0.4) + 0.035 * np.sin(3 * p + 1.0) + air * (0.6 + 0.4 * np.sin(p))) * e


def by_itself(seed, f):
    """A sound with chance numbers of its own: it can be added, changed or left out, and all the others stay as they are."""
    def make():
        was = rng.bit_generator.state
        rng.bit_generator.state = np.random.default_rng(seed).bit_generator.state
        try:
            return f()
        finally:
            rng.bit_generator.state = was
    return make


def call():
    """The white bird: a note, one below it, and a long one over both that is left open like a question. It has two voices, as birds do: the second is
    soft, lies far under the first and goes its own way. Its beak opens for each of the three (game/src/white_bird.gd, notes)."""
    one = whistle(0.24, [(0, 1080), (0.05, 1174.7), (0.17, 1174.7), (0.24, 1120)], [(0, 0), (0.03, .85), (0.12, .7), (0.23, 0)])
    two = whistle(0.25, [(0, 930), (0.05, 880), (0.18, 880), (0.25, 860)], [(0, 0), (0.03, .75), (0.13, .65), (0.24, 0)])
    three = whistle(0.86, [(0, 1010), (0.07, 1318.5), (0.55, 1318.5), (0.72, 1350), (0.86, 1396.9)], [(0, 0), (0.06, .8), (0.22, 1), (0.50, .75), (0.72, .30), (0.85, 0)], 0.0075)
    low_one = whistle(0.24, [(0, 587.3), (0.24, 587.3)], [(0, 0), (0.05, .22), (0.23, 0)], 0, 0)
    low_two = whistle(0.25, [(0, 587.3), (0.25, 554.4)], [(0, 0), (0.05, .20), (0.24, 0)], 0, 0)
    low_three = whistle(0.86, [(0, 554.4), (0.20, 659.3), (0.86, 659.3)], [(0, 0), (0.15, .20), (0.45, .24), (0.80, 0)], 0.004, 0)
    x = pad(at(one + low_one, 0.133), at(two + low_two, 0.400), at(three + low_three, 0.667))
    return room(x, 2.6, 0.55, 5200)


def through_leaves():
    """Something light goes into thick leaves at full speed: wings that shut, leaves that beat against each other, a few that go on trembling."""
    beat = pad(low(noise(0.09), 420) * env(int(.09 * SR), .010, .022) * 1.5, band(noise(0.09), 500, 2200) * env(int(.09 * SR), .010, .018) * 0.5)
    x = [at(beat, 0.0), at(beat * 0.7, 0.075)]
    x.append(at(band(noise(0.42), 1700, 7800) * np.interp(T(0.42), [0, .03, .10, .42], [0, 1, .45, 0]) * 0.55, 0.05))
    for _ in range(46):                                    # leaf on leaf
        t = 0.05 + 0.75 * rng.random() ** 2.0
        d = rng.uniform(0.010, 0.030)
        f = rng.uniform(1500, 5200)
        x.append(at(band(noise(d), f * 0.7, min(f * 1.7, 15000)) * env(int(d * SR), .0012, d * 0.28) * rng.uniform(0.35, 1.3) * (1 - 0.7 * t), t))
    return room(pad(*x), 0.6, 0.14, 5200)


def unveiled():
    """The wall in front of a hidden room goes: a breath of cool air out of a small space, a few leaves, and very far away the open note of the bird."""
    air = band(noise(0.9), 170, 760) * np.interp(T(0.9), [0, .16, .34, .9], [0, 1, .5, 0]) * 1.5
    hollow = moving_band(noise(0.9), 330, 659.3, 14, 0.5) * np.interp(T(0.9), [0, .20, .40, .9], [0, 1, .6, 0]) * 2.6
    leaf = [at(band(noise(0.02), 1700, 6500) * env(int(.02 * SR), .0015, .005) * v, t) for t, v in ((.02, .35), (.07, .5), (.10, .3), (.17, .42), (.26, .22), (.37, .16))]
    note = at(whistle(0.8, [(0, 659.3), (0.8, 659.3)], [(0, 0), (0.12, .20), (0.30, .16), (0.78, 0)], 0.003, 0), 0.16)
    return room(pad(air, hollow, note, *leaf), 1.9, 0.5, 3000)


def wing():
    """One beat of long soft wings."""
    d = 0.20
    return room(pad(low(noise(d), 330) * env(int(d * SR), .030, .036) * 2.2, moving_band(noise(d), 420, 1250, 1.3, 0.6) * env(int(d * SR), .036, .030) * 0.9,
                    at(high(noise(0.06), 3600) * env(int(.06 * SR), .012, .012) * 0.10, 0.03)), 0.5, 0.10)


def starter():
    """An old tube tries to come on: a small switch snaps, and the glass answers with a dry tink and a breath of current."""
    snap = band(noise(0.018), 1500, 7600) * env(int(.018 * SR), .0002, .0026) * 1.1
    glass = bell(0.22, 1864.7, CHIME, 0.030) * 0.34 + bell(0.22, 3322.4, CHIME, 0.014) * 0.16
    current = low(np.sign(np.sin(2 * np.pi * 146.83 * T(0.07))), 1500) * env(int(.07 * SR), .002, .016) * 0.34
    return room(pad(snap, at(glass, 0.002), at(current, 0.003)), 0.6, 0.16, 5200)


def tube():
    """And now it burns: the relay clicks, the current hums, and the hum opens into one warm note, a D with its fifth, in the key of the music."""
    d = 3.4
    t = T(d)
    click = pad(low(noise(0.05), 700) * env(int(.05 * SR), .0005, .010) * 1.5, band(noise(0.02), 1300, 6800) * env(int(.02 * SR), .0002, .0032) * 1.0, bell(0.16, 740, STEEL, 0.020) * 0.30)
    hum_ = low(np.tanh(3.0 * np.sin(2 * np.pi * 73.42 * t)) + 0.5 * np.sign(np.sin(2 * np.pi * 146.83 * t + 0.4)), 1150) * np.interp(t, [0, .012, .16, .50, 1.1, 1.9], [0, .55, .60, .36, .12, 0]) * 0.55
    note = np.zeros(len(t))
    for f, v, up, down in ((146.83, .50, .30, .95), (293.66, 1.0, .34, .85), (440.0, .52, .46, .80), (587.33, .30, .58, .66), (880.0, .10, .70, .50), (1174.7, .05, .74, .42)):
        for off in (-0.0016, 0.0013):                      # two that are not quite one: that is what makes it warm
            note += v * 0.5 * np.sin(2 * np.pi * f * (1 + off) * t + 7 * off * f) * np.interp(t, [0, .05, up, d], [0, .02, 1, 1]) * np.exp(-np.maximum(t - up - 0.25, 0) / down)
    note *= 1 + 0.045 * np.sin(2 * np.pi * 4.1 * t) * np.minimum(t / 0.8, 1)
    glass = at(bell(1.3, 1174.66, CHIME, 0.30) * 0.075 + bell(1.3, 1760, CHIME, 0.20) * 0.035, 0.30)
    x = pad(click, hum_, note, glass)
    x[-int(.5 * SR):] *= np.linspace(1, 0, int(.5 * SR))
    return room(x, 2.2, 0.30, 3600)


def slats():
    """The lowest slats of a shutter are touched in passing: four or five of them rattle in their rails and are still again."""
    x = [at(low(noise(0.10), 420) * env(int(.10 * SR), .004, .024) * 0.9, 0.0)]
    for k, t in enumerate((.0, .034, .061, .108, .150, .214)):
        v = (.8, 1.0, .7, .55, .36, .2)[k]
        x.append(at(pad(bell(0.16, (312, 344, 298, 356, 321, 307)[k], STEEL, 0.020) * 0.42, band(noise(0.03), 800, 4600) * env(int(.03 * SR), .0004, .006) * 0.8) * v, t))
    return room(pad(*x), 0.7, 0.18, 3600)


def indoors():
    """From the rain into a small room: the air closes round her, wood gives a little, and a lamp hums on its cord."""
    air = band(noise(0.7), 120, 620) * np.interp(T(0.7), [0, .10, .26, .7], [0, 1, .42, 0]) * 1.5
    lamp = low(np.tanh(2 * np.sin(2 * np.pi * 73.42 * T(1.2))), 900) * np.interp(T(1.2), [0, .25, .5, 1.2], [0, .12, .10, 0])
    wood = pad(at(tock(0.20, 172, 0.034) * 0.50, 0.075), at(tock(0.16, 214, 0.024) * 0.28, 0.19))
    warm = sum(v * np.sin(2 * np.pi * f * T(1.2)) for f, v in ((220.0, .10), (293.66, .08))) * np.interp(T(1.2), [0, .3, .5, 1.2], [0, 1, .7, 0])
    return room(pad(air, lamp, wood, warm), 0.8, 0.30, 2600)


SOUNDS.update(call=by_itself(31, call), dive=by_itself(32, through_leaves), unveil=by_itself(33, unveiled), wing=by_itself(34, wing),
              starter=by_itself(41, starter), tube=by_itself(42, tube), slats=by_itself(43, slats), indoors=by_itself(44, indoors))

PLATE = [(1, 1, 1, 0), (2.0, .22, .8, .4), (2.76, .34, .34, 1), (5.40, .16, .13, 2)]             # a small square plate that is struck, and an octave that makes it sing
ANVIL = [(1, 1, 1, 0), (1.007, .5, .9, .6), (2.71, .42, .45, 1), (5.15, .20, .20, 2), (8.3, .08, .10, .4)]      # a heavy body, and a clear ring over it that goes on for a while
BRIGHT = [(1, 1, 1, 0), (2.0, .30, .7, .3), (3.01, .12, .4, 1), (5.40, .10, .15, 2)]


def gold():
    """A plate of gold reaches her: a D. gold.gd plays it higher and lower."""
    click = band(noise(0.006), 3500, 9000) * env(int(.006 * SR), .0002, .0012)
    return room(pad(bell(0.60, 1174.66, PLATE, 0.125) * np.minimum(T(0.60) / 0.0012, 1), click * 0.22), 0.55, 0.14, 5200)


def tink():
    """One of them hops on the floor."""
    click = band(noise(0.010), 2500, 8000) * env(int(.010 * SR), .0002, .0020)
    return room(pad(bell(0.12, 2637, PLATE, 0.018), click * 0.7, bell(0.06, 1480, PLATE, 0.008) * 0.5), 0.35, 0.10)


def short():
    """She has too little: two plates that are damped, the second one lower."""
    one = lambda d, f, decay, top, body: pad(tock(d, f, decay), low(noise(0.03), top) * env(int(.03 * SR), .0004, body))
    return room(pad(one(0.12, 392, 0.022, 900, .005), at(one(0.14, 294, 0.028, 700, .006), 0.115)), 0.4, 0.10)


def anvil():
    """Kuri's hammer comes down on a blade, once. A D sharp enough to sit over the music."""
    body = pad(tock(0.16, 96, 0.045), low(noise(0.05), 1400) * env(int(.05 * SR), .0004, .009) * 0.9)
    click = band(noise(0.012), 3000, 9500) * env(int(.012 * SR), .0002, .0025)
    return room(pad(bell(0.85, 1174.66, ANVIL, 0.20) * 0.62, body, click * 0.6), 0.55, 0.16, 6000)


def ting():
    """What she gave away is hers again, and better. Two clear notes, the second one a fifth higher."""
    return room(pad(bell(0.5, 1760.0, BRIGHT, 0.11) * 0.55, at(bell(0.8, 2637.0, BRIGHT, 0.19) * 0.8, 0.055)), 0.55, 0.18, 7000)


SOUNDS.update(gold=by_itself(7, gold), tink=by_itself(37, tink), short=by_itself(51, short), anvil=by_itself(7, anvil), ting=by_itself(22, ting))
CLEAR = ["call", "tube"]                      # nothing is driven here: they are as pure as they are made
SOFT = {"gold": 1.0, "anvil": 1.2, "ting": 1.2}                      # and these only a little, or a clear note gets rough


# ------------------------------------------------------------------ what two of Nagi's drinks do to a gun
def aloft():
    """The air under her while her own fire holds her up: a warm stream, and cloth that beats in it. It has to sit under the shots."""
    d, f = 2.0, 0.25; t = T(d); w = lambda n, p: np.sin(2 * np.pi * n / (d - f) * t + p)
    x = band(noise(d), 190, 820, 1) * (1 + 0.22 * w(3, 0) + 0.14 * w(7, 1)) + band(noise(d), 900, 2600, 1) * 0.20 * (1 + 0.4 * w(5, 2))
    beat = np.maximum(w(19, 0.4 * np.sin(2 * np.pi * 2 / (d - f) * t)), 0) ** 3
    return loop(x + low(noise(d), 420) * beat * 1.5, f)


def curl():
    """A shot goes round a corner that is not there: a thin whistle that dips and comes up again."""
    d = 0.30; n = int(d * SR); u = T(d) / d
    f = 1500 - 620 * np.sin(np.pi * u ** 0.8) + 520 * u ** 2
    e = np.sin(np.pi * u ** 0.7) ** 1.4
    return room(pad(np.sin(2 * np.pi * np.cumsum(f) / SR) * e * 0.26, moving_band(noise(d), 2600, 1100, 2.6, 0.7)[:n] * e * 1.1), 0.4, 0.14)


SOUNDS.update(aloft=by_itself(81, aloft), curl=by_itself(82, curl))
LOOPS += ["aloft"]
SOFT.update(aloft=1.0, curl=1.0)


# ------------------------------------------------------------------ the ride. All of it is soft and far under the rest: the train is the calm room
def rolling():
    """Heavy wheels under a wooden floor. Warm and low, and it breathes a little."""
    d = 4.2; t = T(d); w = lambda n, p: np.sin(2 * np.pi * n / (d - 0.4) * t + p)      # whole waves in what remains of it when the ends meet
    x = low(low(noise(d), 105), 170) * 2.3 * (1 + 0.16 * w(3, 0) + 0.10 * w(7, 1))
    x += low(band(noise(d), 150, 460, 2), 700) * 0.86 * (1 + 0.25 * w(5, 2)) + low(band(noise(d), 600, 1300, 2), 1800) * 0.16 * (1 + 0.4 * w(4, 0.5))
    x += 0.05 * w(round(54.0 * (d - 0.4)), 0) * (1 + 0.3 * w(3, 2))
    return loop(x, 0.4)


def joint():
    """One pair of wheels goes over the gap between two rails, far below the floor. The game lets two follow each other, as fast as the train goes."""
    d = 0.24; n = int(d * SR)
    return room(pad(sweep(d, 190, 84, 0.4) * env(n, .003, .024) * 0.5, low(band(noise(d), 170, 620), 900) * env(n, .002, .020) * 5.0, bell(d, 311, STEEL, 0.017) * 0.30), 0.45, 0.14, 1500)


def roof_rain():
    """Rain on a roof of tin, heard from inside where it is warm: no hiss, only a dull drumming, and single drops in it."""
    L, f = 7.0, 0.5
    x = band(noise(L), 240, 1000, 1) * 0.42 + low(noise(L), 210) * 0.5
    for _ in range(1500):
        d = 0.022 + 0.02 * rng.random(); k = int(d * SR); i = rng.integers(0, len(x) - k)
        x[i:i + k] += (sweep(d, rng.uniform(260, 760), rng.uniform(190, 400)) * 0.8 + low(noise(d), 1200)[:k] * 0.7) * env(k, .0012, .006) * rng.uniform(0.10, 0.75) ** 2 * 3.0
    return loop(low(x, 1900), f)


def brakes():
    """Long and low: the blocks lie against the wheels, the steel sings a little, lower and lower."""
    d = 1.95; t = T(d); u = t / d
    e = np.interp(u, [0, .22, .75, .97, 1], [0, .85, 1, .5, 0]) ** 1.2
    f = 236 * (1 - 0.42 * u ** 1.5); p = 2 * np.pi * np.cumsum(f * (1 + 0.004 * np.sin(2 * np.pi * 5.1 * t))) / SR
    x = (np.sin(p) + 0.42 * np.sin(2.02 * p + 1) + 0.12 * np.sin(3.98 * p)) * 0.16 * (0.7 + 0.3 * low(noise(d), 24) / 0.03).clip(0, 1.4)
    rub = band(noise(d), 170, 900, 1) * (1 + 0.45 * np.sin(2 * np.pi * np.cumsum(23 * (1 - 0.8 * u)) / SR))
    return room((x + rub * 0.62 + low(noise(d), 130) * 1.4) * e, 0.7, 0.16, 1800)


def halt():
    """It stands: the couplings close up, and the air goes out of the brakes."""
    d = 0.95; n = int(d * SR)
    air = moving_band(noise(d), 1900, 700, 0.9, 0.7) * np.interp(T(d), [0, .05, .16, .55, .95], [0, .25, 1, .22, 0])
    return room(pad(sweep(0.3, 112, 48, 0.4) * env(int(.3 * SR), .003, .05) * 0.9, low(noise(0.2), 480) * env(int(.2 * SR), .003, .028) * 1.7, bell(0.3, 277, STEEL, 0.030) * 0.16, at(low(air, 2400) * 1.0, 0.05)), 0.7, 0.18, 1900)


def door():
    """The bolt, a breath of air, two leaves that roll apart, and the soft end of their way."""
    d = 0.46; n = int(d * SR)
    roll = low(noise(d), 520) * (1 + 0.5 * np.sin(2 * np.pi * 31 * T(d))) * np.interp(T(d), [0, .06, .30, .42, .46], [0, 1, .8, .3, 0])
    air = band(noise(d), 700, 3000, 1) * np.interp(T(d), [0, .03, .14, .46], [0, 1, .35, 0])
    return room(pad(tock(0.09, 415, 0.010) * 0.7, bell(0.14, 640, STEEL, 0.016) * 0.12, at(roll * 1.5 + air * 0.42, 0.045),
                    at(pad(low(noise(0.12), 330) * env(int(.12 * SR), .002, .024) * 2.1, tock(0.10, 262, 0.014) * 0.5), 0.42)), 0.6, 0.16, 2600)


SOUNDS.update(rolling=by_itself(61, rolling), joint=by_itself(62, joint), roof_rain=by_itself(63, roof_rain), brakes=by_itself(64, brakes), halt=by_itself(65, halt), door=by_itself(66, door))
LOOPS += ["rolling", "roof_rain"]
SOFT.update(rolling=1.0, roof_rain=1.0, brakes=1.0, halt=1.1, door=1.2)


# ------------------------------------------------------------------ those who live in it. One hears them from nearby, and only softly
def hearth():
    """The fire in Kuri's hearth: a slow flutter, and a crack of wood now and then."""
    d, f = 6.4, 0.4; t = T(d); w = lambda n, p: np.sin(2 * np.pi * n / (d - f) * t + p)
    x = low(noise(d), 190) * 2.4 * (1 + 0.30 * w(9, 0) + 0.22 * w(23, 1) + 0.14 * w(41, 2)) + band(noise(d), 260, 900, 1) * 0.13 * (1 + 0.5 * w(13, 1))
    x = loop(x, f)
    for _ in range(46):                                           # small ones, and a few that are heard
        big = rng.random() ** 3; k = 0.012 + 0.03 * big; n = int(k * SR); i = rng.integers(0, len(x) - n)
        x[i:i + n] += band(noise(k), 700, 3600 - 1400 * big)[:n] * env(n, .0004, .0020 + .007 * big) * (0.35 + 1.25 * big)
    return x


def small_engine():
    """The engine Momo looks after: it is small and in good order. Two soft beats to a turn, a valve between them, and warm iron that hums."""
    turn, turns = 1.2, 4
    d = turn * turns; t = T(d); w = lambda hz: np.sin(2 * np.pi * round(hz * d) / d * t)
    x = 0.10 * w(73.4) + 0.05 * w(110.2) + 0.022 * w(220.1)
    def put(y, s):
        i = (int(s * SR) + np.arange(len(y))) % len(x)
        np.add.at(x, i, y)
    for k in range(turns):
        for part, hard in ((0.0, 1.0), (0.5, 0.7)):
            s = (k + part) * turn
            put((sweep(0.22, 92, 54, 0.4) * env(int(.22 * SR), .008, .045) * 0.95 + low(noise(0.22), 520) * env(int(.22 * SR), .005, .026) * 1.7) * hard, s)
            put(bell(0.10, 523 if part else 494, STEEL, 0.016) * 0.13 * hard, s + 0.02)
        n = int(.34 * SR)
        put(low(band(noise(0.34), 500, 2600, 1), 2600) * np.interp(np.arange(n) / n, [0, .25, 1], [0, 1, 0]) * 0.36, (k + 0.22) * turn)
    return x


def glasses():
    """Two of Nagi's glasses touch. Thin, high and short."""
    g = [(1, 1, 1, 0), (2.32, .5, .6, 1), (4.25, .22, .3, 2), (6.63, .08, .2, .5)]
    return room(pad(bell(0.34, 2489, g, 0.060), at(bell(0.30, 2960, g, 0.045) * 0.55, 0.034), band(noise(0.004), 4000, 9000) * env(int(.004 * SR), .0002, .0008) * 0.15), 0.45, 0.12, 6500)


def tap():
    """Kuri tries his anvil with the small hammer: the same note as when he works, and hardly any weight behind it."""
    return room(pad(bell(0.75, 1174.66, ANVIL, 0.17) * 0.6, tock(0.05, 210, 0.012) * 0.35, band(noise(0.006), 2500, 7000) * env(int(.006 * SR), .0002, .0014) * 0.25), 0.55, 0.16, 5200)


def iron():
    """Knuckles of iron on a boiler that has water in it."""
    return room(pad(bell(0.42, 196, [(1, 1, 1, 0), (1.52, .6, .7, 1), (2.31, .45, .5, 2), (3.7, .22, .3, .5), (6.1, .10, .15, 1)], 0.075), tock(0.04, 880, 0.006) * 0.35, low(noise(0.05), 700) * env(int(.05 * SR), .0004, .009) * 0.9), 0.6, 0.2, 2400)


def servo():
    """An iron hand opens: a small motor that is well oiled, and the soft stop at its end."""
    d = 0.26; t = T(d); u = t / d
    p = 2 * np.pi * np.cumsum(330 + 210 * np.sin(np.pi * u) ** 0.8) / SR
    x = (np.sin(p) + 0.30 * np.sin(2 * p + 1) + 0.10 * np.sin(5 * p)) * np.interp(u, [0, .12, .8, 1], [0, 1, .7, 0]) * 0.5
    return room(pad(low(x, 1500), at(pad(tock(0.05, 520, 0.007) * 0.5, low(noise(0.04), 600) * env(int(.04 * SR), .0005, .008)), 0.25)), 0.4, 0.12, 2200)


SOUNDS.update(hearth=by_itself(71, hearth), engine=by_itself(72, small_engine), glasses=by_itself(73, glasses), tap=by_itself(74, tap), iron=by_itself(75, iron), servo=by_itself(76, servo))
LOOPS += ["hearth", "engine"]
SOFT.update(hearth=1.0, engine=1.0, glasses=1.0, tap=1.0, iron=1.0, servo=1.0)


# ---------------------------------------------------------------- what Nagi pours (bar.gd)
def clink():
    """A fingernail against the rim of a full glass: one clear, soft note."""
    g = [(1, 1, 1, 0), (2.41, .34, .55, 1), (4.52, .10, .3, 2)]
    return room(pad(bell(0.42, 1976, g, 0.075) * 0.8, low(tock(0.02, 1500, 0.002), 5200) * 0.16), 0.5, 0.12, 5200)


def glass_up():
    """A glass leaves a tray: its foot lets go of the metal, it rings a little, and what is in it swings once from side to side."""
    foot = pad(tock(0.05, 640, 0.006) * 0.55, band(noise(0.05), 1400, 5200) * env(int(.05 * SR), .003, .010) * 0.35)
    ring = bell(0.50, 1661, [(1, 1, 1, 0), (2.32, .42, .6, 1), (4.25, .16, .3, 2)], 0.085) * 0.55
    slosh = lambda f, d: low(moving_band(noise(d), f, f * 1.9, 3.0), 2200) * np.sin(np.pi * np.arange(int(d * SR)) / int(d * SR)) ** 1.5
    return room(pad(foot, at(ring, 0.012), at(slosh(420, 0.11) * 0.8, 0.06), at(slosh(520, 0.13) * 0.55, 0.19), at(sweep(0.05, 420, 900) * env(int(.05 * SR), .004, .014) * 0.16, 0.13)), 0.5, 0.13, 4200)


def swallow():
    """She drinks it: two swallows, and then she breathes out, content. No voice in it."""
    def gulp(f, loud):
        d = 0.115
        t = T(d)
        tone = np.sin(2 * np.pi * np.cumsum(f * (0.62 + 0.75 * (t / d) ** 1.6)) / SR) * env(len(t), 0.010, 0.030)
        return pad(tone, 0.45 * np.sin(2 * np.pi * np.cumsum(f * 2.1 * (0.62 + 0.75 * (t / d) ** 1.6)) / SR) * env(len(t), 0.012, 0.020),
                   low(noise(d), 700) * env(len(t), 0.004, 0.016) * 0.9, at(band(noise(0.012), 900, 2600) * env(int(.012 * SR), .0008, .003) * 0.22, 0.062)) * loud
    d = 0.62
    u = T(d) / d
    breath = (moving_band(noise(d), 1500, 760, 1.3) + 0.5 * moving_band(noise(d), 3100, 2100, 2.0)) * np.minimum(u / 0.16, 1) ** 1.4 * (1 - u) ** 1.7
    return room(pad(gulp(255, 1.0), at(gulp(225, 0.85), 0.175), at(breath * 1.25, 0.40)), 0.45, 0.10, 3000)


SOUNDS.update(clink=by_itself(131, clink), glass_up=by_itself(132, glass_up), swallow=by_itself(133, swallow))
SOFT.update(clink=1.0, glass_up=1.0, swallow=1.0)


# ---- four of Nagi's drinks: what they do to a jump and to a roll
def whirl():
    """A blade that goes round her twice: each time it comes past the ear it is slower, lower and further away. Under it the air that is torn along."""
    out = []
    for t, d, f, v in ((0.0, 0.13, 5200, 1.0), (0.085, 0.17, 3600, .62), (0.20, 0.24, 2300, .34)):
        n = int(d * SR)
        out.append(at(moving_band(noise(d), f * 0.30, f, 1.5, 0.5) * np.sin(np.pi * (np.arange(n) / n) ** 0.7) ** 1.6 * v * 1.7, t))
    return room(pad(*out, low(noise(0.30), 300) * env(int(.30 * SR), .03, .09) * 1.4, at(bell(0.34, 1870, STEEL, 0.09) * 0.07, 0.03)), 0.5, 0.14)


def hop():
    """One more jump: a bubble that comes up and bursts, and two small glass tones, the second one higher. It has to be heard through a blow."""
    d = 0.055
    pop = sweep(d, 330, 1180, 1.6) * env(int(d * SR), .004, .020)
    return room(pad(pop * 1.0, at(pop * 0.35, 0.034), at(bell(0.30, 1174.66, CHIME, 0.045) * 0.42, 0.012), at(bell(0.42, 1760.0, CHIME, 0.070) * 0.50, 0.062),
                    band(noise(0.010), 2500, 8000) * env(int(.010 * SR), .0002, .002) * 0.5), 0.4, 0.14, 5200)


def springs():
    """Both feet against a wall, and off it: the stamp, a little grit, and right after it the air she shoots into."""
    stamp = pad(low(noise(0.10), 420) * env(int(.10 * SR), .0008, .020) * 3.0, sweep(0.13, 150, 52, 0.5) * env(int(.13 * SR), .001, .035) * 1.5, tock(0.05, 410, 0.008) * 0.5)
    grit = band(noise(0.09), 1500, 6000) * env(int(.09 * SR), .002, .022) * 0.5
    n = int(0.24 * SR)
    air = moving_band(noise(0.24), 700, 4300, 1.6, 0.7) * np.sin(np.pi * (np.arange(n) / n) ** 0.55) ** 1.8 * 1.5
    return room(pad(stamp, grit, at(air, 0.030)), 0.5, 0.14)


def featherlight():
    """A jump that nothing can hit: a breath drawn in, and a high tone that is hardly there."""
    n = int(0.26 * SR)
    air = moving_band(noise(0.26), 1500, 5600, 2.4, 0.8) * np.sin(np.pi * (np.arange(n) / n) ** 0.8) ** 2
    return room(pad(air * 0.9, at(bell(0.5, 1567.98, CHIME, 0.10) * 0.20, 0.02), at(bell(0.5, 2349.3, CHIME, 0.09) * 0.13, 0.07)), 0.7, 0.2, 6000)


SOUNDS.update(whirl=by_itself(101, whirl), hop=by_itself(102, hop), springs=by_itself(103, springs), featherlight=by_itself(104, featherlight))
SOFT.update(hop=1.0, featherlight=1.0)


# ------------------------------------------------------------------ three of Nagi's drinks: No Spill, Express, Hot Sake
GLASS = [(1, 1, 1, 0), (2.32, .5, .6, 1), (4.25, .22, .3, 2), (6.63, .08, .2, .5)]


def nospill():
    """The sword comes up out of the roll with all that was in the swing: air drawn in, and the rim of a full glass that sings when it stands still."""
    d = 0.085; u = T(d) / d
    drawn = moving_band(noise(d), 700, 5200, 2.0, 1.6) * u ** 1.8 * 1.5
    rim = pad(bell(0.42, 1661, GLASS, 0.085) * 0.62, bell(0.36, 2489, GLASS, 0.060) * 0.30)
    return room(pad(drawn, at(rim, 0.045), at(bell(0.20, 830, STEEL, 0.030) * 0.22, 0.045)), 0.5, 0.14, 6000)


def express():
    """A train goes by a hand's breadth away: the air ahead of it, one clean cut in the middle, and all of it is lower once it is past."""
    d = 0.30; t = T(d); u = t / d
    air = moving_band(noise(d), 4600, 620, 1.5, 0.45) * np.minimum(u / 0.10, 1) * np.exp(-np.maximum(t - 0.03, 0) / 0.060) * 1.7
    blade = sum(v * np.sin(2 * np.pi * np.cumsum(f * (1.0 - 0.16 * np.minimum(u / 0.45, 1))) / SR + f) for f, v in ((1760, .5), (2637, .34), (4186, .16))) * env(len(t), 0.002, 0.055) * 0.42
    body = sweep(0.20, 150, 52, 0.4) * env(int(0.20 * SR), 0.002, 0.045) * 1.1
    edge = high(noise(0.03), 3200) * env(int(0.03 * SR), 0.0004, 0.006) * 0.8
    return room(pad(air, blade, body, edge), 0.45, 0.14, 4200)


def sake():
    """It goes down, it burns, and then it glows: one breath drawn in, a small flame that catches, and the warmth after it."""
    d = 0.60; t = T(d); u = t / d
    breath = moving_band(noise(0.16), 900, 2600, 1.6, 1.0) * np.sin(np.pi * T(0.16) / 0.16) ** 1.5 * 0.55
    n = noise(d)
    catches = (low(n, 900) * 1.7 + band(n, 1200, 4200) * 0.35) * (1 + 0.35 * np.sin(2 * np.pi * 23 * t + 3 * u)) * np.minimum(u / 0.12, 1) ** 1.5 * np.exp(-np.maximum(t - 0.08, 0) / 0.11)
    glow = sum(v * np.sin(2 * np.pi * f * t + f) for f, v in ((196.0, .5), (293.7, .36), (392.0, .22), (587.3, .10))) * np.minimum(u / 0.25, 1) * np.exp(-np.maximum(t - 0.15, 0) / 0.13) * 0.55
    return room(pad(breath, at(pad(catches, glow), 0.09)), 0.6, 0.18, 2800)


SOUNDS.update(nospill=by_itself(81, nospill), express=by_itself(82, express), sake=by_itself(83, sake))
SOFT.update(nospill=1.0, express=1.2, sake=1.1)


# ------------------------------------------------------------------ three of Nagi's drinks that move the others
def cheers():
    """His Round: two full glasses are knocked together, and a blow goes on past them."""
    g = [(1, 1, 1, 0), (2.32, .5, .6, 1), (4.25, .22, .3, 2), (6.63, .08, .2, .5)]
    air = moving_band(noise(0.22), 2600, 700, 1.6, 0.6)
    return room(pad(bell(0.42, 1661, g, 0.085), at(bell(0.36, 2217, g, 0.065) * 0.7, 0.026), tock(0.05, 640, 0.008) * 0.5, air * np.sin(np.pi * T(0.22) / 0.22) ** 2 * 0.55), 0.5, 0.14, 6500)


def hauled():
    """Drinks on Me: the air is drawn in, and soles scrape after it until they stand."""
    d = 0.42; n = int(d * SR); u = np.arange(n) / n
    air = moving_band(noise(d), 320, 1500, 1.4, 1.6) * u ** 1.6 * np.minimum((1 - u) / 0.12, 1) * 1.5
    grit = 0.55 + 0.45 * np.abs(low(noise(d), 60) / 0.05).clip(0, 1)
    soles = band(noise(d), 900, 4200) * grit * np.interp(u, [0, .15, .7, .92, 1], [0, .5, .8, .25, 0]) * 0.42
    return room(pad(air, soles, at(low(noise(0.09), 420) * env(int(.09 * SR), .001, .016) * 1.6, 0.36)), 0.4, 0.12, 3200)


def swapped():
    """Swap Seats: two of them go past each other, one up and one down, and both are there."""
    d = 0.20; w = np.sin(np.pi * (T(d) / d) ** 0.7) ** 2
    past = moving_band(noise(d), 700, 3900, 2.0) * w + moving_band(noise(d), 3300, 520, 2.0) * w * 0.9
    there = sweep(0.09, 420, 980, 0.6) * env(int(.09 * SR), .002, .020) * 0.55
    return room(pad(past * 1.3, at(there, 0.13), at(sweep(0.10, 620, 250, 0.6) * env(int(.10 * SR), .002, .024) * 0.5, 0.17)), 0.4, 0.13, 5200)


SOUNDS.update(cheers=by_itself(81, cheers), hauled=by_itself(82, hauled), swapped=by_itself(83, swapped))
SOFT.update(cheers=1.0, hauled=1.2, swapped=1.2)


# ------------------------------------------------------------------ two of Nagi's drinks
def chaser():
    """A small glass is put down on brass, and it rings: now."""
    g = [(1, 1, 1, 0), (2.32, .45, .5, 1), (4.25, .16, .25, 2)]
    x = pad(tock(0.05, 940, 0.006) * 0.55, at(bell(0.40, 1864.66, g, 0.085), 0.006), at(bell(0.40, 2793.83, g, 0.060) * 0.35, 0.030))
    return room(x, 0.4, 0.10, 7000)


def shadow():
    """A cut that has already been made once: only the air of it, from far off, and one breath of a glass behind it."""
    d = 0.30; t = T(d)
    x = moving_band(noise(d), 900, 2600, 1.1, 0.7) * np.sin(np.pi * np.minimum(t / d, 1) ** 0.6) ** 2
    y = bell(d, 1396.91, [(1, 1, 1, 0), (2.0, .3, .6, 1)], 0.09) * np.minimum(t / 0.05, 1) * 0.10
    return room(pad(x, at(y, 0.04)), 0.7, 0.45, 2600)


SOUNDS.update(chaser=by_itself(91, chaser), shadow=by_itself(92, shadow))
SOFT.update(chaser=1.0, shadow=1.0)


# ---------------------------------------------------------------- sols, and what Momo builds for them (sols.gd, boiler.gd)
HALO = [(1, 1, 1, 0), (2.0, .42, .8, .4), (3.0, .13, .5, 1), (1.004, .55, 1, 2)]                  # a rim of glass that is stroked: no knock, two notes so close together that they breathe


def halo(d, f, comes, stays):
    """One note of light: it swells where a plate of gold clicks."""
    n = int(d * SR)
    air = moving_band(noise(d), f * 2.2, f * 5.0, 3.0)[:n]
    return bell(d, f, HALO, stays) * np.minimum(T(d) / comes, 1) ** 1.3 + air * env(n, comes, stays * 0.45) * 0.30


def sol():
    """A sol reaches her: a D. sols.gd plays it higher and higher."""
    return room(halo(0.55, 587.33, 0.022, 0.12), 0.7, 0.22, 4800)


def sols():
    """The last one of many: they are all with her."""
    return room(pad(halo(1.1, 587.33, 0.030, 0.26) * 0.7, at(halo(1.0, 880.0, 0.030, 0.24) * 0.6, 0.05), at(halo(1.0, 1318.5, 0.035, 0.24) * 0.42, 0.10)), 0.9, 0.24, 4800)


def sols_gone():
    """She has lost them. They rise out of her in one breath, and the notes sink and go dark, one after the other."""
    d = 1.5; n = int(d * SR); u = T(d) / d
    breath = moving_band(noise(d), 1900, 380, 1.3, 0.7)[:n] * np.interp(u, [0, .05, .3, 1], [0, 1, .5, 0]) ** 1.4 * 1.1
    down = [(880.0, 0.02, .55), (698.46, 0.17, .52), (587.33, 0.34, .50), (440.0, 0.54, .46), (293.66, 0.80, .44)]
    return room(pad(breath, *[at(halo(0.8, f, 0.030, 0.17) * v, t) for f, t, v in down]), 1.0, 0.26, 3200)


def paper():
    """A roll of stiff paper is taken up: it rustles, and it is tight enough to knock once."""
    d = 0.24; n = int(d * SR)
    grain = np.repeat(rng.random(int(d * 210) + 1) ** 2.6, SR // 210 + 1)[:n]
    x = band(noise(d), 1500, 7600, 1) * low(grain, 500) * np.interp(T(d) / d, [0, .10, .5, 1], [0, 1, .6, 0])
    return room(pad(x * 2.2, at(pad(tock(0.05, 410, 0.008) * 0.30, low(noise(0.03), 1200) * env(int(.03 * SR), .0004, .006) * 0.35), 0.045)), 0.35, 0.10, 4200)


def pour():
    """Sols run into a jar: small notes of glass that climb, closer and closer, over a stream that rises with them."""
    d = 0.74; n = int(d * SR); u = T(d) / d
    stream = moving_band(noise(d), 520, 1900, 2.4)[:n] * np.interp(u, [0, .12, .75, 1], [0, 1, .9, 0]) * 0.75
    steps = [0, 3, 5, 7, 10, 12, 15, 17, 19, 22, 24]
    notes = [at(pad(halo(0.30, 587.33 * 2 ** (s / 12), 0.006, 0.05) * 0.40, bell(0.16, 1174.66 * 2 ** (s / 12), PLATE, 0.022) * 0.13), 0.05 + 0.56 * (i / 10) ** 0.88) for i, s in enumerate(steps)]
    return room(pad(stream, *notes), 0.6, 0.18, 5200)


def jar_full():
    """The jar is full and the thing is hers for good: iron shuts on glass, deep below something heavy comes to rest, and a chord opens over it."""
    shut = pad(tock(0.10, 178, 0.026) * 0.9, bell(0.5, 392, [(1, 1, 1, 0), (1.52, .5, .7, 1), (2.31, .4, .5, 2), (3.7, .2, .3, .5)], 0.07) * 0.34, band(noise(0.014), 1800, 6800) * env(int(.014 * SR), .0003, .003) * 0.45)
    low_ = sweep(0.75, 96, 58, 0.5) * env(int(.75 * SR), .006, .19) * 1.15
    d = 2.1; t = T(d)
    chord = sum(v * (np.sin(2 * np.pi * f * t) + 0.5 * np.sin(2 * np.pi * f * 1.003 * t + 1) + 0.22 * np.sin(4 * np.pi * f * t)) for f, v in ((293.66, .30), (440.0, .26), (587.33, .24), (880.0, .15), (1318.5, .08)))
    chord = chord * np.minimum(t / 0.09, 1) ** 1.2 * np.exp(-np.maximum(t - 0.09, 0) / 0.55) * 0.62
    ring = [at(bell(1.1, f, CHIME, 0.24) * v, s) for f, s, v in ((1174.66, 0.10, .20), (1760.0, 0.19, .18), (2349.3, 0.28, .13))]
    return room(pad(shut, low_, at(chord, 0.05), *ring), 1.4, 0.24, 5200)


def blaze():
    """It falls into Momo's fire: a soft push of air, and the iron round it hums for a moment."""
    d = 1.05; n = int(d * SR); u = T(d) / d
    push = low(noise(d), 330) * np.interp(u, [0, .06, .25, 1], [0, 1, .45, 0]) ** 1.3 * 2.6 + moving_band(noise(d), 380, 1500, 1.1, 0.5)[:n] * np.interp(u, [0, .10, .32, 1], [0, 1, .3, 0]) ** 1.5 * 1.1
    warm = (np.sin(2 * np.pi * 146.83 * T(d)) + 0.5 * np.sin(2 * np.pi * 220.0 * T(d) + 1)) * np.sin(np.pi * u) ** 1.6 * 0.20
    crack = [at(band(noise(0.02), 900, 3800) * env(int(.02 * SR), .0004, .004) * v, s) for s, v in ((0.07, .5), (0.13, .28), (0.24, .34), (0.41, .16))]
    return room(pad(push, warm, *crack), 0.7, 0.18, 2600)


SOUNDS.update(sol=by_itself(141, sol), sols=by_itself(142, sols), sols_gone=by_itself(143, sols_gone), paper=by_itself(144, paper), pour=by_itself(145, pour), jar_full=by_itself(146, jar_full),
              blaze=by_itself(147, blaze))
SOFT.update(sol=1.0, sols=1.0, sols_gone=1.1, paper=1.1, pour=1.0, jar_full=1.1, blaze=1.1)


def pluck(f, d, bright=0.5):
    """Karplus-Strong string, damped: a dry thumb-piano colour."""
    n = int(SR / f)
    buf = low(rng.uniform(-1, 1, n * 4), 1200 + 5200 * bright)[-n:]
    out = np.zeros(int(d * SR))
    for i in range(0, len(out), n):
        m = min(n, len(out) - i)
        out[i:i + m] = buf[:m]
        buf = 0.4985 * (buf + np.roll(buf, 1)) * 0.994
    return out * np.minimum(np.arange(len(out)) / 60, 1)


def rain():
    """Steady rain on stone and tin, with single drops near by. The ends meet, so it loops without a seam."""
    L = 14.0
    n = int(L * SR)
    out = np.zeros((n, 2))
    fade = int(1.5 * SR)
    for ch in range(2):
        x = noise(L + 1.5)
        y = band(x, 900, 9000, 1) * 0.55 + band(x, 250, 1100, 1) * 0.35 + low(noise(L + 1.5), 160) * 0.8
        slow = np.interp(np.arange(len(y)), np.linspace(0, len(y), 24), 0.88 + 0.24 * rng.random(24))
        y = y * slow
        y[:fade] = y[:fade] * np.sqrt(np.linspace(0, 1, fade)) + y[n:n + fade] * np.sqrt(np.linspace(1, 0, fade))
        out[:, ch] = y[:n] * 0.10
    for _ in range(520):                          # drops close to the ear
        d = 0.012 + 0.03 * rng.random()
        f = rng.uniform(1300, 5200)
        x = sweep(d, f, f * rng.uniform(1.1, 1.6)) * env(int(d * SR), 0.0008, d * 0.22) * rng.uniform(0.02, 0.13)
        i, pan = rng.integers(0, n), rng.random()
        idx = (i + np.arange(len(x))) % n
        out[idx, 0] += x * np.sqrt(1 - pan)
        out[idx, 1] += x * np.sqrt(pan)
    return out / np.max(np.abs(out)) * 0.6


def save_ogg(name, m):
    with sf.SoundFile(f"{OUT}/{name}.ogg", "w", SR, 2, format="OGG", subtype="VORBIS") as f:
        for i in range(0, len(m), 8192):          # libsndfile crashes on one long Vorbis write
            f.write(m[i:i + 8192])
    print(f"{name}: {len(m) / SR:.1f}s, {os.path.getsize(f'{OUT}/{name}.ogg') // 1024} KB, peak {np.max(np.abs(m)):.2f}")


def music():
    """A slow bed: low drone, a clock that is slightly tired, a few plucked notes in D dorian. Loops cleanly."""
    beat = 60 / 72
    bars, L = 16, 60 / 72 * 4 * 16
    n = int(L * SR)
    mix = np.zeros((n, 2))

    def put(x, t, g=1.0, pan=0.0):
        i = int(t * SR) % n
        idx = (i + np.arange(len(x))) % n        # tails wrap round so the loop has no seam
        np.add.at(mix[:, 0], idx, x * g * np.sqrt((1 - pan) / 2))
        np.add.at(mix[:, 1], idx, x * g * np.sqrt((1 + pan) / 2))

    N = lambda s: 146.83 * 2 ** (s / 12)          # D3
    chords = [(-12, 0, 7, 10, 14), (-12, 0, 7, 9, 14), (-16, -4, 3, 8, 12), (-14, -2, 5, 9, 14)]
    for k in range(8):
        c = chords[k % 4]
        d = beat * 8 + 3.0
        t = T(d)
        e = np.sin(np.pi * np.clip(t / d, 0, 1)) ** 0.8
        x = np.zeros((len(t), 2))
        for q, s in enumerate(c):
            for det in (-0.35, 0.0, 0.4):
                f = N(s) * (1 + det * 0.004)
                ph = rng.uniform(0, 6)
                y = np.sin(2 * np.pi * f * t + ph) + 0.35 * np.sin(4 * np.pi * f * t + ph) + 0.14 * np.sin(6 * np.pi * f * t)
                y *= (0.75 + 0.25 * np.sin(2 * np.pi * (0.07 + 0.03 * q) * t + ph))
                x[:, 0] += y * (0.5 + 0.3 * det)
                x[:, 1] += y * (0.5 - 0.3 * det)
        for ch, pan in ((0, -1), (1, 1)):
            put(x[:, ch] * e * 0.020, k * beat * 8, 1.4, pan * 0.999)
    for b in range(bars * 4):                     # the clock
        j = rng.uniform(-0.006, 0.006)
        a = band(noise(0.05), 2300, 6800) * env(int(.05 * SR), .0004, .004)
        w = bell(0.12, 1180 if b % 2 else 1480, STEEL, 0.012)
        put(room(pad(a * 0.5, w * 0.12), 0.7, 0.3), b * beat + j, 0.085 if b % 4 else 0.14, 0.25 if b % 2 else -0.25)
    tune = [(0, 14), (1.5, 12), (3, 9), (4, 7), (6.5, 5), (8, 7), (12, 0), (16, 14), (17.5, 17), (19, 16), (20, 12), (22.5, 9), (24, 10), (28, 5),
            (32, 19), (33.5, 17), (35, 14), (36, 12), (38, 9), (40, 7), (43, 9), (44, 12), (48, 14), (50, 10), (52, 9), (54, 5), (56, 7), (60, 2)]
    for t, s in tune:
        x = room(pluck(N(s + 12), 2.4, 0.35), 2.2, 0.55, 2600)
        put(x, t * beat, 0.16, 0.3 * np.sin(t))
        put(x, t * beat + beat * 0.75, 0.045, -0.5 * np.sin(t))
    wind = band(noise(L), 180, 900)
    wind = wind * (0.5 + 0.5 * np.sin(2 * np.pi * np.arange(n) / n * 3 - 1)) ** 2
    mix += np.stack([wind, np.roll(wind, 900)], 1) * 0.020
    return np.tanh(mix / np.max(np.abs(mix)) * 1.3) * 0.72


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    want = sys.argv[1:]
    for k, f in SOUNDS.items():
        name = k.rstrip("_")
        if want and name not in want:
            continue
        x = np.asarray(f())
        if name not in CLEAR:
            x = np.tanh(x / np.max(np.abs(x)) * SOFT.get(name, 1.6))
        x = x / np.max(np.abs(x)) * 0.89
        if name not in LOOPS:
            tail = int(0.02 * SR)
            x[-tail:] *= np.linspace(1, 0, tail)
        sf.write(f"{OUT}/{name}.wav", x, SR, subtype="PCM_16")
        print(f"{name}: {len(x) / SR:.2f}s")
    if not want or "rain" in want:
        save_ogg("rain", rain())
    if not want or "music" in want:
        save_ogg("music", music())
