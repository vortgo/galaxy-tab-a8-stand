from common10 import *
meta=parts()
ts={n[:2]:tm.load_mesh(cache/(n+'.stl')) for n in meta}
groups={n[:2]:v[0] for n,v in meta.items()}
for name in ['case','camera','display']:
    ts[name]=prev.geom[name][0];groups[name]='tablet'
def at(h=172,t=15,q=0,op=0,ul=0,**kw):
    d=frame(h,t,q,op,ul,**kw)
    return {k:d[g] for k,g in groups.items()}
def place(manager,p):
    for k in manager._objs:manager.set_transform(k,p[k])
def mgr(names):
    v=CollisionManager()
    for k in names:v.add_object(k,ts[k])
    return v
def count(p):
    M=mgr(ts)
    place(M,p)
    return sorted(M.in_collision_internal(return_names=True)[1])
def shape(n):
    return cq.Shape.importBrep(str(next(cache.glob(n+'_*.brep'))))
def moved(s,d):
    from scipy.spatial.transform import Rotation
    rv=Rotation.from_matrix(d[:3,:3]).as_rotvec()
    a=np.linalg.norm(rv)
    if a>1e-8:s=s.rotate((0,0,0),tuple(rv/a),math.degrees(a))
    return s.translate(tuple(d[:3,3]))
if __name__=='__main__':
    p=at()
    for i,j in count(p):
        if i.isdigit() and j.isdigit():
            a=moved(shape(i),p[i]);b1=moved(shape(j),p[j])
            print(i,j,round(a.intersect(b1).Volume(),6),flush=True)
        else:print(i,j)
    for v in [(120,0,0),(148,0,90),(172,45,47),(200,45,90),(172,0,0,1)]:
        print(v,count(at(*v,key=3.4 if v[2]==47 else 0)))
