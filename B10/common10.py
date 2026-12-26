from pathlib import Path
import math,sys,os,json
import numpy as np
root=Path(__file__).parent.resolve()
os.chdir(root)
sys.path.insert(0,str(root.parent/'B09'))
import study as st
from cradle import slab,WP,m,cz,cx,box,mesh,Z,cq,c
from angle45 import PX,PY
import check08 as prev
from study import tr,rot,tm,CollisionManager
X,Y=(1,0,0),(0,1,0)
dy,dz,y,b=c.dy,c.dz,c.lift_y,c.b
def rx(s,a):return s.rotate((0,0,0),X,a)
def ry(s,a):return s.rotate((0,0,0),Y,a)
def rz(s,a):return s.rotate((0,0,0),Z,a)
if __name__=='__main__':
    d=prev.pose(160,0,0)
    for k in ['fixed','slide','head','screen','lift']: print(k,d[k].round(4))
    print(m.U,m.V,dy,dz,y)
    for i,a in enumerate(cq.importers.importStep('../B08/B08_45deg.step').solids().vals()[:9]):
        s=rx(a,-45).translate((0,0,-38)) if i<4 else rx(a,8)
        bb=s.BoundingBox()
        print(i,[round(getattr(bb,k+e),3) for k in 'xyz' for e in ('min','max')])
dark='303842'
steel='565f69'
amber='f17c32'
black='232931'
cache=root/'cache';cache.mkdir(exist_ok=True)
for path in ('stl','tests','plates'):(root/path).mkdir(exist_ok=True)
refs={}
def old(i):
    if not refs:
        for j,s in enumerate(cq.importers.importStep('../B08/B08_45deg.step').solids().vals()[:9]):
            p=WP(obj=s)
            if j<4:p=rx(p,-45).translate((0,0,-38))
            else:p=rx(p,8)
            if j in (4,7):p=rx(p.translate((0,-dy,-dz)),-135)
            refs[j]=p
    return refs[i]
def add(n,w,g,col=dark,o='',note='',ex=(0,0,0)):
    s=w.solids().vals()
    assert len(s)==1 and s[0].isValid(),(n,len(s))
    s=s[0]
    s.exportBrep(str(cache/(n+'.brep')))
    s.exportStl(str(cache/(n+'.stl')),tolerance=.022,angularTolerance=.105,relative=False)
    t=tm.load_mesh(cache/(n+'.stl'))
    t.update_faces(t.nondegenerate_faces(height=1e-7))
    t.remove_unreferenced_vertices()
    if not t.is_volume: print(n,'bad mesh',t.euler_number,len(t.edges_unique),t.is_watertight,flush=True)
    t.export(cache/(n+'.stl'))
    json.dump([g,col,o,note,ex],open(cache/(n+'.json'),'w'))
    for opt in o.split():
        t.apply_transform(rot(math.radians(float(opt[1:])),dict(x=X,y=Y,z=Z)[opt[0]]))
    t.apply_translation(-t.bounds[0])
    t.export(('stl/' if n[0].isdigit() else 'tests/')+n+'.stl')
    print(n,t.extents.round(2),round(s.Volume()/1000,1),flush=True)
def parts():
    return {f.stem:json.loads(f.read_text()) for f in sorted(cache.glob('*.json')) if f.stem[0].isdigit()}
def frame(h=172,t=15,q=0,op=0,unlock=0,**kw):
    d=prev.pose(h,t,q,**kw)
    for k,v in st.pose(op).items():
        if k not in ['fixed','lock']:d[k]=d['screen']@v
    d['tab']=d['screen']@tr((unlock*3.65,0,0))
    return d
# Rectangular cross locks pass through 2.8 by 2.65 windows.
def clip_x(x,yy,z,r=3.75):
    # Two flexible tines snap out when the shoulders clear the cross-hole.
    a=r+0.38
    front=[(-a-2.95,.76),(-a-.48,1.58),(-a,1.58),(-a,1.12),(r+.45,1.12),(r+.45,2.1),(r+2.55,2.1)]
    profile=front+[(g,-h) for g,h in reversed(front)]
    pin=b.poly(profile,x-1.11,x+1.11)
    pin=pin.cut(box(x-2,x+2,-a-4,r-1.1,-.35,.35))
    return pin.translate((0,yy,z))
def window(x,yy,z):
    return box(x-1.38,x+1.38,yy-9,yy+9,z-1.34,z+1.34)
def thru(left,right,yy,z,r=3.75):
    # broad head at negative X. Cross window on positive side.
    x=right+1.54
    s=cx(r,left-.6,x+3.15,yy,z).union(cx(r+2,left-3.1,left-.3,yy,z))
    return s.faces('>X').edges().chamfer(.45).cut(window(x,yy,z)),clip_x(x,yy,z,r)
