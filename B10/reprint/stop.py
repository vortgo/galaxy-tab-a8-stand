"""Reversible test of a removable secondary stop, retaining B, C and both fastener designs."""
import make,sys,shutil
from pathlib import Path
import cadquery as cq,numpy as np,trimesh as tm
from trimesh.collision import CollisionManager
from trimesh.transformations import translation_matrix as T
root=make.root
out=make.dest/'stop'
folder=out/'tests'; folder.mkdir(parents=True,exist_ok=True)
sys.path.insert(0,str(root/'assembly00'))
from mechanics import parts,refine,split
exec((root/'assembly00'/'flex.py').read_text().split('\nn=0')[0])
def orig(k):return cq.Workplane(obj=cq.Shape.importBrep(str(next((root/'cache').glob(k+'_*.brep')))))
def slab(x0,x1,y0,y1,z0,z1,r):
 return cq.Workplane('XY',origin=((x0+x1)/2,(y0+y1)/2,z0)).rect(x1-x0,y1-y0).extrude(z1-z0).edges('|Z').fillet(r)
x,y=93.55,9.7
pad=slab(89,98.5,4.0,11.1,-12.6,-8.93,2.0)
abut=slab(95.90,98.5,6.1,10.95,-9.6,-3.6,.65)
hole=cq.Workplane('XY',origin=(x,y,-14)).circle(2.40).extrude(15)
pad=pad.union(slab(89,96,6,14,-12.6,-8.93,1.3))
def mod(w):return w.union(pad).union(abut).cut(hole)
a=mod(orig('A'))
assert len(a.solids().vals())==1 and a.val().isValid()
a.val().exportStep(str(out/'A2.step'))
def mesh(w):
 v,f=w.val().tessellate(.012,.085)
 m=tm.Trimesh([p.toTuple() for p in v],f)
 assert m.is_volume
 return m
am=mesh(a)
am.apply_translation([-84,0,7]);parts['A']=am
p=am.copy();p.apply_translation(-p.bounds[0]);p.export(folder/'A2_Guide.stl')
for k in 'DE':
 shutil.copyfile(next((root/'tests').glob(k+'_*stl')),folder/(k+'2_Stop.stl'))
delta=np.array([x-90.2,y+25.5,0])
parts['P']=parts['D'].copy().apply_translation(delta)
parts['Q']=parts['E'].copy().apply_translation(delta)
def mgr(names):
 o=CollisionManager()
 for k in names:o.add_object(k,parts[k])
 return o
def free(mgr,obj,shift=(0,0,0)):
 hit,pairs=mgr.in_collision_single(obj,T(shift),return_names=True)
 assert not hit,(pairs,shift)
log=[]
def note(s):print(s,flush=True);log.append(s)
blade=refine(parts['C'])
for end in (0,18):
 parts['B'].apply_translation([0,end,0])
 assert not mgr('ABCDEPQ').in_collision_internal(return_names=True)[0]
 M=mgr('ABCDE')
 for z in np.linspace(20,0,81):free(M,parts['P'],[0,0,z])
 M=mgr('ABCDEP')
 e=flex('E')
 for t in np.linspace(0,1,151):free(M,keeper('E',t,e),delta)
 M=mgr('ABDE')
 for t in np.linspace(0,1,121):free(M,bend(t,blade))
 parts['B'].apply_translation([0,-end,0])
 note(f'{end} mm: pin insertion, clip insertion, locked pose and unlocked opening clear')
M=mgr('ADE');M.add_object('C',bend(1,blade))
for t in np.linspace(0,18,181):free(M,parts['B'],[0,t,0])
M=mgr('P')
contact=next(t for t in np.linspace(0,1,401) if M.in_collision_single(bend(t,blade)))
at= bend(contact,blade)
overlap=85.45-(at.vertices[:,0].min()+84)
note(f'Nominal first stop contact at {3.65*contact:.3f} mm of 3.65 mm reference flexure, tooth overlap {overlap:.3f} mm')
assert overlap>2
for t in [0,contact]:
 M=CollisionManager();M.add_object('C',bend(t,blade))
 for pos in [1.8,16.2]:
  assert M.in_collision_single(parts['B'],T([0,pos,0]))
note('0..18 mm released slide clear, tooth obstructs both 1.8 mm departures with stop. Approximate kinematics only, not a load test.')
(out/'checks.txt').write_text('\n'.join(log)+'\n')
make.lay.root=out
make.produce('B10_00F_A2_Stop_PLA1',make.lay.row(128,'A2 D2 E2 E2',gap=16),guides=True,stop=True)
