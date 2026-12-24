#!/bin/bash
# map.sh NAME OUT.png ["x,row;x,row;…"] : the ground plan as a picture: solid, boards, ramps, lifts, doors, enemies' spots, birds, heights, and the way you give it
. "$(dirname "$0")/env.sh"; r=$1; o=$2; way=$3; place "$1"; python3 "$SW/bin/map.py" "game/rooms/${n}_01.json" "$o" "$way"
