"""Side-view humanoid rig, pose solver and timeline.

World axes: x = screen right (characters face +x), y = into the screen, z = up.
1 unit = 1 level cell. "N" is the near side (towards the camera), "F" the far side.

A pose is a flat dict of numbers (see DEFAULT). Feet and hands are targets, joints are
solved, so poses read like stage directions: "front foot at .4, blade at -30 degrees".
Results are written to a normal Blender armature as keyframes, so every clip can be
opened and pushed further by hand.
"""
import bpy
import hashlib
import math
from mathutils import Matrix, Vector

BASE_DIMS = dict(hip=0.98, spine0=0.12, spine=0.20, chest=0.26, neck=0.08, head=0.36,
                 sh_w=0.18, sh_up=0.19, uarm=0.30, farm=0.28, hand=0.07,
                 hip_w=0.095, thigh=0.45, shin=0.43, ankle=0.10, foot=0.20,
                 tail_seg=0.20, scale=1.0)

DEFAULT = dict(
    hx=0.0, hy=0.0, hz=0.93, hyaw=28, hpitch=4, hroll=0,
    spitch=5, syaw=6, sroll=0,
    kpitch=3, kyaw=26, kroll=0,
    nfx=-0.20, nfz=0.10, nfa=0, nfy=-0.11, nk=0,
    ffx=0.20, ffz=0.10, ffa=0, ffy=0.11, fk=0,
    nhx=0.02, nhz=-0.46, nhy=-0.22, nel=-125,
    fhx=0.14, fhz=-0.42, fhy=0.20, fel=-125,
    wa=-35, wy=0, wr=0, wz=0.0, grip=0.0, hold=0.0, va=0, vy=0, vr=0, vz=0.0, pick=0, pick2=0, other=0,
    brot=0, bpx=0.0, bpz=0.0, sqx=1.0, sqz=1.0, ox=0.0, oz=0.0, flare=0.0,
)


def rx(a): return Matrix.Rotation(math.radians(a), 3, "X")
def ry(a): return Matrix.Rotation(math.radians(a), 3, "Y")
def rz(a): return Matrix.Rotation(math.radians(a), 3, "Z")


def frame(pos, direction, lateral):
    """4x4 with bone axis (local y) along `direction` and local x as close to `lateral` as possible."""
    y = Vector(direction).normalized()
    x = Vector(lateral)
    x = x - y * x.dot(y)
    x = x.normalized() if x.length > 1e-6 else y.orthogonal().normalized()
    z = x.cross(y)
    m = Matrix((x, y, z)).transposed().to_4x4()
    m.translation = Vector(pos)
    return m


def bone(D, name, tag):
    """A length that may differ from side to side, such as one long arm."""
    return D.get(name + tag, D[name])


def ik(a, target, l1, l2, pole):
    """Two-bone solve. Returns (elbow, end)."""
    a, t = Vector(a), Vector(target)
    d = t - a
    dist = max(min(d.length, (l1 + l2) * 0.998), abs(l1 - l2) * 1.02 + 1e-4)
    u = d.normalized() if d.length > 1e-6 else Vector((0, 0, -1))
    p = Vector(pole)
    p = p - u * p.dot(u)
    p = p.normalized() if p.length > 1e-6 else u.orthogonal().normalized()
    c = (l1 * l1 + dist * dist - l2 * l2) / (2 * l1 * dist)
    c = max(-1, min(1, c))
    s = math.sqrt(1 - c * c)
    return a + (u * c + p * s) * l1, a + u * dist


