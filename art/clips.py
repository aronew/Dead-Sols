"""Prints the names of a character's clips.   python3 art/clips.py hero"""
import os
import re
import sys

here, who = os.path.dirname(os.path.abspath(__file__)), sys.argv[1]
f = f"{here}/blender/clips_{who}.py"
if os.path.exists(f):
    print(*dict.fromkeys(re.findall(r'(?:Clip|again|drawn|keyed|shared|legs|carried)\("(\w+)"', open(f, encoding="utf-8").read())))
else:
    s = open(f"{here}/blender/{who}.py", encoding="utf-8").read()
    print(*re.findall(r"^    (\w+)=", s[s.index("CLIPS = dict("):], re.M))
