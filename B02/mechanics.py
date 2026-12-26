"""B02 • kinematic design study, in mm. Reuses only unmodified B01 parts.
Run from this directory after generating ../preview/geometry with ../cad/check.py.
This layout illustrates contact and travel; there are no production exports."""
import sys, gzip, base64, json
from pathlib import Path
from math import *
import numpy as np
import cadquery as cq
import trimesh as tm
root=Path(__file__).parent.resolve()
sys.path.insert(0,str(root.parent/'cad'))
from model import slab,box,cx,cz,WP,X,Y,Z
from trimesh.transformations import translation_matrix as tr, rotation_matrix as rot
c='414851'; dark='242931'; edge='727b83'; accent='f77c32'; anth='343943'; metal='a7aba9'
M=4/pi; alpha=radians(25)
R=10*M; A=8*M; D=A*4; B=51+R
# Groups world, lift frame, tilting head, rotating holder, height drive, tilt drive
parts={}
def mesh(s):
    if isinstance(s,tm.Trimesh):return s
    if isinstance(s,WP):s=s.val()
    assert s.isValid()
    v,f=s.tessellate(.045,.15)
    return tm.Trimesh([i.toTuple() for i in v],f)
def add(n,s,group,col,hide=False):
    m=mesh(s);assert m.is_volume,n
    parts[n]=m,group,col,hide
def poly(pts,x0,x1):
    return WP('YZ',origin=(x0,0,0)).polyline(pts).close().extrude(x1-x0)
def polar(r,a):return (r*cos(a),r*sin(a))
def spindle(r,a,b):
    return cx(r,a,b).edges('%Circle').chamfer(.45)
def gear(z,x0,x1,sector=False):
    # Involute from base to tip, a straight root extension below the base circle.
    p=z*M/2;rb=p*cos(alpha);rt=p+M;rf=p-1.25*M;step=tau/z
    def angle(r):
        a=acos(min(1.,rb/r))
        return (1-.055)/p+tan(alpha)-alpha-(tan(a)-a)
    pts=[]
    for i in (range(-5,10) if sector else range(z)):
        center=i*step
        pts.append(polar(rf,center-step*.5))
        side=([rf] if rf<rb else [])+list(np.linspace(max(rb,rf),rt,8))
        pts.extend([polar(r,center-angle(r)) for r in side])
        pts.append(polar(rt,center))
        pts.extend([polar(r,center+angle(r)) for r in side[::-1]])
    if sector:
        pts.append(polar(rf,9.5*step));pts.append(polar(10,9.5*step))
        pts.extend(polar(10,a) for a in np.linspace(9.5*step+.03,tau-5.5*step,42))
    g=poly(pts,x0,x1)
    if sector:
        for i in [-2,2,6]:
            yc,zc=polar(20,i*step)
            g=g.cut(cx(3.55,x0-1,x1+1,yc,zc))
        return g.cut(cx(6,x0-1,x1+1))
    return g.cut(cx(4.2,x0-1,x1+1))
def rack():
    pts=[(48.9,37)]
    for i in range(40,195,4):
        for dy,sign in [(-1.25*M,-1),(M,-1),(M,1),(-1.25*M,1)]:
            pts.append((51+dy,i+sign*(.945-dy*tan(alpha))))
    pts.append((48.9,195))
    return poly(pts,-7,7)
