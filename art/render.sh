#!/usr/bin/env bash
# Renders one character's clips to raw passes, a few Blenders at a time, from its file in art/source.
#   art/render.sh hero                 every clip
#   art/render.sh hero idle,run        some clips
#   REBUILD=1 art/render.sh hero       first makes art/source/hero.blend again from the scripts in art/blender. Whatever
#                                      you changed in that file by hand is lost, except for one backup, hero.blend1.
# Then: python3 art/ink/pack.py hero
# A machine that is never drawn over (spare, rackhand, keeperlamp) is inked in between: python3 art/ink/machine.py spare
set -euo pipefail
cd "$(dirname "$0")/.."
. art/find_tools.sh
who=${1:?who to render: hero, tech, drone, riot, wire, press, archer, orb, spare, runner, bailiff, cantor, thug, after, ronin, duelist, rack, rackhand, marshal, clerk, porter, widow, ferryman, keeper, keeperlamp, nagi, kuri or momo}
paper=
case $who in                         # the part of the world that is rendered, in cells: left, bottom, right, top
  hero_*) win=-1.75,-0.55,1.75,2.95; paper=-3.5,-1.5,3.5,4.4 ;;      # her body, and room for the weapon that is laid in
  tech)   win=-2.6,-0.6,3.3,4.0 ;;
  drone)  win=-1.4,-1.3,1.4,1.1 ;;
  orb)    win=-1.7,-1.7,1.7,1.7 ;;
  riot)   win=-2.3,-0.6,2.7,3.6 ;;
  wire)   win=-2.2,-0.6,2.3,3.1 ;;
  press)  win=-2.9,-0.6,3.1,4.5 ;;
  archer) win=-2.3,-0.6,2.6,3.5 ;;
  spare)  win=-1.75,-0.60,1.75,2.20 ;;
  runner) win=-2.2,-0.5,2.2,2.4 ;;      # inked straight from the model: art/ink/exact.py, then art/ink/pack.py
  bailiff) win=-2.3,-0.3,3.9,5.7 ;;    # his blow goes far up and far out
  cantor) win=-2.4,-0.9,2.4,3.7 ;;
  thug)   win=-2.0,-0.3,2.9,2.8 ;;
  after)  win=-2.3,-0.4,3.0,3.4 ;;
  ronin)  win=-2.4,-0.3,2.8,2.7 ;;
  duelist) win=-1.8,-0.3,2.5,3.2 ;;     # the rapier: far behind her, far ahead, straight up
  rack)   win=-2.7,-0.4,3.7,4.4 ;;      # the bar goes far up and far out
  rackhand) win=-1.35,-1.35,1.35,1.35 ;;   # the hands on her back: art/ink/machine.py, then art/ink/pack.py
  porter) win=-2.3,-0.4,2.3,4.6 ;;     # both hands over his crate
  marshal) win=-2.5,-0.4,3.35,5.1 ;;
  clerk)  win=-1.8,-0.3,1.9,3.2 ;;
  widow)  win=-1.35,-0.30,1.35,2.25 ;;   # inked straight from the model; what she holds of the beam is drawn too
  ferryman) win=-2.2,-0.3,3.8,3.75 ;;   # the pole: far behind him, far ahead, straight up
  keeper) win=-1.4,-0.3,1.9,3.5 ;;      # the hook goes far up; the lantern is not in the picture
  nagi)   win=-0.85,-0.15,1.25,2.75 ;;   # who keeps the bar on the train; the tray comes far forward
  kuri)   win=-1.05,-0.15,2.05,2.60 ;;   # he kneels; the hammer goes far up behind his head
  momo)   win=-2.0,-0.3,2.3,3.75 ;;     # her iron hand: far behind her, far ahead, straight up
  keeperlamp) win=-0.4,-1.0,0.4,0.2 ;;   # what hangs on her hook: art/ink/machine.py, then art/ink/pack.py
  *)      win=-3.0,-0.9,3.0,3.4 ;;
esac
win=${WIN:-$win}
out=build/raw/$who; file=art/source/$who.blend; mkdir -p "$out"
if [ -n "${REBUILD:-}" ] || [ ! -f "$file" ]; then
  "$BLENDER" -b --factory-startup -P art/blender/render_sprites.py -- "$who" --blend "$file" > "$out/rebuild.log" 2>&1
  grep "^saved" "$out/rebuild.log" || { tail -15 "$out/rebuild.log"; exit 1; }
fi
clips=${2:-$("$PYTHON" art/clips.py "$who")}; clips=${clips//,/ }
export who win out file paper
printf '%s\n' $clips | xargs -P "$JOBS" -n 1 bash -c '
  "$BLENDER" -b "$file" -P art/blender/render_sprites.py -- "$who" --use-open --out "$out" --clips "$1" --threads 1 --window="$win" ${paper:+--paper="$paper"} > "$out/$1.log" 2>&1
  grep -q "^clip $1 " "$out/$1.log" || { echo "FAILED $1"; tail -5 "$out/$1.log"; exit 1; }' _
echo "rendered $who:" $clips
