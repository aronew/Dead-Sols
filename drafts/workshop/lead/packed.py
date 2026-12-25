import os, sys
def put(f, s):
    os.path.exists(f) and os.unlink(f); open(f,'w').write(s)
os.chdir(sys.argv[1])
f='web/index.html'; s=open(f).read()
a="""  // Godot reads its project from one pack. Build it here from the plain files: pictures, sounds, fonts, and what is in game.json: scripts as text, models as base64.
  async function makePack() {
    const enc = new TextEncoder(), files = Object.entries(JSON.parse(await got['game.json'].text())).map(([path, text]) => [path, Array.isArray(text) ? Uint8Array.from(atob(text[0]), c => c.charCodeAt(0)) : enc.encode(text)]);
"""
b="""  // Godot reads its project from one pack. Build it here from the plain files: pictures, sounds, fonts, and what is in game.json: scripts as text, models as base64.
  // (A page made with PACK=1 has its pictures, sounds and fonts in game.1.json and so on as well.)
  const bytes = text => { const s = atob(text), b = new Uint8Array(s.length); for (let i = 0; i < b.length; i++) b[i] = s.charCodeAt(i); return b; };
  async function makePack() {
    const enc = new TextEncoder(), files = [];
    for (const name in got) if (/^game(\\.\\d+)?\\.json$/.test(name)) for (const [path, text] of Object.entries(JSON.parse(await got[name].text()))) files.push([path, Array.isArray(text) ? bytes(text[0]) : enc.encode(text)]);
"""
if b not in s:
    assert s.count(a)==1; s=s.replace(a,b); put(f,s)
f='web/build.sh'; s=open(f).read(); mode=os.stat(f).st_mode
if 'PACK=1' not in s:
    a="# What such a page says and shows in place of the usual"
    b="#   PACK=1                     goes with any of these: the pictures, sounds and fonts travel in a few big files instead of some 250 small ones\n"
    assert s.count(a)==1; s=s.replace(a,b+a)
    a="""    list(ex.map(squeeze, sorted(f for d in art for f in glob.glob(f"{g}/art/{d}/*.png"))))
P
"""
    b="""    list(ex.map(squeeze, sorted(f for d in art for f in glob.glob(f"{g}/art/{d}/*.png"))))

# PACK=1: what every page shares goes first, so that those files are the same on all of them; the pictures of the places have a file of their own
if os.environ.get("PACK"):
    small = sorted(os.path.relpath(f, f"{out}/game") for f in glob.glob(f"{out}/game/**/*", recursive=True) if os.path.isfile(f))
    place = lambda f: f.startswith("art/") and f.split("/")[1] in PLACES
    part, size, n = {}, 0, 0
    for f in [*(f for f in small if not place(f)), None, *(f for f in small if place(f)), None]:
        if part and (f is None or size > 15e6):
            n += 1
            json.dump(part, open(f"{out}/game.{n}.json", "w"), indent=0)
            part, size = {}, 0
        if f:
            part[f] = [base64.b64encode(open(f"{out}/game/{f}", "rb").read()).decode()]
            size += len(part[f][0])
    shutil.rmtree(f"{out}/game")
P
"""
    assert s.count(a)==1; s=s.replace(a,b); put(f,s); os.chmod(f,mode)
