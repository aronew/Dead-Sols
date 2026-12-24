#!/bin/bash
# every turn of the way, both ways round
B=$(dirname "$0")/../bin
bash $B/ways.sh theatre
echo "UP: dressing room, stage left, stage right, wing, bridge right, bridge left, gallery, over the door, roof left, roof right, front house"
bash $B/skips.sh theatre "20,20,29" "32,20,28" "47,20,28" "57,20,28" "55,13,19" "39,13,20" "30,13,19" "23,0,14" "33,0,12" "49,0,12" "70,0,14"
echo "TURNED"
bash $B/skips.sh theatre~ "8,0,14" "29,0,12" "47,0,12" "55,8,14" "48,13,19" "39,13,20" "23,13,19" "21,20,28" "29,20,28" "46,20,28" "56,20,29"
