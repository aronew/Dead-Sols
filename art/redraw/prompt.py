"""Writes the words that go with a layout sheet to the image model.

  python3 art/redraw/prompt.py tech chop

Send two pictures with them, in this order: the sheet from art/redraw/layout.py, then the character's model sheet. A third
picture does harm: the model starts to copy poses from it.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from layout import spec_of  # noqa: E402
NUMBER = ("zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty").split()

FRAME = """Reference image 1 is an animation layout: {n} rough {rough}, {rows}, on a flat pale grey-green ground. Reference image 2 is the model sheet of the character.

Redraw image 1 as {n} finished key animation drawings. Every {one} becomes the character from image 2, drawn by a master animator. The composition of image 1 stays exactly as it is: the same {n} figures in the same {n} places, same size, same pose, {points} at the same points, the same lean, the same direction. The figures face {way} and {motion}. A finished drawing laid over the layout must line up with it.

Improve only the drawing: {looks}

{props}

Drawing: one crisp, even, near-black ink line, as thick as the lines in image 1 and equally thick in all {n} drawings, few interior lines. Every surface is one completely flat colour plus one darker flat shadow shape with a hard clean edge, the same colours as in image 2, light from the upper left in all {n} drawings. No gradients, no texture, no glow, no soft shading, no paper grain.

Background: one completely flat pale grey-green colour, #aab8af. No ground line, no shadows on the ground, no text, no labels, no frames, no speed lines, no extra figures."""


def rows_of(cells):
    """How many stand in every row: [7, 6]"""
    tops = [q["cell"][1] for q in cells]
    return [tops.count(y) for y in sorted(set(tops))]


def told(c, cells, cols):
    """What the figures do, row by row, from the words the file has for every move."""
    moves, out = c["words"]["moves"], []
    at = 0
    for r, wide in enumerate(rows_of(cells)):
        line, k = [], 0
        row = [q["poses"][0][0] for q in cells[at:at + wide]]
        at += wide
        while k < len(row):
            n = 1
            while k + n < len(row) and row[k + n] == row[k]:
                n += 1
            line.append(f"{NUMBER[n]} moment{'s' if n > 1 else ''} of {moves[row[k]]}")
            k += n
        out.append(f"Row {r + 1}, from the left: {'; then '.join(line)}.")
    return " ".join(out)


def words(who, sheet, cells):
    c = spec_of(who)
    w, count = c["words"], len(cells)
    cols = c.get("grid", [5, 2])[0]
    full, rest = count // cols, count % cols
    if count <= cols:
        rows = "in one row"
    elif count <= 2 * cols:
        rows = f"{NUMBER[cols]} in the top row and {NUMBER[count - cols]} in the bottom row"
    else:
        rows = f"in {NUMBER[full + (rest > 0)]} rows of {NUMBER[cols]}" + (f", only {NUMBER[rest]} in the last row" if rest else "")
    if any(n not in (cols, rest) for n in rows_of(cells)):             # packed closely (layout.py)
        ns = [NUMBER[n] for n in rows_of(cells)]
        rows = f"{ns[0]} in the top row and {ns[1]} in the bottom row" if len(ns) == 2 else f"in {NUMBER[len(ns)]} rows, from the top: {', '.join(ns)}"
    motion = w["motion"][sheet] if sheet in w.get("motion", {}) else "show moments of fast movement. " + told(c, cells, cols)
    return FRAME.format(n=NUMBER[count], rows=rows, way="left" if c.get("mirror") else "right",
                        rough=w.get("rough", "mannequin poses of one figure"), one=w.get("one", "mannequin"),
                        points=w.get("points", "the head, shoulders, hips, elbows, hands, knees and feet"),
                        motion=motion, looks=w["looks"], props=w["props"]).replace("..", ".")


if __name__ == "__main__":
    who, sheet = sys.argv[1:3]
    lay = json.load(open(f"{HERE}/../../build/redraw/{who}/{sheet}.json"))
    print(words(who, sheet, lay["cells"]))
