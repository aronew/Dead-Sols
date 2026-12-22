// Records which engine functions the game really calls, so web/build.sh can put the rest in a second file.
// Only needed again after changing Godot version:   SPLIT=record web/build.sh   (needs Playwright and wasm-split)
//   node web/profile.js <instrumented engine.wasm> <out.profile>
const { chromium } = require('playwright'), http = require('http'), fs = require('fs'), path = require('path');
const dir = path.join(__dirname, '../game/export/page'), [wasm, out] = process.argv.slice(2);
const types = { '.html': 'text/html', '.js': 'text/javascript', '.wasm': 'application/wasm' };
const srv = http.createServer((q, s) => {
  const f = path.join(dir, q.url.split('?')[0].replace(/\/$/, '/index.html'));
  fs.readFile(f.endsWith('engine.wasm') ? wasm : f, (e, b) => { s.writeHead(e ? 404 : 200, { 'content-type': types[path.extname(f)] || 'application/octet-stream' }); s.end(b); });
});
srv.listen(0, async () => {
  const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const p = await b.newPage({ viewport: { width: 640, height: 360 } });
  p.on('pageerror', e => console.log('page error:', e.message.slice(0, 300)));
  await p.goto(`http://localhost:${srv.address().port}/`);
  await p.waitForSelector('#play.ready', { timeout: 120000 });
  await p.click('#play');
  await p.waitForFunction(() => window.engineParts, null, { timeout: 120000 });
  await p.waitForTimeout(15000);
  const hold = async (keys, ms) => { for (const k of keys) await p.keyboard.down(k); await p.waitForTimeout(ms); for (const k of keys) await p.keyboard.up(k); };
  for (let i = 0; i < 3; i++) {
    await hold(['KeyD'], 1500); await hold(['KeyD', 'Space'], 500); await hold(['KeyJ'], 2500); await hold(['KeyK'], 200);
    await hold(['KeyA', 'Space'], 300); await hold(['KeyS', 'KeyJ'], 300); await hold(['KeyF'], 200); await hold(['KeyE'], 200); await hold(['KeyM'], 100);
    await p.setViewportSize({ width: 700 + i * 40, height: 400 });
  }
  await hold(['KeyR'], 100); await p.waitForTimeout(3000);
  p.removeAllListeners('pageerror');      // growing the memory below stops the game; that is fine, it is finished
  const bytes = await p.evaluate(() => {
    const x = window.engineParts.exports, m = Object.values(x).find(v => v instanceof WebAssembly.Memory), at = m.grow(16) * 65536;
    const n = x.__write_profile(at, 16 * 65536); return Array.from(new Uint8Array(m.buffer, at, n));
  });
  fs.writeFileSync(out, Buffer.from(bytes)); console.log('recorded', bytes.length, 'bytes');
  await b.close(); srv.close();
});
