"""B08 tilt changes relative to B07. Nominal upper angle 45 degrees."""
from cradle import *
from cad07 import hinge_sector,wedge,dy,dz,lift_y,L,LOCK,poly
PX,PY=-17.4,19.75
RP=math.hypot(PX,PY)
alpha=math.degrees(math.atan2(PY,PX))
def parts45():
    shapes={}
    def new(n,s):
        assert s.val().isValid() and len(s.solids().vals())==1,n
        shapes[n]=s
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
    rotor=rotor.cut(wedge(RP-4.35,RP+4.35,alpha,alpha+90,-21,-16.75))
    for x,y in ((PX,PY),(-PY,PX)):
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
    shell=shell.union(cz(7.15,-34,-23,PX,PY).faces('<Z').edges().chamfer(.65))
    shell=shell.cut(cz(4.3,-35,-18,PX,PY)).cut(cx(1.72,PX-9,PX+9,PY,-31.1))
    # Gear axis is X. Build the sector in the nominal horizontal hinge frame,
    # then put it on the right ear of the bayonet carrier.
    # A fixed lug in the cover runs in an arc on the sector. A 0.25 mm
    # clearance at each end lets the locking crown fully seat at 0 and 45.
    phi_stop=34.5
    R_stop=16.2
    slotR=2.60
    def at(a):return c.b.polar(R_stop,math.radians(a))
    arc=wedge(R_stop-slotR,R_stop+slotR,phi_stop-8,phi_stop+37,18.75,26)
    for angle in [phi_stop-8,phi_stop+37]:
        arc=arc.union(cz(slotR,18.75,26,*at(angle)))
    arc=arc.rotate((0,0,0),(1,1,1),120)
    arm=hinge_sector().cut(arc).rotate((0,0,0),X,-90).translate((0,0,-L))
    new('fork',shell.union(arm))
    pin=cz(4,-36.5,-14.15,0,24).faces('>Z').edges().chamfer(.35)
    pin=pin.union(cz(6.15,-42.5,-35.7,0,24).edges('%Circle').chamfer(1))
    groove=box(-6,6,22.26,25.74,-31.1,-27.7)
    for z in (-31.1,-27.7):groove=groove.union(cx(1.74,-6,6,24,z))
    # Two opposed L-shaped windows in the plunger. A 60° twist traps
    # the keeper on a shoulder when the pin is pushed home.
    pocket=cx(1.74,-6,6,24,-31.1).rotate((0,24,0),(0,24,1),-LOCK)
    for start in [-LOCK,180-LOCK]:
        sector=wedge(.5,6,start,start+LOCK,-32.84,-29.36).translate((0,24,0))
        pocket=pocket.union(sector)
    groove=groove.union(pocket)
    pin=pin.cut(slab(-1.0,1.0,25.5,29,-43,-41.3,.8))
    for j in range(14):
        flute=cz(.85,-43,-35,6.55,24).rotate((0,24,0),(0,24,1),360*j/14)
        pin=pin.cut(flute)
    new('08',pin.cut(groove).translate((PX,PY-24,0)))
    new('keeper',cx(1.5,-8.25,7.35,24,-31.1).union(cx(2.35,-9.6,-7.75,24,-31.1)).edges('%Circle and <X').chamfer(.4).translate((PX,PY-24,0)))
    y=lift_y
    lower=poly([(y-10,-51),(y-10,-34),(22,-19),(26.5,-11),(26.5,3),(42,3),(42,-35),(24,-54),(y-6,-54)],14.55,25.55).edges('|X').fillet(3)
    lower=lower.cut(cx(5,14,26,26,-32))
    lower=lower.cut(cx(4.55,14,26,y,-42))
    # Outside plate closes the gear train and carries the outboard bearing.
    plate=poly([(-10,-6),(-10,6),(0,26),(19,32),(30,31),(42,6),(42,-12),(28,-16),(15,-12),(1,-12)],25,30).edges('|X').fillet(4)
    plate=plate.union(lower).union(cx(9.2,25,30,y,-42))
    plate=plate.cut(cx(4.5,24,31,dy,dz)).cut(cx(4.5,24,31,y,-42)).cut(cx(7.3,24,31))
    for yy,zz in ((34,-5),(22,-44)):
        plate=plate.cut(cx(2.2,13,31,yy,zz))


    # Clear the rear wall of the rotating support plus 1.25 mm at 45 deg.
    def limit(z):
        a=math.radians(45-8)
        return (-12.5+z*math.sin(a))/math.cos(a)
    cut=c.b.poly([(-60,-65),(limit(-65),-65),(limit(55),55),(-60,55)],24.8,31)
    plate=plate.cut(cut)
    limit_pin=cx(2.35,19.3,25.9,*at(phi_stop)).faces('<X').edges().chamfer(.32)
    new('sideplate',plate.union(limit_pin))
    # Ease the upper left edge of the carriage for release at full incline.
    guide=cq.importers.importStep(str(root.parent/'B07/B07_tilt.step')).solids().vals()[5]
    notch=WP('XZ',origin=(0,30,0)).polyline([(-16,3),(-10,9),(-10,15),(-16,15)]).close().extrude(21)
    new('slide',WP(obj=guide).cut(notch))
    return shapes
def update():
    shapes=parts45()
    rows={r[0]:r for r in json.loads((root/'geometry.json').read_text())}
    for n,obj in shapes.items():
        t=mesh(obj);assert t.is_volume,n
        print(n,t.volume/1000)
        raw=np.round(t.triangles.reshape((-1,3))*100).astype('<i2').tobytes()
        rows[n][-1]=base64.b64encode(gzip.compress(raw,4,mtime=0)).decode()
    (root/'geometry.json').write_text(json.dumps(list(rows.values())))
if __name__=='__main__':update()
