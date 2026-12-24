#!/bin/bash
# show.sh NAME [what] : all pictures of a place along its way, for the people who judge it. Reads NAME/way.txt in your copy: the first line is the way through
#   the room as "x,row,dir;x,row,dir;…" (12 to 15 spots, in the order she comes past them), the second line the way through the turned room (x from ITS left).
#   A place of another area (a district) is shown at its own hour: day (full size), dusk (the turned room), whole, map.
#   Without "what" all of: day (rain, full size), night (rain), dusk (the turned room), noon (clear), whole, map. They go to out/NAME/.
. "$(dirname "$0")/env.sh"; place "$1"; o=$SW/out/$n; mkdir -p "$o"; a=$(sed -n 1p way.txt); b=$(sed -n 2p way.txt); [ -n "$a" ] && [ -n "$b" ] || { echo "way.txt needs two lines"; exit 1; }
read -r ar hr we < <(area); all="day night dusk noon whole map"; day="13 1"; dusk="18.9 1"; [ "$ar" = station ] || { all="day dusk whole map"; day="$hr $we"; dusk=$day; }
for k in ${2:-$all}; do case $k in
  day) W=1920 H=1080 COLS=5 bash "$SW/bin/tour.sh" $n "$o/day" $day "$a" & ;;
  night) COLS=5 bash "$SW/bin/tour.sh" $n "$o/night" 23 1 "$a" & ;;
  dusk) COLS=5 bash "$SW/bin/tour.sh" "$n~" "$o/dusk" $dusk "$b" & ;;
  noon) COLS=5 bash "$SW/bin/tour.sh" $n "$o/noon" 12 0 "$a" & ;;
  whole) (bash "$SW/bin/whole.sh" $n "$o/whole.png" $day; [ "$ar" = station ] && bash "$SW/bin/whole.sh" $n "$o/whole_night.png" 23 1) & ;;
  map) bash "$SW/bin/map.sh" $n "$o/map.png" "$(echo "$a" | sed 's/,-\?1\(;\|$\)/\1/g')" ;;
esac; done; wait; ls "$o"
