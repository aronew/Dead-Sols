from rows import put, rgb, hexa
N, B = "Haze", "Late haze"
light = lambda n, b=None: {N: [n], B: [b or n]}
HAZE, LATE = rgb("#cfcde5"), rgb("#dfc4d2")
late = lambda c: hexa([v * b / a for v, a, b in zip(rgb(c), HAZE, LATE)])
day = lambda *cs: {N: list(cs), B: [late(c) for c in cs]}
rows = {
 "a": day("#7b83a4", "#717a9c", "#687193", "#5b6588"), "a_bay": day("#8990b0", "#7f87a8", "#767ea0", "#667095"),
 "a_wall": day("#a6a9c5", "#959ab8", "#8b91b0", "#717a9f"), "a_roof": {N: ["#c9cadd", "#a3a7c3", "#a3a7c3", "#717a9f"], B: ["#e3cdd4", "#b0a0b4", "#b0a0b4", "#7a7492"]},
 "b": day("#989fbf", "#8f96b7", "#868eb0", "#7680a4"), "b_bay": day("#9ea4c4", "#949bbb", "#8f96b8", "#7f88ab"),
 "b_wall": day("#adb1cf", "#a1a6c5", "#999fbe", "#858db0"), "b_roof": {N: ["#cfd0e3", "#adb1cf", "#adb1cf", "#858db0"], B: ["#e8d2d8", "#bba9be", "#bba9be", "#8f86a1"]},
 "c": day("#a8adcd", "#a0a5c6", "#999ebf", "#8f95b8"), "c_bay": day("#aeb2d1", "#a6aac9", "#a1a5c5", "#969cbe"),
 "c_wall": day("#b9bcda", "#b0b4d3", "#a9adcd", "#9aa0c1"), "c_roof": {N: ["#d2d2e7", "#b9bcda", "#b9bcda", "#9aa0c1"], B: ["#ead5da", "#c8b4c7", "#c8b4c7", "#a598b0"]},
 "d": day("#bec0de", "#b9bbda", "#b9bbda", "#b0b3d3"), "d_bay": day("#b9bbda", "#b4b7d6", "#b4b7d6", "#b0b3d3"), "d_wall": day("#c3c4e0", "#bec0de", "#bec0de", "#b0b3d3"), "d_roof": day("#c8c8e3", "#bec0de", "#bec0de", "#b0b3d3"),
 "white": {N: ["#d9d6e7", "#d9d6e7", "#d9d6e7", "#b0b3d3"], B: ["#ecd6dc", "#ecd6dc", "#ecd6dc", "#b7a5be"]}, "white_b": {N: ["#cccbe1", "#cccbe1", "#cccbe1", "#b0b3d3"], B: ["#d9c0d0", "#d9c0d0", "#d9c0d0", "#b7a5be"]},
 "glass": {N: ["#aeb9d3", "#aeb9d3", "#aeb9d3", "#a3adca"], B: ["#b9abc5", "#b9abc5", "#b9abc5", "#a89bb8"]},
 "glass_a": day("#8698b3", "#7a8ba8", "#7a8ba8", "#68779c"), "glass_b": day("#9ba9c6", "#909dbb", "#909dbb", "#7f8bae"), "glass_c": day("#abb7d3", "#a3aeca", "#a3aeca", "#96a0c0"),
 "cream": {N: ["#e4dee8", "#c9c6d8", "#c9c6d8", "#a9aac4"], B: ["#fbe3d8", "#dcc0c8", "#dcc0c8", "#b7a0b4"]}, "vent": day("#6c7597", "#6c7597", "#6c7597", "#5f698c"),
 "edge": light("#e9e6f1", "#fdeadf"), "pane": light("#e8e1ea", "#ffe6d2"), "pane_b": light("#d3d4e4", "#ecd2cf"), "warm": light("#f4dcc0", "#ffd9a2"),
 "cyan": light("#9df3ec", "#a9f5ea"), "cyan_b": light("#b9eef2", "#bdf0e8"), "cyan_c": light("#c3e6ef", "#cfe6e6"),
 **{"mist_" + k: {N: ["#dedcee" + a], B: ["#f3dcdc" + a]} for k, a in zip("abcdef", ("66", "54", "42", "30", "1e", "0f"))},
}
kinds = {**{k: "light" for k in ("edge", "pane", "pane_b", "warm", "cyan", "cyan_b", "cyan_c")}, **{k: "clear" for k in rows if k.startswith("mist")}}
put("towers", {}, {}, rows, kinds)
