"""All things of the owner's picture: their box in it (shares, measured on enlarged parts), the depth they get here, and where it stands in cells.
python3 opening.py prints the table of plan.md, chapter 2. story/place.py paints the first picture through at(), the same function."""
FEET, HIGH, WIDE, CAM = 0.76, 13.0, 23.1, 11.55                   # main.gd: const FEET := 0.76. (where.py and the brief say 0.72; measured in a picture of the game: 0.76)
F, EYE = FEET / 0.87, (FEET - 0.5) * HIGH                         # everything over the floor is taken 0.87 as large; the eye is 3.38 over her feet
POINT = dict(L=.215, R=.81)                                       # a house is made smaller round one point, so its parts keep together: left house, right house. S: a thing for itself. T: not made smaller
def at(x, y, deep, group):
    """a point of the owner's picture (shares from the left and from the top) at this depth: x and z in cells"""
    k = (16 + deep) / 16; a = POINT.get(group, x if isinstance(group, str) else group); f = 1 if group == 'T' else F
    Z = lambda q: EYE + (.5 - q * f) * HIGH * k
    return CAM + (a + (x - a) * f - .5) * WIDE * k, (Z(.51) * (.866 - y) / .356 if group in ('L', 'R') and y > .51 else Z(y))      # under the eaves a house is pressed together a little, so that it stands on our floor
TIGER = dict(x=34.5, y=70.0, z=9.3, high=25.3, wide=66.0)         # the hologram: its middle, depth, foot, height. Exactly the owner's spot and size
OVER = {"dark block on it": (28.0, 31.0, None, None), "**Ring with 改**": (None, None, 10.9, 17.8), "tower under the front paws": (None, None, None, 10.5), "screen with the android": (None, None, None, 7.6), "the android": (None, None, None, 5.6), "its head": (None, None, 12.6, 13.8), "pillar of the railway": (None, None, -1.0, 12.6), "lit green bridge between towers": (None, None, 9.0, 11.2), "**Gap**: road bridge": (None, None, -3.0, -1.6)}   # where the picture's answer is not taken, and why: plan.md
def place(name, s, y, g='S'):
    q = s[0], s[1]; m = (q[0] + q[1]) / 2 if g == 'S' else g
    (x0, z1), (x1, z0) = at(s[0], s[2], y, m), at(s[1], s[3], y, m)
    if s[3] >= .86 and 0 < y < 10: z0 = 0.0
    return [a if b is None else b for a, b in zip((x0, x1, z0, z1), OVER.get(name, (None,) * 4))]
