"""SM-X205 B08. Local X along the long side, Z from case back to glass. mm."""
import sys,json,math,gzip,base64
from pathlib import Path
import numpy as np
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root.parent/'B07'))
import common as c
from common import m,box,slab,cz,cx,X,Z,WP,cq,mesh
Y=(0,1,0)
source={r[0]:r for r in json.loads((root.parent/'B07/geometry.json').read_text())}
rail=31.5
lockx=-44
lockz=-11.1
travel=12
withdraw=0
front=m.T+m.GLASS
lip=3.05
wide=11.6
edge=m.U
def cy(r,y0,y1,x=lockx,z=lockz):
    return WP('XZ',origin=(x,y1,z)).circle(r).extrude(y1-y0)
def end():
    # Right-hand hooks on short edge, small ledges on the long edges only.
    pad=slab(103.5,edge+2.9,rail-6.1,rail+6.1,-9.6,-.10,3.8)
    wall=slab(edge,edge+2.9,rail-wide/2,rail+wide/2,-8.7,front+2.25,1.3)
    hook=slab(edge-lip,edge+2.9,rail-wide/2,rail+wide/2,front,front+2.25,1.4)
    head=pad.union(wall).union(hook).faces('>Z').edges().chamfer(.48)
    blade=slab(106.5,115.5,rail-4,m.V+2.6,-8.2,-.10,3.1)
    stop=slab(105.5,116.5,m.V,m.V+2.6,-7.8,4.7,1.15).faces('>Z').edges().chamfer(.45)
    blade=blade.union(stop)
    # Room for camera and corner radii.
    return head.union(blade).cut(slab(98,120,52,79.7,-3.35,1,2.4))
def frame():
    plate=slab(-34.5,34.5,-29,29,-11.2,-.1,6)
    socket=slab(-50.7,41,rail-8.5,rail+8.5,-11.2,-.1,3)
    beam=slab(34,114.5,rail-5.8,rail+5.8,-9.6,-1.05,3.0)
    beam=beam.faces('<Z').edges().chamfer(.7)
    barrel=cy(6.6,23,40).edges('%Circle').chamfer(.5)
    wing=socket.union(beam).union(end()).union(barrel)
    plate=plate.union(wing).union(wing.mirror('XZ'))
    for sign in (-1,1):
        yc=sign*rail
        plate=plate.cut(slab(-28,28,sign*19.75-2.85,sign*19.75+2.85,-13,1,2.7))
        plate=plate.cut(box(-52,-4.65,yc-5.3,yc+5.3,-9.45,-1.85))
        plate=plate.cut(slab(sign*23-6.25,sign*23+6.25,-13.25,13.25,-13,1,2.05))
    plate=plate.cut(cz(9.4,-12,1)).cut(m.key_cut()).cut(cy(4.5,-43,43))
    # Make the free end of the slider a rigid U, linking the two tongues.
    arm=slab(43,114.5,rail-5.8,rail+5.8,-9.6,-1.05,3.0).faces('<Z').edges().chamfer(.7)
    arm=arm.intersect(box(51.2,118,rail-8,rail+8,-12,1)).union(end())
    tongue=box(5.2,53,rail-5,rail+5,-9.15,-2.15).faces('<X').edges().chamfer(.65)
    arm=arm.union(tongue)
    link=slab(106.5,115.5,-34,34,-8.2,-.10,3.2)
    left=arm.union(arm.mirror('XZ')).union(link).mirror('YZ')
    for x in [lockx,lockx+travel]:left=left.cut(cy(4.5,-42,42,x))
    # Retain the drive dogs with a shorter-headed B07 cross key.
    key=box(-34.85,45.5,-3.15,3.15,-8,-3.4).faces('>X').edges().chamfer(.7)
    key=key.union(slab(-39.25,-34.8,-7.2,7.2,-8,-3.4,1.15).edges('not |Z').chamfer(.45))
    key=key.cut(box(37.95,41.05,-4,4,-7.2,-4.2))
    stop=box(38.2,40.8,-4.6,3.8,-6.95,-4.45).faces('<Y').edges().chamfer(.45)
    stop=stop.union(box(36.95,42.05,3.5,6.45,-8,-3.4).edges('|Y').fillet(.6))
    # Half-turn cam. The two flats clear the runners together at 0 degrees.
    axle=cy(2.5,-26,26)
    for sgn in (-1,1):
        y=rail*sgn
        cam=cy(4.2,y-8.5 if sgn==1 else y-16.5,y+9.7 if sgn==1 else y+8.5)
        cam=cam.cut(box(lockx-6,lockx+6,y-5.75,y+5.75,lockz+1.5,lockz+6))
        axle=axle.union(cam)
    axle=axle.cut(cx(1.63,lockx-7,lockx+7,-44.3,lockz))
    cap=cy(6.5,40.6,51).edges('%Circle').chamfer(.8)
    cap=cap.cut(box(lockx-.7,lockx+.7,50,52,lockz+1,lockz+5.5))
    for j in range(16):
        tool=cy(.72,40,52,lockx+6.78,lockz)
        cap=cap.cut(tool.rotate((lockx,0,lockz),(lockx,1,lockz),360*j/16))
    latch=axle.union(cap)
    # A headed cross-pin prevents axial withdrawal, friction fit to tune after printing.
    keeper=cx(1.42,lockx-5.55,lockx+5.65,-44.3,lockz).faces('>X').edges().chamfer(.4)
    keeper=keeper.union(cx(2.25,lockx-7.25,lockx-5.05,-44.3,lockz).edges('%Circle').chamfer(.32))
    return dict(saddle=plate,jaw=left,bar=key,keeperBar=stop,latch=latch,camPin=keeper)
def build():
    parts=frame()
    rows={n:v for n,v in source.items() if n not in ('11','12','13','14')}
    for n,shape in parts.items():
        assert shape.val().isValid() and len(shape.solids().vals())==1,n
        t=mesh(shape)
        assert t.is_volume and t.body_count==1,n
        print(n,t.bounds.round(2).tolist(),round(t.volume/1000,3),'cm3',flush=True)
        col={'saddle':'444c55','jaw':'343b44','latch':'f77c32','camPin':'252931','bar':'242931','keeperBar':'f77c32'}[n]
        raw=np.round(t.triangles.reshape((-1,3))*100).astype('<i2').tobytes()
        data=base64.b64encode(gzip.compress(raw,4,mtime=0)).decode()
        rows[n]=[n,'latch' if n=='camPin' else n if n in ('jaw','latch') else 'screen',False,[i/255 for i in bytes.fromhex(col)],data]
    (root/'geometry.json').write_text(json.dumps(list(rows.values())))
    return parts
if __name__=='__main__':build()
