"""Checked STEP subassembly of the tilt train. Nominal setting 0 degrees.
Local X along the printed shaft. The guide is vertical in these coordinates.
"""
from cad07 import *
from itertools import combinations
def crown(y,z,n,r):
    base=cx(r-.55,30,34).cut(cx(6.7,29,35)).edges('%Circle').chamfer(.45)
    for i in range(n):
        base=base.cut(box(31.55,35,9.8,r+1,-1.23,1.23).rotate((0,0,0),X,360*i/n))
    return base.translate((0,y,z))
def knob():
    r=16
    dial=cx(r,34.4,44).edges('%Circle').chamfer(1.1)
    pts=[b.polar(r,i*tau/44) for i in range(44)]
    dial=dial.cut(WP('YZ',origin=(34,0,0)).pushPoints(pts).circle(.63).extrude(11,combine=False))
    dial=dial.cut(box(34,42.3,-3.96,3.96,-3.96,3.96))
    for i in range(4):
        dog=box(31.9,35,10.2,r-1.7,-.93,.93).faces('<X').edges().chamfer(.33)
        dial=dial.union(dog.rotate((0,0,0),X,i*90))
    dial=dial.union(b.spindle(12.9,43.95,45.1)).union(b.spindle(2.7,45,46))
    return dial.union(box(45,45.45,-1.15,1.15,5,11.9).edges('|X').fillet(.85)).translate((0,dy,dz))
def export():
    objects=build()
    assembly=cq.Assembly(name='B07_tilt_module')
    def add(s,name,hue):
        assert len(s.solids().vals())==1 and s.val().isValid(),name
        assembly.add(s,name=name,color=cq.Color(*(x/255 for x in bytes.fromhex(hue))))
    for n,name,col in [('fork','Carrier_with_8_teeth',b.anth),('09','Rotor',b.accent),('08','Index_plunger',b.accent),('keeper','Transverse_pin',b.dark)]:
        obj=objects[n]
        if n=='08':obj=obj.rotate((0,24,0),(0,24,1),LOCK)
        add(obj.translate((0,0,L)).rotate((0,0,0),X,98),name,col)
    add(objects['tilt'].translate((0,dy,dz)),'Pinion_12T',b.accent)
    add(objects['slide'],'Slide',b.c)
    plate=objects['sideplate'].union(crown(dy,dz,24,16)).union(crown(lift_y,-42,20,18))
    add(plate,'Cover_and_locking_rings',b.anth)
    add(knob(),'Tilt_knob',b.accent)
    axle=objects['pivot'].union(objects['endcap']).union(objects['hub_spot'])
    add(axle,'Pivot',b.dark)
    file=root/'B07_tilt.step'
    assembly.export(str(file))
    loaded=cq.importers.importStep(str(file)).solids().vals()
    assert len(loaded)==9 and all(s.isValid() for s in loaded)
    out=['Imported 9 valid solids. Locked landscape position, vertical screen in the inclined stand.']
    for i,j in combinations(range(len(loaded)),2):
        s,t=loaded[i],loaded[j]
        dist=s.distance(t)
        inter=s.intersect(t).Volume() if dist<.0001 else 0
        out.append(f'Solids {i+1}, {j+1}. Common volume {inter:.6f} mm3. Distance {dist:.4f} mm.')
        if inter>1e-5 or dist<.0001:print(out[-1],flush=True)
        assert inter<1e-5
    (root/'step-check.txt').write_text('\n'.join(out)+'\n')
    print(out[0])
if __name__=='__main__':export()
