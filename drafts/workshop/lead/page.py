"""page.py places.json OUT.json PICTURES_OUT : writes the words, the cards and the start list of the page on which the drafts can be tried (web/NAME.json for web/build.sh)
places.json: [{ "name": "ferry", "title": "The car ferry", "text": "one sentence", "picture": "/path/x.png", "at": [x, y, w] }, …] in the order of the page"""
import json, os, sys
from PIL import Image
places = json.load(open(sys.argv[1])); out, pics = sys.argv[2], sys.argv[3]; os.makedirs(pics, exist_ok=True)
for p in places:
    im = Image.open(p['picture']).convert('RGB'); x, y, w = p.get('at', [0, 0, im.width]); h = round(w * 9 / 16)
    im.crop((x, y, x + w, y + h)).resize((640, 360), Image.LANCZOS).save(f'{pics}/{p["name"]}.jpg', quality=88)
card = lambda p, i: f'''      <button role="radio" aria-checked="{'true' if i == 0 else 'false'}" data-place="{p['name']}"><img src="{p['name']}.jpg" alt="" width="640" height="360"><b>{p['title']}</b><span>{p['text']}</span></button>\n'''
css = '''
/* the places to choose from */
#play { position: sticky; top: 44px; z-index: 3 }
#places { display: grid; grid-template-columns: repeat(3, 1fr); gap: 14px; max-width: 1180px }
@media (max-width: 760px) { #places { grid-template-columns: repeat(2, 1fr) } }
@media (max-width: 480px) { #places { grid-template-columns: 1fr } }
#places button { text-align: left; display: flex; flex-direction: column; border-radius: 10px; overflow: hidden; background: var(--deep); box-shadow: 0 0 0 3px transparent; transition: box-shadow .15s }
#places img { display: block; width: 100%; height: auto }
#places b { font-weight: 800; font-size: 25px; line-height: 1.1; padding: 10px 14px 0 }
#places span { font-size: 18px; line-height: 1.25; padding: 3px 14px 13px }
#places button:hover { box-shadow: 0 0 0 3px var(--mint) }
#places button[aria-checked=true] { box-shadow: 0 0 0 4px var(--cream); background: var(--red) }
'''
js = f'''  // ---- which place first: the others follow it, then all of them the other way round, then all again. The build takes these along: (--rooms=station,{",".join(p["name"] for p in places)})
''' + '''  const cards = [...document.querySelectorAll('#places button')];
  let first = 0;
  const choose = (i, go) => { first = (i + cards.length) % cards.length; cards.forEach((c, k) => { c.setAttribute('aria-checked', k === first); c.tabIndex = k === first ? 0 : -1; }); if (go) cards[first].focus(); };
  cards.forEach((c, i) => {
    c.onclick = () => choose(i);
    c.ondblclick = () => { if (play.className === 'ready' && !play.disabled) begin(); };
    c.onkeydown = e => { const d = { ArrowRight: 1, ArrowDown: 1, ArrowLeft: -1, ArrowUp: -1 }[e.key]; if (d) { e.preventDefault(); choose(first + d, true); } };
  });
  choose(0);
  const rooms = () => { const l = cards.map((_, i) => cards[(first + i) % cards.length].dataset.place); return [...l, ...l.map(n => n + '~'), 'again'].join(','); };

'''
n = {2: 'Two', 3: 'Three', 4: 'Four', 5: 'Five', 6: 'Six'}[len(places)]
rows = [
 ['<title>Dead Sols</title>', f'<title>Dead Sols: {n.lower()} new places</title>'],
 [None, f"Dead Sols: {n.lower()} new places, a playable test of drafts for a 2D action roguevania that looks like a cel-animated anime film. Choose a place and play through it: {'; '.join(p['title'].lower() for p in places)}. In each of them the way turns back because the place itself does, with lifts, ramps and long drops, inside and outside. Six swords, three guns, six kinds of enemies, rain, dusk and night. Also known as a side-scrolling hack and slash platformer or roguelite prototype."],
 ['    <h1>Dead Sols</h1>\n', f'    <h1>Dead Sols</h1>\n    <p>{n} new places to choose from</p>\n'],
 ['    <p id="say" role="status"></p>\n', '    <p id="say" role="status"></p>\n    <p>These are drafts. Pick the one you want to play first; the others follow after it, and then all of them the other way round. To pick again, reload the page.</p>\n    <div id="places" role="radiogroup" aria-label="Which place first">\n' + ''.join(card(p, i) for i, p in enumerate(places)) + '    </div>\n'],
 ["touch && '--touch', ", "'--rooms=' + rooms(), touch && '--touch', "],
 ['  // ---- start\n', js + '  // ---- start\n'],
 ['\n/* thumbs */\n', css + '\n/* thumbs */\n'],
 ['url(cover.jpg) 46% 42% / cover', 'url(cover.jpg) 46% 62% / cover'],
 ['#top { min-height: 190px; background-position: 42% 84% }', '#top { min-height: 190px; background-position: 62% 62% }'],
]
page = open(os.environ.get('REPO','/home/user/Dead-Sols') + '/web/index.html').read()
i = page.index('<meta name="claude:search" content="') + len('<meta name="claude:search" content="'); rows[1][0] = page[i:page.index('"', i)]
for old, new in rows: assert page.count(old) == 1, old; page = page.replace(old, new)
json.dump(rows, open(out, 'w'), indent=1, ensure_ascii=False); open(sys.argv[4] if len(sys.argv) > 4 else '/dev/null', 'w').write(page); print('ok')
