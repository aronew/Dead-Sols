# Tiger, notes

- 20:04 cut off by the usage limit, went on after the reset.
- Done: enlarged pieces of the owner's picture in work/ (tiles.py = grid, tick.py = ticks on the margin). Every edge can be read.
- Plan: no automatic trace. All curves set by hand as splines in picture pixels (work/draw.py), tones cut from each other with shapely, written by figure format.
- 21:15 pen.py (splines, fine-fit onto the picture, tapered strokes; fits kept in work/fits.json), body.py (all body curves, checked with check_body.py -> work/o1..o8.png: they sit on the edges).
- Decided: x 0 = middle of the bounding box, z 0 = near forepaw (y 391), z 1 = top of the shoulder (y 51). Feet: near fore 391, far fore 384, near hind 373, far hind 359 (the picture sees the animal a little from the front, so its hind feet stand higher).
- Next: head.py (face, ears, whiskers), feet, then make.py (cutting, file), compare.py.
