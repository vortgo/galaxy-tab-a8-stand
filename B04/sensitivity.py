"""Minimum plate mass to equal baseline restoring moments and normal-screen press thresholds."""
from stability import *
def compare():
    poses,tops,corners,force=pointcloud()
    def model(name,base_weight):
        plate=cfg[name];s=representation(plate)
        both=body(tops,name)+slab(name,base_weight)
        mom=(both[:,3,None]*s-both[:,:2]@n.T)*9.81e-6
        arm=((corners[:,:,2,None]*(force[:,:2]@n.T)[:,None,:]+force[:,2,None,None]*(s-corners[:,:,:2]@n.T)).max(axis=1))
        return mom,arm,(s-n@slab(name,1)[:2])*9.81e-6
    print('B03_g,mini_min_g,open_min_g')
    for b in [150,180,190,200,210,220]:
        m,a,_=model('full',b)
        f=(m/np.maximum(a,.00001)).min(axis=1)
        vals=[]
        for k in ('mini','open'):
            empty,arm,c=model(k,0)
            vals.append(math.ceil(np.max((np.maximum(f[:,None]*arm,m)-empty)/c)))
        print(b,*vals,sep=',')
if __name__=='__main__':compare()
