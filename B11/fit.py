from geometry import *
m=load()
def sweep():
 rail=m['02']
 c=CollisionManager()
 c.add_object('05',m['05'])
 # In the carriage frame X=-0.3 is the centre of the remaining clearance.
 def at(h,dx=0):return T([-OFFSET+dx,0,-h])
 for h in [160,180,200,215,230,240]:
  print('from top',h,'blocked',c.in_collision_single(rail,transform=at(h)))
 assert c.in_collision_single(rail,transform=at(200))
 for x in (0,-.25,.25):
  ds=[]
  for h in np.arange(-33,172.01,.25):
   d=at(h,x)
   assert not c.in_collision_single(rail,transform=d),(h,x)
   ds.append(c.min_distance_single(rail,transform=d))
  print('foot end, then operating stroke, x delta',x,len(ds),'samples min clearance',min(ds),flush=True)
 for h in (173.19,173.21):
  print('upper limit',h,'collision',c.in_collision_single(rail,transform=at(h)))
  assert c.in_collision_single(rail,transform=at(h))==(h>173.2)
 pin=CollisionManager();pin.add_object('07',m['07'])
 for h in (119,120,172):
  print('lower retainer',h,pin.min_distance_single(rail,transform=at(h)))
  assert pin.in_collision_single(rail,transform=at(h))==(h==119)
 for x in (-.31,-.29,.29,.31):
  assert c.in_collision_single(rail,transform=at(160,x))==(abs(x)>.3)
 print('stock carriage+post back gap',WALL-RUN,'B11',Y-RUN,'lateral gap before',HALF*2-21,'after',HALF+X-21)
 assert not c.in_collision_single(rail,transform=T([-OFFSET,.049,-160]))
 assert c.in_collision_single(rail,transform=T([-OFFSET,.051,-160]))
 assert c.in_collision_single(a.mesh['02'],transform=at(32))
 print('Existing unmodified B10 post blocks entry as expected')
def assembly():
 # Full machine motion, assembled including the tablet surrogate in B10.
 req=CollisionManager()
 for k in ('01','02','03','04'):req.add_object(k,m[k])
 others=CollisionManager()
 for k in set(m)-{'01','02','03','04'}:others.add_object(k,m[k])
 for k in ('tab','case','camera','display'):
  if k in q.ts:others.add_object(k,q.ts[k])
 counts={}
 def test(h,t=0,r=0,**kw):
  d=poses(h,t,r,**kw)
  q.place(req,d);q.place(others,d)
  hits=req.in_collision_other(others,return_names=True)[1]
  if hits:
   for pair in hits:counts.setdefault(pair,[]).append((h,t,r))
  return hits
 print('baseline',test(160))
 for h in range(120,173,4):
  for r in [0,90]:
   for t in range(0,46,5):
    if r and h<(156 if t==45 else 148):continue
    test(h,t,r)
 print('locked positions',[(k,len(v),v[:3]) for k,v in counts.items()])
 for t in range(0,46,5):
  for r in range(0,91,2):test(172,t,r,key=3.4)
 print('turn',[(k,len(v),v[:3]) for k,v in counts.items()])
 for h in np.arange(120,172.01,.125):test(h,height_open=3.2)
 print('lift',[(k,len(v),v[:3]) for k,v in counts.items()])
 assert not counts,counts.keys()
 print('OK')
if __name__=='__main__':sweep();assembly()
