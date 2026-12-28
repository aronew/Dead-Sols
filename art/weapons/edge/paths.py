"""Where everything is. POSES=<another copy of the project>: the renders of her poses (build/raw) and the painted drawings are read from there."""
import json, os, sys
sys.dont_write_bytecode = True
ROOT = os.path.abspath(f'{os.path.dirname(os.path.abspath(__file__))}/../../..')
POSES = os.environ.get('POSES', ROOT)
ART = f'{ROOT}/game/art'                    # the finished drawings
LAID = f'{ROOT}/art/weapons/edge/laid'      # how the weapon lies in each of them, and which pixels of it are weapon


def load(who):
    from PIL import Image
    j = json.load(open(f'{ART}/{who}/{who}.json'))
    return j, [Image.open(f'{ART}/{who}/{p}').convert('RGBA') for p in j['pages']]
