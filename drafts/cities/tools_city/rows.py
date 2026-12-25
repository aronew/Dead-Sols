"""rows.py : writes my rows and the values I changed into art/areas/*.json. Colours are given as they shall look on the screen; the 17 % of air that the game
lays over everything far away are taken out here. ROOT=/another/copy python3 tools_city/harbour_rows.py writes them into the palette of another copy."""
import json, os
ROOT = os.environ.get("ROOT", "/tmp/claude-0/s/214224207069/scratchpad/sw/cities")
rgb = lambda h: [int(h.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4)]
hexa = lambda v: "#" + "".join("%02x" % max(0, min(255, round(c))) for c in v)
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(max(0, min(1, (x - a) / (b - a))))
mix = lambda a, b, t: [p + (q - p) * t for p, q in zip(a, b)]


def heaven(sky, y):
    c = [rgb(s) for s in sky]
    return mix(mix(mix(c[0], c[1], ss(0, .3, y)), c[2], ss(.22, .56, y)), c[3], ss(.48, .95, y))


def row(sky, *targets):
    """What to write so that it looks like this from afar."""
    h = heaven(sky, .62)
    return [hexa([(t - .17 * q) / .83 for t, q in zip(rgb(x), h)]) + x[7:] for x in targets]


def put(area, skies, own, rows, kinds, own_far=None):
    """skies: {hour: four colours}. rows: {name: {hour: targets}}, kinds: {name: kind}"""
    f = f"{ROOT}/art/areas/{area}.json"
    d = json.load(open(f))
    for h in d["hours"]:
        if h["name"] in skies:
            h["sky"] = skies[h["name"]]
        h["own"].update(own.get(h["name"], {}))
    sky = {h["name"]: h["sky"] for h in d["hours"]}
    d["rows"] = {k: v for k, v in d["rows"].items() if not k.startswith(area + "_city_")}
    for n, r in rows.items():
        k = kinds.get(n, "")
        one = {"kind": k} if k else {}
        for h, t in r.items():
            one[h] = row(sky[h], *t) if k != "clear" else list(t)
        d["rows"][f"{area}_city_{n}"] = one
    text = json.dumps(d, ensure_ascii=False, indent=1)
    open(f, "w").write(text + "\n")
    print(area, len(rows), "rows of the city")
