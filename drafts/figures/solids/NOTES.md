# Solids and drawings of light: notes
Paused on the coordinator's word after the globe's JSON was written. Nothing of mine is running.
Task: crane, globe, globe_ring (kind "solid"), arcs, waves, aircraft (kind "flat"). Pictures: loc/harbour.png, loc/towers.png.

## State
| figure | file | state |
|---|---|---|
| crane | crane.json (crane.py) | usable. 40 points, 32 faces, 60 lines, all checks 0. Compared with the picture once; after that I closed loose lines at the hump and foot. The new compare_crane.png is made but NOT looked at. show_crane.png is missing. |
| globe | globe.json (globe.py) | NOT finished. The picture's side is close to the picture (2 rounds). The far side has no charts yet. 1 face is not filled by a fan of triangles from its first corner. 4737 points, 3219 faces, 6 lines. |
| globe_ring, arcs, waves, aircraft | none | not begun, only measured (below) |

## Tools here
- figure.py: copy of SW/bin/figure.py. New: faces as {"at": [...], "tone": "mid"} keep their tone; checks for solids (flat faces, two faces in one spot, fan of triangles,
  unused points); --near (only the nearest faces show, hidden lines hidden); --below 14 (seen from 14 degrees below).
- sheet.py: a solid from many sides on one sheet. compare.py (where each figure stands in its picture) + compare_crane.py, compare_globe.py [FILE.json].
- crane_measure.py, corners_look.py, globe_measure.py: how things were measured. work/: crops, old versions, trials (nothing there is a result).

## Decided
- Crane: the picture is a pure side view of an upright crane with two like halves. Both raised wings cover each other there (the one big wing of the picture), the long low
  shape is body and tail. So turn 0 has the picture's outline, and it is a whole crane from every side. Two layers of the kit's cyan give nearly the picture's colours.
  Few faces keep a fixed tone (front of the hump, gussets, foot); the others follow the light.
- Globe: upright axis, seen from about 14 degrees below as the picture does (figure.py --below 14). Facets of 6 degrees. Net every 30 degrees, shifted to -40, -10, 20 ... where
  the picture has its strongest lines.
- The net is thin faces, one tone lighter than the patch below, not "lines": as "lines" (tried in work/globe_1.json) it was as bright as the charts and drowned them.
  Only the line under the bars is in "lines".
- The skin is cut out under the charts, charts stand 0.9 % above it: no face lies over another on one side of the ball, so the drawing order does not matter.
- Patches use deep, mid AND light: the picture's upper left, upper right, lower left and bottom patches are as pale as "light", its right side is "mid".
- globe_ring shall keep the globe's own measure (same x, z, high), so both are placed alike.

## Next steps
1. Crane: look at compare_crane.png (above all the foot against the picture) and at the closed lines from all sides; make show_crane.png.
2. Globe: the one bad face; charts on the far side, longitude 98 to 242 (gauge ring, bars, rows, one long band; calmer than the front); long bar about 2 degrees too low at its
   right end; table's left edge 3 degrees further right than the picture's (on purpose, away from the net line); look at 12 turns, both ways of drawing; one more compare round at least.
   The picture has a thin pale rim line round the ball. A solid cannot have it: either the game draws it, or an extra flat figure globe_rim.
3. globe_ring, arcs, waves, aircraft, each with three rounds of compare and repair. Then the report.

## Measured: globe (towers.png, picture pixels)
- Circle: middle 1036.42, 159.97, radius 145.99. Net fits a view from 12.7 degrees below (12 to 16 fit nearly as well).
- Meridians at about -70, -56, -41, -25, -8, 20, 37, 57; latitudes 46, 32, 16, -3, -21, -28, -44, -53, -69 (so the picture's net is about every 15 degrees).
- Edges of the dark field: left -41, right 20 above latitude 24, then 37. Gauge: true circle round -48, -33, radius 13.6 to 17.5 degrees (picture up to 2.7 degrees off a circle).
- Bars: feet at latitude -21.5, heads -10.5, -2.3, -5.8, 0.7, 8.2, 16.5. Table: longitude -41 to -15, latitude -5 to 10.
- Colours: sky 195,195,222; dark 187,154,136; pale patches 235-246,185-201,142-157; right side 220,175,141; charts 254,223,162.

## Measured: white ring (work/globe4.png, 4 times; picture = crop / 4 + (850, 5) - .375)
- Ends 42,930 and 1532,385. Middle about 787,657, half length 793 = 1.356 times the ball's radius, rises about 20 degrees to the right, very flat (about .1).
  Front arc 400,880  690,795  990,690  1330,550; back arc goes behind the ball at 1270,362 and 190,795. Line about 12 crop pixels wide.
- Plane for that view (worked out by hand, not tried): normal about -.34, -.32, .88 in the figure's axes, so leaning 28 degrees; radius .68 of the globe's height.

## Measured: arcs (work/arcs4.png, 3 times, from picture 600, 200)
- Upper lines from the tower's edge 449,62  457,100  470,150  480,205  495,255 down-left to the bridge at y 555: x 150, 198, 248, 300, 348. The bridge hides y 560 to 800.
- Below it 7 lines at y 800: x 72, 112, 158, 200, 246, 290, 335, ending on a thicker line 83,1045  140,1057  197,1075  250,1095  307,1115  365,1130  428,1160. Faint fill between.

## Measured: waves (work/waves4.png, 4 times, from picture 1430, 180)
- Upper bundle: tip 172,933. Upper edge 250,770  330,590  400,420  470,275  560,170  650,110  757,68. Right edge to 720,470. Lower edge 640,475  560,505  490,560  420,650  340,750
  240,865. Solid near the tip, about 17 lines at the right edge.
- Lower bundle: right edge 713,555 to 678,913, line ends y 555, 588, 618, 648, 678, 702, 723, 750, 776, 800, 822, 850, 880, 913. Left edge 128,1128 to 90,1290, about 9 lines.
  Upper edge 250,1035  350,935  450,810  530,710  620,610. Lower edge 200,1245  300,1185  400,1115  500,1040  600,965.

## Measured: aircraft (work/aircraft12.png, 14 times, from picture 1165, 280)
- Nose 1215,148, tail tip 490,190. Top edge 640,162  915,140  950,118  1080,108  1140,118. Under edge 1170,180  1040,215  1020,235  780,262  760,232  490,205.
  Pale window spots x 1075 to 1175, y 120 to 160. Trail 155,262 to 750,235, thin at both ends, pale cyan-white.

## For the report
- Draw only the nearest faces (a depth pass): both solids are much calmer so and closest to the pictures. The holo workshop's notes plan one.
- With true perspective the crane's far and near wing no longer cover each other at turn 0, so the picture's outline is only exact without it.
