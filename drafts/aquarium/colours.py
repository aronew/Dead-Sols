"""The aquarium's own rows: python3 colours.py | bash ../bin/colours.sh aquarium
What shines in the tank is the same by day and by night but for a little; fish keep a dark line round them, so their rows are written out for every hour."""
import json, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/art')
from hours import lab, back
ON = {'Rain': 0, 'Morning': 0, 'Noon': 0, 'First light': .9, 'Golden': .05, 'Dusk': .6, 'Afterglow': .95, 'Rain night': 1, 'Sunrise': .4, 'Forenoon': 0, 'Night': 1}
mix = lambda a, b, k: back(lab(a) * (1 - k) + lab(b) * k)
light = lambda a, b: {'rain': [a], 'night': [b], 'kind': 'light'}
clear = lambda a, b, **h: {'rain': [a], 'night': [b], 'kind': 'clear', 'hours': h}
def inked(a, b, ia='#0c2029', ib='#08161f'):
    r = {'rain': [a], 'night': [b], 'kind': 'light', 'hours': {}}
    for h, k in ON.items():
        c = mix(a, b, k); r['hours'][h] = [c, c, c, mix(ia, ib, k)]
    return r
rows = {
    'aquarium_deep':  light('#174a60', '#11435f'),
    'aquarium_far':   light('#1f667f', '#1a6684'),
    'aquarium_mid':   light('#2f8a9f', '#2b91ab'),
    'aquarium_top':   light('#74c8c8', '#83e0da'),
    'aquarium_weed':  light('#10344a', '#0b2c45'),
    'aquarium_bed':   light('#5da7a6', '#58adb0'),
    'aquarium_ray':   clear('#d4fff030', '#c4fff22e'),
    'aquarium_glow':  clear('#7fe0dc1c', '#74e2de40'),
    'aquarium_fish':  inked('#234a63', '#214d6c'),
    'aquarium_belly': inked('#a5d2ca', '#a6e0da'),
    'aquarium_spot':  inked('#eaf5da', '#f3ffdc'),
    'aquarium_gold':  inked('#f0b560', '#ffc46c'),
    'aquarium_sand':  {'rain': ['#d9c7a0', '#a4967a', '#7f745f', '#151a17']},
    'aquarium_coral': {'rain': ['#cf9180', '#97675c', '#6e4c45', '#151a17']},
}
print(json.dumps(rows))
