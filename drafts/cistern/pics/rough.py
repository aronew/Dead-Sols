"""rough.py : the whole place as flat colour from the game's camera, without Blender and without a build. For a look at where things stand and what
covers what. No shadows, no water, no hero (a grey stand-in 1.9 high instead). Run: python3 rough.py SOURCE.py OUT.png "x,floor,dir[,~];..." [columns]"""
import json, math, sys, types, os
from unittest.mock import MagicMock
import numpy as np
from PIL import Image, ImageDraw
HERE = '/tmp/claude-0/s/214224207069/scratchpad/sw/cistern'


class Vector(tuple):
    def __new__(c, q=(0, 0, 0)): return tuple.__new__(c, tuple(float(v) for v in q))
    def __sub__(a, b): return Vector(u - v for u, v in zip(a, b))
    def __add__(a, b): return Vector(u + v for u, v in zip(a, b))
    def __mul__(a, k): return Vector(u * k for u in a) if not isinstance(k, tuple) else a.dot(k)
    __rmul__ = __mul__
    def __truediv__(a, k): return Vector(u / k for u in a)
    def __neg__(a): return Vector(-u for u in a)
    x = property(lambda a: a[0]); y = property(lambda a: a[1]); z = property(lambda a: a[2])
    length = property(lambda a: math.sqrt(a.dot(a)))
    def dot(a, b): return sum(u * v for u, v in zip(a, b))
    def cross(a, b): return Vector((a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]))
    def normalized(a):
        l = a.length or 1.0; return Vector(u / l for u in a)
    def orthogonal(a):
        i = min(range(3), key=lambda k: abs(a[k])); e = [0, 0, 0]; e[i] = 1; return a.cross(Vector(e))
    def lerp(a, b, t): return Vector(u + (v - u) * t for u, v in zip(a, b))


class Matrix:
    def __init__(s, r=None): s.r = r or [[float(i == j) for j in range(4)] for i in range(4)]
    @staticmethod
    def Identity(n): return Matrix()
    @staticmethod
    def Translation(v): return Matrix([[1, 0, 0, v[0]], [0, 1, 0, v[1]], [0, 0, 1, v[2]], [0, 0, 0, 1]])
    @staticmethod
    def Rotation(t, n, axis):
        c, q = math.cos(t), math.sin(t)
        return Matrix({"X": [[1, 0, 0, 0], [0, c, -q, 0], [0, q, c, 0], [0, 0, 0, 1]], "Y": [[c, 0, q, 0], [0, 1, 0, 0], [-q, 0, c, 0], [0, 0, 0, 1]],
                       "Z": [[c, -q, 0, 0], [q, c, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]]}[axis])
    def __matmul__(s, o):
        if isinstance(o, Matrix): return Matrix([[sum(s.r[i][k] * o.r[k][j] for k in range(4)) for j in range(4)] for i in range(4)])
        return Vector(sum(s.r[i][k] * o[k] for k in range(3)) + s.r[i][3] for i in range(3))


def ears(loops):
    """Cuts a flat shape with holes into triangles, by the corners' numbers in all loops one after the other."""
    pts, n = [], 0; rings = []
    for L in loops:
        rings.append(list(range(n, n + len(L)))); pts += [(p[0], p[1]) for p in L]; n += len(L)
    ar = lambda r: sum(pts[r[i]][0] * pts[r[(i + 1) % len(r)]][1] - pts[r[(i + 1) % len(r)]][0] * pts[r[i]][1] for i in range(len(r)))
    out = rings[0] if ar(rings[0]) > 0 else rings[0][::-1]
    for h in rings[1:]:
        h = h if ar(h) < 0 else h[::-1]
        best = min(((pts[a][0] - pts[b][0]) ** 2 + (pts[a][1] - pts[b][1]) ** 2, i, j) for i, a in enumerate(out) for j, b in enumerate(h))
        _, i, j = best; out = out[:i + 1] + h[j:] + h[:j + 1] + out[i:]
    tri, r = [], list(out); guard = 0
    cr = lambda a, b, c: (pts[b][0] - pts[a][0]) * (pts[c][1] - pts[a][1]) - (pts[b][1] - pts[a][1]) * (pts[c][0] - pts[a][0])
    while len(r) > 3 and guard < 20000:
        guard += 1; done = False
        for i in range(len(r)):
            a, b, c = r[i - 1], r[i], r[(i + 1) % len(r)]
            if cr(a, b, c) <= 1e-12: continue
            if any(q not in (a, b, c) and pts[q] not in (pts[a], pts[b], pts[c]) and cr(a, b, q) >= 0 and cr(b, c, q) >= 0 and cr(c, a, q) >= 0 for q in r): continue
            tri.append((a, b, c)); r.pop(i); done = True; break
        if not done:
            tri.append((r[-1], r[0], r[1])); r.pop(0)
    return tri + ([tuple(r)] if len(r) == 3 else [])


