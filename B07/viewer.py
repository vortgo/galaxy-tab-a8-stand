"""Generate an offline model with both mesh sets, compressing identical pieces once."""
from pathlib import Path
import json
root=Path(__file__).parent.resolve()
read=lambda f:json.loads(f.read_text())
orig={r[0]:r for r in read(root.parent/'B06/geometry.json')}
current=read(root/'geometry.json')
models=[]
for row in current:
    v=orig.pop(row[0],None)
    if v==row:models.append([*row,2])
    else:
        if v:models.append([*v,0])
        models.append([*row,1])
models.extend([*row,0] for row in orig.values())
s=(root/'page.html').read_text()
(root/'B07.html').write_text(s.replace('/*parts*/[]',json.dumps(models)))
