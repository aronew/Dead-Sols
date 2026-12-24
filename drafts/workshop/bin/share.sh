#!/bin/bash
# share.sh : for the lift engineer only. Gives the changed files of SW/lift to all places. Files that differ from the project, without rooms and pictures
SW=/tmp/claude-0/s/214224207069/scratchpad/sw; R=/home/user/Dead-Sols; cd "$SW/lift" || exit 1
timeout 60 godot --headless --path game --import > /dev/null 2>&1
rm -rf "$SW/shared/new"; mkdir -p "$SW/shared/new"
for f in $(find game/src game/tests tools art/blender art/ink docs -type f \( -name "*.gd" -o -name "*.gdshader" -o -name "*.uid" -o -name "*.tscn" -o -name "*.js" -o -name "*.py" -o -name "*.md" \) ! -path "*/__pycache__/*"); do
  cmp -s "$f" "$R/$f" || { mkdir -p "$SW/shared/new/$(dirname "$f")"; cp "$f" "$SW/shared/new/$f"; echo "$f"; }
done
mkdir -p "$SW/shared/new/game/.godot"; cp game/.godot/global_script_class_cache.cfg game/.godot/uid_cache.bin "$SW/shared/new/game/.godot/"
rm -rf "$SW/shared/files.old"; [ -d "$SW/shared/files" ] && mv "$SW/shared/files" "$SW/shared/files.old"; mv "$SW/shared/new" "$SW/shared/files"; sleep 1; touch "$SW/shared/ready"; echo "shared"
