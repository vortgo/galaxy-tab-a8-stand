from cradle import *
import check07 as prev
from angle45 import PX,PY
from check07 import tm,a,bal,old,tr,rot
geom=old.load(json.loads((root/'geometry.json').read_text()))
for n in ('case','camera','display'):geom[n]=(geom[n][0],'device')
def pose(h,t,q,height_open=0,tilt_open=0,key=0,turn=180,pull=0,slide=0,dx=0,dz=0,bar=0,cotter=0):
    d=prev.pose(h,t,q,height_open,tilt_open,key)
    pinAngle=60 if key==0 else 0
    d['key']=d['head']@tr((PX,PY,-key))@rot(math.radians(pinAngle),Z)@tr((-PX,-PY,0))
    w=d['screen']
    d['jaw']=w@tr((-slide,0,0))
    d['device']=w@tr((dx,0,dz))
    d['latch']=w@tr((lockx,pull,lockz))@rot(math.radians(turn),Y)@tr((-lockx,0,-lockz))
    return d
def over_bezel(shapes):
    # Mask a full-width rounded outline by the cross section just below the top bevel.
    area=0
    z=8.2
    for shape in shapes:
        cut=tm.intersections.mesh_plane(shape,[0,0,1],[0,0,z])[:,:,:2]
        if len(cut)==0: continue
        x,y=cut[:,:,0],cut[:,:,1]
        for x0 in np.arange(-123.4+.01,123.4,.02):
            rows=(x[:,0]>x0)!=(x[:,1]>x0)
            if not rows.any():continue
            u,v=x[rows],y[rows]
            coords=np.sort(v[:,0]+(x0-u[:,0])*(v[:,1]-v[:,0])/(u[:,1]-u[:,0]))
            half=80.95-8.5+math.sqrt(8.5**2-max(abs(x0)-(123.4-8.5),0)**2)
            spans=np.clip(coords,-half,half).reshape(-1,2)
            area+=np.sum(spans[:,1]-spans[:,0])*.02
    return round(float(area),1)
def measures():
    results={}
    for name,obj,f,fn in [('B07',prev.geom,['11','12','13','14'],prev.pose),('B08',geom,['saddle','jaw','bar','keeperBar','latch','camPin'],pose)]:
        vol=sum(obj[n][0].volume for n in f)/1000
        allv=np.vstack([obj[n][0].vertices for n in f])
        print(name,'cm3',round(vol,2),'extents',np.ptp(allv,axis=0))
        cover=over_bezel([obj[n][0] for n in f])
        print('Bezel overlap area, mm2, section z8.2',cover)
        allv=np.vstack([allv,obj['case'][0].vertices])
        zs=[]
        for h,qs in [(120,[0]),(148,[90]),(172,range(91))]:
            mn=min(float((allv@fn(h,0,q)['screen'][2,:3]+fn(h,0,q)['screen'][2,3]).min()) for q in qs)
            zs.append(round(mn-16,2))
        print('Z over base (landscape, vertical, turn) mm:',zs)
        results[name]=dict(covered_mm2=cover,frame_cm3=round(float(vol),2),extent_mm=np.ptp(allv,axis=0).round(2).tolist(),above_plate=zs)
    bal.s.rho=.00090
    b7=bal.trials('mini',prev.geom,prev.pose);b8=bal.trials('mini',geom,pose)
    print('Mass excluding plate',b7['upper_mass'],b8['upper_mass'])
    results['B07']['upper_g']=b7['upper_mass'];results['B08']['upper_g']=b8['upper_mass']
    results['balance_vs_B07']=bal.metrics(b7,350,b8,350)
    print('balance vs B07',results['balance_vs_B07'])
    (root/'dimensions.json').write_text(json.dumps(results,indent=2))
