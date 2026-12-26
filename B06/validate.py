"""Numerical samples on the same meshed solids shown by the browser."""
from hub import *
sys.path.insert(0,str(root.parent/'B05'))
import balance as bal
import check as old
a,tr=old.a,old.tr
geom=old.load(json.loads((root/'geometry.json').read_text()))
def pose(h,t,q,height_open=0,tilt_open=0,key=0,install=0,twist=None):
    d=old.pose(h,t,q,height_open,tilt_open,0)
    for g in d:
        if g!='base':d[g]=tr((0,-SHIFT,0))@d[g]
    for g in ('head','screen'):
        d[g]=d[g]@tr((0,0,L-54+(install if g=='screen' else 0)))
    if twist is None:twist=LOCK if key==0 else 0
    d['key']=d['head']@tr((0,24,-key))@old.rot(math.radians(twist),Z)@tr((0,-24,0))
    return d
def dimensions():
    v={'B05':old.dimensions(old.after,old.pose),'B06':old.dimensions(geom,pose)}
    v['B06']['carrier_cm3']=round(v['B06']['carrier_cm3']+geom['keeper'][0].volume/1000,2)
    for name,l,diam in [('B05',54,74),('B06',L,79)]:
        v[name].update(pivot_mm=l,diameter_mm=diam,tablet_torque_Nm=round(.508*9.81*(l+3.45)*.001,4))
    print(json.dumps(v,indent=2));(root/'dimensions.json').write_text(json.dumps(v,indent=2))
def tests():
    a.matrices=pose;a.geo=geom
    assert all(geom[n][0].is_volume for n in ('09','08','fork','keeper','slide'))
    problems=0
    def verify(*args):
        nonlocal problems
        problems+=a.verify(*args)
    verify('Bayonet insertion at -15° then turn to 0°', ['fork'],['09'],[(172,0,-15,0,0,0,i) for i in np.linspace(20,0,81)]+[(172,0,q) for q in np.linspace(-15,0,61)])
    verify('Rotate in bearing with retracted pin',a.labels('head','key'),a.labels('screen'),[(172,0,q,0,0,STROKE) for q in np.linspace(0,90,361)])
    verify('Insert plunger then fit transverse keeper', ['fork','09'],['08'],[(172,0,0,0,0,i) for i in np.linspace(25,0,101)])
    verify('Plunger travel at detents',a.labels('head','screen'),['08'],[(172,0,q,0,0,k) for k in np.linspace(0,STROKE,35) for q in (0,90)])
    verify('Twist lock through 60°',['fork','keeper','09'],['08'],[(172,0,q,0,0,0,0,t) for q in (0,90) for t in np.linspace(0,LOCK,121)])
    body,peg=a.cm(['fork','08']),a.cm(['keeper'])
    p=pose(172,0,0,0,0,0,0,0)
    body.set_transform('08',p['key']);body.set_transform('fork',p['head'])
    for dx in np.linspace(-24,0,97):
        peg.set_transform('keeper',p['head']@tr([dx,0,0]))
        assert not peg.in_collision_other(body)
    print('Insert keeper through plunger and shell 97 {}')
    verify('Cross key and dogs',['09'],['11','12','13','14','case'],[(160,0,0)])
    verify('Carrier vs tilt gear',['fork','keeper','08','09'],['pivot','quadrant','endcap','pivot_outer'],[(160,t,0) for t in range(31)])
    verify('Keeper vs body',['keeper'],['fork'],[(160,0,0)])
    verify('Slider vs rail',a.labels('fixed'),a.labels('slide','lift','drive','liftKnob','driveKnob'),[(h,0,0) for h in range(120,201)])
    positions=[(h,t,q) for q,start in [(0,120),(90,148)] for h in range(start,201,4) for t in range(31)]
    positions+=[(h,t,q,0,0,STROKE) for h in (172,200) for t in range(0,31,5) for q in range(91)]
    verify('Carrier vs drives and base',a.labels('base','fixed','slide','drive','driveKnob','lift','liftKnob'),a.labels('head','screen','key','tilt'),positions)
    verify('Rack vs pinion',['rack'],['lift'],[(h,0,0) for h in np.linspace(120,200,401)])
    verify('Tilt vs pinion',['tilt'],['quadrant'],[(160,t,0) for t in np.linspace(0,30,151)])
    verify('Knobs vs carrier while adjusting',a.labels('driveKnob','liftKnob'),a.labels('head','screen','key','tilt'),[(h,t,q,u,v,0) for q,h in ((0,120),(90,148)) for t in range(31) for u,v in [(3.2,0),(0,3.2)]])
    # Negative controls deliberately model an obstruction. Test both sides of the arc.
    for title,part,poses in [('engaged pin','08',[(172,0,q) for q in (2,45,88)]),('guide stops','08',[(172,0,q,0,0,STROKE) for q in (-2,92)]),('lug pullout','fork',[(172,0,q,0,0,0,1.5) for q in range(0,91,5)])]:
        left,right=a.cm([part]),a.cm(['09'])
        for p in poses:
            d=pose(*p)
            left.set_transform(part,d[geom[part][1]]);right.set_transform('09',d['screen'])
            assert left.in_collision_other(right),(title,p)
        print('Expected obstruction present:',title,len(poses))
    key,keeper=a.cm(['08']),a.cm(['keeper'])
    locked=pose(172,0,0,0,0,1.2,0,LOCK)
    keeper.set_transform('keeper',locked['head']);key.set_transform('08',locked['key'])
    assert key.in_collision_other(keeper)
    print('Expected obstruction present: no withdrawal when locked')
    print('Unexpected contact pairs',problems)
    if problems:raise RuntimeError('interference')
if __name__=='__main__':dimensions();tests()
