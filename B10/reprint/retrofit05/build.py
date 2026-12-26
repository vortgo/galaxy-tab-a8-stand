"""Reversible side guide for the original 05G bridge. CAD check only."""
from pathlib import Path
import math,sys,ast,importlib.util
import numpy as np, cadquery as cq,trimesh as tm
from trimesh.collision import CollisionManager
from trimesh.transformations import translation_matrix as T,rotation_matrix as R
out=Path(__file__).resolve().parent
rep=out.parent
root=rep.parent
sys.path.insert(0,str(root))
import qc10 as qc
spec=importlib.util.spec_from_file_location('fit_samples',root/'assembly00/mechanics.py')
fit=importlib.util.module_from_spec(spec)
spec.loader.exec_module(fit)
refine=fit.refine
def orig(n):
 return cq.Workplane(obj=qc.shape(str(n)))
def slab(x0,x1,y0,y1,z0,z1):
 return cq.Workplane('XY',origin=((x0+x1)/2,(y0+y1)/2,z0)).rect(x1-x0,y1-y0).extrude(z1-z0)
def pin(r,lo,hi):
 return cq.Workplane('XY',origin=(90.2,-25.5,lo)).circle(r).extrude(hi-lo)
def mesh(w):
 assert w.val().isValid() and len(w.solids().vals())==1
 v,f=w.val().tessellate(.012,.085)
 t=tm.Trimesh([i.toTuple() for i in v],f)
 assert t.is_volume
 return t
def export(n,w,axis,deg):
 t=mesh(w)
 w.val().exportStep(str(out/(n+'.step')))
 t.apply_transform(R(math.radians(deg),axis))
 t.apply_translation(-t.bounds[0])
 t.export(out/'stl'/(n+'.stl'))
 assert tm.load_mesh(out/'stl'/(n+'.stl')).is_volume
 print(n,'volume ml',round(t.volume/1000,3),'extents',t.extents.round(3))
def check(M,m,v=(0,0,0),expect=False):
 hit,names=M.in_collision_single(m,T(v),return_names=True)
 assert hit==expect,(names,v,expect)
def group(**mm):
 g=CollisionManager()
 for n,v in mm.items():g.add_object(n,v)
 return g
def bendmodel():
 # Same approximate beam law as the 00J bench trial. Do not execute its build steps.
 node=next(p for p in ast.parse((rep/'deep.py').read_text()).body if isinstance(p,ast.FunctionDef) and p.name=='constrained')
 env={'tm':tm,'np':np,'yend':-10.5}
 exec(compile(ast.Module(body=[node],type_ignores=[]),'deep.py','exec'),env)
 return env['constrained']
# The saddle slides in from the outer right edge, then the new pin passes
# through the 05G socket and the saddle. The existing cotter moves 3 mm back.
back=slab(85.7,99.55,-31.6,-10.5,-15.60,-12.85).cut(pin(2.45,-17,-12))
side=slab(96.70,99.55,-31.6,-10.5,-15.60,-6.0)
lip=slab(91.13,99.55,-17.25,-10.5,-8.68,-3).edges('|Z and <X and >Y').fillet(.8)
shoe=back.union(side).union(lip)
shaft=pin(2.25,-21.55,-2.5).union(pin(3.43,-2.85,-.65)).cut(slab(88.96,91.44,-29,-22,-18.15,-15.78))
top=orig(26)
for yy in (-2.5,15.5):top=top.cut(slab(79.05,87,yy-2.89,yy+2.89,-10,1))
leaf=cq.importers.importStep(str(rep/'deep/C5_Latch.step'))
if __name__=='__main__':
 (out/'stl').mkdir(exist_ok=True)
 base=qc.ts['25']; shoe_m=mesh(shoe); pin_m=mesh(shaft)
 key=qc.ts['36'].copy().apply_translation([0,0,-3])
 print('Side guide, pin, keeper seated | checking')
 fixed=group(bridge=base,shoe=shoe_m,pin=pin_m,key=key)
 hit,names=fixed.in_collision_internal(return_names=True)
 assert not hit,names
 for x in np.linspace(20,0,81):check(group(bridge=base),shoe_m,(x,0,0))
 print('Side insertion clear at 81 samples')
 sh=group(shoe=shoe_m)
 for s in np.linspace(-16,0,65):check(sh,key,(0,s,0))
 print('Cotter clear of bracket, 65 samples. Spring compression inside pin not simulated.')
 bending=bendmodel()
 for desc,rail,spring,travel in [('05G',qc.ts['26'],qc.ts['34'],3.65),('B5+C5',mesh(top),mesh(leaf),6.35)]:
  print('Pair',desc,flush=True)
  hardware=group(bridge=base,shoe=shoe_m,lock=pin_m,cotter=key)
  empty=group(bridge=base,shoe=shoe_m,rail=rail)
  seated=group(bridge=base,shoe=shoe_m,rail=rail,leaf=spring)
  for z in np.linspace(25,0,101):
   check(empty,spring,(0,0,z))
   check(seated,pin_m,(0,0,z))
  for d in np.linspace(0,63,127):check(hardware,rail,(0,d,0))
  print('Spring, shaft and upper rail installation pass',flush=True)
  slider=group(rail=rail)
  for y in (0,18,1.8,16.2):
   slider.set_transform('rail',T([0,y,0]));check(slider,spring,expect=y in (1.8,16.2))
  print('Rigid latch obstructs unwanted travel at 1.8 and 16.2, free at 0 and 18')
  ref=refine(spring.copy().apply_translation([-84,0,7]))
  for i,t in enumerate(np.linspace(0,1,71)):
   bent=bending(t*travel/6.35,ref).apply_translation([84,0,-7])
   check(hardware,bent)
   for y in [0,18]:
    slider.set_transform('rail',T([0,y,0])); check(slider,bent)
  for y in np.linspace(0,18,181):
   slider.set_transform('rail',T([0,y,0]));check(slider,bent)
  print('Approximate flexion 71 poses at each detent, released stroke 181 poses clear',flush=True)
  others={k:qc.ts[k] for k in ('27','28','29','30','31','32','33','case','display','camera')}
  both=group(**others)
  for op in np.linspace(0,1,101):
   p=qc.at(op=op)
   for k in others:both.set_transform(k,np.linalg.inv(p['25'])@p[k])
   for part in [shoe_m,pin_m,key,bent]:check(both,part)
  print('Clear of other holder parts, levers and tablet envelope over 101 samples')
 print('Nominal geometry only. Play, strength, wear, print errors and the actual release force are not covered.')
 export('25R_Stop',shoe,[1,0,0],-90)
 export('35R_Pin',shaft,[1,0,0],180)
 export('26B5_Upper',top,[0,0,1],45)
 export('34C5_Latch',leaf,[1,0,0],180)
