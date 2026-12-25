#!/bin/bash
# play.sh NAME PLAYER "right 2; right+jump 0.5; …" : plays these steps from where she stood last, and shows what the player saw
. "$(dirname "$0")/env.sh"; r=$1; P=$SW/players/$2; keys=$3; place "$1"; mkdir -p "$P"; case $2 in *_night) h=23; w=1 ;; *_dusk) h=18.9; w=1 ;; *_noon) h=12; w=0 ;; *) h=13; w=1 ;; esac
read -r ar hr we < <(area); x=; [ "$ar" = station ] || { h=$hr; w=$we; x=--area=$ar; }
k=$(( $(cat "$P/count" 2>/dev/null || echo 0) + 1 )); o=$P/$k; mkdir -p "$o"
job() { timeout 150 xvfb-run -a -s "-screen 0 1280x720x24" godot --path game --rendering-driver opengl3 --audio-driver Dummy --fixed-fps 60 --resolution 1280x720 res://tests/blind.tscn -- --rooms=station,$r,yard $x --in=1 --hour=$h --weather=$w --only=none --still --seed=5 --state="$P/state.json" --out="$o" "--do=$keys" > "$o/log.txt" 2>&1; }
SLOTS="p1 p2 1 2 3 4"; slot job          # players have two places of their own, so nobody waits behind long picture jobs
[ -f "$o/now.png" ] || { echo "something went wrong with these steps"; grep -iE "error|script" "$o/log.txt" | grep -v "resources still" | head -5; exit 1; }
echo $k > "$P/count"; echo "$k | $keys | $(cat "$P/state.json")" >> "$P/way.txt"
python3 "$SW/bin/seen.py" "$o"
grep -q "the next one" "$o/log.txt" && echo "YOU HAVE REACHED THE NEXT AREA. You are done."
grep -q "the one before" "$o/log.txt" && echo "You are back in the area you came from."
echo "Where you stand now:    $o/now.png"; [ -f "$o/on_the_way.png" ] && echo "What you saw on the way: $o/on_the_way.png"
