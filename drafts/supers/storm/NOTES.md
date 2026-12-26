# Red Storm: how it would play (a proposal, nothing of it is built or tried in the game)
1. One press when the meter is full (it fills with kills). About 3.5 seconds in all; nothing can hurt her in that time.
2. 0.0-0.5 s (beats/1): she drops low, her sash grows and rises, the street falls into violet. Enemies' blows stop in mid-swing.
3. 0.5-1.0 s (beats/2): she turns on one foot, the sash snaps out flat like a blade. Reach: the whole screen to both sides, about 6 cells up. Everyone is lifted, arrows and bullets are blown away.
4. 1.0-2.8 s (key.png): the ribbon winds up out of the picture, she is up there with them. The player steers: push a direction and hit, she flies to the next enemy that way and cuts. Four to six cuts; no input = she picks the nearest.
5. 2.8-3.1 s (beats/3): the last cut, gold, down through everybody. For two or three frames the game's own black-and-red flash.
6. 3.1-3.5 s (beats/4): everything falls, the sash shrinks back, the street gets its colours again.
7. Small enemies (tech, wire jack, archer, drone, riot shell): cut apart. Big ones (press walker): lifted lower, lose about a third of their life, then kneel stunned for 2 seconds. Bosses: not lifted, only hurt and pushed back.
8. Low ceilings: the storm goes as high as there is room, the cuts then happen lower and closer together.
9. The game already has: the sash as a drawn ribbon (sash.gd), crescents, dark place / negative / ink frames, bodies that split, oil and blood, all of her poses shown here, all enemy drawings shown here.
10. New: the wide ribbon in true perspective (these scripts draw it; in the game a mesh strip with a flat two-tone shader), the violet street, tumbling enemies (their stagger and death drawings, turned), flying stools, tiles and lanterns, the meter.
11. Worth drawing new for the game: her rising spin (6-8 poses) and one or two more air cuts, so she does not repeat herself.
12. Files: key.py and beats.py draw the pictures with stage.py, scene.py, light.py (light tied to the ribbon, cut faces, sweeps, hit flash), fxs.py, lib.py, ras.c; all.py lays them side by side; plates/ holds my own dry evening pictures of the old town (plate.sh made them); before/ holds the first version.
   `python3 key.py 3840 key.png` (third argument `black`: the ribbon alone), `python3 beats.py N 2560 beats/N.png`, `python3 all.py key.png 'beats/%d.png' all.png`.
13. The storm in the pictures: beat 1 a snake of cloth, beat 2 a flat ring, key one wide spiral with her in its eye, beat 3 a tall narrow twister. Red light on the floor round her in beats 1 to 3 says: this is hers.
14. Left out on purpose: red afterimages of her (they pull the eye off her) and blood sprays in beat 3 (they get lost beside the red ribbon).
