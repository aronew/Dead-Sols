"""Paints the day of an area: what every colour becomes from night to noon and back, under a clear sky and in the rain.

  python3 art/hours.py station

Reads game/art/<area>/palette.json, which is made by hand:

  colours    one row for every material at the first hour: in the light, in shadow, underside, ink
  evening    windows that light up one after another at dusk. The number says when, from 0 to 1; the word is the row they look
             like until then
  day        two lines through the hours, [time of the clock, name]: one under a clear sky, one under clouds. The game mixes them
  hours      every hour but the first says under "grade" how it differs from the first one, or from the one named in "from":
    light, shade   what the sun and the shadows do to a colour: [tint, how strongly, brighter or darker, more or less colourful]
    far            the same for the rows that stand far away (tower_*, hill_*), which lean on the sky
    lamps          for things that shine by themselves (the rows in "lights" and "evening")
    ink            the colour of the lines close by
    borrow         {hour: rows} taken over from another hour as they are. A * at the end stands for any ending
    own            rows painted by hand for this hour: they win

A colour of eight digits that ends in 00 is not there: clouds, the moon. Only the hours that paint such a row show it.

Writes palette.bin, a picture with a column for every stop of the two lines, and day.json: where the stops are, and their skies.
"""
import glob
import json
import os
import sys

import cv2
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def lab(h):
    c = np.float32([[[int(h.lstrip("#")[i:i + 2], 16) / 255 for i in (0, 2, 4)]]])
    return cv2.cvtColor(c, cv2.COLOR_RGB2Lab)[0, 0]


def back(v):
    c = cv2.cvtColor(np.float32([[v]]), cv2.COLOR_Lab2RGB)[0, 0]
    return "#%02x%02x%02x" % tuple(int(x * 255 + 0.5) for x in np.clip(c, 0, 1))


def grade(h, g):
    """tint, how strongly; brightness: below 0 darker, above 0 lighter, in steps of a tenth of the way; colourfulness: 1 as it was"""
    tint, much, bright, rich = g
    v, t = lab(h).copy(), lab(tint)
    v[1:] *= rich
    v[1:] = v[1:] * (1 - much) + t[1:] * much
    v[0] = v[0] + (100 - v[0]) * bright if bright > 0 else v[0] * (1 + bright)
    v[0] = v[0] * (1 - much * 0.25) + t[0] * much * 0.25
    return back(v)


def at_hour(name, row, g, lamps=()):
    """What becomes of one row of colours at another hour."""
    if len(row[0]) == 9:                                     # with an alpha: something that is not there unless an hour says so
        return list(row)
    if name in lamps:
        return [grade(c, g["lamps"]) for c in row]
    if name.startswith(("tower", "hill", "mist", "rock")):
        return [grade(c, g["far"]) for c in row]
    return [grade(row[0], g["light"])] + [grade(c, g["shade"]) for c in row[1:3]] + ([grade(row[3], g["ink"])] if len(row) > 3 else [])


def named(name, rows):
    return any(name == r or r.endswith("*") and name.startswith(r[:-1]) for r in rows)


def through(pal, name, row):
    """One row of colours at every hour: {name of the hour: row}"""
    first = pal["hours"][0]["name"]
    lamps = {*pal["lights"], *pal.get("evening", {})}
    out = {first: row}
    for h in pal["hours"][1:]:
        g = h["grade"]
        new = at_hour(name, out[g.get("from", first)], g, lamps)
        for other, rows in g.get("borrow", {}).items():
            if named(name, rows):
                new = list(out[other])
        if name in g.get("own", {}):
            own = g["own"][name]
            new = own + new[len(own):]
        out[h["name"]] = new
    return out


def rgb(h):
    h = h.lstrip("#")
    return [int(h[i:i + 2], 16) for i in (0, 2, 4)] + [int(h[6:8], 16) if len(h) == 8 else 255]


def full(row):
    """All four colours of a row, as numbers."""
    c = [rgb(h) for h in row]
    if len(c) < 2:
        c.append(c[0])
    if len(c) < 3:
        c.append([round(v * 0.85) for v in c[1][:3]] + [c[1][3]])
    if len(c) < 4:
        c.append([0x15, 0x1a, 0x17, c[0][3]])
    return c


def stops(pal):
    """The columns of the picture: [hour, ...], and for each line [time, column] of its stops."""
    columns, lines = [], {}
    for line, keys in pal["day"].items():
        lines[line] = []
        for i, (t, name) in enumerate(keys):
            if i == 0 or keys[i - 1][1] != name:
                columns.append(name)
            lines[line].append([t, len(columns) - 1])
    return columns, lines


def bake(pal, out, extra=None):
    """The picture. Down: every row four times, in the light, in shadow, underside, ink. The fourth channel holds something else in
    each of the four: whether it is there at all, whether it is black anyway, when it lights up, and what it looks like until then."""
    extra = extra or {}
    rows = {**pal["colours"], **extra}
    names = list(rows)
    columns, _ = stops(pal)
    img = np.zeros((len(rows) * 4, len(columns), 4), np.uint8)
    for r, (name, row) in enumerate(rows.items()):
        day = through(pal, name, row)
        black = np.dot(rgb(row[0])[:3], (0.2126, 0.7152, 0.0722)) < 0.28 * 255 and len(row[0]) == 7 and name not in extra
        when, until = pal.get("evening", {}).get(name, (None, None))
        seen = [full(day[h]) for h in columns]
        for x, c in enumerate(seen):
            if c[0][3] == 0:                                 # what is not there yet already has its colour
                near = [k for k in range(len(columns)) if seen[k][0][3]]
                if near:
                    c = [[*seen[min(near, key=lambda k: abs(k - x))][0][:3], 0]] + c[1:]
            for y in range(4):
                img[r * 4 + y, x, :3] = c[y][:3]
            img[r * 4, x, 3] = c[0][3]
            img[r * 4 + 1, x, 3] = 0 if black else 255
            img[r * 4 + 2, x, 3] = 255 if when is None else round(when * 230)
            img[r * 4 + 3, x, 3] = 255 if until is None else names.index(until)
    with open(out, "wb") as f:
        f.write(np.uint32([img.shape[1], img.shape[0]]).tobytes() + img.tobytes())


def head_of(place):
    b = open(place, "rb").read()
    return json.loads(b[12:12 + int.from_bytes(b[4:8], "little")])


def main():
    folder = f"{ROOT}/game/art/{sys.argv[1]}"
    pal = json.load(open(f"{folder}/palette.json"))
    for h in pal["hours"][1:]:
        for name in h["grade"].get("own", {}):
            if name not in pal["colours"]:
                raise SystemExit(f"{h['name']}: no row called '{name}'")
    bake(pal, f"{folder}/palette.bin")
    for f in glob.glob(f"{ROOT}/game/art/*/place.bin"):      # places with materials of their own have a picture of their own
        head = head_of(f)
        if head["own"] and head["palette"] == sys.argv[1]:
            bake(pal, os.path.dirname(f) + "/palette.bin", head["own"])
    columns, lines = stops(pal)
    by = {h["name"]: h for h in pal["hours"]}
    json.dump({"columns": [{"name": c, "sky": by[c]["sky"], "tint": by[c]["tint"], "stark": by[c]["stark"]} for c in columns], **lines},
              open(f"{folder}/day.json", "w"), indent=1)
    print(len(pal["colours"]), "rows,", ", ".join(columns))


if __name__ == "__main__":
    main()
