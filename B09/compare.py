from pathlib import Path
from playwright.sync_api import sync_playwright
import html,sys
doc=Path('B09.html').read_text()
doc=doc.replace('</style>','''body,html,main,article{margin:0;width:100%;height:100%;min-height:0;background:transparent;overflow:hidden}main{display:block}article{position:static}canvas{pointer-events:none}header,footer,.stage,aside{display:none}</style>''').replace('Math.min(w/158,h/(133+44','Math.min(w/145,h/(104+44')
layout="""<!doctype html><meta charset="utf-8"><style>
* {box-sizing:border-box} body{margin:0;color:#282d2e;background:#f5f4f0;font:20px/1.35 system-ui}
main{width:100%;height:100vh;display:flex}
article{width:50%;display:grid;grid-template-rows:1fr 92px;align-items:center;text-align:center;background:radial-gradient(ellipse at 42% 38%,#fff,#e9e8e4)}
article+article{border-left:2px solid #d5d3d0}iframe{display:block;width:100%;height:100%;border:0}
b{font-size:25px;display:block;margin:0 0 4px;letter-spacing:-.7px}article:last-child b{color:#bc4f17}
p{margin:0;padding:14px 0 20px;font-size:17px;color:#545a5d;background:#f5f4f0}article:last-child p{box-shadow:inset 0 -6px #eb782e}
</style><main>"""
for i,(name,cap) in enumerate([('Четыре уголка','Заход на рамку по 2,45 мм'),('Рычаги и защёлка','Ход нижних опор 6 мм, верхних захватов 18 мм')]):
    src=doc.replace('window.onresize=draw;camera(1);',f'window.onresize=draw;camera({i});')
    layout+='<article><iframe srcdoc="'+html.escape(src,quote=True)+'"></iframe><p><b>'+name+'</b>'+cap+'</p></article>'
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=sys.argv[1],args=['--enable-unsafe-swiftshader'])
 t=b.new_page(viewport={'width':1180,'height':532})
 t.set_content(layout+'</main>')
 for f in t.frames[1:]:f.wait_for_function('document.querySelector("#msg").textContent.startsWith("Мышь")')
 t.screenshot(path='B09.png')
 b.close()
