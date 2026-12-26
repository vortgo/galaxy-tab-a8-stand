"""Make a local, self-contained view of the two models in the 03G build."""
import base64, json, zipfile, xml.etree.ElementTree as ET
from pathlib import Path
import numpy as np
import trimesh
here=Path(__file__).resolve().parent
models=[]
with zipfile.ZipFile(here.parent/'economy/W4D15/B10_03G_Carriage_PLA1.3mf') as job:
    for key in ['05_Carriage','06_Cover']:
        root=ET.fromstring(job.read(next(n for n in job.namelist() if n.startswith('3D/Objects/'+key+'_'))))
        v=np.array([[float(p.get(k)) for k in 'xyz'] for p in root.find('.//{*}vertices')])
        f=np.array([[int(p.get(k)) for k in ['v1','v2','v3']] for p in root.find('.//{*}triangles')])
        orig=trimesh.load_mesh(here/'stl'/(key+'.stl'))
        m=trimesh.Trimesh(v,f)
        assert m.is_volume and len(m.faces)==len(orig.faces) and np.allclose(m.extents,orig.extents,atol=0.0001)
        from scipy.spatial import cKDTree
        delta=cKDTree(orig.vertices-orig.bounds.mean(0)).query(m.vertices-m.bounds.mean(0))[0].max()
        print(key, len(f), 'triangles, max deviation',delta)
        assert delta<0.0001
        models.append(base64.b64encode((v[f]-v.min(0)).astype('<f4').tobytes()).decode())
template=(here/'template.html').read_text()
for lib in ('three','controls'):
    template=template.replace('/*'+lib+'*/',(here.parent/'tight'/(lib+'.js')).read_text())
(here/'B10_05_06.html').write_text(template.replace('/*parts*/',json.dumps(models)))
