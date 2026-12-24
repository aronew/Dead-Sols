#!/bin/bash
# puts the two halves together and builds the normal way
cd /tmp/claude-0/s/214224207069/scratchpad/sw/cistern; cat pics/part1.py pics/part2.py > art/blender/cistern.py; ONE=${ONE-1} bash ../bin/build.sh cistern 2>&1 | tail -${T:-12}
