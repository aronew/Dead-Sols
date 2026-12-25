"""joints.py COPY ROOM,ROOM~,… : the spots on both sides of every joint, for tour.sh/tour.tscn (x,row,dir;…), and where every room begins"""
import json, sys
c, rooms = sys.argv[1], sys.argv[2].split(','); x = y = 0; out = []; prev = None
for n in rooms:
    r = json.load(open(f'{c}/game/rooms/{n.rstrip("~")}_01.json')); w = len(r['grid'][0]); a, b = r['left'], r['right']
    if n.endswith('~'): a, b = b, a
    if prev is not None:
        y = y + prev - a; out.append(f'{x - 4},{y + a},1'); out.append(f'{x + 4},{y + a},1')
    print(f'{n}: x {x} to {x + w}, begins at row {y}', file=sys.stderr); x += w; prev = b
print(';'.join(out))
