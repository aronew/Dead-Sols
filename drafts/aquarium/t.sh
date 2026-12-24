#!/bin/bash
# t.sh OUT HOUR WEATHER [spots|n] : quick tour (n: turned)
cd "$(dirname "$0")"; n=aquarium; w="$(sed -n 1p way.txt)"; [ "$4" = n ] && { n="aquarium~"; w="$(sed -n 2p way.txt)"; }; [ -n "$4" ] && [ "$4" != n ] && w="$4"
COLS=${COLS:-4} bash ../bin/tour.sh "$n" "$PWD/pics/$1" $2 $3 "$w"
