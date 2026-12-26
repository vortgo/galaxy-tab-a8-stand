import os
from pathlib import Path
from playwright.sync_api import sync_playwright
base=Path(__file__).resolve().parent
url=(base/'Assembly.html').as_uri()
out=Path('/tmp/b11verify')
out.mkdir(exist_ok=True)
with sync_playwright() as pw:
 chrome = os.environ.get('CHROMIUM_PATH')
 if not chrome and not Path(pw.chromium.executable_path).exists():
     cached = sorted((Path.home()/'.cache/ms-playwright').glob('chromium_headless_shell-*/*/chrome-headless-shell'))
     chrome = str(cached[-1]) if cached else None
 b=pw.chromium.launch(executable_path=chrome, args=['--enable-unsafe-swiftshader'])
 p=b.new_page(viewport={'width':1330,'height':750})
 p.set_default_timeout(6500)
 err=[]
 p.on('pageerror',lambda e: (err.append(str(e)),print('ERR',e,flush=True)))
 p.goto(url)
 p.wait_for_function('window.manualReady')
 ev=p.evaluate
 def click(s):p.locator(s).first.click()
 assert ev('canRender && steps.length===44 && Object.keys(parts).length===37')
 click('#next')
 assert ev('index===1')
 click('#next')
 assert ev('index===2 && done.size===1')
 p.screenshot(path=out/'slide.png')
 click('#mark')
 p.reload()
 p.wait_for_function('window.manualReady')
 assert ev('index===2&&done.size===2')
 click('#mark'); click('#home');click('#next')
 assert ev('index===2&&done.size===1')
 click('#speed');click('#play')
 p.wait_for_function('phase>0.08')
 click('#play')
 assert ev('!playing&&phase>0')
 click('#before'); assert ev('phase===0')
 click('#after');assert ev('phase===1')
 click('#part');assert ev('view==="part"&&active().length===1')
 click('#ray');assert ev('view==="ray"&&objs["02"].material.transparent')
 click('#zone');click('#expand')
 assert ev("document.body.classList.contains('wide')")
 p.keyboard.press('Escape')
 click('#plus');assert ev('camera.zoom>1')
 click('#minus');click('#full');click('#reset')
 click('#help');p.keyboard.press('Escape')
 p.keyboard.press('ArrowRight');assert ev('index===3')
 p.keyboard.press('ArrowLeft');assert ev('index===2')
 click('[data-ch="6"]');click('[data-go="39"]')
 assert ev('index===39')
 click('#play')
 p.wait_for_function('!playing && phase===1',timeout=11500)
 print('Desktop navigation, play/pause, slider, camera, keyboard, progress and reload OK',flush=True)
 for width,height in [(390,844),(1280,720)]:
  p.set_viewport_size({'width':width,'height':height})
  p.wait_for_timeout(160)
  if width==390:
   click('#menu');click('[data-ch="1"]');click('[data-go="6"]')
   assert ev('index===6')
  for i in range(45):
   status=ev('''n=>{
    go(n)
    const panel=document.querySelector('#panel')
    const noOverflow=document.body.scrollWidth<=innerWidth+1&&panel.scrollWidth<=panel.offsetWidth+1
    const next=$('next').getBoundingClientRect()
    const seen=next.bottom<=innerHeight+1&&next.top>=0
    if(!intro()){
      for(const f of [0,.5,1]){
        phase=f;paint()
        if(!active().every(k=>objs[k].matrix.elements.every(Number.isFinite)))return ['matrix']
      }
    }
    return [noOverflow,seen,renderer.getContext().getError()]
   }''',i)
   assert status==[True,True,0],(width,i,status)
  print(width,'px, 44 steps, controls visible, before/mid/after renders OK',flush=True)
 ev('go(43)')
 click('#after');click('#next');click('#next')
 assert ev('index===0 && done.has(44) && done.has(43)')
 assert not err,err
 b.close()
