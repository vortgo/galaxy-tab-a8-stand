"""B01 • SM-X205 desktop mount, millimetres. Run with CadQuery 2.x.
World Z up, viewer at -Y. Carrier coordinates x right, y up, z from back to glass.
The model is split into rigid groups. All dimensions below describe finished parts.
"""
from pathlib import Path
from math import sin, cos, radians, hypot, atan2, degrees
import json, sys
import cadquery as cq
import numpy as np
from cadquery import Workplane as WP

ROOT=Path(__file__).resolve().parents[1]
# Bare Galaxy Tab A8 LTE. Gaps per side, except GLASS (full depth allowance).
W,H,T=246.8,161.9,6.9
EDGE,GLASS=0.55,0.6
U,V=W/2+EDGE,H/2+EDGE
POST_Z,OFFSET=170.,57.
PITCH_RAD=26.5
TILT=15
PIN=0.25    # radial FDM play for round pins
FIT=0.25    # each side of the rectangular keys
DARK='#363c43'; INK='#242931'; COPPER='#ee792f'; SILVER='#747d85'
parts={}

def box(x0,x1,y0,y1,z0,z1):
    return WP().box(x1-x0,y1-y0,z1-z0).translate(((x0+x1)/2,(y0+y1)/2,(z0+z1)/2))
def slab(x0,x1,y0,y1,z0,z1,r):
    return box(x0,x1,y0,y1,z0,z1).edges('|Z').fillet(r)
def cz(r,z0,z1,x=0,y=0):
    return WP(origin=(x,y,z0)).circle(r).extrude(z1-z0)
def cx(r,x0,x1,y=0,z=0):
    return WP('YZ',origin=(x0,y,z)).circle(r).extrude(x1-x0)
def add(n,shape,group,color,orient=(),explode=(0,0,0)):
    s=shape.val()
    assert len(s.Solids())==1 and s.isValid(), ('Bad part',n,len(s.Solids()))
    parts[n]=dict(shape=s.Solids()[0],group=group,color=color,orient=orient,explode=explode)
    print(n,round(s.Volume()/1000,1),'cm3', flush=True)
def move(s,group,t=TILT,a=0):
    if group=='frame':
        s=s.rotate((0,0,0),(0,0,1),-a)
    if group in ('frame','head','orientation'):
        return s.translate((0,0,OFFSET)).rotate((0,0,0),(1,0,0),90-t).translate((0,0,POST_Z))
    return s
def ready(s,angles):
    for vec,a in angles:
        s=s.rotate((0,0,0),vec,a)
    b=s.BoundingBox()
    return s.translate((-b.xmin,-b.ymin,-b.zmin))
X=(1,0,0);Y=(0,1,0);Z=(0,0,1)
def foot():
    base=slab(-82,82,-99,51,0,13,22).faces('>Z').edges().chamfer(2.4)
    base=base.faces('<Z').edges().chamfer(.8)
    socket=slab(-23,23,-34,18,11,36,8).faces('>Z').edges().chamfer(2)
    base=base.union(socket)
    base=base.edges(cq.selectors.BoxSelector((-25,-36,12.95),(25,20,13.05))).fillet(6)
    throat=slab(-14.85,14.85,-26.35,10.35,4,43,2)
    base=base.cut(throat).cut(cx(4+PIN,-25,25,-8,25))
    add('01_base',base,'fixed',DARK,explode=(0,0,-55))
    # A swept profile with a fork interface. Print on its flat side.
    profile=(WP('YZ',origin=(-14.5,0,0)).moveTo(-26,4.35).lineTo(-26,39)
     .bezier([(-26,75),(-19,89),(-19,138)],includeCurrent=True)
     .lineTo(-19,POST_Z).threePointArc((0,POST_Z+19),(19,POST_Z))
     .lineTo(19,138).bezier([(19,87),(10,77),(10,39)],includeCurrent=True)
     .lineTo(10,4.35).close().extrude(29))
    post=profile.edges('>X or <X').fillet(3)
    post=post.cut(cx(4+PIN,-16,16,-8,25)).cut(cx(7+PIN,-16,16,0,POST_Z))
    for angle in (0,15,30):
        a=radians(angle)
        post=post.cut(cx(2.25+PIN,-16,16,-PITCH_RAD*sin(a),POST_Z-PITCH_RAD*cos(a)))
    # Rounded cable window
    port=box(-8,8,-33,28,49,82).edges('|Y').fillet(7)
    post=post.cut(port)
    add('02_stem',post,'fixed',DARK,((Y,90),(Z,45)))
    add('03_foot_pin',fluted_pin(4,6.8,-25,24.3,5,-8,25),'fixed',INK,((Y,90),), (48,0,-55))