def tests(full=False):
    a.matrices=pose;a.geo=geom
    issues=0
    def verify(*args):
        nonlocal issues
        issues+=a.verify(*args)
    st=(172,0,0,0,0,0)
    names=['saddle','jaw','bar','keeperBar','latch','camPin']
    verify('Skin and camera',names,a.labels('device'),[st])
    verify('Frame vs turntable',names,['09','fork','08','keeper'],[(172,0,q,0,0,3.4) for q in range(91)])
    verify('Key',['saddle','jaw'],['bar','keeperBar'],[st])
    verify('Slider, both positions', ['jaw'],['saddle','bar','keeperBar','09','case','camera','display','latch','camPin'],[(*st,0,withdraw,s) for s in np.linspace(0,travel,49)])
    # Insert tablet with 5 mm shift to left, then slide it under fixed clips.
    loading=[(*st,0,withdraw,travel,-5,z) for z in np.linspace(34,0,69)]+[(*st,0,withdraw,travel,x,0) for x in np.linspace(-5,0,26)]
    verify('Device insertion',a.labels('device'),names+['09'],loading)
    locs=[(*st,u,0,s) for s in (0,travel) for u in range(181)]
    verify('Cam 180 deg',['latch','camPin'],[n for n in geom if n not in ['latch','camPin']],locs)
    verify('Axle insert before jaw',['latch'],['saddle','bar','09','fork'],[(*st,0,y,0) for y in range(0,92)])
    verify('Keeper and axle',['camPin'],['latch'],[st])
    pos=[(h,t,q) for q,start in [(0,120),(90,148)] for h in range(start,201,4 if full else 20) for t in range(0,46,1 if full else 5)]
    pos+=[(h,t,q,0,0,3.4) for h in ((172,200) if full else (172,)) for t in range(0,46,5 if full else 15) for q in range(0,91,1 if full else 10)]
    if full:
        verify('Angular drive, whole range', ['fork'],['tilt','sideplate','slide','driveCrown','pivot'],[(160,t,0) for t in np.linspace(0,45,451)])
        verify('Tilt indexing', ['driveCrown'],a.labels('driveKnob'),[(160,t,0,0,x) for t in range(0,46,5) for x in (0,1.3,3.2)])
        verify('Key travel',a.labels('fixed','slide','head','screen'),['08'],[(172,t,q,0,0,k) for t in range(0,46,5) for q in (0,90) for k in np.linspace(0,3.4,11)])
        verify('Full bayonet arc',['08','keeper','fork'],['09'],[(172,45,q,0,0,3.4) for q in np.linspace(0,90,361)])
    verify('Frame vs stand',a.labels('base','fixed','slide','drive','driveKnob','lift','liftKnob','tilt'),names+a.labels('device'),pos)
    # Geometric keep-outs approximate the layout. Not manufacturing data.
    zones={'keys':(-96,-26,79,92,-2,10),'USB':(122,151,-11,11,-4,12),'light':(117,126,13,23,5,11),
        'micL':(-130,-120,-8,8,0,8),'selfie':(-11,11,71,82,5,9),'topMic':(16,31,78,88,0,8)}
    for q in [-1,1]:
        for y in [-53,53]:zones['speaker%d_%d'%(q,y)]=(q*123-4,q*123+4,y-13,y+13,0,8)
    for n,vals in zones.items():a.geo[n]=(mesh(box(*vals)),'device')
    verify('Control zones, closed',list(zones),names,[st])
    for n in zones:a.geo.pop(n)
    # Verify both blocks actually stop the slide.
    pin,jaw=a.cm(['latch']),a.cm(['jaw'])
    for s,off in [(2,0),(10,0),(6,0)]:
        d=pose(*st,180,off,s)
        jaw.set_transform('jaw',d['jaw'])
        pin.set_transform('latch',d['latch'])
        assert pin.in_collision_other(jaw),(s,off)
    print('Expected obstructions present. 3 negative controls')
    # Cam and bridge retainers must block axial extraction as well.
    for moving,fixed,g,vec in [(['camPin'],['saddle'],'latch',(0,4,0)),(['keeperBar'],['saddle'],'screen',(-4,0,0))]:
        l,r=a.cm(moving),a.cm(fixed)
        d=pose(*st)
        l.set_transform(moving[0],d['screen']@tr(vec)@np.linalg.inv(d['screen'])@d[g])
        r.set_transform(fixed[0],d['screen'])
        assert l.in_collision_other(r)
    print('Axial withdrawal blocked with both keepers installed')
    print('Unexpected contact pairs',issues)
    if issues:raise RuntimeError('interference')
if __name__=='__main__':measures();tests('--full' in sys.argv)
