"""The hand-drawn step. Turns a rendered clip into a layered Krita animation, and brings your painting back.

  python3 art/krita/krita_step.py open hero idle     writes art/paintover/hero/idle.kra
  (draw in Krita: the layer PAINT HERE is empty and on top; line, shadow and fill can be redrawn too; save)
  python3 art/krita/krita_step.py send hero idle     brings back the drawings you changed and repacks the sprites

The timeline runs at 60 frames a second with every drawing held as long as the game holds it, so playback in Krita
is the real speed. Drawings you did not touch keep following the Blender render. A drawing you have painted stops
following it, so finish the pose in Blender before you paint.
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
from pack import OPTS  # noqa: E402


def krita_program():
    for c in (os.environ.get("KRITA"), shutil.which("krita"), "/Applications/krita.app/Contents/MacOS/krita", r"C:\Program Files\Krita (x64)\bin\krita.com"):
        if c and os.path.exists(c):
            return c
    raise SystemExit("Krita was not found. Set the KRITA variable to the full path of the program.")


def clip_info(who, clip):
    f = f"{ROOT}/build/raw/{who}/{clip}.json"
    if not os.path.exists(f):
        raise SystemExit(f"{who} {clip} has not been rendered yet. Run: art/render.sh {who} {clip}")
    c = json.load(open(f))
    return c, [int(a["dur"]) for a in c["anchors"]]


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


def fresh(who, clip, path):
    """Writes the untouched layered file, straight from the render."""
    c, holds = clip_info(who, clip)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    parts = dict(line=[], shadow=[], fill=[])
    for i in range(c["count"]):
        _, pieces = ink.ink(ink.read_passes(f"{ROOT}/build/raw/{who}/{clip}_{i:02d}.exr"), c["ss"], layers=True, **OPTS.get(who, {}))
        for k in parts:
            parts[k].append((np.clip(pieces[k], 0, 1) * 255 + 0.5).astype(np.uint8))
    h, w = parts["line"][0].shape[:2]
    kra.write(path, w, h, [("PAINT HERE", [None] * c["count"])] + list(parts.items()), holds, title=f"{who} {clip}, window " + " ".join(f"{v:.6f}" for v in c["window"]))
    return c["count"], sum(holds)


def do_open(who, clip):
    path = f"{ROOT}/art/paintover/{who}/{clip}.kra"
    if os.path.exists(path) and "--again" not in sys.argv:
        raise SystemExit(f"{os.path.relpath(path, ROOT)} already exists. Add --again to start over (whatever is painted in it is lost).")
    n, frames = fresh(who, clip, path)
    print(f"{os.path.relpath(path, ROOT)}: {n} drawings, {frames} frames at 60 a second")


def do_send(who, clip):
    path, tmp = f"{ROOT}/art/paintover/{who}/{clip}.kra", f"{ROOT}/build/krita/{who}/{clip}"
    if not os.path.exists(path):
        raise SystemExit(f"{os.path.relpath(path, ROOT)} is not there. Start with: python3 art/krita/krita_step.py open {who} {clip}")
    raw = f"{ROOT}/build/raw/{who}/{clip}.json"
    if not os.path.exists(f"{tmp}/before_00.png") or os.path.getmtime(f"{tmp}/before_00.png") < os.path.getmtime(raw):
        fresh(who, clip, f"{tmp}/untouched.kra")            # what the file looked like before anyone drew on it
        flatten(who, clip, "before", f"{tmp}/untouched.kra")
    changed = []
    for i, f in enumerate(flatten(who, clip, "after", path)):
        a, b = (cv2.imread(x, cv2.IMREAD_UNCHANGED) for x in (f.replace("after_", "before_"), f))
        dst = f"{ROOT}/art/paintover/{who}/{clip}_{i:02d}.png"
        if a.shape != b.shape or np.abs(a.astype(int) - b)[(a[..., 3] > 0) | (b[..., 3] > 0)].max(initial=0) > 2:
            if not os.path.exists(dst) or open(dst, "rb").read() != open(f, "rb").read():
                shutil.copyfile(f, dst)
            changed.append(i)
        elif os.path.exists(dst):
            os.remove(dst)
    print("painted drawings:", changed or "none")
    subprocess.run([sys.executable, "art/ink/pack.py", who], cwd=ROOT, check=True)


if __name__ == "__main__":
    if len(sys.argv) < 4 or sys.argv[1] not in ("open", "send"):
        raise SystemExit(__doc__)
    (do_open if sys.argv[1] == "open" else do_send)(sys.argv[2], sys.argv[3])
