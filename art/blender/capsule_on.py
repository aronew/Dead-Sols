"""The teleporter awake: see capsule.py."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from capsule import machine

machine("capsule_on", True)