def solve(P, D):
    """Pose dict -> {bone: 4x4 world frame}. Tail bones are added by the simulation."""
    T = {}
    H = Vector((P["hx"], P["hy"], P["hz"] * D["scale"]))
    Rh = ry(P["hpitch"]) @ rz(-P["hyaw"]) @ rx(P["hroll"])
    Rs = ry(P["hpitch"] + 0.5 * P["spitch"]) @ rz(-(P["hyaw"] + 0.5 * P["syaw"])) @ rx(0.5 * P["sroll"])
    Rc = ry(P["hpitch"] + P["spitch"]) @ rz(-(P["hyaw"] + P["syaw"])) @ rx(P["sroll"])
    Rk = ry(P["kpitch"]) @ rz(-P["kyaw"]) @ rx(P["kroll"])
    up, lat = Vector((0, 0, 1)), Vector((0, 1, 0))
    s = D["scale"]
    T["root"] = frame((0, 0, 0), up, lat)
    T["hips"] = frame(H, Rh @ up, Rh @ lat)
    p = H + Rh @ up * D["spine0"]
    T["spine"] = frame(p, Rs @ up, Rs @ lat)
    p = p + Rs @ up * D["spine"]
    T["chest"] = frame(p, Rc @ up, Rc @ lat)
    chest0 = p
    p = p + Rc @ up * D["chest"]
    Rn = ry(0.5 * (P["hpitch"] + P["spitch"] + P["kpitch"])) @ rz(-0.5 * (P["hyaw"] + P["syaw"] + P["kyaw"]))
    T["neck"] = frame(p, Rn @ up, Rn @ lat)
    p = p + Rn @ up * D["neck"]
    T["head"] = frame(p, Rk @ up, Rk @ lat)

    mid = chest0 + Rc @ up * D["sh_up"]
    wdir = Vector((math.cos(math.radians(P["wa"])) * math.cos(math.radians(P["wy"])),
                   -math.sin(math.radians(P["wy"])),
                   math.sin(math.radians(P["wa"])) * math.cos(math.radians(P["wy"]))))

    def arm(side, tag, tgt, el):
        sh = chest0 + Rc @ Vector((0, side * D["sh_w"], D["sh_up"]))
        pole = Vector((math.cos(math.radians(el)), side * 0.45, math.sin(math.radians(el))))
        e, w = ik(sh, tgt, bone(D, "uarm", tag), bone(D, "farm", tag), pole)
        hinge = (e - sh).cross(w - e)
        hinge = hinge.normalized() if hinge.length > 1e-5 else Vector((0, 1, 0))
        # Keep the hinge on the same side as the rest pose so sleeves never flip inside out.
        ref = Rc @ lat
        if hinge.dot(ref) < 0:
            hinge = -hinge
        T["uarm" + tag] = frame(sh, e - sh, hinge)
        T["farm" + tag] = frame(e, w - e, hinge)
        T["hand" + tag] = frame(w, w - e, hinge)
        return w, (w - e).normalized()

    near, far = (mid + Vector((P[h + "x"], P[h + "y"], P[h + "z"])) * s for h in ("nh", "fh"))
    if D.get("armed") == "F" or P["other"]:               # `other`: for a moment the weapon is in her far hand, the near one is free
        arm(-1, "N", near, P["nel"])
        w, fd = arm(1, "F", far, P["fel"])
    else:
        w, fd = arm(-1, "N", near, P["nel"])
    grip_pos = w + fd * D["hand"] * 0.6
    side = Vector((0, 1, 0))
    side = Matrix.Rotation(math.radians(P["wr"]), 3, wdir) @ (side - wdir * side.dot(wdir)).normalized()
    T["weapon"] = frame(grip_pos, wdir, side)
    if P["other"]:
        pass
    elif "second" in D:                                   # the far fist closes exactly round its own place on the weapon
        along, up = D["second"]
        held = T["weapon"] @ Vector((0, along + P["hold"], -up))
        goal = far.lerp(held, P["grip"])
        for _ in range(4):
            w, fd = arm(1, "F", far.lerp(held - fd * D["hand"] * 0.6, P["grip"]), P["fel"])
        T["miss"] = (w + fd * D["hand"] * 0.6 - goal).length * P["grip"]
        if T["miss"] > 0.004 and D.get("long", 1.0) > 1.0:    # an arm that is mostly hidden may be a little longer than it is
            sh = chest0 + Rc @ Vector((0, D["sh_w"], D["sh_up"]))
            longer = min(((goal - sh).length - D["hand"] * 0.6) / (bone(D, "uarm", "F") + bone(D, "farm", "F")) * 1.004, D["long"])
            real, D = D, dict(D, uarmF=bone(D, "uarm", "F") * longer, farmF=bone(D, "farm", "F") * longer)
            for _ in range(4):
                w, fd = arm(1, "F", far.lerp(held - fd * real["hand"] * 0.6, P["grip"]), P["fel"])
            T["miss"] = (w + fd * real["hand"] * 0.6 - goal).length * P["grip"]
            for b in ("uarmF", "farmF"):
                T[b] = T[b] @ Matrix.Diagonal((1, longer, 1, 1))
            D = real
    elif D.get("armed") != "F":
        held = grip_pos - wdir * 0.13 * s - fd * D["hand"] * 0.4 + Vector((0, 0.03, 0))
        arm(1, "F", far.lerp(held, P["grip"]), P["fel"])

    for sd, tag, a, b in ((-1, "N", "nf", "nk"), (1, "F", "ff", "fk")):
        hj = H + Rh @ Vector((0, sd * D["hip_w"], -0.02 * s))
        tgt = Vector((P[a + "x"] * s, P[a + "y"] * s, P[a + "z"] * s))
        k = math.radians(P[b])
        pole = Vector((math.cos(k), sd * 0.22 - 0.12, math.sin(k)))
        kn, an = ik(hj, tgt, D["thigh"], D["shin"], pole)
        T["thigh" + tag] = frame(hj, kn - hj, lat)
        T["shin" + tag] = frame(kn, an - kn, lat)
        fa = math.radians(P[a + "a"])
        fy = math.radians(P["hyaw"] * 0.7)
        fdir = Vector((math.cos(fa) * math.cos(fy), -math.sin(fy) * math.cos(fa), -math.sin(fa)))
        T["foot" + tag] = frame(an, fdir, lat)
    miss = T.pop("miss", 0.0)
    for name, place in D.get("more", {}).items():             # a shield, a bowstring: whatever this character has besides a body
        T[name] = place(P, D, T)

    if P["brot"] or P["ox"] or P["oz"]:
        piv = Vector((P["hx"] + P["bpx"], 0, P["hz"] * s + P["bpz"]))
        M = Matrix.Translation(piv + Vector((P["ox"], 0, P["oz"]))) @ ry(P["brot"]).to_4x4() @ Matrix.Translation(-piv)
        for k in T:
            if k != "root":
                T[k] = M @ T[k]
    solve.miss = miss                                         # how far the second hand stays short of the weapon
    return T


