from pathlib import Path
import numpy as np,sys
here=Path(__file__).resolve().parent
rep=here.parent
root=rep.parent
sys.path.insert(0,str(rep/'assembly'))
from manual import poses,mesh as parts
import qc10 as q
import cadquery as cq,trimesh as tm
def frame(h,t=0):
 p=poses(0,h,t)
 return {k:np.linalg.inv(p['05'])@a for k,a in p.items()}
if __name__=='__main__':
 for k,a in frame(160).items():
  m=parts[k].copy().apply_transform(a)
  l,u=m.bounds
  if l[0]<14 and u[0]>8 and l[1]<40 and u[1]>18 and u[2]>-54 and l[2]<71:print(k,l.round(2),u.round(2))
 s=q.shape('05')
 for face in s.Faces():
  bb=face.BoundingBox()
  if bb.xmin>10.9 and bb.xmax<11.38 and face.Area()>10:
   print('face',face.geomType(),face.Area(),[round(z,3) for z in [bb.xmin,bb.xmax,bb.ymin,bb.ymax,bb.zmin,bb.zmax]])
 for y in [22.9,24,25,26,27,28,29,30,31,32,33,34,35,36]:
  line=cq.Edge.makeLine(cq.Vector(11.25,y,-60),cq.Vector(11.25,y,50))
  print(y,[(round(min(v.Z for v in x.Vertices()),3),round(max(v.Z for v in x.Vertices()),3)) for x in s.intersect(line).Edges()])
