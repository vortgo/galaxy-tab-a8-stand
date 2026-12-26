"""Cradle-only STEP and 1:1 print checks extracted from the same shapes."""
from cradle import *
from itertools import combinations
import trimesh as tm
def export():
    shapes=build()
    assembly=cq.Assembly(name='B08_SM-X205_cradle')
    colors=['444c55','343b44','242931','f77c32','f77c32','252931']
    for n,hue in zip(shapes,colors):
        solid=shapes[n]
        if n in ('latch','camPin'):solid=solid.rotate((lockx,0,lockz),(lockx,1,lockz),180)
        assembly.add(solid,name=n,color=cq.Color(*(x/255 for x in bytes.fromhex(hue))))
    fname=root/'B08_frame.step'
    assembly.export(str(fname))
    loaded=cq.importers.importStep(str(fname)).solids().vals()
    assert len(loaded)==6 and all(q.isValid() for q in loaded)
    out=['Imported 6 valid solids, cam closed, no tablet or rotary disk. Distances mm.']
    for i,j in combinations(range(len(loaded)),2):
        s,t=loaded[i],loaded[j]
        d=s.distance(t)
        out.append(f'{i+1} {j+1} {d:.4f}')
        assert d>1e-4
    (root/'step-check.txt').write_text('\n'.join(out)+'\n')
    print(out)
    # Quarter section of the sliding side, a single hook, a shortened bearing
    # and one cam lobe. These are non-load-bearing trial pieces.
    test=root/'sample'
    test.mkdir(exist_ok=True)
    clip=shapes['saddle'].intersect(box(99,130,21,43,-13,15))
    seat=shapes['saddle'].intersect(box(-55,-26,20,45,-22,2))
    beam=shapes['jaw'].intersect(box(-51,-10,20,45,-13,2))
    cam=shapes['latch'].intersect(box(-56,-33,21,55,-22,1))
    # Clip and beam flat on the back. Seat on its open end. Cam on its cap.
    rows=[('01_hook',clip,None),('02_socket',seat,(Y,90)),('03_slider',beam,(X,180)),('04_cam',cam,(X,-90))]
    placed=[]
    report=[]
    for (name,shape,orientation),pos in zip(rows,[(0,0),(31,0),(0,31),(54,31)]):
        if orientation:shape=shape.rotate((0,0,0),*orientation)
        bb=shape.val().BoundingBox()
        shape=shape.translate((-bb.xmin,-bb.ymin,-bb.zmin))
        assert len(shape.solids().vals())==1 and shape.val().isValid()
        path=test/(name+'.stl')
        shape.val().exportStl(str(path),tolerance=.015,angularTolerance=.08,relative=False)
        t=tm.load_mesh(path)
        t.apply_translation(-t.bounds[0]); t.export(path);t=tm.load_mesh(path)
        assert t.is_volume and t.body_count==1 and abs(t.bounds[0,2])<1e-5,name
        report.append(f'{name} {t.extents.round(2)} mm, {t.volume/1000:.3f} cm3')
        placed.append(t.copy().apply_translation([*pos,0]))
    cm=tm.collision.CollisionManager()
    for i,shape in enumerate(placed):cm.add_object(str(i),shape)
    assert not cm.in_collision_internal()
    path=test/'B08_sample_all.stl'
    tm.util.concatenate(placed).export(path)
    t=tm.load_mesh(path)
    assert t.is_volume and t.body_count==4
    report.append(f'4 shells. Zmin=0. Total {t.extents.round(2)} mm, {t.volume/1000:.3f} cm3')
    (test/'sample-check.txt').write_text('\n'.join(report)+'\n')
    print(*report,sep='\n')
if __name__=='__main__':export()
