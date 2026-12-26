"""Sample motion in the conceptual viewer. Not verification of printed fit or strength."""
from mechanics import *
from trimesh.collision import CollisionManager
record=json.loads((root/'geometry.json').read_text())
geo={}
for name,g,hide,c,raw in record:
    vv=np.frombuffer(gzip.decompress(base64.b64decode(raw)),dtype='<i2').reshape(-1,3)*.01
    geo[name]=(tm.Trimesh(vv,np.arange(len(vv)).reshape(-1,3),process=False),g)
def matrices(h,t,q,height_open=0,tilt_open=0,key=0):
    a=tr([0,0,h]);p=a@rot(-radians(t),X);f=p@rot(pi/2,X)@tr([0,0,57])
    z=a@tr([0,B,-34])@rot((h-120)/R,X)
    v=a@tr([0,D,0])@rot(3*radians(t),X)
    return dict(fixed=np.eye(4),slide=a,tilt=p,head=f,screen=f@rot(-radians(q),Z),
                key=f@tr([0,key,0]),lift=z,drive=v,liftKnob=z@tr([height_open,0,0]),
                driveKnob=v@tr([tilt_open,0,0]))
def cm(names):
    val=CollisionManager()
    for n in names:val.add_object(n,geo[n][0])
    return val
def verify(title,left,right,poses):
    l,r=cm(left),cm(right)
    hits={}
    for i,pose in enumerate(poses):
        d=matrices(*pose)
        for group,ids in [(l,left),(r,right)]:
            for n in ids:group.set_transform(n,d[geo[n][1]])
        for pair in l.in_collision_other(r,return_names=True)[1]:
            if pair not in hits:hits[pair]=[0,i]
            hits[pair][0]+=1
    print(title,len(poses),hits,flush=True)
    return len(hits)
def labels(*groups):
    return [n for n,(m,g) in geo.items() if g in groups]
def run():
    issues=0
    issues+=verify('rack / lift',['rack'],['lift'],[(h,0,0) for h in np.linspace(120,200,401)])
    issues+=verify('tilt gears',['tilt'],['quadrant'],[(160,t,0) for t in np.linspace(0,30,151)])
    issues+=verify('tilt lock',['driveCrown'],labels('driveKnob'),[(160,t,0,0,x) for t in range(0,31,5) for x in (0,1.3,2.7)])
    issues+=verify('height lock',['liftCrown'],labels('liftKnob'),[(h,0,0,x) for h in range(120,201,4) for x in (0,1.3,2.7)])
    issues+=verify('carriage vs rail',labels('fixed'),labels('slide','lift','drive','liftKnob','driveKnob'),
                   [(h,10,0) for h in range(120,201)])
    issues+=verify('turn and tilt vs post',labels('fixed','slide','drive','driveKnob','lift','liftKnob'),labels('head','screen','key','tilt'),
          [(h,t,0) for h in [120,160,200] for t in range(31)]+[(172,t,q,0,0,16) for t in [0,15,30] for q in range(0,91,2)]+[(148,t,90) for t in range(31)])
    issues+=verify('dial spacing',labels('liftKnob'),labels('driveKnob'),[(h,t,0) for h in range(120,201,4) for t in range(0,31,5)])
    issues+=verify('upper shaft and sector',labels('drive','driveKnob'),['quadrant'],[(160,t,0) for t in range(31)])
    print('issues',issues)
if __name__=='__main__':run()
