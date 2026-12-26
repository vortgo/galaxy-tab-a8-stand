"""Fit trial with enlarged spring heels and unchanged tooth and beam."""
import sys,math
import make
from pathlib import Path
import numpy as np, cadquery as cq,trimesh as tm
from trimesh.collision import CollisionManager
from trimesh.transformations import translation_matrix as T
root=make.root
out=make.dest/'heel'
folder=out/'tests'; folder.mkdir(parents=True,exist_ok=True)
sys.path.insert(0,str(root/'assembly00'))
from mechanics import parts,refine,split
exec((root/'assembly00'/'flex.py').read_text().split('\nn=0')[0])
base=cq.Workplane(obj=cq.Shape.importBrep(str(next((root/'cache').glob('C_*.brep')))))
report=[]
for n,w,l in [(1,8.3,12.4),(2,8.4,12.5)]:
 heel=cq.Workplane('XY',origin=(90.2,-25.5,-8.75)).rect(w,l).extrude(5.6)
 heel=heel.cut(cq.Workplane('XY',origin=(90.2,-25.5,-10)).circle(2.45).extrude(9))
 shape=base.union(heel)
 for h in range(n):
  shape=shape.cut(cq.Workplane('XY',origin=(99.25,15.5+(h-(n-1)/2)*2.65,-22)).circle(.82).extrude(1.1))
 assert len(shape.solids().vals())==1 and shape.val().isValid()
 name='C'+str(n)+'_Heel'
 shape.val().exportStep(str(out/(name+'.step')))
 v,f=shape.val().tessellate(.012,.085)
 m=tm.Trimesh([p.toTuple() for p in v],f)
 assert m.is_volume
 p=m.copy();p.apply_transform(np.diag([1,-1,-1,1]));p.apply_translation(-p.bounds[0]);p.export(folder/(name+'.stl'))
 m.apply_translation([-84,0,7])
 def mgr(ids):
  o=CollisionManager()
  for k in ids:o.add_object(k,parts[k])
  return o
 o=mgr('AB')
 for z in np.linspace(20,0,51):assert not o.in_collision_single(m,T([0,0,z]))
 o.add_object('C',m)
 for z in np.linspace(20,0,51):assert not o.in_collision_single(parts['D'],T([0,0,z]))
 o=mgr('ABDE')
 flexed=refine(m)
 opened=bend(1,flexed)
 for pos in [0,18]:
  o.set_transform('B',T([0,pos,0]))
  for t in np.linspace(0,1,51):
   hit,ids=o.in_collision_single(bend(t,flexed),return_names=True)
   assert not hit,(pos,t,ids)
 for pos in np.linspace(0,18,91):
  o.set_transform('B',T([0,pos,0]))
  assert not o.in_collision_single(opened)
 for pos in (1.8,16.2):
  o.set_transform('B',T([0,pos,0]))
  assert o.in_collision_single(m)
 ang=math.asin(8.6/math.hypot(w,l))-math.atan(w/l)
 report.append(f'{name} {w}x{l}x5.6 mm. Insertion, pin, detents, approximate flex and 18 mm stroke OK. Centred heel on width alone: {math.degrees(ang):.3f} deg, {41*math.sin(ang):.3f} mm lateral. Geometry only.')
 print(report[-1],flush=True)
(out/'checks.txt').write_text('\n'.join(report)+'\n')
make.lay.root=out
make.produce('B10_00G_C1_C2_PLA1',make.lay.row(128,'C1 C2',gap=28),guides=True)