def fluted_pin(r,rhead,x0,x1,length,y,z):
    # Plain shaft plus a ribbed dial. In use the load acts across the shaft.
    body=cx(r,x0,x1+.2,y,z).faces('<X').edges().chamfer(.65)
    h=cx(rhead,x1,x1+length,y,z).edges('%Circle').chamfer(.85)
    count=int(rhead*1.9)
    pts=[(y+rhead*cos(i*6.28318530718/count),z+rhead*sin(i*6.28318530718/count)) for i in range(count)]
    tools=WP('YZ',origin=(x1-1,0,0)).pushPoints(pts).circle(.63).extrude(length+2,combine=False)
    return body.union(h.cut(tools))

def fixed_head():
    # Plate front is -21.2. The rear ears are outside the 29 mm wide stem.
    plate=cz(44,-31.2,-21.2).faces('<Z').edges().chamfer(1.45)
    plate=plate.cut(cz(9+PIN,-33,-20))
    plate=plate.cut(box(-4-FIT,4+FIT,32,49,-29-FIT,-23.5+FIT))
    for x0 in [-24.5,15]:
        ear=(WP('YZ',origin=(x0,0,0)).moveTo(19,-30).lineTo(15,-57)
          .threePointArc((10.61,-67.61),(0,-72)).lineTo(-PITCH_RAD,-72)
          .threePointArc((-34,-67),(-35,-60)).lineTo(-33,-30).close().extrude(9.5))
        ear=ear.edges('>X or <X').fillet(1.4)
        plate=plate.union(ear)
    plate=plate.cut(cx(7+PIN,-28,28,0,-57)).cut(cx(2.25+PIN,-28,28,-PITCH_RAD,-57))
    add('04_yoke',plate,'head',DARK,((X,180),),(0,45,0))
    pivot=fluted_pin(7,12.5,-34,24.85,7,0,-57).cut(box(-30.8,-27,-10,10,-59,-55))
    add('05_tilt_axle',pivot,'head',COPPER,((Y,90),),(78,45,0))
    keep=box(-30.55,-27.25,-8.2,7.7,-58.72,-55.28).faces('<Y').edges().chamfer(.5)
    keep=keep.union(slab(-32.8,-25,7.5,10.8,-60.2,-53.8,1))
    add('06_axle_keeper',keep,'head',COPPER,((X,-90),),(-50,45,32))
    add('07_tilt_pin',fluted_pin(2.25,6.6,-26,24.85,5,-PITCH_RAD,-57),'head',COPPER,((Y,90),),(70,45,-15))
    # Lift the U key completely to rotate. Its two legs index the discs together.
    key=box(-4,4,33,45,-29,-23.5).faces('<Y').edges().chamfer(.65)
    key=key.union(box(-4,4,33,45,-18.95,-13.45).faces('<Y').edges().chamfer(.65))
    key=key.union(box(-4,4,44.5,51.5,-34,-12.1).edges('|X').fillet(1.5))
    add('08_orientation_key',key,'orientation',COPPER,((Y,90),),(0,0,58))

def key_cut():
    return box(-53,53,-3.15-FIT,3.15+FIT,-8-FIT,-3.4+FIT)
def rotor():
    # The spindle and both raised drive dogs are tied to the frame with a single bar.
    disk=cz(44,-20.8,-11.55).edges('%Circle').chamfer(.65)
    disk=disk.cut(cz(9+PIN,-22,-9))
    notch=box(-4-FIT,4+FIT,32,49,-18.95-FIT,-13.45+FIT)
    disk=disk.cut(notch).cut(notch.rotate((0,0,0),Z,90))
    for k in (-1,1):
        dog=slab(k*23-6,k*23+6,-13,13,-12,-.9,1.8).faces('>Z').edges().chamfer(.55)
        disk=disk.union(dog)
    add('09_rotor',disk.cut(key_cut()),'frame',COPPER,(),(0,-29,0))
    hub=cz(13.45,-36.5,-31.55).faces('<Z').edges().chamfer(.7)
    hub=hub.union(cz(9,-32,-.85).faces('>Z').edges().chamfer(.65)).cut(key_cut())
    add('10_spindle',hub,'frame',INK,(),(0,115,0))
    key=box(-39.6,60,-3.15,3.15,-8,-3.4).faces('>X').edges().chamfer(.7)
    key=key.union(slab(-45.8,-39.4,-7.2,7.2,-8,-3.4,1.35).edges('not |Z').chamfer(.55))
    key=key.cut(box(53.45,56.55,-4,4,-7.2,-4.2))
    add('13_cross_key',key,'frame',INK,(),(-165,-65,0))
    cotter=box(53.7,56.3,-4.6,3.8,-6.95,-4.45).faces('<Y').edges().chamfer(.45)
    cotter=cotter.union(box(52.45,57.55,3.5,6.45,-8,-3.4).edges('|Y').fillet(.6))
    add('14_cross_keeper',cotter,'frame',COPPER,((X,-90),),(132,-65,20))