m = types.ModuleType('mathutils'); m.Vector, m.Matrix = Vector, Matrix; m.Euler = m.Quaternion = MagicMock(); g = types.ModuleType('mathutils.geometry'); g.tessellate_polygon = ears; m.geometry = g
m.noise = MagicMock(); sys.modules.update({'mathutils': m, 'mathutils.geometry': g, 'mathutils.noise': m.noise, 'bpy': MagicMock(), 'bmesh': MagicMock()})
sys.path[:0] = [HERE + '/art/blender', HERE + '/art']
import hours, place_kit
PARTS = []
place_kit.shutil.copyfile = lambda *a: None
place_kit.os.makedirs = lambda *a, **k: None
place_kit.os.path.exists = lambda *a: False
place_kit.Place._finish = lambda self, p: PARTS.append(p)
place_kit.Place.material = lambda self, k: self.palette["colours"][k]


def read(src):
    PARTS.clear(); ns = {'__name__': 'rough', '__file__': HERE + '/art/blender/cistern.py'}
    exec(compile(open(src).read(), src, 'exec'), ns); return ns


def faces(turned, night=False, lift=0.0, wide=84):
    """All triangles as corners, colour, alpha and part number."""
    pal = whole = json.load(open(HERE + '/game/art/station/palette.json')); pal = pal["colours"]
    if night:
        pal = {k: hours.through(whole, k, v)["Rain night"] for k, v in pal.items()}
    T, C, A, W = [], [], [], []
    for k, p in enumerate(PARTS):
        h = p.how
        if not h.get('draw', 1) or h.get('when') == (1 if turned else 2): continue
        up = lift if (h.get('turn') or [0])[-1] == -1.0 and len(h['turn']) == 7 else 0.0
        fog = h.get('fog', 0)
        V = np.array(p.v, float).reshape(-1, 3); V[:, 2] += up
        if h.get('reads') and turned and len(V): mid = (V[:, 0].min() + V[:, 0].max()) / 2; V[:, 0] = 2 * mid - V[:, 0]
        if turned: V[:, 0] = wide - V[:, 0]
        for f, mat in zip(p.f, p.mat):
            c = pal[mat]; q = V[list(f)]
            n = np.zeros(3)
            for i in range(len(q)): n += np.cross(q[i], q[(i + 1) % len(q)])
            if turned != bool(h.get('reads') and turned): n = -n
            l = np.linalg.norm(n) or 1; n /= l
            s = c[0] if n[2] > 0.3 or (n[1] < -0.5) else c[1]
            if n[2] < -0.5: s = c[2]
            s = s.lstrip('#'); rgb = np.array([int(s[i:i + 2], 16) for i in (0, 2, 4)], float); a = int(s[6:8], 16) / 255 if len(s) > 6 else 1.0
            rgb = rgb * (1 - fog) + np.array([170, 205, 190]) * fog
            for i in range(1, len(f) - 1): T.append(q[[0, i, i + 1]]); C.append(rgb); A.append(a); W.append(k)
    return np.array(T), np.array(C), np.array(A), np.array(W)


