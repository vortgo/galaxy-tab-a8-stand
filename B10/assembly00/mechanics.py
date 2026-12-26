"""Use the unplaced solids the test coupons were cut from, including both small keepers."""
from pathlib import Path
import numpy as np
import trimesh as tm
import cadquery as cq
from trimesh.collision import CollisionManager
from trimesh.transformations import translation_matrix as T,rotation_matrix as R
import json,base64,math,sys
here=Path(__file__).resolve().parent
root=here.parent
axisY=[0,1,0];axisZ=[0,0,1]
parts={}
def tablet():
    # A small section of the upper right corner, referred to the centre of the bare tablet.
    q=cq.Workplane('XY').rect(246.8,161.9).extrude(6.9).edges('|Z').fillet(8.5)
    q=q.intersect(cq.Workplane().box(45,40,9).translate((109,65,3.5)))
    v,f=q.val().tessellate(.015,.09)
    return tm.Trimesh([i.toTuple() for i in v],f)
for k in 'ABCDEFGHIJKLM':
    p=tablet() if k=='M' else tm.load_mesh(next((root/'cache').glob(k+'_*stl')))
    if k!='M':
        printmesh=tm.load_mesh(next((root/'tests').glob(k+'_*stl')))
        assert abs(printmesh.volume-p.volume)<.005 and np.allclose(np.sort(p.extents),np.sort(printmesh.extents),atol=.0002),k
    if k in 'ABCDE':p.apply_translation([-84,0,7])
    if k in 'FG':p.apply_translation([0,-29.5,-26])
    if k in 'IM':p.apply_translation([-112,-68,-1])
    if k in 'JKL':
        pre={'J':[0,-18,-116],'K':[0,-40/math.pi,2],'L':[-24,-40/math.pi,2]}[k]
        p.apply_transform(R(-math.pi/2,axisY)@T(pre))
        if k in 'KL':p.apply_translation([2,40/math.pi,0])
    assert p.is_volume,k
    parts[k]=p
def split(m,pos):
    halves=[]
    for sign in (-1,1):
        v,f,_=tm.intersections.slice_faces_plane(vertices=m.vertices,faces=m.faces,plane_normal=np.array([0,sign,0]),plane_origin=pos)
        halves.append(tm.Trimesh(v,f,process=False))
    return tm.util.concatenate(halves)
def refine(m):
    # Split long triangles of thin flexures into small strips for bending in the browser.
    for y in np.arange(-18.7,13.3,1.45):
        if not (m.bounds[0,1]<y<m.bounds[1,1]):continue
        pos=np.array([0,y,0])
        m=split(m,pos)
    return m
def pack():
    raw={}
    for k,m in parts.items():
        if k=='C':m=refine(m)
        if k in 'EG':
            for y in ([-1.11,0,1,2.4] if k=='E' else [2.4,1,-1,-3.6]):
                pos=np.array([0,y,0])
                m=split(m,pos)
        coords=np.round(m.triangles*500).astype('<i2')
        assert abs(m.vertices).max()<65.4,k
        raw[k]=base64.b64encode(coords.tobytes()).decode()
    page=(here/'template.html').read_text().replace('/*STL*/{}',json.dumps(raw)).replace('/*LESSON*/',(here/'lesson.js').read_text())
    (root/'B10_Fit.html').write_text(page.replace('MAPDATA',base64.b64encode((root/'reprint'/'parts.png').read_bytes()).decode()))
def check():
    report=[]
    def test(name,ids,fn,N=65):
        mgr=CollisionManager()
        for k in ids:mgr.add_object(k,parts[k])
        issues=[]
        for i,t in enumerate(np.linspace(0,1,N)):
            moves=fn(t)
            for k,x in moves.items():mgr.set_transform(k,x)
            hit,pairs=mgr.in_collision_internal(return_names=True)
            if hit:issues.append((i,pairs))
        report.append(f'{name}   {N}   hits {len(issues)}')
        if issues:print(issues[:2])
        return not issues
    checks=[
        test('B enters A','AB',lambda t:{'B':T([0,47*(1-t),0])}),
        test('C drops into pocket','ABC',lambda t:{'C':T([0,0,30*(1-t)])}),
        test('D through two bores','ABCD',lambda t:{'D':T([0,0,26*(1-t)])}),
        test('A-E locked, either detent','ABCDE',lambda t:{'B':T([0,18*t,0])},2),
        test('B travels in guide','ABD',lambda t:{'B':T([0,18*t,0])}),
        test('F and H','FH',lambda t:{'F':T([-51*(1-t),0,0])}),
        test('F-H locked','FGH',lambda t:{},1),
        test('L through K','KL',lambda t:{'L':T([0,0,39*(1-t)])}),
        test('Seat K against rack J','JKL',lambda t:{k:T([-2,-40/math.pi-15*(1-t),0]) for k in 'KL'}),
        test('Gear rolls, 4mm pitch','JKL',lambda t:{k:T([20*t-10,-40/math.pi,0])@R((20*t-8)*math.pi/40,axisZ) for k in 'KL'},181),
        test('Upper right corner','IM',lambda t:{'M':T([0,-19*(1-t),0])})
    ]
    print(*report,sep='\n')
    assert all(checks)
    (here/'rigid-checks.txt').write_text('Nominal rigid poses. Compliant insertions checked separately.\n'+'\n'.join(report)+'\n')
if __name__=='__main__':
    if 'check' in sys.argv:check()
    if 'pack' in sys.argv:pack()
