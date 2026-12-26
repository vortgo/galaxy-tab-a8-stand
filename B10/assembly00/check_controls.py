from pathlib import Path
from playwright.sync_api import sync_playwright
base=Path(__file__).parent.resolve()
shots=Path('/tmp/tab8-fit-qa')
with sync_playwright() as pw:
 exe=next((Path.home()/'.cache/ms-playwright').glob('chromium_headless_shell-1232/*/chrome-headless-shell'))
 b=pw.chromium.launch(executable_path=str(exe),args=['--enable-unsafe-swiftshader'])
 for web in (True,False):
  p=b.new_page(viewport={'width':1360,'height':865})
  errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
  if not web:p.add_init_script('const orig=HTMLCanvasElement.prototype.getContext;HTMLCanvasElement.prototype.getContext=function(name,...args){if(name==="webgl2")return null;return orig.call(this,name,...args)}')
  p.goto((base.parent/'B10_Fit.html').as_uri())
  p.wait_for_function('window.ready',timeout=6500)
  assert p.evaluate('!!gl')==web
  if web:
   p.evaluate('speed=15')
   p.click('#auto')
   p.wait_for_function('step===6 && !running && q===1',timeout=30000)
   p.screenshot(path=str(shots/'check6.png'))
   print('Auto playback reaches the last frame')
  else:
   p.click('#next')
   p.wait_for_timeout(225)
   assert p.evaluate('step===1 && q>0')
   print('Canvas rendering without GPU OK')
  assert not errors,errors
  p.close()
 b.close()
