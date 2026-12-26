import make,shutil
from common10 import *
out=make.dest/'tight'
for sub in ['stl','tests']:(out/sub).mkdir(parents=True,exist_ok=True)
def source(n):return WP(obj=cq.Shape.importBrep(str(next(cache.glob(n+'_*.brep')))))
d=prev.pose(160,0,0)['fixed']
def floor(w):return rx(w,-8).translate(tuple(d[:3,3]))
g=.08
foot=slab(-68,68,-88,60,0,16,18).faces('>Z').edges().chamfer(3.2).faces('<Z').edges().chamfer(.85)
foot=foot.union(slab(-19,19,-18,18,14,34,6).faces('>Z').edges().chamfer(2.6))
foot=foot.cut(floor(slab(-10.5-g,10.5+g,20-g,39+g,9.7,66,2.6+g)))
foot=foot.cut(floor(cx(4.05,-22,22,29.5,26)))
rail=source('02')
for lift in [0,1,10,20,25]:
 a=foot.val().distance(floor(rail.translate((0,0,lift))).val())
 print(lift,a,flush=True)
 assert a>.075
def save(w,name):
 assert w.val().isValid() and len(w.solids().vals())==1
 v,f=w.val().tessellate(.012,.085)
 p=tm.Trimesh([i.toTuple() for i in v],f)
 assert p.is_volume
 p.apply_translation(-p.bounds[0]);p.export(out/(name+'.stl'))
foot.val().exportStep(str(out/'01_Tight.step'))
save(foot,'stl/01_Tight')
shutil.copy(root/'stl/02_Rack.stl',out/'stl')
save(foot.intersect(box(-19,19,-18,18,3,36)),'tests/T_Socket')
save(ry(rail.intersect(box(-15,15,0,60,0,48)),90),'tests/R_Post')
make.lay.root=out
make.produce('B10_00L_Joint_PLA1',make.lay.row(128,'T R',gap=20),foot=True)
make.produce('B10_01T_Base_PLA1',make.lay.layouts['01_Base'],foot=True)
