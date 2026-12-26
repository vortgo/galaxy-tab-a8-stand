"""One-sided straight wall, original travel and socket."""
from pathlib import Path
import numpy as np,cadquery as cq,trimesh as tm,sys,make
from trimesh.collision import CollisionManager
from trimesh.transformations import translation_matrix as T
root=make.root
out=make.dest/'straight';folder=out/'tests'; folder.mkdir(parents=True,exist_ok=True)
sys.path.insert(0,str(root/'assembly00'))
from mechanics import parts,refine,split
exec((root/'assembly00'/'flex.py').read_text().split('\nn=0')[0])
yend=-6.0
wall=cq.Workplane('XY',origin=(92.455,(-18.1+yend)/2,-9.6)).rect(2.35,18.1+yend).extrude(6.6).edges('|Z and >Y').fillet(.8)
def constrained(t,m):
 v=m.vertices.copy()
 x,y,z=v.T
 L=34.9;u=(19.4+yend)/L
 h=u*u*(3-u)/2
 r=max(0,(3.65*t*h-.31)/(u**3-h*h))
 p=3.65*t+r*h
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
a.val().exportStep(str(out/'A4_Guide.step'))
def mesh(s):
 v,f=s.val().tessellate(.012,.085)
 m=tm.Trimesh([p.toTuple() for p in v],f)
 assert m.is_volume
 m.apply_translation([-84,0,7]);return m
m=mesh(a)
p=m.copy();p.apply_translation(-p.bounds[0]);p.export(folder/'A4_Guide.stl')
mgr=CollisionManager();mgr.add_object('A4',m)
for k in 'DE':assert not mgr.in_collision_single(parts[k])
for s in np.linspace(0,47,51):assert not mgr.in_collision_single(parts['B'],T([0,s,0]))
for k,blade in [('C',parts['C'])]+[(f'C{i}',mesh(cq.importers.importStep(str(make.dest/f'heel/C{i}_Heel.step')))) for i in [1,2]]:
 for z in np.linspace(0,14,24):assert not mgr.in_collision_single(blade,T([0,0,z]))
 b=refine(blade)
 for t in np.linspace(0,1,51):
  s=constrained(t,b)
  for pos in (0,18):
   hit,ids=mgr.in_collision_single(s,return_names=True)
   if hit:raise ValueError((k,t,ids))
   temp=CollisionManager();temp.add_object('B',parts['B'],T([0,pos,0]))
   if temp.in_collision_single(s):raise ValueError((k,t,'B'))
 temp=CollisionManager();temp.add_object('open',s)
 for pos in np.linspace(0,18,91):assert not temp.in_collision_single(parts['B'],T([0,pos,0]))
 print(k,'ok',flush=True)
 if k=='C':s.apply_translation([84,0,-7]).export(out/'open.stl')
make.lay.root=out
make.produce('B10_00I_A4_Straight_PLA1', make.lay.row(128,'A4'),guides=True,stop=True)
