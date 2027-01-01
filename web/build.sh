#!/usr/bin/env bash
# Builds the browser version. Result: game/export/page, a folder any web host can serve.
#   web/build.sh            then open it with:  python3 -m http.server -d game/export/page 8000
#   SPLIT=1 web/build.sh    also cuts the engine into two files, for hosts that limit the size of a file. The second half
#                           holds the engine code this game never called while web/profile.js was recording it.
#                           Needs wasm-split (from Binaryen) on the PATH.
#   SPLIT=record web/build.sh   records web/engine.profile again first. Only needed after changing Godot version.
#   GAME=market web/build.sh    builds the market in plain blocks instead (game/district.tscn). Result: game/export/market
#   GAME=decks web/build.sh     builds a page to try a new place on: the same game, with the rooms in web/decks.json first. Result: game/export/decks
#   GAME=bird web/build.sh      the same, with the palm house and its hidden room first. Result: game/export/bird
#   GAME=district web/build.sh  builds the test page of a district that is laid out anew every run (--map=new, docs/district.md). Result: game/export/district
#   GAME=holes web/build.sh     the same with a short map of its own first (--plan=), on which she earns a move (--earn=). Result: game/export/holes
#   GAME=gold web/build.sh      the same with full maps only, the first run always on the same one (--first=), for what gold is good for. Result: game/export/gold
#   GAME=train web/build.sh     the same, but every run begins beside the train, and two short districts come before the whole ones (--plan=), with some gold (--gold=) and every drink there is (--bar=all), for the ride and those who live there. Result: game/export/train
#   PACK=1                     goes with any of these: the pictures, sounds and fonts travel in a few big files instead of some 250 small ones, and whatever gets smaller that way
#                              is zipped inside them, the engine too. That is a quarter less to load
# Without GAME it is the run as it is meant (run.gd: ROUTE), through all its areas. The page waits only for what the city and the train need. What nobody but one of the
# other areas needs is a pack of its own, cut into files (oldtown.1.json and so on), and the page fetches it while she plays already (LATER in web/index.html, src/later.gd).
# What such a page says and shows in place of the usual is in web/NAME.json (old words, new words) and web/NAME.jpg, and more pictures for it in web/NAME/.
# The page ships the game as plain files (pictures, sounds, fonts, and in one JSON the scripts and the models of the places)
# and packs them in memory. Its pictures travel as lossless WebP: exactly the same pixels, less than half the size (needs Pillow).
set -euo pipefail
cd "$(dirname "$0")/.."
what=${GAME:-page}; raw=game/export/web
[ "$what" = page ] || [ -f "web/$what.json" ] || { echo "There is no web/$what.json"; exit 1; }
out=game/export/$what
rm -rf "$out"; mkdir -p "$out" "$raw"; touch game/export/.gdignore
godot --headless --path game --export-release "Web" export/web/index.html > "$raw/export.log" 2>&1 || { tail -20 "$raw/export.log"; exit 1; }
cp "$raw/index.js" "$out/engine.js"
# Every shape the game draws gets new numbers from the engine, some 1000 in every picture, and it keeps a list as long as the highest of them: some 100 MB
# more with every minute, until a phone throws the page out. So the numbers of shapes that are gone are given out again.
# And a file that the page hands to it is kept as it is, not copied: the pack of the game is large, and for a moment it would be there twice
python3 - "$out/engine.js" <<'P'
import sys
js = open(sys.argv[1]).read()
for old, new in (("getNewId:table=>{", "getNewId:table=>{if(table.gone&&table.gone.length)return table.gone.pop();"),
                 ("GL.buffers[id]=null;", "GL.buffers[id]=null;(GL.buffers.gone=GL.buffers.gone||[]).push(id);"),
                 ("GLctx.deleteVertexArray(GL.vaos[id]);", "if(GL.vaos[id])(GL.vaos.gone=GL.vaos.gone||[]).push(id);GLctx.deleteVertexArray(GL.vaos[id]);"),
                 ("FS.writeFile(path,new Uint8Array(buffer))", "FS.writeFile(path,new Uint8Array(buffer),{canOwn:true})")):
    if js.count(old) != 1:
        raise SystemExit(f"web/build.sh: the engine's own script is another one than before, `{old}` is in it {js.count(old)} times. See how it gives out and forgets numbers and takes files now, and mend these lines")
    js = js.replace(old, new)
