# Woman (coral hologram of the harbour): working notes

State (Dec 24, 21:10): first full drawing stands (all curves in shapes.py), round 1 of comparing done, repairs of round 1 under way. woman.json not written yet.

## How it is made
- `shapes.py`: every curve, set by hand in pixels of loc/harbour.png, back to front. `draw.py`: smooth curves through few points; a fit pulls each curve onto the real edge in the picture (moves the few points only, so it stays smooth). No raster tracing.
- `make.py`: cuts all shapes from each other (one map of faces, each face gets the tone of the topmost shape), so neighbours share every point; writes woman.json. `look.py`: picture and drawing in one box (side, over, lines, num).
- `work/fills.py`: the picture's real colour inside each shape. Fits of the curves are kept in work/fit.pkl.

## Decided
- Tones after measured brightness (picture, 0.55 R + 0.45 G): up to 155 `deep` (hair, dark folds, inside of the collar, ink lines); 160 to 183 `mid` (half shadow, outer collar, jaw shade, lips, ear); from 190 `light` (skin, lit cloth); `line` = the brightest thin things (earring, threads, white of the eye, rim light).
- Not taken over: rings of light, fine grid, rain, houses and bridge. The rings go into the field `rings`, measured from the picture.
- The bridge (left), the round roof (right) and the low houses (foot) hide parts of the cape: drawn on by hand, down to a clean hem.

## Round 1: found
- bun loop ends with a hard edge; a light spike in the collar; collar wedge under the front line missing; tip of the thin strand cut off; rim of the far lock uneven; cloth end by the pin too coarse; too many points (7600, limit 6000).
