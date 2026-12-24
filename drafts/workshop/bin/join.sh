#!/bin/bash
# join.sh TARGET NAME NAME … : a copy of the newest project (SW/area: lifts, areas) with all these drafts in it, their colours merged, every place built again (two at a time)
SW=/tmp/claude-0/s/214224207069/scratchpad/sw; T=$1; shift; C=$SW/$T
[ -d "$C/game" ] || bash "$SW/bin/copy.sh" "$T" "$SW/area"; cd "$C" || exit 1
[ -f .own ] || { [ -d "$SW/shared/files" ] && cp -r "$SW/shared/files/." . && touch .lifts; }
python3 "$SW/bin/merge.py" "$C" "$@" || exit 1
python3 art/hours.py station | tail -1; for a in art/areas/*.json; do python3 art/area.py "$(basename "$a" .json)" | tail -1; done; mkdir -p build/raw
one() { t=$SECONDS; REBUILD=1 bash art/place.sh "$1" > "build/raw/$1.txt" 2>&1; echo "$1: $? after $((SECONDS - t)) s, $(tail -1 build/raw/$1.txt | cut -c1-160)"; }
export -f one; printf '%s\n' "$@" | xargs -P 2 -I{} bash -c 'one {}'
node tools/ways.js $(for n in "$@"; do echo "$n $n~"; done)
timeout 60 godot --headless --path game --import > /dev/null 2>&1; echo joined
