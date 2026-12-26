# Woman (coral hologram of the harbour): working notes

State (Dec 24, paused on the coordinator's word): `woman.json` = version 3. Usable, not final. Checked with figure.py, still and at --time 2.3: 0 broken shapes, 0 over each other, 0 slits. 5,920 points (limit 6,000). Two of the three rounds of comparing are done.
`show_woman.png` and `compare_woman.png` show version 3 and are provisional.

## The script to run
`python3 save.py` in this folder builds everything and writes woman.json (a few seconds; if draw.py changes, all curves are fitted anew: 1 to 2 minutes). Then `python3 ../../bin/figure.py woman.json show_woman.png --high 1400`.
Compare: `python3 look.py 870 10 1510 705 1.45 compare_woman.png side` (picture beside drawing; also `over`, `lines`, `num`).

## Files
- `shapes.py`: every curve, set by hand in pixels of loc/harbour.png, back to front. `shape` closed curve, `stroke` line that swells and tapers, `edge` light along the contour of another shape.
- `draw.py`: smooth curves through few points, and the fit that pulls them onto the picture's edges. No raster tracing.
- `make.py`: cuts all shapes from each other so that neighbours share every point; which kind gets which tone (TONE). `save.py`: bends, rings, foot, writes the file. `look.py`: views.
- `work/`: check.py (walks every curve and tells where the picture's true edge lies elsewhere), fills.py (the picture's colour inside each shape), duo.py and zoom.py (enlargements with ruler), put.py (replaces lines in shapes.py), shapes_v1/v2/v3.py, make_v2/v3.py, woman_v2.json, woman_v3.json.

## Decided
- What she covers of the reference picture: x 887 to 1498.5, y 19.2 to 697.5 pixels = shares x 0.530 to 0.896, y 0.020 to 0.741. z 1 = y 19.2, z 0 = y 697.5, x 0 = pixel 1192.7. Below about y 600 to 660 the picture fades out; the hem is my own.
- Tones after measured brightness (0.55 R + 0.45 G): up to 155 `deep` (hair, dark folds, inside of the collar, ink lines), 160 to 183 `mid` (half shadow, outer collar, jaw shade, upper lip, ear), from 190 `light` (skin, lit cloth), `line` = white of the eye, threads, edges of the earring, rim light. Two exceptions for the sake of the form: the underside of the hand (197) is `mid`, wedge_e beside the shoulder (160) is `deep`. So hair and dark folds have one tone; in the picture the hair is darker.
- Hidden by the bridge (left), the round roof (right), the low houses (foot): drawn on by hand.
- Not taken over: rings of light, fine grid, rain, houses. Rings are in `rings`, measured from the picture; `flat` is the full height of the ellipse and negative, because one looks up at it (as in the hologram engineer's figures.py). The top ring is left out (it would cross her eyes), the next one lies 10 px lower than in the picture, so that it never glides over her mouth. The rings are centred on x 0; in the picture they sit up to 80 px further left.
- Bends (3 of 4 allowed): hairpin with tags 2.5 degrees in 5.5 s (moves the bun loop by about 1 px too), head 1 degree in 11 s, hand 1.5 degrees in 9 s.

## Good
- Silhouette, face, ear, hair, hand and folds sit on the picture: nine tenths of the fitted edges within 0.3 px (check.py, before version 3).

## Still weaker than the reference picture
1. Right shoulder (x 1090 to 1160, y 270 to 400): the folds valley, wedge_d, half_r and the light strip between them look nervous and angular. Draw calmer, fewer shapes.
2. Long edges of the cape show slight corners at 1400 px (dark_left, arc, wedge_e, strip III): smoother curves, points better spread.
3. Hem: tiny leftovers at the steps (about x 950, 978, 1050, 1292); the steps could be softer.
4. With the coral colours of figure.py she is darker and browner than the picture. That is the palette, not the drawing. Colours that match the picture (opaque): deep #8c5a63, mid #dc7468, light #fa9172, line #ffc49a.
5. Points are almost used up: save them on straight edges and spend them on small round shapes.

## Not checked yet
- Face, hand, ear and pin of version 3 at full size beside the picture; the overlay (`over`); the bends at several times by eye; 700 px size; the figure in the game's own hologram.

## Next steps
1. Repair 1 to 3, then spread the points anew (5).
2. Round 3: face and hand at full size, side by side and overlaid, repair, again.
3. Look at the bends at 5 or 6 times, at 700 and 1500 px.
4. Final show_woman.png and compare_woman.png, these notes, report through SubagentHandback.
