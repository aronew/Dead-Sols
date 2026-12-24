#!/bin/bash
# film.sh NAME OUT HOUR WEATHER [options] : the test player runs through the place by itself, with enemies. Tells how long it took and what happened. No pictures, quick.
. "$(dirname "$0")/env.sh"; r=$1; o=$2; h=$3; w=$4; place "$1"; shift 4
slot timeout 170 godot --headless --path game --fixed-fps 60 --quit-after ${FRAMES:-6000} -- --rooms=$r,yard --hour=$h --weather=$w --still --seed=${SEED:-5} --bot --trace "$@" > "$o" 2>&1
grep -E "enters room|dies|falls|OUT OF|INSIDE|stuck|SCRIPT" "$o" | head -20
