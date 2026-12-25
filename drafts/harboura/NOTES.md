# NOTES harboura (angle: truth first)

## Done
- Read BRIEF.md, DISTRICTS.md, docs/rooms.md, look.md, market.md, place_kit.py, ways.js, skips.js, level.gd, lift.gd, tour.gd, plans of ferry, theatre, aquarium, store.
- Looked at harbour.png (whole and five enlarged parts in pics/c1..c5), station, car park (sheet, map, whole view, dusk).
- Measured every thing of the owner's picture (shares).

## Found out
- The owner's picture is true in perspective if the far promenade lies LOWER than the deck: people there are 1/5 of her size and their feet are at 82.5 % of the height.
  So: she stands on a high steel deck, behind it is a harbour basin with water, on the other side a low quay with people, about 7 lower and 42 cells away.
  The low quay of the last stretch has the same height, -7. One harbour, one water line.
- Topology: the deck starts at the left door, so a leap to the quay below it is only possible to the right of the place where the deck stretch ends. Way: right, back left above, right above that, leap, right.
- The game puts her FEET at 76 % of the picture (FEET := 0.76 in every copy; measured in out/decks/day/00.png), not at 72 % as BRIEF.md and where.py say. Eye 3.38 above her feet. All my numbers are for 0.76.

## Decided (concept)
- A water-bus harbour at night. Deck -> round terminal (hall) -> ramp along the round glass -> gallery -> lit glass skybridge back left over the deck, under the open hand of the coral woman -> glass lift at its left end -> open roof deck -> photo spot under the paper crane -> leap through the round opening of the disc roof -> low quay at the black water -> right, out.
- The gate from the hall to the quay is shut for the night (dark grey shutter, no light), so the way is up.
- "The crane lands in her hand": from the photo spot on the roof our near crane stands right over the open palm of the giant woman.
- Once from very near: the same woman life size as hologram hostess in the hall, and the near crane on the roof.
- Rejected: oculus over the hall, shaft in the left pier, grating in the deck (skips the place), lift that opens right into the run-up of the leap.

## Draft geometry (W 88, UP 27, DOWN 13; not checked yet)
deck 0-24 at 0; slope to 1 at 28; 1 to x 46; hall x 44-64; ramp 46-58 from 1 to 5; landing 58-64 at 5; wall 64-66; gallery and bridge slab 7-8 from x 26 to 55, camber 9; lift 1 x 26-30 from 8 to 16; roof x 30-57 at 16, slope 57-66 to 13, disc 66-68, opening 68-73, disc 73-75, lift 2 x 75-79 from -7 to 13, disc 79-81; quay 66-88 at -7; water -7.6; doors left 0, right -7.

## Open
- plan.py, room file, ways, skips, map, plan.md, map.png

