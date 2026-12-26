"""Generate a side-by-side profile reference directly from B03 WebGL geometry."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import html,sys
p=Path(__file__).parent.resolve()
doc=(p/'B03.html').read_text()
css="""<style>body,html,main,article{margin:0;width:100%;height:100%;min-height:0;background:transparent;overflow:hidden}main{display:block}article{position:static}canvas{pointer-events:none}header,footer,.stageButtons,aside{display:none}</style>"""
doc=doc.replace('</style>','</style>'+css).replace('Math.min(w/165,h/235)','Math.min(w/120,h/153)').replace('view===3?137:149','view===3?127:149')
layout="""<!doctype html><meta charset="utf-8"><style>
* {box-sizing:border-box} body{margin:0;color:#282d2e;background:#f5f4f0;font:20px/1.35 system-ui}
main{width:100%;height:100vh;display:flex;align-items:stretch}
article{width:33.3333%;position:relative;display:grid;grid-template-rows:1fr 94px;align-items:center;text-align:center;background:radial-gradient(ellipse at 42% 38%,#fff,#e9e8e4)}
article+article{border-left:2px solid #d5d3d0}iframe{display:block;width:100%;height:100%;border:0}
b{font-size:28px;display:block;margin:0 0 4px;letter-spacing:-.7px}article:last-child b{color:#bc4f17}
p{margin:0 0 18px;font-size:19px;color:#545a5d}article:last-child{box-shadow:inset 0 -6px #eb782e}
</style><main>"""
for i,(deg,cap) in enumerate([(0,'Исходное положение'),(5,'На 11 мм ближе к центру'),(8,'На 18 мм ближе к центру')]):
    src=doc.replace('window.onresize=draw;sync();',f'window.onresize=draw;choose({i});')
    layout+='<article><iframe srcdoc="'+html.escape(src,quote=True)+'"></iframe><p><b>'+('Вертикально' if deg==0 else f'{deg}° назад')+'</b>'+cap+'</p></article>'
with sync_playwright() as pw:
    args={'executable_path':sys.argv[1]} if len(sys.argv)>1 else {}
    b=pw.chromium.launch(args=['--enable-unsafe-swiftshader'],**args)
    t=b.new_page(viewport={'width':1380,'height':614})
    t.set_content(layout+'</main>')
    assert len(t.frames)==4
    for f in t.frames[1:]:
        f.wait_for_function('document.querySelector("#msg").textContent.startsWith("Мышь")')
    t.screenshot(path=p/'profiles.png')
    b.close()
