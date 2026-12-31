"""Paints the colours of an area (a district): those of the station seen in another light, and some of its own.

  python3 art/area.py harbour

Reads art/areas/AREA.json, writes game/art/AREA/palette.json, the same kind of file as the station's, and from it palette.bin and day.json
(art/hours.py). The first rows are the station's, in the same order, so every place that was painted in its colours can also stand here.

  python3 art/area.py harbour lent

The rows of its own come right behind those the station had at that time, and places know their colours by number. So when the station gets new rows, all
places of the area would have to be built again to make room for them. So it keeps those it was made with, and every area has a second picture, lent.bin: all rows the station has today, in
the light of this area. The game takes that one for whatever was painted in the station's colours. With "lent" only this picture is made, and nothing else changes.
Colours of the station that begin with ride_ are the inside of the train: its lamps are the same everywhere, so no area puts its light on them.

  hours     the hours of this area, any number. The first is the one its picture was painted at. Every one has
    name
    take      the hour of the station it starts from ("Rain night")
    like      how it differs from that one. The same words as under "grade" in the station's palette.json: light, shade, far, lamps, ink,
              each [tint, how strongly, brighter or darker, more or less colourful]; what is missing stays as it is
    own       {row: [in the light, in shadow, underside, ink]} painted by hand for this hour, any row. Fewer than four: the rest stays.
              A * at the end of the name stands for any ending
    sky       four colours from the top of the picture to its foot
    tint      the light the characters stand in
    stark     the four colours of a flash frame: light, shade, ink, sky
  day       two lines through the hours, [time of the clock, name]: "clear" and "cloudy"
  stay      the time and the weather one finds here: {"from": 21.5, "to": 1.0, "minutes": 12, "weather": 1}. The light glides from the one
            hour to the other in so many minutes and rests there
  sun       how bright the disc of the sun and the stars are: 0 to 1 (1)
  rows      colours of its own: {name: {hour: [lit, shadow, underside, ink], …, "kind": "…"}}. Names begin with the area's name and an
            underscore, holograms with their colour (coral_mid). An hour that is missing is worked out from the first one that is there, the
            way that hour changes the station's colours. One colour alone counts for all four. Kinds:
              ""        a surface: it stands in the light and in shadow
              "light"   shines by itself: lamps, lit windows, signs
              "clear"   light or shade one can see through: eight digits, the last two say how much
              "painted" a flat mark on a wall: no outline
              "wet"     mirrors like water at every hour; "soaks" like stone, once it has rained
            and "evening": [0.4, "pane"] for a window that lights up at dusk (see art/hours.py)
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, f"{ROOT}/art")
import hours as painter  # noqa: E402
from hours import at_hour, back, lab, named, stops, through  # noqa: E402

STILL = ["#808080", 0, 0, 1]                                 # changes nothing
WORDS = ("light", "shade", "far", "lamps", "ink")
LISTS = {"light": ("lights",), "clear": ("lights", "painted_on"), "painted": ("painted_on",), "wet": ("wet",), "soaks": ("soaks",), "": ()}


def four(row):
    return list(row) * 4 if len(row) == 1 else list(row)


def moved(row, a, b):
    """A colour of the area as it is at another hour: it changes as much as a plain grey wall of the station does between the two."""
    out = []
    for i, c in enumerate(row):
        v = lab(c[:7]) + (lab(b[min(i, len(b) - 1)][:7]) - lab(a[min(i, len(a) - 1)][:7])) * 0.8
        out.append(back(v) + c[7:])
    return out


def main():
    area = sys.argv[1]
    me = json.load(open(f"{ROOT}/art/areas/{area}.json"))
    base = json.load(open(f"{ROOT}/game/art/station/palette.json"))
    lamps = {*base["lights"], *base["evening"]}
    then = {n: through(base, n, row) for n, row in base["colours"].items()}
    hours = me["hours"]
    names = [h["name"] for h in hours]
    if len(set(names)) < len(names):
        raise SystemExit("two hours have the same name")
    all_rows = {}
    for h in hours:
        g = {**{w: STILL for w in WORDS}, **h.get("like", {})}
        own, rows = h.get("own", {}), {}
        for n in base["colours"]:
            row = four(then[n][h["take"]])
            row = row if n.startswith("ride_") else at_hour(n, row, g, lamps)
            for k in own:
                if named(n, [k]):
                    row = own[k] + row[len(own[k]):]
            rows[n] = row
        lost = [k for k in own if not any(named(n, [k]) for n in [*base["colours"], *me.get("rows", {})])]
        if lost:
            raise SystemExit(f"{h['name']}: no row called {', '.join(lost)}")
        all_rows[h["name"]] = rows
    folder = f"{ROOT}/game/art/{area}"
    os.makedirs(folder, exist_ok=True)
    then = [{"name": names[0]}, *({"name": n, "grade": {**{w: STILL for w in WORDS}, "own": all_rows[n]}} for n in names[1:])]
    painter.bake({"lights": base["lights"], "evening": base["evening"], "day": me["day"], "colours": all_rows[names[0]], "hours": then}, f"{folder}/lent.bin")
    if sys.argv[2:] == ["lent"]:
        print(area + ":", len(base["colours"]), "rows of the station in its light")
        return
    # The places of an area know their colours by number, so the rows it was painted with stay where they are. Whatever the station has got since then is only in lent.bin.
    # If all of it is to come in (and every place and the far city of this area are built again after it): python3 art/area.py AREA anew
    old = list(json.load(open(f"{folder}/palette.json"))["colours"]) if os.path.exists(f"{folder}/palette.json") and sys.argv[2:] != ["anew"] else []
    keep = set(old[:next((i for i, n in enumerate(old) if n not in base["colours"]), len(old))]) or set(base["colours"])
    all_rows = {h: {n: row for n, row in rows.items() if n in keep} for h, rows in all_rows.items()}
    lists = {k: [n for n in base[k] if n in keep] for k in ("painted_on", "lights", "wet", "soaks")}
    evening = {n: v for n, v in base["evening"].items() if n in keep}
    for n, r in me.get("rows", {}).items():
        wrong = [k for k in r if k not in ("kind", "evening", *names)]
        have = [h for h in names if h in r]
        if n in base["colours"] or wrong or not have:
            raise SystemExit(f"{n}: " + ("the station has a row with this name" if n in base["colours"] else f"no hour called {', '.join(wrong)}" if wrong else "says no colour for any hour"))
        for h in names:
            if h in r:
                row = four(r[h])
            else:
                first = four(r[have[0]])
                lit = r.get("kind") in ("light", "clear")
                row = first if lit else moved(first, all_rows[have[0]]["wall"], all_rows[h]["wall"])
            for k, v in next((q for q in hours if q["name"] == h), {}).get("own", {}).items():
                if named(n, [k]):
                    row = four(v)[:len(row)] + row[len(four(v)):]
            all_rows[h][n] = row
        for k in LISTS[r.get("kind", "")]:
            lists[k].append(n)
        if "evening" in r:
            evening[n] = r["evening"]
    pal = {"about": f"Made by art/area.py from art/areas/{area}.json. Do not change it here.", **lists, "evening": evening,
           "day": me["day"], "colours": all_rows[names[0]], "hours": []}
    for i, h in enumerate(hours):
        one = {k: h[k] for k in ("name", "sky", "tint", "stark")}
        if i:
            one["grade"] = {**{w: STILL for w in WORDS}, "own": all_rows[h["name"]]}
        pal["hours"].append(one)
    unknown = {n for line in me["day"].values() for _, n in line} - set(names)
    if unknown:
        raise SystemExit(f"day: no hour called {', '.join(unknown)}")
    text = json.dumps(pal, ensure_ascii=False)
    with open(f"{folder}/palette.json", "w") as f:
        f.write(text)
    sys.argv = ["hours.py", area]
    painter.main()
    day = json.load(open(f"{folder}/day.json"))
    day.update({k: me[k] for k in ("stay", "sun") if k in me})
    json.dump(day, open(f"{folder}/day.json", "w"), indent=1)
    print(area + ":", len(me.get("rows", {})), "rows of its own;", ", ".join(dict.fromkeys(stops(pal)[0])))


if __name__ == "__main__":
    main()