open(sys.argv[1], "w").write(js)
P
cp "$raw/index.audio.worklet.js" "$out/engine.audio.worklet.js"
cp "$raw/index.audio.position.worklet.js" "$out/engine.audio.position.worklet.js"
cp "$raw/index.wasm" "$out/engine.wasm"
cp game/fonts/*.woff "$out/"
cp "web/$([ "$what" = page ] && echo cover || echo "$what").jpg" "$out/cover.jpg"
[ "$what" != page ] || cp web/thumb.jpg "$out/"          # the small picture of the page in a list of pages
[ ! -d "web/$what" ] || cp "web/$what"/*.jpg "$out/"
# the engine and the fonts ask for their licences to travel with them
{ echo "Dead Sols runs on Godot Engine and uses the font Saira Condensed. Their licences:"
  for l in web/GODOT-LICENSE.txt game/fonts/SairaCondensed-LICENSE.txt; do printf '\n\n----------\n\n'; cat "$l"; done; } > "$out/licences.txt"
python3 - "$out" "$what" "$raw/later.json" <<'P'
import base64, glob, gzip, json, os, re, shutil, struct, sys
from concurrent.futures import ProcessPoolExecutor
from PIL import Image, ImageChops
out, g, market = sys.argv[1], "game", sys.argv[2] == "market"
CLASSES = ".godot/global_script_class_cache.cfg"
text = ["project.godot", "district.tscn" if market else "main.tscn", CLASSES]
# the places of the rooms: the market has none of them, and they have nothing of the market but its lifts
every = {os.path.basename(f).rsplit("_", 1)[0] for f in glob.glob(f"{g}/rooms/*.json")}
PLACES = {"gate", *every, *(r + "_flip" for r in every)}
# a room nobody comes into stays at home: neither run.gd nor the page's own list (web/NAME.json) knows it
run = open(f"{g}/src/run.gd").read()
words = "" if sys.argv[2] in ("page", "market") else open(f"web/{sys.argv[2]}.json").read()
known = re.search(r"const ROOMS := \[(.*?)\]", run)[1] + re.search(r'const FIRST := "([a-z]+)_', run)[1]
# a page that asks for nothing else plays the run as it is meant, through all its areas (main.gd: _read_args)
through = [] if market or re.search(r"--(?:rooms|stops|map|plan)=", words) else re.findall(r'"(\w+)"', re.search(r"const ROUTE := \[(.*?)\]", run)[1])
if words:
    asked = "".join(re.findall(r"--(?:rooms|stops)=[\w~,./]+", words))
    known = asked if asked and "..." not in asked else known + asked      # a list without "..." never comes to the usual rooms
# a district (--map=, --plan=): the places its maps name, each the way round it stands there, and what they are joined with. Other pages have none of that
maps = json.load(open(f"{g}/district/maps.json")) if os.path.exists(f"{g}/district/maps.json") else {"maps": [], "crossings": {}}
numbers, plans, earns = (re.search(q, words + " --map=new --earn=slide" * bool(through)) for q in (r"--map=([\w,]+)", r"--plan=([\w/.:,]+)", r"--earn=(\w+)"))
plans = [f.removeprefix("res://") for f in plans[1].split(",")] if plans else []      # those laid by hand, one behind the other
if numbers and numbers[1] != "new":                       # only some of them: the others stay at home
    maps["maps"] = [m for m in maps["maps"] if str(m["id"]) in numbers[1].split(",")]
mine = maps["maps"] * bool(numbers) + [json.load(open(f"{g}/{f}")) for f in plans]
areas = [m for m in json.load(open(f"{g}/district/areas.json"))["maps"] if m["area"] in through] if through else []      # the maps of the run that are not the city
laid = {r["name"] for m in mine + areas for r in m["rooms"] if "name" in r}
if earns:                                                 # and the place where she earns a move, for each small room it can stand in for (run.gd)
    first = [min((r for r in m["rooms"] if r["role"] == "find" and not r.get("big")), key=lambda r: r["step"], default=None) for m in mine]
    laid |= {re.search(r'const EARNED := "(\w+)"', run)[1] + "~" * r["name"].endswith("~") for r in first if r}
if mine and (plans or numbers[1] != "new"):
    maps["crossings"] = {k: v for k, v in maps["crossings"].items() if any(r.get("cross") == k for m in mine for r in m["rooms"])}
if laid:
    known = " ".join(laid)
says = lambda names: [json.load(open(f)) for n in names for f in glob.glob(f"{g}/rooms/{n}_*.json")]
# where a train takes her on, she rides in it: the inside of it, the strips of the world outside and the platform where it stops ("rides"), and those who live there ("people")
ride = set() if market else {r for r in every if any("rides" in d for d in says([r]))}
if any("train" in d for d in says(every & set(re.findall(r"[a-z]+", known)))):
    known += " " + " ".join(ride)
    laid |= ride if laid else set()
rooms = every - set(re.findall(r"[a-z]+", known))
bits = lambda names: {q[0] for n in names for f in glob.glob(f"{g}/rooms/{n}_*.json") for d in [json.load(open(f))] for q in d.get("pieces", []) + ([["gate_on"]] if "train" in d else []) + [[f"{s[0]}_{how}{way}"] for s in d.get("signs", []) if isinstance(s[0], str) for how in ("on", "off") for way in ("", "_flip")] + ([["case"], ["case_open"]] if "secret" in d or "den" in d else []) + [[s] for s in d.get("rides", {}).get("strips", []) + d.get("rides", {}).get("halt", [])[:1]]}      # the way to a train has its own sign, a low hole the one of its move, and a hidden room a case
shafts = {q[0] for c in maps["crossings"].values() for q in c["pieces"]}
of_maps = shafts | {q.replace("park_", "fest_") for q in shafts} | {"case", "case_open", "capsule", "capsule_on", "capsule_left", "capsule_right", "capsule_left_front", "capsule_right_front"} | {d for d in os.listdir(f"{g}/art") if d.startswith(("gate_", "hint_", "sign_"))}      # every other lift tower is a store for festival floats (run.gd)
pieces = of_maps | bits(every) | {d for d in os.listdir(f"{g}/art") if d.startswith(("park_", "fest_"))}      # what no map asks for as well, so that it stays at home
stays = pieces - of_maps - bits(every - rooms) if laid else (pieces - bits(every - rooms)) | {r + "_flip" for r in rooms}
if laid:
    stays |= {r for r in every if r not in laid} | {r + "_flip" for r in every if r + "~" not in laid}
PLACES |= pieces
# an enemy who only lives in some districts (art.gd: FOES) stays at home when none of the page's rooms has a spot for him
foes = set(re.findall(r'"([a-z]+)"', re.search(r"const FOES := \[(.*?)\]", open(f"{g}/src/art.gd").read())[1]))
who = lambda d: {k for e in d.get("spots", []) + ([d["guard"]] if earns and "guard" in d else []) for k in ([e["who"]] if isinstance(e["who"], str) else e["who"])}
met = set() if market else {k for r in every - rooms for f in glob.glob(f"{g}/rooms/{r}_*.json") for k in who(json.load(open(f)))}
stays |= foes - met
stays |= {b for a, b in re.findall(r'"(\w+)": "(\w+)"', re.search(r"const WITH := \{(.*?)\}", open(f"{g}/src/art.gd").read())[1]) if a in foes - met}      # and the layer that belongs to him
folk = lambda names: {w for d in says(names) for w in d.get("people", {})}
stays |= folk(every) - (set() if market else folk(every - rooms))
print("enemies of single districts:", ", ".join(sorted(foes & met)) or "none")
silent = {"coin.wav", "chest.wav"} | (set() if laid else {"gold.wav", "tink.wav", "short.wav", "sol.wav", "sols.wav", "sols_gone.wav", "paper.wav"}) | ({"rumble.wav"} if not laid and not any('"lifts"' in open(f).read() for r in every - rooms for f in glob.glob(f"{g}/rooms/{r}_*.json")) else set())
silent |= set() if folk(every - rooms) else {f"{n}.wav" for n in ("rolling", "joint", "roof_rain", "brakes", "halt", "door", "glasses", "tap", "iron", "servo", "hearth", "engine", "pour", "jar_full", "blaze")}      # what one hears in the train and nowhere else
# the glasses, how she drinks from them and what a drink does stay at home where nobody pours
pours = not market and ("nagi" in folk(every - rooms) or "--drinks=" in words)
undrunk = set() if pours else {f"{n}.wav" for n in ("clink", "glass_up", "swallow", "aloft", "chaser", "cheers", "curl", "express", "featherlight", "hauled", "hop", "nospill", "sake", "shadow", "springs", "swapped", "whirl")}
stays |= set() if pours else {"drinks", "sip"}
print("not on this page:", ", ".join(sorted(rooms)) or "nothing")
# the colours and the far city of an area stay at home when none of its rooms is on the page
here = {json.load(open(f)).get("area", "station") for r in every - rooms for f in glob.glob(f"{g}/rooms/{r}_*.json")}
away = {os.path.basename(f)[:-5] for f in glob.glob("art/areas/*.json")} - here
art = [d for d in sorted(os.listdir(f"{g}/art")) if d not in (PLACES if market else ["plain"]) and d not in stays and (laid or d not in ("signs", "gold", "sols", "edge")) and d.removesuffix("_flip") not in rooms and re.sub("_(city|clouds|gate)$", "", d) not in away]
# What only one of the areas behind the city needs comes later, in a pack of its own, while she plays: its places, its colours, its city, its clouds, its gate, its enemies and
# their sounds. What two of them need comes with the start, so that it travels once. The scripts and the rooms are small, and the game asks for them all the time: they stay
LAYER = dict(re.findall(r'"(\w+)": "(\w+)"', re.search(r"const WITH := \{(.*?)\}", open(f"{g}/src/art.gd").read())[1]))
of = {r: says([r])[0].get("area", "station") for r in every - rooms}
wants = {}
for r, area in of.items():
    lives = {k for d in says([r]) for k in who(d)} & foes
    wants.setdefault(area, set()).update({r, r + "_flip"}, bits([r]), lives, {LAYER[k] for k in lives if k in LAYER}, folk([r]), {d for d in art if re.sub("_(city|clouds|gate)$", "", d) == area})
late = {a: {d for d in wants[a] if d in art and not any(d in w for b, w in wants.items() if b != a)} for a in through if a != "station"}
scripts = {f: open(f).read() for f in glob.glob(f"{g}/src/**/*.gd", recursive=True) if os.path.basename(f) != "sfx.gd"}      # that one names them all
for a in late:
    theirs = {f"{g}/src/{k}.gd" for k in late[a] & foes}
    heard = {os.path.basename(f): {q for q, t in scripts.items() if f'"{os.path.basename(f)[:-4]}"' in t} for f in glob.glob(f"{g}/sound/*.wav")}
    late[a] |= {f"sound/{f}" for f, by in heard.items() if by and by <= theirs}
