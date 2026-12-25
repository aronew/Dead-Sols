# People for the background: notes

Stopped here on request; what is done is enough for the first build. walker_a, walker_b, walker_c and the leaner come later.

Scripts: `lib.py` (curves, limbs, ink, cutting into tones, writing, pictures), `body.py` (how one walks, legs, shoes, arms), `umbrella.py` (writes the umbrella people), `cook.py` (`write` writes his five files), `pot.py` (pot, steam, the whole scene; run it after cook.py), `compare_umbrella.py`, `check.py` (numbers of every file, no pictures). Crops and trials are in `work/`.

## Done
- umbrella_man.json, umbrella_woman.json: 8 poses, beat 6, under 6,000 points each. Loop checked: `work/film_*.png` shows every pose where it stands on the ground; standing feet stay on their spot (both looked at).
- umbrella_man_far.json, umbrella_woman_far.json: the same poses drawn plainer, 2,000 points, for people under 150 pixels high (on the promenade they are about 62 pixels high at 1080p).
- umbrella_man_waits.json, umbrella_woman_waits.json: standing, two slow bends (upper body, umbrella).
- cook_shirt, cook_apron, cook_skin, cook_lines, cook_arm (.json): the cook. Draw them over each other in this order at the same x, z, high. The arm bends at the elbow and the wrist (3.1 s), the head nods (7.4 s, the same bend in shirt, skin and lines). show_cook.png, compare_cook.png (his, ours, our lines over his), compare_cook_place.png (put into his picture at true size).
- cook_pot.json (pot, ladle, box of chopsticks), steam.json (three hazes, three slow bends). Where they stand beside the cook is in "about". show_cook_scene.png, compare_pot.png.
- check.py over all 13 final files, every pose, bends at eight moments: broken shapes 0, tones over each other 0, slits at most .000006.

## Decided
- Tones of the dark people: deep = coat, near leg, hair; mid = umbrella, sleeve, lit edge of the coat; light = face and hands; line = far leg, shaft, thin strokes (the DARKEST tone here, not a bright one). For flat silhouettes give light the row of mid and line the row of deep.
- Colours in his picture (night): coat #1f374d, umbrella #2f4a68, face and hands #525b73, legs and strokes #13263a.
- One hand holds the umbrella (in the picture the umbrellas float), seen from the side as asked, so the umbrella stands a little in front of the head.
- x 0 is where the body stands, not the middle of the umbrella. z 1 is the tip of the umbrella: the man himself is .795 of the file's height, the woman .791.
- Speed: in "about" of each walking figure. goes must fit, or the feet slide.
- Cook: a bend moves everything beyond its point, so the working arm is a file of its own. Dark ink for borders, brown ink for folds (tone light of cook_lines). His hand holds long chopsticks and there is a bowl of noodles (in the picture: a fist and something white that cannot be read). The pale block on the counter became a folded cloth, the dark one the bow of his apron. Colours of every file are in its "about".

## For the builder of a place (read in the code of sw/holo, not tried in the game)
- Flat paint covers by depth, so the five cook files need five depths, a hair apart, the last one nearest: shirt y, apron y - .003, skin y - .006, lines y - .009, arm y - .024. The arm needs more because the game pulls the line tone .01 nearer. Not more than that, or the layers shift against each other at the edge of the view.
- All bends run by one clock, so the head stays whole over its three files.
- The game moves people smoothly (`goes`) but changes the pose six times a second. So the standing foot creeps by .07 of the height within a pose and jumps back (about 4 pixels at 62 high). Cure: let the position step together with the poses in `Figure.look`.
- S.figure has no mirror switch and all people walk to the right. For the left a mirrored file is needed (`mirrored` in art/ink/figures.py shows how).
- steam goes through S.hologram, a hair behind the pot. The palette needs all six rows steam_deep, _mid, _light, _line, _ring, _halo; the drawing uses only the first three. Give steam_line the look of steam_mid (then the fine net of the holograms hardly shows) and steam_halo alpha 0 (no glow).

## Open
1. walker_a (man, short jacket, hood, cap, hand in the pocket), walker_b (woman, pony-tail, skirt, shoulder bag), walker_c (mother in a long coat with a child at her hand): written down as `work/walkers_draft.py`, but NEVER RUN, only its syntax was checked. No walker_*.json exists. Next: move it to `walkers.py`, look at each at phases 0 and .25, repair, then `build` (8 poses, near and _far, film), strips, compare with `work/c_t_all.png` (people in the glass tube) and `work/c_b1.png` (people on the bridge), three rounds.
   In his pictures these people are one flat tone, seen from the front or half from behind: tube #466675 on pale glass. Palette `TOWERS` in lib.py.
2. leaner.json: not begun. Plan: from behind, turned a little to the right, forearms on a rail at about z .60, one leg crossed, no rail in the figure (say its height in "about"), one or two small bends.
3. Umbrella people: no strip_*.png of all poses, no show_*.png and no compare_*.png of its own per figure beside the files; compare_umbrella.png and compare_umbrella_place.png show them together.
4. figure.py was not run again on the final files (check.py was). Nothing here has been loaded in the game yet.
