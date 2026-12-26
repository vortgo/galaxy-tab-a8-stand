"""One scale, perpendicular view and identical projection for the two packages."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import html,sys
p=Path(__file__).parent.resolve()
doc=(p/'B08.html').read_text()
css="""<style>body,html,main,article{margin:0;width:100%;height:100%;min-height:0;background:transparent;overflow:hidden}main{display:block}article{position:static}canvas{pointer-events:none}header,footer,.stageButtons,aside{display:none}</style>"""
doc=doc.replace('</style>','</style>'+css).replace('Math.min(w/146,h/210)','Math.min(w/130,h/162)').replace('149:149','136:136').replace('Math.min(w/153,h/132)','Math.min(w/143,h/101)')
layout="""<!doctype html><meta charset="utf-8"><style>
* {box-sizing:border-box} body{margin:0;color:#282d2e;background:#f5f4f0;font:20px/1.35 system-ui}
main{width:100%;height:100vh;display:flex;align-items:stretch}
article{width:50%;position:relative;display:grid;grid-template-rows:1fr 94px;align-items:center;text-align:center;background:radial-gradient(ellipse at 42% 38%,#fff,#e9e8e4)}
article+article{border-left:2px solid #d5d3d0}iframe{display:block;width:100%;height:100%;border:0}
b{font-size:27px;display:block;margin:0 0 4px;letter-spacing:-.7px}article:last-child b{color:#bc4f17}
p{margin:0;padding:14px 0 20px;font-size:19px;color:#545a5d;background:#f5f4f0;position:relative}article:last-child p{box-shadow:inset 0 -6px #eb782e}
</style><main>"""

with sync_playwright() as pw:
    args={'executable_path':sys.argv[1]} if len(sys.argv)>1 else {}
    b=pw.chromium.launch(args=['--enable-unsafe-swiftshader'],**args)
    for pic,view,face,labels in [
        ('tilt',3,0,[('B07 · 30°','Исходный предел наклона'),('B08 · 45°','Ещё три положения с шагом 5°')]),
        ('front',4,1,[('B07 · угловые накладки','Заход на рамку 3,25 мм'),('B08 · боковые губки','Заход на рамку 2,5 мм')]),
        ('rear',4,0,[('B07 · крестовина','Две съёмные половины'),('B08 · направляющие','Подвижный захват и один замок')])]:
        srcs=layout
        for i,(name,cap) in enumerate(labels):
            src=doc.replace('window.onresize=draw;camera(3);',f'window.onresize=draw;variant={i};state.T={30+15*i};face={face};camera({view});')
            srcs+='<article><iframe srcdoc="'+html.escape(src,quote=True)+'"></iframe><p><b>'+name+'</b>'+cap+'</p></article>'
        t=b.new_page(viewport={'width':1180,'height':590 if view==3 else 520})
        t.set_content(srcs+'</main>')
        assert len(t.frames)==3
        for f in t.frames[1:]:
            f.wait_for_function('document.querySelector("#msg").textContent.startsWith("Мышь")')
        t.screenshot(path=p/(pic+'.png'))
        t.close()
    b.close()
