from pathlib import Path
from playwright.sync_api import sync_playwright
from zipfile import ZipFile,ZIP_DEFLATED
import sys
root=Path(__file__).parent.resolve()
with sync_playwright() as pw:
    args={'executable_path':sys.argv[1]} if len(sys.argv)>1 else {}
    b=pw.chromium.launch(**args)
    p=b.new_page(viewport={'width':1140,'height':414})
    p.goto((root/'sample-view.html').as_uri())
    p.screenshot(path=root/'sample'/'motion.png')
    b.close()
with ZipFile(root/'B07_sample.zip','w',ZIP_DEFLATED) as z:
    for p in sorted((root/'sample').glob('*')):
        z.write(p,p.name)
with ZipFile(root/'B07_sample.zip') as z:
    assert z.testzip()==None and len(z.namelist())==8
