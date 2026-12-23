"""Draws the game's icon, the station clock stopped at ten past five:   python3 art/icon.py"""
import math
import os

from PIL import Image, ImageDraw

INK, TEAL, SHADE, CREAM, RED = "#12201d", "#74a897", "#5a8b7c", "#f6ecd6", "#b9433a"
N, K = 256, 8                                              # its size in pixels, and how much bigger it is drawn first
im = Image.new("RGBA", (N * K, N * K), (0, 0, 0, 0))
d = ImageDraw.Draw(im)
mid = N * K / 2


def disc(r, col, x=0.0, y=0.0):
    d.ellipse([mid + (x - r) * K, mid + (y - r) * K, mid + (x + r) * K, mid + (y + r) * K], fill=col)


def bar(turn, a, b, wide, col):
    """A bar pointing at a time on the face. turn: 0 is twelve o'clock, 1 is all the way round."""
    u = (math.sin(turn * math.tau), -math.cos(turn * math.tau))
    n = (-u[1], u[0])
    d.polygon([(mid + (u[0] * r + n[0] * s * wide / 2) * K, mid + (u[1] * r + n[1] * s * wide / 2) * K) for r, s in ((a, -1), (b, -1), (b, 1), (a, 1))], fill=col)


disc(127, INK)
disc(121, TEAL)
for i in range(24):
    bar((i + 0.5) / 24, 98, 121, 2.2, SHADE)
for i in range(12):
    a = (i + 0.5) / 12 * math.tau
    disc(3.6, INK, math.sin(a) * 109, -math.cos(a) * 109)
    disc(1.8, TEAL, math.sin(a) * 109, -math.cos(a) * 109)
disc(98, INK)
disc(92, CREAM)
for i in range(60):
    if i % 5:
        bar(i / 60, 80, 86, 2.2, INK)
for i in range(12):
    bar(i / 12, 64, 86, 9, INK)
hour, minute = 5 + 10 / 60, 10 / 60
bar(hour / 12, -16, 50, 15, INK)
bar(minute, -18, 78, 10, INK)
bar(0.617, -22, 82, 4, RED)
disc(9, RED)
im.resize((N, N), Image.LANCZOS).save(os.path.join(os.path.dirname(__file__), "..", "game", "icon.png"))
