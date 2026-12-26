from pathlib import Path
here=Path(__file__).parent
page=(here/'page.html').read_text()
for token,name in [('/*THREE*/','../tight/three.js'),('/*ORBIT*/','../tight/controls.js'),('/*PARTS*/{}','parts.json'),('/*MAIN*/','view.js')]:
 assert page.count(token)==1
 page=page.replace(token,(here/name).read_text())
(here/'Fit05B1.html').write_text(page)
