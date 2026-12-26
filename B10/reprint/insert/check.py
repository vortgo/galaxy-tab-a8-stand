from shoe05 import *
import sys
sys.path.insert(0,str(rep/'assembly'))
from manual import poses,mesh as parts
import qc10 as q
from trimesh.collision import CollisionManager
from trimesh.transformations import translation_matrix as T,rotation_matrix as R
shoe=tm.load_mesh(here/'assembled.stl')
clearance=1e-4
def frame(h,t=0):
 p=poses(0,h,t)
 return {k:np.linalg.inv(p['05'])@a for k,a in p.items()}
def manager(h,t=0,skip=()):
 g=CollisionManager()
 for k,a in frame(h,t).items():
  if k not in skip:g.add_object(k,parts[k],a)
 return g
def path():
 for y in np.linspace(20,0,81):yield T([0,y,12.65])
 for z in np.linspace(12.65,.01,129):yield T([0,0,z])
def check():
 print('B10 05S, 14 mm width, 3.10 mm body, insertion 12.00 mm. All distances in mm.')
 g=manager(160)
 for n,p in enumerate(path(),1):
  hit,j=g.in_collision_single(shoe,transform=p,return_names=True)
  assert not hit,(j,p)
 print('Rear approach and top insertion @160, all 37 components incl. 25L,',n,'poses clear up to 0.01 from seating.')
 shape=make()
 for k in ('05','09'):
  solid=q.shape(k)
  both=shape.intersect(solid)
  print('CAD with',k,'overlap volume',round(both.Volume(),6),'gap',round(shape.distance(solid),4))
  assert both.Volume()<1e-6
 g=manager(160,skip=['05'])
 print('Seated nearest part (except carriage)',g.min_distance_single(shoe,return_name=True))
 assert not g.in_collision_single(shoe)
 r=CollisionManager();r.add_object('02',parts['02'])
 for h in np.arange(120,172.01,.25):
  assert not r.in_collision_single(shoe,transform=T([0,0,h]))
 for h in (120,140,160,172,173.19,173.21,176):
  d=T([0,0,h])
  print('Centered at height',h, 'gap',round(r.min_distance_single(shoe,transform=d),4), 'collision',r.in_collision_single(shoe,transform=d))
 assert r.in_collision_single(shoe,transform=T([0,0,176]))
 for h in (120,140,160,172):
  for t in (0,15,30,45):
   p=frame(h,t)
   for k in g._objs:g.set_transform(k,p[k])
   assert not g.in_collision_single(shoe),(h,t)
 print('Position samples at 120/140/160/172 by 0/15/30/45 degrees, no unintended overlaps.')
 print('The shaft stays fully assembled. Nominal CAD geometry only. No play, friction, print errors or load in this path test.')
if __name__=='__main__':check()
