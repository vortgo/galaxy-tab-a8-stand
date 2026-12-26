from check08 import *
def verify():
    a.matrices=pose;a.geo=geom
    f,p=a.cm(['fork']),a.cm(['tilt'])
    clear=[]
    for t in np.linspace(0,45,451):
        d=pose(160,t,0)
        f.set_transform('fork',d['head']);p.set_transform('tilt',d['drive'])
        clear.append(f.min_distance_other(p))
        for theta in [-2,2]:
            p.set_transform('tilt',d['drive']@rot(math.radians(theta),X))
            assert f.in_collision_other(p),(theta,t)
    print('451 samples, minimum/maximum nominal gear clearance mm',min(clear),max(clear))
    print('902 off-phase controls collided as expected.')
    for left,right in [('08','rail'),('08','rack'),('08','slide'),('fork','sideplate'),('fork','slide'),('11','rail'),('saddle','rail'),('latch','rail'),('jaw','rail'),('device','rail')]:
        if left=='11':continue
        L=a.labels('device') if left=='device' else [left]
        l,r=a.cm(L),a.cm([right])
        clear=[]
        for h,q in ((120,0),(148,90),(172,0),(172,90),(200,90),(200,0)):
            for k in ([0,3.4] if h>=172 else [0]):
                d=pose(h,45,q,0,0,k)
                for n in L:l.set_transform(n,d[geom[n][1]])
                r.set_transform(right,d[geom[right][1]])
                clear.append(l.min_distance_other(r))
        print(left,right,'at 45 deg, min sampled gap mm',round(min(clear),3));assert min(clear)>0
    # Check travel limit independent of the detent in the knob.
    shell,plate=a.cm(['fork']),a.cm(['sideplate'])
    def collides(t):
        d=pose(160,t,0)
        shell.set_transform('fork',d['head']);plate.set_transform('sideplate',d['slide'])
        return shell.in_collision_other(plate)
    for angle,sign in [(0,-1),(45,1)]:
        lo,hi=0.,2.
        assert not collides(angle) and collides(angle+hi*sign)
        for i in range(12):
            m=(lo+hi)/2
            if collides(angle+sign*m):hi=m
            else:lo=m
        print('detent',angle,'deg, geometric stop at',round(angle+sign*hi,3))
    s=bal.s;s.rho=.00090
    s.meshes={n:(g,m) for n,(m,g) in geom.items()};s.by_group=s.upper()
    support=s.representation(s.cfg['mini'])
    data=[]
    for q,start in [(0,120),(90,148)]:
        for h in range(start,201,4):
            for t in range(0,46,5):
                d=pose(h,t,q)
                top=s.rho*sum(d[g]@v for g,v in s.by_group.items())+508*d['screen']@np.array([0,0,3.45,1])
                total=s.body(top,'mini')+s.slab('mini',350)
                mom=(total[3]*support-total[:2]@s.n.T)*9.81e-6
                edge=np.array([(d['screen']@[x,y,6.9,1])[:3] for x in (-113.4,113.4) for y in (-71,71)])
                force=-d['screen'][:3,2]
                arm=(edge[:,2,None]*(force[:2]@s.n.T)+force[2]*(support-edge[:,:2]@s.n.T)).max(axis=0)
                data.append((q,h,t,min(mom),min(mom/np.maximum(arm,.00001))*1000))
    print(len(data),'poses, 360 directions per pose, base 350g, effective density .90 g/cm3')
    for limit in [30,45]:
        r=np.array([v for v in data if v[2]<=limit])
        print('0..',limit,'min moment Nm',round(min(r[:,3]),4),'min critical press N',round(min(r[:,4]),4),'at q,h,t',r[r[:,4].argmin(),:3])
        assert min(r[:,3])>0
if __name__=='__main__':verify()
