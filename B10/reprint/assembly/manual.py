"""Offline B10 assembly manual. Uses the printed variants in the assembly frame."""
from pathlib import Path
import math,sys,base64,json,csv,re,html
import numpy as np
from scipy.spatial.transform import Rotation
out=Path(__file__).resolve().parent
rep=out.parent
root=rep.parent
sys.path[:0]=[str(root),str(rep/'retrofit05')]
import qc10 as q
from trimesh.transformations import rotation_matrix as rot,translation_matrix as tr
import trimesh as tm
from trimesh.collision import CollisionManager
import cadquery as cq
from build import bendmodel,refine
from dataclasses import dataclass

def stp(path):
    v,f=cq.importers.importStep(str(rep/path)).val().tessellate(.012,.085)
    return tm.Trimesh([i.toTuple() for i in v],f)
mesh={k:v for k,v in q.ts.items() if k.isdigit()}
mesh.update({'01':tm.load_mesh(rep/'tight/stl/01_Tight.stl').apply_translation([-68,-88,0]),
 '02':tm.load_mesh(rep/'mid/rail.stl'),'03':stp('fit2/F6_Foot_pin.step'),
 '04':tm.load_mesh(root/'cache/G_Foot_key.stl'),'13':tm.load_mesh(root/'cache/K_Pinion.stl'),
 '14':stp('finish/14L6_Shaft.step'),'25L':stp('retrofit05/25L_Guide.step')})
with (rep/'printed.csv').open(encoding='utf-8-sig',newline='') as f:
 rows={r[0]:r[1:] for r in list(csv.reader(f,delimiter=';'))[1:]}
rows['25L']=['Боковой упор','06D','25L_Guide','T2 красный','Напечатано']
imgs=re.findall('<img alt="[^"]+" src="data:image/webp;base64,([^"]+)',(rep/'Checklist.html').read_text())
assert len(imgs)==len(rows)==len(mesh)==37
with (root/'BOM.csv').open(encoding='utf-8-sig') as f:
 dims={r[0]:float(max(map(float,r[5:]))) for r in list(csv.reader(f,delimiter=';'))[1:]}
dims.update({'02':198,'25L':9.3,'26':253.9,'27':253.9})
for k,m in mesh.items():
 assert m.is_volume,k
 assert abs(m.extents.max()-dims[k])<.08,(k,m.extents,dims[k])
# The four-flat lower dial can be indexed half a turn to match the upper safety.
def poses(op=1,h=160,t=0):
 p=q.at(h,t,0,op)
 p['25L']=p['25']
 for k in ['16','17']:p[k]=p[k]@rot(math.pi,[1,0,0])
 return {k:p[k] for k in mesh}
p=poses()
def vec(k,v):
 return p[k][:3,:3]@v
def pivot(a):
 return p['22']@rot(math.radians(a),[0,0,1],[q.PX,q.PY,0])
def smooth(x):return np.clip(x,0,1)
def close(t):
 return poses(op=1-smooth((t-.22)/.56))
# A carriage slide, then a separate bench assembly. Vectors are in mm.
@dataclass
class Move:
 code:str
 ids:str
 vector:tuple=(0,0,0)
 ref:str=''
 kind:str='add'
 def keys(self):return self.ids.split()
 def delta(self):
  return vec(self.ref,self.vector) if self.ref else np.array(self.vector,dtype=float)
motions=[
 Move('01','01',(0,0,12)), Move('02','02',(0,0,43),'02'),
 Move('03','03',(-52,0,0)),Move('04','04',(0,17,0),'04'),
 Move('05','05',(0,0,119),'02'), Move('13','13',(0,-42,0),'05'),
 Move('14','14',(-80,0,0)),
 Move('22','22',(0,0,12)),Move('25','25',(0,-29,0)),
 Move('bay','25',kind='turn'),Move('23','23',(0,32,0)),
 Move('24','24',(-24,0,0)),Move('lock','23',kind='turn'),
 Move('join','22 23 24 25',(0,-75,0),kind='join'),
 Move('temp','11',(73,0,0)),Move('18','18',(50,0,0)),
 Move('withdraw','11',(73,0,0),kind='remove'),
 Move('06','06',(50,0,0)),Move('11','11',(73,0,0)),
 Move('12','12',(0,24,0),'12'),Move('07','07',(-59,0,0)),
 Move('08','08',(0,17,0),'08'),Move('09','09',(-59,0,0)),Move('10','10',(0,17,0),'10'),
 Move('15','15',(31,0,0)),Move('16','16',(0,18,0),'16'),Move('17','17',(0,0,20),'17'),
 Move('19','19',(31,0,0)),Move('20','20',(0,18,0),'20'),Move('21','21',(0,0,20),'21'),
 Move('26','26',(0,0,51)),Move('27','27',(0,0,-52)),
 Move('28','28',(0,25,0)),Move('29','29',(0,24,0)),Move('30','30',(0,0,17)),
 Move('31','31',(0,25,0)),Move('32','32',(0,24,0)),Move('33','33',(0,0,17)),
 Move('25L','25L',(9,-12,4)),Move('34','34',(0,-26,0)),Move('35','35',(0,-22,0)),Move('36','36',(0,0,-14)),
 Move('test','26 27 28 31 34',kind='test'),
 Move('finish','',kind='finish')]
