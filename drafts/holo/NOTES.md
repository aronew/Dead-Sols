# NOTES holo (light one can see through)

Working copy of the engineer for holograms. Nothing outside SW/holo is changed.

## State
- Baseline: originals in build/before (art, docs, src, tests, rooms, some game/art, md5.txt), 26 pictures of station and car park in pics/before (1280x720, repeatable to the pixel).
- Untouched code rebuilt decks byte for byte: place.bin decks fea2392b..., decks_flip 5201b9d5... (mirror.png 8dcfa17b..., flip 5643af3e...).
- build.sh/tour.sh take the copy's name: for decks run REBUILD=1 bash art/place.sh decks here, never the helper with another name.
- 21:10 design done, code begins.

## Decided
- art/ink/figures.py (new) makes the meshes from art/source/holo/*.json, place.py only calls it. game/src/figure.gd (new) is one figure, holo.gdshaderinc + holo.gdshader + holo_depth.gdshader (light) and paint.gdshader (flat paint).
- A figure is an object of its own in the .blend with the property `figure`; the exporter hands on where it stands, not its faces.
- place.bin gets the new parts and the new keys of its head only when a place has figures.
- `flat` of a ring: its own height, as a share of the figure's height like all numbers. Below 0: one looks up at it, so its upper half is the front.
- Order in the picture: with holograms the lines and see-through patches of the room are split by depth (rank), the far city's lines come first while a hologram is in the picture. Without: as before.
- Comparing decks byte for byte needs the original palette: build/before/game_art/station/palette.json.

## Open
- everything but the design