# name, box (x0, x1, y0, y1), group, depth, colour, note
THINGS = [
 ("**Noodle stand**: opening", (.010, .193, .518, .866), 'L', 2.0, 'warm', "lit room, y 2 to 4, back wall `pane_lit`-like, two shelves, paper strips under the lintel (y share .65)"),
 ("counter, front of dark planks", (.010, .192, .757, .866), 'L', 1.5, 'wood', "pale top edge, no rim along the front (nobody stands on it)"),
 ("pot with steam", (.035, .076, .725, .757), 'L', 1.7, 'pot', "steam: three `goes` puffs"),
 ("chopsticks, bowls, chopsticks", (.026, .182, .728, .757), 'L', 1.7, 'pot', "at x shares .029, .150, .176"),
 ("cook", (.087, .130, .669, .757), 'L', 2.8, 'cook', "figure `cook`, white band round his head"),
 ("three stools", (.031, .162, .797, .866), 'L', 1.1, 'wood2', "each 0.6 wide, 0.8 high, at x shares .046, .098, .148; contact shadow"),
 ("red cloth with the bowl", (.024, .191, .568, .652), 'L', 1.8, 'red', "four strips, figure `bowl` on the second, `reads=1`"),
 ("lantern left", (.011, .044, .555, .640), 'L', 1.3, 'lantern', "with tassel to .667"),
 ("lantern right", (.1645, .1965, .555, .640), 'L', 1.3, 'lantern', "same"),
 ("tube lamp over the cloth", (.073, .150, .534, .547), 'L', 2.0, 'tube', "warm pool on the street under it"),
 ("awning of the stand", (-.02, .197, .464, .512), 'L', 1.0, 'rust', "rusty sheet, y 1.0 to 2.6, comes forward and down; no rim"),
 ("**Green shutter**", (.202, .383, .571, .865), 'L', 2.5, 'green', "15 slats, rust at x shares .31 to .37 near the ground"),
 ("box over the shutter", (.206, .389, .523, .563), 'L', 2.4, 'greend', "dark green sheet"),
 ("roof over the shutter", (.206, .435, .486, .523), 'L', 1.5, 'rust', "ends in a point to the right at .435"),
 ("parapet over it", (.269, .407, .446, .486), 'L', 3.0, 'stone', ""),
 ("end of the left house, pipes", (.389, .423, .518, .865), 'L', 2.5, 'plaster', "**house only y 2.5 to 5 deep here**, so that the gap stays as wide as in the picture; plaster off at .39 to .40, green foot"),
 ("wall of the upper floor", (-.02, .252, .361, .468), 'L', 4.0, 'plaster', "stains; pipe with two bends from the left to x share .15"),
 ("dark window", (.1325, .206, .367, .433), 'L', 3.9, 'dark', "four panes, not lit"),
 ("air conditioner", (.219, .268, .397, .475), 'L', 3.0, 'ac', "on two brackets, pipe to the wall"),
 ("upper tin roof", (-.02, .265, .337, .361), 'L', 3.5, 'rust', ""),
 ("roof block", (-.02, .157, .284, .340), 'L', 6.0, 'dark', "thin pipe rail to the right of it, to share .23, and one aerial at .222"),
 ("**Limb shop**: front wall", (.681, 1.04, .438, .866), 'R', 2.6, 'plaster', "y 2.6 to 10. Its left side wall runs into the picture: that is the slanted wall at .64 to .68"),
 ("meter box, low dark boxes", (.640, .670, .675, .866), 'R', 3.2, 'stone', "at the corner, moss at the foot"),
 ("three pipes", (.665, .700, .455, .866), 'R', 2.5, 'pipe', "down the corner, one bends off to the sign"),
 ("tin roof", (.628, 1.04, .404, .445), 'R', 1.5, 'rust', "y 1.5 to 9, corner runs back to the left"),
 ("attic box on the roof", (.800, .897, .361, .404), 'R', 4.0, 'stone', "with a vent"),
 ("upper storey", (.870, 1.04, .274, .404), 'R', 5.0, 'plaster', "dark window .945 to 1, own small roof"),
 ("dark block on it", (.948, 1.04, .218, .274), 'R', 7.0, 'dark', "thin rail on top to share .185. Moved a little to the right, so that the tail of the tiger stays free"),
 ("sign with the arm", (.741, .948, .461, .558), 'R', 2.3, 'cream', "figure `arm`, dark red on cream, three slanted bars, rusty frame"),
 ("shop front, frame", (.725, .948, .574, .865), 'R', 2.5, 'greend', "dark green steel"),
 ("window with the hand", (.7535, .842, .610, .777), 'R', 2.5, 'warm', "lit box, y 2.5 to 3.6, tube lamp at the top"),
 ("the glowing hand", (.7885, .811, .6535, .7555), 'R', 3.1, 'hand', "figure `hand`, on a dark plinth"),
 ("window with the computer", (.851, .938, .560, .777), 'R', 2.5, 'dark', "shelves, second tube lamp at .873 to .925"),
 ("old computer", (.884, .9395, .677, .777), 'R', 2.9, 'ac', "green screen `oldtown_glow`"),
 ("wall under the hand", (.735, .842, .785, .866), 'R', 2.45, 'plaster', "plaster off, stains"),
 ("telephone box on a post", (.9525, .9665, .690, .866), 'R', 2.4, 'ac', ""),
 ("right shutter", (.973, 1.06, .579, .865), 'R', 2.5, 'green', ""),
 ("**Gap**: road bridge", (.30, .75, .752, .797), 'S', 30.0, 'bridge', "runs through the whole room, x -60 to 150; piers under it at shares .455 and .565; lit tram"),
 ("tower under the front paws", (.440, .560, .400, .866), 'T', 68.0, 'tower', "top exactly under the paw"),
 ("screen with the android", (.480, .5395, .430, .866), 'S', 67.8, 'violet', "figure `android` in front of violet"),
 ("the android", (.483, .545, .460, .866), 'S', 67.6, 'android', "head to the right, pale green body down behind the bridge"),
 ("lit green bridge between towers", (.560, .640, .395, .440), 'T', 70.0, 'towerg', "bands of pale green windows"),
 ("small pink screen", (.605, .629, .597, .750), 'S', 60.0, 'pink', "the same figure in one pale tone"),
 ("tower right of the gap", (.635, .760, .285, .60), 'T', 62.0, 'tower', "two pairs of upright warm windows"),
 ("tower behind the hind legs", (.760, .870, .300, .60), 'T', 62.0, 'towerb', "one row of green windows at the top"),
 ("tower left of the gap", (.265, .377, .280, .60), 'T', 60.0, 'towerb', "warm and green windows, thin masts"),
 ("**Ring with 改**", (.183, .288, .109, .319), 'S', 30.0, 'ring', "hologram `kai`, amber, `reads=1`"),
 ("pillar of the railway", (.091, .1465, .150, .300), 'S', 18.9, 'deckd', "thick, square; stands behind the roofs"),
 ("its head", (.090, .169, .122, .183), 'S', 18.4, 'deckd', "slanted arms to both sides"),
 ("drain left, drain right", (.1375, .1905, .936, .968), 'S', -1.5, 'dark', "the right one at share .929 to .984"),
 ("rusty pipe on the dam", (.648, 1.05, .963, .978), 'S', -1.6, 'rust', "bends down at both its left ends, .648 and .70"),
]
if __name__ == '__main__':
    print("| thing | x | z | depth y | size here | note |\n|---|---|---|---|---|---|")
    for n, s, g, y, c, note in THINGS:
        x0, x1, z0, z1 = place(n, s, y, g)
        f = lambda v: f"{v:.1f}".replace("-0.0", "0.0")
        print(f"| {n} | {f(x0)} to {f(x1)} | {f(z0)} to {f(z1)} | {y:g} | {x1 - x0:.1f} x {z1 - z0:.1f} | {note} |")
