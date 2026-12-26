from validate import *
s=bal.s
b4=bal.trials('mini',old.before,old.basepose)
b5=bal.trials('mini',old.after,old.pose)
base=bal.trials('mini',geom,pose)
orig=s.rho
def alt(shift,rho):
    s.rho=rho
    change=SHIFT-shift
    def move(*p):
        d=pose(*p)
        for g in d:
            if g!='base':d[g][1,3]+=change
        return d
    m,g=geom['miniCollar']
    ng=dict(geom,miniCollar=(m.copy().apply_translation([0,change,0]),g))
    return bal.trials('mini',ng,move)
for rho in [.00081,.00083,.00085,.00088,.00090,.000925,.00095]:
    a=[]
    for shift in range(10,18):
        x=alt(shift,rho)
        b=bal.metrics(b4,350,x,350)
        a.append((min(b['worst_horizontal'],b['worst_press']),shift,rho,x['upper_mass'],b,bal.metrics(b5,350,x,350)))
    print(max(a),flush=True)
