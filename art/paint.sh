#!/usr/bin/env bash
# Paints a room: every layer rendered in Blender, then inked and graded.
#   art/paint.sh noon_grave                      final quality
#   DRAFT=1 art/paint.sh noon_grave              quick look, about a minute
#   LAYERS="near play" art/paint.sh noon_grave   only these layers
set -euo pipefail
cd "$(dirname "$0")/.."
asked=${JOBS:-}
. art/find_tools.sh
room=${1:?room name, for example noon_grave}
raw=${RAW:-build/raw/$room}; out=${OUT:-game/art/$room}
px() { case $1 in sun|far) echo 72 ;; mid) echo 84 ;; near) echo 96 ;; front) echo 60 ;; *) echo 108 ;; esac; }
mkdir -p build/log
layers=${LAYERS:-sun far mid near play front props}
for l in $layers; do
  p=$(px "$l"); [ -n "${DRAFT:-}" ] && p=48
  echo "$l $p"
done | xargs -P "${asked:-$(( JOBS / 2 > 0 ? JOBS / 2 : 1 ))}" -n 2 bash -c '
  "$BLENDER" -b --factory-startup -P art/blender/paint.py -- "$0" "$3" --out "$1" --px "$4" --ss 2 --threads 2 > "build/log/paint_$3.log" 2>&1
  grep -E "^$3: .*tiles in" "build/log/paint_$3.log" || { echo "FAILED $3"; tail -15 "build/log/paint_$3.log"; exit 1; }' "$room" "$raw" _
[ -n "${NOINK:-}" ] || "$PYTHON" art/ink/scene.py "$raw" "$out" --layers "$(echo $layers | tr ' ' ',')"
