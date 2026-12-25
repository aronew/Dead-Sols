#!/bin/bash
# city.sh AREA "hour,weather;..." "x,height;..." OUT : the far city alone. W, H: size
. /tmp/claude-0/s/214224207069/scratchpad/sw/bin/env.sh
cd "$SW/cities"; o=pics/$4; mkdir -p "$o"; rm -f "$o"/c*.png
job() { timeout 200 xvfb-run -a -s "-screen 0 ${W:-1280}x${H:-720}x24" godot --path game --rendering-driver opengl3 --audio-driver Dummy --resolution ${W:-1280}x${H:-720} res://tests/citylook.tscn -- --area=$1 "--hours=$2" "--cams=$3" --view=${VIEW:-13} --out="../$o" > "$o/log.txt" 2>&1; }
slot job "$@"; grep -iE "SCRIPT ERROR|Parse Error|push_error|has .* colours|ERROR" "$o/log.txt" | sort | uniq -c | head -5; ls "$o" | tr '\n' ' '; echo