def held_by(tag, a="va", y="vy", r="vr"):
    """A second weapon in a hand: its own three angles, like wa, wy and wr of the first."""
    def place(P, D, T):
        d = Vector((math.cos(math.radians(P[a])) * math.cos(math.radians(P[y])), -math.sin(math.radians(P[y])), math.sin(math.radians(P[a])) * math.cos(math.radians(P[y]))))
        side = Vector((0, 1, 0))
        side = Matrix.Rotation(math.radians(P[r]), 3, d) @ (side - d * side.dot(d)).normalized()
        h = T["hand" + tag]
        return frame(h @ Vector((0, D["hand"] * 0.6, 0)), d, side)
    return place


REST = dict(hz=0.98, hyaw=0, hpitch=0, spitch=0, syaw=0, kpitch=0, kyaw=0,
            nfx=0, nfz=0.10, nfa=0, ffx=0, ffz=0.10, ffa=0,
            nhx=0, nhz=-0.60, nhy=-0.18, fhx=0, fhz=-0.60, fhy=0.18, wa=0, nel=-90, fel=-90, nk=0, fk=0)

PARENT = dict(root=None, hips="root", spine="hips", chest="spine", neck="chest", head="neck",
              uarmN="chest", farmN="uarmN", handN="farmN", weapon="handN",
              uarmF="chest", farmF="uarmF", handF="farmF",
              thighN="hips", shinN="thighN", footN="shinN", thighF="hips", shinF="thighF", footF="shinF")

