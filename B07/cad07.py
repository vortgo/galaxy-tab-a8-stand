"""B07. Shorter upper gear train, integral sector, right bearing plate."""
from common import *
from math import cos,sin,acos,tan,tau,pi,radians
def hinge_sector():
    z=36
    M=b.M
    p=z*M/2;rb=p*cos(b.alpha);rt=p+M;rf=p-1.25*M;step=tau/z
    def angle(r):
        a=acos(min(1.,rb/r))
        return (1-.055)/p+tan(b.alpha)-b.alpha-(tan(a)-a)
    pts=[]
    for i in range(-2,6):
        center=i*step
        pts.append(b.polar(rf,center-step*.5))
        side=list(np.linspace(max(rb,rf),rt,8))
        pts.extend([b.polar(r,center-angle(r)) for r in side])
        pts.append(b.polar(rt,center))
        pts.extend([b.polar(r,center+angle(r)) for r in side[::-1]])
    pts.append(b.polar(rf,5.5*step))
    pts.extend(b.polar(9.25,a) for a in np.linspace(5.5*step,-2.5*step,25))
    return poly(pts,15.1,24.4).rotate((0,0,0),X,phi-8)
def build():
    omit=['quadrant','dog_foot','pivot_outer','driveSquare','driveShaft','upper_bridge','lower_bridge']
    out={n:v for n,v in src.items() if n not in omit}
    solids={}
    def new(n,obj,template=None,group=None,hidden=None):
        solids[n]=obj
        t=mesh(obj)
        assert t.is_volume and t.body_count==1,n
        raw=np.round(t.triangles.reshape((-1,3))*100).astype('<i2').tobytes()
        _,g,h,c,_=src[template or n]
        out[n]=[n,group or g,h if hidden==None else hidden,c,base64.b64encode(gzip.compress(raw,4,mtime=0)).decode()]
        print(n,round(t.volume/1000,3),'cm3',flush=True)
    def translate(n,xyz):
        row=src[n]
        v=np.frombuffer(gzip.decompress(base64.b64decode(row[-1])),dtype='<i2').reshape(-1,3).copy()
        v+=np.round(np.array(xyz)*100).astype('<i2')
        out[n]=[*row[:-1],base64.b64encode(gzip.compress(v.tobytes(),4,mtime=0)).decode()]
    # A peripheral bayonet carries pull-out loads. Insert at -15° then turn to 0°.
    rotor=cz(31.7,-19.4,-11.55).faces('>Z').edges().chamfer(.32)
    for a in (30,150,270):
        lug=wedge(30,36.0,a-9.5,a+9.5,-19.4,-15.7)
        rotor=rotor.union(lug)
    for k in (-1,1):
        dog=slab(k*23-6,k*23+6,-13,13,-12,-.9,1.8).faces('>Z').edges().chamfer(.55)
        rotor=rotor.union(dog)
    rotor=rotor.union(cz(9,-12,-.85).faces('>Z').edges().chamfer(.65)).cut(m.key_cut())
    # Crescent track with deeper sockets only at the two ends.
    rotor=rotor.cut(wedge(19.65,28.35,90,180,-21,-16.75))
    for x,y in ((0,24),(-24,0)):
        rotor=rotor.cut(cz(4.35,-21,-13.6,x,y))
    new('09',rotor)
    # Back face, cylindrical bearing wall and retaining lip.
    shell=cz(39.5,-24.25,-11.95).edges('%Circle').chamfer(.65)
    shell=shell.cut(cz(32.1,-19.75,-10)).cut(cz(36.4,-19.75,-15.35))
    for a in (45,165,285):
        shell=shell.cut(wedge(31,36.45,a-10.5,a+10.5,-16,-10))
    # Lightening hole inside the track. Tilt ears grow straight out of the ring.
    shell=shell.cut(cz(13.0,-26,-18))
    for x in (-24.5,15):
        ear=(WP('YZ',origin=(x,0,0)).moveTo(15,-23.4).lineTo(11.9,-L)
             .threePointArc((0,-L-11.9),(-11.9,-L)).lineTo(-15,-23.4).close().extrude(9.5))
        shell=shell.union(ear.edges('>X or <X').fillet(1.0))
    shell=shell.cut(cx(7.25,-28,28,0,-L))
    # Plunger is trapped in housing by a separate printed transverse keeper.
    shell=shell.union(cz(7.55,-34,-23,0,24).faces('<Z').edges().chamfer(.65))
    shell=shell.cut(cz(4.3,-35,-18,0,24)).cut(cx(1.72,-9,9,24,-31.1))
    # Gear axis is X. Build the sector in the nominal horizontal hinge frame,
    # then put it on the right ear of the bayonet carrier.
    arm=hinge_sector().rotate((0,0,0),X,-90).translate((0,0,-L))
    new('fork',shell.union(arm))
    pin=cz(4,-36.5,-14.15,0,24).faces('>Z').edges().chamfer(.35)
    pin=pin.union(cz(7.5,-42.5,-35.7,0,24).edges('%Circle').chamfer(1))
    groove=box(-6,6,22.26,25.74,-31.1,-27.7)
    for z in (-31.1,-27.7):groove=groove.union(cx(1.74,-6,6,24,z))
    # Two opposed L-shaped windows in the plunger. A 60° twist traps
    # the keeper on a shoulder when the pin is pushed home.
    pocket=cx(1.74,-6,6,24,-31.1).rotate((0,24,0),(0,24,1),-LOCK)
    for start in [-LOCK,180-LOCK]:
        sector=wedge(.5,6,start,start+LOCK,-32.84,-29.36).translate((0,24,0))
        pocket=pocket.union(sector)
    groove=groove.union(pocket)
    pin=pin.cut(slab(-1.0,1.0,25.5,31,-43,-41.3,.8))
    for j in range(14):
        flute=cz(.85,-43,-35,7.88,24).rotate((0,24,0),(0,24,1),360*j/14)
        pin=pin.cut(flute)
    new('08',pin.cut(groove))
    new('keeper',cx(1.5,-8.25,7.35,24,-31.1).union(cx(2.35,-9.6,-7.75,24,-31.1)).edges('%Circle and <X').chamfer(.4),'endcap','head')
    # Pull the post and rack forward as a pair. End two pitches earlier.
    y=lift_y
    rail=slab(-10.5,10.5,30-shift,49-shift,23,196-top_trim,2.6).faces('>Z').edges().chamfer(1.2)
    new('rail',rail)
    rack=b.rack().rotate((0,39.5,0),(0,39.5,1),180).translate((0,-shift,0))
    new('rack',rack.cut(box(-9,9,13,35,195-top_trim,201)))
    for n in src:
        if n.startswith('tick'):translate(n,(0,-shift,0))
    translate('miniCollar',(0,base_move-shift/math.cos(radians(8)),0))
    # Central carriage and support on the inboard side of the pinion.
    guide=slab(-14.55,14.55,24-shift,55-shift,-54,7,3)
    bearing=cx(12.2,-14.5,14.5).union(box(-14.5,14.5,0,25,-12,7))
    guide=guide.union(bearing).cut(cx(7.25,-16,16))
    guide=guide.cut(slab(-11.1,11.1,29.45-shift,49.75-shift,-55,9,2.55)).cut(box(-8,8,13,31-shift,-55,8))
    bearing2=poly([(13,3),(13,23),(19,30),(29,30),(39,7),(39,1)],11.35,14.55).edges('|X').fillet(3)
    guide=guide.union(bearing2).cut(cx(4.5,10,16,dy,dz))
    # Both sides of the lower shaft.
    ear=poly([(y-10,-50),(y-10,-34),(26,-19),(36,-23),(36,-54),(y-4,-54)],-20,-14.5).edges('|X').fillet(3)
    new('backplate',ear.cut(cx(4.55,-21,-14,y,-42)))
    new('hubcap',cx(7,-22,-20,y,-42).edges('%Circle').chamfer(.7))
    # Two support lands behind sector. Sidewall attached at the carriage.
    lower=poly([(y-10,-51),(y-10,-34),(22,-19),(26.5,-11),(26.5,3),(42,3),(42,-35),(24,-54),(y-6,-54)],14.55,25.55).edges('|X').fillet(3)
    lower=lower.cut(cx(5,14,26,26,-32))
    lower=lower.cut(cx(4.55,14,26,y,-42))
    # Outside plate closes the gear train and carries the outboard bearing.
    plate=poly([(-10,-6),(-10,6),(0,26),(19,32),(30,31),(42,6),(42,-12),(28,-16),(15,-12),(1,-12)],25,30).edges('|X').fillet(4)
    plate=plate.union(lower).union(cx(9.2,25,30,y,-42))
    plate=plate.cut(cx(4.5,24,31,dy,dz)).cut(cx(4.5,24,31,y,-42)).cut(cx(7.3,24,31))
    for yy,zz in ((34,-5),(22,-44)):
        plate=plate.cut(cx(2.2,13,31,yy,zz))
        guide=guide.cut(cx(2.2,10.8,16,yy,zz))
    new('sideplate',plate)
    new('slide',guide)
    # Pinion with printed journals. Clipping the square allows it through
    # the 9 mm outboard bore. The knob retains the previous square socket.
    gear=b.gear(12,15.2,24.35).rotate((0,0,0),X,phi+180/12)
    shaft=cx(4.2,11.4,32.0).union(cx(4.45,15.2,24.35))
    sq=box(31.8,41,-3.65,3.65,-3.65,3.65).intersect(cx(4.2,31.7,41.1))
    new('tilt',gear.union(shaft).union(sq))
    new('pivot',b.spindle(7,-25,30.5))
    new('endcap',b.spindle(9,30.5,33.3),hidden=True)
    new('hub_spot',b.spindle(4,33.3,34.3),hidden=True)
    new('liftShaft',cx(4.2,-20,32))
    translate('liftSquare',(-shrink,0,0))
    translate('liftCrown',(-shrink,-shift,0))
    translate('driveCrown',(-shrink,dy-b.D,dz))
    for n,v in src.items():
        if v[1] in ('liftKnob','driveKnob'):translate(n,(-shrink,0,0))
    (root/'geometry.json').write_text(json.dumps(list(out.values())))
    return solids
if __name__=='__main__':build()
