#!/usr/bin/env bash
# Builds the browser version: exports the game and wraps it in web/index.html.  Result: game/export/page
#   web/build.sh          then open it with:  python3 -m http.server -d game/export/page 8000
set -euo pipefail
cd "$(dirname "$0")/.."
out=game/export/page; raw=game/export/web
mkdir -p "$out" "$raw"; touch game/export/.gdignore
godot --headless --path game --export-release "Web" export/web/index.html > "$raw/export.log" 2>&1 || { tail -20 "$raw/export.log"; exit 1; }
if grep -rq "valid=false" game --include=*.import; then echo "a picture failed to import; open the project in Godot once and try again"; exit 1; fi
gzip -9 -c "$raw/index.wasm" > "$out/engine.wasm.gz"
cp "$raw/index.pck" "$out/game.pck"
cp "$raw/index.js" "$out/engine.js"
cp "$raw/index.audio.worklet.js" "$out/engine.audio.worklet.js"
cp "$raw/index.audio.position.worklet.js" "$out/engine.audio.position.worklet.js"
cp game/fonts/*.woff web/cover.jpg "$out/"
python3 - "$out" <<'P'
import json, os, re, sys
out = sys.argv[1]
sizes = {f: os.path.getsize(f"{out}/{f}") for f in ("engine.wasm.gz", "game.pck")}
page = open("web/index.html").read()
page = re.sub(r"/\*FILES\*/.*?/\*END\*/", lambda m: json.dumps(sizes), page, flags=re.S)
open(f"{out}/index.html", "w").write(page)
P
du -h "$out"/* | sort -h | tail -4
