# read by all helpers: where the workshop is, and at most four heavy jobs on the machine at once
SW=/tmp/claude-0/s/214224207069/scratchpad/sw
# COPY=other : the copy to work in, when it is not named like the place (COPY=area build.sh harbour_city)
place() { n=${1:?which place}; n=${n%"~"}; C=$SW/${COPY:-$n}; [ -d "$C/game" ] || { echo "there is no copy $C"; exit 1; }; cd "$C"; fresh; }
# the game code for lifts comes from another agent. As soon as a newer version of it is ready, every helper puts it into the copy first.
# A copy with a file .own has the newest code merged by hand and is left alone
fresh() {
  [ "$n" = lift ] && return; [ -f "$C/.own" ] && return 0; [ -f "$SW/shared/ready" ] || return 0; [ "$SW/shared/ready" -nt "$C/.lifts" ] || return 0
  ( flock 8; if [ "$SW/shared/ready" -nt "$C/.lifts" ]; then cp -r "$SW/shared/files/." "$C/" && touch "$C/.lifts" && echo "(new code for lifts is in your copy now)"; fi ) 8> "$C/.lock"
}
# the area a place belongs to, the hour and the weather it is made for ("station 13 1", "harbour 21.2 1")
area() { python3 - "$n" <<'P'
import json, os, sys
n = sys.argv[1]; f = f'game/rooms/{n}_01.json'; a = 'station'
if os.path.exists(f): a = json.load(open(f)).get('area', 'station')
elif n.rsplit('_', 1)[-1] in ('city', 'clouds', 'gate'): a = n.rsplit('_', 1)[0]
s = json.load(open(f'art/areas/{a}.json')).get('stay', {}) if os.path.exists(f'art/areas/{a}.json') else {}
print(a, (float(s['from']) + 0.4) % 24 if s else 13, s.get('weather', 1))
P
}
slot() {
  local slot_i slot_r
  while :; do
    for slot_i in ${SLOTS:-1 2 3 4}; do
      exec 9> "$SW/slots/$slot_i"
      if flock -n 9; then "$@" 9>&-; slot_r=$?; flock -u 9; exec 9>&-; return $slot_r; fi
    done
    sleep 1
  done
}
screen() { xvfb-run -a -s "-screen 0 ${W:-1280}x${H:-720}x24" "$@"; }
