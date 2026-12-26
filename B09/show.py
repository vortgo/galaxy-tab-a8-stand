from playwright.sync_api import sync_playwright
from pathlib import Path
import sys
doc=Path('B09.html').resolve()
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=sys.argv[1],args=['--enable-unsafe-swiftshader'])
 p=b.new_page(viewport={'width':1270,'height':845})
 errors=[];p.on('pageerror',lambda msg:errors.append(str(msg)))
 p.on('console',lambda msg:print(msg.text,flush=True) if msg.type=='error' else None)
 p.set_default_timeout(14500)
 p.goto(doc.as_uri())
 p.wait_for_function('document.querySelector("#msg").textContent.startsWith("Мышь")')
 p.screenshot(path='/tmp/demo09.png')
 for i in [3,0,2,1]:
  p.locator('#view button').nth(i).click()
  assert i==p.evaluate('view')
 p.locator('#S').fill('59')
 assert p.locator('#Q').is_disabled()
 p.locator('#S').fill('100')
 p.locator('#T').fill('45')
 p.locator('#Q').fill('90')
 print(p.locator('#load').text_content(),p.locator('#lock').text_content(),flush=True)
 assert p.locator('#load').text_content()=='0,00 Н'
 p.locator('#reset').click()
 for angle in [0,45]:
  p.locator('#T').fill(str(angle))
  print(angle,p.locator('#load').text_content(),flush=True)
 p.locator('#reset').click()
 p.locator('#demo').click()
 p.wait_for_function('S>57 && S<100 && playing')
 p.wait_for_function('S===100 && Q===90 && !playing')
 print('Animation completed',errors,flush=True)
 assert not errors
 p.set_viewport_size({'width':390,'height':844});p.screenshot(path='/tmp/mobile09.png')
 b.close()
