"""How many triangles every part of a place has, before shadows cut them: python3 tools/parts.py village [how many] [only names with this in them]"""
import json
import os
import re
import sys

import numpy as np

root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
z = np.load(f"{root}/build/raw/{sys.argv[1]}/place.npz", allow_pickle=True)
o = json.loads(str(z["info"]))["objects"]
t = np.bincount(z["owner"], np.diff(z["start"]) - 2, len(o)).astype(int)
word = sys.argv[3] if len(sys.argv) > 3 else ""
rows = sorted(((int(n), q["name"]) for n, q in zip(t, o) if word in q["name"]), reverse=True)
heaps = {}
for n, name in rows:
    k = re.sub(r"(,.*| [0-9].*)$", "", name); heaps[k] = heaps.get(k, 0) + n
for n, name in rows[:int(sys.argv[2]) if len(sys.argv) > 2 else 25]:
    print(f"{n:6}  {name}")
print("together:", ", ".join(f"{k} {n}" for k, n in sorted(heaps.items(), key=lambda q: -q[1])[:18]), "| all", int(t.sum()))
