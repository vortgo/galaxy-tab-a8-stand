import make,shutil
from qc10 import *
import travel10 as v
out=make.dest/'tall'
(out/'stl').mkdir(exist_ok=True,parents=True)
def meshof(w):
 assert w.val().isValid() and len(w.solids().vals())==1
 a,f=w.val().tessellate(.012,.085)
 p=tm.Trimesh([i.toTuple() for i in a],f)
 assert p.is_volume
 return p
if 'build' in sys.argv:
 rail=slab(-10.5,10.5,20,39,10,228,2.6).faces('>Z').edges().chamfer(1.)
 r=b.rack().rotate((0,39.5,0),(0,39.5,1),180).translate((0,-10,0))
 rack=r.intersect(box(-9,9,13,35,0,142)).union(r.translate((0,0,40)).intersect(box(-9,9,13,35,142,227)))
 rail=rail.union(rack).cut(cx(4.05,-13,13,29.5,26)).cut(box(-15,15,36.6,42,75.2,202.8))
 for j in range(120,241,4):
  rail=rail.cut(box(-11,-9.86,24,34 if j%20==0 or j==172 else 29,j-54.35,j-53.65))
 rail.val().exportStep(str(out/'02_Tall.step'))
 p=meshof(rail);p.export(out/'rail.stl')
 p.apply_transform(tm.transformations.rotation_matrix(math.pi/2,[0,1,0]));p.apply_translation(-p.bounds[0]);p.export(out/'stl/02_Tall.stl')
 shutil.copy(make.dest/'tight/stl/01_Tight.stl',out/'stl')
 make.lay.root=out
 make.produce('B10_01H_Tall_PLA1',make.lay.row(102,'01')+make.lay.row(216,'02'),foot=True)
orig=ts['02']
ts['02']=tm.load_mesh(out/'rail.stl')
ts['01']=tm.load_mesh(out/'stl/01_Tight.stl').apply_translation([-68,-88,0])
if 'test' in sys.argv:
 v.test('height','01 02 03 04',v.ids(5,16),(at(h,0,0,height_open=3.2) for h in np.linspace(120,240,601)))
 v.test('stops','02','07',[at(h) for h in (118,242)],True)
 v.test('locked','02',v.ids(5,36)|v.group('tablet'),(at(h,t,q) for q in [0,90] for t in range(0,46,5) for h in range(120 if not q else 148,241,4)))
 v.test('rotation','02',v.screen|v.ids(22,24),(at(h,t,q,key=3.4) for h in (172,200,240) for t in range(0,46,5) for q in range(0,91,2)))