goes = {d: a for a in late for d in late[a]}
if late:
    print("comes later:", "; ".join(f"{a} with {', '.join(sorted(late[a] & foes))}, {sum(d.startswith('sound/') for d in late[a])} sounds" for a in late))
SKY = ["art/station/day.json", "art/station/palette.bin"] if market else []      # the colours of the day and of the far city, which every place shares
for pat in ("src/*.gd", "src/arms/*.gd", f"src/drinks/{'*' if pours else 'drink'}.gd", "src/road/*.gd", "src/*.gdshader", "src/road/*.gdshader", "src/*.gdshaderinc", *(("src/district/*.gd", "districts/*.json") if market else ("src/district/lift.gd", "rooms/*.json", *(["district/maps.json"] if laid else []), *(["district/areas.json"] if areas else []), *plans)), *(f"art/{d}/*.json" for d in art)):
    text += [os.path.relpath(f, g) for f in sorted(glob.glob(f"{g}/{pat}")) if not (pat == "rooms/*.json" and os.path.basename(f).rsplit("_", 1)[0] in rooms)]
files = {t: open(f"{g}/{t}").read() for t in text + [f for f in SKY if f.endswith(".json")]}
if laid and (plans or numbers[1] != "new"):
    files["district/maps.json"] = json.dumps(maps)
