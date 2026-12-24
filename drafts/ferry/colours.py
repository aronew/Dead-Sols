"""The ferry's own colours. python3 colours.py | bash ../bin/colours.sh ferry"""
import json, os, sys
C = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, C + '/art')
from hours import through, lab, back
pal = json.load(open(C + '/game/art/station/palette.json'))
mix = lambda a, b, k: back(lab(a) * (1 - k) + lab(b) * k)
RED = ["#b8432f", "#87342a", "#5d2621", "#151a17"]; RED_NIGHT = ["#a43d2f", "#742f28", "#4c2320"]
rows = {
 "ferry_deck":   {"rain": ["#5f8a79", "#42655a", "#324c44", "#151a17"], "kind": "soaks"},
 "ferry_red":    {"rain": RED, "night": RED_NIGHT},
 "ferry_name":   {"rain": RED, "night": RED_NIGHT, "kind": "painted"},                     # letters: no outline, so that no lines cross in them
 "ferry_steel":  {"rain": ["#d0ccb4", "#a5aa96", "#727a6c", "#151a17"], "night": ["#8e9583", "#66726a", "#434f4b"]},
 "ferry_cream":  {"rain": ["#e8d8bb", "#bfae90", "#8d8069", "#151a17"], "night": ["#c79a63", "#93754f", "#5f4d38"]},
 "ferry_dado":   {"rain": ["#7fa593", "#55776c", "#40594f", "#151a17"]},
 "ferry_tatami": {"rain": ["#c0ba7c", "#94905f", "#626143", "#151a17"], "night": ["#a39457", "#7d7348", "#4f4a33"]},
 "ferry_glass":  {"rain": ["#7fb0a2", "#587f77", "#46635d", "#151a17"]},
 "ferry_rust":   {"rain": ["#b98f68", "#8a6b52", "#6b5442", "#151a17"], "kind": "painted"},
 "ferry_shaft":  {"rain": ["#f3f6e638"], "night": ["#ffe6b026"], "kind": "clear"},
 "ferry_glow":   {"rain": ["#ffd99a14"], "night": ["#ffcf8646"], "kind": "clear"},
}
# the trunk of the funnel in the lounge: no sun reaches it, so its bright side is only a little brighter than the red in the shade, at every hour
of = through(pal, "ferry_red", list(RED)); own = {}
for h, q in of.items():
    lit, shade, low = q[0], q[1], q[2]
    if 'night' in h.lower(): lit, shade, low = RED_NIGHT
    own[h] = [mix(shade, lit, 0.55 if 'night' in h.lower() else 0.30), mix(shade, low, 0.35), low, q[3]]
rows["ferry_trunk"] = {"rain": own["Rain"], "hours": {h: q for h, q in own.items() if h != "Rain"}}
json.dump(rows, sys.stdout)
