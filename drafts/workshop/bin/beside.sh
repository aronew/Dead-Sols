#!/bin/bash
# beside.sh NAME OUT.png [x] : the first picture of a district's place, with her where she stands in the reference picture, next to that picture:
#   both as they are, both as one sees them from far away, and tile by tile how far their colours are apart. Ours lies in OUT.png.d/00.png (full size)
. "$(dirname "$0")/env.sh"; o=$2; x=${3:-4.7}; place "$1"; read -r ar hr we < <(area)
row=$(python3 -c "import json; print(json.load(open('game/rooms/${n}_01.json'))['left'])")
W=1920 H=1080 bash "$SW/bin/tour.sh" $n "$o.d" $hr $we "$x,$row,1"; python3 "$SW/bin/beside.py" "$SW/../loc/$ar.png" "$o.d/00.png" "$o"
