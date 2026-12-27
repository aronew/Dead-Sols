"""Lays the hand-made mends of art/redraw/<who>.json over the drawings again, without cutting them out anew.

  python3 art/redraw/mend.py thug idle_00 walk_03        no names: all of them. Needs build/redraw/<who>/labels, which fit.py leaves behind
"""
import glob
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fit  # noqa: E402

who, names = sys.argv[1], sys.argv[2:]
spec = fit.spec_of(who)
table = np.stack([np.zeros(3), fit.rgb(spec["ink"][1])] + [fit.rgb(r[1]) for r in spec["colours"].values()]).astype(np.float32)
for f in sorted(glob.glob(f"{fit.ROOT}/build/redraw/{who}/labels/*.npz")):
    name = os.path.basename(f)[:-4]
    if names and name not in names:
        continue
    k, px = np.load(f), fit.clip_meta(who, name.rsplit("_", 1)[0])["px"]
    out = fit.mend(k["out"], spec, name, px)
    done = fit.lay_steel(out, table, k["pic"].astype(np.float32), k["counts"], k["beside"], k["behind"] if "behind" in k else np.zeros(k["counts"].shape, bool), spec["steel"], spec, px, name)
    fit.ink.save(f"{fit.ROOT}/art/paintover/{who}/{name}.png", done)