# Coat panels: (name, anchor in the hips frame (fwd, lateral, up), outward direction, stiffness)
TAILS = (("tailB", (-0.12, 0.0, 0.04), (-1.0, 0.0), 1.0),
         ("tailN", (0.02, -0.14, 0.04), (0.10, -1.0), 1.25),
         ("tailF", (0.02, 0.14, 0.04), (0.10, 1.0), 1.25))


def rest_frames(D):
    """Straight-limbed reference pose used for binding meshes."""
    s = D["scale"]
    T = {}
    up, lat, dn, fw = Vector((0, 0, 1)), Vector((0, 1, 0)), Vector((0, 0, -1)), Vector((1, 0, 0))
    T["root"] = frame((0, 0, 0), up, lat)
    z = D["hip"]
    T["hips"] = frame((0, 0, z), up, lat)
    z += D["spine0"]
    T["spine"] = frame((0, 0, z), up, lat)
    z += D["spine"]
    T["chest"] = frame((0, 0, z), up, lat)
    sh = z + D["sh_up"]
    z += D["chest"]
    T["neck"] = frame((0, 0, z), up, lat)
    T["head"] = frame((0, 0, z + D["neck"]), up, lat)
    for sd, tag in ((-1, "N"), (1, "F")):
        y = sd * D["sh_w"]
        ez = sh - bone(D, "uarm", tag)
        T["uarm" + tag] = frame((0, y, sh), dn, lat)
        T["farm" + tag] = frame((0, y, ez), dn, lat)
        T["hand" + tag] = frame((0, y, ez - bone(D, "farm", tag)), dn, lat)
        y = sd * D["hip_w"]
        hz = D["hip"] - 0.02 * s
        T["thigh" + tag] = frame((0, y, hz), dn, lat)
        T["shin" + tag] = frame((0, y, hz - D["thigh"]), dn, lat)
        T["foot" + tag] = frame((0, y, hz - D["thigh"] - D["shin"]), fw, lat)
    h = T["hand" + D.get("armed", "N")].translation + dn * D["hand"] * 0.6
    T["weapon"] = frame(h, fw, lat)
    for name in D.get("more", {}):                            # `lay`: where such a bone lies in the straight figure, if cloth hangs between it and the body
        T[name] = D["lay"][name](T) if name in D.get("lay", {}) else frame(h, up, lat)
    for name, anc, outw, _ in D.get("tails", TAILS):
        p = Vector((anc[0], anc[1], D["hip"] + anc[2]))
        for i in range(3):
            T[f"{name}{i}"] = frame(p + dn * D["tail_seg"] * i, dn, lat)
    return T


LENGTH = dict(root=0.2, hips=0.12, spine=0.2, chest=0.26, neck=0.08, head=0.36, uarmN=0.3, farmN=0.28, handN=0.08,
              uarmF=0.3, farmF=0.28, handF=0.08, weapon=0.6, thighN=0.45, shinN=0.43, footN=0.2,
              thighF=0.45, shinF=0.43, footF=0.2)


def build_armature(name, D):
    rest = rest_frames(D)
    parent = dict(PARENT, weapon="hand" + D.get("armed", "N"), **{name: "root" for name in D.get("more", {})})
    if "long" in D:                                       # an arm that can stretch hands its size to nothing that hangs on it
        parent.update(uarmF="root", farmF="root", handF="root")
    for t in D.get("tails", TAILS):
        for i in range(3):
            parent[f"{t[0]}{i}"] = "hips" if i == 0 else f"{t[0]}{i - 1}"
    arm = bpy.data.armatures.new(name)
    ob = bpy.data.objects.new(name, arm)
    bpy.context.scene.collection.objects.link(ob)
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.mode_set(mode="EDIT")
    for b, m in rest.items():
        eb = arm.edit_bones.new(b)
        eb.head = m.translation
        ln = LENGTH.get(b, D["tail_seg"]) * D["scale"]
        eb.tail = m.translation + m.col[1].xyz * ln
        eb.align_roll(m.col[2].xyz)
        eb.use_connect = False
    for b, p in parent.items():
        if p:
            arm.edit_bones[b].parent = arm.edit_bones[p]
    bpy.ops.object.mode_set(mode="OBJECT")
    ob.show_in_front = True
    for pb in ob.pose.bones:
        pb.rotation_mode = "QUATERNION"
    return ob, rest, parent


