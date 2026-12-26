"""One scale, perpendicular view and identical projection for the two packages."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import html,sys
p=Path(__file__).parent.resolve()
doc=(p/'B07.html').read_text()
css="""<style>body,html,main,article{margin:0;width:100%;height:100%;min-height:0;background:transparent;overflow:hidden}main{display:block}article{position:static}canvas{pointer-events:none}header,footer,.stageButtons,aside{display:none}</style>"""
doc=doc.replace('</style>','</style>'+css).replace('Math.min(w,h)*zoom/112','Math.min(w/85,h/93)*zoom').replace('[-1.94,.18]', '[-Math.PI/2,0]').replace('origin[2]-10','origin[2]-4')
layout="""<!doctype html><meta charset="utf-8"><style>
* {box-sizing:border-box} body{margin:0;color:#282d2e;background:#f5f4f0;font:20px/1.35 system-ui}
main{width:100%;height:100vh;display:flex;align-items:stretch}
article{width:50%;position:relative;display:grid;grid-template-rows:1fr 94px;align-items:center;text-align:center;background:radial-gradient(ellipse at 42% 38%,#fff,#e9e8e4)}
article+article{border-left:2px solid #d5d3d0}iframe{display:block;width:100%;height:100%;border:0}
b{font-size:27px;display:block;margin:0 0 4px;letter-spacing:-.7px}article:last-child b{color:#bc4f17}
p{margin:0;padding:14px 0 20px;font-size:19px;color:#545a5d;background:#f5f4f0;position:relative}article:last-child p{box-shadow:inset 0 -6px #eb782e}
</style><main>"""
for i,(name,cap) in enumerate([('B06 · 96,5 мм','Отдельный зубчатый сектор'),('B07 · 83,5 мм','Зубья на корпусе шарнира')]):
    src=doc.replace('window.onresize=draw;camera(4);',f'window.onresize=draw;variant={i};camera(4);')
    layout+='<article><iframe srcdoc="'+html.escape(src,quote=True)+'"></iframe><p><b>'+name+'</b>'+cap+'</p></article>'
with sync_playwright() as pw:
    args={'executable_path':sys.argv[1]} if len(sys.argv)>1 else {}
    b=pw.chromium.launch(args=['--enable-unsafe-swiftshader'],**args)
    t=b.new_page(viewport={'width':1080,'height':544})
    t.set_content(layout+'</main>')
    assert len(t.frames)==3
    for f in t.frames[1:]:
        f.wait_for_function('document.querySelector("#msg").textContent.startsWith("Мышь")')
    t.screenshot(path=p/'mounts.png')

    for idx,tag in [(2,'gears'),(5,'exploded')]:
        src=doc.replace('window.onresize=draw;camera(4);',f'window.onresize=draw;camera({idx});').replace('Math.min(w/82,h/96)','Math.min(w/69,h/69)').replace('Math.min(w/(78+spread*54),h/(89+spread*20))','Math.min(w/117,h/66)')
        page=b.new_page(viewport={'width':1050,'height':660})
        page.set_content(src)
        page.wait_for_function('document.querySelector("#msg").textContent.startsWith("Мышь")')
        page.screenshot(path=p/(tag+'.png'))
    b.close()
