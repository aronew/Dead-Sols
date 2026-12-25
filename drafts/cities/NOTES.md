# NOTES cities (far cities of harbour, towers, oldtown)

Working copy: SW/cities. Pictures: SW/cities/pics, deliveries: SW/out/cities. Helpers of mine: SW/cities/tools_city.
Paused on 24 Dec about 21:20 at the coordinator's word (machine needed elsewhere). To be continued.

## What stands
- Read: BRIEF, DISTRICTS, DISTRICT_BUILD, look.md, the kit, city.py, clouds.py, area.py, hours.py, place.py (ink), place.gd, scenery.gd, the shaders. All nine crops and the three pictures looked at.
- Measured: harbour (colours, sizes, windows, see below). Towers and oldtown: looked at, not measured yet.
- NO city is built yet. No row was added to any palette. Nothing in game/src or art was changed.
- New files, all mine: tools_city/look.sh (room pictures, worked), tools_city/city.sh + game/tests/citylook.gd/.tscn (city alone; ran once to the end, two pictures in pics/c0: the station's city in harbour colours at eye height 3.4 and 30. NOT looked at yet, so check them first).

## How to run
- City alone, no room in front: `bash tools_city/city.sh AREA "hour,weather;…" "x,height;…" OUT` -> pics/OUT/c00.png … x = middle of the picture, height = eye over the city's zero.
  Example: `bash tools_city/city.sh harbour "23,1;15,1" "11.5,-6;11.5,3.4;60,20;130,40" c0`. All pictures of one call come from one start of the game, so put many into one call.
- Room in front: `bash tools_city/look.sh AREA HOUR WEATHER OUT ROOM "x,y;…"` (x, y = top left corner). Example that worked: `bash tools_city/look.sh harbour 23 1 t0 station "18,7.1;2,-6"`. pics/t0 = the state before me (station's city in harbour colours).
- W=, H= for the size. Both wait for a slot; with the machine full (load 20 on 4 cores) that takes minutes, so start them in the background or with a long timeout.
- Build: `ONE=1 COPY=cities bash ../bin/build.sh harbour_city` (area() in env.sh knows *_city). No turned version is made without S.wide(), same as city.py.

## Found out (how the game draws the far city)
- Scale at depth y is 16/(16+y): y 84 -> 144 x 81 cells in the picture, y 92 -> 156 x 88, y 150 -> 240 x 135, y 200 -> 312 x 175. The eye is always in the middle of the picture, no tilt.
- Copies: n from floor((x-40)/350) to floor((x+280)/350). A layer must cover x from 40-h to 70+h, h = 11.55*(16+y)/16. So layers up to y 205 fit into one period -120..230; deeper ones would need overlap, and see-through things would then show twice. Decision: nothing beyond y 205.
- City zero: world row 17 in the first room of a run, 6 below the left door in every later room. In the first room it does NOT follow the floor: with the left door at row 27 (plan harbour), 28 (towers) or 25 (oldtown) the eye stands at about -6.6, -7.6, -4.6 over the city's zero in the very picture the owner compares. So the city must look right from -12 to +45. Tell the lead (`_foot(0)` in scenery.gd returns 0).
- See-through rows ("clear") of a *_city go to cloud.gdshader: alpha of the row, tested against solids, not sorted, drawn in the order of the faces. Lines are a second mesh; which one comes first is decided by the distance of the middle of their boxes: lines first is right (push them back with an invisible wire, weight 0.001, at y 330).
- Room glow has priority -1, the city's clear patches 0: they would be painted over room glow and maybe over holograms. The holo engineer (SW/holo/NOTES.md) already puts the far city's lines first. Tell the lead: far city's see-through parts must be drawn before everything see-through of a room.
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
- The sky of the lead (#1f4c74 #285b85 #38709a #5590b8) is darker than the owner's gaps. To try in my copy and to report: about #2f73a8 #3f86b3 #5a9fc8 #72b4d4.

## Decided
- One shared module for the three files, art/blender/far_parts.py (towers from a ground plan without back walls, walls cut into levels, windows, seams, masts, mist). Name it in the report.
- Haze: each tower is cut into 5 to 12 levels from its top to z about -15; level k goes into a part with fog = (k+0.5)/N * 0.85 (body line=0, ink wires, lights with half the fog). No see-through mist needed for that; a few clear bands at most for the glow at the foot and behind the last layer.
- Harbour layers: low blocks y 82-84 (hazy, quay at about -10), L1 84-96 dark and detailed, about half of the width, in groups; L2 112-126; L3 150-165; L4 195-205 flat, no lines. Kinds: ladder tower, turned corner tower with step and mast, round shoulder, ribbed wall out of the top, setbacks, twins with a lit bridge, needle with discs, container cranes at the foot (2 groups).
- Heights up to 95 (L1) and 170 (L4), so that it is good at eye height 45 too.

## Next step
1. Write tools_city/preview.py: a light preview without Blender, game or slot (stand-ins for bpy and mathutils, own z-buffer in numpy, colours from game/art/AREA/palette.json). First compare with a real picture whether the game mixes fog in sRGB or linear.
2. far_parts.py and harbour_city.py, judge beside pics/owner_harbour_0.png at the same scale (owner's 1672 px = our picture's width).
3. Then towers and oldtown: measure first, same way.
4. Sheets SW/out/cities/AREA.png, report.
