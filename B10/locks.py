"""Section check for snap-in features. A geometry test, not a material test."""
from qc10 import *
from travel10 import ids,group,shift,stats,test
for n,w,gap,window,neck in [('04 08 10 12 16 20',3.16,.70,2.68,2.24),('30 33',3.16,.70,2.76,2.24),('36',3.16*.89,.70*.89,2.48,2.24*.89),('24',3.82,.76,3.44,3)]:
    print('Keys',n,'shoulders',round(w,3),'window',window,'compression',round(w-window,3),'remaining slot',round(gap-(w-window),3))
    assert neck<window<w and gap-(w-window)>.14
# Deflected shoulders on a circular keeper. Sweep radial clearance on the minor axis as well.
s=ts['24'].vertices.copy()-np.array([PX,PY,-31.1])
s=s[s[:,0]>7.55]
s[:,1]-=.265*np.sign(s[:,1])
print('pin 24 squeezed max radius',round(np.linalg.norm(s[:,1:],axis=1).max(),4),'bore 1.72')
assert np.linalg.norm(s[:,1:],axis=1).max()<1.72
# The moving face of the tab tips when the cantilever bends.
# Test the whole projecting end at increasing lateral displacements.
hook=WP(obj=shape('34')).intersect(box(80,110,12,23,-25,0))
hookmesh=mesh(hook)
for opened in [0,1]:
    p=at(op=opened)
    mgr=CollisionManager()
    for n in ('25','26','27','28'):
        mgr.add_object(n,ts[n],np.linalg.inv(p['25'])@p[n])
    hits=[]
    for dr in np.linspace(0,3.65,60):
        length=34.9
        theta=-1.5*dr/length
        disp=tr([90.2+dr,15.5-.6*dr*dr/length,0])@rot(theta,Z)@tr([-90.2,-15.5,0])
        ok,coll=mgr.in_collision_single(hookmesh,transform=disp,return_names=True)
        if ok:hits.append((round(dr,2),coll))
    print('Tab bending, endpoint',opened,'hits:',len(hits),hits[:1],flush=True)
    assert not hits
test('Install pin 23','23','22 25',(at(172,0,0,key=k) for k in np.linspace(34,0.01,69)))
test('Slide pivot axle in from right','11','22 05 06 18 23 24 02',(shift(at(t=0),'11',(s,0,0)) for s in np.linspace(89,0,90)))
test('Slide lower pin from left','07','02 05 06 13 14',(shift(at(t=0),'07',(-s,0,0)) for s in np.linspace(60,0,61)))
test('Slide upper pin from left','09','02 05 06 13 14',(shift(at(t=0),'09',(-s,0,0)) for s in np.linspace(60,0,61)))
test('Release upper knob w/o safety','19','18 20 06 22 02',(at(t=t,tilt_open=3.2) for t in np.linspace(0,45,91)))
test('Release lower knob w/o safety','15','14 16 06 22 02',(at(h=h,height_open=3.2) for h in range(120,201)))
test('Safety blocks lower dial','15','17',[at(height_open=1)],True)
test('Safety blocks upper dial','19','21',[at(tilt_open=1)],True)
assert not sum(x[2] for x in stats)
