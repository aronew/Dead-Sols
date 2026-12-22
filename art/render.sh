#!/usr/bin/env bash
# Renders one character's clips to raw passes, a few Blender processes at a time.
#   art/render.sh hero                 every clip
#   art/render.sh hero idle,run        some clips
set -euo pipefail
cd "$(dirname "$0")/.."
who=$1; jobs=${JOBS:-3}
case $who in
  zealot) win=-2.8,-0.6,3.6,4.2 ;;
  wisp)   win=-1.7,-1.5,1.7,1.5 ;;
  *)      win=-3.0,-0.9,3.0,3.4 ;;
esac
out=build/raw/$who; mkdir -p "$out"
if [ -n "${2:-}" ]; then clips=${2//,/ }; else
  clips=$(python3 - "$who" <<'P'
import re, sys, os
f = f"art/blender/clips_{sys.argv[1]}.py"
if os.path.exists(f): print(*re.findall(r'Clip\("(\w+)"', open(f).read()))
else: print(*re.findall(r'^    (\w+)=dict\(n=', open(f"art/blender/{sys.argv[1]}.py").read(), re.M))
P
)
fi
echo "$clips" | tr ' ' '\n' | xargs -P "$jobs" -I{} sh -c '
  rm -f '"$out"'/{}_*.exr '"$out"'/{}.json
  blender -b --factory-startup -P art/blender/render_sprites.py -- '"$who"' --out '"$out"' --clips {} --threads 1 --window='"$win"' > '"$out"'/{}.log 2>&1
  test -f '"$out"'/{}.json || { echo "FAILED {}"; tail -5 '"$out"'/{}.log; exit 1; }'
echo "rendered $who:" $clips
