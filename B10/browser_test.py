from playwright.sync_api import sync_playwright
from pathlib import Path
with sync_playwright() as pw:
    path=next((Path.home()/'.cache/ms-playwright').glob('chromium_headless_shell-1232/*/chrome-headless-shell'))
    b=pw.chromium.launch(executable_path=str(path),args=['--enable-unsafe-swiftshader'])
    p=b.new_page(viewport={'width':1270,'height':845},device_scale_factor=1)
    errors=[]
    p.on('pageerror',lambda e: errors.append(str(e)))
    p.goto(Path('B10.html').resolve().as_uri())
    p.wait_for_function('window.ready',timeout=14000)
    p.screenshot(path='assembly.png')
    p.click('#turn')
    assert p.locator('#turn').inner_text()=='Вернуть 0°'
    p.click('#reset')
    p.locator('#views button').nth(1).click()
    p.screenshot(path='rear.png')
    p.locator('#views button').nth(2).click()
    p.screenshot(path='transmission.png')
    p.click('#open')
    assert p.locator('#open').inner_text()=='Закрыть рамку'
    p.screenshot(path='open.png')
    p.select_option('#item','34')
    assert '03' in p.locator('#num').inner_text()
    assert p.locator('#item option').count()==37
    p.screenshot(path='exploded.png')
    p.click('#reset')
    print('WebGL',p.evaluate('gl.getError()'),'errors',errors)
    assert not errors
    b.close()
