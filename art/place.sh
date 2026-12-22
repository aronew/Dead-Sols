#!/usr/bin/env bash
# Builds a place: Blender models it, art/ink/place.py cuts the shadows and finds the lines, the game draws it.
#   art/place.sh station            build it from art/blender/station.py
set -euo pipefail
cd "$(dirname "$0")/.."; source art/find_tools.sh
"$BLENDER" -b --factory-startup -P "art/blender/$1.py" | grep -E "Error|error|parts|line |No colour" || true
"$PYTHON" art/ink/place.py "$1"
