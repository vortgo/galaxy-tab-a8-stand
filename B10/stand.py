from common10 import *
def stand():
    d=prev.pose(160,0,0)['fixed']
    def floor(w):return rx(w,-8).translate(tuple(d[:3,3]))
    foot=slab(-68,68,-88,60,0,16,18).faces('>Z').edges().chamfer(3.2).faces('<Z').edges().chamfer(.85)
    cuff=slab(-19,19,-18,18,14,34,6).faces('>Z').edges().chamfer(2.6)
    foot=foot.union(cuff).cut(floor(slab(-10.82,10.82,19.68,39.32,9.7,66,2.85)))
    foot=foot.cut(floor(cx(4.05,-22,22,29.5,26)))
    add('01_Base',foot,'base',dark,'','Основание', (0,0,-60))
    rail=slab(-10.5,10.5,20,39,10,188,2.6).faces('>Z').edges().chamfer(1.0)
    rack=b.rack().rotate((0,39.5,0),(0,39.5,1),180).translate((0,-10,0)).cut(box(-9,9,13,35,187,201))
    rail=rail.union(rack).cut(cx(4.05,-13,13,29.5,26)).cut(box(-15,15,36.6,42,75.2,162.8))
    # Scale on side. Align with bottom of sliding carrier (z=-54).
    for v in range(120,201,4):
        rail=rail.cut(box(-11,-9.86,24,34 if v%20==0 or v==172 else 29,v-54.35,v-53.65))
    add('02_Rack',rail,'fixed',steel,'y90','Стойка с рейкой',(0,0,22))
    p,k=thru(-19,19,29.5,26)
    add('03_Foot_pin',p,'fixed',black,'y-90','Палец основания',(-58,0,-35))
    add('04_Foot_key',k,'fixed',amber,'y90','Чека основания',(35,0,-35))
def carriage():
    guide=old(5)
    ear=b.poly([(y-10,-50),(y-10,-34),(26,-19),(36,-23),(36,-54),(y-4,-54)],-20,-14.5).edges('|X').fillet(3)
    guide=guide.union(ear.cut(cx(6.3,-22,-14.55,41,-41)).cut(cx(4.55,-21,-14,y,-42)))
    guide=guide.union(box(-14.55,14.55,40,51,-52,3).edges('|X').fillet(3))
    plate=old(6)
    # Continuous spine on the outside of the cover. No loose bosses.
    plate=plate.union(b.poly([(30,-47),(36,-50),(51,-50),(51,2),(36,2),(30,-7)],14.55,30).edges('|X').fillet(3))
    for k,(yy,z) in enumerate([(41,-41),(45,-9)]):
        h=cx(4.05,-16,31,yy,z)
        guide=guide.cut(h);plate=plate.cut(h)
        p,w=thru(-14.55,30,yy,z)
        add(f'{7+2*k:02}_Retainer',p,'slide',black,'y-90',['Нижний ограничитель хода','Верхний палец крышки'][k],(-62,0,0))
        add(f'{8+2*k:02}_Cotter',w,'slide',amber,'y90','Чека крышки',(78,15,0))
    add('05_Carriage',guide,'slide',steel,'y-90','Каретка',(-18,10,0))
    add('06_Cover',plate,'slide',dark,'y-90','Крышка и венцы',(60,0,0))
    shaft=old(8).union(cx(7,-32,-23)).cut(window(-26.1,0,0))
    add('11_Hinge',shaft,'slide',black,'y90','Ось наклона',(108,0,0))
    add('12_Hinge_key',clip_x(-26.1,0,0,7),'slide',amber,'y90','Чека шарнира',(-68,-24,0))
def flat(a,bx):return box(a,bx,-3.65,3.65,-3.65,3.65).intersect(cx(4.2,a-.1,bx+.1))
def drive():
    # Separate pinion enters via the exposed front. Axle then slides through from left.
    gear=b.gear(20,-6,6).union(cx(6.5,-13.95,13.95)).cut(box(-15,15,-3.91,3.91,-3.91,3.91))
    add('13_Lift20',gear,'lift',amber,'y90','Шестерня высоты, 20 зубьев',(0,-42,-12))
    lower=flat(-20.6,54).union(cx(6.6,-23,-20.4))
    upper=old(4).union(flat(38,54))
    for i,(sh,g,lab) in enumerate([(lower,'lift','Вал высоты'),(upper,'drive','Вал наклона, 12 зубьев')]):
        a=14+i*4
        sh=sh.cut(window(50.15,0,0))
        add(str(a)+'_Shaft',sh,g,amber if i else black,'y-90',lab,((34 if i else -100),0,0))
        knob=old(7).cut(box(45.1,49,-18,18,-18,18)).cut(box(30,48,-3.96,3.96,-3.96,3.96))
        if not i:
            # reuse the 4 dog layout but widen the lower handwheel
            knob=cx(18,34.4,44).edges('%Circle').chamfer(1.1)
            pts=[b.polar(18,j*math.tau/48) for j in range(48)]
            knob=knob.cut(WP('YZ',origin=(34,0,0)).pushPoints(pts).circle(.63).extrude(11,combine=False))
            for j in range(4):
                dog=box(31.9,35,10.2,16.3,-.93,.93).faces('<X').edges().chamfer(.33)
                knob=knob.union(rx(dog,j*90))
            knob=knob.union(b.spindle(14,43.95,45.1)).cut(box(30,48,-3.96,3.96,-3.96,3.96))
        add(str(a+1)+'_Dial',knob,g+'Knob',amber,'y90','Ручка '+('наклона' if i else 'высоты'),(100,0,0))
        add(str(a+2)+'_Cross',clip_x(50.15,0,0,4.2),g,black,'y90','Чека ручки',(145,0,0))
        # Clip over flats, throat 7.30. Positive projection behind shaft.
        u=cx(8,45.72,48.65).cut(box(45,49,-4,4,-10,4))
        u=u.cut(box(44,50,-10,-5.75,-10,2.5)).cut(box(44,50,5.75,10,-10,2.5))
        for sign in (-1,1):
            u=u.union(cx(.72,45.72,48.65,sign*4.18,-4.64))
        u=u.union(box(45.72,48.65,-4,4,6,11).edges('|X').fillet(1))
        add(str(a+3)+'_Safety',u,g,steel,'y90','Скоба блокировки ручки',(127,0,15))
if __name__=='__main__':
    for fn in sys.argv[1:] or ['stand','carriage','drive']:globals()[fn]()
