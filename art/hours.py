"""Paints the other hours of a place: a palette for every hour, graded from the first one.

  python3 art/hours.py station

Reads game/art/<place>/palette.json. "colours" are the rows of the first hour, painted by hand. Every further hour in "hours"
says how it differs under "grade", and gets its own "colours" from this script:

  light, shade   what the sun and the shadows do to a colour: [tint, how strongly, brighter or darker, more or less colourful]
  far            the same for the rows that stand far away (tower_*, hill_*), which lean on the sky
  lamps          for the rows in "lights": things that shine by themselves. [colour, how strongly, brighter, colourful]
  ink            the colour of the lines close by
  own            rows painted by hand for this hour: they win

A colour of eight digits that ends in 00 is not there: clouds, the moon. Only the hours that paint such a row show it.
"""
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


def main():
    f = f"{ROOT}/game/art/{sys.argv[1]}/palette.json"
    pal = json.load(open(f))
    base, lamps = pal["colours"], set(pal["lights"])
    for hour in pal["hours"][1:]:
        g = hour["grade"]
        out = {name: at_hour(name, row, g, lamps) for name, row in base.items()}
        for name, row in g.get("own", {}).items():
            if name not in base:
                raise SystemExit(f"No row called '{name}'")
            out[name] = row + out[name][len(row):]
        hour["colours"] = out
    text = json.dumps(pal, indent=1)
    # one row, one line
    import re
    text = re.sub(r"\[\s+((?:\"#[0-9a-fA-F]{6,8}\",?\s*)+)\]", lambda m: "[" + " ".join(m[1].split()) + "]", text)
    open(f, "w").write(text + "\n")
    print(", ".join(h["name"] for h in pal["hours"]))


if __name__ == "__main__":
    main()
