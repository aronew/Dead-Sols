# Signs and posters: working notes

Folder: SW/figures/signs. Tools: `lib.py` (curves through hand-set points, strokes that taper, cutting, comparisons). One script per figure: `draw_NAME.py` writes `NAME.json`, `compare_NAME.png`, `show_NAME.png`. Working pictures in `work/`.

## Decided
- Everything is drawn in pixels of the reference picture and turned into shares of the height at the end, so the figure lies exactly over the picture.
- Signs keep the slant they have in the picture (they hang on the side of a tower). For a wall seen from the front there is a second file each, `rain_moon_front.json`, `sea_city_front.json`.

## State
| figure | state |
|---|---|
| rain_moon | done (4 rounds). Strokes by hand in `letters.py`: 電 機 after the picture, 雨 月 new in the same hand. All eight letters counted stroke by stroke against the font (ipag.ttf); a missing dot in 機 was found that way and added |
| sea_city | done (3 rounds). Strokes by hand after the picture |
| kai | done (3 rounds). Arcs read off the picture unrolled along its ellipse, letter traced and fitted with long curves |
| arm | done (4 rounds). Whole bodies cut from each other with even gaps; the gaps are open, the board shows through |
| bowl | done (4 rounds). The three lines of steam follow their measured middle lines |
| android | done (6 rounds). Skull line measured, face and body curves by hand; the back below the shoulder, forearm and hip are invented (hidden by houses in the picture); very small nod in `bends` (1 degree, 11 s) |
| android_small | done (3 rounds). Outer contour measured; cap line, earpiece, closed eye, neck joints and the rings of the waist are added, the picture shows only a pale silhouette with five soft lines; very small nod in `bends` |
| hand | done (6 rounds). Hand, wrist, forearm; the plinth is not in the figure. Fingers from middle lines, cut at the joints |

## Colours of the picture (for the palette rows)
- rain_moon: deep #44474d (frame), mid #5d626a (its side), light #fbc283 (cream), line #3b3733 (letters); wall behind #26394b
- sea_city: deep #2c6288 (glass), mid #7ccfdd (top bar, cut bar), light #a9e7ec (letters, two bars), line #8fe0f0 (tube on the left edge); wall behind #17334a
- kai: mid #edc4a4 (short dashes), light #fad9a4, line #fff0cf (thin rim). Inside the ring the sky is a little darker and browner (#80687a against #8b7096): a faint halo does that, it is not in the figure
- bowl: mid #cf9b6c (body), light #e6a883 (rim, foot, steam); cloth behind #7f352d
- arm: deep #6d3a36 (the red), mid #90615a (faint lines along the tubes), light #dfb490 (highlights, may be the board's own colour); board behind #c9a077
- hand: deep #87705c (shade), mid #d2a27a (main), light #f6d8a0 (lit), line #2c1b10 (ink); warm glass behind #99673a, sill #e79a45
- android: deep #626c89 (cap, throat, dark bands), mid #a6cdbc (pale green body), light #bfbdca (face, earpiece), line #d2f4dc (mint contour); screen behind her violet #8e7097 above to #8988aa below
- android and its screen: in the picture the screen goes, in shares of the figure's height from the figure's middle, from x -0.137 to +0.121, its top edge from z 1.084 (left) to 1.048 (right), its foot at z 0. Nose and chin stand out over the right edge, as in the picture
- android_small: deep #b892ad (soft dark lines), mid #d9b9ce (body), light #e3c7da (face, arms, front of the neck), line #f3deeb (rim); pink screen behind her #b18aac above to #d2a8c6 below
- android_small and its screen: in shares of the figure's height from its middle, x -0.158 to +0.167, top edge z 1.256 (left) to 1.221 (right), foot at z 0
- arm and its board (not in the figure, build it as a box): in shares of the figure's height, cream board x -2.719 to +2.466, z -0.112 to 1.120; outer edge of the frame x -2.836 to +2.573, z -0.229 to 1.246; screws at (-2.652, 1.060) (2.384, 1.051) (-2.652, -0.062) (2.393, -0.058); frame about #64463c

## Changed at the end in `lib.py` (all ten files were rebuilt with it)
- `resolution(high)`: curves are cut by the size of the figure in the picture; before, small figures showed corners of a polygon when enlarged
- `make`: cuts first, thins every shared border once, closes hairline gaps, and reports gaps

## Open (stopped here at the coordinator's word)
- arm: four tiny hooks at rounded corners of thumb and palm, at (0.811, 0.881) (0.873, 0.829) (1.019, 0.842) (1.046, 0.464); `_fillet` in `lib.py` rounds as if the neighbours were straight. Seen only when very large
- `work/hooks.py` also lists places in both androids, the hand and the signs; most are probably tips of lines meeting an edge, they were not looked at one by one
- Nothing was tried in the game itself
