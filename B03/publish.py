from pathlib import Path
root=Path(__file__).parent
(root/'B03.html').write_text((root/'page.html').read_text().replace('/*parts*/[]',(root/'geometry.json').read_text()))
