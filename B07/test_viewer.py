from playwright.sync_api import sync_playwright
from pathlib import Path
import sys,tempfile
snap=tempfile.TemporaryDirectory()
out=Path(sys.argv[2] if len(sys.argv)>2 else snap.name)
with sync_playwright() as pw:
 args={'executable_path':sys.argv[1]} if len(sys.argv)>1 else {}
 b=pw.chromium.launch(args=['--enable-unsafe-swiftshader'],**args)
 p=b.new_page(viewport={'width':1270,'height':845})
 errors=[];p.on('pageerror',lambda msg: errors.append(msg))
 p.goto(Path('B07.html').resolve().as_uri())
 p.wait_for_function('document.querySelector("#msg").textContent.startsWith("Мышь")')
 assert p.evaluate('view===4 && variant===1')
 for i in [0,1]:
  p.locator('#plates button').nth(i).click()
  print(p.locator('#stats').inner_text())
  p.screenshot(path=out/('demo07%d.png'%i))
 for i in range(6):
  p.locator('#view button').nth(i).click()
  assert i==p.evaluate('view')
  p.screenshot(path=out/('view07%d.png'%i))
 p.locator('#look button').first.click()
 p.locator('#sep').fill('0')
 p.locator('#sep').fill('100')
 p.locator('#look button').last.click()
 p.locator('#demo').click()
 p.wait_for_function('state.T>25 && playing')
 p.wait_for_function('state.T===0 && !playing')
 print('exploded test',p.evaluate('state'))
 p.locator('#reset').click()
 for idx in (0,1):
  t=p.evaluate('targets['+str(idx)+']')
  p.mouse.move(t['x'],t['y']);p.mouse.down();p.mouse.move(t['x'],t['y']-46,steps=6);p.mouse.up()
 print('drag',p.evaluate('state'))
 assert p.evaluate('state.H>160 && state.T>0')
 p.locator('#H').fill('120');p.locator('#T').fill('30')
 p.locator('#mode button').last.click()
 p.wait_for_function('state.Q==90 && state.K==0 && !playing')
 assert p.evaluate('state.H===172 && state.T===30')
 print('turn',p.evaluate('state'))
 p.locator('#plates button').first.click()
 p.locator('#mode button').first.click()
 p.wait_for_function('state.Q==0 && state.K==0 && !playing')
 p.locator('#reset').click()
 p.set_viewport_size({'width':390,'height':845});p.screenshot(path=out/'b07mobile.png')
 assert not errors,errors
 print('errors',errors)
 b.close()
