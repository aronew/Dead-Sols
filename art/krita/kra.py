"""Writes a layered, animated Krita file without needing Krita. A .kra is a zip: XML for the layer stack and the
timeline, and 64 x 64 pixel tiles for every drawing."""
import uuid
import zipfile

import cv2
import numpy as np

HEAD = "<?xml version=\"1.0\" encoding=\"UTF-8\"?>\n"
DOC = HEAD + "<!DOCTYPE DOC PUBLIC '-//KDE//DTD krita 2.0//EN' 'http://www.calligra.org/DTD/krita-2.0.dtd'>\n"     # Krita refuses the file without it


def tiles(rgba):
    """uint8 RGBA picture -> Krita tile data (raw tiles; the zip does the compressing)."""
    h, w = rgba.shape[:2]
    big = np.zeros(((h + 63) // 64 * 64, (w + 63) // 64 * 64, 4), np.uint8)
    big[:h, :w] = rgba[..., [2, 1, 0, 3]]
    out = []
    for y in range(0, big.shape[0], 64):
        for x in range(0, big.shape[1], 64):
            t = big[y:y + 64, x:x + 64]
            if t[..., 3].any():
                raw = b"\0" + t.tobytes()
                out.append(b"%d,%d,LZF,%d\n" % (x, y, len(raw)) + raw)
    return b"VERSION 2\nTILEWIDTH 64\nTILEHEIGHT 64\nPIXELSIZE 4\nDATA %d\n" % len(out) + b"".join(out)


def write(path, w, h, layers, holds, fps=60, title="clip"):
    """layers: [(name, [uint8 RGBA or None per drawing])], top one first. holds: ticks each drawing stays up."""
    starts = [sum(holds[:i]) for i in range(len(holds))]
    end = sum(holds) - 1
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr(zipfile.ZipInfo("mimetype"), "application/x-krita")
        nodes = []
        for k, (name, pics) in enumerate(layers):
            fn = "layer%d" % (k + 2)
            nodes.append(f'   <layer name="{name}" filename="{fn}" keyframes="{fn}.keyframes.xml" nodetype="paintlayer" colorspacename="RGBA" compositeop="normal" '
                         f'opacity="255" visible="1" locked="0" collapsed="0" intimeline="1" onionskin="0" x="0" y="0" channelflags="" channellockflags="" colorlabel="0" '
                         f'uuid="{{{uuid.uuid4()}}}"/>')
            keys = []
            for i, pic in enumerate(pics):
                fr = fn if i == 0 else f"{fn}.f{i}"
                keys.append(f'  <keyframe time="{starts[i]}" color-label="0" frame="{fr}"><offset type="point" x="0" y="0"/></keyframe>')
                z.writestr(f"clip/layers/{fr}", tiles(pic if pic is not None else np.zeros((h, w, 4), np.uint8)))
                z.writestr(f"clip/layers/{fr}.defaultpixel", b"\0\0\0\0")
            z.writestr(f"clip/layers/{fn}.keyframes.xml", HEAD + '<keyframes xmlns="http://www.calligra.org/DTD/krita-keyframes">\n <channel name="content">\n'
                       + "\n".join(keys) + "\n </channel>\n</keyframes>\n")
        z.writestr("maindoc.xml", DOC + f'<DOC xmlns="http://www.calligra.org/DTD/krita" kritaVersion="5.2.0" syntaxVersion="2.0" editor="Krita">\n'
                   f' <IMAGE name="clip" description="{title}" mime="application/x-kra" width="{w}" height="{h}" x-res="72" y-res="72" colorspacename="RGBA" '
                   f'profile="sRGB-elle-V2-srgbtrc.icc">\n  <layers>\n' + "\n".join(nodes) + "\n  </layers>\n"
                   f'  <animation>\n   <framerate type="value" value="{fps}"/>\n   <range type="timerange" from="0" to="{end}"/>\n'
                   f'   <currentTime type="value" value="0"/>\n  </animation>\n </IMAGE>\n</DOC>\n')
        z.writestr("documentinfo.xml", HEAD + f'<document-info xmlns="http://www.calligra.org/DTD/document-info">\n <about>\n  <title>{title}</title>\n </about>\n</document-info>\n')
        flat = np.zeros((h, w, 4), np.float32)
        for _, pics in reversed(layers):
            if pics[0] is not None:
                p = pics[0].astype(np.float32) / 255
                a = p[..., 3:]
                oa = a + flat[..., 3:] * (1 - a)
                flat = np.dstack([(p[..., :3] * a + flat[..., :3] * flat[..., 3:] * (1 - a)) / np.maximum(oa, 1e-5), oa])
        im = cv2.cvtColor((flat * 255 + 0.5).astype(np.uint8), cv2.COLOR_RGBA2BGRA)
        z.writestr("mergedimage.png", cv2.imencode(".png", im)[1].tobytes())
        s = 256 / max(w, h)
        z.writestr("preview.png", cv2.imencode(".png", cv2.resize(im, None, fx=s, fy=s, interpolation=cv2.INTER_AREA))[1].tobytes())