# ------------------------------------------------------------------ timeline

def _ease(kind, u):
    if kind == "lin":
        return u
    if kind == "in":
        return u * u
    if kind == "in3":
        return u * u * u
    if kind == "out":
        return 1 - (1 - u) ** 2
    if kind == "out3":
        return 1 - (1 - u) ** 3
    if kind == "hold":
        return 0.0 if u < 1 else 1.0
    return u * u * (3 - 2 * u)


class Clip:
    """keys: [(time in ticks (1/60 s), {pose overrides}, ease into this key)]

    frames: list of (sample time, duration in ticks) actually drawn. Drawn frames are held,
    like hand animation, rather than sampled at 60 fps.
    """

    def __init__(self, name, keys, frames, loop=False, wind=0.0, fall=0.0, base=None, func=None, events=None):
        self.name, self.loop, self.wind, self.fall = name, loop, wind, fall
        self.func = func
        self.events = events or {}
        self.keys = []
        cur = dict(DEFAULT)
        cur.update(base or {})
        for k in keys:
            t, ov = k[0], k[1]
            cur = dict(cur)
            cur.update(ov)
            self.keys.append((t, cur, k[2] if len(k) > 2 else "smooth"))
        self.frames = frames
        self.length = sum(f[1] for f in frames)

    def pose(self, t):
        if self.func:
            p = dict(DEFAULT)
            p.update(self.keys[0][1] if self.keys else {})
            p.update(self.func(t))
            return p
        ks = self.keys
        if self.loop:
            t = t % self.length
        if t <= ks[0][0]:
            return dict(ks[0][1])
        for (t0, a, _), (t1, b, e) in zip(ks, ks[1:]):
            if t <= t1:
                u = _ease(e, (t - t0) / max(t1 - t0, 1e-6))
                return {k: a[k] + (b[k] - a[k]) * u for k in a}
        return dict(ks[-1][1])


def periodic(points, u):
    """Closed Catmull-Rom through [(phase, value...)]; u in 0..1."""
    u = u % 1.0
    n = len(points)
    for i in range(n):
        p1, p2 = points[i], points[(i + 1) % n]
        a, b = p1[0], p2[0] + (1.0 if i == n - 1 else 0.0)
        uu = u if u >= points[0][0] else u + 1.0
        if a <= uu <= b:
            p0, p3 = points[i - 1], points[(i + 2) % n]
            t = (uu - a) / (b - a)
            return [0.5 * (2 * q1 + (q2 - q0) * t + (2 * q0 - 5 * q1 + 4 * q2 - q3) * t * t
                           + (3 * q1 - q0 - 3 * q2 + q3) * t ** 3)
                    for q0, q1, q2, q3 in zip(p0[1:], p1[1:], p2[1:], p3[1:])]
    return list(points[0][1:])


