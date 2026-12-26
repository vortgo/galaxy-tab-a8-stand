"""Generate an offline WebGL viewer. Mesh quantization is for display only."""
import numpy as np, trimesh as tm, gzip, base64,json
from pathlib import Path
r=Path(__file__).resolve().parents[1]
parts=json.loads((r/'cad/parts.json').read_text())
chunks=[]
for file in sorted((r/'preview/geometry').glob('*.stl')):
    name=file.stem
    m=tm.load_mesh(file)
    meta=parts.get(name,{'group':'frame','explode':[0,-134,0]})
    col=meta.get('color') or {'case':'#242b32','display':'#386579','camera':'#141c25'}[name]
    v=np.round(m.triangles.reshape((-1,3))*100).astype('<i2')
    buf=base64.b64encode(gzip.compress(v.tobytes(),5)).decode()
    chunks.append([name,meta['group'],meta['explode'],[n/255 for n in bytes.fromhex(col[1:])],buf])
(r/'B01.html').write_text((r/'cad/page.html').read_text().replace('/*parts*/[]',json.dumps(chunks)))
