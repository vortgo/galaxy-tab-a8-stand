from shoe05 import *
import sys
sys.path.insert(0,str(rep/'assembly'))
from manual import poses,mesh as parts
import qc10 as q
from trimesh.collision import CollisionManager
from trimesh.transformations import translation_matrix as T,rotation_matrix as R
shoe=tm.load_mesh(here/'assembled.stl')
def frame(h,t=0):
 p=poses(0,h,t)
 return {k:np.linalg.inv(p['05'])@a for k,a in p.items()}
def manager(h,t=0,skip=()):
 g=CollisionManager()
 for k,a in frame(h,t).items():
  if k not in skip:g.add_object(k,parts[k],a)
 return g
def path():
 for y in np.linspace(13,0,53):yield T([0,y,depth+.80])
 for z in np.linspace(depth+.80,.01,215):yield T([0,0,z])
def check():
 print('B10 05S2, width',W,'thickness',t,'depth',depth,'top projection',lip,'. Units mm.')
 assert shoe.is_volume and np.allclose(shoe.extents,[W,t+lip,depth+cap],atol=.002)
 assert abs(shoe.bounds[1,1]-44.73)<.0001
 for h in (120,124,128):
  g=manager(h)
  for n,p in enumerate(path(),1):
   hit,j=g.in_collision_single(shoe,transform=p,return_names=True)
   assert not hit,(j,p)
  print('Rear approach and top insertion @',h,'all 37 components incl. 25L,',n,'poses clear up to 0.01 from seating.')
 shape=make()
 for k in ('05','07','09'):
  solid=q.shape(k)
  both=shape.intersect(solid)
  print('CAD with',k,'overlap volume',round(both.Volume(),6),'gap',round(shape.distance(solid),4))
  assert both.Volume()<1e-6
  if k=='05':assert abs(shape.distance(solid))<1e-6
  else:assert shape.distance(solid)>1.4
 g=manager(160,skip=['05'])
 print('Seated nearest part (except carriage)',g.min_distance_single(shoe,return_name=True))
 assert not g.in_collision_single(shoe)
 r=CollisionManager();r.add_object('02',parts['02'])
 for h in np.arange(120,172.01,.25):
  assert not r.in_collision_single(shoe,transform=T([0,0,h]))
 for h in (120,140,160,172,173.19,173.21,176):
  d=T([0,0,h])
  print('Centered at height',h, 'gap',round(r.min_distance_single(shoe,transform=d),4), 'collision',r.in_collision_single(shoe,transform=d))
 assert r.in_collision_single(shoe,transform=T([0,0,173.21]))
 assert not r.in_collision_single(shoe,transform=T([0,0,173.19]))
 for h in range(120,173,4):
  for t1 in (0,15,30,45):
   p=frame(h,t1)
   for k in g._objs:g.set_transform(k,p[k])
   assert not g.in_collision_single(shoe),(h,t1)
 print('Position samples at 120..172 by 4, tilt 0/15/30/45 degrees, no unintended overlaps with insert.')
 print('The shaft stays fully assembled. Nominal CAD geometry only. No play, friction, print errors or load in this path test.')
if __name__=='__main__':check()
