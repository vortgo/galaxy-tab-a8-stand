p='common10.py'
s=open(p).read()
s=s[:s.index('    pin=box(x-1.11')]+'''    # Two flexible tines snap out when the shoulders clear the cross-hole.
    a=r+0.38
    front=[(-a-2.95,.76),(-a-.48,1.58),(-a,1.58),(-a,1.12),(r+.45,1.12),(r+.45,2.1),(r+2.55,2.1)]
    profile=front+[(g,-h) for g,h in reversed(front)]
    pin=b.poly(profile,x-1.11,x+1.11)
    pin=pin.cut(box(x-2,x+2,-a-4,r-1.1,-.28,.28))
    return pin.translate((0,yy,z))
'''+s[s.index('def window'):]
open(p,'w').write(s)
p='stand.py'
s=open(p).read().replace('cx(5.5,-13.95','cx(6.5,-13.95').replace('knob=old(7).cut','knob=old(7).cut(box(45.1,49,-18,18,-18,18)).cut')
open(p,'w').write(s)
p='cradle10.py'
s=open(p).read().replace("def fork():",'''def fork():''')
s=s.replace("    add('24_Keeper',old(3)","""    keep=old(3).union(cx(1.5,PX+6.6,PX+10.2,PY,-31.1))
    tip=WP('YZ',origin=(PX+7.56,PY,-31.1)).circle(1.94).workplane(offset=2.64).circle(1.15).loft()
    keep=keep.union(tip).cut(box(PX+1.35,PX+11,PY-.38,PY+.38,-34,-28))
    add('24_Keeper',keep""")
s=s.replace('''        wedge=box(x-.99,x+.99,-6,5.1,-6.34,-4.36).faces('<Y').edges().chamfer(.37)
        wedge=wedge.union(box(x-1.75,x+1.75,4.7,6.6,-6.34,-4.36))''','''        wedge=ry(clip_x(0,0,0,3.2),90).translate((x,0,-5.35))
        wedge=wedge.cut(box(x-3,x+3,-8,8,-8,-6.34)).cut(box(x-3,x+3,-8,8,-4.36,-2))''')
s=s.replace('''    key=box(89.34,91.06,-30.8,-21.5,-14.92,-13.01).faces('>Y').edges().chamfer(.35)
    key=key.union(box(88.6,91.8,-31.85,-30.2,-14.92,-13.01))''','''    key=rz(ry(clip_x(0,0,0,2.5),90),180)
    key=key.val().scale(.89).translate((90.2,-25.5,-13.96))
    key=WP(obj=key)''')
s=s.replace('yy-2.58,yy+2.58','yy-2.89,yy+2.89')
open(p,'w').write(s)
p='travel.py';s=open(p).read().replace('np.linspace(38,0,77)','np.linspace(38,.05,77)').replace("'05 06 02 22'","'05 02'").replace("    test('Lower gear through", """    test('Install fork before cover','22 23 24 25','05 02 13 14',(shift(at(h=160,t=0),'22 23 24 25',(0,-s,0)) for s in np.linspace(80,0,81)))
    test('Lower gear through""")
open(p,'w').write(s)
