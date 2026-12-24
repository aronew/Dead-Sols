#!/bin/bash
# base.sh TARGET : a copy of the newest state of the project (scratchpad/fix) with the newest shared lift code merged into it, three ways (base: debce51)
S=/tmp/claude-0/s/214224207069/scratchpad; SW=$S/sw; R=/home/user/Dead-Sols; T=$SW/$1
bash $SW/bin/copy.sh "$1" $S/fix || exit 1
cd $SW/shared/files || exit 1
for f in $(find . -type f ! -path "./game/.godot/*" | sed 's|^\./||'); do
  if [ ! -f "$T/$f" ]; then mkdir -p "$T/$(dirname $f)"; cp "$f" "$T/$f"; echo "new      $f"; continue; fi
  if [ -f "$R/$f" ] && ! cmp -s "$R/$f" "$S/fix/$f"; then git merge-file -L project -L before -L lifts "$T/$f" "$R/$f" "$f" && echo "merged   $f" || echo "CONFLICT $f"
  else cp "$f" "$T/$f"; echo "taken    $f"; fi
done
touch "$T/.lifts"; cd "$T"; timeout 100 godot --headless --path game --import > /dev/null 2>&1
timeout 100 godot --headless --path game --script $S/mk/probe/all.gd 2>&1 | grep -E "BAD|scripts,|Parse Error" | head
