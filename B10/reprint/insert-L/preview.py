from playwright.sync_api import sync_playwright
from pathlib import Path
here=Path(__file__).resolve().parent
with sync_playwright() as pw:
 path=next((Path.home()/'.cache/ms-playwright').glob('chromium_headless_shell-1232/*/chrome-headless-shell'))
 b=pw.chromium.launch(executable_path=str(path),args=['--enable-unsafe-swiftshader'])
 p=b.new_page(viewport={'width':1360,'height':845},device_scale_factor=1)
 err=[]
 p.on('pageerror',lambda e: (print(str(e)[:400]),err.append(str(e))))
 p.goto((here/'Fit05S2.html').as_uri())
 p.wait_for_function('window.ready',timeout=5000)
 def shot(name):
    p.wait_for_timeout(180)
    p.screenshot(path=str(here/(name+'.png')) if name=='Fit05S2' else '/tmp/05S2-'+name+'.png',full_page=True)
    assert p.evaluate('document.documentElement.scrollWidth <= window.innerWidth')
 shot('Fit05S2')
 for i in [1,2,0]:
    p.locator('[data-mode="%s"]'%i).click()
    if i:shot(str(i))
 p.locator('#limit').click()
 shot('stop')
 p.locator('#play').click()
 p.wait_for_timeout(980);p.locator('#play').click()
 shot('moving')
 p.locator('#progress').evaluate('(el)=>{el.value=1000;el.dispatchEvent(new Event("input"))}')
 p.set_viewport_size({'width':390,'height':820})
 shot('phone')
 p.locator('[data-mode="1"]').click()
 shot('phone1')
 p.locator('#play').click()
 p.wait_for_function("document.getElementById('progress').value === '1000' && document.getElementById('play').textContent.includes('Как вставить')",timeout=12000)
 assert p.locator('#status').text_content()=='Высота 160 мм'
 print('Animation replay verified')
 assert not err
 print('OK')
