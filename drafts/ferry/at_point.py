"""What lies on the line of sight through a point of the front plane: python3 at_point.py x z [camera x, camera z]. Nearest first."""
import json, sys
import numpy as np
d = np.load('build/raw/ferry/place.npz', allow_pickle=True)
info = json.loads(str(d['info'])); obs = info['objects']; names = info['materials']
V, L, st, mat, own = d['V'], d['L'], d['start'], d['mat'], d['owner']
x, z = float(sys.argv[1]), float(sys.argv[2])
cx, cz = (float(sys.argv[3]), float(sys.argv[4])) if len(sys.argv) > 4 else (x, z + 2.9)
c = np.array((cx, -16.0, cz)); r = np.array((x, -1.5, z)) - c
end = np.append(st[1:], len(L)); out = []
for f, (a, b) in enumerate(zip(st, end)):
    if b - a < 3 or f >= len(own): continue
    P = V[L[a:b]] - c
    if P[:, 1].min() <= 0: continue
    u, w = P[:, 0] / P[:, 1] - r[0] / r[1], P[:, 2] / P[:, 1] - r[2] / r[1]
    if u.min() > 0 or u.max() < 0 or w.min() > 0 or w.max() < 0: continue
    u2, w2 = np.roll(u, -1), np.roll(w, -1)
    k = (w > 0) != (w2 > 0)
    if not ((u2 - u)[k] * (0 - w[k]) / (w2 - w)[k] + u[k] > 0).sum() % 2: continue
    n = np.zeros(3)
    for i in range(len(P)): n += np.cross(P[i], P[(i + 1) % len(P)])
    if abs(n @ r) < 1e-9: continue
    t = (n @ P[0]) / (n @ r)
    out.append((t * r[1] - 16, obs[own[f]]['name'], names[mat[f]], round(float((c + t * r)[2]), 2)))
for q in sorted(out)[:8]: print(*q)
