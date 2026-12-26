"""Re-use B04 support geometry and density estimate, evaluating B05 with these same inputs."""
from check import *
sys.path.insert(0,str(root.parent/'B04'))
import stability as s
def trials(id,geom,mats):
    s.meshes={n:(g,m) for n,(m,g) in geom.items()}
    s.by_group=s.upper()
    s.pose=mats
    poses,tops,corners,force=s.pointcloud()
    h=s.representation(s.cfg[id])
    top=s.body(tops,id)
    uni=s.slab(id,1)
    per=(h-s.n@uni[:2])*9.81e-6
    m=(top[:,3,None]*h-top[:,:2]@s.n.T)*9.81e-6
    L=(corners[:,:,2,None]*(force[:,:2]@s.n.T)[:,None,:]+force[:,2,None,None]*(h-corners[:,:,:2]@s.n.T)).max(axis=1)
    return dict(arm=L,per=per,m=m,upper_mass=round(float(top[0,3]),1))
def metrics(ref,base,candidate,weight):
    orig=ref['m']+ref['per']*base
    press=(orig/np.maximum(ref['arm'],1e-5)).min(axis=1)
    mom=candidate['m']+candidate['per']*weight
    p2=(mom/np.maximum(candidate['arm'],1e-5)).min(axis=1)
    minimum=np.max((np.maximum(orig,press[:,None]*candidate['arm'])-candidate['m'])/candidate['per'])
    return dict(worst_horizontal=round(float(np.min(mom/orig)),4),worst_press=round(float(min(p2/press)),4),
                min_press_N=round(float(min(p2)*1000),3),required_plate_g=math.ceil(minimum))
if __name__=='__main__':
    old=load(json.loads((root.parent/'B04/geometry.json').read_text()))
    b3=trials('full',old,basepose);b4=trials('mini',old,basepose);b5=trials('mini',after,pose)
    print('B03 / B04 / B05 overhead mass in g, model only:',[x['upper_mass'] for x in (b3,b4,b5)])
    for mass in (350,365,375):
        print('B05',mass,'g vs B03 180g',metrics(b3,180,b5,mass))
        print('B05',mass,'g vs B04 350g',metrics(b4,350,b5,mass))
    # Sensitivity to print mass. This only densifies the rotating frame and its hub.
    original=s.upper
    def heavier():
        d=original()
        d['screen']*=1+45/s.rho/d['screen'][3]
        return d
    s.upper=heavier
    b5h=trials('mini',after,pose)
    print('B05 rotating parts, nominal g',round(s.by_group['screen'][3]*s.rho-45,1),'alternative g',round(s.by_group['screen'][3]*s.rho,1))
    print('B05 +45 g in rotating parts vs B04',metrics(b4,350,b5h,350))
    print('B05 +45 g in rotating parts vs B03',metrics(b3,180,b5h,350))
