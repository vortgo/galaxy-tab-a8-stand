from qc10 import *
def piece(n):
    return WP(obj=shape(n))
def sample(n,w,o=''):
    add(n,w,'trial',amber,o)
sample('A_Latch_guide',piece('25').intersect(box(68,105,-39,26,-18,0)))
sample('B_Slider',piece('26').intersect(box(69,89,-18,33,-10,0)))
for l,n in zip('CDEFG',['34','35','36','03','04']):
    source=next(k for k in meta if k.startswith(n+'_'))
    sample(l+'_'+source.split('_',1)[1],piece(n),meta[source][2])
sample('H_Pin_gauge',b.spindle(7,-19,19).cut(cx(4.05,-20,20)),'y-90')
sample('I_Corner',piece('26').intersect(box(103,130,54,93,-10,15)))
sample('J_Rack',piece('02').intersect(box(-20,20,5,45,97,135)),'y90')
sample('K_Pinion',piece('13'),'y90')
sample('L_Drive',piece('14').intersect(box(6,42,-10,10,-10,10)),'y-90')
