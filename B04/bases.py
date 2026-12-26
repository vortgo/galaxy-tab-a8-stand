"""B04. Geometry studies only, no attachment details. Dimensions in millimetres."""
from pathlib import Path
import sys, json,base64,gzip
import numpy as np
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root.parent/'B02'))
from mechanics import slab,mesh,cq,WP,box

def bottom(w,l,z,r,bevel,slot=False):
    a=slab(-w/2,w/2,-14-l/2,-14+l/2,0,z,r)
    if slot:
        # Keep contact all the way to the same four rounded outside corners.
        void=slab(-43,43,-142,-9,-1,z+1,24)
        a=a.cut(void)
        a=a.edges(cq.selectors.BoxSelector((-46,-98,-1),(46,-94,z+1))).filter(lambda e: abs(e.Length()-z)<.001).fillet(9)
    return a.faces('>Z').edges().chamfer(bevel).faces('<Z').edges().chamfer(1)
def shoulder(plate,z):
    collar=slab(-19,19,3,40,z-1,30,7).faces('>Z').edges().chamfer(2)
    s=plate.union(collar).edges(cq.selectors.BoxSelector((-22,0,z-.01),(22,42,z+.01))).fillet(5)
    return s.cut(plate)
def pack(m):
    return base64.b64encode(gzip.compress(np.round(m.triangles.reshape((-1,3))*100).astype('<i2').tobytes(),4)).decode()
cfg=[('full',152,164,12,22,2.4,False,180),('mini',136,148,16,18,4,False,350),('open',152,164,14,22,3,True,245)]
def build():
    source=json.loads((root.parent/'B03'/'geometry.json').read_text())
    records=[x for x in source if x[0] not in ('foot','collar')]
    for x in records:
        if x[0]=='rail':x[-1]=pack(mesh(slab(-10.5,10.5,30,49,23,196,2.6).faces('>Z').edges().chamfer(1.2)))
    info={}
    for name,w,d,h,r,bev,u,mass in cfg:
        plate=bottom(w,d,h,r,bev,u)
        collar=shoulder(plate,h)
        for obj in [plate,collar]:
            assert obj.val().isValid() and len(obj.solids().vals())==1
            shape=mesh(obj);assert shape.is_volume and shape.is_watertight
            records.append([name+('Base' if obj==plate else 'Collar'),'base',False,[.204,.224,.263],pack(shape)])
        volume=plate.val().Volume()/1000
        area=plate.faces('<Z').val().Area()
        mid=plate.val().Center().y+14
        plan=plate.section(h/2).val().Area()
        info[name]=dict(width=w,depth=d,height=h,radius=r,base_g=mass,contact_mm2=area,area_mm2=plan,
                 solid_cm3=volume,center_mm=mid,effective_fraction=mass/(volume*1.24),
                 collar_cm3=collar.val().Volume()/1000)
        print(name,info[name])
    (root/'geometry.json').write_text(json.dumps(records))
    (root/'bases.json').write_text(json.dumps(info,indent=2))
if __name__=='__main__':build()
