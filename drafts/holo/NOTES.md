# NOTES holo (light one can see through)

Folders: **merge/** = what belongs into SW/area (code, figures, docs/rooms.md, rows/*.json). **trial/** = working copy with the test rooms holo, holot, holoo. **check/** = SW/area of 25 Dec 06:35 with merge/ laid over it, used for the checks. SW/holo itself is the first copy; only its pics/before and build/before count (baseline). Nothing outside SW/holo and SW/out/holo was written.

## State, 25 Dec 07:00: finished, merge folder filled and checked
How to take it over: copy merge/art, merge/docs, merge/game over the area; put merge/rows/AREA.json under "rows" in art/areas/AREA.json, behind all rows that are there; python3 art/area.py AREA; godot --headless --path game --import once (Godot has to find the class Figure).

Checked in check/ against the untouched area:
- every script and shader loads (74 scripts of the game, 21 shaders)
- car park rebuilt with and without the merge: place.bin and mirror.png the same, both ways round
- 26 pictures of station and car park (12 0, 18.9 1, 23 1, turned round 23 0): 0 differ
- feel, stairs, arms, run, roomlifts: all good
- browser: usual page and a page that begins in the test room start; no program fails to link, no error
Checked in trial/: look beside the owner's crops, six hours of the three areas, flash frames, hush, turned room, strips, motion, order of drawing with harbour_city, a fight behind light in front, same bends for giant and doll.

## Known
- The car park turned round in SW/area (decks_flip) is older than the present parts.py: a rebuild changes its bytes (5201b9d5 to e238dff7), with or without the merge.
- woman.json, tiger.json, crane.json, globe.json in merge/art/source/holo carry settings of mine (dark, foot, rings, bends, column, spin, net, rim, mist). A new version from SW/figures has to get them again.
- Not measured: frame rate on a real graphics card. Not looked at: lights in the station's own colours and hours.
- The woman's folds at her foot are up to 40 steps darker than the owner's mist.

## Tools of mine
tmp/round.sh OUT HOUR WEATHER "spots" [options] (R=holot|holoo|holo, NOBUILD=1, ONE= for both ways round): build and take full-size pictures. tmp/beside.py OUT DIR: owner's crops beside ours. tmp/tones.py DIR: colours tone by tone. tmp/sheet.py. tmp/try.sh: flash frames, hush, moments, order of drawing. tmp/fill_merge.sh, tmp/pics26.sh, tmp/same.py, tmp/web_try.js: the checks.
Never build.sh decks: REBUILD=1 bash art/place.sh decks.
