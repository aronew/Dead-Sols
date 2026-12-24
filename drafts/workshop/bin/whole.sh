#!/bin/bash
# whole.sh NAME OUT.png HOUR WEATHER [CELL] : the whole place in one picture, without her. CELL: how many pixels a cell is wide (28)
. "$(dirname "$0")/env.sh"; r=$1; o=$2; h=$3; w=$4; k=${5:-28}; place "$1"; d=$(mktemp -d "$SW/slots/whole.XXXX")
read -r VW VH AT V < <(python3 - "game/rooms/${n}_01.json" $k <<'P'
import json, sys
d = json.load(open(sys.argv[1])); k = int(sys.argv[2]); g = d['grid']; w, h = len(g[0]), len(g)
top = max(-5.0, float(d.get('cam_top', 0)) - 2.0); rows = min(h, max(float(d['ground']) + 6, d.get('cam_bottom', h))) - top
print(w * k, round(rows * k), f'0,{top:.2f}', f'{rows:.2f}')
P
)
job() { timeout 150 xvfb-run -a -s "-screen 0 ${VW}x${VH}x24" godot --path game --rendering-driver opengl3 --audio-driver Dummy --resolution ${VW}x${VH} res://tests/look.tscn -- --rooms=$r "--at=$AT" --view=$V --hour=$h --weather=$w --out="$d" > "$d/log.txt" 2>&1; }
slot job; f=$(ls "$d"/*.png 2>/dev/null | head -1); [ -n "$f" ] && mv "$f" "$o" && echo "$o" || grep -iE "error" "$d/log.txt" | head; rm -r "$d"
