"""What her moves have in common, whatever she carries: legs and timing. A weapon brings its own arms, back and head.

Every weapon has a file clips_hero_<weapon>.py. Movement starts from the katana's moves (clips_hero.py) and changes the upper
body; the hits are written from scratch, because no two weapons are swung the same way.
"""
import math

from mathutils import Vector

import clips_hero as katana
from clips_hero import READY, _ball, _down, _run, _top, _up, aim, frames, pose  # noqa: F401
from rig import DEFAULT, Clip, settle, solve  # noqa: F401


def listed(clips):
    """One pose per drawing instead of keys. clips: [(ticks, pose)]"""
    times, t = [], 0
    for d, _ in clips:
        times.append((t, d))
        t += d
    return times, [p for _, p in clips]


def drawn(name, clips, loop=False, events=None):
    """A clip written drawing by drawing."""
    times, poses = listed(clips)
    find = {round(t, 3): p for (t, _), p in zip(times, poses)}
    at = lambda t: find.get(round(t, 3)) or poses[max(k for k, (s, _) in enumerate(times) if s <= max(t, 0) + 1e-6)]
    return Clip(name, [], times, loop=loop, func=at, events=events)


def again(name, *over, ticks=None, base=None, **same):
    """A move of the katana with the same legs and other arms: one dict per drawing, the last one counts for all that follow."""
    c = (base or katana.CLIPS)[name]
    out = []
    for i, (t, d) in enumerate(c.frames):
        p = {**c.pose(t), **same, **(over[min(i, len(over) - 1)] if over else {})}
        out.append((ticks[i] if ticks else d, p))
    return drawn(name, out, c.loop, c.events)


def keyed(name, keys, durs, events=None, **every):
    """Key poses with their ticks, and how long each drawing is held: everything between the keys is worked out."""
    return Clip(name, [(t, {**p, **every}, *rest) for t, p, *rest in keys], frames(*durs), events=events)


def tip(P, D, along, up=0.0):
    return solve({**DEFAULT, **P}, D)["weapon"] @ Vector((0, along, -up))


def on_floor(P, D, along, up, lo=180.0, hi=250.0, at=0.015):
    """Turns the weapon until that corner of it just touches the ground."""
    for _ in range(24):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if tip({**P, "wa": mid}, D, along, up).z > at else (lo, mid)
    return {**P, "wa": (lo + hi) / 2}
