#!/bin/bash
# t.sh OUT HOUR WEATHER [spots|line number] : pictures along the way
cd /tmp/claude-0/s/214224207069/scratchpad/sw/cistern; s=${4:-1}; n=cistern; case $s in 1) s=$(sed -n 1p way.txt);; 2) s=$(sed -n 2p way.txt); n=cistern~;; esac
bash ../bin/tour.sh ${N:-$n} $PWD/pics/$1 $2 $3 "$s"
