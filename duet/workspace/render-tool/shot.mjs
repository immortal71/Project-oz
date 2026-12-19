// usage: node shot.mjs "<query>" out.png [width height] [--eval file.js] [--wait ms]
import chromium from '@sparticuz/chromium';
import puppeteer from 'puppeteer-core';
import fs from 'fs';
const a = process.argv.slice(2);
const q = a[0], out = a[1]; let W = 1440, H = 900, evalFile = null, wait = 2500;
for (let i = 2; i < a.length; i++) {
  if (a[i] === '--eval') evalFile = a[++i]; else if (a[i] === '--wait') wait = +a[++i];
  else if (/^\d+$/.test(a[i])) { W = +a[i]; H = +a[++i]; }
}
const b = await puppeteer.launch({ executablePath: await chromium.executablePath(), args: [...chromium.args, '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'], headless: true, protocolTimeout: 600000 });
const p = await b.newPage();
p.on('console', m => { if (/error|warn/i.test(m.type())) console.error('[page]', m.type(), m.text().slice(0, 300)); });
p.on('pageerror', e => console.error('[pageerror]', e.message.slice(0, 400)));
await p.setViewport({ width: W, height: H });
await p.goto('http://127.0.0.1:8765/index.html' + (q ? '?' + q : ''), { waitUntil: 'load', timeout: 300000 });
await p.waitForFunction('window.__room', { timeout: 300000 });
await new Promise(r => setTimeout(r, wait));
if (evalFile) { const res = await p.evaluate(fs.readFileSync(evalFile, 'utf8')); if (res !== undefined) console.log(typeof res === 'string' ? res : JSON.stringify(res, null, 1)); }
if (out && out !== '-') await p.screenshot({ path: out });
await b.close();
