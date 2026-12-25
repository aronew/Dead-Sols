# NOTES cities (far cities of harbour, towers, oldtown)

Working copy: SW/cities. Pictures: SW/cities/pics, deliveries: SW/out/cities. Helpers of mine: SW/cities/tools_city.

## State 25 Dec: all three are done
| city | triangles | lines | file | build, waiting included | rows added | sky |
|---|---|---|---|---|---|---|
| harbour_city | 45,049 | 7,851 | 0.48 MB | 9 s | 37 | both hours changed |
| towers_city | 29,303 | 5,857 | 0.32 MB | 7 s | 37 | as the lead made it |
| oldtown_city | 45,458 | 7,944 | 0.47 MB | 7 s | 35 | "Lamps" changed |

Budget was 120,000 triangles and 60,000 lines each. No `_clouds` file is needed. The frame rate in a browser was NOT measured.

- Files: art/blender/far_parts.py (shared), art/blender/{harbour,towers,oldtown}_city.py, art/areas/{harbour,towers,oldtown}.json. Sheets: out/cities/{harbour,towers,oldtown}.png.
- Rows and sky come from tools_city/{harbour,towers,oldtown}_rows.py. Colours there are the ones on the screen; rows.py takes the 17 % of air out. After any change of a sky run them again.
  Into another copy: `ROOT=/path/to/copy python3 tools_city/harbour_rows.py` (tried: on the lead's untouched files it gives exactly mine). It only touches `sky` and the rows `AREA_city_*`.
- tools_city/*.lead.json = the palettes as the lead made them.
- Sky, harbour "Rain night": #1f4c74 #285b85 #38709a #5590b8 -> #2c6a9d #4089b8 #66abce #74b4d2. "Blue hour": #3b4f86 #4f6b9c #7690b4 #a9b3c4 -> #4a659c #6382b0 #8aa4c5 #b2bccc.
- Sky, oldtown "Lamps": #6e6190 #8a71a0 #a588b0 #c7a5bd -> #8f749f #a585ad #a794b9 #9299bb (the owner's haze at the foot is blue violet, not pink).

Looked at, both hours, alone and with the rooms station, roofs and decks before them (rooms of other districts; the areas' own rooms were not there). Seam at x 230 = -120: seen, no break.

### How they are made
- far_parts.py: `Depth` is one layer (walls, ink, lights, each in steps of haze), `Fade` says how a tower sinks into it (soft=True: begins and ends gently, used by the old town), `Wall` takes windows. k = (16 + y) / 108: what is k times as large looks the same.
- Harbour: low houses at the quay y 83, near walls 88, small towers 100, then 116, 150, 196; water with ripples and the lamps' light on it. Towers: a y 86, b 116, c 152, d 192. Old town: a 88, tall ones 108, c 150, d 192; the road at 83, a few low houses before it at 80.4.
- What made the difference: windows as small as the owner's (0.5 high, 1.3 apart), thin masts, 28 to 36 steps of haze in the near layers (12 to 22 are enough far away), walls darker than one dares, no ink in the thickest haze.
- Old town: the lowest mist rows must have the colour of the sky at the foot, else the gaps between the houses show as upright bands.

### Weak
- Harbour: the large dark walls are bare where no sign or hologram stands before them.
- Towers: few kinds of houses. The farthest layer shows 300 of its 350 cells at once, so the leaning towers are nearly always in the picture.
- Old town: the lowest fifth of the picture is plain haze when no floor stands before it. The low houses are plain boxes.
- The road and everything else lie about 8.5 % of the picture higher than in the owner's picture, because our feet stand at 0.76 of it and not at 0.85.

## How to run
- City alone, no room in front: `bash tools_city/city.sh AREA "hour,weather;…" "x,height;…" OUT` -> pics/OUT/c00.png … x = middle of the picture, height = eye over the city's zero.
  Example: `bash tools_city/city.sh harbour "23,1;15,1" "11.5,-6;11.5,3.4;60,20;130,40" c0`. All pictures of one call come from one start of the game, so put many into one call.
- Room in front: `bash tools_city/look.sh AREA HOUR WEATHER OUT ROOM "x,y;…"` (x, y = top left corner). Example that worked: `bash tools_city/look.sh harbour 23 1 t0 station "18,7.1;2,-6"`. pics/t0 = the state before me (station's city in harbour colours).
- Pictures are always 1280 x 720 (W= and H= do nothing in city.sh). Both wait for a slot; with the machine full (load 20 on 4 cores) that takes minutes, so give them a long timeout.
- Build: `ONE=1 COPY=cities bash ../bin/build.sh harbour_city` (area() in env.sh knows *_city). No turned version is made without S.wide(), same as city.py.

## Found out (how the game draws the far city)
- Scale at depth y is 16/(16+y): y 84 -> 144 x 81 cells in the picture, y 92 -> 156 x 88, y 150 -> 240 x 135, y 200 -> 312 x 175. The eye is always in the middle of the picture, no tilt.
- Copies: n from floor((x-40)/350) to floor((x+280)/350). A layer must cover x from 40-h to 70+h, h = 11.55*(16+y)/16. So layers up to y 205 fit into one period -120..230; deeper ones would need overlap, and see-through things would then show twice. Decision: nothing beyond y 205.
- City zero: world row 17 in the first room of a run, 6 below the left door in every later room. The first room did not follow the floor; the lead has mended that (scenery.gd): the eye now stands 9.4 over the city's zero at every left door.
- See-through rows ("clear") of a *_city go to cloud.gdshader: alpha of the row, tested against solids, not sorted, drawn in the order of the faces. Lines are a second mesh; which one comes first is decided by the distance of the middle of their boxes: lines first is right (push them back with an invisible wire, weight 0.001, at y 330).
- Room glow has priority -1, the city's clear patches 0: they would be painted over room glow and maybe over holograms. The holo engineer (SW/holo/NOTES.md) already puts the far city's lines first. The lead says this is solved there; not tried together with this copy.
- `fog` of a part mixes in the sky of the shader at that height of the PICTURE: a smooth gradient for free, right at every hour, no extra row. All far things also get 17 % of the sky at 0.62.
- Lines beyond 90 cells are 2.1 * 0.62 * weight px at 1080p, inner edges 0.68 of that. line=0 on a part exports no lines at all. A part that has only wires takes the ink of its first face, so give it one tiny hidden face of the wanted row.
- Sides: with sun=0 fronts and tops get the first colour of a row, sides the second (turned faces: second from about 50 degrees on).
- An edge between two parts is an open edge and would be drawn: bodies in line=0 parts, the lines I want as wires in ink parts.
- mirror.png (wet floors) only knows solid parts with fog, no see-through mist.
- far_eve_a…f light up one after another by the hour (harbour: all at 23; towers: none, lamps() is 0 by day; oldtown: during 18.6 to 20.2). Until then they wear tower_a. Always lit: own rows without "evening". Own rows may say "evening": [0.4, "my_tower_row"].
- Areas stay: harbour 20.6 to 1.0, so its second hour is seen only as a 20 % trace; towers 12.5 to 17, both hours fully; oldtown 18.6 to 21.

## Measured, harbour (share of the picture's width; at y 92 one per cent = 1.56 cells)
- Slim towers 2.4 to 7 % wide (4 to 11 cells), dark walls that run out of the top 10 to 29 %. Left ladder tower 3.8 % + wing 1.7 %, middle one 7 %.
- Every tower is darkest at its OWN top and dissolves into the haze at its foot, within 35 to 40 % of the picture's height. That makes the crisp tops. Haze in the gaps, top to foot: #337bb2 #4488b7 #488cb6 #589cc5 #6aadce.
- Tops: nearest dark walls #183a58, near #204262, middle #23537a / #275379, far flat shapes #26577f; all go to #4a89b0 … #6aadce at the foot. The two faces of a tower differ by only 4 to 6 levels.
- Low houses by the water: #356a90 at the roof to #4f8db3 at the foot, long rows of windows.
- Windows sit in groups: ladders (20 rows, 1.3 x 0.47 cells, every 1.3), wide ladders (3.3 wide in 3 panes, every 1.07), upright dashes in one column (0.37 x 0.9, every 1.6), short rows of 3 or 4. Half of the towers have none. Bright #b5d4e0, middle #a2c6d3, dim #638fb4, warm #f1d0b0. A ladder lies on a band slightly paler than the wall.
- Masts: thick dark foot, two thin poles beside it, a lit core cyan #9ce9ff or coral white #ead3dc, tiny lamp on top. Some thin upright strips of pale light down an edge.
- About a third of the near towers stand turned, so their roof lines slant.
- The sky of the lead was darker than the owner's gaps; changed, see above.
