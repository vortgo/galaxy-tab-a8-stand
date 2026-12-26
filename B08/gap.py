from check08 import *
a.geo=geom
p,q=a.cm(['08']),a.cm(['slide'])
worst=[]
for k in [0,1.7,3.4]:
    test=[]
    for t in np.linspace(0,45,91):
        d=pose(172,t,0,0,0,k)
        w=np.linalg.inv(d['slide'])@d['key']
        p.set_transform('08',w)
        gap,data=p.min_distance_other(q,return_data=True)
        test.append((gap,t,k,data.point('slide'),data.point('08')))
    print(min(test,key=lambda u:u[0]))
