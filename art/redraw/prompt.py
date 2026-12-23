"""Writes the words that go with a layout sheet to the image model.

  python3 art/redraw/prompt.py tech chop

Send two pictures with them, in this order: the sheet from art/redraw/layout.py, then the character's model sheet. A third
picture does harm: the model starts to copy poses from it.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
NUMBER = "zero one two three four five six seven eight nine ten eleven twelve".split()

FRAME = """Reference image 1 is an animation layout: {n} rough {rough}, {top} in the top row and {bottom} in the bottom row, on a flat pale grey-green ground. Reference image 2 is the model sheet of the character.

Redraw image 1 as {n} finished key animation drawings. Every {one} becomes the character from image 2, drawn by a master animator. The composition of image 1 stays exactly as it is: the same {n} figures in the same {n} places, same size, same pose, {points} at the same points, the same lean, the same direction. The figures face {way} and {motion}. A finished drawing laid over the layout must line up with it.

Improve only the drawing: {looks}

{props}

Drawing: one crisp, even, near-black ink line, as thick as the lines in image 1 and equally thick in all {n} drawings, few interior lines. Every surface is one completely flat colour plus one darker flat shadow shape with a hard clean edge, the same colours as in image 2, light from the upper left in all {n} drawings. No gradients, no texture, no glow, no soft shading, no paper grain.

Background: one completely flat pale grey-green colour, #aab8af. No ground line, no shadows on the ground, no text, no labels, no frames, no speed lines, no extra figures."""


def words(who, sheet, count):
    c = json.load(open(f"{HERE}/{who}.json"))
    w = c["words"]
    cols = c.get("grid", [5, 2])[0]
    top = min(cols, count)
    return FRAME.format(n=NUMBER[count], top=NUMBER[top], bottom=NUMBER[count - top], way="left" if c.get("mirror") else "right",
                        rough=w.get("rough", "mannequin poses of one figure"), one=w.get("one", "mannequin"),
                        points=w.get("points", "the head, shoulders, hips, elbows, hands, knees and feet"),
                        motion=w["motion"][sheet], looks=w["looks"], props=w["props"])


if __name__ == "__main__":
    who, sheet = sys.argv[1:3]
    lay = json.load(open(f"{HERE}/../../build/redraw/{who}/{sheet}.json"))
    print(words(who, sheet, len(lay["cells"])))
