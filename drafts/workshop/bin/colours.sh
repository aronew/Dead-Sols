#!/bin/bash
# colours.sh NAME < rows.json : adds your own colours to the palette of your copy (format: head of rows.py)
. "$(dirname "$0")/env.sh"; place "$1"; python3 "$SW/bin/rows.py" "$C" && python3 art/hours.py station | tail -1
