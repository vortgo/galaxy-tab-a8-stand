import os
"""Create the assembly preview from the offline viewer."""
from pathlib import Path
from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
    chrome = os.environ.get('CHROMIUM_PATH')
    if not chrome and not Path(pw.chromium.executable_path).exists():
        cached = sorted((Path.home()/'.cache/ms-playwright').glob('chromium_headless_shell-*/*/chrome-headless-shell'))
        chrome = str(cached[-1]) if cached else None
    browser = pw.chromium.launch(executable_path=chrome, args=['--enable-unsafe-swiftshader'])
    page = browser.new_page(viewport={'width': 1400, 'height': 850})
    page.goto((root/'B11/Assembly.html').as_uri())
    page.wait_for_function('window.manualReady')
    assert page.evaluate('canRender')
    page.evaluate('()=>{go(14);seek(.35);camera.zoom*=.78;camera.updateProjectionMatrix();paint()}')
    page.wait_for_timeout(300)
    page.screenshot(path=root/'docs/images/assembly.jpg', quality=94)
    browser.close()