if market:
    files["project.godot"] = files["project.godot"].replace("res://main.tscn", "res://district.tscn")
    assert "res://district.tscn" in files["project.godot"]
files[CLASSES] = re.sub(r"\{[^{}]*\}(, )?", lambda m: m[0] if re.search(r'"path": "res://([^"]*)"', m[0])[1] in files else "", files[CLASSES]).replace(", ]", "]")
for f in sorted([f for d in art for f in glob.glob(f"{g}/art/{d}/*.bin")] + [f"{g}/{f}" for f in SKY if f.endswith(".bin")]):          # many hosts refuse .bin files, so these travel as text
    files[os.path.relpath(f, g)] = [base64.b64encode(open(f, "rb").read()).decode()]
later = {a: {} for a in late}
for f in [f for f in files if f.startswith("art/") and f.split("/")[1] in goes]:
    text_ = files.pop(f)
    later[goes[f.split("/")[1]]][f] = base64.b64decode(text_[0]) if isinstance(text_, list) else text_.encode()
json.dump(files, open(f"{out}/game.json", "w"), indent=0)
for pat in ("icon.png", "sound/*.wav", "sound/*.ogg", "fonts/*.woff"):
    for f in sorted(glob.glob(f"{g}/{pat}")):
        if (not market and os.path.basename(f) in silent) or os.path.basename(f) in undrunk:
            continue
        if f"sound/{os.path.basename(f)}" in goes:
            later[goes[f"sound/{os.path.basename(f)}"]][os.path.relpath(f, g)] = open(f, "rb").read()
            continue
        dst = f"{out}/game/{os.path.relpath(f, g)}"
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copyfile(f, dst)


