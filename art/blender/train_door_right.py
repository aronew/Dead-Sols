"""The right half of the red door in the train: see train_door.py."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from train_door import half

half("train_door_right", True)
