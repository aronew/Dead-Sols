"""The hand-drawn step. Opens a move's finished drawings in Krita as an animation, and brings your painting into the game.

  python3 art/krita/krita_step.py open hero idle     writes art/paintover/hero/idle.kra
  (paint in Krita: the layer PAINT HERE is empty and on top, the drawings of the game are below it; save)
  python3 art/krita/krita_step.py send hero idle     puts the drawings you changed into the game

The timeline runs at 60 frames a second with every drawing held as long as the game holds it, so playback in Krita
is the real speed. Only drawings you changed are replaced. Paint within the lines of the pose: how far a blade reaches and
where the feet stand is decided by the 3D model, not by the drawing.
Krita is found on the PATH, in the usual install places, or through the KRITA variable.
"""
import glob
import json
import os
import re
import shutil
import subprocess
import sys
import time
import zipfile

import cv2
import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../.."))
sys.path[:0] = [os.path.join(ROOT, "art/ink"), os.path.join(ROOT, "art/krita")]
import ink  # noqa: E402
import kra  # noqa: E402
from pack import ROUGH, poses  # noqa: E402


def krita_program():
    for c in (os.environ.get("KRITA"), shutil.which("krita"), "/Applications/krita.app/Contents/MacOS/krita", r"C:\Program Files\Krita (x64)\bin\krita.com"):
        if c and os.path.exists(c):
            return c
    raise SystemExit("Krita was not found. Set the KRITA variable to the full path of the program.")


def clip_info(who, clip):
    c = poses(who).get(clip)
    if not c:
        raise SystemExit(f"{who} has no move called {clip}. There are: {', '.join(poses(who)) or 'none yet, run art/render.sh ' + who}")
    return c, [int(a["dur"]) for a in c["anchors"]]


def drawing(who, c, i):
    """One drawing as the game shows it now: the finished one, or the rough model where nobody has drawn yet."""
    f, raw = f"{ROOT}/art/paintover/{who}/{c['name']}_{i:02d}.png", f"{ROOT}/build/raw/{who}/{c['name']}_{i:02d}.exr"
    if os.path.exists(f):
        return cv2.cvtColor(cv2.imread(f, cv2.IMREAD_UNCHANGED), cv2.COLOR_BGRA2RGBA)
    if not os.path.exists(raw):
        raise SystemExit(f"{who} {c['name']} has a pose without a drawing, and it has not been rendered here. Run: art/render.sh {who} {c['name']}")
    return (np.clip(ink.ink(ink.read_passes(raw), c["ss"], **ROUGH), 0, 1) * 255 + 0.5).astype(np.uint8)


def refit(files, file, c):
    """If the clip has been rendered with another window since the painting was started, moves the drawings to match."""
    m = re.search(r"window ([-\d.]+) ([-\d.]+) ([-\d.]+) ([-\d.]+)", zipfile.ZipFile(file).read("maindoc.xml").decode())
    was, now, px = [float(v) for v in m.groups()] if m else c["window"], c["window"], c["px"]
    w, h = round((now[2] - now[0]) * px), round((now[3] - now[1]) * px)
    dx, dy = round((was[0] - now[0]) * px), round((now[3] - was[3]) * px)
    for f in files:
        im = cv2.imread(f, cv2.IMREAD_UNCHANGED)
        if (dx, dy) == (0, 0) and im.shape[:2] == (h, w):
            continue
        if not m:
            raise SystemExit(f"{file} is {im.shape[1]} x {im.shape[0]} but the clip is now {w} x {h}, and the file does not say where it was cut.")
        out = np.zeros((h, w, 4), im.dtype)
        x0, y0, x1, y1 = max(0, dx), max(0, dy), min(w, dx + im.shape[1]), min(h, dy + im.shape[0])
        out[y0:y1, x0:x1] = im[y0 - dy:y1 - dy, x0 - dx:x1 - dx]
        cv2.imwrite(f, out)
    return files


