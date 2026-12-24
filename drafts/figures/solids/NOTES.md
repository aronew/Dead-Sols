# Solids and drawings of light: notes

Task: crane, globe, globe_ring (kind "solid"), arcs, waves, aircraft (kind "flat"). Pictures: loc/harbour.png, loc/towers.png.

## Tools here
- figure.py: copy of SW/bin/figure.py. New: faces as {"at": [...], "tone": "mid"}; checks for solids (flat faces, two faces in one spot, fan of triangles, unused points);
  --near (only the nearest faces show, hidden lines hidden); --below 16 (seen from 16 degrees below).
- sheet.py: a solid from many sides on one sheet. compare.py + compare_NAME.py: beside and over the owner's picture.
- crane_measure.py, corners_look.py: how the corners of the crane were measured.

## State
- crane.json done (version 5): 40 points, 32 flat faces, 60 lines. Built by crane.py. compare_crane.png.
- next: globe, globe_ring, arcs, waves, aircraft.

## Decided
- Crane: the picture is a pure side view of an upright crane with two like halves. Both raised wings cover each other there (the one big wing of the picture),
  the long low shape is body and tail. So the outline is the picture's at turn 0 (and mirrored at 180), and it is a whole crane from every side.
  Two layers of the kit's cyan (near and far half) give the picture's colours almost exactly.
- Few faces keep a fixed tone (front of the hump, gusset at the foot); all others follow the light and have the picture's tones from -5 to +5 degrees.

## Open
- globe, globe_ring, arcs, waves, aircraft
