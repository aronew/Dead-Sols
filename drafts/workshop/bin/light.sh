#!/bin/bash
# light.sh NAME : a small copy for planning a room: ground tools, rooms, texts and the kit to read, no art
SW=/tmp/claude-0/s/214224207069/scratchpad/sw; C=$SW/$1; [ -e "$C" ] && { echo "$C is there already"; exit 1; }
mkdir -p "$C/game/rooms" "$C/art/blender"; cd "$SW/base" || exit 1
cp -r tools docs README.md "$C/"; cp game/rooms/*.json "$C/game/rooms/"; cp -r game/src game/tests "$C/game/" ; cp art/blender/*.py "$C/art/blender/"; touch "$C/.lifts"; du -sh "$C" | cut -f1
