"""Check below the display and frame in indexed positions and during rotation."""
from stability import *
def run():
    cloud=np.vstack([m.vertices for k,(g,m) in meshes.items() if k in ('11','12','case')])
    outer=[p for p in (0,90)]
    configs=[(h,t,q) for q,h in ((0,120),(90,148)) for t in range(31)]
    configs += [(172,t,q) for t in range(31) for q in range(91)]
    result=[]
    for h,t,q in configs:
        s=pose(h,t,q)['screen']
        z=float((cloud@s[2,:3]).min()+s[2,3])
        result.append((z,h,t,q))
    entry=min(result)
    print(len(result),'poses. Minimum frame height / H / T / Q',entry)
    for k,data in cfg.items():
        clear=entry[0]-data['height']
        print(k,'clearance from plane of flat top, mm',round(clear,3))
        assert clear>0
if __name__=='__main__':run()