def shot(F, x, floor, look, W=1280, H=720, up=3.36, lead=1.84):
    T, C, A, P = F
    cx, cz, k = x + look * lead, floor + up, 720 / 13.0 * H / 720
    y = T[:, :, 1] + 16; ok = (y > 0.5).all(1); y = np.where(y > 0.5, y, 0.5)
    X = W / 2 + (T[:, :, 0] - cx) * k * 16 / y; Y = H / 2 - (T[:, :, 2] - cz) * k * 16 / y; D = 1 / y
    ok &= (X.max(1) > 0) & (X.min(1) < W) & (Y.max(1) > 0) & (Y.min(1) < H)
    img = np.full((H, W, 3), (190, 220, 205), float); zb = np.zeros((H, W)); who = np.full((H, W), -1)
    order = [i for i in np.nonzero(ok)[0] if A[i] >= 1] + sorted((i for i in np.nonzero(ok)[0] if 0 < A[i] < 1), key=lambda i: D[i].mean())
    for i in order:
        a, b, c = zip(X[i], Y[i]); x0, x1 = max(0, int(min(X[i]))), min(W, int(max(X[i])) + 2); y0, y1 = max(0, int(min(Y[i]))), min(H, int(max(Y[i])) + 2)
        if x1 <= x0 or y1 <= y0: continue
        gx, gy = np.meshgrid(np.arange(x0, x1) + 0.5, np.arange(y0, y1) + 0.5)
        d = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
        if abs(d) < 1e-9: continue
        u = ((b[1] - c[1]) * (gx - c[0]) + (c[0] - b[0]) * (gy - c[1])) / d; v = ((c[1] - a[1]) * (gx - c[0]) + (a[0] - c[0]) * (gy - c[1])) / d; w = 1 - u - v
        z = u * D[i][0] + v * D[i][1] + w * D[i][2]; s = (slice(y0, y1), slice(x0, x1))
        hit = (u >= 0) & (v >= 0) & (w >= 0) & (z > zb[s] - 1e-7)
        if A[i] >= 1: img[s][hit] = C[i]; zb[s][hit] = z[hit]; who[s][hit] = P[i] * 1000 + int(C[i].sum())
        else: img[s][hit] = img[s][hit] * (1 - A[i]) + C[i] * A[i]
    e = np.zeros((H, W), bool); e[:, 1:] |= who[:, 1:] != who[:, :-1]; e[1:] |= who[1:] != who[:-1]; img[e] = img[e] * 0.25
    im = Image.fromarray(img.clip(0, 255).astype('uint8')); d = ImageDraw.Draw(im, 'RGBA')
    px = W / 2 + (x - cx) * k; py = H / 2 - (floor - cz) * k; d.rectangle((px - 14, py - 1.9 * k, px + 14, py), fill=(40, 40, 60, 150))
    return im


def sheet(ims, cols, out, scale=0.75):
    w, h = int(ims[0].width * scale), int(ims[0].height * scale); s = Image.new('RGB', (cols * (w + 6), -(-len(ims) // cols) * (h + 6)), 'white')
    for i, im in enumerate(ims): s.paste(im.resize((w, h), Image.LANCZOS), ((i % cols) * (w + 6), (i // cols) * (h + 6)))
    s.save(out)


if __name__ == '__main__':
    src, out, spots = sys.argv[1:4]; cols = int(sys.argv[4]) if len(sys.argv) > 4 else 2; lift = float(os.environ.get('LIFT', 8)); night = bool(os.environ.get('NIGHT'))
    read(src); F = {}
    ims = []
    for q in spots.split(';'):
        x, fl, look, *t = q.split(','); t = bool(t)
        if t not in F: F[t] = faces(t, night, lift)
        ims.append(shot(F[t], float(x), float(fl), int(look)))
    sheet(ims, cols, out, float(os.environ.get('SCALE', 0.75))); print(len(PARTS), 'parts,', {k: len(v[0]) for k, v in F.items()}, 'triangles')
