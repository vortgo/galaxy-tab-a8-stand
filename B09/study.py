"""B09 isolated study. XY in the tablet, +Z towards the user. No production exports."""
import sys,math,gzip,json,base64
import numpy as np
from pathlib import Path
path=Path(__file__).parent.resolve()
sys.path.insert(0,str(path.parent/'B08'))
from cradle import slab,box,cz,WP,m,mesh,Z
from trimesh.transformations import rotation_matrix as rot,translation_matrix as tr
import trimesh as tm
from trimesh.collision import CollisionManager
parts={}
def add(name,g,color,s):
    t=mesh(s)
    assert t.is_volume,name
    parts[name]=(t,g,color)
def capsule(ax,ay,bx,by,w,z0=-8.5,z1=-.35):
    return WP(origin=(0,0,z0)).center((ax+bx)/2,(ay+by)/2).slot2D(math.hypot(ax-bx,ay-by)+w,w,math.degrees(math.atan2(by-ay,bx-ax))).extrude(z1-z0)
def yoke(upper):
    u,v=m.U,m.V
    back=slab(u-12,u+3,v-12,v+3,-8.5,-.1,5.5)
    zlip=7.5 if upper else 8.35
    outside=slab(u-12,u+3,v-12,v+3,-8.5,zlip+2.35,5.5)
    cup=outside.cut(slab(u-30,u,v-30,v,-9,zlip,2.4)).cut(slab(u-30,u-3,v-30,v-3,zlip-.1,12,4.7))
    cup=back.union(cup.faces('>Z').edges().chamfer(.45))
    edge=capsule(75,41,117.7,75.2,12).union(cup)
    beam=slab(-81,81,35,47,-8.5,-.35,5)
    rail=beam.union(edge).union(edge.mirror('YZ'))
    for side in (-1,1):
        x=(79.45 if upper else 55.8)*side
        y=-9 if upper else 3
        leg=slab(x-6,x+6,y-6,43,-8.5,-.35,2.25)
        leg=leg.cut(slab(x-3.85,x+3.85,y-2.42,y+2.42,-10,1,2.4))
        rail=rail.union(leg)
    if upper:
        rail=rail.cut(slab(-121,-88,49,78.5,-3.3,1,3))
    else:
        rail=rail.cut(box(48,55.7,19.1,25.9,-9,1)).mirror('XZ')
    return rail
def build():
    for n,g,h,r,s in json.loads((path.parent/'B08/geometry.json').read_text()):
        if n not in ['case','camera','display']:continue
        v=np.frombuffer(gzip.decompress(base64.b64decode(s)),dtype='<i2').reshape(-1,3)*.01
        parts[n]=(tm.Trimesh(v,np.arange(len(v)).reshape(-1,3)),'tablet',''.join('%02x'%round(i*255) for i in r))
    add('upper','high','414952',yoke(True))
    add('lower','low','343b44',yoke(False))
    support=slab(-90,90,-17,17,-12.6,-9,6)
    support=support.union(cz(28,-12.6,-1.2)).cut(cz(7,-14,0))
    for k in (-1,1):
        for x,h in ((55.8,7.4),(79.45,13.4)):
            support=support.cut(slab(k*x-4.1,k*x+4.1,-h,h,-14,-8,3.8))
            for a in [-1,1]:
                j=k*x+a*8.15
                support=support.union(slab(j-1.6,j+1.6,-13,13,-10,-1,1.25))
        support=support.cut(cz(2.85,-14,-8,44*k,0))
    support=support.union(slab(40,52,-30,0,-12.6,-9,3))
    support=support.union(slab(40,48,-28,-16,-9.6,-1.8,1.4).cut(box(38,51,-25.8,-19.2,-8,-1)))
    add('guide','fixed','58616b',support)
    lever=capsule(44,0,80,0,9,-17.2,-13.1).cut(cz(2.84,-18,-12,44,0))
    for x in (56,80):
        lever=lever.union(cz(2.1,-13.35,-1.3,x,0))
    for k,g in ((1,'right'),(-1,'left')):
        add('link_'+g,g,'ed762f',lever if k==1 else lever.mirror('YZ'))
        add('axle_'+g,'fixed','242a30',cz(2.52,-17.5,-9.3,k*44,0).union(cz(3.35,-18.3,-17.25,k*44,0)))
    lock=slab(39,55.3,-25.5,-19.5,-7.65,-2.05,.8)
    lock=lock.union(slab(34.6,39.6,-27.5,-17.5,-15,-2.05,1.3))
    add('pawl','lock','f58938',lock)
def pose(opening=0,free=0,rise=0,ang=0,away=0):
    a=math.asin((6*opening-3)/12)
    d=dict(fixed=np.eye(4),high=tr([0,18*opening,0]),low=tr([0,6*opening,0]),lock=tr([-6*free,0,0]))
    d['tablet']=tr([0,6*opening+rise-80.95,away])@rot(math.radians(ang),(1,0,0))@tr([0,80.95,0])
    for k,g in [(1,'right'),(-1,'left')]:
        d[g]=tr([44*k,0,0])@rot(a*k,Z)@tr([-44*k,0,0])
    return d
def validate():
    mgr=CollisionManager()
    for n,(s,g,c) in parts.items():mgr.add_object(n,s)
    tests=[(0,x) for x in np.linspace(0,1,31)]+[(x,1) for x in np.linspace(0,1,101)]
    tests+=[(1,1,1.2*x,6*x,0) for x in np.linspace(0,1,61)]
    tests+=[(1,1,1.2+12.3*x,6,0) for x in np.linspace(0,1,61)]+[(1,1,13.5,6,30*x) for x in np.linspace(0,1,61)]
    problems={}
    for i,p in enumerate(tests):
        d=pose(*p)
        for n,(s,g,c) in parts.items():mgr.set_transform(n,d[g])
        for pair in mgr.in_collision_internal(return_names=True)[1]:
            if parts[pair[0]][1]==parts[pair[1]][1]: continue
            problems.setdefault(pair,[]).append(i)
    for k,v in problems.items():print(k,min(v),max(v),len(v))
    print(len(tests),'poses',len(problems),'conflicts')
    for n,(s,g,c) in parts.items():mgr.set_transform(n,pose(.15,0)[g])
    hits=mgr.in_collision_internal(return_names=True)[1]
    assert ('lower','pawl') in hits,hits
    print('Blocked reverse travel with pawl engaged')
    assert not problems
def export():
    rows=[]
    for n,(s,g,c) in parts.items():
        raw=np.round(s.triangles.reshape((-1,3))*100).astype('<i2').tobytes()
        data=base64.b64encode(gzip.compress(raw,4,mtime=0)).decode()
        rows.append([n,g,[i/255 for i in bytes.fromhex(c)],data])
    (path/'geometry.json').write_text(json.dumps(rows))
if __name__=='__main__':build();export();validate()
