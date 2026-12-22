"""Turns Blender's data passes into flat fills and ink lines.

Lines come from three places, each with its own weight:
  outline  the figure against nothing          (thickest)
  form     one part against another, or a jump in depth
  crease   a hard fold inside one part         (thinnest)

Everything is computed on a supersampled image with hard thresholds, then averaged
down, so edges end up crisp with clean anti-aliasing instead of soft.
"""
import cv2
import numpy as np
import OpenEXR


def read_passes(path):
    """Multilayer EXR -> dict of arrays keyed by pass name."""
    out = {}
    with OpenEXR.File(path) as f:
        for part in f.parts:
            for name, ch in part.channels.items():
                out[name.split(".", 1)[-1] if name.startswith("ViewLayer") else name] = np.asarray(ch.pixels)
    return normalise(out)


def normalise(raw):
    """Channel naming differs between Blender versions; collapse to flat/shade/meta/idn/ao/N/Z/A."""
    d = {}

    def grab(prefix, comps):
        for c in comps:
            hits = [k for k in raw if k.split(".")[0] == prefix and k.split(".")[-1] == c]
            if hits:
                yield raw[hits[0]]

    def color(prefix, comps=("R", "G", "B")):
        for k, v in raw.items():
            if k == prefix and v.ndim == 3:
                return v[..., :3]
        got = list(grab(prefix, comps))
        return np.stack(got, -1) if len(got) == 3 else None

    d["flat"], d["shade"], d["meta"] = color("flat"), color("shade"), color("meta")
    d["N"] = color("Normal", ("X", "Y", "Z"))
    if d["N"] is None:
        d["N"] = color("Normal")

    def scalar(prefix):
        for k, v in raw.items():
            if k.split(".")[0] == prefix:
                return v if v.ndim == 2 else v[..., 0]
        return None

    d["Z"] = scalar("Depth") if scalar("Depth") is not None else scalar("Z")
    d["idn"], d["ao"] = scalar("idn"), scalar("ao")
    lc = next((v for k, v in raw.items() if k == "linec"), None)
    comb = [v for k, v in raw.items() if k.startswith("Combined")]
    if comb and comb[0].ndim == 3:
        d["A"] = comb[0][..., 3]
    else:
        d["A"] = [v for k, v in raw.items() if k.startswith("Combined") and k.endswith("A")][0]
    missing = [k for k, v in d.items() if v is None]
    if missing:
        raise SystemExit(f"passes missing: {missing}; file has {sorted(raw)}")
    d["linec"] = None if lc is None else lc[..., :3]
    return d


def to_srgb(c):
    c = np.clip(c, 0, 1)
    return np.where(c <= 0.0031308, c * 12.92, 1.055 * np.power(c, 1 / 2.4) - 0.055)


