"""Combine the validated B07 pinion, slide and axle with the new B08 solids."""
from angle45 import *
from step07 import crown
from itertools import combinations
def export():
    objects=parts45()
    a=cq.Assembly(name='B08_SM-X205_45deg')
    def add(s,name,hue):
        assert s.isValid(),name
        a.add(s,name=name,color=cq.Color(*(x/255 for x in bytes.fromhex(hue))))
    def head(s):
        return s.translate((0,0,L)).rotate((0,0,0),X,45)
    for n,name,col in [('fork','Carrier_with_8_teeth','343943'),('09','Rotor','f77c32'),('08','Index_plunger','f77c32'),('keeper','Transverse_pin','242931')]:
        obj=objects[n].val()
        if n=='08':obj=obj.rotate((PX,PY,0),(PX,PY,1),LOCK)
        add(head(obj),name,col)
    old=cq.importers.importStep(str(root.parent/'B07/B07_tilt.step')).solids().vals()
    assert len(old)==9
    def fixed(s):return s.rotate((0,0,0),X,-8)
    def driver(s):return fixed(s.rotate((0,dy,dz),(1,dy,dz),135))
    add(driver(old[4]),'Pinion_12T','f77c32')
    add(fixed(objects['slide'].val()),'Slide','414851')
    plate=objects['sideplate'].union(crown(dy,dz,24,16)).union(crown(lift_y,-42,20,18))
    add(fixed(plate.val()),'Cover_and_locking_rings','343943')
    add(driver(old[7]),'Tilt_knob','f77c32')
    add(fixed(old[8]),'Pivot','242931')
    new=cq.importers.importStep(str(root/'B08_frame.step')).solids().vals()
    assert len(new)==6
    for s,n,col in zip(new,['Saddle','Jaw','Crossbar','Crossbar_stop','Cam','Cam_pin'],['444c55','343b44','242931','f77c32','f77c32','252931']):
        add(head(s),n,col)
    file=root/'B08_45deg.step'
    a.export(str(file))
    loaded=cq.importers.importStep(str(file)).solids().vals()
    assert len(loaded)==15 and all(s.isValid() for s in loaded)
    out=['15 valid solids. Locked landscape position, 45 degrees from vertical.']
    print(out[0],flush=True)
    from trimesh.collision import CollisionManager
    managers=[]
    for i,x in enumerate(loaded):
        body=CollisionManager()
        body.add_object(str(i),mesh(x))
        managers.append(body)
    for i,j in combinations(range(len(loaded)),2):
        s,t=loaded[i],loaded[j]
        b1,b2=s.BoundingBox(),t.BoundingBox()
        if any(getattr(b1,k+'max')<getattr(b2,k+'min') or getattr(b1,k+'min')>getattr(b2,k+'max') for k in 'xyz'):continue
        d=managers[i].min_distance_other(managers[j])
        overlap=s.intersect(t).Volume() if d<.0001 else 0
        out.append(f'{i+1}, {j+1} distance mm {d:.4f}, common mm3 {overlap:.5f}')
        if d<.0001:print(out[-1],flush=True)
        assert overlap<1e-4,(i,j)
    (root/'final-step-check.txt').write_text('\n'.join(out)+'\n')
    print('All checks passed')
if __name__=='__main__':export()