def lip():
    # Two short lips form an L around one corner. A relieved inside corner avoids
    # bearing on the tablet's radius. The opening is intentionally straight.
    z1=T+GLASS
    outside=slab(U-23,U+3.6,V-23,V+3.6,-11.2,z1+2.6,6.4)
    back=slab(U-23,U+3.6,V-23,V+3.6,-11.2,-.10,6.4)
    ring=outside.cut(slab(U-40,U,V-40,V,-12,z1,2.4))
    ring=ring.cut(slab(U-40,U-3.8,V-40,V-3.8,z1-.1,z1+4,4.7))
    ring=ring.faces('>Z').edges().chamfer(.6)
    return back.union(ring)

def arms():
    pad=slab(.5,39,-20,20,-11.2,-.1,4.8)
    arm=pad
    for side in (-1,1):
        xa,ya=24,side*9.5
        xb,yb=U-8,side*(V-8)
        bar=(WP(origin=(0,0,-11.2)).center((xa+xb)/2,(ya+yb)/2)
             .slot2D(hypot(xb-xa,yb-ya)+17,17,degrees(atan2(yb-ya,xb-xa))).extrude(11.1))
        jaw=lip()
        if side==-1: jaw=jaw.mirror('XZ')
        arm=arm.union(bar).union(jaw)
    # Relieve both rear camera zones. A narrow edge strip still supports the case.
    for side in (-1,1):
        clear=slab(U-74,U-3.6,V-33,V-3.6,-2.8,1,3)
        if side==-1: clear=clear.mirror('XZ')
        arm=arm.cut(clear)
    arm=arm.cut(cz(9.4,-13,2)).cut(slab(17-FIT,29+FIT,-13-FIT,13+FIT,-13,2,1.8+FIT)).cut(key_cut())
    add('11_left',arm.mirror('YZ'),'frame',DARK,(),(-35,-65,0))
    add('12_right',arm,'frame',DARK,(),(35,-65,0))

def tablet():
    return slab(-W/2,W/2,-H/2,H/2,0,T,8.5).edges('not |Z').fillet(.65).val()
def build():
    parts.clear()
    foot();fixed_head();rotor();arms()
    return parts

def trials():
    jaw=parts['12_right']['shape'].intersect(box(U-26,U+6,V-26,V+6,-12,13).val())
    tube=box(-18,18,-13,13,-11.2,-.1).cut(key_cut()).cut(cz(9+PIN,-14,2))
    # One short check pin for through holes in the stem, plus three bore sizes.
    gauge=box(-28,28,-11,11,0,6).edges('|Z').fillet(2)
    for n,r in enumerate((6.15,6.25,6.35)):
        gauge=gauge.cut(cz(r,-1,7,18*(n-1)))
    stud=cz(7.5,0,3).union(cz(6,2,13).faces('>Z').edges().chamfer(.5))
    stub=box(-24,24,-3.15,3.15,-8,-3.4).faces('>X').edges().chamfer(.7)
    return {'E_bar':stub.val(),'A_corner':jaw,'B_cross_fit':tube.val(),'C_bores':gauge.val(),'D_pin':stud.val()}

def save():
    for path in ('stl','tests','preview'): (ROOT/path).mkdir(exist_ok=True)
    params={}
    for name,p in sorted(parts.items()):
        s=p['shape']
        oriented=ready(s,p['orient'])
        b=oriented.BoundingBox()
        dims=[round(v,2) for v in (b.xlen,b.ylen,b.zlen)]
        params[name]={k:v for k,v in p.items() if k!='shape'}
        params[name].update(size=dims,vol=round(s.Volume()/1000,2))
        oriented.exportStl(str(ROOT/'stl'/(name+'.stl')),tolerance=.025,angularTolerance=.095,relative=False)
    for n,s in trials().items():
        ready(s,()).exportStl(str(ROOT/'tests'/(n+'.stl')),tolerance=.02,angularTolerance=.095,relative=False)
    (ROOT/'cad'/'parts.json').write_text(json.dumps(params,indent=2))
    for a,label in ((0,'landscape'),(90,'portrait')):
        ass=cq.Assembly(name='B01_'+label)
        for n,p in sorted(parts.items()):
            rgb=bytes.fromhex(p['color'][1:])
            ass.add(move(p['shape'],p['group'],TILT,a),name=n,color=cq.Color(*[i/255 for i in rgb]))
        ass.export(str(ROOT/('B01_'+label+'.step')))
if __name__=='__main__':
    build();save()
