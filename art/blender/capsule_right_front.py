"""The right half of the teleporter for while she is inside: what is before her is drawn over her. See capsule.py."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from capsule import half

half("capsule_right_front", 1, front=True)
