"""Rebuild the complete B11 assembly and geometry-only plates, offline."""
from geometry import *
import tempfile
import layout10 as lay
def body(k):
    path={'01':'tight/01_Tight.step','03':'fit2/F6_Foot_pin.step',
          '14':'finish/14L6_Shaft.step','25L':'retrofit05/25L_Guide.step'}
    if k in path:return read(path[k])
    if k in ('02','05'):return cq.Shape.importBrep('cache/'+k+'.brep')
    if k=='04':return cq.Shape.importBrep(str(q.cache/'G_Foot_key.brep'))
    if k=='13':return cq.Shape.importBrep(str(q.cache/'K_Pinion.brep'))
    return q.shape(k)

def assembly():
    parts=load()
    d=poses(160)
    A=cq.Assembly(name='B11_SM_X205')
    fcl=CollisionManager()
    exact={}
    for k,m in parts.items():
        s=body(k)
        assert s.isValid() and len(s.Solids())==1,k
        assert np.isclose(s.Volume(),m.volume,rtol=.005),(k,s.Volume(),m.volume)
        b=s.BoundingBox()
        assert np.allclose(m.bounds,[[b.xmin,b.ymin,b.zmin],[b.xmax,b.ymax,b.zmax]],atol=.06),(k,m.bounds,b)
        fcl.add_object(k,m,transform=d[k])
        exact[k]=q.moved(s,d[k])
        red='T2' in a.rows[k][3]
        A.add(exact[k],name='P'+k,color=cq.Color(*((.85,.13,.07) if red else (.20,.24,.28))))
    for i,j in sorted(fcl.in_collision_internal(return_names=True)[1]):
        overlap=exact[i].intersect(exact[j]).Volume()
        print('Mesh contact',i,j,'CAD common volume mm^3',overlap)
        assert abs(overlap)<1e-5
    A.export('B11.step')
    back=cq.importers.importStep('B11.step').solids().vals()
    print('STEP read back',len(back),'solids')
    assert len(back)==len(parts)==37 and all(i.isValid() for i in back)
    assert np.allclose(sorted(i.Volume() for i in exact.values()), sorted(i.Volume() for i in back),rtol=1e-5)
    print('STEP OK')

def plates():
    # The B10 packer expects all non-numeric names in tests/ (25L).
    with tempfile.TemporaryDirectory() as t:
        lay.root=Path(t)
        for sub in ('stl','tests'):(lay.root/sub).symlink_to(here/'stl',target_is_directory=True)
        layout={k:v for k,v in lay.layouts.items() if not k.startswith('00')}
        layout['01_Base']=lay.row(102,'01')+lay.row(216,'02')
        layout['06_Locks']=layout['06_Locks']+lay.row(192,'25L')
        keys=[i for v in layout.values() for i,x,y in v]
        assert sorted(keys)==sorted(a.mesh)
        lay.dst=here/'plates'
        for tag,v in layout.items():lay.plate(tag,v)
        lay.dst=here
        lay.plate('B11_02_05',lay.row(79,'02')+lay.row(148,'05'))
if __name__=='__main__':
    assembly()
    plates()
