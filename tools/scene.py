"""Export the checked CAD poses as a compact temporary input for Blender."""
import json
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'B11'))
from geometry import load, poses, q, a
out=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else ROOT/'B11/cache/render.json'
models=load()
for k in ('case','camera','display'):
    models[k]=q.ts[k]
data={'meshes':{},'poses':{}}
for k,m in models.items():
    data['meshes'][k]=dict(verts=m.vertices.round(5).tolist(),faces=m.faces.tolist(),
                           red=k in a.rows and 'T2' in a.rows[k][3])
for tag,h,t,angle in [('front',148,20,0),('back',172,10,0),('portrait',172,15,90),('gear',160,10,0)]:
    d=poses(h,t,angle)
    data['poses'][tag]={k:d[k].tolist() for k in models}
out.write_text(json.dumps(data,separators=(',',':')))
