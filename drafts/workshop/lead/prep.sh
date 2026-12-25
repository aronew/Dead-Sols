#!/bin/bash
# prep.sh AREA : makes the full copy for the builder of a district's first place out of the newest code (SW/area) and the final plan (SW/AREA, a light copy)
# Run it once per area, after the hologram code and the far cities are in SW/area. The light copy stays beside it as AREA.plan
set -e
SW=/tmp/claude-0/s/214224207069/scratchpad/sw; A=$1; case $A in harbour|towers|oldtown) ;; *) echo "harbour, towers or oldtown"; exit 1 ;; esac
cd "$SW"; [ -d "$A.plan" ] && { echo "$A.plan is there already"; exit 1; }
bash bin/copy.sh "$A.new" "$SW/area"
for f in "$A"/*.md "$A"/*.py "$A"/*.js "$A"/*.txt "$A"/*.sh; do [ -f "$f" ] && [ "$(basename "$f")" != README.md ] && cp -p "$f" "$A.new/"; done
[ -d "$A/pics" ] && cp -rp "$A/pics" "$A.new/pics"
cp -p "$A/game/rooms/${A}_01.json" "$A.new/game/rooms/"; for f in "$A"/game/tests/ways/"$A"*.json; do [ -f "$f" ] && cp -p "$f" "$A.new/game/tests/ways/"; done
[ -f "$A/art/blender/$A.py" ] && cp -p "$A/art/blender/$A.py" "$A.new/art/blender/"
python3 - "$A.new/game/rooms/${A}_01.json" "$A" <<'P'
import json, sys
f, a = sys.argv[1:]; d = json.load(open(f)); print('area in the room file:', d.get('area'))
if d.get('area') != a: s = open(f).read(); i = s.index('{') + 1; open(f, 'w').write(s[:i] + f'\n "area": "{a}",' + s[i:]); json.load(open(f))
P
mkdir -p "$A.new/art/source/holo"; for d in woman tiger solids signs people; do for f in figures/$d/*.json; do case $(basename "$f") in rows*|colours*) ;; *) [ -f "$f" ] && cp -p "$f" "$A.new/art/source/holo/" ;; esac; done; done
touch "$A.new/.own"; mv "$A" "$A.plan"; mv "$A.new" "$A"
cd "$A"; python3 art/area.py "$A" | tail -1; timeout 120 godot --headless --path game --import > /dev/null 2>&1 || true
timeout 60 godot --headless --path game --script /tmp/claude-0/s/214224207069/scratchpad/mk/probe/all.gd 2>&1 | grep -E "BAD|scripts,|Parse Error"
echo "$A is ready: $(du -sh . | cut -f1)"
