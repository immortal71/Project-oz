import { chromium } from '/opt/node22/lib/node_modules/playwright/index.mjs';
const OUT = process.argv[2];
const shots = [['web_desk_side', '?cam=0.6,0.75,1.1,-0.85,0.95,0.7,45']];
const b = await chromium.launch({ args:['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'] });
for (const [name, q] of shots) {
  const p = await b.newPage({ viewport: { width: 1440, height: 900 } });
  p.on('pageerror', e => console.log('pageerror', e.message.slice(0, 200)));
  const t0 = Date.now();
  await p.goto('http://127.0.0.1:5261/' + q, { waitUntil: 'load' });
  await p.waitForFunction(() => { const e = document.getElementById('ld'); return !e || e.style.width === '100%'; }, null, { timeout: 300000, polling: 1000 });
  await p.waitForTimeout(15000);
  await p.screenshot({ path: `${OUT}/${name}.png` });
  console.log(name, Date.now() - t0); await p.close();
}
await b.close();
