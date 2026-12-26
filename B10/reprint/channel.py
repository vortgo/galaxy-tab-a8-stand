"""One-sided flared wall, original travel and socket."""
from pathlib import Path
import numpy as np,cadquery as cq,trimesh as tm,sys,make
from trimesh.collision import CollisionManager
from trimesh.transformations import translation_matrix as T
root=make.root
out=make.dest/'channel';folder=out/'tests'; folder.mkdir(parents=True,exist_ok=True)
sys.path.insert(0,str(root/'assembly00'))
from mechanics import parts,refine,split
exec((root/'assembly00'/'flex.py').read_text().split('\nn=0')[0])
def edge(y):
 u=(y+19.4)/34.9
 return 90.95+.30+3.65*.5*u*u*(3-u)+.13*u
ys=np.linspace(-18.1,2.0,25)
loop=[(edge(y),y) for y in ys]+[(edge(y)+2.35,y) for y in ys[::-1]]
wall=cq.Workplane('XY',origin=(0,0,-9.6)).polyline(loop).close().extrude(6.6)
pad=cq.Workplane('XY',origin=(93.6,0.0,-12.6)).rect(5,5.4).extrude(3.67).edges('|Z').fillet(.6)
a=cq.Workplane(obj=cq.Shape.importBrep(str(next((root/'cache').glob('A_*.brep'))))).union(pad).union(wall)
assert len(a.solids().vals())==1 and a.val().isValid()
a.val().exportStep(str(out/'A3_Guide.step'))
def mesh(s):
 v,f=s.val().tessellate(.012,.085)
 m=tm.Trimesh([p.toTuple() for p in v],f)
 assert m.is_volume
 m.apply_translation([-84,0,7]);return m
m=mesh(a)
p=m.copy();p.apply_translation(-p.bounds[0]);p.export(folder/'A3_Guide.stl')
mgr=CollisionManager();mgr.add_object('A3',m)
for k in 'DE':assert not mgr.in_collision_single(parts[k])
for s in np.linspace(0,47,51):assert not mgr.in_collision_single(parts['B'],T([0,s,0]))
for k,blade in [('C',parts['C'])]+[(f'C{i}',mesh(cq.importers.importStep(str(make.dest/f'heel/C{i}_Heel.step')))) for i in [1,2]]:
 for z in np.linspace(0,14,24):assert not mgr.in_collision_single(blade,T([0,0,z]))
 b=refine(blade)
 for t in np.linspace(0,1,81):
  assert not mgr.in_collision_single(bend(t,b)),(k,t)
 print(k,'ok',flush=True)
print([(y,round(edge(y)-90.95,2)) for y in [-17,-12,0,2.0]])
make.lay.root=out
make.produce('B10_00H_A3_Channel_PLA1', make.lay.row(128,'A3'),guides=True,stop=True)
