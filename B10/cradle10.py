from common10 import *
def fork():
    add('22_Fork',old(0),'head',dark,'y90','Вилка наклона с байонетом',(0,0,-36))
    p=old(2).translate((-PX,-PY,0))
    p=rz(p,-60).translate((PX,PY,0))
    add('23_Plunger',p,'key',amber,'','Фиксатор поворота',(0,0,-80))
    keep=old(3).union(cx(1.5,PX+6.6,PX+10.2,PY,-31.1))
    tip=WP('YZ',origin=(PX+7.56,PY,-31.1)).ellipse(1.91,1.31).workplane(offset=2.64).ellipse(1.21,1.1).loft()
    keep=keep.union(tip).cut(box(PX+1.35,PX+11,PY-.38,PY+.38,-34,-28))
    add('24_Keeper',keep,'head',black,'y-90','Штифт фиксатора',(-42,0,-58))
def bridge():
    from angle45 import wedge,RP,alpha
    rotor=cz(31.7,-19.4,-11.55).faces('>Z').edges().chamfer(.32)
    for a in (30,150,270):
        rotor=rotor.union(wedge(30,36.0,a-9.5,a+9.5,-19.4,-15.7))
    rotor=rotor.cut(wedge(RP-4.34,RP+4.34,alpha,alpha+90,-21,-16.75))
    for x0,y0 in ((PX,PY),(-PY,PX)):
        rotor=rotor.cut(cz(4.44,-21,-13.6,x0,y0))
    # No axial keyway through the new bridge. Deep end sockets kept intact.
    mid=slab(-91,95,-17,17,-12.6,-8.93,6).cut(cz(40.15,-14,-11.48))
    mid=mid.union(cz(27.5,-11.85,-1.2)).union(rotor)
    for k in (-1,1):
        for x,h in ((55.8,7.7),(79.45,13.7)):
            mid=mid.cut(slab(k*x-4.1,k*x+4.1,-h,h,-14,-8,3.8))
            for a in [-1,1]:
                j=k*x+a*8.15
                mid=mid.union(slab(j-1.76,j+1.76,-13,13,-10,-.62,1.25))
                # Returning flange traps the sliding arm, inserted from end
                j=k*x+a*5.76
                mid=mid.union(slab(j-1.15,j+1.15,-12,12,-2.36,-.62,.65))
        mid=mid.union(cz(3.55,-9.5,-6.8,k*44,0)).cut(cz(2.84,-14,0,44*k,0))
    # Replaceable leaf cassette. A single pinned rectangular socket reacts spring torque.
    mid=mid.union(slab(83.8,96.5,-34,-9,-12.6,-8.93,2.2))
    socket=slab(84.2,96.2,-33.5,-17.5,-10,-1,1.65)
    socket=socket.cut(box(85.9,94.5,-31.85,-19.15,-9,0)).cut(box(88.15,92.9,-22,-16,-9,0))
    mid=mid.union(socket).cut(cz(2.45,-14,0,90.2,-25.5))
    add('25_Bridge',mid,'screen',steel,'','Ротор и направляющие',(0,0,30))
def yokes():
    for upper in (True,False):
        rail=st.yoke(upper)
        if not upper:rail=rail.union(box(49.8,56,-26.2,-18.9,-8.5,-.35))
        for k in [-1,1]:
            x=k*(79.45 if upper else 55.8)
            lo,hi=(-17,33) if upper else (-28,5)
            for a in [-1,1]:
                j=x+a*6
                rail=rail.cut(box(j-1.83,j+1.83,lo,hi,-2.78,1))
        if upper:
            for yy in (-2.5,15.5):rail=rail.cut(box(82.25,87,yy-2.89,yy+2.89,-10,0))
        add('26_Top' if upper else '27_Bottom',rail,'high' if upper else 'low',dark,'z45','Верхние уголки' if upper else 'Нижние уголки',(0,54 if upper else -54,42))
def pivots():
    lever=st.capsule(44,0,80,0,9,-17.2,-13.1).cut(cz(2.84,-18,-12,44,0))
    for x in (56,80):
        lever=lever.union(cz(2.1,-13.35,-1.3,x,0).faces('>Z').edges().chamfer(.33))
    for i,k in enumerate([1,-1]):
        a=28+3*i
        add(str(a)+'_Lever',lever if k==1 else lever.mirror('YZ'),'right' if k==1 else 'left',amber,'','Рычаг '+('справа' if k==1 else 'слева'),(14*k,0,4))
        x=k*44
        shaft=cz(2.52,-17.6,-1.4,x,0).union(cz(3.78,-19.95,-17.52,x,0)).cut(box(x-1.38,x+1.38,-4,4,-6.6,-4.1))
        add(str(a+1)+'_Pin',shaft,'screen',black,'','Ось рычага',(14*k,0,-10))
        wedge=ry(clip_x(0,0,0,3.2),90).translate((x,0,-5.35))
        wedge=wedge.intersect(box(x-1.6,x+1.6,-8,8,-9,-1))
        wedge=wedge.cut(box(x-3,x+3,-8,8,-8,-6.34)).cut(box(x-3,x+3,-8,8,-4.36,-2))
        add(str(a+2)+'_Key',wedge,'screen',amber,'','Чека рычага',(0,27,42))
def leaf():
    # Finger pull toward +X from behind the tablet.
    rootblock=box(86.25,94.15,-31.45,-19.55,-8.55,-3.15).cut(cz(2.45,-10,0,90.2,-25.5))
    beam=box(89.45,90.95,-21,16.9,-8.15,-3.15)
    tongue=box(82.65,98,13.43,17.57,-8.15,-3.15)
    tongue=tongue.faces('<X').edges('|Z').chamfer(.56)
    handle=slab(96.5,102,11.8,19.2,-21.5,-3.15,1.6)
    spring=rootblock.union(beam).union(tongue).union(handle)
    spring=spring.edges(cq.selectors.BoxSelector((89.4,-19.61,-6),(91,-19.49,-5))).fillet(1.0)
    add('34_Trigger',spring,'tab',amber,'x180','Пружинная защёлка',(30,0,38))
    axle=cz(2.16,-17.35,-2.5,90.2,-25.5).union(cz(3.43,-2.85,-.65,90.2,-25.5))
    axle=axle.cut(box(88.96,91.44,-29,-22,-15.15,-12.78))
    add('35_Trigger_pin',axle,'screen',black,'x180','Палец защёлки',(25,0,66))
    key=rz(ry(clip_x(0,0,0,2.5),90),180)
    key=key.val().scale(.89).translate((90.2,-25.5,-13.96))
    key=WP(obj=key)
    add('36_Trigger_key',key,'screen',amber,'','Чека защёлки',(25,-15,2))
if __name__=='__main__':
    for fn in sys.argv[1:] or ['fork','bridge','yokes','pivots','leaf']:globals()[fn]()
