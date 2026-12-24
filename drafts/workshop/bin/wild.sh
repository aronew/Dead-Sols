#!/bin/bash
# wild.sh NAME [SCENES] [SEED] : keys at random all over the room, with enemies, both ways round. Says where she gets stuck or into the ground
. "$(dirname "$0")/env.sh"; place "$1"
job() { timeout 280 godot --headless --path game --fixed-fps 60 res://tests/wild.tscn -- "--rooms=$n,$n~" --scenes=${1:-24} --seed=${2:-3} --foes 2>&1 | grep -vE "leaked|cleanup|resources still|at: |^$|Godot Engine|WARNING" | tail -12 | cut -c1-300; }
slot job "$2" "$3"
