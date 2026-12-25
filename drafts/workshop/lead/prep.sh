#!/bin/bash
# prep.sh AREA [PLAN] : makes the full copy for the builder of a district's first place out of the newest code (SW/area) and the final plan (SW/PLAN, a light copy;
# without a second word SW/AREA). Run it once per area, after the hologram code and the far cities are in SW/area. An older light copy SW/AREA stays beside it as AREA.plan
set -e
SW=/tmp/claude-0/s/214224207069/scratchpad/sw; A=$1; P=${2:-$1}; case $A in harbour|towers|oldtown) ;; *) echo "harbour, towers or oldtown"; exit 1 ;; esac
cd "$SW"; [ -d "$A.plan" ] && { echo "$A.plan is there already"; exit 1; }
[ -f "$P/game/rooms/${P}_01.json" ] || { echo "no room file in $P"; exit 1; }
bash bin/copy.sh "$A.new" "$SW/area"
for f in "$P"/*.md "$P"/*.py "$P"/*.js "$P"/*.txt "$P"/*.sh; do [ -f "$f" ] && [ "$(basename "$f")" != README.md ] && cp -p "$f" "$A.new/"; done
[ -d "$P/pics" ] && cp -rp "$P/pics" "$A.new/pics"
cp -p "$P/game/rooms/${P}_01.json" "$A.new/game/rooms/${A}_01.json"
for f in "$P"/game/tests/ways/"$P".json "$P"/game/tests/ways/"$P"_flip.json; do [ -f "$f" ] && { n=$(basename "$f"); cp -p "$f" "$A.new/game/tests/ways/$A${n#$P}"; }; done
[ -f "$P/art/blender/$P.py" ] && cp -p "$P/art/blender/$P.py" "$A.new/art/blender/$A.py"
python3 - "$A.new/game/rooms/${A}_01.json" "$A" <<'PY'
import json, sys
f, a = sys.argv[1:]; d = json.load(open(f)); print('area in the room file:', d.get('area'))
if d.get('area') != a:
    s = open(f).read()
    if 'area' in d: s = s.replace('"area": "%s"' % d['area'], '"area": "%s"' % a)
    else: i = s.index('{') + 1; s = s[:i] + f'\n "area": "{a}",' + s[i:]
    open(f, 'w').write(s); assert json.load(open(f))['area'] == a
PY
mkdir -p "$A.new/art/source/holo"; for d in woman tiger solids signs people; do for f in figures/$d/*.json; do case $(basename "$f") in rows*|colours*) ;; *) [ -f "$f" ] && { [ -f "$A.new/art/source/holo/$(basename "$f")" ] || cp -p "$f" "$A.new/art/source/holo/"; } ;; esac; done; done      # those of the hologram code are newer: they stay
touch "$A.new/.own"; [ -d "$A" ] && mv "$A" "$A.plan"; mv "$A.new" "$A"
mkdir -p "out/$A"; [ "$P" = "$A" ] || { for f in story.png map.png; do [ -f "out/$P/$f" ] && cp -p "out/$P/$f" "out/$A/"; done; [ -d "out/$P/story" ] && cp -rp "out/$P/story" "out/$A/"; true; }
cd "$A"; python3 art/area.py "$A" | tail -1; timeout 120 godot --headless --path game --import > /dev/null 2>&1 || true
timeout 60 godot --headless --path game --script /tmp/claude-0/s/214224207069/scratchpad/mk/probe/all.gd 2>&1 | grep -E "BAD|scripts,|Parse Error"
node tools/ways.js "$A" "$A~" | cut -c1-120
echo "$A is ready: $(du -sh . | cut -f1)"
