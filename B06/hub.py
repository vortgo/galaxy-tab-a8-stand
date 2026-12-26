"""B06 CAD study. Axial dimensions refer to the rear face of the tablet."""
from pathlib import Path
import math,sys,base64,gzip,json
import numpy as np
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root.parent/'B05'))
from compact import box,slab,WP,cx,cz,mesh,X,Z,m
src={row[0]:row for row in json.loads((root.parent/'B05/geometry.json').read_text())}
L=38
SHIFT=13
STROKE=3.4
LOCK=60
def wedge(ri,ro,a,b,z1,z2):
    def pt(r,theta):
        return r*math.cos(math.radians(theta)),r*math.sin(math.radians(theta))
    return (WP(origin=(0,0,z1)).moveTo(*pt(ri,a)).lineTo(*pt(ro,a))
        .threePointArc(pt(ro,(a+b)*.5),pt(ro,b)).lineTo(*pt(ri,b))
        .threePointArc(pt(ri,(a+b)*.5),pt(ri,a)).close().extrude(z2-z1))
def build():
    out={k:v for k,v in src.items() if k!='10'}
    solids={}
    def new(n,obj,template=None,group=None):
        solids[n]=obj
        t=mesh(obj)
        assert t.is_volume and t.body_count==1,n
        raw=np.round(t.triangles.reshape((-1,3))*100).astype('<i2').tobytes()
        _,g,h,c,_=src[template or n]
        out[n]=[n,group or g,h,c,base64.b64encode(gzip.compress(raw,4,mtime=0)).decode()]
        print(n,round(t.volume/1000,3),'cm3',flush=True)
    # A peripheral bayonet carries pull-out loads. Insert at -15° then turn to 0°.
    rotor=cz(31.7,-19.4,-11.55).faces('>Z').edges().chamfer(.32)
    for a in (30,150,270):
        lug=wedge(30,36.0,a-9.5,a+9.5,-19.4,-15.7)
        rotor=rotor.union(lug)
    for k in (-1,1):
        dog=slab(k*23-6,k*23+6,-13,13,-12,-.9,1.8).faces('>Z').edges().chamfer(.55)
        rotor=rotor.union(dog)
    rotor=rotor.union(cz(9,-12,-.85).faces('>Z').edges().chamfer(.65)).cut(m.key_cut())
    # Crescent track with deeper sockets only at the two ends.
    rotor=rotor.cut(wedge(19.65,28.35,90,180,-21,-16.75))
    for x,y in ((0,24),(-24,0)):
        rotor=rotor.cut(cz(4.35,-21,-13.6,x,y))
    new('09',rotor)
    # Back face, cylindrical bearing wall and retaining lip.
    shell=cz(39.5,-24.25,-11.95).edges('%Circle').chamfer(.65)
    shell=shell.cut(cz(32.1,-19.75,-10)).cut(cz(36.4,-19.75,-15.35))
    for a in (45,165,285):
        shell=shell.cut(wedge(31,36.45,a-10.5,a+10.5,-16,-10))
    # Lightening hole inside the track. Tilt ears grow straight out of the ring.
    shell=shell.cut(cz(13.0,-26,-18))
    for x in (-24.5,15):
        ear=(WP('YZ',origin=(x,0,0)).moveTo(15,-23.4).lineTo(11.9,-L)
             .threePointArc((0,-L-11.9),(-11.9,-L)).lineTo(-15,-23.4).close().extrude(9.5))
        shell=shell.union(ear.edges('>X or <X').fillet(1.0))
    shell=shell.cut(cx(7.25,-28,28,0,-L))
    # Plunger is trapped in housing by a separate printed transverse keeper.
    shell=shell.union(cz(7.55,-34,-23,0,24).faces('<Z').edges().chamfer(.65))
    shell=shell.cut(cz(4.3,-35,-18,0,24)).cut(cx(1.72,-9,9,24,-31.1))
    new('fork',shell)
    pin=cz(4,-36.5,-14.15,0,24).faces('>Z').edges().chamfer(.35)
    pin=pin.union(cz(7.5,-42.5,-35.7,0,24).edges('%Circle').chamfer(1))
    groove=box(-6,6,22.26,25.74,-31.1,-27.7)
    for z in (-31.1,-27.7):groove=groove.union(cx(1.74,-6,6,24,z))
    # Two opposed L-shaped windows in the plunger. A 60° twist traps
    # the keeper on a shoulder when the pin is pushed home.
    pocket=cx(1.74,-6,6,24,-31.1).rotate((0,24,0),(0,24,1),-LOCK)
    for start in [-LOCK,180-LOCK]:
        sector=wedge(.5,6,start,start+LOCK,-32.84,-29.36).translate((0,24,0))
        pocket=pocket.union(sector)
    groove=groove.union(pocket)
    pin=pin.cut(slab(-1.0,1.0,25.5,31,-43,-41.3,.8))
    for j in range(14):
        flute=cz(.85,-43,-35,7.88,24).rotate((0,24,0),(0,24,1),360*j/14)
        pin=pin.cut(flute)
    new('08',pin.cut(groove))
    new('keeper',cx(1.5,-8.25,7.35,24,-31.1).union(cx(2.35,-9.6,-7.75,24,-31.1)).edges('%Circle and <X').chamfer(.4),'endcap','head')
    guide=slab(-14.55,14.55,24,55,-54,7,3)
    guide=guide.cut(slab(-11.1,11.1,29.45,49.75,-55,9,2.55)).cut(box(-8,8,21,31,-55,8))
    bearing=cx(12.2,-14.5,14.5).union(box(-14.5,14.5,0,26,-12,7)).cut(cx(7.25,-16,16))
    new('slide',guide.union(bearing))
    col=src['miniCollar']
    v=np.frombuffer(gzip.decompress(base64.b64decode(col[-1])),dtype='<i2').reshape(-1,3).copy()
    v[:,1]-=SHIFT*100
    out['miniCollar']=[*col[:-1],base64.b64encode(gzip.compress(v.tobytes(),4,mtime=0)).decode()]
    (root/'geometry.json').write_text(json.dumps(list(out.values())))
    from step06 import export
    export(root,solids,LOCK)
if __name__=='__main__':build()
