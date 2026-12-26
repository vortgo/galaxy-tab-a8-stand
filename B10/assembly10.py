from qc10 import *
from itertools import combinations
def step():
    d=at()
    A=cq.Assembly(name='B10_SM_X205')
    names=[]
    for n,(g,color,o,note,ex) in meta.items():
        name=n[:2]
        s=moved(shape(name),d[name])
        assert s.isValid(),n
        A.add(s,name='P'+n,color=cq.Color(*(u/255 for u in bytes.fromhex(color))))
        names.append(name)
    A.export('B10.step')
    back=cq.importers.importStep('B10.step').solids().vals()
    print('STEP solids',len(back),flush=True)
    assert len(back)==len(meta)==36 and all(a.isValid() for a in back)
    collisions=count(d)
    for i,j in collisions:
        if i.isdigit() and j.isdigit():
            volume=back[names.index(i)].intersect(back[names.index(j)]).Volume()
            print(i,j,'contact volume mm3',round(volume,6))
            assert volume<1e-5
        else:assert not i.isdigit()
    print('STEP read back and STL collisions OK',flush=True)
def checks():
    for path in [*root.glob('stl/*.stl'),*root.glob('tests/*.stl')]:
        t=tm.load_mesh(path)
        # One connected component, union-find over mesh edges.
        par=list(range(len(t.vertices)))
        def leader(i):
            while par[i]!=i:par[i]=par[par[i]];i=par[i]
            return i
        for i,j in t.edges_unique:par[leader(i)]=leader(j)
        assert len({leader(i) for i in range(len(par))})==1 and t.is_volume and t.is_watertight and abs(t.bounds[0,2])<.0005,(path,t.is_volume)
        assert (t.extents<256).all() and t.area_faces.min()>0,path
    print('36 STL and 12 samples: one connected watertight solid, on bed, positive volume',flush=True)
    zones={'keys':(-96,-26,79,92,-2,10),'USB':(122,151,-11,11,-4,12),'light':(117,126,13,23,5,11),
        'micL':(-130,-120,-8,8,0,8),'selfie':(-11,11,71,82,5,9),'topMic':(16,31,78,88,0,8)}
    for q in [-1,1]:
        for yy in [-53,53]:zones['speaker%d_%d'%(q,yy)]=(q*123-4,q*123+4,yy-13,yy+13,0,8)
    dev=CollisionManager()
    for n,v in zones.items():dev.add_object(n,mesh(box(*v)),at()['25'])
    M=mgr(['26','27','25','34']);place(M,at())
    pairs=M.in_collision_other(dev,return_names=True)[1]
    print('Intersections with approximate device control zones',pairs,flush=True)
    assert not pairs
    # Gravity direction change with stand height and orientation. Estimate only.
    from layout10 import layouts
    grams={}
    for plate in json.load(open('slicing.json'))[1:]:
        ids=[a for a,*_ in layouts[plate['plate']]]
        v=sum(ts[k].volume for k in ids)
        for k in ids:grams[k]=ts[k].volume*plate['grams']/v
    print('Approximate print masses, supports INCLUDED in totals. CoM based on uniform distribution within each part.')
    mass=sum(grams.values())
    com={k:np.r_[ts[k].center_mass,1] for k in grams}
    print('g',mass)
    for load in [0,508]:
        pp=[];cg=[]
        for t in (0,15,30,45):
            for h in range(120,201,4):
                for q in ([0] if h<148 else [0,90] if h<172 else range(0,91,5)):
                    p=at(h,t,q)
                    pt=sum(grams[k]*(p[k]@com[k])[:3] for k in grams)
                    pt+=load*(p['case']@np.array([0,0,3.45,1]))[:3]
                    cg.append(pt/(mass+load))
                    if load:pp.append((p['case']@np.array([0,0,3.45,1]))[:3])
        print('payload',load,'g; projections min/max',np.min(cg,axis=0).round(2),np.max(cg,axis=0).round(2))
        if pp:print('tablet centroid range',np.min(pp,axis=0).round(2),np.max(pp,axis=0).round(2))
    print('base ground y [-87.15,59.15], x [-67.15,67.15], rounded corners.')
if __name__=='__main__':
    for action in sys.argv[1:] or ['checks','step']:globals()[action]()
