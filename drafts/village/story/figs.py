"""figs.py: heroine and enemies, the game's own drawings at the game's own size. Only reads them. 'stand' is the heroine as she stands in the night reference
(hero_stand.png, cut out by ../pics/m_cut.py), made as tall as in the game. Every other pose gets the two ends of her red sash, as in the approved sheets."""
import json, functools, math, os
import numpy as np
from PIL import Image
ART = '/home/user/Dead-Sols/game/art/'; HERE = os.path.dirname(os.path.abspath(__file__))
@functools.lru_cache(None)
def sprite(who, clip, i=0, way=1, tint=(1, 1, 1)):
    if clip == 'stand': a = np.asarray(Image.open(HERE + '/hero_stand.png').convert('RGBA')).astype('float32'); k = 1034 / 2.2; x0, x1, z0, z1 = -495 / k, (a.shape[1] - 495) / k, (1099 - a.shape[0]) / k, 1099 / k; hip = (-.1, 1.3); tint = (1.06, 1.05, 1.08)
    else:
        d = json.load(open(ART + who + '/' + who + '.json')); f = d['clips'][clip]['frames'][i]; x, y, w, h = f['r']; px = d['px']; a = np.asarray(Image.open(ART + who + '/' + d['pages'][f['p']]).convert('RGBA').crop((x, y, x + w, y + h))).astype('float32')
        x0, x1, z0, z1 = f['o'][0] / px, (f['o'][0] + w) / px, -(f['o'][1] + h) / px, -f['o'][1] / px; hip = f.get('hips', (0, -1)); hip = (hip[0], -hip[1])
    a[..., :3] *= np.array(tint); a = a.clip(0, 255).astype('uint8')
    return (a, (x0, x1, z0, z1), hip) if way > 0 else (a[:, ::-1].copy(), (-x1, -x0, z0, z1), (-hip[0], hip[1]))
TURN = dict(idle=0, run=22, jump=-8, fall=74, apex=40, flip=60, land=20, land_hard=30, atk1=16, atk2=16, atk3=16, atk4=22, mantle=5, air1=30, air2=30)
def ribbon(s, x, z, way, turn=0, y=.02, c='#a83a40', wave=0):
    """the two ends of her red sash; turn: degrees they are lifted"""
    A = [(.02, .03), (-.12, -.07), (-.26, -.13), (-.42, -.15), (-.58, -.19), (-.76, -.31), (-.69, -.33), (-.65, -.42), (-.54, -.30), (-.40, -.25), (-.24, -.22), (-.10, -.16), (.0, -.05)]; B = [(.03, .01), (-.04, -.17), (-.16, -.31), (-.32, -.40), (-.50, -.50), (-.66, -.70), (-.52, -.63), (-.38, -.59), (-.28, -.46), (-.14, -.37), (-.02, -.24), (.05, -.05)]; t = math.radians(turn)
    with s.g(y):
        for q, k in ((B, .84), (A, 1.0)): p = [(x + way * (a * math.cos(t) + b * math.sin(t)) * 1.18, y, z + (b * math.cos(t) - a * math.sin(t)) * 1.18) for a, b in q]; s.poly(p, tuple(v * k for v in (174, 62, 66))); s.line(p + p[:1], '#0c0a10', .034)
def put(s, who, clip, i, x, z, way=1, tint=(1, 1, 1), y=0.0, only=None, feet=True):
    im, (a, b, c, d), hip = sprite(who, clip, i, way, tint)
    if feet and clip in ('stand', 'idle', 'walk', 'draw', 'aim', 'run', 'atk1', 'atk2', 'atk3', 'hurt', 'land', 'guard'):                                              # a small shadow where they stand
        w = .62 if clip == 'stand' else .55
        with s.g(y + .06): s.poly([(x + (w + .12) * math.cos(j * .4), y + .16 * math.sin(j * .4) - .02, z + .005) for j in range(16)], '#0c0a10', .42)
    if who == 'hero' and clip in TURN: ribbon(s, x + hip[0] - .05 * way, z + hip[1], way, TURN[clip], y + .02)
    with s.g(y, only): s.pic(im, x + a, x + b, z + c, z + d, y)
