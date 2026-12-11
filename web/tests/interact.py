import time
from playwright.sync_api import sync_playwright
OUT='/home/oz/project-oz/web/screens'
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', headless=True, args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--no-sandbox'])
    pg = b.new_page(viewport={'width': 1280, 'height': 720})
    errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto('http://localhost:4173/'); pg.wait_for_selector('#loader.done', state='attached', timeout=180000); time.sleep(1)
    pg.evaluate('window.__room.jump(1)'); time.sleep(3); pg.screenshot(path=f'{OUT}/stop_01.png')
    pg.evaluate('window.__room.jump(4.6)'); time.sleep(3); pg.screenshot(path=f'{OUT}/cube_scrambled.png')
    pg.evaluate('window.__room.jump(5)'); time.sleep(2); pg.evaluate('window.__room.playChess()'); time.sleep(4); pg.screenshot(path=f'{OUT}/chess_played.png')
    pg.evaluate('window.__room.jump(0)'); time.sleep(2); pg.mouse.move(1150, 150); time.sleep(3); pg.screenshot(path=f'{OUT}/opening_headturn.png')
    b.close()
print(errs or 'no page errors')
