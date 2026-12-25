"""Works out this place's own colours and hands them to colours.sh. The lamp light on the wall and the sun on it are opaque rows, because open water
would mirror see-through ones as if they were solid: they are the colour of the wall at the hours when they are not there."""
import json, sys
sys.path.insert(0, 'art')
from hours import through
pal = json.load(open('game/art/station/palette.json'))
WALL = ["#a5a691", "#6b766b", "#4b564c", "#171a16"]
NIGHT = ["#737f70", "#43514b", "#2d3935"]
PIL = ["#5f7d76", "#3a514b", "#2b3c38", "#151d1a"]
rows = {
 "cistern_wall": {"rain": WALL, "night": NIGHT},
 "cistern_beam": {"rain": ["#f8faea42"], "night": ["#ffd99a3a"], "kind": "clear"},
 "cistern_pillar": {"rain": PIL, "night": ["#4a6660", "#263a37", "#192826"]},
 "cistern_cap": {"rain": ["#38504a", "#38504a", "#2b3c38", "#151d1a"], "night": ["#243834", "#243834", "#192826"]},
 "cistern_dim": {"rain": ["#8c9180", "#5c665b", "#424c43", "#171a16"], "night": ["#62716a", "#3a4844", "#28332f"], "kind": "painted"},
 "cistern_stain": {"rain": ["#8a8a74", "#5a6358", "#454e45", "#171a16"], "night": ["#606b5c", "#394640", "#27322e"], "kind": "painted"},
 "cistern_algae": {"rain": ["#647f66", "#46604e", "#3a5042", "#161d18"], "night": ["#46654f", "#2d4437", "#22362c"], "kind": "painted"},
 "cistern_moss": {"rain": ["#8cb563", "#5b844b", "#416140", "#18221a"], "night": ["#7f9c57", "#48663f", "#304b34"]},
 "cistern_moss_b": {"rain": ["#5f8f56", "#436b45", "#31503a", "#18221a"], "night": ["#587d4a", "#36553a", "#274130"]},
 "cistern_wheel": {"rain": ["#2f403d", "#212e2b", "#182220", "#0f1513"]},
 "cistern_orange": {"rain": ["#ffae5a"], "kind": "light"},
 "cistern_lit": {"rain": ["#b9b696", "#838570", "#5f6456", "#1b1b17"], "night": ["#d9a765", "#a27a4b", "#7d5e40"], "kind": "painted"},
 "cistern_sun": {"rain": ["#cfceb4", "#929a86", "#6d7365", "#1b1b17"], "kind": "painted"},
 "cistern_glow": {"rain": ["#98997c", "#666b57", "#494e42", "#151d1a"], "night": ["#b58f58", "#7a6242", "#4c4433"], "kind": "painted"},
}
if '--show' in sys.argv:
    for n in ("hall_wall", "hall_pool", "hall_cone", "hall_sun", "hall_ray", "hall_dark", "under", "hall_floor", "cistern_wall", "cistern_pillar", "cistern_lit", "cistern_sun"):
        if n in pal['colours']:
            t = through(pal, n, pal['colours'][n]); print(n, {h: t[h][:3] for h in ('Rain', 'Rain night', 'Night', 'Dusk', 'Afterglow', 'Noon')})
    sys.exit()
ink = through(pal, "cistern_wall", WALL)
rows["cistern_sun"]["hours"] = {h: NIGHT + [ink[h][3]] for h in ("Rain night", "Night")}
print(json.dumps(rows))
