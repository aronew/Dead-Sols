"""The colours inside the moving train: rows of their own at the end of the palette of the station. Inside the lamps are always on, so a row only has two looks,
one by day and one by night, close together: nobody sees them change.   python3 art/train_rows.py && python3 art/hours.py station"""
import json, os
F = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../game/art/station/palette.json")
DAY = ("Noon", "Forenoon", "Morning", "Golden")                      # and Rain, the hour the others are measured from
NIGHT = ("Night", "Rain night", "Dusk", "Afterglow", "First light", "Sunrise")
R = {}
def row(name, night, day=None): R["ride_" + name] = (day or night, night)
def lamp(name, c, day=None): row(name, [c] * 3 + [c], [day or c] * 4)
def clear(name, night, day): row(name, [night] * 4, [day] * 4)

def mix(a, b, t=0.45): return "#" + "".join("%02x" % round(int(a[i:i + 2], 16) * (1 - t) + int(b[i:i + 2], 16) * t) for i in (1, 3, 5))

# the bar: walnut, honey, a moon, and blue
row("bar_wall", ["#8a5a3b", "#63402c", "#4a3023", "#170e0b"], ["#98684a", "#6f4c38", "#523729", "#1a100c"])
row("bar_dado", ["#5f3b2b", "#46291f", "#351f19", "#120a08"], ["#6b4636", "#4f3227", "#3b251d", "#140b09"])
row("bar_front", ["#c08a50", "#8a5d36", "#64432a", "#1c110b"], ["#c8965f", "#936741", "#6b4a31", "#1c120c"])
row("bar_top", ["#f0dfb8", "#bda276", "#8f7753", "#241810"], ["#f2e6c8", "#c4ad86", "#97815f", "#241a12"])
row("bar_floor", ["#93683f", "#5c4029", "#432f20", "#170e0a"], ["#9f7650", "#664931", "#4a3524", "#190f0b"])
row("bar_cove", ["#a9743f", "#a9743f", "#7c5330", "#2a190f"], ["#b7844f", "#b7844f", "#87603c", "#2a1a10"])
row("bar_velvet", ["#355f9b", "#23416f", "#182e50", "#0a1322"], ["#40699f", "#2a4872", "#1d3353", "#0c1524"])
lamp("bar_moon", "#ffeec0", "#fff0ca")
lamp("bar_ring", "#f3cb7c", "#f0cf8a")
lamp("bar_shine", "#e2a850", "#e0ae62")
lamp("bar_blue", "#79cbff", "#8fd2fb")
row("bar_b1", ["#2f86c8", "#23659b", "#1a4d78", "#0b1a28"]); row("bar_b2", ["#2f6f62", "#245549", "#1a3f37", "#0b1a16"]); row("bar_b3", ["#b4502f", "#8a3b24", "#662b1b", "#200d08"])
row("bar_b4", ["#f3e3bd", "#c7b48c", "#9a8a68", "#2a1f14"]); row("bar_b5", ["#6b3c22", "#4f2b19", "#3a1f13", "#160b07"])
# the forge: warm grey plaster, soot, fire, yellow cloth
row("forge_wall", ['#a3958a', '#6f6259', '#544941', '#1a1310'], ['#ada094', '#786b61', '#5b5047', '#1c1512'])
row("forge_dado", ['#6e5d52', '#4c3f38', '#3a302b', '#130d0b'], ['#78675b', '#544740', '#403631', '#150f0c'])
row("forge_rib", ['#857468', '#5a4d45', '#443a34', '#150f0c'], ['#8f7e71', '#62554c', '#4b4039', '#17110e'])
row("forge_ceil", ['#6b5b51', '#4a3e37', '#382e29', '#130d0b'], ['#76665b', '#524640', '#3f3530', '#150f0c'])
row("forge_iron", ['#4b4746', '#312e2f', '#232122', '#0c0a0a'], ['#53504e', '#383536', '#282627', '#0e0c0c'])
row("forge_steel", ['#dcd9cb', '#a39f93', '#77746b', '#1a1614'])
row("forge_brick", ["#94563f", "#6a3b2e", "#4a2a23", "#180c09"], ["#9c6049", "#714435", "#513027", "#1a0e0b"])
row("forge_floor", ["#7b6650", "#4f4135", "#3a3029", "#130e0b"], ["#87725c", "#59493c", "#42372f", "#150f0c"])
row("forge_mat", ["#c9ae70", "#94804f", "#6d5e3b", "#231b0f"], ["#cfb87e", "#9b885a", "#746544", "#251d11"])
row("forge_wood", ["#7c5539", "#573a28", "#3f2a1e", "#150d09"], ["#865f43", "#5f422f", "#463023", "#170e0a"])
row("forge_cloth", ["#f4cb26", "#c0971c", "#8f7016", "#251b06"])
lamp("forge_fire", "#ff8f2e"); lamp("forge_core", "#ffe493"); lamp("forge_ember", "#d8451f"); lamp("forge_soot", "#1c1614")
row("forge_hot", ["#c98a5b", "#98613f", "#6f452f", "#20120c"])
# the engine: mint, deep teal enamel, brass, a small sun, one pink band
row("eng_wall", ["#bdd3bc", "#86a493", "#66806f", "#13201c"], ["#c9dcc7", "#90ad9c", "#6e8a79", "#15221e"])
row("eng_dado", ["#6fa294", "#4a766c", "#375a53", "#0e1b19"], ["#7bac9d", "#528075", "#3e625a", "#101d1a"])
row("eng_ceil", ["#a3bda9", "#a3bda9", "#6f8b7c", "#13201c"], ["#b2cab6", "#b2cab6", "#7b9787", "#15221e"])
row("eng_body", ["#2f6d69", "#1f4c4b", "#163636", "#081313"], ["#377570", "#255351", "#1a3c3b", "#0a1515"])
row("eng_iron", ["#4a585c", "#323d41", "#232c30", "#0a0f11"], ["#526064", "#394448", "#293236", "#0c1113"])
row("eng_floor", ["#8b9b92", "#5f6e68", "#46534e", "#121a18"], ["#99a89e", "#697871", "#4f5c56", "#141c1a"])
row("eng_pink", ["#ea4a78", "#b1305a", "#822244", "#250a14"])
lamp("eng_amber", "#f0a02e"); lamp("eng_gold", "#ffcb50"); lamp("eng_core", "#fff6cf"); lamp("eng_glow", "#f8b63c"); lamp("eng_deep", "#c9741c")
# light and shade that lie on things: always the same
clear("pool", "#ffe2a038", "#ffe9b428"); clear("shade", "#120b0a46", "#120b0a38"); clear("moonlight", "#ffeab43c", "#ffeec428")
clear("fire", "#ff8a2c38", "#ff9a442a"); clear("firefar", "#ff8a2c1e", "#ff9a4416"); clear("firewall", "#ff8c3868", "#ff984452"); clear("firewide", "#ff8c3834", "#ff98442a")
clear("sunlight", "#ffeaa858", "#ffefbc44"); clear("sunfar", "#ffeaa82c", "#ffefbc22"); clear("cast", "#1a0f0c40", "#1a0f0c36")
clear("blue", "#4fa8ff50", "#5fb8ff34"); clear("cone", "#fff0c416", "#fff0c40c")
clear("steam", "#fff6e230", "#ffffff3c"); clear("steam_b", "#fff8ea58", "#ffffff66"); clear("smoke", "#b9beb040", "#6f7a7440"); clear("smoke_b", "#d8d4bf52", "#5c676152"); clear("glare", "#dff5ee1c", "#f6fff83e")
# what lies in the water in long strokes
for n, c in (("cream", "#d8c890"), ("amber", "#f0b860"), ("ember", "#e07a3a"), ("gold", "#f2bc3c"), ("mint", "#8cc8aa")): lamp("w_" + n, c, mix(c, "#93c4b5"))
row("door", ["#b8402f", "#7f2c25", "#5f211d", "#1e0c0a"], ["#bd4938", "#85322a", "#642521", "#200d0b"])
lamp("sign", "#ffe9bd", "#f8ecd0"); lamp("signink", "#1f6b5a", "#2b7363")