def setup():
 active=[];aside=[]
 for s in motions:
  if s.code=='22':aside=active;active=[]
  if s.kind=='add':active+=s.keys()
  if s.kind=='join':active=aside+active
  s.present=active[:]
  assert len(active)==len(set(active))
  if s.kind=='remove':active.remove('11')
 assert sorted(active)==sorted(mesh)
setup()
def move(s,t):
 u=1-t if s.kind!='remove' else t
 d={k:p[k] for k in s.present}
 if s.code in ('25','bay'):
  d['25']=p['22']@rot(math.radians(15*(u if s.code=='bay' else 1)),[0,0,1])
 if s.code in ('23','24','lock'):d['23']=pivot(60*t if s.code=='lock' else 0)
 if s.kind in ('add','join','remove'):
  for k in s.keys():d[k]=tr(s.delta()*u)@d[k]
 if s.code=='test':d=close(t)
 if s.code=='finish':d=poses(0)
 return d
def deforms():
 m=refine(mesh['34'].copy().apply_translation([-84,0,7]))
 b=bendmodel()(3.65/6.35,m)
 mesh['34']=m.apply_translation([84,0,-7])
 result={'34':b.apply_translation([84,0,-7])}
 # The keyed legs compress only while passing through the respective window.
 for k in '04 08 10 12 16 20 24 30 33 36'.split():
  n=mesh[k].copy()
  v=n.vertices
  ax,ac=(0,1) if k in ('30','33','36') else (1,0) if k=='24' else (2,1)
  a=v[:,ax]-n.bounds[:,ax].mean()
  b=v[:,ac]-n.bounds[:,ac].mean()
  if k=='24':
   s=np.clip((b-1)/5,0,1);amp=.265
  else:
   if k=='36':b=-b
   s=np.clip((n.extents[ac]/2-2.12-b)/(n.extents[ac]-5.4),0,1)
   amp=.22 if k in ('30','33','36') else .285
  v[:,ax]-=s*amp*np.sign(a)
  result[k]=n
 for k in ["17","21"]:
  n=mesh[k].copy();v=n.vertices
  v[:,1]+=np.sign(v[:,1])*.26*np.clip((3-v[:,2])/6,0,1)
  result[k]=n
 return result
bent=deforms()
def flex(k,t):
 if k=='34':return min(1,t/.2,(1-t)/.2)
 if k in ['17','21']:return max(0,min(1,(t-.15)/.4,(1-t)/.10))
 if k in bent:return min(1,t/.25,(1-t)/.015)
 return 0
def check():
 report=[]
 for s in motions:
  g=CollisionManager()
  for k in set(s.present)-set(s.keys()):
   g.add_object(k,mesh[k],move(s,0)[k])
  hits={}
  n=1 if s.kind=='finish' else 61
  rigid=CollisionManager()
  for k in s.keys():
   if k not in bent:rigid.add_object(k,mesh[k])
  for i,t in enumerate(np.linspace(0,1,n)):
   d=move(s,t)
   for k in s.keys():
    if k not in bent:
     rigid.set_transform(k,d[k]);continue
    a=mesh[k]
    if flex(k,t)>0:
     r=flex(k,t);a=tm.Trimesh(a.vertices*(1-r)+bent[k].vertices*r,a.faces,process=False)
    for j in g.in_collision_single(a,transform=d[k],return_names=True)[1]:
     hits.setdefault(k+'-'+j,[]).append(i)
   if rigid._objs:
    for a,b in rigid.in_collision_other(g,return_names=True)[1]:
     hits.setdefault(a+'-'+b,[]).append(i)
  report.append('%9s  %2d   %s'%(s.code,n,{k:(min(v),max(v)) for k,v in sorted(hits.items())} or 'OK'))
  print(report[-1],flush=True)
 for o in [0,1]:
  g=CollisionManager()
  for k,v in poses(o).items():g.add_object(k,mesh[k],v)
  report.append('at rest op='+str(o)+' '+str(g.in_collision_internal(return_names=True)[1]));print(report[-1])
 (out/'checks.txt').write_text('\n'.join(report)+'\n')
if __name__=='__main__' and 'check' in sys.argv:check()
def pack():
 def enc(a):
  return base64.b64encode(a.tobytes()).decode()
 def vertices(m):
  return enc(np.rint(m.vertices*100).astype('<i2'))
 def mat(d,k):
  return np.round(d[k][:3].reshape(-1),7).tolist()
 data={}
 for (k,(name,batch,fn,color,status)),thumb in zip(rows.items(),imgs):
  m=mesh[k]
  assert len(m.vertices)<65536 and abs(m.vertices).max()<327
  data[k]=dict(name=name,job=batch,red='T2' in color,dim=round(dims[k],2),
    img=thumb,verts=vertices(m),faces=enc(m.faces.astype('<u2')))
  if k in bent:
   data[k]['morph']=vertices(bent[k])
 steps=[]
 for s in motions:
  pos=move(s,0)
  row=dict(code=s.code,focus=s.keys(),start={k:mat(pos,k) for k in pos},kind=s.kind)
  if s.keys():
   n=100 if s.kind=='test' else 30 if s.code=='lock' else 8 if s.code=='bay' else 1
   row['track']=[{k:mat(d,k) for k in s.keys()} for d in (move(s,t) for t in np.linspace(0,1,n+1))]
  steps.append(row)
 system=dict(parts=data,steps=steps,overview={k:mat(poses(0,184,15),k) for k in mesh})
 (out/'kit.json').write_text(json.dumps(system,separators=(',',':'),ensure_ascii=False))
if __name__=='__main__' and 'pack' in sys.argv:pack()
