"""B10 lateral fit 05B1. Millimetres in the frame of carriage 05."""
from measure import *
from trimesh.collision import CollisionManager
from trimesh.transformations import translation_matrix as T
import json,base64
from collections import defaultdict

t=.60
wide=8
bottom=-35.
top=7.
rear=31.5
wall=11.10
rail=10.50
center=-t/2
def shape(thick):
 # Sized for the continuous bearing land. Right wall, smooth side of post.
 y1=rear-wide; y2=rear
 profile=[(y1,bottom+.7),(y1+.7,bottom),(y2-.7,bottom),(y2,bottom+.7),(y2,top),(y1,top)]
 return cq.Workplane('YZ',origin=(wall-thick,0,0)).polyline(profile).close().extrude(thick).val()
def mesh(s):
 v,f=s.tessellate(.012,.085)
 m=tm.Trimesh([i.toTuple() for i in v],f)
 assert m.is_volume
 return m
def section(m):
 # CAD mesh section, horizontal plane in the frame of part 05.
 lines=tm.intersections.mesh_plane(m,[0,0,1],[0,0,-15.217])
 adj=defaultdict(list)
 for seg in lines:
  a,b=[tuple(round(float(c),4) for c in p[:2]) for p in seg]
  if a==b:continue
  adj[a].append(b);adj[b].append(a)
 assert all(len(e)==2 for e in adj.values()),[i for i in adj.items() if len(i[1])!=2][:4]
 out=''
 while adj:
  now=begin=next(iter(adj));prev=None
  out+='M'
  while True:
   out+=f'{now[0]:.4f},{now[1]:.4f} '
   a,b=adj.pop(now);prev,now=now,(a if a!=prev else b)
   if now==begin:break
  out+='Z'
 return out
M=frame(160)
old=tm.load_mesh(rep/'insert-L/assembled.stl')
def verify():
 slide=q.shape('05')
 post=cq.importers.importStep(str(rep/'mid/02_Mid.step')).val()
 s=shape(t); assert s.isValid() and len(s.Solids())==1
 print('B10, 05B1 flat right shim. Width 8, length 42, thickness .60. Millimetres.')
 for side in (-1,1):
  for part,x in ((slide,side*wall),(post,side*rail)):
   faces=[f for f in part.Faces() if abs(f.BoundingBox().xmin-x)<.00001 and abs(f.BoundingBox().xmax-x)<.00001]
   f=max(faces,key=lambda f:f.Area())
   print('carriage' if part==slide else 'rail', 'flat at x',round(f.Center().x,3),'surface',round(f.Area(),2))
 print('CAD side clearance 22.20 - 21.00 = 1.20 total before insert')
 assert slide.intersect(s).Volume()<1.e-6
 assert slide.distance(s)<1e-6
 wallFace=max((f for f in slide.Faces() if abs(f.BoundingBox().xmin-wall)<1e-5 and abs(f.BoundingBox().xmax-wall)<1e-5),key=lambda f:f.Area())
 bearing=max((f for f in s.Faces() if abs(f.BoundingBox().xmin-wall)<1e-5 and abs(f.BoundingBox().xmax-wall)<1e-5),key=lambda f:f.Area())
 land=wallFace.intersect(bearing).Area()
 print('Continuous contact area',round(land,4),'of',round(bearing.Area(),4))
 assert abs(land-bearing.Area())<.001
 g=CollisionManager()
 for k,a in M.items():
  if k not in ('02','05'):g.add_object(k,parts[k],a)
 g.add_object('05S2',old)
 r=CollisionManager();r.add_object('02',parts['02'])
 shoe=mesh(s)
 print('Nearest neighbour except contact surfaces',g.min_distance_single(shoe,return_name=True))
 # Slide test along the bearing surface with a .02 mm allowance from the wall.
 for tx in (.4,.6,.8,1.):
  block=mesh(shape(tx));clear=(1.2-tx)/2
  for h in range(120,173,4):
   for tilt in (0,15,30,45):
    p=frame(h,tilt)
    for k in g._objs:
     if k!='05S2':g.set_transform(k,p[k])
    assert not g.in_collision_single(block),(tx,h,tilt)
  for h in np.arange(120,172.01,.5):
   dist=r.min_distance_single(block,transform=T([tx/2,0,h]))
   assert abs(dist-clear)<.0001,(tx,h,dist)
  print('Thickness',tx,'distance to laterally centred post',round(clear,3),'each side, height samples 120..172.')
  d=CollisionManager()
  for k,a in M.items():d.add_object(k,parts[k],T([-tx/2,0,0])@a if k=='02' else a)
  d.add_object('05S2',old)
  mind=100
  for inc in np.arange(0,68.01,.5):
   tr=T([-.02,0,inc])
   hit,names=d.in_collision_single(block,transform=tr,return_names=True)
   assert not hit,(inc,names)
   mind=min(mind,d.min_distance_single(block,transform=tr))
  print('Entry from above at 160, 37 assembly components plus 05S2, 137 positions with 0.02 offset. Minimum distance',round(mind,4))
 print('Checks refer only to insert clearance. Post laterally centred in remaining space. No tolerances, glue, deformation or device load assumed.')
def export():
 s=shape(t)
 s.exportStep(str(here/'05B1_Side.step'))
 blade=mesh(s)
 m=blade.copy()
 m.apply_transform(tm.transformations.rotation_matrix(np.pi/2,[0,1,0]))
 m.apply_translation(-m.bounds[0]);m.export(here/'05B1_Side.stl')
 assert np.allclose(m.extents,[42,8,.6])
 ms={k:parts[k].copy().apply_transform(M[k]) for k in ('05','02','07','08','09','10','13','14')}
 ms['05S2']=old;ms['05B1']=blade
 def pack(a):return base64.b64encode(a.tobytes()).decode()
 data={}
 for k,m in ms.items():
  assert len(m.vertices)<65535
  data[k]=[pack(np.round(m.vertices*1000).astype('<i4')),pack(m.faces.astype('<u2'))]
  if k in ('05','02','05S2','05B1'):data[k].append(section(m))
 (here/'parts.json').write_text(json.dumps(data))
if __name__=='__main__':
 verify()
 export()
