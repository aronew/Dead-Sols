"""Nothing drips into a room that lies open below a floor in the rain: S.says["still"] = [[x0, x1, low, high]]. Repeatable."""
import os
S = "/tmp/claude-0/s/214224207069/scratchpad/"


def change(p, pairs):
    s = t = open(p, encoding="utf-8").read()
    for old, new in pairs:
        if new in s:
            continue
        assert s.count(old) == 1, (p, s.count(old), old[:90])
        s = s.replace(old, new)
    if s != t:
        open(p + ".new", "w", encoding="utf-8").write(s); os.replace(p + ".new", p)
    print(p[len(S):], "changed" if s != t else "as it was")


for c in ("sw/theatre", "sw/six", "sw/area", "sw/harbour", "sw/towers", "sw/oldtown", "fix"):
    change(f"{S}{c}/art/ink/place.py", [
        ("def running_water(floors, slopes, corners, roofs, edges, wide, r, spouts=()):", "def running_water(floors, slopes, corners, roofs, edges, wide, r, spouts=(), still=()):"),
        ("    has its strings there, and from the edges of its floors only drops fall.\"\"\"", "    has its strings there, and from the edges of its floors only drops fall. still: from x, to x, from height, to height, where nothing drips,\n    because a room lies open to the viewer below this edge.\"\"\""),
        ("        when, which = r.random(), r.random()\n        out.append((kind, x, y, z, long, when, which))", "        when, which = r.random(), r.random()\n        if any(a < x < b and c < z < d for a, b, c, d in still):\n            return\n        out.append((kind, x, y, z, long, when, which))"),
        ("says.get(\"spouts\", ()))", "says.get(\"spouts\", ()), says.get(\"still\", ()))"),
        ("        says[\"spouts\"] = [[wide - q[0], *q[1:]] for q in says[\"spouts\"]]\n", "        says[\"spouts\"] = [[wide - q[0], *q[1:]] for q in says[\"spouts\"]]\n    if \"still\" in says:\n        says[\"still\"] = [[wide - q[1], wide - q[0], *q[2:]] for q in says[\"still\"]]\n"),
    ])
change(S + "sw/theatre/art/blender/theatre.py", [
    ("S.dry(60, 75, 15.9, -8, 12); S.dry(45, 49, 17.9, 4.6, 12); S.dry(71.7, 74.4, 19.3, 0.9, 3.2)\n",
     "S.dry(60, 75, 15.9, -8, 12); S.dry(45, 49, 17.9, 4.6, 12); S.dry(71.7, 74.4, 19.3, 0.9, 3.2)\nS.says[\"still\"] = [[13, 23.6, 8.0, 10.1]]                                  # it rains on the leads, but nothing drips into the dressing room below them\n")])