# only by day: the light of the windows on the floor. Only when it rains: water on the glass. Only in the dark: the beam of the lamp in front
SUN = {h: "#fff2cc4c" for h in ("Noon", "Forenoon", "Morning", "Golden")}
WET = {"Rain": "#f2fffa3c", "Rain night": "#cfeee23c"}
BEAM = {"Night": "#ffe9b42c", "Rain night": "#ffe9b430", "Afterglow": "#ffe9b428", "Dusk": "#ffe0a41c", "First light": "#ffe9b41c"}

pal = json.load(open(F))
for k in [k for k in pal["colours"] if k.startswith("ride_")]:
    del pal["colours"][k]
own = {h["name"]: h["grade"].setdefault("own", {}) for h in pal["hours"][1:]}
for o in own.values():
    for k in [k for k in o if k.startswith("ride_")]:
        del o[k]
for n, (day, night) in R.items():
    pal["colours"][n] = day
    for h, o in own.items():
        o[n] = day if h in DAY else night
for n, at, c in (("ride_day", SUN, "#fff2cc"), ("ride_wet", WET, "#e2fff4"), ("ride_beam", BEAM, "#ffe9b4")):
    pal["colours"][n] = [at.get("Rain", c + "00")] * 4
    for h, o in own.items():
        o[n] = [at.get(h, c + "00")] * 4
json.dump(pal, open(F, "w"), indent=1, ensure_ascii=False)
print(len(R) + 3, "rows")
