#!/bin/bash
# glues the parts of the scenery together and builds it
cd /tmp/claude-0/s/214224207069/scratchpad/sw/store
cat part1.py part3.py part2.py > art/blender/store.py
ONE=${ONE-1} bash ../bin/build.sh store 2>&1 | tail -${1:-6}
