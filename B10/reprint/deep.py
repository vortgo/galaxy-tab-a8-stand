"""One-sided straight wall, original travel and socket."""
from pathlib import Path
import numpy as np,cadquery as cq,trimesh as tm,sys,make
from trimesh.collision import CollisionManager
from trimesh.transformations import translation_matrix as T
root=make.root
out=make.dest/'deep';folder=out/'tests'; folder.mkdir(parents=True,exist_ok=True)
sys.path.insert(0,str(root/'assembly00'))
from mechanics import parts,refine,split
exec((root/'assembly00'/'flex.py').read_text().split('\nn=0')[0])
yend=-10.5
wall=cq.Workplane('XY',origin=(92.305,(-18.1+yend)/2,-9.6)).rect(2.35,18.1+yend).extrude(6.6).edges('|Z and >Y').fillet(.8)
def constrained(t,m):
 v=m.vertices.copy()
 x,y,z=v.T
 L=34.9;u=(19.4+yend)/L
 h=u*u*(3-u)/2
 r=max(0,(6.35*t*h-.16)/(u**3-h*h))
 p=6.35*t+r*h
 def state(q):
  j=np.minimum(q,u)
  b=(p*q*q*(3-q)-r*j*j*(3*np.maximum(q,u)-j))/2
  slope=(p*q*(6-3*q)-r*j*(6*u-3*j))/(2*L)
  return b,slope
 q=np.clip((y+19.4)/L,0,1)
 b,slope=state(q)
 g=np.linspace(0,1,601)
 short=np.interp(q,g,np.cumsum(state(g)[1]**2)*L/1200)
 a=-np.arctan(slope)
 j=np.maximum(0,y-15.5)
 dx=x-6.2
 v[:,0]+=b+(np.cos(a)-1)*dx-np.sin(a)*j
 v[:,1]+=np.sin(a)*dx+(np.cos(a)-1)*j-short
 return tm.Trimesh(v,m.faces,process=False)
a=cq.Workplane(obj=cq.Shape.importBrep(str(next((root/'cache').glob('A_*.brep'))))).union(wall)
assert len(a.solids().vals())==1 and a.val().isValid()
a.val().exportStep(str(out/'A5_Guide.step'))
def mesh(s):
 v,f=s.val().tessellate(.012,.085)
 m=tm.Trimesh([p.toTuple() for p in v],f)
 assert m.is_volume
 m.apply_translation([-84,0,7]);return m

def old(k):return cq.Workplane(obj=cq.Shape.importBrep(str(next((root/'cache').glob(k+'_*.brep')))))
def rect(x0,x1,y0,y1,z0,z1):
 return cq.Workplane('XY',origin=((x0+x1)/2,(y0+y1)/2,z0)).rect(x1-x0,y1-y0).extrude(z1-z0)
slider=old('B')
for yc in (-2.5,15.5):
 slider=slider.cut(rect(79.05,87,yc-2.89,yc+2.89,-10,1))
spring=cq.importers.importStep(str(make.dest/'heel/C2_Heel.step'))
spring=spring.cut(rect(78,88.95,12,19,-9,0))
poly=[(79.85,13.63),(89.2,13.63),(89.2,17.57),(83.7,17.57),(79.85,15.72)]
spring=spring.union(cq.Workplane('XY',origin=(0,0,-8.15)).polyline(poly).close().extrude(5))
m=mesh(a)
for letter,w in [('A5_Guide',a),('B5_Slider',slider),('C5_Latch',spring)]:
 assert w.val().isValid() and len(w.solids().vals())==1
 w.val().exportStep(str(out/(letter+'.step')))
 p=mesh(w); parts[letter[0]]=p.copy()
 p.copy().apply_translation([84,0,-7]).export(out/(letter[0]+'.stl'))
 if letter.startswith('C'):p.apply_transform(np.diag([1,-1,-1,1]))
 p.apply_translation(-p.bounds[0]);p.export(folder/(letter+'.stl'))
mgr=CollisionManager();mgr.add_object('A5',m)
for pos in [1.8,16.2]:
 chk=CollisionManager();chk.add_object('C',parts['C']);assert chk.in_collision_single(parts['B'],T([0,pos,0]))
for pos in [0,18]:
 chk=CollisionManager()
 for k in 'ABCDE':chk.add_object(k,parts[k],T([0,pos if k=='B' else 0,0]))
 assert not chk.in_collision_internal()
for k in 'DE':assert not mgr.in_collision_single(parts[k])
for s in np.linspace(0,47,51):assert not mgr.in_collision_single(parts['B'],T([0,s,0]))
for k,blade in [('C',parts['C'])]:
 for z in np.linspace(0,14,24):assert not mgr.in_collision_single(blade,T([0,0,z]))
 b=refine(blade)
 for t in np.linspace(0,1,51):
  s=constrained(t,b)
  for pos in (0,18):
   hit,ids=mgr.in_collision_single(s,return_names=True)
   if hit:raise ValueError((k,t,ids))
   temp=CollisionManager();temp.add_object('B',parts['B'],T([0,pos,0]))
   assert not temp.in_collision_single(s),(t,pos)
 temp=CollisionManager();temp.add_object('open',s)
 for pos in np.linspace(0,18,91):assert not temp.in_collision_single(parts['B'],T([0,pos,0]))
 print(k,'ok',flush=True)
 if k=='C':s.apply_translation([84,0,-7]).export(out/'open.stl')
make.lay.root=out
make.produce('B10_00J_ABC5_PLA1', make.lay.row(128,'A5 B5 C5',gap=22),guides=True,stop=True)
