# Read by the other scripts: finds Blender and Python on Linux, Mac and Windows (Git Bash).
# To use another copy, set BLENDER or PYTHON to the full path of the program.
if [ -z "${BLENDER:-}" ]; then
  for c in "$(command -v blender || true)" /Applications/Blender.app/Contents/MacOS/Blender "$HOME"/Applications/Blender.app/Contents/MacOS/Blender \
           "/c/Program Files/Blender Foundation"/*/blender.exe; do
    [ -n "$c" ] && [ -x "$c" ] && BLENDER=$c           # with several versions on Windows, the newest wins
    [ -n "${BLENDER:-}" ] && case $BLENDER in *.exe) ;; *) break ;; esac
  done
fi
[ -n "${BLENDER:-}" ] || { echo "Blender was not found. Set BLENDER to the full path of the program."; exit 1; }
if [ -z "${PYTHON:-}" ]; then
  for c in python3 python py; do
    "$c" -c "import cv2, numpy, OpenEXR, shapely, mapbox_earcut" > /dev/null 2>&1 && { PYTHON=$c; break; }
  done
fi
[ -n "${PYTHON:-}" ] || { echo "The art scripts need Python 3 with these packages: python3 -m pip install numpy opencv-python OpenEXR shapely mapbox-earcut"; exit 1; }
# how many Blenders to run at once
JOBS=${JOBS:-$(nproc 2> /dev/null || getconf _NPROCESSORS_ONLN 2> /dev/null || echo 4)}
[ "$JOBS" -le 8 ] || JOBS=8
export BLENDER PYTHON JOBS
