#!/bin/bash
# copy.sh NAME [FROM] : a private copy of the project for one place, without its built pages
SW=/tmp/claude-0/s/214224207069/scratchpad/sw; R=${2:-/home/user/Dead-Sols}; C=$SW/$1; [ -e "$C" ] && { echo "$C is there already"; exit 1; }
mkdir -p "$C/art" "$C/docs"; cd "$R" || exit 1; more=; for f in art/area.py art/areas art/source/holo; do [ -e "$f" ] && more="$more $f"; done
tar cf - --exclude=game/export --exclude=__pycache__ game tools README.md docs/look.md docs/rooms.md docs/market.md art/hours.py $more art/place.sh art/find_tools.sh art/ink art/blender art/source/decks.blend web | tar xf - -C "$C"
[ -n "$more" ] && touch "$C/.own" || rm -f "$C"/game/tests/ways/*_flip.json; du -sh "$C" | cut -f1
