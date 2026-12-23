# The look

A frame from an anime film: one thin line, flat colour, hard shadows, and nothing blurred. These rules were measured from the four pictures that set the direction.

1. **One line.** Outlines are 2.1 pixels wide at 1080p, lines inside a shape two thirds of that, far things a little less. Always near-black, always sharp, never thicker for effect.
2. **Two tones per surface.** One in the light, one in shadow, with a clean edge between them. No gradients, no glow, no texture.
3. **Shadows are shapes.** The sun stands high on the right, and its shadows cut across walls and floors as big diagonal shapes. They do more for a picture than any detail.
4. **Quiet surfaces, busy things.** Walls stay empty. Detail lives in rails, pipes, signs, cables and machines, and sits in groups with calm between them.
5. **Few colours, one red.** Every hour has a handful of muted colours. Red is saved for small things that matter: the sash, a stripe, a tree, a vending machine.
6. **Distance is paler colour.** Far things lean towards the sky. They are never blurred.
7. **Drawings are held.** The game runs at 60 steps a second, but every drawing stays up for two to eight of them. Wind-ups are held long, blows snap.
8. **Effects are drawn too.** Swings are crescents, hits are stars, water flies off the blade as drops. All flat, all with an ink edge.
9. **Colours say who.** Cream and teal belong to the hero's blade. Gold is the big cut. A red glint means a blow is coming.
10. **The biggest blow is staged like a film cut.** The place falls dark, one negative frame, a few frames of pure ink, then colour again. It is short and rare, and N switches it off.
11. **The screen stays free.** Life is five cream circles. Words appear only while they are needed.

## Sizes

| | |
|---|---|
| One cell | 83 pixels at 1080p, on the plane where the hero runs |
| Screen | 23.1 by 13 cells |
| Hero | 2.2 cells tall |
| Drawings | 144 pixels per cell, so they stay sharp on screens up to about 1870 pixels high |
| Camera | 16 cells away from the hero, a real camera, so near things slide past faster than far ones |

## The hours

A place is built once and coloured four times. All rooms of an area share one file of colours, `game/art/station/palette.json`. It holds one row for every material: in the light, in shadow, underside, ink. The first hour is painted by hand; `art/hours.py` works out the others from a few words per hour, such as which tint the light has, and every row can be overruled by hand. The change happens while you watch, so nothing has to load.

| Hour | Colours |
|---|---|
| Rain, 17:10 | Teal and warm grey, cream light, lit windows |
| Night, 23:00 | Blue, a big moon, warm lamps |
| Morning, 06:30 | Peach sky, long warm light |
| Noon, 12:00 | Pale green and cream, high contrast |
