# The path

**In one line:** build it in Blender, ink it automatically, repaint in Krita the drawings people stare at, and play it in Godot.

Nine Sols looks the way it does because of flat colour, confident line and depth made with colour alone. Dead Cells plays the way it does because of tight timing, forgiving input and blows you can feel. Neither needs a fancy engine. Both need every drawing and every number decided on purpose, and a pipeline that makes changing your mind cheap.

Dead Cells took the same road: its 2D sprites came from 3D models. The difference here is that ours come out as ink instead of pixels.

## How each thing is made

| | Made in | Then |
|---|---|---|
| Hero, enemies, bosses | Blender: a simple model on a skeleton | Inked, then painted over in Krita |
| Rooms | A grid for the shape, Blender for the stone and scenery | Inked in seven layers, coloured by distance |
| Your own models | Any Blender model with ordinary materials | Drop it into a room or onto a character: it is inked to match |
| Swings, hits, dust | Drawn by code in Godot, in the same flat style | |
| Time of day | One colour map per hour | Nothing to paint |
| Feel | Godot, in steps of 1/60 second | Checked by a test after every change |

Three things make it hold together:

- **3D gives consistency.** The hat is the same hat in all 96 drawings, and a new swing starts from a handful of poses instead of a blank page.
- **Ink gives the style.** Blender never shades anything. It exports flat colour, shadow and edges, and the ink step draws the lines.
- **Hand painting gives the soul.** You repaint only the drawings that matter.

Pose first, paint last. A painted drawing stops following the 3D model, so finish the movement in Blender before you open Krita. Everything you have not painted keeps following the model.

## Build order

Each step ends with something you can play. Do not start the next one until the "done when" is true.

1. **One room that feels right.** *This is where we are.* Done when you play it and do not want to change the movement.
2. **The hero, by hand.** Paint over idle, run and the three swings in Krita. This is the biggest step left towards Nine Sols, because the eye never leaves the hero. Done when a still of the hero alone looks finished.
3. **A room library.** Ten to twenty rooms for the first area. A seeded generator joins them into a new map every run, following the rules in the roguevania kit. Done when three runs in a row feel different.
4. **More to fight with, more to fight.** Four weapons with their own rhythm, and six enemies that each ask a different question. Done when you have a favourite weapon.
5. **A boss.** One big, fully painted fight. Nine Sols is remembered for these. Done when you lose, and go straight back in.
6. **The run.** Choices between rooms, things you keep after death, a reason to go again.
7. **Second area.** Only now, when the tools have been proven on the first.

## What the pipeline cannot do for you

- **The hero's face and hands, and the bosses.** Automatic ink reads as clean, but not yet as drawn by a master. Those drawings need a person with a pen.
- **Taste.** The rules in [look.md](look.md) keep things consistent. They do not make them interesting.
- **Knowing whether it is fun.** A test can say the jump is 2.33 cells high. Only players can say it feels good.
