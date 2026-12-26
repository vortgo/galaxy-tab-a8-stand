from pathlib import Path
import tempfile,zipfile
from playwright.sync_api import sync_playwright
with tempfile.TemporaryDirectory() as work, sync_playwright() as pw:
    with zipfile.ZipFile('B10_SM-X205_PLA.zip') as pkg:pkg.extractall(work)
    doc=Path(work)/'B10'/'Guide.html'
    path=next((Path.home()/'.cache/ms-playwright').glob('chromium_headless_shell-1232/*/chrome-headless-shell'))
    b=pw.chromium.launch(executable_path=str(path),args=['--enable-unsafe-swiftshader'])
    p=b.new_page(viewport={'width':1270,'height':845})
    p.set_default_timeout(12000)
    errors=[]
    p.on('pageerror',lambda e: errors.append(str(e)))
    p.goto(doc.as_uri())
    assert p.locator('img').count()==6 and p.evaluate('Array.from(document.images).every(i=>i.naturalWidth>0)')
    p.set_viewport_size({'width':390,'height':840})
    assert p.evaluate('document.documentElement.scrollWidth==390')
    p.set_viewport_size({'width':1270,'height':845})
    p.locator('a[href="B10_Fit.html"]').first.click()
    p.wait_for_function('window.ready')
    assert p.locator('#sequence button').count()==7 and p.locator('#tabs button').count()==4
    p.goto(doc.as_uri())
    p.locator('a[href="B10.html#34"]').first.click()
    p.wait_for_function('window.ready')
    print('Archive opened, link from guide to',p.locator('#item option:checked').inner_text(),p.locator('#num').inner_text())
    assert p.locator('#item').input_value()=='34'
    assert p.evaluate('gl.getError()')==0 and not errors
    b.close()
