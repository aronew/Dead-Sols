"""lifttest.py COPY : the lift test sets her down only where a body has room (a wall beside a shaft is not a floor, a storey above is not air), and gives a long line of rooms the time it needs"""
import os, sys
f = sys.argv[1] + '/game/tests/roomlifts.gd'; s = open(f).read(); n = 0
for old, new in (
 ("	if not ground().solid(floori(rim + side * 0.5), int(lift.top)) or not _put(Vector2(rim - side * 0.4, lift.top)):\n",
  "	if not ground().solid(floori(rim + side * 0.5), int(lift.top)) or not _put(Vector2(rim + side * 0.6, lift.top)) or not _put(Vector2(rim - side * 0.4, lift.top)):\n"),
 ("		if not _put(Vector2(x, lift.top)):\n			return\n		game.hero.pos.y = lift.top - 6.0\n",
  "		if not game.hero._free(x, lift.top - 6.0 - game.hero.tall - 0.02) or not _put(Vector2(x, lift.top)):\n			return\n		game.hero.pos.y = lift.top - 6.0\n"),
 ("	_run(60 * 60 * 2, func(_t: int) -> bool: return game.hero.pos.x > game.level.w - 2.5)\n",
  "	_run(maxi(60 * 60 * 2, int(game.level.w * 24.0)), func(_t: int) -> bool: return game.hero.pos.x > game.level.w - 2.5)\n")):
    if new in s: continue
    assert s.count(old) == 1, old; s = s.replace(old, new); n += 1
if n: os.unlink(f); open(f, 'w').write(s)
print(f, n, 'changes')
