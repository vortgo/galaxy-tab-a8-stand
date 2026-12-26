from pathlib import Path
from playwright.sync_api import sync_playwright
base=Path(__file__).parent.resolve()
shots=Path('/tmp/tab8-fit-qa')
shots.mkdir(exist_ok=True)
with sync_playwright() as pw:
 exe=next((Path.home()/'.cache/ms-playwright').glob('chromium_headless_shell-1232/*/chrome-headless-shell'))
 b=pw.chromium.launch(executable_path=str(exe),args=['--enable-unsafe-swiftshader'])
 p=b.new_page(viewport={'width':1360,'height':865})
 errors=[]
 def err(e):print('PAGE ERROR',e,flush=True);errors.append(e)
 p.on('pageerror',err)
 p.on('console',lambda msg:print(msg.text) if msg.type=='error' else None)
 p.set_default_timeout(10000)
 p.goto((base.parent/'B10_Fit.html').as_uri())
 p.wait_for_function('window.ready')
 def shot(name):p.screenshot(path=str(shots/(name+'.png')))
 shot('start')
 p.click('#next')
 p.wait_for_timeout(250)
 assert p.evaluate('running&&q>0&&step===1')
 p.click('#play')
 assert not p.evaluate('running')
 for a,N in enumerate([7,4,4,2]):
  p.locator('#tabs button').nth(a).click()
  assert p.evaluate('tab')==a
  for i in range(N):
   p.locator('#sequence button').nth(i).click()
   p.evaluate('''duration=>{const el=$('range');el.value=duration;el.dispatchEvent(new Event('input'))}''',[0,350,400,410,950,476,278][i])
   assert p.evaluate('step')==i
   shot('g%d_%d'%(a,i))
 p.locator('#tabs button').nth(0).click()
 p.click('#mapOpen');assert p.locator('#map img').evaluate('e=>e.naturalWidth===1440');p.click('#closeMap')
 p.set_viewport_size({'width':390,'height':844});shot('phone')
 p.locator('#sequence button').nth(5).click();p.evaluate('stop();q=.42;render()');p.evaluate('window.scrollTo(0,0)');shot('phone5')
 p.click('#ghost');shot('ghost')
 p.set_viewport_size({'width':1280,'height':720});shot('small')
 p.click('#home');p.click('#labels');p.mouse.move(350,240);p.mouse.down();p.mouse.move(467,302,steps=6);p.mouse.up()
 assert p.evaluate('az!==0&&!namesOn')
 p.click('#home');p.click('#labels');assert p.evaluate('az===0&&namesOn')
 assert not errors,errors
 print('webgl',p.evaluate('!!gl && gl.getError()===0'),'tested 17 views, 2 sizes + mobile; no page errors.')
 b.close()
