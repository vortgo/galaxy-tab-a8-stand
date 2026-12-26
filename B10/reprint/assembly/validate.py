import manual as a
from manual import *
import zipfile,xml.etree.ElementTree as ET
from scipy.spatial import cKDTree
sys.path.insert(0,str(rep/'finish'))
import inventory
# Use exact solids to distinguish a seated face from overlapping solids.
for left,right in [('05','06'),('25','25L')]:
 x=q.shape(left)
 y=q.shape(right) if right!='25L' else cq.importers.importStep(str(rep/'retrofit05/25L_Guide.step')).val()
 volume=x.intersect(y).Volume()
 print(left,right,'contact, intersection volume mm3',volume,flush=True)
 assert volume<1e-6
for k in mesh:
 name,job,src,*_=rows[k]
 with zipfile.ZipFile(rep/inventory.jobs[job]) as z:
  obj=next(n for n in z.namelist() if n.startswith('3D/Objects/'+src+'_'))
  verts=np.array([[float(v.get(c)) for c in 'xyz'] for v in ET.fromstring(z.read(obj)).find('.//{*}vertices')])
 opts={'03':'y-90','14':'y-90','25L':'x180'}
 opt=opts[k] if k in opts else next(val[2] for key,val in q.meta.items() if key.startswith(k+'_'))
 model=mesh[k].copy()
 for part in opt.split():model.apply_transform(rot(math.radians(float(part[1:])),np.eye(3)['xyz'.index(part[0])]))
 v=model.vertices
 assert np.max(np.abs(np.ptp(v,axis=0)-np.ptp(verts,axis=0)))<.02,(k,np.ptp(v,axis=0),np.ptp(verts,axis=0))
 gap=cKDTree(v-model.bounds.mean(0)).query(verts-(verts.min(0)+verts.max(0))/2)[0].max()
 print(k,src,'vertex deviation mm',round(float(gap),5))
 assert gap<.02,k
