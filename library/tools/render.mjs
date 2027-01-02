// node tools/render.mjs "s=people&w=1920&h=1080" renders/people.jpg [t0 t1 fps]  (range => numbered frames)
import http from 'http'; import fs from 'fs'; import path from 'path'; import { createRequire } from 'module';
const { chromium } = createRequire(import.meta.url)('playwright'); const root = path.resolve(import.meta.dirname, '..');
const T = { '.js': 'text/javascript', '.html': 'text/html', '.glb': 'model/gltf-binary' };
const sv = http.createServer((q, r) => { const f = path.join(root, decodeURIComponent(new URL(q.url, 'http://x').pathname)); fs.readFile(f.endsWith('/') ? f + 'index.html' : f, (e, d) => { r.writeHead(e ? 404 : 200, { 'content-type': T[path.extname(f)] || 'text/html' }); r.end(d); }); }).listen(0, '127.0.0.1');
await new Promise(r => sv.once('listening', r)); const jobs = process.argv.slice(2), range = jobs.length > 2 && !isNaN(jobs[2]);
const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
for (let i = 0; i < jobs.length; i += range ? 99 : 2) {
  const p = await b.newPage(); p.setDefaultTimeout(600000); p.on('pageerror', e => console.log('ERR', e.message)); p.on('console', m => { if (m.type() === 'error' || /THREE/.test(m.text())) console.log(m.text().slice(0, 900)); });
  const t0 = Date.now(); await p.goto(`http://127.0.0.1:${sv.address().port}/?${jobs[i]}`); await p.waitForFunction(() => window.ready); await p.evaluate(() => window.ready); const er = await p.evaluate(() => window.err); if (er) { console.log('FAIL', jobs[i], er); await p.close(); continue; }
  const shot = async (t, f) => fs.writeFileSync(f, Buffer.from((await p.evaluate(t => window.frame(t), t)).split(',')[1], 'base64'));
  if (range) { const [a, z, fps] = jobs.slice(2).map(Number); for (let n = Math.round(a * fps); n < z * fps; n++) await shot(n / fps, jobs[1].replace('#', String(n).padStart(4, '0'))); } else await shot(+(new URLSearchParams(jobs[i]).get('t') || 0), jobs[i + 1]);
  console.log(jobs[i + 1], ((Date.now() - t0) / 1000).toFixed(1) + 's'); await p.close();
}
await b.close(); sv.close();
