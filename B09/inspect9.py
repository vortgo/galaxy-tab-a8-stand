from study import *
build()
for x in [0,.45,.75,1,1.3,1.8,2.4,4,6,8,11,13.5]:
 c=CollisionManager();c.add_object('case',parts['case'][0],pose(1,1,x,8)['tablet'])
 hits=c.in_collision_single(parts['lower'][0],pose(1,1)['low'],return_data=True)
 print(x,[(d.point.round(2),round(d.depth,3)) for d in hits[1][:2]])
