#!/bin/bash
# state.sh [SECONDS] : waits so long (default 0), then says in a few lines how everybody is doing
S=/tmp/claude-0/s/214224207069/scratchpad; [ -n "$1" ] && sleep "$1"
echo "$(date -u +%H:%M) $(uptime | sed 's/.*load/load/') free $(df -h /tmp | tail -1 | awk '{print $4}')"; python3 $S/dr/used.py 2026-12-25T05:20 | head -1
for f in $(find $S/sw/players -maxdepth 2 -name way.txt -mmin -12); do echo "$(basename $(dirname $f)) $(wc -l < $f) $(tail -1 $f | cut -c1-110)"; done
ls -t --time-style=+%H:%M -la $S/sw/out/*/story.png $S/sw/out/cities/*.png $S/sw/out/holo/*.png $S/sw/*/pics/lead* 2>/dev/null | head -4 | awk '{print $6,$7}' | sed "s#$S/sw/##"