def value_noise(h, w, cell, seed, octaves=2, origin=(0, 0)):
    """Smooth 0..1 noise. `origin` (x, y) anchors it, so neighbouring tiles agree."""
    out = np.zeros((h, w), np.float32)
    amp, total = 1.0, 0.0
    for o in range(octaves):
        c = max(cell / 2 ** o, 2)
        ox, oy = origin[0] / c, origin[1] / c
        ix, iy = int(np.floor(ox)) - 1, int(np.floor(oy)) - 1
        nx, ny = int(w / c) + 5, int(h / c) + 5
        gx, gy = np.meshgrid(np.arange(ix, ix + nx, dtype=np.int64), np.arange(iy, iy + ny, dtype=np.int64))
        q = (gx * 374761393 + gy * 668265263 + (seed + o * 17) * 1442695041) & 0xFFFFFFFF
        q = ((q ^ (q >> 13)) * 1274126177) & 0xFFFFFFFF
        g = ((q ^ (q >> 16)) & 0xFFFF).astype(np.float32) / 65535
        mx = np.broadcast_to((np.arange(w, dtype=np.float32) / c + (ox - ix))[None], (h, w))
        my = np.broadcast_to((np.arange(h, dtype=np.float32) / c + (oy - iy))[:, None], (h, w))
        out += amp * cv2.remap(g, mx.astype(np.float32), my.astype(np.float32), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        total += amp
        amp *= 0.5
    return np.clip(out / total, 0, 1)


def edges(p, depth_jump=0.05, crease_deg=38.0):
    a = p["A"] > 0.5
    idn = np.where(a, np.rint(p["idn"]), -1).astype(np.int32)
    z = np.where(a, p["Z"], 0).astype(np.float32)
    n = p["N"].astype(np.float32)
    # meta.b carries flags: +1 emissive, +2 no crease lines
    crease_ok = (p["meta"][..., 2] < 1.5) & a
    outline = np.zeros(a.shape, bool)
    form = np.zeros(a.shape, bool)
    crease = np.zeros(a.shape, bool)
    cosc = np.cos(np.radians(crease_deg))
    for ax in (0, 1):
        s0 = [slice(None)] * 2
        s1 = [slice(None)] * 2
        s0[ax], s1[ax] = slice(None, -1), slice(1, None)
        s0, s1 = tuple(s0), tuple(s1)
        aa, ab = a[s0], a[s1]
        both = aa & ab
        out = aa != ab
        idd = both & (idn[s0] != idn[s1])
        # A steep surface changes depth fast without being an edge, so compare against its own slope.
        nz = np.minimum(np.abs(n[s0][..., 1]), np.abs(n[s1][..., 1]))
        dz = both & ~idd & (np.abs(z[s0] - z[s1]) > depth_jump * (1 + 1.5 * (1 - nz)))
        dt = (n[s0] * n[s1]).sum(-1)
        cr = both & ~idd & ~dz & (dt < cosc) & crease_ok[s0] & crease_ok[s1]
        for m, hit in ((outline, out), (form, idd | dz), (crease, cr)):
            m[s0] |= hit
            m[s1] |= hit
    return a, outline, form & ~outline, crease & ~outline & ~form


def dist_to(mask):
    if not mask.any():
        return np.full(mask.shape, 1e6, np.float32)
    return cv2.distanceTransform((~mask).astype(np.uint8), cv2.DIST_L2, 5)


def ink(p, ss, ink_rgb=(0x12, 0x0E, 0x1C), w_out=1.25, w_form=0.85, w_crease=0.5, color_lines=0.45,
        depth_jump=0.05, crease_deg=38.0, noise=0.25, noise_cell=40, seed=1, hatch=None, layers=False, origin=(0, 0)):
    """Returns float RGBA (sRGB, straight alpha) at 1/ss size. Widths are half-widths in output pixels.

    color_lines  0 = black interior lines, 1 = interior lines take the darkened fill colour
    hatch        dict(spacing, angle, lo, hi): parallel strokes where ambient occlusion is strong
    layers=True  also returns {'line','fill','shadow'} separately, for painting over in Krita
    """
    h, w = p["A"].shape
    a, e_out, e_form, e_crease = edges(p, depth_jump, crease_deg)
    ink_c = np.array(ink_rgb, np.float32) / 255.0
    flat, shade = to_srgb(p["flat"]).astype(np.float32), to_srgb(p["shade"]).astype(np.float32)
    lit = p["meta"][..., 0] > 0.5
    # Remove single-pixel speckle from the shadow edge so it reads as one brush shape.
    k = max(3, int(ss) | 1)
    lit = cv2.medianBlur(lit.astype(np.uint8) * 255, min(k * 2 + 1, 13)) > 127
    fill = np.where(lit[..., None], flat, shade)

    wmap = np.clip(p["meta"][..., 1], 0, 4).astype(np.float32)
    # Let each part's weight reach across the silhouette, where there is no part to read it from.
    wmap = cv2.dilate(wmap, np.ones((3, 3), np.uint8), iterations=int(3 * ss))
    var = 1.0 + noise * (value_noise(h, w, noise_cell * ss, seed, origin=origin) * 2 - 1)
    # Coverage is fractional: a thin line gets lighter instead of breaking into dashes.
    cover = np.zeros((h, w), np.float32)
    outer = np.zeros((h, w), np.float32)
    for mask, width, is_out in ((e_out, w_out, True), (e_form, w_form, False), (e_crease, w_crease, False)):
        if width <= 0:
            continue
        hit = np.clip(width * ss * wmap * var - dist_to(mask), 0, 1)
        cover = np.maximum(cover, hit)
        if is_out:
            outer = hit

    if hatch:
        ao = cv2.GaussianBlur(p["ao"].astype(np.float32), (0, 0), 1.6 * ss)
        ang = np.radians(hatch.get("angle", 52))
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        xx += origin[0]
        yy += origin[1]
        wob = value_noise(h, w, 26 * ss, seed + 7, origin=origin) * 5 * ss
        sp = hatch["spacing"] * ss
        t = (xx * np.sin(ang) + yy * np.cos(ang) + wob) / sp
        tri = np.abs((t % 1.0) - 0.5) * 2
        strength = np.clip((hatch["hi"] - ao) / (hatch["hi"] - hatch["lo"]), 0, 1)
        strength *= (value_noise(h, w, 60 * ss, seed + 9, origin=origin) > hatch.get("skip", 0.32))
        stroke = np.clip((strength * hatch.get("max", 0.42) - tri) * sp * 0.5 + 0.5, 0, 1) * (strength > 0.02)
        cover = np.maximum(cover, stroke * a * (p["meta"][..., 2] < 0.5) * hatch.get("alpha", 1.0))

    line_rgb = ink_c * (1 - color_lines) + shade * 0.42 * color_lines
    if p.get("linec") is not None:
        lc = to_srgb(p["linec"]).astype(np.float32)
        line_rgb = np.where(lc.max(-1, keepdims=True) > 0.002, lc, line_rgb)
    line_rgb = np.where((outer[..., None] > 0.5) | ~a[..., None], ink_c, line_rgb)

    c3 = cover[..., None]
    rgb = np.where(a[..., None], line_rgb * c3 + fill * (1 - c3), line_rgb)
    alpha = np.maximum(a, cover).astype(np.float32)
    res = down(rgb, alpha, ss)
    if not layers:
        return res
    return res, {
        "line": down(line_rgb, cover, ss),
        "fill": down(flat, a.astype(np.float32), ss),
        "shadow": down(shade, (a & ~lit).astype(np.float32), ss),
    }


def down(rgb, alpha, ss):
    ss = int(ss)
    h, w = alpha.shape
    h, w = h // ss * ss, w // ss * ss
    pm = np.dstack([rgb * alpha[..., None], alpha])[:h, :w].astype(np.float32)
    pm = pm.reshape(h // ss, ss, w // ss, ss, 4).mean((1, 3))
    al = pm[..., 3:4]
    return np.dstack([np.where(al > 1e-5, pm[..., :3] / np.maximum(al, 1e-5), 0), al])


def save(path, rgba):
    im = (np.clip(rgba, 0, 1) * 255 + 0.5).astype(np.uint8)
    if not cv2.imwrite(str(path), cv2.cvtColor(im, cv2.COLOR_RGBA2BGRA)):
        raise SystemExit(f"could not write {path}")
