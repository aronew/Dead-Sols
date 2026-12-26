# Tiger, notes

- 20:04 cut off by the usage limit, went on after the reset.
- Done: enlarged pieces of the reference picture in work/ (tiles.py = grid, tick.py = ticks on the margin). Every edge can be read.
- Plan: no automatic trace. All curves set by hand as splines in picture pixels (work/draw.py), tones cut from each other with shapely, written by figure format.
- 21:15 pen.py (splines, fine-fit onto the picture, tapered strokes; fits kept in work/fits.json), body.py (all body curves, checked with check_body.py -> work/o1..o8.png: they sit on the edges).
- Decided: x 0 = middle of the bounding box, z 0 = near forepaw (y 391), z 1 = top of the shoulder (y 51). Feet: near fore 391, far fore 384, near hind 373, far hind 359 (the picture sees the animal a little from the front, so its hind feet stand higher).
- Next: head.py (face, ears, whiskers), feet, then make.py (cutting, file), compare.py.
- 21:20 make.py runs (4 to 9 s) and writes tiger.json: PAINT list (painter's order) -> one net of edges -> crumbs to neighbours -> thin.py (few points where it is straight) -> file. zoom.py draws a part of the figure large, beside the picture ("side").
- Now: comparing region by region and correcting (head first, then paws, trunk, tail). Points must end under 6,000 (tolerance FINE in make.py, about 0.08).
- 21:55 Second round of repairs done: one unbroken contour per limb, feet drawn on with toe lines, hock and far hind leg in measured tones, thinning weighted by contrast (MOST in make.py). tiger.json is valid from here on (5,709 points).
- Open: broken shapes / slits in the checker, comparison pictures (compare.py), bends, rings, third look at face and tail.
- 22:35 Third round: stubs of stripe ends under the contour removed (far_out in make.py lets hidden edges run on), crumb cleaning rewritten (a piece that hangs together with its own tone stays), groin and belly line measured again, neck strip, cheek stripe, shoulder boundary corrected. measure.py compares every edge with the picture (half within 0.25 px, nine of ten within 1.0 px, the rest are hidden parts, rings of light and towers). figure.py: 0 broken, 0 over each other, 0 slits.
- work/tile.py puts several places on one sheet, picture beside figure.
- Open: bends, rings, compare_tiger.png, show_tiger.png, last look.
