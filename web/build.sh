#!/usr/bin/env bash
# Builds the browser version. Result: game/export/page, a folder any web host can serve.
#   web/build.sh            then open it with:  python3 -m http.server -d game/export/page 8000
#   SPLIT=1 web/build.sh    also cuts the engine into two files, for hosts that limit the size of a file. The second half
#                           holds the engine code this game never called while web/profile.js was recording it.
#                           Needs wasm-split (from Binaryen) on the PATH.
#   SPLIT=record web/build.sh   records web/engine.profile again first. Only needed after changing Godot version.
# The page ships the game as plain files (pictures, sounds, fonts, and in one JSON the scripts and the models of the places)
# and packs them in memory. Its pictures travel as lossless WebP: exactly the same pixels, less than half the size (needs Pillow).
set -euo pipefail
cd "$(dirname "$0")/.."
out=game/export/page; raw=game/export/web
rm -rf game/export/page; mkdir -p "$out" "$raw"; touch game/export/.gdignore
godot --headless --path game --export-release "Web" export/web/index.html > "$raw/export.log" 2>&1 || { tail -20 "$raw/export.log"; exit 1; }
cp "$raw/index.js" "$out/engine.js"
cp "$raw/index.audio.worklet.js" "$out/engine.audio.worklet.js"
cp "$raw/index.audio.position.worklet.js" "$out/engine.audio.position.worklet.js"
cp "$raw/index.wasm" "$out/engine.wasm"
cp game/fonts/*.woff web/cover.jpg "$out/"
# the engine and the fonts ask for their licences to travel with them
{ echo "Dead Sols runs on Godot Engine and uses the font Saira Condensed. Their licences:"
  for l in web/GODOT-LICENSE.txt game/fonts/SairaCondensed-LICENSE.txt; do printf '\n\n----------\n\n'; cat "$l"; done; } > "$out/licences.txt"
python3 - "$out" <<'P'
import base64, glob, json, os, re, shutil, sys
from concurrent.futures import ProcessPoolExecutor
from PIL import Image, ImageChops
out, g = sys.argv[1], "game"
text = ["project.godot", "main.tscn", ".godot/global_script_class_cache.cfg"]
for pat in ("src/*.gd", "src/arms/*.gd", "src/*.gdshader", "src/*.gdshaderinc", "rooms/*.json", "art/*/*.json"):
    text += [os.path.relpath(f, g) for f in sorted(glob.glob(f"{g}/{pat}"))]
files = {t: open(f"{g}/{t}").read() for t in text}
for f in sorted(glob.glob(f"{g}/art/*/*.bin")):          # many hosts refuse .bin files, so these travel as text
    files[os.path.relpath(f, g)] = [base64.b64encode(open(f, "rb").read()).decode()]
json.dump(files, open(f"{out}/game.json", "w"), indent=0)
for pat in ("icon.png", "sound/*.wav", "sound/*.ogg", "fonts/*.woff"):
    for f in sorted(glob.glob(f"{g}/{pat}")):
        dst = f"{out}/game/{os.path.relpath(f, g)}"
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copyfile(f, dst)


# Her other weapons are read in the middle of the game, so their sheets are cut into strips that take only a moment each (Art.Half).
STRIP = 512


def squeeze(f):
    dst = f"{out}/game/{os.path.relpath(f, g)[:-4]}"
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    im = Image.open(f)
    if im.mode not in ("RGB", "RGBA"):
        im = im.convert("RGBA" if "transparency" in im.info or "A" in im.mode else "RGB")
    parts = {f"{dst}.webp": im}
    if "/hero_" in os.path.dirname(f):
        parts = {f"{dst}.{i}.webp": im.crop((0, y, im.width, min(y + STRIP, im.height))) for i, y in enumerate(range(0, im.height, STRIP))}
    for name, part in parts.items():
        part.save(name, "WEBP", lossless=True, quality=100, method=5, exact=True)
        if any(high for _, high in ImageChops.difference(part, Image.open(name).convert(part.mode)).getextrema()):
            raise SystemExit(f"{name} is not the same picture as {f}")


with ProcessPoolExecutor(max(1, (os.cpu_count() or 4) - 1)) as ex:
    list(ex.map(squeeze, sorted(glob.glob(f"{g}/art/*/*.png"))))
P
# writes the file list with sizes into the page, for the loading bar
index() { python3 - "$out" <<'P'
import glob, json, os, re, sys
out = sys.argv[1]
sizes = {os.path.relpath(f, out): os.path.getsize(f) for f in sorted(glob.glob(f"{out}/**/*", recursive=True)) if os.path.isfile(f)}
need = {k: v for k, v in sizes.items() if k.startswith("game") or k.endswith(".wasm")}
page = open("web/index.html").read()
page = re.sub(r"/\*FILES\*/.*?/\*END\*/", lambda m: json.dumps(need, indent=1).replace("\n", ""), page, flags=re.S)
open(f"{out}/index.html", "w").write(page)
sizes["index.html"] = len(page)
print(f"{len(sizes)} files, {sum(sizes.values()) / 1048576:.1f} MB; largest {max(sizes.values()) / 1048576:.1f} MB")
P
}
index
if [ -n "${SPLIT:-}" ]; then
  has=(sign-ext mutable-globals nontrapping-float-to-int bulk-memory bulk-memory-opt call-indirect-overlong simd exception-handling reference-types multivalue)
  if [ "$SPLIT" = record ]; then
    wasm-split "${has[@]/#/--enable-}" --instrument "$raw/index.wasm" -o "$raw/record.wasm"
    node web/profile.js "$raw/record.wasm" web/engine.profile
  fi
  wasm-split "${has[@]/#/--enable-}" --profile=web/engine.profile --no-placeholders --import-namespace=primary --export-prefix=% \
    "$raw/index.wasm" -o1 "$out/engine.wasm" -o2 "$out/engine.2.wasm"
  index
fi
