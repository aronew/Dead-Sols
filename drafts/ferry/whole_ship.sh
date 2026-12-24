#!/bin/bash
# whole_ship.sh : the whole ship in one picture. bin/whole.sh takes a view of 16 to 9 and so cuts off everything beyond x 62 of this room, which is 80 wide.
. "$(dirname "$0")/../bin/env.sh"; place ferry; o=$SW/out/ferry; mkdir -p "$o"
job() { timeout 150 xvfb-run -a -s "-screen 0 2240x1260x24" godot --path game --rendering-driver opengl3 --audio-driver Dummy --resolution 2240x1260 res://tests/look.tscn -- --rooms=$1 "--at=0,-12" --view=45 --hour=$2 --weather=$3 --out="$d" > "$d/log.txt" 2>&1; }
while read -r r h w name; do
  d=$(mktemp -d "$SW/slots/whole.XXXX"); slot job "$r" "$h" "$w"; f=$(ls "$d"/*.png 2>/dev/null | head -1)
  python3 - "$f" "$o/$name.png" <<'P'
import sys
from PIL import Image
a = Image.open(sys.argv[1]).convert('RGB'); k = a.size[1] / 45
a.crop((0, round(k * 5), a.size[0], round(k * 41.5))).save(sys.argv[2]); print(sys.argv[2], a.size)
P
  rm -r "$d"
done <<L
${1:-ferry 13 1 whole}
${2:-ferry 23 1 whole_night}
L
