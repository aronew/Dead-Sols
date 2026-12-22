#!/usr/bin/env bash
# Renders one character's clips to raw passes, a few Blenders at a time, from its file in art/source.
#   art/render.sh hero                 every clip
#   art/render.sh hero idle,run        some clips
#   REBUILD=1 art/render.sh hero       first makes art/source/hero.blend again from the scripts in art/blender. Whatever
#                                      you changed in that file by hand is lost, except for one backup, hero.blend1.
# Then: python3 art/ink/pack.py hero
set -euo pipefail
cd "$(dirname "$0")/.."
. art/find_tools.sh
who=${1:?who to render: hero, zealot or wisp}
case $who in
  zealot) win=-2.8,-0.6,3.6,4.2 ;;
  wisp)   win=-1.7,-1.5,1.7,1.5 ;;
  *)      win=-3.0,-0.9,3.0,3.4 ;;
esac
out=build/raw/$who; file=art/source/$who.blend; mkdir -p "$out"
if [ -n "${REBUILD:-}" ] || [ ! -f "$file" ]; then
  "$BLENDER" -b --factory-startup -P art/blender/render_sprites.py -- "$who" --blend "$file" > "$out/rebuild.log" 2>&1
  grep "^saved" "$out/rebuild.log" || { tail -15 "$out/rebuild.log"; exit 1; }
fi
clips=${2:-$("$PYTHON" art/clips.py "$who")}; clips=${clips//,/ }
export who win out file
printf '%s\n' $clips | xargs -P "$JOBS" -n 1 bash -c '
  "$BLENDER" -b "$file" -P art/blender/render_sprites.py -- "$who" --use-open --out "$out" --clips "$1" --threads 1 --window="$win" > "$out/$1.log" 2>&1
  grep -q "^clip $1 " "$out/$1.log" || { echo "FAILED $1"; tail -5 "$out/$1.log"; exit 1; }' _
echo "rendered $who:" $clips
