"""B05 package study: face the rack forward. Keep gear module, shafts and contact depth."""
from pathlib import Path
import math,sys,base64,gzip,json
import numpy as np
root=Path(__file__).parent.resolve()
sys.path.insert(0,str(root.parent/'B02'))
import mechanics as b
from mechanics import slab,WP,poly,box,cx,cz,mesh,X,Z,R,D
import model as m

B=28-R
drop=42
length=54
source=json.loads((root.parent/'B04/geometry.json').read_text())
source={n:[n,g,h,c,d] for n,g,h,c,d in source if g!='base' or n.startswith('mini')}
def build():
    changes={}
    def new(n,obj):
        t=mesh(obj)
        assert t.is_volume and t.body_count==1,n
        raw=np.round(t.triangles.reshape((-1,3))*100).astype('<i2').tobytes()
        changes[n]=[*source[n][:-1],base64.b64encode(gzip.compress(raw,4)).decode()]
    # Rack pitch plane switches from y=51 to y=28. Preserve the tooth phase and
    # move the pinion two full pitches lower to clear the tilt sector.
    new('rack',b.rack().rotate((0,39.5,0),(0,39.5,1),180))
    guide=slab(-14.55,14.55,24,55,-54,7,3)
    guide=guide.cut(slab(-11.1,11.1,29.45,49.75,-55,9,2.55)).cut(box(-8,8,21,31,-55,8))
    bearing=cx(14,-14.5,14.5).union(box(-14.5,14.5,0,26,-14,7)).cut(cx(7.25,-16,16))
    new('slide',guide.union(bearing))
    right=poly([(1,-53),(1,-31),(23,-19),(23,7),(30,14),(51,14),(55,7),(55,-29),(32,-55),(7,-55)],14.5,22).edges('|X').fillet(5)
    right=right.cut(cx(4.5,14,24,B,-drop)).cut(cx(4.5,14,24,D,0))
    right=right.cut(cx(6,14,24,34,-23))
    left=poly([(1,-52),(1,-32),(28,-17),(38,-23),(38,-54),(8,-55)],-20,-14.5).edges('|X').fillet(4)
    new('sideplate',right)
    new('backplate',left.cut(cx(4.55,-21,-14,B,-drop)))
    new('hubcap',cx(7,-22,-20,B,-drop).edges('%Circle').chamfer(.7))
    new('lower_bridge',cx(9,22,34,B,-drop).cut(cx(4.4,21,35,B,-drop)))
    # Crown geometry and hand feel do not change.
    n='liftCrown'
    q=np.frombuffer(gzip.decompress(base64.b64decode(source[n][-1])),dtype='<i2').reshape(-1,3).copy()
    q[:,1]+=round(100*(B-b.B));q[:,2]+=100*(34-drop)
    changes[n]=[*source[n][:-1],base64.b64encode(gzip.compress(q.tobytes(),4)).decode()]
    # Diameter 74 instead of 88. Preserve the original rectangular drive dogs.
    disk=cz(37,-20.8,-11.55).edges('%Circle').chamfer(.65).cut(cz(9.25,-22,-9))
    notch=box(-4.25,4.25,27,42,-19.2,-13.2)
    disk=disk.cut(notch).cut(notch.rotate((0,0,0),Z,90))
    for k in (-1,1):
        dog=slab(k*23-6,k*23+6,-13,13,-12,-.9,1.8).faces('>Z').edges().chamfer(.55)
        disk=disk.union(dog)
    new('09',disk.cut(m.key_cut()))
    plate=cz(37,-31.2,-21.2).faces('<Z').edges().chamfer(1.45).cut(cz(9.25,-33,-20))
    plate=plate.cut(box(-4.25,4.25,27,43,-29.25,-23.25))
    for x in (-24.5,15):
        ear=(WP('YZ',origin=(x,0,0)).moveTo(18,-30).lineTo(14,-length)
             .threePointArc((0,-length-14),(-14,-length)).lineTo(-18,-30).close().extrude(9.5))
        plate=plate.union(ear.edges('>X or <X').fillet(1.5))
    new('fork',plate.cut(cx(7.25,-28,28,0,-length)))
    key=box(-4,4,28,38,-29,-23.5).faces('<Y').edges().chamfer(.65)
    key=key.union(box(-4,4,28,38,-18.95,-13.45).faces('<Y').edges().chamfer(.65))
    key=key.union(box(-4,4,37.5,44.5,-34,-12.1).edges('|X').fillet(1.5))
    new('08',key)
    # Trim only the length of the lips. Keep the 11.1 mm root and tablet cavity.
    u,v=m.U,m.V
    def jaw():
        z1=m.T+m.GLASS
        outside=slab(u-18,u+3.6,v-18,v+3.6,-11.2,z1+2.6,5.6)
        back=slab(u-18,u+3.6,v-18,v+3.6,-11.2,-.10,5.6)
        ring=outside.cut(slab(u-40,u,v-40,v,-12,z1,2.4))
        ring=ring.cut(slab(u-40,u-3.8,v-40,v-3.8,z1-.1,z1+4,4.7))
        return back.union(ring.faces('>Z').edges().chamfer(.6))
    holder=slab(.5,39,-20,20,-11.2,-.1,4.8)
    for k in (-1,1):
        # Taper from the full-size 17 mm root to a 14 mm tip.
        a=np.array([24,9.5*k]);z=np.array([u-8,(v-8)*k])
        direction=(z-a)/np.linalg.norm(z-a)
        normal=np.array([-direction[1],direction[0]])
        f=a+direction*22
        pts=[tuple(r+normal*w) for r,w in ((a,8.5),(f,8.5),(z,7),(z,-7),(f,-8.5),(a,-8.5))]
        bar=WP(origin=(0,0,-11.2)).polyline(pts).close().extrude(11.1)
        holder=holder.union(bar).union(jaw() if k==1 else jaw().mirror('XZ'))
    for k in (-1,1):
        space=slab(u-74,u-3.6,v-33,v-3.6,-2.8,1,3)
        holder=holder.cut(space if k==1 else space.mirror('XZ'))
    holder=holder.cut(cz(9.4,-13,2)).cut(slab(16.75,29.25,-13.25,13.25,-13,2,2.05)).cut(m.key_cut())
    new('12',holder);new('11',holder.mirror('YZ'))
    combined={**source,**changes}
    (root/'geometry.json').write_text(json.dumps(list(combined.values())))
    print('Modified',list(changes),flush=True)
if __name__=='__main__':build()
