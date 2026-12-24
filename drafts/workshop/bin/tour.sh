#!/bin/bash
# tour.sh NAME OUT HOUR WEATHER "x,row,dir;x,row,dir;…" [options of the game] : what the player sees at these spots, with her in it.
#   Pictures go to OUT/00.png, 01.png …, and all of them on one sheet to OUT.png. NAME~ is the room turned the other way round (x counts from its own left).
#   dir: 1 she looks right, -1 left. row: the row of the floor she stands on; on a slope a number with a point. W=1920 H=1080 for full size. COLS=3 for the sheet.
. "$(dirname "$0")/env.sh"; r=$1; o=$2; h=$3; w=$4; p=$5; place "$1"; shift 5; rm -rf "$o.old"; [ -d "$o" ] && mv "$o" "$o.old"; mkdir -p "$o"
job() { timeout 150 xvfb-run -a -s "-screen 0 ${W:-1280}x${H:-720}x24" godot --path game --rendering-driver opengl3 --audio-driver Dummy --fixed-fps 60 --resolution ${W:-1280}x${H:-720} res://tests/tour.tscn -- --rooms=$r,yard --hour=$h --weather=$w --still --seed=5 --only=none --out="$o" "--spots=$p" "$@" > "$o.log" 2>&1; }
slot job "$@"; rm -rf "$o.old"; grep -iE "SCRIPT ERROR|Parse Error|push_error|has .* colours" "$o.log" | sort | uniq -c | head -8
python3 "$SW/bin/strip.py" "$o.png" "$o" ${COLS:-3} 640; ls "$o" | wc -l
