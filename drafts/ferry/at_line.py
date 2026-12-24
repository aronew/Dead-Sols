"""Which lines run through a spot of a picture: python3 at_line.py px py camera_x camera_z [how near]. px, py in a picture of 1920 x 1080. The normal room."""
import json, sys
import numpy as np
d = np.load('build/raw/ferry/place.npz', allow_pickle=True)
info = json.loads(str(d['info'])); obs = info['objects']; names = info['materials']
V, E, EF, EO, EW, mat = d['V'], d['E'], d['EF'], d['EO'], d['EW'], d['mat']
px, py, cx, cz = map(float, sys.argv[1:5]); near = float(sys.argv[5]) if len(sys.argv) > 5 else 4
f = 540 / np.tan(np.arctan(6.5 / 16))
P = lambda v: np.stack([960 + f * (v[:, 0] - cx) / (v[:, 1] + 16), 540 - f * (v[:, 2] - cz) / (v[:, 1] + 16)], 1)
a, b = P(V[E[:, 0]]), P(V[E[:, 1]])
q = np.array((px, py)); ab = b - a
t = np.clip(((q - a) * ab).sum(1) / np.maximum((ab ** 2).sum(1), 1e-9), 0, 1)
far = np.linalg.norm(a + ab * t[:, None] - q, axis=1)
for i in np.argsort(far)[:400]:
    if far[i] < near and V[E[i]][:, 1].min() < 9:
        print(round(float(far[i]), 1), obs[EO[i]]['name'], [np.round(V[k], 2).tolist() for k in E[i]], 'faces', EF[i].tolist(), [names[mat[k]] for k in EF[i] if k >= 0], 'w', round(float(EW[i]), 4), 'px', np.round(a[i]).tolist(), np.round(b[i]).tolist())
