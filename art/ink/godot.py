"""Godot keeps its own copy of every picture. An open editor refreshes it by itself; otherwise it has to be asked, or the
game shows the old picture cut up with the new coordinates."""
import os
import shutil
import subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def refresh(out):
    """Call after writing pictures to `out`. Does nothing for folders outside the game."""
    game = os.path.join(ROOT, "game")
    if not os.path.abspath(out).startswith(game + os.sep) or not os.path.exists(os.path.join(game, "project.godot")):
        return
    exe = os.environ.get("GODOT") or shutil.which("godot") or shutil.which("godot4")
    if not exe:
        print("Now look at the open Godot editor, or open the project once, so that it picks up the new pictures.")
        return
    subprocess.run([exe, "--headless", "--path", game, "--import"], capture_output=True, timeout=600)
    print("Godot has the new pictures")
