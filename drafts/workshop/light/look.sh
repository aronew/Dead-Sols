#!/bin/bash
# look.sh AREA HOUR WEATHER "room:x,row room:x,row …" : paints the area and shows rooms of the station in its light, with the reference picture on top
D=/tmp/claude-0/s/214224207069/scratchpad/dr/light; A=/tmp/claude-0/s/214224207069/scratchpad/sw/area; a=$1 h=$2 w=$3; cd $A || exit 1
python3 art/area.py $a || exit 1; mkdir -p $D/$a; rm -f $D/$a/?/*.png; i=0
for q in $4; do ( mkdir -p $D/$a/$i; timeout 100 xvfb-run -a -s "-screen 0 1280x720x24" godot --path game --rendering-driver opengl3 --audio-driver Dummy --resolution 1280x720 res://tests/look.tscn -- --rooms=${q%%:*} "--at=${q#*:}" --area=$a --hour=$h --weather=$w --out=$D/$a/$i > $D/$a/$i.log 2>&1 ) & i=$((i+1)); done; wait
python3 - $a $D <<'P'
import sys,glob
from PIL import Image
a,D=sys.argv[1:]; own=Image.open(f'/tmp/claude-0/s/214224207069/scratchpad/loc/{a}.png').convert('RGB'); W=960
fs=sorted(glob.glob(f'{D}/{a}/?/*.png')); pics=[own.resize((W,540))]+[Image.open(f).convert('RGB').resize((W,540)) for f in fs]
n=(len(pics)+1)//2; out=Image.new('RGB',(W*2,540*n))
for i,p in enumerate(pics): out.paste(p,((i%2)*W,(i//2)*540))
out.save(f'{D}/{a}.png'); print(len(fs),'pictures')
P
