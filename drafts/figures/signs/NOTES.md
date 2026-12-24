# Signs and posters: working notes

Folder: SW/figures/signs. Tools: `lib.py` (curves through hand-set points, strokes that taper, cutting, comparisons). One script per figure: `draw_NAME.py` writes `NAME.json`, `compare_NAME.png`, `show_NAME.png`. Working pictures in `work/`.

## Decided
- Everything is drawn in pixels of the owner's picture and turned into shares of the height at the end, so the figure lies exactly over the picture.
- Signs keep the slant they have in the picture (they hang on the side of a tower). For a wall seen from the front there is a second file each, `rain_moon_front.json`, `sea_city_front.json`.

## State
| figure | state |
|---|---|
| rain_moon | done (3 rounds). Strokes by hand in `letters.py`: 電 機 after the picture, 雨 月 new in the same hand |
| sea_city | done (3 rounds). Strokes by hand after the picture |
| kai | done (3 rounds). Arcs read off the picture unrolled along its ellipse, letter traced and fitted with long curves |
| arm | done (4 rounds). Whole bodies cut from each other with even gaps; the gaps are open, the board shows through |
| bowl | done (3 rounds) |
| android | open |
| android_small | open |
| hand | done (6 rounds). Hand, wrist, forearm; the plinth is not in the figure. Fingers from middle lines, cut at the joints |

## Colours of the picture (for the palette rows)
- rain_moon: deep #44474d (frame), mid #5d626a (its side), light #fbc283 (cream), line #3b3733 (letters); wall behind #26394b
- sea_city: deep #2c6288 (glass), mid #7ccfdd (top bar, cut bar), light #a9e7ec (letters, two bars), line #8fe0f0 (tube on the left edge); wall behind #17334a
- kai: mid #edc4a4 (short dashes), light #fad9a4, line #fff0cf (thin rim). Inside the ring the sky is a little darker and browner (#80687a against #8b7096): a faint halo does that, it is not in the figure
- bowl: mid #cf9b6c (body), light #e6a883 (rim, foot, steam); cloth behind #7f352d
- arm: deep #6d3a36 (the red), mid #90615a (faint lines along the tubes), light #dfb490 (highlights, may be the board's own colour); board behind #c9a077
- hand: deep #87705c (shade), mid #d2a27a (main), light #f6d8a0 (lit), line #2c1b10 (ink); warm glass behind #99673a, sill #e79a45
