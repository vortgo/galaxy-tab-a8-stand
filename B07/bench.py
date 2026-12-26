"""Kinematic and accessibility screens, prior to physical tests."""
from check07 import *
from trimesh.collision import CollisionManager
def check_gears():
    a.matrices=pose;a.geo=geom
    f,p=a.cm(['fork']),a.cm(['tilt'])
    clear=[]
    for t in np.linspace(0,30,301):
        d=pose(160,t,0)
        f.set_transform('fork',d['head']);p.set_transform('tilt',d['drive'])
        clear.append(f.min_distance_other(p))
        # Deliberately introduce a 2 degree error at the pinion in both directions.
        for theta in [-2,2]:
            p.set_transform('tilt',d['drive']@rot(math.radians(theta),X))
            assert f.in_collision_other(p),(theta,t)
    print('301 nominal inclinations, min and max nearest tooth gap mm',min(clear),max(clear))
    print('All 602 incorrect phase controls collided as expected.')
    for z in [48,36]:
        r=z*b.M/2
        print('equivalent wheel teeth',z,'pitch radius',r,'force N (tablet only, T=0)',.508*9.81*41.45/r)
def probe():
    # Deliberately conservative round fingertip approaching from the right
    # and gripping diametrically opposed patches of the knurl.
    a.matrices=pose;a.geo=geom
    finger=tm.creation.icosphere(subdivisions=2,radius=8)
    f=CollisionManager();f.add_object('tip',finger)
    for name,r in [('drive',16),('lift',18)]:
        exc=[s for s,(m,g) in geom.items() if g==name+'Knob']
        parts=[s for s in geom if s not in exc and not s.startswith('tick')]
        m=a.cm(parts)
        worst=np.full(24,999.)
        touched=[set() for i in worst]
        for q,h in [(0,120),(90,148),(0,200),(90,200)]:
            for t in range(0,31,5):
                for pull in (0,3.2):
                    d=pose(h,t,q,pull if name=='lift' else 0,pull if name=='drive' else 0)
                    for n in parts:m.set_transform(n,d[geom[n][1]])
                    at=d[name+'Knob'][:3,3]
                    for i in range(len(worst)):
                        theta=math.radians(15*i)
                        point=at+np.array([40+pull*0,(r+8)*math.cos(theta),(r+8)*math.sin(theta)])
                        f.set_transform('tip',tr(point))
                        val,obj=f.min_distance_other(m,return_names=True)
                        if val < worst[i]:worst[i]=val
                        if val<.01:touched[i].add(obj[1])
        print(name,'16 mm probe clearance for opposed positions / directions from rear round to top, degrees')
        for i in range(12):
            print('%3d  %.2f  %.2f'%(i*15,worst[i],worst[i+12]),','.join(touched[i]|touched[i+12]))
if __name__=='__main__':check_gears();probe()