def flatten(who, clip, tag, file):
    """Asks Krita for every frame of the file; keeps the first frame of each drawing as <tag>_00.png, <tag>_01.png ..."""
    c, holds = clip_info(who, clip)
    tmp = f"{ROOT}/build/krita/{who}/{clip}"
    os.makedirs(tmp, exist_ok=True)
    cmd = [krita_program(), file, "--export-sequence", "--export-filename", f"{tmp}/seq.png"]
    if sys.platform.startswith("linux") and not os.environ.get("DISPLAY") and not os.environ.get("WAYLAND_DISPLAY"):
        cmd = ["xvfb-run", "-a", *cmd]
    for tries in range(6):                          # on a busy computer Krita starts before the file has loaded, and gives up
        for f in glob.glob(f"{tmp}/seq*.png"):
            os.remove(f)
        time.sleep(3 * tries)
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
        seq = sorted(glob.glob(f"{tmp}/seq*.png"))
        if len(seq) >= sum(holds):
            break
    else:
        raise SystemExit(f"Krita only exported {len(seq)} of {sum(holds)} frames. Your painting is safe in {os.path.relpath(file, ROOT)}. "
                         "Close other heavy programs and run this again.\n" + (r.stdout + r.stderr)[-600:])
    out = []
    for i in range(c["count"]):
        out.append(f"{tmp}/{tag}_{i:02d}.png")
        shutil.copyfile(seq[sum(holds[:i])], out[-1])
    for f in seq:
        os.remove(f)
    return refit(out, file, c)


def do_open(who, clip):
    path = f"{ROOT}/art/paintover/{who}/{clip}.kra"
    if os.path.exists(path) and "--again" not in sys.argv:
        raise SystemExit(f"{os.path.relpath(path, ROOT)} already exists. Add --again to start over from the drawings in the game.")
    c, holds = clip_info(who, clip)
    pics = [drawing(who, c, i) for i in range(c["count"])]
    h, w = pics[0].shape[:2]
    kra.write(path, w, h, [("PAINT HERE", [None] * len(pics)), ("drawings", pics)], holds,
              title=f"{who} {clip}, window " + " ".join(f"{v:.6f}" for v in c["window"]))
    print(f"{os.path.relpath(path, ROOT)}: {len(pics)} drawings, {sum(holds)} frames at 60 a second")


def same(a, b):
    """Two drawings, as seen: what is transparent does not count, and neither does a rounding step."""
    if a.shape != b.shape:
        return False
    pa, pb = (x[..., :3].astype(np.float32) * x[..., 3:] / 255 for x in (a, b))
    return max(np.abs(pa - pb).max(), np.abs(a[..., 3].astype(int) - b[..., 3]).max()) <= 3


def do_send(who, clip):
    path = f"{ROOT}/art/paintover/{who}/{clip}.kra"
    if not os.path.exists(path):
        raise SystemExit(f"{os.path.relpath(path, ROOT)} is not there. Start with: python3 art/krita/krita_step.py open {who} {clip}")
    c, _ = clip_info(who, clip)
    changed = []
    for i, f in enumerate(flatten(who, clip, "after", path)):
        if not same(cv2.cvtColor(cv2.imread(f, cv2.IMREAD_UNCHANGED), cv2.COLOR_BGRA2RGBA), drawing(who, c, i)):
            shutil.copyfile(f, f"{ROOT}/art/paintover/{who}/{clip}_{i:02d}.png")
            changed.append(i)
    print("drawings that changed:", ", ".join(map(str, changed)) or "none")
    if changed:
        subprocess.run([sys.executable, "art/ink/pack.py", who], cwd=ROOT, check=True)


if __name__ == "__main__":
    if len(sys.argv) < 4 or sys.argv[1] not in ("open", "send"):
        raise SystemExit(__doc__)
    (do_open if sys.argv[1] == "open" else do_send)(sys.argv[2], sys.argv[3])