def simulate_tails(clip, D, substeps=4):
    """Cloth-ish chains for the coat panels, integrated at 240 Hz over the clip."""
    tails = D.get("tails", TAILS)
    seg = D["tail_seg"]
    pos, prev = {}, {}
    out = {}
    dt = 1.0 / (60 * substeps)
    pre = int(clip.length) * (3 if clip.loop else 1)
    total = clip.length
    t0 = -pre if clip.loop else -20
    steps = int((total - t0) * substeps) + 1
    want = sorted({round(f[0], 3) for f in clip.frames})
    wi = 0
    for st in range(steps + 1):
        t = t0 + st / substeps
        P = clip.pose(t if clip.loop else max(t, 0))
        T = solve(P, D)
        hips, fl = T["hips"], P["flare"]
        R = hips.to_3x3()  # columns: lateral, up, forward
        fwd, lat, up = -R.col[2], R.col[0], R.col[1]
        fwd = lat.cross(up)
        for name, anc, outw, stiff in tails:
            a = hips.translation + fwd * anc[0] + lat * anc[1] + up * anc[2]
            rest_dir = (-up * 1.0 + fwd * outw[0] * (0.30 + fl) + lat * outw[1] * (0.22 + fl)).normalized()
            pts = pos.get(name)
            if pts is None:
                pts = [a + rest_dir * seg * i for i in range(4)]
                pos[name], prev[name] = pts, [p.copy() for p in pts]
            pv = prev[name]
            pts[0], pv[0] = a.copy(), a.copy()
            flutter = math.sin(t * 0.55 + anc[1] * 9) * 0.5 + math.sin(t * 0.31 + 2) * 0.5
            wind = Vector((-clip.wind, 0, clip.fall + (abs(clip.wind) * 0.10 * flutter)))
            for i in range(1, 4):
                v = (pts[i] - pv[i]) * (1 - 0.075)
                acc = Vector((0, 0, -16.0)) + wind * (1.0 + 0.35 * i)
                target = pts[i - 1] + rest_dir * seg
                acc += (target - pts[i]) * (150.0 * stiff / (i * i))
                new = pts[i] + v + acc * dt * dt
                pv[i] = pts[i]
                pts[i] = new
            for _ in range(3):
                for i in range(1, 4):
                    d = pts[i] - pts[i - 1]
                    pts[i] = pts[i - 1] + d.normalized() * seg
            # Cloth never folds harder than this from one segment to the next.
            for i in range(1, 4):
                ref = rest_dir if i == 1 else (pts[i - 1] - pts[i - 2]).normalized()
                lim = math.radians(80 if i == 1 else 34)
                d = (pts[i] - pts[i - 1]).normalized()
                ang = math.acos(max(-1, min(1, d.dot(ref))))
                if ang > lim:
                    axis = ref.cross(d)
                    if axis.length > 1e-6:
                        d = Matrix.Rotation(lim, 3, axis.normalized()) @ ref
                pts[i] = pts[i - 1] + d * seg
            # The back panel rests behind the rear leg instead of cutting through it.
            if name.startswith("tailB") and fl < 0.2:
                back = min((T["thigh" + k].col[1].xyz for k in "NF"), key=lambda q: q.x / max(-q.z, 0.15))
                lim = back.x / max(-back.z, 0.15) - 0.12
                for i in range(1, 4):
                    d = pts[i] - pts[i - 1]
                    if d.z < 0 and d.x > -d.z * lim:
                        d.x = -d.z * lim
                        pts[i] = pts[i - 1] + d.normalized() * seg
        while wi < len(want) and t >= want[wi] - 1e-6:
            out[want[wi]] = {n: [p.copy() for p in pos[n]] for n in pos}
            wi += 1
    return out


def tail_frames(points, lat):
    F = {}
    for name, pts in points.items():
        for i in range(3):
            F[f"{name}{i}"] = frame(pts[i], pts[i + 1] - pts[i], lat)
    return F


