from pathlib import Path
p=Path(__file__).parent
(p/'B02.html').write_text((p/'page.html').read_text().replace('/*parts*/[]',(p/'geometry.json').read_text()))
