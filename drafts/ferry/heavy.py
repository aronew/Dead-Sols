"""Which parts have the most faces, as triangles before shadows are cut. python3 heavy.py [how many]"""
import json, sys
import numpy as np
d = np.load('build/raw/ferry/place.npz', allow_pickle=True)
info = json.loads(str(d['info']))
names = [o.get('name', '?') for o in info.get('objects', info.get('obs', []))] or None
n = np.diff(np.append(d['start'], len(d['L']))) - 2
own = d['owner'][:len(n)]
t = {}
for o, k in zip(own, n): t[o] = t.get(o, 0) + int(k)
print(sum(t.values()), list(info)[:8])
for o, k in sorted(t.items(), key=lambda q: -q[1])[:int(sys.argv[1]) if len(sys.argv) > 1 else 40]: print(k, names[o] if names else o)
