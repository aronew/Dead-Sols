#!/bin/bash
# save.sh ["message"] : puts the texts of all drafts (scenery scripts, rooms, plans, notes, figures, tools; no built files, no pictures) into drafts/ of the branch and pushes
S=/tmp/claude-0/s/214224207069/scratchpad; SW=$S/sw; T=$S/fix/drafts; mkdir -p "$T"
put() { mkdir -p "$T/$2"; cp -p "$1" "$T/$2/" 2>/dev/null; }          # file, folder
for n in store theatre ferry aquarium cistern palmhouse harbour harboura harbourb towers towersa oldtown oldtowna; do
  [ -d "$SW/$n" ] || continue; C=$SW/$n
  for f in "$C"/*.md "$C"/*.py "$C"/*.js "$C"/*.txt "$C"/*.sh "$C"/rows.json "$C"/colours.json "$C"/art/blender/$n.py "$C"/art/blender/${n%[ab]}.py "$C"/game/rooms/$n*.json "$C"/game/rooms/${n%[ab]}_01.json; do
    [ -f "$f" ] && [ "$(basename "$f")" != README.md ] && [ "$(stat -c %s "$f")" -lt 900000 ] && put "$f" "$n"; done
  for f in "$C"/pics/*.py "$C"/pics/*.sh; do [ -f "$f" ] && put "$f" "$n/pics"; done
  for f in "$C"/game/tests/ways/$n*.json; do [ -f "$f" ] && put "$f" "$n/ways"; done
  python3 - "$C" "$SW/base" "$T/$n" "$n" <<'P'
import json, os, sys
c, b, t, n = sys.argv[1:]; f = '/game/art/station/palette.json'
if os.path.exists(c + f):
    a, o = json.load(open(c + f)), json.load(open(b + f)); new = [k for k in a['colours'] if k not in o['colours']]
    if new: json.dump({k: {'day': a['colours'][k], **{h['name']: h['grade']['own'][k] for h in a['hours'] if k in (h.get('grade') or {}).get('own', {})}, 'lists': [l for l in ('painted_on', 'lights', 'wet', 'soaks') if k in a[l]]} for k in new}, open(t + '/rows_used.json', 'w'), indent=1)
P
done
for d in "$SW"/figures/*/; do d=$(basename "$d"); for f in "$SW/figures/$d"/*.json "$SW/figures/$d"/*.py "$SW/figures/$d"/*.md; do [ -f "$f" ] && put "$f" "figures/$d"; done; done
for f in $(cd "$SW" && find holo cities -type f \( -name "*.gd" -o -name "*.gdshader" -o -name "*.py" -o -name "*.md" -o -name "*.sh" -o -name "*.js" -o -name "*.json" \) ! -path "*/__pycache__/*" ! -path "*/build/*" ! -path "*/tmp/*" ! -path "*/pics/*" ! -path "*/.godot/*" ! -path "*/game/art/*" ! -path "*/game/tests/ways/*" ! -path "holo/check/*" \( ! -path "holo/trial/*" -o -name "holo*" \) ); do
  r=${f#*/}; o=$SW/base/$r; case $f in cities/*) o=$SW/area/$r ;; esac; cmp -s "$SW/$f" "$o" || put "$SW/$f" "$(dirname "$f")"; done
# the briefs and prompts quote the chat: they stay here, the repository is public
for f in "$SW"/bin/*; do [ -f "$f" ] && put "$f" workshop/bin; done
for f in "$S"/dr/*.py "$S"/dr/*.sh "$S"/dr/places.json; do put "$f" workshop/lead; done; for f in "$S"/dr/light/*.py "$S"/dr/light/*.sh; do put "$f" workshop/light; done
mkdir -p "$S/fix/art/areas"; cp "$SW"/area/art/areas/{harbour,towers,oldtown}.json "$S/fix/art/areas/"
cat > "$T/README.md" <<'M'
# Drafts

Work in progress, kept here so that nothing gets lost: six new places (store, theatre, ferry, aquarium, cistern, palmhouse) and the first places of three new
districts (harbour, towers, oldtown) with their figures, and the workshop's tools and notes. Nothing in this folder is part of the game. A place that is finished
moves to art/blender and game/rooms and disappears from here.
M
cd "$S/fix" && git add -A drafts art/areas && du -sh drafts | cut -f1 && git diff --cached --stat | tail -1
git diff --cached | grep -iE '^\+' | grep -ciFf "$S/dr/private.txt" | sed 's/^/quotes from the chat: /'
if [ -n "${1:-}" ]; then
  git diff --cached --quiet && { echo "nothing new"; exit 0; }
  git commit -q -m "$1" -m "Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01QWKpnApabHqWJfK5a9kGtJ" && for k in 1 2 3 4; do git push -q origin HEAD:claude/serene-lovelace-xqlvkx && { git log --oneline -1; break; }; sleep $((2 ** k)); done
fi
