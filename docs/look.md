# The look

Clean means decided. Every pixel is one flat colour, a line, or nothing.

1. **Two tones per surface.** One lit, one in shadow, with a hard border between them. No gradients on objects, no blur, no soft glow.
2. **Lines have weight.** Outlines are thick, folds and edges inside are thin, and hatching appears only in shadow.
3. **Distance is colour, not blur.** Each layer further back is pulled closer to the colour of the sky. The layer you play on is never pulled, so it always has the strongest contrast.
4. **Colours have jobs.**
   - Gold belongs to the hero.
   - Crimson means danger, and nothing else on screen may use it.
   - The world is teal, indigo and cream. Enemies are plum and bone.
5. **Light has edges.** Lamps are stacked flat discs, sun rays are flat wedges, and mist is flat sheets behind the walkway.
6. **Drawings are held.** The game runs at 60 steps a second, but each drawing stays up for several steps. Wind-ups hold long, blows snap.
7. **Effects are drawn too.** Swings are crescents, hits are ink stars, getting hurt is a frame of torn teeth. All flat, all with an ink edge.
8. **Leave air behind the fight.** Busy scenery belongs high up or far away. Behind the hero there is pale mist.

## Sizes

| | |
|---|---|
| One cell | 72 pixels at 1080p |
| Screen | 15 cells high, 26.7 to 35.6 wide, depending on the window |
| Hero | 2.2 cells tall |
| Sprites | drawn at 144 pixels per cell, twice the size they appear at 1080p |

## The hours

Rooms are painted once, at noon. The other hours are colour maps in `game/art/hours.json`: brightness in, colour out. Flat colour makes this possible, and it means every new room gets four moods for free.
