"""python3 try.py NAME near far shape [extra line] : writes a variant of the ground at the lower hatch to pics/try/game/rooms/NAME_01.json
shape: none | box | fA,B : flat for A cells at height 8 from the near edge on, then a ramp down over B cells"""
import os, sys
R = '/tmp/claude-0/s/214224207069/scratchpad/sw/ferry/'
name, near, far, shape = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
s = open(R + 'plan_before5.py').read()
s = s.replace("g.fill(14, 37, LOUNGE - 1, LOUNGE) ", f"g.fill(14, {far}, LOUNGE - 1, LOUNGE) ").replace("g.fill(43, 61, LOUNGE - 1, LOUNGE)", f"g.fill({near}, 61, LOUNGE - 1, LOUNGE)")
old = "g.fill(43, 45, LOUNGE, LOUNGE + 1)"
assert old in s
if shape == 'none': new = "pass"
elif shape == 'box': new = f"g.fill({near}, {near + 2}, LOUNGE, LOUNGE + 1)"
else:
    a, b = map(int, shape[1:].split(','))
    new = (f"g.fill({near}, {near + a}, LOUNGE, LOUNGE + 1); " if a else "") + f"g.ramp({near + a}, {near + a + b}, LOUNGE + 1, LOUNGE, LOUNGE)"
s = s.replace(old, new)
if len(sys.argv) > 5: s = s.replace("save('ferry'", sys.argv[5] + "\nsave('ferry'")
s = s.replace("save('ferry'", f"save('{name}'")
s = s.replace("os.path.dirname(os.path.abspath(__file__))", f"'{R}pics/try'").replace("os.path.join(os.path.dirname(os.environ['REPO']), 'bin')", "'/tmp/claude-0/s/214224207069/scratchpad/sw/bin'")
os.environ['REPO'] = R + 'pics/try'
exec(compile(s, 'plan', 'exec'))
