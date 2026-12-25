#!/usr/bin/env python3
"""check.py: numbers only, no pictures. Every written figure, every pose, and with bends at eight moments: points, size, broken shapes, tones over each other, slits."""
import glob
from lib import *
for p in sorted(glob.glob(HERE + "/*.json")):
    f = json.load(open(p)); n = len(f.get("poses", [0])); bad = over = slit = 0; pts = 0; B = []
    for i in range(n):
        for t in ([0.0] if not f["bends"] else [k * 1.37 for k in range(8)]):
            S = shapes(f, i, t); g = {}
            for tone, v in S.items():
                q = [Polygon(s[0], s[1:]) for s in v]; bad += sum(not a.is_valid for a in q); g[tone] = shapely.union_all([a if a.is_valid else a.buffer(0) for a in q]) if q else Polygon()
            k = list(g); over = max(over, sum(g[a].intersection(g[b]).area for j, a in enumerate(k) for b in k[j + 1:])); w = shapely.union_all(list(g.values())); slit = max(slit, sum(Polygon(r).area for a in shapely.get_parts(w) for r in a.interiors if Polygon(r).area < 1e-4)); B.append(w.bounds)
        pts += sum(len(r) for v in S.values() for s in v for r in s)
    b = np.array(B); print(f"{os.path.basename(p):28s} {pts:5d} points, {n} poses, beat {f.get('beat', '-')}, foot {f['foot']}, x {b[:, 0].min():+.3f} to {b[:, 2].max():+.3f}, z {b[:, 1].min():+.3f} to {b[:, 3].max():.3f}, broken {bad}, over {over:.6f}, slits {slit:.6f}, tones {'/'.join(t for t in ORDER if any(q['tones'][t] for q in f.get('poses', [f])))}, bends {[(q['what'], q['degrees'], q['seconds']) for q in f['bends']]}")
