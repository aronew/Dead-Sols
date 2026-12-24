#!/bin/bash
# ways.sh NAME : can the room be crossed both ways round, and is there a spot she cannot get out of? Fast, use it after every change of the grid
. "$(dirname "$0")/env.sh"; place "$1"; shift; node tools/ways.js $n "$n~" "$@"
