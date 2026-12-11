import time
from playwright.sync_api import sync_playwright
OUT='/home/oz/project-oz/web/screens'; logs=[]
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', headless=True, args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--no-sandbox'])
    pg = b.new_page(viewport={'width': 1280, 'height': 720})
    pg.on('pageerror', lambda e: logs.append(f'PAGEERROR: {e}'))
    pg.on('console', lambda m: logs.append(f'{m.type}: {m.text}') if m.type=='error' else None)
    pg.goto('http://localhost:4173/'); pg.wait_for_selector('#loader.done', state='attached', timeout=180000); time.sleep(2)
    # real scroll + keyboard navigation check
    pg.mouse.wheel(0, 900); time.sleep(6)
    print('after wheel t=', pg.evaluate('window.__room.state.t'))
    pg.keyboard.press('ArrowDown'); time.sleep(6)
    print('after ArrowDown t=', pg.evaluate('window.__room.state.t'))
    pg.keyboard.press('9'); time.sleep(8)
    print('after key 9 t=', pg.evaluate('window.__room.state.t'))
    pg.screenshot(path=f'{OUT}/nav_key9.png')
    pg.evaluate("window.__room.openView('stars')"); time.sleep(15)
    print('view open:', pg.evaluate('!!window.__room.state.view'))
    pg.screenshot(path=f'{OUT}/view_stars.png')
    pg.keyboard.press('Escape'); time.sleep(12)
    print('view closed:', not pg.evaluate('!!window.__room.state.view'))
    pg.evaluate("window.__room.jump(12)"); time.sleep(3); pg.screenshot(path=f'{OUT}/stop_12.png')
    b.close()
print('\n'.join(logs) or 'no page errors')
