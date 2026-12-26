"""Transfer the tested L6 section to the pinion end only. Check before meshing for print."""
from pathlib import Path
import math
import sys
import cadquery as cq
import numpy as np
import trimesh as tm

out=Path(__file__).resolve().parent
rep=out.parent
sys.path.insert(0,str(rep.parent))
import qc10 as q
import travel10 as travel

def axial(x,length):
    return cq.Workplane("YZ",origin=(x,0,0)).rect(20,20).extrude(length)

def profile(m,x):
    seg=tm.intersections.mesh_plane(m,[1,0,0],[x,0,0])
    pts=seg.reshape(-1,3)[:,1:]
    return np.ptp(pts,axis=0)

def build():
    std=cq.Workplane(obj=q.shape('14'))
    sample=cq.importers.importStep(str(rep/'fit2/L6_Drive.step'))
    assert np.isclose(sample.val().BoundingBox().xmin,6)
    # From the flange to X=15.4, covering K [-13.95,+13.95]. The 0.1 mm
    # reduction per face prints toward the tip without a new overhang.
    sh=std.union(sample.translate((-26.60,0,0))).clean()
    assert len(sh.solids().vals())==1 and sh.val().isValid()
    assert abs(sh.val().BoundingBox().xlen-77)<.00001
    assert std.cut(sh).val().Volume()<1.e-6
    delta=sh.cut(std)
    assert delta.val().Volume()>0 and delta.intersect(axial(15.401,41)).val().Volume()<1.e-6
    assert delta.intersect(axial(-26,5.599)).val().Volume()<1.e-6
    v,f=sh.val().tessellate(.012,.085)
    m=tm.Trimesh([i.toTuple() for i in v],f)
    assert m.is_volume and np.allclose(m.extents,[77,13.2,13.2],atol=.01)
    for x in [-19,-13.95,0,13.95,15.2]:
        assert np.allclose(profile(m,x),[7.50]*2)
    for x in [16,34,42,46,53]:
        assert np.allclose(profile(m,x),[7.30]*2)
    q.ts['02']=tm.load_mesh(rep/'mid/rail.stl')
    q.ts['13']=tm.load_mesh(rep.parent/'cache/K_Pinion.stl')
    q.ts['14']=m
    travel.stats.clear()
    travel.test('shaft insertion through carriage, K and cover','14','02 05 06 13',
                (travel.shift(q.at(h=160),'14',(-s,0,0)) for s in np.linspace(82,0,165)))
    travel.test('rack travel, knob released','14','02 05 06 13 15 16',
                (q.at(h,0,0,height_open=3.2) for h in np.linspace(120,220,601)))
    travel.test('knob travel without safety','14','05 06 13 15 16',
                (q.at(h=h,height_open=r) for h in range(120,221,4) for r in [0,1.3,3.2]))
    travel.test('locked with safety','14','02 05 06 13 15 16 17',
                (q.at(h=h) for h in range(120,221,4)))
    assert not any(t[-1] for t in travel.stats)
    log=['14L6  /  L=77 mm  /  K=7.50 mm  /  knob and clip=7.30 mm']
    log.extend(f'{name}   poses={count}   collisions={n}' for name,count,n in travel.stats)
    pose=q.at(160)
    for k in ('05','06','13','15','16','17'):
        mgr=q.mgr([k])
        q.place(mgr,pose)
        dist=mgr.min_distance_single(m,transform=pose['14'])
        log.append(f'14L6 to {k} at h=160 mm, locked, nominal mesh gap {dist:.3f} mm')
        assert dist>0
        if k=='13':assert abs(dist-.16)<.001
    printable=m.copy().apply_transform(tm.transformations.rotation_matrix(-math.pi/2,[0,1,0]))
    printable.apply_translation(-printable.bounds[0])
    assert np.isclose(printable.extents[2],77)
    (out/'stl').mkdir(exist_ok=True)
    printable.export(out/'stl/14L6_Shaft.stl')
    sh.val().exportStep(str(out/'14L6_Shaft.step'))
    (out/'14L6-checks.txt').write_text('\n'.join(log)+'\n')
    print('\n'.join(log))

if __name__=='__main__':build()
