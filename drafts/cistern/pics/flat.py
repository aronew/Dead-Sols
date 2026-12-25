"""flat.py : draws signs flat, as big as they are in the game, without Blender. For a look at a pictogram before a build."""
import math, sys, types, re
from unittest.mock import MagicMock
from PIL import Image, ImageDraw
class Vector(tuple):
    def __new__(c, q): return tuple.__new__(c, tuple(float(v) for v in q))
    def __sub__(a, b): return Vector(u - v for u, v in zip(a, b))
    def __add__(a, b): return Vector(u + v for u, v in zip(a, b))
    def __mul__(a, k): return Vector(u * k for u in a)
    x = property(lambda a: a[0]); y = property(lambda a: a[1])
    def dot(a, b): return sum(u * v for u, v in zip(a, b))
    def normalized(a):
        l = math.sqrt(a.dot(a)) or 1.0; return Vector(u / l for u in a)
m = types.ModuleType('mathutils'); m.Vector = Vector; m.Matrix = m.Euler = m.Quaternion = m.noise = MagicMock(); g = types.ModuleType('mathutils.geometry'); g.tessellate_polygon = None; m.geometry = g
sys.modules.update({'mathutils': m, 'mathutils.geometry': g, 'mathutils.noise': MagicMock(), 'bpy': MagicMock(), 'bmesh': MagicMock()})
HERE = '/tmp/claude-0/s/214224207069/scratchpad/sw/cistern'
sys.path.insert(0, HERE + '/art/blender')
import parts
from place_kit import rect, circle
COL = {'neon_a': '#8ff5dc', 'neon_box': '#1f3230', 'hall_teal': '#4f8f86', 'hall_line': '#e6dfc4', 'frame': '#1c2a2a', 'hall_dark': '#263533', 'ink': '#101818'}
class Flat:
    def __init__(s): s.q = []
    def mark(s, L, y, mat, lift=0): s.q.append((list(L), mat))
    def box(s, x0, x1, y0, y1, z0, z1, mat, **k): s.q.append((rect(x0, x1, z0, z1), mat))
def show(flats, scale, w, h, out, bg='#c9cdb8', up=4):
    im = Image.new('RGB', (sum(int(w * k) for k in scale) * up, int(h * max(scale)) * up), bg); d = ImageDraw.Draw(im); left = 0
    for f, k in zip(flats, scale):
        for L, mat in f.q: d.polygon([((left + (x + w / 2) * k) * up, (h * k - z * k) * up) for x, z in L], fill=COL.get(mat, '#ff00ff'))
        left += int(w * k)
    im.resize((im.width // up, im.height // up), Image.LANCZOS).save(out)