def key_clip(ob, rest, parent, clip, D, start):
    """Writes a clip as keyframes from scene frame `start` (one scene frame per drawn frame)."""
    tails = simulate_tails(clip, D)
    order = []

    def visit(b):
        if b in order:
            return
        if parent[b]:
            visit(parent[b])
        order.append(b)
    for b in parent:
        visit(b)
    anchors = []
    for i, (t, dur) in enumerate(clip.frames):
        P = clip.pose(t)
        T = solve(P, D)
        tf = tail_frames(tails[round(t, 3)], T["hips"].col[0].xyz)
        if P["brot"]:
            pass  # the hips frame already carries the rotation, so the chains follow it
        T.update(tf)
        f = start + i
        for b in order:
            pb = ob.pose.bones[b]
            p = parent[b]
            if p:
                base = T[p] @ rest[p].inverted() @ rest[b]
            else:
                base = rest[b]
            m = base.inverted() @ T[b]
            loc, rot, size = m.decompose()
            pb.location = loc
            pb.rotation_quaternion = rot
            pb.keyframe_insert("location", frame=f, group=b)
            pb.keyframe_insert("rotation_quaternion", frame=f, group=b)
            if "long" in D and b in ("uarmF", "farmF"):
                pb.scale = size
                pb.keyframe_insert("scale", frame=f, group=b)
        ob.scale = (P["sqx"], 1, P["sqz"])
        ob.keyframe_insert("scale", frame=f)

        def pt(v):
            return [round(v.x * P["sqx"], 4), round(v.z * P["sqz"], 4)]
        wm = T["weapon"]
        anchors.append(dict(
            t=t, dur=dur,
            neck=pt(T["neck"] @ Vector((0, 0.03, 0))),
            head=pt(T["head"] @ Vector((0, 0.18, 0))),
            hips=pt(T["hips"].translation),
            hand=pt(wm.translation),
            tip=pt(wm @ Vector((0, D.get("blade", 1.45), 0))),
            footN=pt(T["footN"].translation), footF=pt(T["footF"].translation),
            miss=round(solve.miss, 3), held=dict(weapon=P["wz"], second=P["vz"], grip=P["grip"], pick=round(P["pick"]) if P["pick"] else i, **({"pick2": round(P["pick2"])} if P["pick2"] else {}), **({"other": 1} if P["other"] else {})),
            pose=dict(turn=round(P["brot"] % 360, 3), pivot=[round(P["hx"] + P["bpx"] + P["ox"], 4), round(P["hz"] * D["scale"] + P["bpz"] + P["oz"], 4)],
                      key=pose_key(P, D.get("free", ())))))
    return anchors


def pose_key(P, free=()):
    """Two drawings with the same key show the same pose, only turned or moved as a whole. free: numbers that move nothing but parts that are never drawn over."""
    text = ",".join(f"{k}{P[k]:.3f}" for k in sorted(P) if k not in ("brot", "ox", "oz", "wz", "vz", "pick", "pick2", *free) and (k != "other" or P[k]))
    return hashlib.md5(text.encode()).hexdigest()[:10]


SPOTS = (("head", 0.17, 0.27), ("chest", 0.17, 0.19), ("hips", 0.0, 0.18), ("shinN", 0.0, 0.13), ("shinF", 0.0, 0.13),
         ("footN", 0.0, 0.12), ("footF", 0.0, 0.12), ("footN", 0.2, 0.05), ("footF", 0.2, 0.05), ("farmN", 0.0, 0.07), ("farmF", 0.0, 0.07))


def settle(P, D):
    """Moves a pose up or down until its lowest part just touches the ground."""
    P = {**DEFAULT, **P, "oz": 0.0}
    T, s = solve(P, D), D["scale"]
    P["oz"] = -min((T[b] @ Vector((0, along * s, 0))).z - r * s for b, along, r in SPOTS)
    return P


# ------------------------------------------------------------------ skinning

def bind(ob, arm, groups):
    """groups: {bone: [weight per vertex]} or a bone name for a rigid part."""
    n = len(ob.data.vertices)
    if isinstance(groups, str):
        groups = {groups: [1.0] * n}
    for b, ws in groups.items():
        g = ob.vertex_groups.new(name=b)
        for i, w in enumerate(ws):
            if w > 1e-4:
                g.add([i], float(w), "REPLACE")
    mod = ob.modifiers.new("Armature", "ARMATURE")
    mod.object = arm
    ob.parent = arm
    return ob


def chain_weights(ob, joints, soft):
    """joints: [(bone, z where it hands over to the next bone)], top to bottom, last z ignored."""
    zs = [v.co.z for v in ob.data.vertices]
    res = {b: [0.0] * len(zs) for b, _ in joints}
    for i, z in enumerate(zs):
        rem = 1.0
        for j, (b, lim) in enumerate(joints):
            if j == len(joints) - 1:
                res[b][i] += rem
                break
            u = min(max((z - (lim - soft)) / (2 * soft), 0), 1)
            u = u * u * (3 - 2 * u)
            res[b][i] += rem * u
            rem *= 1 - u
            if rem < 1e-4:
                break
    return res
