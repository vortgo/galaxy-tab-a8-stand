"""Use B06 target effective density to compare with the new carriage."""
import check07 as c
from common import *
bal=c.bal
bal.s.rho=.00085
b6=bal.trials('mini',c.prev.geom,c.prev.pose)
def compute(move):
    def world(*args):
        d=c.pose(*args)
        for g in d:
            if g!='base':d[g][1,3]+=move-base_move
        return d
    collar,g=c.geom['miniCollar']
    b7=bal.trials('mini',dict(c.geom,miniCollar=(collar.copy().apply_translation([0,move-base_move,0]),g)),world)
    return b7
def run():
    print('B06 at 0.85 g/cm3',b6['upper_mass'],'g',bal.metrics(b6,350,b6,350))
    for move in np.arange(-3,4,.5):
        b7=compute(move)
        print('B07',move,'mm',b7['upper_mass'],'g',bal.metrics(b6,350,b7,350))
    for rho in [.709,.85,.87,.88,.90]:
        bal.s.rho=rho/1000
        b7=compute(base_move)
        print('Proposed offset',base_move,'rho',rho,'g/cm3',b7['upper_mass'],'g',bal.metrics(b6,350,b7,350))
if __name__=='__main__':run()
