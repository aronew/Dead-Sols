#!/bin/bash
# one picture of the mended signs in each of the three rooms
S=/tmp/claude-0/s/214224207069/scratchpad; cd $S/fix || exit 1
shot() { mkdir -p $S/dr/signs_new/$1; timeout 100 xvfb-run -a -s "-screen 0 1280x720x24" godot --path game --rendering-driver opengl3 --audio-driver Dummy --resolution 1280x720 res://tests/look.tscn -- --rooms=$1 "--at=$2" --hour=23 --weather=0 --out=$S/dr/signs_new/$1 > $S/dr/signs_new/$1.log 2>&1; }
shot yard "3,3;18,3" & shot market "17,0;24,2" & shot canal "0,0;62,0" & wait; ls $S/dr/signs_new/*
