from tall import *
a=mgr({'02'});b=mgr(v.screen|v.ids(22,24))
for q in (0,90):
 for h in range(148 if q else 120,176,4):
  bad=[]
  for t in range(46):
   pose=at(h,t,q);place(a,pose);place(b,pose)
   if a.in_collision_other(b):bad.append(t)
  print(q,h,bad)
