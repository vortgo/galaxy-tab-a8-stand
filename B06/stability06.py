"""Find post displacement that preserves B05 support and pressure thresholds."""
from validate import *
def run():
    b5=bal.trials('mini',old.after,old.pose)
    b4=bal.trials('mini',old.before,old.basepose)
    b6=bal.trials('mini',geom,pose)
    print('rho',bal.s.rho,'masses B04 B05 B06',b4['upper_mass'],b5['upper_mass'],b6['upper_mass'])
    for b in (b4,b5,b6):
        print(bal.metrics(b,350,b,350))
    def move(n):
        extra=SHIFT-n
        def displace(*p):
            d=pose(*p)
            for g in d:
                if g!='base':d[g][1,3]+=extra
            return d
        collar,g=geom['miniCollar']
        alt=dict(geom,miniCollar=(collar.copy().apply_translation([0,extra,0]),g))
        return bal.trials('mini',alt,displace)
    def row(candidate,mass):
        print('vs B05',bal.metrics(b5,350,candidate,mass),'vs B04',bal.metrics(b4,350,candidate,mass))
    for n in [0,*np.arange(9,17,.5)]:
        print('shift mm',n,end=' ');row(move(n),350)
    for mass in (350,365,375,380):
        print('Chosen shift',SHIFT,'mm',mass,'g',end=' ');row(b6,mass)
    print('Sensitivity to effective printed density of all parts EXCEPT tablet and slab')
    nominal=bal.s.rho
    for rho in [.78,.81,.83,.85,.87,.90]:
        bal.s.rho=rho/1000
        test=bal.trials('mini',geom,pose)
        print('g/cm3',rho,'upper grams including tablet',test['upper_mass'],end=' ');row(test,350)
    bal.s.rho=nominal
if __name__=='__main__':run()