# Her other weapons and the enemies of single districts are read in the middle of the game, so their sheets are cut into strips that take only a moment each (Art.Half).
STRIP = 512


def squeeze(f):
    dst = f"{out}/game/{os.path.relpath(f, g)[:-4]}"
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    im = Image.open(f)
    if im.mode not in ("RGB", "RGBA"):
        im = im.convert("RGBA" if "transparency" in im.info or "A" in im.mode else "RGB")
    parts = {f"{dst}.webp": im}
    if "/hero_" in os.path.dirname(f) or os.path.basename(os.path.dirname(f)) in foes | folk(every):
        parts = {f"{dst}.{i}.webp": im.crop((0, y, im.width, min(y + STRIP, im.height))) for i, y in enumerate(range(0, im.height, STRIP))}
    for name, part in parts.items():
        part.save(name, "WEBP", lossless=True, quality=100, method=5, exact=True)
        if any(high for _, high in ImageChops.difference(part, Image.open(name).convert(part.mode)).getextrema()):
            raise SystemExit(f"{name} is not the same picture as {f}")


def seen(d):
    """The pictures of a set. On the page of the run without the pages of those on the train that hold what nobody plays (art/ink/pack.py: LATE)."""
    j = json.load(open(f"{g}/art/{d}/{d}.json")) if through and d in folk(every) else {}
    return [f for f in glob.glob(f"{g}/art/{d}/*.png") if os.path.basename(f) not in j.get("pages", [])[int(j.get("late", 99)):]]


with ProcessPoolExecutor(max(1, (os.cpu_count() or 4) - 1)) as ex:
    list(ex.map(squeeze, sorted(f for d in art for f in seen(d))))

# The packs that come later are made here, as the page makes the one of the game (web/index.html): it only has to put the pieces side by side while they arrive, and nothing
# stands still for that. A piece is a JSON file with one text in it: 6 MB of the pack, zipped
PIECE = 6000000
pieces_ = {}
for a in later:
    for d in late[a]:
        for f in glob.glob(f"{out}/game/art/{d}/*") if "/" not in d else []:
            later[a][os.path.relpath(f, f"{out}/game")] = open(f, "rb").read()
        shutil.rmtree(f"{out}/game/art/{d}", ignore_errors=True)
    body, rows = bytearray(), b""
    for f, data in sorted(later[a].items()):
        name = f.encode()
        rows += struct.pack("<I", len(name)) + name + struct.pack("<QQ16xI", len(body), len(data), 0)
        body += data + bytes(-len(data) % 16)
    whole = b"GDPC" + struct.pack("<5IQQ72x", 3, 4, 7, 0, 2, 112, 112 + len(body)) + body + struct.pack("<I", len(later[a])) + rows
    pieces_[a] = []
    for n, at in enumerate(range(0, len(whole), PIECE), 1):
        with open(f"{out}/{a}.{n}.json", "w") as f:
            small_ = gzip.compress(whole[at:at + PIECE], 9, mtime=0)
            json.dump(base64.b64encode(small_).decode(), f)
        pieces_[a].append([f"{a}.{n}.json", len(whole[at:at + PIECE]), len(small_)])
json.dump(pieces_, open(sys.argv[3], "w"))