def fixture():
    body=slab(-76,76,-96,68,0,12,22).faces('>Z').edges().chamfer(2.4).faces('<Z').edges().chamfer(1)
    collar=slab(-19,19,21,58,11,30,7).faces('>Z').edges().chamfer(2)
    body=body.union(collar).edges(cq.selectors.BoxSelector((-22,16,11.9),(22,60,12.1))).fillet(5)
    add('foot',body,'fixed',anth)
    rail=slab(-10.5,10.5,30,49,29,196,2.6).faces('>Z').edges().chamfer(1.2)
    add('rail',rail,'fixed',c)
    add('rack',rack(),'fixed',edge)
    # Stationary marks on the slim rail.
    for j in range(12):
        add('tick%02d'%j,box(10.47,10.65,33,40 if j%5==0 else 37,38+12*j,38.85+12*j),'fixed',metal)
    # Sliding block, backing cheeks and two spindle supports
    base=slab(-14.55,14.55,24,55,-53,7,3)
    base=base.cut(slab(-11.1,11.1,29.45,49.75,-55,9,2.55)).cut(box(-8,8,48,59,-54,8))
    bearing=cx(14,-14.5,14.5).union(box(-14.5,14.5,0,28,-14,7))
    bearing=bearing.cut(cx(7.25,-16,16))
    add('slide',base.union(bearing),'slide',c,True)
    arm=poly([(24,-47),(24,9),(31,14),(51,14),(77,-19),(77,-46),(70,-52),(30,-52)],14.5,22).edges('|X').fillet(5)
    arm=arm.cut(cx(4.5,14,24,B,-34)).cut(cx(4.5,14,24,D,0))
    arm=arm.cut(cx(7,14,24,37,-31))
    add('sideplate',arm,'slide',anth,True)
    back=poly([(42,-52),(42,-18),(65,-18),(77,-26),(77,-47),(71,-52)],-20,-14.5).edges('|X').fillet(4)
    add('backplate',back.cut(cx(4.55,-21,-14,B,-34)),'slide',anth)
    add('hubcap',cx(7,-22,-20,B,-34).edges('%Circle').chamfer(.7),'slide',edge)
    # Bridges for the two outside dog rings.
    add('lower_bridge',cx(9,22,34,B,-34).cut(cx(4.4,21,35,B,-34)),'slide',anth,True)
    add('upper_bridge',box(21,36,D+12.4,D+17.7,-8,6).edges('|X').fillet(2),'slide',anth,True)
    add('lift',gear(20,-6,6),'lift',accent)
    add('tilt',gear(16,25,33).rotate((0,0,0),X,180/16),'drive',accent)
    add('quadrant',gear(48,25,33,True),'tilt',edge)
    add('pivot',spindle(7,-25,25),'tilt',dark)
    add('pivot_outer',spindle(6,25,34),'tilt',dark)
    add('endcap',spindle(9,33.2,36.1),'tilt',c)
    add('hub_spot',spindle(4,36,37),'tilt',accent)
    # Fork connects the original rotating frame to the new tilt sector
    plate=cz(44,-31.2,-21.2).faces('<Z').edges().chamfer(1.45).cut(cz(9.25,-33,-20))
    plate=plate.cut(box(-4.25,4.25,32,49,-29.25,-23.25))
    for x in (-24.5,15):
        ear=(WP('YZ',origin=(x,0,0)).moveTo(18,-30).lineTo(14,-57)
             .threePointArc((0,-71),(-14,-57)).lineTo(-18,-30).close().extrude(9.5))
        plate=plate.union(ear.edges('>X or <X').fillet(1.5))
    add('fork',plate.cut(cx(7.25,-28,28,0,-57)),'head',anth)
    add('dog_foot',cx(9,24.5,25.2).cut(cx(7.25,24,26)),'tilt',dark)
    for id_ in ('08','09','10','11','12','13','14','case','camera','display'):
        m=tm.load_mesh(next((root.parent/'preview'/'geometry').glob(id_+'*.stl')))
        color={'08':accent,'09':accent,'10':dark,'11':c,'12':c,'13':dark,'14':accent,
               'case':'242b32','display':'386579','camera':'141c25'}[id_]
        add(id_,m,'key' if id_=='08' else 'screen',color)
def wheels():
    for group,n,r,y,z in [('lift',20,18,B,-34),('drive',24,16,D,0)]:
        # Fixed crown with 20 / 24 recesses; four dogs retract with the handle.
        base=cx(r-.55,34,38).cut(cx(6.7,33,39))
        base=base.edges('%Circle').chamfer(.45)
        for i in range(n):
            gap=box(35.55,39,9.8,r+1,-1.23,1.23).rotate((0,0,0),X,360*i/n)
            base=base.cut(gap)
        add(group+'Crown',base.translate((0,y,z)),'slide',dark,True)
        add(group+'Shaft',cx(4.2,-20 if group=='lift' else 14.5,36),'lift' if group=='lift' else 'drive',metal)
        add(group+'Square',box(35.8,45,-3.65,3.65,-3.65,3.65),group,c,True)
        dial=cx(r,38.4,48).edges('%Circle').chamfer(1.1)
        pts=[polar(r,i*tau/44) for i in range(44)]
        cuts=WP('YZ',origin=(38,0,0)).pushPoints(pts).circle(.63).extrude(11,combine=False)
        dial=dial.cut(cuts)
        dial=dial.cut(box(38,46.3,-3.96,3.96,-3.96,3.96))
        for i in range(4):
            dog=box(35.9,39,10.2,r-1.7,-.93,.93).faces('<X').edges().chamfer(.33)
            dial=dial.union(dog.rotate((0,0,0),X,i*90))
        add(group+'Dial',dial,group+'Knob',accent,True)
        add(group+'Face',spindle(r-3.1,47.95,49.1),group+'Knob',anth,True)
        add(group+'Index',box(49,49.45,-1.15,1.15,r-11,r-4.1).edges('|X').fillet(.85),group+'Knob',accent,True)
        add(group+'Dot',spindle(2.7,49,50),group+'Knob',edge,True)
def export():
    result=[]
    for n,(m,g,col,hide) in parts.items():
        vertices=np.round(m.triangles.reshape((-1,3))*100).astype('<i2')
        result.append([n,g,hide,[i/255 for i in bytes.fromhex(col)],base64.b64encode(gzip.compress(vertices.tobytes(),4)).decode()])
    (root/'geometry.json').write_text(json.dumps(result))
    print(len(result),'components')
if __name__=='__main__':
    fixture();wheels();export()
