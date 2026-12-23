"""What her moves have in common, whatever she carries: legs and timing. A weapon brings its own arms, back and head.

Every weapon has a file clips_hero_<weapon>.py. Movement starts from the katana's moves (clips_hero.py) and changes the upper
body; the hits are written from scratch, because no two weapons are swung the same way.
"""
import math

from mathutils import Vector

import clips_hero as katana
import hero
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


def shared(name, D, *held, **same):
    """A move that is the same whatever she carries: her body stays as it is finished for the katana, only the weapon is held at
    another angle. One dict per drawing, the last one counts for all that follow. In it `way` is where the weapon points in the
    world, even when the drawing is turned as a whole, `far` the same for a second one in the other hand, and `floor`=(along, up,
    from, to) lets it sink until that corner lies on the ground."""
    c, out = katana.CLIPS[name], []
    for i, (t, d) in enumerate(c.frames):
        p, h = {**DEFAULT, **c.pose(t)}, {**same, **(held[min(i, len(held) - 1)] if held else {})}
        still = solve({**p, "brot": 0, "ox": 0, "oz": 0}, hero.D)
        chest = still["chest"]                                # the far hand stays where it was drawn, whatever it held there
        at = still["handF"].translation - (chest.translation + chest.col[1].xyz * hero.D["sh_up"])
        p.update(fhx=at.x / hero.D["scale"], fhy=at.y / hero.D["scale"], fhz=at.z / hero.D["scale"], grip=0.0)
        way, floor, far = h.pop("way", None), h.pop("floor", None), h.pop("far", None)
        p.update(h)
        if far is not None:
            p["va"] = far + p["brot"]
        if way is not None:
            p["wa"] = way + p["brot"]
        if floor:
            along, up, lo, hi = floor
            p = on_floor(p, D, along, up, lo + p["brot"], hi + p["brot"])
        out.append((d, p))
    return drawn(name, out, c.loop, c.events)
