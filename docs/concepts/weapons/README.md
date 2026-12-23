# Her weapons, on paper

Eight ideas for what she could fight with besides the katana. **All eight got a yes and are in the game**, on the keys 2 to 9. This is what they were made from. How a drawing became a weapon that can be played is written down in [docs/path.md](../../path.md#a-new-weapon).

![Five swords: giant sword, twin blades, long katana, whip sword, motor sword](swords.jpg)

![Three guns: laser cannon, red SMG, double-barrel](guns.jpg)

| Weapon | Four hits | Pace | Reach | What only it does |
|---|---|---|---|---|
| Giant sword | Rip up, full turn, leap, smash | Very slow | Long | Goes through shields. A swing she has started can't be knocked out of her |
| Twin blades | Crossing cut, low spin, wheel, slide through | Fastest | Very short | Small cuts that keep bleeding |
| Long katana | Draw, rising cut, cut down, back in the sheath | Waits, then strikes | Very long | The first cut out of the sheath hits hardest |
| Whip sword | Lash, ring, overhead, reel in | Medium | Longest of the swords | Hits on all sides, hooks light enemies and pulls them in |
| Motor sword | Thrust, rip up, swing around, full weight | Medium, it pulls her along | Medium | Hold the button and it keeps sawing |
| Laser cannon | Charge, fire, fire from the air, cool down | Slow, it has to charge | The whole screen | The longer the charge, the thicker the beam |
| Red SMG | Knee slide, somersault, shoot behind, reload | Very fast | Far | The only gun that fires during every move |
| Double-barrel | Point blank, blast jump, open it, on with the sword | Two shots, then reload | Very short | Throws enemies back and gives her one extra jump |

She carries one sword and one gun at a time. The one she isn't using hangs on her back.

## What is here

| | |
|---|---|
| `page/index.html` | The page that plays the drawings in rhythm, in rooms from the game. Open it in a browser |
| `page/hero/` | The drawings, cut out: four key poses, stance, weapon and run for each weapon |
| `sheets/` | The sheets they were cut from |
| `words.md` | What the image model was asked for |

In the files, the whip sword is called `segment`, the laser cannon `beam` and the red SMG `pistol`.

- **To change the rhythm or what happens on the stage,** edit `PLAN` in `page/index.html`. It lists every step of every weapon with its drawing, its length and its hits.
- **To change a drawing,** replace its picture in `page/hero/`. If the new one has another size, correct its numbers in the table `T` at the top of the script: width, height, the point on the floor under her (two numbers), 1 if there is a second picture without the swing, then middle and half width of her shadow.
- **The whip sword has no moves sheet.** The image service refused that one, so its four poses are put together from earlier drawings of her, with the blade drawn by a script.
- **Her proportions in the game stayed as they were.** These drawings make her a little taller and slimmer.

## What a yes cost

136.5 credits on Higgsfield for all eight: between 13 and 19.5 each, four to six sheets of drawings per weapon. That is far less than planned, because she was drawn without the weapon. A script lays it into every drawing, and moves that look the same with every weapon, like a roll, were drawn only once.
