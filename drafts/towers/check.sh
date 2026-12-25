#!/bin/bash
# every turn of the way, both ways round, and where she comes down when she leaps
cd "$(dirname "$0")"; B=/tmp/claude-0/s/214224207069/scratchpad/sw/bin
bash $B/ways.sh towers
echo "NORMAL: hall, gallery right arm, gallery left arm, back left arm, back right arm, flight hall, ramp, apron"
bash $B/skips.sh towers "32,19,30" "27,12,17" "12,12,17" "12,0,9" "30,0,9" "44,0,8" "56,0,11" "76,0,32"
echo "TURNED (x from its own left): apron, ramp, flight hall, right arm of the back, last deck"
bash $B/skips.sh towers~ "14,0,32" "34,0,11" "46,0,8" "60,0,9" "80,21,30"
echo "TURNED, the long way round (may be passed by): back left arm, gallery left arm, hall"
bash $B/skips.sh towers~ "78,0,9" "78,12,17" "58,19,30"
node leap.js
