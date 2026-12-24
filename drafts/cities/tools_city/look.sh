#!/bin/bash
# look.sh AREA HOUR WEATHER OUT ROOM "x,y;x,y;..." : pictures of a room of the area without the hero, into pics/OUT. W, H: size. VIEW=13: cells high
. /tmp/claude-0/s/214224207069/scratchpad/sw/bin/env.sh
cd "$SW/cities"; o=pics/$4; mkdir -p "$o"
job() { timeout 150 xvfb-run -a -s "-screen 0 ${W:-1280}x${H:-720}x24" godot --path game --rendering-driver opengl3 --audio-driver Dummy --resolution ${W:-1280}x${H:-720} res://tests/look.tscn -- --rooms=$5 "--at=$6" --area=$1 --hour=$2 --weather=$3 --view=${VIEW:-13} --out="../$o" > "$o/log.txt" 2>&1; }
slot job "$@"; grep -iE "SCRIPT ERROR|Parse Error|push_error|has .* colours" "$o/log.txt" | sort | uniq -c | head -5; ls "$o" | tr '\n' ' '; echo
