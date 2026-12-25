#!/bin/bash
# builds the rooms again whose signs have arms: yard, canal, market
cd /tmp/claude-0/s/214224207069/scratchpad/fix || exit 1
one() { t=$SECONDS; REBUILD=1 bash art/place.sh "$1" > "build/raw/$1.txt" 2>&1; echo "$1: $? after $((SECONDS - t)) s, $(tail -1 build/raw/$1.txt | cut -c1-160)"; }
export -f one; printf '%s\n' yard canal market | xargs -P 2 -I{} bash -c 'one {}'
