from playwright.sync_api import sync_playwright
from pathlib import Path
here=Path(__file__).resolve().parent
with sync_playwright() as pw:
 path=next((Path.home()/'.cache/ms-playwright').glob('chromium_headless_shell-1232/*/chrome-headless-shell'))
 b=pw.chromium.launch(executable_path=str(path),args=['--enable-unsafe-swiftshader'])
 p=b.new_page(viewport={'width':1360,'height':845},device_scale_factor=1)
 err=[]
 p.on('pageerror',lambda e: (print(str(e)[:400]),err.append(str(e))))
 p.goto((here/'Fit05B1.html').as_uri())
 p.wait_for_function('window.ready',timeout=5000)
 def shot(name):
    p.wait_for_timeout(180)
    p.screenshot(path=str(here/(name+'.png')) if name=='Fit05B1' else '/tmp/05B1-'+name+'.png',full_page=True)
    assert p.evaluate('document.documentElement.scrollWidth <= window.innerWidth')
 shot('Fit05B1')
 for i in [1,2,0]:
    p.locator('[data-mode="%s"]'%i).click()
    if i:shot(str(i))
 p.locator('#limit').click()
 assert p.locator('#estimate').text_content()=='1,20 мм'
 shot('empty')
 for v,out in [('.4','0,80'),('.8','0,40'),('1','0,20'),('.6','0,60')]:
    p.locator('[data-mm="%s"]'%str(float(v) if '.' in v else 1)).click()
    assert p.locator('#estimate').text_content()==out+' мм'
 p.locator('#play').click()
 p.wait_for_timeout(1200);p.locator('#play').click()
 shot('moving')
 p.locator('#play').click()
 p.wait_for_function("document.getElementById('progress').value === '1000' && document.getElementById('play').textContent.includes('Как вставить')",timeout=12000)
 assert p.locator('#status').text_content()=='В сборе'
 p.set_viewport_size({'width':390,'height':820})
 shot('phone')
 assert not err
 print('All checks passed')
