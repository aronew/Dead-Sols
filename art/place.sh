#!/usr/bin/env bash
# Brings a place from its Blender file into the game: art/ink/place.py cuts the shadows and finds the lines, the game draws it.
#   art/place.sh station              from art/source/station.blend
#   REBUILD=1 art/place.sh station    first builds that file again from art/blender/station.py. The collection MINE is kept;
#                                     what you changed in BUILT by hand is lost, except for one backup, station.blend1.
set -euo pipefail
cd "$(dirname "$0")/.."; source art/find_tools.sh
name=${1:?which place, for example station}; file=art/source/$name.blend; log=build/raw/$name; mkdir -p "$log"
if [ -n "${REBUILD:-}" ] || [ ! -f "$file" ]; then
  "$BLENDER" -b --factory-startup -P "art/blender/$name.py" > "$log/rebuild.log" 2>&1
  grep "^saved" "$log/rebuild.log" || { tail -15 "$log/rebuild.log"; exit 1; }
fi
"$BLENDER" -b "$file" -P art/blender/place_export.py -- "$name" > "$log/export.log" 2>&1
grep " parts, " "$log/export.log" || { tail -15 "$log/export.log"; exit 1; }
"$PYTHON" art/ink/place.py "$name" & "$PYTHON" art/ink/place.py "$name" --flip; wait $!      # and the other way round, if the room can be
