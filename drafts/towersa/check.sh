#!/bin/bash
# every turn of the way, both ways round, and where she comes down when she leaps
cd "$(dirname "$0")"; B=/tmp/claude-0/s/214224207069/scratchpad/sw/bin
bash $B/ways.sh towersa
echo "NORMAL: hall at the foot, gallery right, gallery left, back left, back right, flight hall, ramp"
bash $B/skips.sh towersa "32,20,28" "26,9,15" "12,9,15" "12,0,7" "31,0,7" "43,0,6" "56,0,10"
echo "TURNED: hangar, ramp, flight hall, back up to the Eye, last deck"
bash $B/skips.sh towersa~ "20,20,31" "34,0,10" "46,0,6" "58,0,7" "84,16,27"
echo "LEAPS (x and heights as drawn)"; node leap.js; node sketch/notch.js
