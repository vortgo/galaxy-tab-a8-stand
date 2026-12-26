"""Small flat 1:1 print coupon to check the B07 involute profiles, no tablet."""
from cad07 import *
import trimesh as tm
from trimesh.collision import CollisionManager
from zipfile import ZipFile,ZIP_DEFLATED
folder=root/'sample'
folder.mkdir(exist_ok=True)
h=4.4
pin=3.0
play=.16
def flat(wp):
    return wp.rotate((0,0,0),(1,1,1),-120)
def base(d,n):
    part=slab(-8,d+8,-7,7,0,3.2,3).faces('>Z').edges().chamfer(.4)
    for x in (0,d):
        post=cz(pin,3,9.1,x,0).faces('>Z').edges().chamfer(.5)
        part=part.union(post)
    for j in range(n):
        part=part.cut(cz(1.45,-1,5,d/2+(j-.5*(n-1))*5,-7))
    return part
def pair():
    arc=hinge_sector().rotate((0,0,0),X,8-phi).translate((-15.1,0,0))
    arc=flat(arc).intersect(box(-30,30,-30,30,0,h))
    arc=arc.union(cz(11,0,h)).union(slab(-25,-5,-5.5,5.5,0,h,3.4))
    arc=arc.cut(cz(pin+play,-1,h+1)).cut(cz(2.6,-1,h+1,-19,0))
    arc=arc.cut(slab(6,18,-.7,.7,h-.8,h+1,.5))
    gear=flat(b.gear(12,0,h).rotate((0,0,0),X,15)).union(cz(4.5,0,h))
    gear=gear.cut(cz(pin+play,-1,h+1)).cut(slab(-5.65,-3.9,-.6,.6,h-.8,h+1,.45))
    return arc,gear
def run():
    arc,gear=pair()
    parts={'sector':arc,'pinion_12':gear,'base_1':base(distance,1),'base_2':base(distance+.2,2)}
    solids={}
    result=[]
    for n,wp in parts.items():
        path=folder/(n+'.stl')
        assert len(wp.solids().vals())==1 and wp.val().isValid()
        wp.val().exportStl(str(path),tolerance=.012,angularTolerance=.065,relative=False)
        t=tm.load_mesh(path)
        assert t.is_volume and t.body_count==1 and abs(t.bounds[0,2])<1e-5,n
        solids[n]=t
        result.append(f'{n}: {t.volume/1000:.3f} cm3, one watertight solid, Zmin=0')
    laid=[]
    for n,pos in zip(parts,[(26,12,0),(62,14,0),(10,41,0),(10,60,0)]):
        laid.append(solids[n].copy().apply_translation(pos))
    layout=folder/'B07_sample_all.stl'
    tm.util.concatenate(laid).export(layout)
    screen=tm.load_mesh(layout)
    assert screen.is_volume and screen.body_count==4
    manager=CollisionManager()
    for i,shape in enumerate(laid):manager.add_object(str(i),shape)
    assert not manager.in_collision_internal()
    result.append('Layout extent in mm '+str(screen.extents.round(2))+'; solid cm3 %.3f'%(screen.volume/1000))
    for j in range(2):
        d=distance+.2*j
        p=CollisionManager();f=CollisionManager();plate=CollisionManager()
        plate.add_object('plate',solids['base_'+str(j+1)])
        f.add_object('sector',solids['sector']);p.add_object('gear',solids['pinion_12'])
        gaps=[]
        for t in np.linspace(0,30,301):
            f.set_transform('sector',tr((0,0,3.21))@rot(-radians(t),Z))
            p.set_transform('gear',tr((d,0,3.21))@rot(3*radians(t),Z))
            assert not f.in_collision_other(p) and not f.in_collision_other(plate) and not p.in_collision_other(plate)
            gaps.append(f.min_distance_other(p))
            for err in [-3,3]:
                p.set_transform('gear',tr((d,0,3.21))@rot(radians(3*t+err),Z))
                assert f.in_collision_other(p)
        result.append(f'Plate {j+1}, pitch centres {d:.3f} mm, 301 poses, clearance {min(gaps):.3f}..{max(gaps):.3f} mm, 602 off-phase controls blocked.')
    print(*result,sep='\n')
    (folder/'sample-check.txt').write_text('\n'.join(result)+'\n')
    with ZipFile(root/'B07_sample.zip','w',ZIP_DEFLATED) as z:
        for p in sorted(folder.glob('*')):
            z.write(p,p.name)
if __name__=='__main__':run()
