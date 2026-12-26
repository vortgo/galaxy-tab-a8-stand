from qc10 import *
names=set(ts)
def ids(a,b):
    return {f'{i:02}' for i in range(a,b+1)}
def listing(s):
    if isinstance(s,str):return set(s.split())
    return set(s)
def group(*keys):
    return {k for k,g in groups.items() if g in keys}
def test(label,s,v,poses,expected=False):
    a=listing(s);b=listing(v)
    assert not (a&b),a&b
    A=mgr(a); B=mgr(b)
    errors={}
    for i,p in enumerate(poses):
        place(A,p);place(B,p)
        hit,ps=A.in_collision_other(B,return_names=True)
        if expected and not hit:errors.setdefault('No stop',[]).append(i)
        if not expected and hit:
            for pair in ps:errors.setdefault(pair,[]).append(i)
    print(label,i+1,{str(k):(min(z),max(z)) for k,z in errors.items()} if errors else 'OK',flush=True)
    stats.append((label,i+1,len(errors)))
def shift(p,names,vec,local=None):
    if local is not None:vec=p[local][:3,:3]@vec
    for n in listing(names):p[n]=tr(vec)@p[n]
    return p
stats=[]
holder=ids(25,36)
screen=holder|group('tablet')
body=ids(1,21)
def sweep():
    test('Set height','01 02 03 04',ids(5,16),(at(h,0,0,height_open=3.2) for h in np.linspace(120,200,401)))
    test('Rack mesh over one pitch','02','13',(at(h) for h in np.linspace(120,124,101)))
    test('Travel stops','02','07',[at(h) for h in (118,202)],True)
    test('Set tilt',ids(22,24),body-{'21'},(at(172,t,0,tilt_open=3.2) for t in np.linspace(0,45,181)))
    test('Stops on sector','22','06',[at(t=t) for t in (-1.5,46.5)],True)
    test('Lower knob','15','06 14 16',(at(h=h,height_open=r) for h in range(120,201,4) for r in [0,1.3,3.2]))
    test('Upper knob','19','06 18 20',(at(t=t,tilt_open=r) for t in range(0,46,5) for r in [0,1.3,3.2]))
    test('Rotation indexing','23','22 24 25 05 02',(at(172,t,q,key=k) for q in (0,90) for t in range(0,46,5) for k in np.linspace(0,3.4,8)))
    test('Rotate',screen,body|ids(22,24),(at(h,t,q,key=3.4) for h in [172,200] for t in range(0,46,5) for q in range(0,91,2)))
    test('Locked settings',screen,body,(at(h,t,q) for q in [0,90] for t in range(0,46,5) for h in range(120 if not q else 148,201,4)))
    test('Portrait lock','23','25',[at(q=q) for q in (3,87)],True)
def insert():
    test('Empty guide at installation','25','22',(shift(at(q=-15),'25',(0,0,r),'25') for r in np.linspace(24,0,49)))
    test('Bayonet twist','25','22',(at(q=q) for q in np.linspace(-15,0,61)))
    test('Upper rail from above','26','25 27',(shift(at(op=1),'26',(0,s,0),'25') for s in np.linspace(45,0,91)))
    test('Lower rail from below','27','25 26',(shift(at(op=1),'27',(0,-s,0),'25') for s in np.linspace(45,0,91)))
    test('Links from rear','28 31','25 26 27',(shift(at(op=1),'28 31',(0,0,-s),'25') for s in np.linspace(20,0,41)))
    test('Cover from right','06','05 13 22 18',(shift(at(t=0),'06',(s,0,0)) for s in np.linspace(38,.05,77)))
    test('Upper pinion from right','18','05 22',(shift(at(t=0),'18',(s,0,0)) for s in np.linspace(36,0,73)))
    test('Axle at height 160','14','05 06 13 02',(shift(at(h=160),'14',(-s,0,0)) for s in np.linspace(82,0,83)))
    test('Install fork before cover','22 23 24 25','05 02 13 14',(shift(at(h=160,t=0),'22 23 24 25',(0,-s,0)) for s in np.linspace(80,0,81)))
    test('Lower gear through front','13','05 02',(shift(at(h=160,t=0),'13',(0,-s,0),'05') for s in np.linspace(42,0,85)))
    test('Slide over rack without lower gear + lower stop','05 06 09 22 23 24 18','02',(at(h,0,0) for h in range(260,157,-1)))
def motion():
    def loading():
        for args in [(1,1,1.2*x,6*x,0) for x in np.linspace(0,1,31)]+[(1,1,1.2+12.3*x,6,0) for x in np.linspace(0,1,62)]+[(1,1,13.5,6,30*x) for x in np.linspace(0,1,61)]:
            p=at(op=1)
            for k in group('tablet'):p[k]=p['25']@st.pose(*args)['tablet']
            yield p
    test('Tablet insertion',group('tablet'),holder,loading())
    test('Closing stroke','26 27',holder-{'26','27','34'}|ids(22,24)|group('tablet'),(at(op=k) for k in np.linspace(0,1,101)))
    test('Lever stroke','28 31',ids(22,36)-{'28','31'}|group('tablet'),(at(op=k) for k in np.linspace(0,1,101)))
    test('Tab released, hook end clearance','34','26 27 28',(at(op=k,ul=1) for k in np.linspace(0,1,101)))
    test('Closed and ready detents','34','26',[at(op=0),at(op=1)])
    test('Detents resist 1.8 mm','34','26',[at(op=.1),at(op=.9)],True)
if __name__=='__main__':
    for action in sys.argv[1:] or ['insert','motion','sweep']:globals()[action]()
    print('Total',sum(x[1] for x in stats),'failed',sum(x[2] for x in stats))
    assert not sum(x[2] for x in stats)
