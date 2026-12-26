from playwright.sync_api import sync_playwright
from pathlib import Path
src=Path('B10.html').read_text()
with sync_playwright() as pw:
    path=next((Path.home()/'.cache/ms-playwright').glob('chromium_headless_shell-1232/*/chrome-headless-shell'))
    b=pw.chromium.launch(executable_path=str(path),args=['--enable-unsafe-swiftshader'])
    p=b.new_page(viewport={'width':880,'height':520},device_scale_factor=1.35)
    ss=src.replace('if(v.tablet&&!vis','if(!include.includes(n))continue;if(v.tablet&&!vis').replace('gl.uniform3fv(u.center,center)','gl.uniform3fv(u.center,focus)').replace('let s=zoom*size;', 'let s=scale*px;').replace('async function start()', 'let focus=[0,0,0],include=[],scale=2;async function start()')
    p.set_content(ss)
    p.wait_for_function('window.ready')
    p.add_style_tag(content='article{height:100vh;width:100vw}aside,header,footer,.hint{display:none}')
    for file,h,t,yaw,pitch,scale,focus,inc,ex in [
       ('rack',160,0,-1.06,.22,4.65,[0,0,126],[2,5,13,14],0),
       ('gear',160,0,-1.38,.14,4.3,[0,-6,144],[2,5,11,13,14,18,22,23,24,25],0),
       ('bayonet',172,15,3.8,.22,3.7,[0,-22,175],[22,23,24,25],.55),
       ('link',172,0,3.28,.22,4.05,[69,-40,170],list(range(25,31))+[34,35,36],.30),
       ('dials',160,10,-2.14,.20,3.45,[58,-7,144],list(range(5,25)),.48),
       ('ready',172,15,-2.56,.225,1.52,[0,-15,139],list(range(1,37)),0)
       ]:
        p.evaluate("""([h,t,y,w,z,f,arr,e])=>{focus=f;scale=z;include=arr;yaw=y;pitch=w;$('e').value=e*100;$('h').value=h;$('t').value=t;draw()}""",[h,t,yaw,pitch,scale,focus,inc,ex])
        Path('fig').mkdir(exist_ok=True)
        p.screenshot(path='fig/'+file+'.jpg',type='jpeg',quality=92)
    b.close()