# PACK=1: what every page shares goes first, so that those files are the same on all of them; the places have files of their own. None of them gets
# larger than a host takes: only the scripts and the rooms stay in game.json, all of them zipped together under the name "". What lies zipped in a file says how large it really is: [text, bytes]
if os.environ.get("PACK"):
    zipped = lambda b: [base64.b64encode(gzip.compress(b, 9, mtime=0)).decode(), len(b)]


    def travels(b):
        plain, small_ = base64.b64encode(b).decode(), zipped(b)
        return small_ if len(small_[0]) < 0.97 * len(plain) else [plain]


    models = {f: travels(base64.b64decode(v[0])) for f, v in files.items() if isinstance(v, list)}
    json.dump({"": zipped(json.dumps({f: v for f, v in files.items() if f not in models}).encode())}, open(f"{out}/game.json", "w"), indent=0)
    small = sorted([os.path.relpath(f, f"{out}/game") for f in glob.glob(f"{out}/game/**/*", recursive=True) if os.path.isfile(f)] + list(models))
    place = lambda f: f.startswith("art/") and f.split("/")[1] in PLACES
    part, size, n = {}, 0, 0
    for f in [*(f for f in small if not place(f)), None, *(f for f in small if place(f)), None]:
        if part and (f is None or size > 15e6):
            n += 1
            json.dump(part, open(f"{out}/game.{n}.json", "w"), indent=0)
            part, size = {}, 0
        if f:
            part[f] = models.get(f) or travels(open(f"{out}/game/{f}", "rb").read())
            size += len(part[f][0])
    shutil.rmtree(f"{out}/game")
P
# writes the file list with sizes into the page, for the loading bar
index() { python3 - "$out" "$what" "$raw/later.json" <<'P'
import base64, glob, gzip, json, os, re, sys
out = sys.argv[1]
sizes = {os.path.relpath(f, out): os.path.getsize(f) for f in sorted(glob.glob(f"{out}/**/*", recursive=True)) if os.path.isfile(f)}
need = {k: v for k, v in sizes.items() if k.startswith("game") or k.endswith(".wasm") or re.fullmatch(r"engine\.\d\.json", k)}
page = open("web/index.html").read()
if not os.path.exists(f"{out}/thumb.jpg"):
    page = page.replace('<link rel="artifact-thumbnail" href="thumb.jpg">\n', "")
if sys.argv[2] != "page":                                 # the same page with other words
    for old, new in json.load(open(f"web/{sys.argv[2]}.json")):
        assert page.count(old) == 1, old
        page = page.replace(old, new)
size = lambda v: len(v.encode()) if isinstance(v, str) else v[1] if len(v) > 1 else len(v[0]) * 3 // 4 - v[0][-2:].count("=")
opened = lambda k, v: json.loads(gzip.decompress(base64.b64decode(v[0]))).items() if k == "" else [(k, v)]
inside = [(n, size(q)) for f in need if re.fullmatch(r"game(\.\d+)?\.json", f) for k, v in json.load(open(f"{out}/{f}")).items() for n, q in opened(k, v)] + [(k[5:], v) for k, v in need.items() if k.startswith("game/")]
whole = 112 + 4 + sum((n + 15) // 16 * 16 + 40 + len(k.encode()) for k, n in inside)      # the pack the page makes of them (web/index.html: put)
for name, what in {"FILES": need, "WHOLE": whole, "LATER": json.load(open(sys.argv[3]))}.items():
    assert page.count(f"/*{name}*/") == 1, name
    page = re.sub(rf"/\*{name}\*/.*?/\*END\*/", lambda m: json.dumps(what), page, flags=re.S)
open(f"{out}/index.html", "w").write(page)
sizes["index.html"] = len(page)
print(f"{len(sizes)} files, {sum(sizes.values()) / 1048576:.1f} MB; largest {max(sizes.values()) / 1048576:.1f} MB; the game begins after {sum(need.values()) / 1048576:.1f} MB")
P
}
index
if [ -n "${SPLIT:-}" ]; then
  has=(sign-ext mutable-globals nontrapping-float-to-int bulk-memory bulk-memory-opt call-indirect-overlong simd exception-handling reference-types multivalue)
  if [ "$SPLIT" = record ]; then
    wasm-split "${has[@]/#/--enable-}" --instrument "$raw/index.wasm" -o "$raw/record.wasm"
    node web/profile.js "$raw/record.wasm" web/engine.profile
  fi
  wasm-split "${has[@]/#/--enable-}" --profile=web/engine.profile --no-placeholders --import-namespace=primary --export-prefix=% \
    "$raw/index.wasm" -o1 "$out/engine.wasm" -o2 "$out/engine.2.wasm"
  index
fi
if [ -n "${PACK:-}" ]; then
  python3 - "$out" <<'P'
import base64, gzip, json, os, sys
for n, name in enumerate(("engine.wasm", "engine.2.wasm"), 1):
    f = f"{sys.argv[1]}/{name}"
    if os.path.exists(f):
        b = open(f, "rb").read()
        json.dump({name: [base64.b64encode(gzip.compress(b, 9, mtime=0)).decode(), len(b)]}, open(f"{sys.argv[1]}/engine.{n}.json", "w"))
        os.remove(f)
P
  index
fi
