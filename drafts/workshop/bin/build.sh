#!/bin/bash
# build.sh NAME : paints the hours of the palette (and those of the area the place belongs to), runs art/blender/NAME.py, cuts shadows and lines, and puts the place into the game of this copy.
#   ONE=1 build.sh NAME   only the normal way round, for a quick look (the turned one stays as it was)
. "$(dirname "$0")/env.sh"; place "$1"; . art/find_tools.sh; log=build/raw/$n; mkdir -p "$log"
job() {
  python3 art/hours.py station > "$log/hours.log" 2>&1 || { tail -15 "$log/hours.log"; return 1; }
  [ "$a" = station ] || python3 art/area.py "$a" > "$log/area.log" 2>&1 || { tail -15 "$log/area.log"; return 1; }
  timeout 280 "$BLENDER" -b --factory-startup -P "art/blender/$n.py" > "$log/rebuild.log" 2>&1
  grep "^saved" "$log/rebuild.log" || { grep -vE "^(Blender|Read prefs|$)" "$log/rebuild.log" | tail -18; return 1; }
  timeout 280 "$BLENDER" -b "art/source/$n.blend" -P art/blender/place_export.py -- "$n" > "$log/export.log" 2>&1
  grep " parts, " "$log/export.log" || { tail -15 "$log/export.log"; return 1; }
  if [ -n "${ONE:-}" ]; then timeout 400 "$PYTHON" art/ink/place.py "$n"
  else timeout 400 "$PYTHON" art/ink/place.py "$n" & timeout 400 "$PYTHON" art/ink/place.py "$n" --flip; wait $!; fi
}
read -r a _ < <(area); t=$SECONDS; slot job; r=$?; echo "built in $((SECONDS - t)) seconds, waiting included"; exit $r
