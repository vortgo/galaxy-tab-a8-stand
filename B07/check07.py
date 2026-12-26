from common import *
import validate as prev
from validate import a,old,bal
import trimesh as tm
geom=old.load(json.loads((root/'geometry.json').read_text()))
def pose(h,t,q,height_open=0,tilt_open=0,key=0,install=0,twist=None):
    d=prev.pose(h,t,q,height_open,tilt_open,key,install,twist)
    d['lift']=d['slide']@tr((0,lift_y,-42))@rot(-(h-120)/R,X)
    d['drive']=d['slide']@tr((0,dy,dz))@rot(math.radians(t*3),X)
    d['liftKnob']=d['lift']@tr((height_open,0,0))
    d['driveKnob']=d['drive']@tr((tilt_open,0,0))
    for g in d:
        if g!='base':d[g][1,3]+=base_move
    return d
def dimensions():
    v={}
    for name,obj,mat in (('B06',prev.geom,prev.pose),('B07',geom,pose)):
        r=old.dimensions(obj,mat)
        r['carrier_cm3']=round(r['carrier_cm3']+obj['keeper'][0].volume/1000,2)
        d=mat(160,0,0)
        ref=d['screen'][:3,3]
        p={n:tm.transform_points(m.vertices,d[g])-ref for n,(m,g) in obj.items() if g not in ('base','fixed','screen')}
        r['wheel_gap_mm']=round(float(np.linalg.norm(d['drive'][:3,3]-d['lift'][:3,3])-34),3)
        r['reducer_span_x_mm']=round(float(max(u[:,0].max() for u in p.values())-min(u[:,0].min() for u in p.values())),2)
        r['right_of_center_mm']=round(float(max(u[:,0].max() for u in p.values())),2)
        r['top_rel_pivot_mm']=round(float(max(u[:,2].max() for u in p.values())),2)
        r['bottom_rel_pivot_mm']=round(float(min(u[:,2].min() for u in p.values())),2)
        v[name]=r
    print(json.dumps(v,indent=2));(root/'dimensions.json').write_text(json.dumps(v,indent=2))
def tests(full=False):
    a.matrices=pose;a.geo=geom
    issues=0
    def verify(*args):
        nonlocal issues
        issues+=a.verify(*args)
    assert all(geom[n][0].is_volume for n in ('09','08','fork','keeper','slide','rail','tilt','sideplate'))
    v=[(160,t,0) for t in np.linspace(0,30,301 if full else 61)]
    verify('Tilt vs carrier',['tilt'],['fork'],v)
    verify('Pinion vs housing and bearing',['tilt'],['sideplate','slide','driveCrown'],v)
    verify('Carrier vs housing',['fork','pivot'],['slide','sideplate'],v)
    verify('Pivot vs carrier',['pivot'],['fork'],v)
    verify('Carrier and post when locked',a.labels('fixed'),['fork','08','keeper','09','11','12','case'],[(h,t,q) for q,h in ((0,120),(90,148)) for t in range(31)])
    verify('Unlocked plunger and post',a.labels('fixed','slide'),['08','fork','keeper'],[(172,t,0,0,0,STROKE) for t in range(31)])
    verify('Carriage vs post and rack',a.labels('fixed'),a.labels('slide','lift','drive','liftKnob','driveKnob'),[(h,0,0) for h in np.linspace(120,200,401 if full else 41)])
    verify('Lift and carriage',['slide','sideplate','backplate','liftCrown'],['lift','liftShaft'],[(h,0,0) for h in np.linspace(120,200,81)])
    verify('Crown for tilt',['driveCrown'],a.labels('driveKnob'),[(160,t,0,0,x) for t in range(0,31,5) for x in [0,1.3,2.7]])
    verify('Crown for lift',['liftCrown'],a.labels('liftKnob'),[(h,0,0,x) for h in range(120,201,4) for x in [0,1.3,2.7]])
    verify('Knob vs pinion',['tilt'],a.labels('driveKnob'),[(160,t,0,0,x) for t in range(0,31,5) for x in [0,1.3,3.2]])
    verify('Pivot cap and drive crowns',['endcap','hub_spot'],a.labels('driveKnob','liftKnob')+['driveCrown','liftCrown'],v)
    verify('Lift vs knob clearance',a.labels('liftKnob'),a.labels('driveKnob'),[(h,t,0) for h in range(120,201,4) for t in range(0,31,5)])
    positions=[(h,t,q) for q,start in [(0,120),(90,148)] for h in range(start,201,4 if full else 20) for t in range(0,31,1 if full else 5)]
    positions+=[(h,t,q,0,0,STROKE) for h in ((172,200) if full else (172,)) for t in range(0,31,5 if full else 15) for q in range(0,91,1 if full else 10)]
    verify('Moving head',a.labels('base','fixed','slide','drive','driveKnob','lift','liftKnob'),a.labels('head','screen','key','tilt'),positions)
    if full:
        verify('Knobs vs carrier while adjusting',a.labels('driveKnob','liftKnob'),a.labels('head','screen','key','tilt'),[(h,t,q,u,v,0) for q,h in ((0,120),(90,148)) for t in range(31) for u,v in [(3.2,0),(0,3.2)]])
        verify('Rotation in carrier',a.labels('head','key'),a.labels('screen'),[(172,0,q,0,0,STROKE) for q in np.linspace(0,90,361)])
        verify('Twist and pull at 172',a.labels('fixed','slide','head','screen'),['08'],[(172,t,q,0,0,k,0,w) for t in range(0,31,5) for q in (0,90) for k,w in ([(0,i) for i in range(0,61,5)]+[(s,0) for s in np.linspace(0,STROKE,11)])])
    print('Unexpected contact pairs',issues)
    if issues:raise RuntimeError('interference')
if __name__=='__main__':dimensions();tests('--full' in sys.argv)
