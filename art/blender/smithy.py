"""The platform of a district: the same one (platform.py), with the smith's workbench on it (bench.py) in place of the bench, the bin and the second
machine for drinks. REBUILD=1 art/place.sh smithy"""
import os
import runpy

runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), "platform.py"), {"SMITHY": True}, "__main__")
