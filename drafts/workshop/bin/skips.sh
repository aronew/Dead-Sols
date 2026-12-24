#!/bin/bash
# skips.sh NAME "x,row_top,row_bottom" … : puts a wall across the way at each of these spots, one at a time, and says whether she still gets to the other door.
#   "still reached" means that there is a way past this spot: a turn that can be skipped. NAME~ asks it for the turned room (x counts from its own left)
. "$(dirname "$0")/env.sh"; r=$1; place "$1"; shift; node "$SW/bin/skips.js" "$PWD" "$r" "$@"
