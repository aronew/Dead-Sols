# Notes, harbourb (angle: adventure first)

Paused by the coordinator on Dec 24, about 21:20. x = columns (room is 85 wide), heights in cells, 0 = the deck of the owner's picture.

## The adventure in ten lines
Idea: the giant woman is a magic lantern picture, and this place is the house that throws her: a lantern on stilts, wide lens mouth at the left, narrow lamp end and chimney at the right.

1. x 0-23, height 0, THE OWNER'S PICTURE: wet deck, pier at the left, round building with the cyan crane, the coral woman at the right (depth 30, x 15.7-36, foot -0.1, top 20.9) with her open hand held out.
2. x 23-38, height 0 to 2, SLOPE AND FORECOURT: her hand now hangs straight over the foot of a lift. TURN 1: the pylon of a footbridge (x 38-39, up to 19) closes the deck. The bridge is high because masts pass under it, so the way goes up.
3. Lift A, x 34-38, 2 up to 19, THE HAND (first moment, the woman met from very near): a glass tray rises in front of her, through her hand, and stops with the open palm under the heroine's feet. The giant's face, as large as the heroine, looks right at her.
4. x 39-57, height 19 to 21, FOOTBRIDGE over black water. It passes above the later leap. A coral beam comes out from under the roof ahead and runs back to the giant: "the light comes from that house".
5. x 57-77, height 21 falling to 18, ROOF: a second crane of light stands over it, and in a glass box below turns the small paper crane that makes it (this prepares the surprise). TURN 2: the chimney (x 81-85) closes the roof; beside it the lamp hatch is open (x 77-81), 7 down over two lens crates.
6. x 81-64, height 11, LAMP ROOM, now to the left: a great hot lamp behind her way, its light runs ahead of her.
7. x 64-55, height 9, LENS HALL, THE DOLL (second moment, the surprise): in the beam stands a doll no bigger than the heroine, the same woman, same pose, moving in the same moment as the giant one sees through the lens mouth.
8. x 55 to about 43, from 9 down to -6, THE LEAP (third moment): the floor ends because the light has to get out. She leaps out of the lens towards the held-out hand, 15 down to the low quay at the black water, where all lights stand on their heads. The goods hoist (lift B, x 51-55) is the slow way down. TURN 3: the pylon closes the left, the quay runs back under the house.
9. x 39-73, height -6, moon bridge at -4 (x 63-67), QUAY under the house: boats with lamps, tall pillars, the round arch and its reflection make one full circle.
10. x 73-85, height -6, BOAT STOP AND WAY OUT: lamps in a row and a third crane of light far off to the right. The cyan crane is the guide mark all along: never two in one picture, so it seems to fly ahead of her.

Turned room: in at the quay, hoist 15 up into the lens, doll, lamp, crates and hatch up, roof with the crane, along the bridge towards the giant's face, on to her hand, and from there the long leap, 19 down to the deck of the owner's picture (or lift A), out through that picture.

## Checked (room file game/rooms/harbourb_01.json, written by plan.py)
- ways.sh: both ways round "door reached", 154 of 154 places, stuck 0.
- skips.sh: walls on the deck, bridge, roof, hatch landing, lamp room, hall, moon bridge and last quay all stop her, both ways round. A wall in ONE column of a lift shaft (x 36, x 53), of the hatch (x 78) or at x 47 on the quay does not stop her: she rides, or passes beside it.
- nolift.js (lifts taken away): the normal room cannot be crossed without lift A, the turned one not without lift B. The other lift is each time only the slow way beside the leap.
- By the heights in plan.py floors over each other are 7 or more apart (lamp room 11, roof end 18).

## Not checked, not done
- The hand under her feet, and doll and giant in one picture, are only calculated, not drawn. That is the biggest risk of the plan.
- No sketches, no spots, no birds, no plan.md, no map.png in SW/out/harbourb. First rough map: pics/map1.png.

## Weak so far
- The hand fits exactly only when she stands on the tray (x about 36.5) looking right. In the turned room, looking the other way, it lies about 2.5 cells ahead of her.
- The quay after the leap is about 40 cells long and could be dull; the moon bridge has to carry it.
- In the turned room the last hop out of the hatch is 3 up (second jump).
- The turned room does not show the giant in its first picture, only from about the moon bridge on, hand first.

## Decided for the depths
- Promenade edge 20, people 22, round building and pavilion about 24, giant 30, teal sign 33, dark tower behind the giant 36, far towers 55 and more. Doll x about 61.5, depth 4.5. The beam must not show in the owner's picture (only from x 55 to about 38).
- No crane lands on her hand, no lightship (the ferry has the boat), no boat tower (the car park has the ramps).

## Next, if continued
1. sketch.py with the game's camera: prove the hand, the lens mouth with doll and giant, the leap, both ways round.
2. Spots (12 to 16), birds (about ten groups), second look at the quay. 3. plan.md and map.png.
