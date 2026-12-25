#!/bin/bash
# cards.sh COPY OUTFOLDER "place hour weather x,row,dir" … : the pictures for the page's cards, without words and bars, one job for each place, all beside each other but through the queue
. /tmp/claude-0/s/214224207069/scratchpad/sw/bin/env.sh; cd "$SW/$1" || exit 1; out=$2; shift 2; mkdir -p "$out"
one() { local r=$1 h=$2 w=$3 p=$4 o; o="$out/$r"; rm -rf "$o"; mkdir -p "$o"
  timeout 480 xvfb-run -a -s "-screen 0 1920x1080x24" godot --path game --rendering-driver opengl3 --audio-driver Dummy --fixed-fps 60 --resolution 1920x1080 res://tests/tour.tscn -- --rooms=$r,yard --hour=$h --weather=$w --still --seed=5 --only=none --bare "--out=$o" "--spots=$p" > "$o.log" 2>&1
  echo "$r: $(ls "$o" | wc -l) pictures"; }
for a in "$@"; do slot one $a & done; wait
