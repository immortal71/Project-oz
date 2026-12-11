# Headless check: loads the preview, records console errors, screenshots several stops.
import sys, time, json
from playwright.sync_api import sync_playwright
URL = sys.argv[1] if len(sys.argv) > 1 else 'http://localhost:4173/'
OUT = '/home/oz/project-oz/web/screens'
STOPS = [int(x) for x in (sys.argv[2].split(',') if len(sys.argv) > 2 else '0,1,2,3,4,5,6,7,8,9,10,11,12,13'.split(','))]
logs = []
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', headless=True,
                          args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--no-sandbox'])
    pg = b.new_page(viewport={'width': 1280, 'height': 720})
    pg.on('console', lambda m: logs.append(f'{m.type}: {m.text}'))
    pg.on('pageerror', lambda e: logs.append(f'PAGEERROR: {e}'))
    t0 = time.time()
    pg.goto(URL)
    pg.wait_for_selector('#loader.done', state='attached', timeout=180000)
    print('loaded in', round(time.time() - t0, 1), 's')
    time.sleep(2)
    for i in STOPS:
        pg.evaluate(f'window.__room.jump({i})')
        time.sleep(2.5)
        pg.mouse.move(700, 330)
        time.sleep(1.0)
        t = pg.evaluate('window.__room.state.t')
        pg.screenshot(path=f'{OUT}/stop_{i:02d}.png')
        print('stop', i, 't=', round(t, 3))
    if 'views' in sys.argv:
        pg.evaluate("window.__room.scrollToStop(10)"); time.sleep(4)
        pg.evaluate("window.__room.openView('city')"); time.sleep(5)
        pg.screenshot(path=f'{OUT}/view_city.png')
        pg.keyboard.press('Escape'); time.sleep(8)
        pg.evaluate("window.__room.openView('stars')"); time.sleep(4)
        pg.screenshot(path=f'{OUT}/view_stars.png')
        pg.keyboard.press('Escape'); time.sleep(2)
    fps = pg.evaluate("""() => new Promise(r => { let n = 0; const s = performance.now(); const f = () => { n++; if (performance.now() - s < 2000) requestAnimationFrame(f); else r(n / 2); }; requestAnimationFrame(f); })""")
    print('fps (swiftshader, not representative):', fps)
    b.close()
print('\n'.join(logs[:40]))
