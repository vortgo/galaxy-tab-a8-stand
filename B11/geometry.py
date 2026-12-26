"""B11. Build from the as-printed, long-post B10, never from the short nominal assembly."""
from pathlib import Path
import math,sys,os,csv
import numpy as np
import cadquery as cq
import trimesh as tm
from trimesh.collision import CollisionManager
from trimesh.transformations import rotation_matrix as R,translation_matrix as T
here=Path(__file__).resolve().parent
b10=here.parent/'B10'
rep=b10/'reprint'
sys.path.insert(0,str(rep/'assembly'))
import manual as a
q=a.q
os.chdir(here)
# Trial 05S2 (longitudinal), 05B1 (lateral). Keep the values physically fitted.
BACK=3.10
SIDE=.60
DEPTH=42.
WIDTH=8.
RIM=7.
Z1=RIM+2.60
Z0=RIM-DEPTH
WALL=39.75
Y=WALL-BACK
HALF=11.10
X=HALF-SIDE
OFFSET=SIDE/2
LAND_IN=2.50
LAND_OUT=7.0
GROOVE_IN=1.90
GROOVE_OUT=7.60
RUN=36.60
STOP=182.80
LO,HI=120,172
assert abs((Y-RUN)-.05)<1e-6
assert abs((X+HALF-21)-.60)<1e-6
def box(x0,x1,y0,y1,z0,z1):
 return cq.Solid.makeBox(x1-x0,y1-y0,z1-z0,(x0,y0,z0))
def read(s):
 return cq.importers.importStep(str(rep/s)).val()
def blank():
 return read('mid/02_Mid.step')
def rail():
 # Two open-ended channels below the existing track. Keep full centre rib
 # in the foot socket and under the lower retaining pin. Don't touch the rack.
 p=blank()
 for x0,x1 in [(-GROOVE_OUT,-GROOVE_IN),(GROOVE_IN,GROOVE_OUT)]:
  p=p.cut(box(x0,x1,RUN,42,8,76))
 return p.clean()
def pads():
 # Upper cap bears on the post shoulder, no overhanging extraction tab.
 # Each shoe overlaps the parent wall in volume. Both ends have lead-ins.
 yz=[(Y,Z0+1.4),(Y+.55,Z0),(WALL+.65,Z0),(WALL+.65,6.65),
     (44.73,6.65),(44.73,Z1),(Y+.45,Z1),(Y,Z1-.80)]
 ribs=[]
 for x0,x1 in [(-LAND_OUT,-LAND_IN),(LAND_IN,LAND_OUT)]:
  ribs.append(cq.Workplane('YZ',origin=(x0-OFFSET,0,0)).polyline(yz).close().extrude(x1-x0).val())
 # Same smooth side and clear land as the 0.6 mm trial plate.
 y1=31.5-WIDTH;y2=31.5
 prof=[(y1,Z0+.7),(y1+.7,Z0),(y2-.7,Z0),(y2,Z0+.7),(y2,RIM),(y1,RIM)]
 side=cq.Workplane('YZ',origin=(X,0,0)).polyline(prof).close().extrude(SIDE+.38).val()
 # Leading edge first onto the bottom of the post.
 relief=cq.Workplane('XZ',origin=(0,32.,0)).polyline([(X-.1,RIM+.2),(X+.40,RIM+.2),(X+.40,RIM),(X,RIM-.80),(X-.1,RIM-.80)]).close().extrude(10).val()
 ribs.append(side.cut(relief))
 return ribs
def carriage():
 return q.shape('05').fuse(*pads()).clean()
def mesh(shape):
 v,f=shape.tessellate(.012,.085)
 m=tm.Trimesh([i.toTuple() for i in v],f)
 assert m.is_volume
 return m
def poses(h=160,t=0,turn=0,op=0,**kw):
 # Shift all moving components together, keeping the post and base coaxial.
 d=q.at(h,t,turn,op,**kw)
 d['25L']=d['25']
 for k in ('16','17'):d[k]=d[k]@R(math.pi,[1,0,0])
 return {k:v if k in ('01','02','03','04') else T([OFFSET,0,0])@v for k,v in d.items()}
def load():
 m=a.mesh.copy()
 for k in ('02','05'):m[k]=tm.load_mesh(here/'cache'/(k+'.stl'))
 return m
def orientation(k):
 if k in ('03','14'):return 'y-90'
 if k=='25L':return 'x180'
 return next(v[2] for n,v in q.meta.items() if n.startswith(k+'_'))
def export():
 for sub in ('cache','checks','plates','stl'):(here/sub).mkdir(exist_ok=True)
 for key,body in [('02',rail()),('05',carriage())]:
  assert len(body.Solids())==1 and body.isValid()
  body.exportBrep('cache/'+key+'.brep')
  body.exportStep(key+('_Post' if key=='02' else '_Carriage')+'.step')
  m=mesh(body)
  print(key,'mm',m.extents,'volume',round(body.Volume(),3),'delta',round(body.Volume()-[blank(),q.shape('05')][key=='05'].Volume(),3),flush=True)
  m.export('cache/'+key+'.stl')
  assert tm.load_mesh('cache/'+key+'.stl').is_volume
 m=load()
 with open('BOM.csv','w',encoding='utf-8-sig',newline='') as f:
  wr=csv.writer(f,delimiter=';')
  wr.writerow(['№','Деталь','Файл','Материал B10','Источник геометрии','X, мм','Y, мм','Z, мм'])
  for k,part in m.items():
   row=a.rows[k]
   name={'02':'02_Post','05':'05_Carriage'}.get(k,k+'_'+row[2].split('_',1)[-1])
   b=part.copy()
   for tok in orientation(k).split():
    b.apply_transform(R(math.radians(float(tok[1:])),np.eye(3)['xyz'.index(tok[0])]))
   b.apply_translation(-b.bounds[0])
   file='stl/'+name+'.stl';b.export(file)
   restored=tm.load_mesh(file)
   assert restored.is_volume and np.allclose(restored.extents,b.extents,atol=.0002),k
   wr.writerow([k,row[0],file,row[3],'B11' if k in ('02','05') else 'B10 '+row[2],*map(lambda n:round(float(n),3),b.extents)])
if __name__=='__main__':export()
