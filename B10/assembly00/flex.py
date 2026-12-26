"""Interference check on the moving, deflected meshes at the slider and cross-pins."""
from mechanics import *
import re
def flex(id):
 m=parts[id]
 if id=='C':m=refine(m)
 else:
  for y in ([-1.11,0,1,2.4] if id=='E' else [2.4,1,-1,-3.6]):m=split(m,np.array([0,y,0]))
 return m
def seg(t,a,b):
 a=np.clip((t-a)/(b-a),0,1)
 return a*a*(3-2*a)
def keeper(id,t,m):
 v=m.vertices.copy()
 if id=='E':
  squeeze=seg(t,.28,.66)-seg(t,.971,1)
  v[:,0]-=np.sign(v[:,0]-6.2)*.218*squeeze*np.clip((v[:,1]+26.746)/3.76,0,1)
  v[:,1]-=14*(1-t)
 else:
  squeeze=seg(t,.33,.62)-seg(t,.976,1)
  v[:,2]-=np.sign(v[:,2])*.29*squeeze*np.clip((2.65-v[:,1])/6.36,0,1)
  v[:,1]+=19*(1-t)
 return tm.Trimesh(v,m.faces,process=False)
def bend(t,m):
 v=m.vertices.copy()
 x,y,z=v.T
 mu=np.clip((y+19.4)/34.9,0,1)
 dy=3.65*t
 a=-1.5*dy/34.9*mu*(2-mu)
 j=np.maximum(0,y-15.5)
 dx=x-6.2
 v[:,0]+=dy*.5*mu*mu*(3-mu)+(np.cos(a)-1)*dx-np.sin(a)*j
 v[:,1]+=np.sin(a)*dx+(np.cos(a)-1)*j-.60*dy*dy/34.9*mu**3
 return tm.Trimesh(v,m.faces,process=False)
n=0
for id,refs in [('E','ABCD'),('G','FH'),('C','ABDE')]:
 mgr=CollisionManager()
 for k in refs:mgr.add_object(k,parts[k])
 m=flex(id)
 hit=[]
 points=np.r_[np.linspace(0,1,241),np.linspace(.955,1,110)]
 if id=='C':
  checks=[(t,0) for t in np.linspace(0,1,85)]+[(1,t) for t in np.linspace(0,18,125)]+[(t,18) for t in np.linspace(1,0,85)]
 else:checks=[(t,0) for t in points]
 for t,y in checks:
  if id=='C':mgr.set_transform('B',T([0,y,0]))
  s=bend(t,m) if id=='C' else keeper(id,t,m)
  res=mgr.in_collision_single(s,return_names=True)
  if res[0]:hit.append((round(float(t),4),res[1]))
 n+=len(hit)
 print(id,'samples',len(checks),'interference',len(hit),hit[:2],hit[-1:],flush=True)
assert not n
