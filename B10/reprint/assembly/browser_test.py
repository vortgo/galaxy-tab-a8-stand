from pathlib import Path
import sys
from playwright.sync_api import sync_playwright
base=Path(__file__).resolve().parent
url=(base.parent/'Assembly.html').as_uri()
out=Path('/tmp/b10verify')
out.mkdir(exist_ok=True)
with sync_playwright() as pw:
 path=next((Path.home()/'.cache/ms-playwright').glob('chromium_headless_shell-1232/*/chrome-headless-shell'))
 b=pw.chromium.launch(executable_path=str(path),args=['--enable-unsafe-swiftshader'])
 p=b.new_page(viewport={'width':1400,'height':860},device_scale_factor=1)
 err=[]
 p.on('pageerror',lambda e: (err.append(str(e)),print('ERR',e,flush=True)))
 p.on('console',lambda msg:print(msg.type,msg.text[:160],flush=True) if msg.type in ('error','warning') else None)
 p.goto(url)
 p.wait_for_function('window.manualReady',timeout=7000)
 assert p.evaluate('canRender')
 def snap(n,label='',scene=False):
    p.evaluate('n=>{go(n);paint()}',n)
    p.wait_for_timeout(85)
    if scene:
        p.locator('#viewer').screenshot(path=out/(label+str(n)+'.png'))
    else:p.screenshot(path=out/(label+str(n)+'.png'))
    print(n,flush=True)
 if 'quick' in sys.argv:
    for i in [0,4,34,40]:snap(i)
 if 'all' in sys.argv:
    p.set_viewport_size({'width':1240,'height':760})
    for i in range(45):
        snap(i,'v',True)
        p.evaluate('()=>{seek(1);paint()}')
        assert p.evaluate('()=>{const im=renderer.getContext();return im.getError()===0}')
 if 'mobile' in sys.argv or 'quick' in sys.argv:
    p.set_viewport_size({'width':390,'height':844})
    for n in [0,2,27,40]:snap(n,'m')
 assert not err,err
 b.close()
