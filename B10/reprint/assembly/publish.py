from pathlib import Path
src=Path(__file__).resolve().parent
rep=src.parent
template=(src/'page.html').read_text()
for tag,file in [('CSS',src/'style.css'),('DATA',src/'kit.json'),('LESSONS',src/'lessons.js'),('APP',src/'app.js'),('THREE',rep/'tight/three.js'),('CONTROLS',rep/'tight/controls.js')]:
    key='/*'+tag+'*/'+('{}' if tag=='DATA' else '')
    assert template.count(key)==1
    template=template.replace(key,file.read_text())
(rep/'Assembly.html').write_text(template)
from zipfile import ZipFile, ZIP_DEFLATED
with ZipFile(rep/'B10_Assembly.zip','w',ZIP_DEFLATED) as z:
    for name in ['Assembly.html','Checklist.html','printed.csv']:
        z.write(rep/name,name)
with ZipFile(rep/'B10_Assembly.zip') as z:
    assert z.testzip() is None
