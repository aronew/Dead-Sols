"""Draws the tall rooms that check.js sends here as plain pictures, with rows and columns to count by."""
import json
import os
import sys

from PIL import Image, ImageDraw, ImageFont

K = 16                                                      # pixels for one cell
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
f = (lambda n: ImageFont.truetype(FONT, n)) if os.path.exists(FONT) else (lambda n: ImageFont.load_default(n))
BACK = {"o": "#dfe9ea", "f": "#c6d0d4", "i": "#e6d9bf", "b": "#77838c"}
WHO = {"riot": ("R", "#b3483f"), "press": ("P", "#8a3d7a"), "archer": ("A", "#3f7a4d"), "wire": ("W", "#a8672f"), "tech": ("T", "#355f8f"), "drone": ("D", "#111111"), "orb": ("O", "#111111"), "spare": ("S", "#7a5b2f"), "runner": ("U", "#d9402f"), "bailiff": ("B", "#5b6b78"), "thug": ("K", "#8c3a2a"), "after": ("F", "#4a5490"), "cantor": ("C", "#c0563f"), "ronin": ("N", "#76424a"), "duelist": ("L", "#9a7a2c"), "rack": ("H", "#954c45"), "marshal": ("M", "#46435f"), "clerk": ("J", "#c9a56a"), "porter": ("G", "#8a7a55"), "widow": ("V", "#6f5a3c"), "ferryman": ("Y", "#b98d57"), "keeper": ("E", "#7f7a45")}
AIR = ("drone", "orb", "cantor")


def draw(s, to=None):
    w, h, L, T = s["w"], s["h"], 34, 44
    im = Image.new("RGB", (L + w * K + 12, T + h * K + 24), "#ffffff")
    d = ImageDraw.Draw(im)
    X, Y = (lambda x: L + x * K), (lambda y: T + y * K)
    box = lambda x0, y0, x1, y1, c: d.rectangle((X(x0), Y(y0), X(x1) - 1, Y(y1) - 1), fill=c)
    g, z = s["grid"], s["zone"]
    for y in range(h):
        for x in range(w):
            box(x, y, x + 1, y + 1, BACK[z[y][x]])
    for x in range(0, w + 1, 5):
        d.line((X(x), Y(0), X(x), Y(h)), fill="#c3ccce" if x % 10 else "#a9b5b8")
    for y in range(0, h + 1, 5):
        d.line((X(0), Y(y), X(w), Y(y)), fill="#c3ccce" if y % 10 else "#a9b5b8")
    for a, b, y in s["water"]:
        d.rectangle((X(a), Y(y) - 5, X(b + 1) - 1, Y(y)), fill="#4f93c4")
    for y in range(h):
        for x in range(w):
            c = g[y][x]
            if c == "#":
                box(x, y, x + 1, y + 1, "#59636a")
                if y and g[y - 1][x] not in "#><":
                    d.line((X(x), Y(y), X(x + 1) - 1, Y(y)), fill="#ffffff", width=3)
            elif c == "=":
                d.rectangle((X(x), Y(y), X(x + 1) - 1, Y(y) + 5), fill="#8a5a2b")
        a = 0                                                # stairs and slopes: signs side by side share one row
        for x in range(1, w + 1):
            if x < w and g[y][x] == g[y][a]:
                continue
            c = g[y][a]
            if c in "><)(":
                l, r = (y + 1, y) if c in ">)" else (y, y + 1)
                if c in "><":
                    d.polygon([(X(a), Y(l)), (X(x), Y(r)), (X(x), Y(y + 1)), (X(a), Y(y + 1))], fill="#59636a")
                d.line((X(a), Y(l), X(x), Y(r)), fill="#ffffff" if c in "><" else "#8a5a2b", width=4)
            a = x
    for a, b, top, foot in s["lifts"]:
        for y in (top, foot):
            d.rectangle((X(a), Y(y), X(b + 1) - 1, Y(y) + 6), fill="#e0b02c", outline="#6b5210")
        for x in (a, b + 1):
            for y in range(top * 2, foot * 2, 2):
                d.line((X(x), Y(y / 2), X(x), Y(y / 2 + 0.5)), fill="#b88d17", width=2)
    for t, c in zip(s["tracks"], ("#2f6fb0", "#c23b2e", "#2c8a57")):
        if len(t) > 1:
            d.line([(X(x + 0.5), Y(y) - 9) for x, y in t], fill=c, width=2, joint="curve")
    for x, y in s["missed"]:
        d.rectangle((X(x) + 2, Y(y) - 6, X(x + 1) - 3, Y(y) - 2), fill="#d43ad0")
    for x, y in s["traps"]:
        d.rectangle((X(x) + 1, Y(y) - 10, X(x + 1) - 2, Y(y) - 1), fill="#ff0000")
    for x, y in s["chests"]:
        d.rectangle((X(x), Y(y) - 17, X(x + 2) - 1, Y(y) - 1), fill="#f0b429", outline="#5d420a", width=2)
    for e in s["spots"]:
        for i, k in enumerate(e["who"]):
            n, c = WHO[k]
            cx, cy = X(e["x"] + 0.5) + (i - (len(e["who"]) - 1) / 2) * 13, Y(e["y"]) - (15 if k not in AIR else 0)
            d.ellipse((cx - 7, cy - 7, cx + 7, cy + 7), fill=c)
            d.text((cx, cy), n, font=f(10), fill="#ffffff", anchor="mm")
    for y in (47, 34, 15):                                   # she stands in the doors, to scale
        for x in (3.2, w - 3.2):
            d.rounded_rectangle((X(x - 0.34), Y(y - 2.1), X(x + 0.34), Y(y)), 5, outline="#1d2b30", width=2)
    for x in range(0, w + 1, 5):
        d.text((X(x), T - 4), str(x), font=f(11), fill="#333333", anchor="ms")
    for y in range(0, h + 1, 5):
        d.text((L - 5, Y(y)), str(y), font=f(11), fill="#333333", anchor="rm")
    d.text((L, 6), s["title"], font=f(16), fill="#111111")
    if to:
        im.save(to)
    return im


if __name__ == "__main__":
    for s in json.load(sys.stdin):
        draw(s, s["file"])
        print("  picture", s["file"])
