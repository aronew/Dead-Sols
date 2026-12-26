"""The right half of the teleporter where it is when it is shut, all of it drawn behind her: see capsule.py."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from capsule import half

half("capsule_right", 1, front=False)
