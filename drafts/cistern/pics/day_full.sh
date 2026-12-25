#!/bin/bash
# day_full.sh : the day pictures of show.sh in full size, five at a time (tour.sh stops after 150 seconds, too short for 15 when the machine is busy)
cd /tmp/claude-0/s/214224207069/scratchpad/sw/cistern; o=$PWD/../out/cistern; IFS=';' read -ra a < <(sed -n 1p way.txt); n=${#a[@]}; k=${1:-5}
rm -rf pics/day; mkdir -p pics/day
for ((i = 0; i < n; i += k)); do
  s=$(IFS=';'; echo "${a[*]:i:k}"); m=$(( n - i < k ? n - i : k ))
  for try in 1 2 3; do W=1920 H=1080 bash ../bin/tour.sh cistern $PWD/pics/part 13 1 "$s" > /dev/null 2>&1; [ "$(ls pics/part | wc -l)" = $m ] && break; done
  for ((j = 0; j < m; j++)); do cp pics/part/$(printf %02d $j).png pics/day/$(printf %02d $((i + j))).png; done
done
rm -rf pics/part pics/part.png pics/part.log
[ "$(ls pics/day | wc -l)" = $n ] && rm -rf "$o/day" && mv pics/day "$o/day" && python3 ../bin/strip.py "$o/day.png" "$o/day" 5 640; ls "$o/day" | wc -l