## 21:20: geometry settled (plan.py runs, ways both ways: door reached, stuck 0)
- deck 0 (x 0-24), dips to -1 under the bridge (27-32), hall floor 0 (35-41), ramp 0 to 5 (41-56), landing 5 (56-60) with bench 6 (56-58), wall 60-61.
- gallery 8 (41-53), slope to the bridge 7 (37-41 / 30-37), lift 1 x 26-30 from 7 to 17, end wall 25-26.
- roof: balcony 16 (20-26) with parapet 17 (20-21), terrace 17 (30-33), roof 16 (33-41), slope up 41-45, crest 17 (45-53), slope down 53-65 to 13 = the bow.
- under the bow a terrace 9 (65-68) with bench 10 (66-68) and lift 2 x 61-65 from -7 to 9. Quay -7 from x 61 to 90.
- NO disc with opening any more: in the run-up or beyond the leap a lift catches her in mid air (tried with tools_own/try.js, which has the lift's own rules). Now lift 2 hides under the bow and never gets into the way.
- Leap: off the bow at a run she falls 20 cells in 1.33 s and lands at x 78.6 (with a jump 79 to 81). Turned: up by lift 2, bench, bow, roof, lift 1 is up in time because of the 1-high step at x 33, balcony, parapet, leap of 17 cells, lands 8 cells before the door.
- "Follow the cranes": three cranes (far one in the opening, ours on the roof, the next one far right), small cyan crane signs along the way. Beam with small rising cranes in the hall, it makes the big crane over the roof.
- Next: opening table with 0.76, storyboard (own little painter), plan.md.

## 21:55: storyboard works; decisions of the coordinator (this plan gets built)
- tools_own/paint.py (painter), figs.py (woman, crane, hero cut out of the owner's picture, only for sketches), place.py (the place as solids), story.py (views): `cd tools_own; PX=56 COL=1 python3 story.py ../pics/s01.png 01`. First sheet: pics/story1.png. The opening comes out very close to the owner's picture with the numbers of tools_own/opening.py.
- COORDINATOR: (1) every giant picture of light is thrown by something small and real, and the way leads past it. In the hall: no second hologram but a real mechanical greeting doll (porcelain and cloth, a little smaller than the heroine) in a ring of coral light in the round basin, a lens above or behind her; she lifts her hand in the same moment as the giant outside; doll and giant in one picture. At the foot of the beam lies one small folded paper crane. (2) follow the cranes, photo spot, leap off the bow, lift 2 under the bow stay. Few signs. (3) Sheet for the owner: 12 to 15 pictures in the order of the way, short plain caption under each (3 to 6 words), picture 1 as close to the owner's picture as possible, out/harboura/story.png, at most 2400 wide. Then plan.md, way.txt, room file, map.png, checks, report. No further alternatives. Leave tools_own as it is at the end (others may copy it).
- To do in the sketch: hall ground floor gets a closed calm wall where the doll would stand right before the giant's body; roof shell lifts to the back so that her face is free from the landing; slim portal; second boat dark; string of lamps from the bow down to the quay (shows the leap); turned views.
- Photo spot: plate at x 49.5 (normal), at x 52.8 (turned): crane foot over the giant's palm.

## 22:10: what I changed after the coordinator's decisions
- DISTRICTS.md section 9 (new, by the lead): doll no bigger than the heroine, moves exactly like the giant; paper crane from a small folded paper crane in a GLASS BOX; far city: its floor of the left door is at z 6 in AREA_city.py.
- Gallery slope moves from x 37-41 to x 41-45 (bridge 7 now reaches to x 41): so from the hall floor the giant's face stands free above the bridge slab, the doll below it (one picture).
- Glass roof behind the walkway of the roof (no solid shell): from the landing her face is free, from the roof a warm strip of light lies behind the rail. Walkway = ramp that winds round the outside of the glass drum.
- Paper crane in a glass box on a column 3 high at (49.9, y 6), in the cyan beam, beam goes through a round ring in the glass roof, big crane above, foot at x 49.95.
- Sketches use the real figures of SW/figures (woman.json, rain_moon, sea_city, crane, umbrella people) and the game's own sprites (read only from /home/user/Dead-Sols/game/art).
- Sheet: picture 1 large, 11 more, at the bottom the whole place with the way = 13 pictures.

## 22:40: geometry final (plan.py), painter rebuilt
- plan.py now has slope 41-45, stand roof boards 28-32 at 2, crates 70-74 (-6) and 71-73 (-5), shelter boards 82-86 at -4, 14 spots (none left of x 24: the first picture stays empty), 12 bird groups, dry. Checked: ways both ways "door reached, 168 of 168, stuck 0"; skips: normal every turn necessary; turned: deck, quay, slope, crest, roof necessary, bridge/gallery/ramp/hall/dip can be skipped by the leap (wanted, two ways). try.js: leap lands at x 78.2 (hold right), 79.4 (jump), 82.3 to 83.3 (double jump: on the shelter roof). Turned: lift 1 is up in time, leap lands at normal x 8.3.
- Lift 2's cabin must be low (2.8 high): the bow slab hangs 3 over its top stop.
- tools_own: paint.py (generic painter, docstring), figs.py (sprites, giant, doll, crane, people), place.py (this place), story.py (views, sheet). Figures: giant = woman.json with the owner's colours: x 34.95, y 60, z -5.73, high 38.9; far crane x -12.0, y 50, z 16.15, high 11.9; cream sign x 1.83, y 56, z 10.2, high 18.3; teal sign x 58.8, y 57, z 5.9, high 21.7.

## 23:05: story2.png (12 pictures of the way) looks good; being polished
- `python3 tools_own/story.py one N OUT.png [px]`, `way OUT.png`, `turned OUT.png`, `sheet OUT.png` (sheet with captions and the whole place still to write).
- Found by the pictures: from the hall floor the bridge slab hides the giant's hand (always, 7 cells between floors), face free; from the ramp both face and hand are free, doll below: that is the picture "doll and giant". Near crane only 3.8 high, else its tail covers her face at the photo spot. No people on the bridge between x 36 and 41. The doll's beam of light only 5 cells long (else it shows in the opening).
- For the builder: far round house: bands of windows slant because its floors are ramps (twin of ours); pavilion roof is a disc that is really tilted (near edge 4.4 higher), else one does not see its underside as in the owner's picture.

## 25 Dec: going on after the usage limit
- ORDER from the coordinator: first of all out/harboura/story.png (12 to 15 pictures, caption each, plain English a player understands, no cell numbers, no file names, at most 2400 wide). Then plan.md, way.txt, room file, map.png, checks both ways round, report in at most 20 lines (way in five sentences, numbers of the checks, what the builder must know, what is open).
- 05:40: out/harboura/story.png is SAVED and holds (13 pictures, 2400 x 3551; single pictures in out/harboura/story/01.png to 13.png). `python3 tools_own/story.py sheet OUT.png` makes it again (50 s). Small polish running (captions 11 and 12, places of the heroine in 2, 10, 12). NEXT: plan.md, way.txt, map.png, checks again, report.
- 06:10: story.png final (polished: people and bench on the bridge moved, soft light round the doll, captions 11 and 12). Looked at whole and in three parts: holds. NEXT: plan.md, way.txt, room file, map.png, checks, report.
- 07:00: room file has "area": "harbour"; way.txt written; out/harboura/map.png drawn. Checks on the final geometry: ways both ways "door reached, 168 of 168, stuck 0"; skips with walls up to the top: normal: every turn necessary; turned: deck, slope, crest, roof necessary, bridge/gallery/ramp/hall/balcony/terrace bench can be passed. try.js whole run with keys: normal door to door 1005 ticks (16.8 s), turned 737 ticks (12.3 s).
- figures/: woman_lifts.json (giant with a gesture one sees: hand 9 degrees, head 2 degrees in 12 s; 1.5 degrees would be 1 pixel on the doll), doll_cloth/skin/hair.json (same shapes, same bends: moves exactly like the giant), crane_still.json (spin 0: photo spot needs the side view). tools_own/dolls.py writes them.
- Found in the game code: the first room of a run has NO wall at its left door (scenery.gd _walls: from room 1 on), so the owner's pier belongs to the place itself, and harbour_gate should be made of the same concrete. In the turned room the same at the quay end: the place must close itself there.
- NEXT: plan.md, then report.

## 25 Dec, 06:00 (UTC): DONE
- plan.md is written and checked against the room file, place.py and the exact physics. story.png and turned.png drawn once more (rear ramp now ends at the head of the bridge, z 7, not at the gallery). map.png drawn once more.
- Room file: only the birds changed (10 groups instead of 12, as BRIEF.md wants). ways both ways: door reached, 168 of 168, stuck 0.
- Tried once more with exact physics: eight small steps off the bow (terrace, bench or quay, never the lift); four ways over the roof in the turned room (lift 1 is there each time).
- crane_still.json now has the three thin rings of the owner's picture.
- Open: nothing seen in the game; second pier at the quay end, rows of the holograms, mirrored walkers are for the builder (plan.md sections 4, 7, 9).
