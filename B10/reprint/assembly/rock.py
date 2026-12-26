"""Estimate play from the nominal B10 198 mm post and carriage meshes.
Run from B10, without a gear, device or load. Local Y is normal to the post.
Only pure pitch with discrete offsets at the height of the lower pin is sampled.
The printed fit, flex, actual contact points and lateral motion are unknown.
Output distances are total excursions between sampled extremes in millimetres.
"""
import trimesh as tm, numpy as np
from trimesh.collision import CollisionManager as M
from trimesh.transformations import translation_matrix as T,rotation_matrix as R
from pathlib import Path
a=M();a.add_object('02',tm.load_mesh("reprint/mid/rail.stl"))
b=M();ms={k:tm.load_mesh(next(Path('cache').glob(k+'_*.stl'))) for k in ['05','06','07','09']}
# Probe points: upper ear, sleeve rim, lower pin level, gear level, bottom.
pts=np.array([[11.35,27.03306,30],[-10.975,21.21,7],[0,29.5,-41],[0,5,-42],[0,29.5,-54]])
pivot=[0,29.5,-41]
for batch in [['05'],['06','07','09']]:
 for k in batch:b.add_object(k,ms[k])
 for h in [160,180,220]:
  def at(y,p):return T([0,y,h])@R(np.deg2rad(p),[1,0,0],pivot)
  def ok(y,p):
   d=at(y,p)
   for k in b._objs:b.set_transform(k,d)
   return not a.in_collision_other(b)
  def bound(y,sg):
   if not ok(y,0):return
   lo,hi=0,5
   for i in range(10):
    mid=(lo+hi)/2
    if ok(y,sg*mid):lo=mid
    else:hi=mid
   d=at(y,sg*lo)
   return np.r_[sg*lo,y,(tm.transform_points(pts,d)-pts)[:,1]]
  vals=np.array([v for y in [0,-.18,.18,-.34,.34,-.53,.53,-.64,-1,-1.7,-2.2] for v in [bound(y,sg) for sg in (-1,1)] if v is not None])
  print(batch,h,'at pivot',np.round(np.ptp(vals[:2,2:],axis=0),2),'range', np.round(np.ptp(vals[:,2:],axis=0),2),'extreme top: angle,offset,tip,rim,pivot,gear,bottom', vals[[vals[:,2].argmin(),vals[:,2].argmax()]].round(2),flush=True)
