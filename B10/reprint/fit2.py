"""Fit trial 00K. Keep mating parts from 00 and 00J."""
import make, numpy as np, cadquery as cq,trimesh as tm
from trimesh.collision import CollisionManager
out=make.dest/'fit2'
folder=out/'tests'
folder.mkdir(exist_ok=True,parents=True)
def source(k):
 return cq.Workplane(obj=cq.Shape.importBrep(str(next((make.root/'cache').glob(k+'_*.brep')))))
def mesh(w):
 v,f=w.val().tessellate(.012,.085)
 p=tm.Trimesh([i.toTuple() for i in v],f)
 assert p.is_volume
 return p
def save(name,w):
 assert w.val().isValid() and len(w.solids().vals())==1
 w.val().exportStep(str(out/(name+'.step')))
 p=mesh(w)
 p.apply_transform(np.diag([1,-1,-1,1]) if name[0]=='D' else tm.transformations.rotation_matrix(-np.pi/2,[0,1,0]))
 p.apply_translation(-p.bounds[0])
 p.export(folder/(name+'.stl'))
 print(name,p.extents)
def check(w,others):
 m=CollisionManager()
 for k,b in others.items():m.add_object(k,b)
 hit,names=m.in_collision_single(mesh(w),return_names=True)
 assert not hit,names
def cyl(z,h,r):
 return cq.Workplane('XY',origin=(90.2,-25.5,z)).circle(r).extrude(h)
d=cyl(-18.55,16.05,2.25).union(cyl(-2.85,2.2,3.43)).cut(cq.Workplane().box(2.48,7,2.37).translate((90.2,-25.5,-13.965)))
f=source('F').union(cq.Workplane('YZ',origin=(-19.35,29.5,26)).circle(3.85).extrude(38.3))
l=cq.Workplane('YZ',origin=(6,0,0)).rect(7.50,7.50).extrude(36).intersect(cq.Workplane('YZ',origin=(5,0,0)).circle(4.2).extrude(38))
check(d,{k:mesh(source(k)) for k in 'ACE'})
check(d,{k:tm.load_mesh(make.dest/'deep'/(k+'.stl')) for k in ['A','C','open']})
check(f,{'G':mesh(source('G')),'H':mesh(source('H').translate((0,29.5,26)))})
check(l.translate((-24,0,0)),{'K':mesh(source('K'))})
for n,w in [('D6_Trigger_pin',d),('F6_Foot_pin',f),('L6_Drive',l)]:save(n,w)
make.lay.root=out
make.produce('B10_00K_Fit2_PLA1',make.lay.row(128,'D6 D6 F6 L6',gap=17),guides=True,stop=True)
