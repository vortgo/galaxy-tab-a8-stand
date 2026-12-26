"""Static rigid-body check for B04; masses are design assumptions, not measurements.
Coordinates in mm, mass in grams. Screen faces -Y. Contact surfaces on a flat desk.
"""
from pathlib import Path
import sys, gzip, base64,json, math
import numpy as np
import trimesh as tm
root=Path(__file__).parent.resolve()
sys.path.insert(0,str(root.parent/'B03'))
from checks import setup
pose=setup(8,18)
cfg=json.loads((root/'bases.json').read_text())
meshes={}
for name,group,hidden,col,raw in json.loads((root/'geometry.json').read_text()):
    v=np.frombuffer(gzip.decompress(base64.b64decode(raw)),dtype='<i2').reshape(-1,3)*.01
    meshes[name]=(group,tm.Trimesh(v,np.arange(len(v)).reshape(-1,3),process=False))
def relative(m):
    return np.r_[m.center_mass,1]
def upper():
    by_group={}
    for n,(g,m) in meshes.items():
        if g=='base' or n in ('case','camera','display'):continue
        by_group[g]=by_group.get(g,0)+m.volume*relative(m)
    return by_group
by_group=upper()
top_M=850 # 508g tablet + 342g upper parts incl collar, excluding main slab
rho=(top_M-508)/(sum(v[3] for v in by_group.values())+meshes['fullCollar'][1].volume)
deg=np.radians(np.arange(360))
n=np.column_stack([np.cos(deg),np.sin(deg)])
def representation(c):
    center=np.array([0,-14,0,0])
    # Support function of rounded contact rectangle. Opening on front stays inside its hull.
    w,d,r=c['width']/2,c['depth']/2,c['radius']
    return np.abs(n)@np.array([w-r,d-r])+(r-1)+n@center[:2]
def body(top,model):
    collar=meshes[model+'Collar'][1]
    return top+relative(collar)*collar.volume*rho
def slab(model,mass):
    return relative(meshes[model+'Base'][1])*mass
def pointcloud():
    results=[]
    for q,start in [(0,120),(90,148)]:
        for h in range(start,201,4):
            for t in range(0,31,5):
                p=pose(h,t,q)
                top=rho*sum(p[g]@v for g,v in by_group.items())+508*p['screen']@np.array([0,0,3.45,1])
                # Rectangular envelope of the display in B01, maximum applied moment per edge normal
                edge=np.array([(p['screen']@[x,y,6.9,1])[:3] for x in (-113.4,113.4) for y in (-71,71)])
                results.append(([q,h,t],top,edge,-p['screen'][:3,2]))
    return [np.array(x) for x in zip(*results)]
def compute():
    poses,tops,corners,force=pointcloud()
    out={};ref=None
    for model in cfg:
        c=cfg[model];support=representation(c)
        # Compare actual convex hull to the analytic support in all sampled directions.
        v=meshes[model+'Base'][1].vertices
        v=np.unique(v[v[:,2]==0],axis=0)
        err=np.max(abs((v[:,:2]@n.T).max(axis=0)-support))
        assert err<.04,(model,err)
        top=body(tops,model)
        total=top+slab(model,c['base_g'])
        G=total[:,3]
        moment=(G[:,None]*support-total[:,:2]@n.T)*(9.81e-6) # N*m
        assert moment.min()>0
        # Fcrit for perpendicular press at any point in the rectangular display.
        arm=(corners[:,:,2,None]*(force[:,:2]@n.T)[:,None,:]+force[:,2,None,None]*(support-corners[:,:,:2]@n.T)).max(axis=1)
        crit=moment/np.maximum(arm,.00001)*1000
        if ref is None:ref=(moment,crit)
        # Minimum plate mass with this geometry to keep the B03 moments in all directions.
        per_g=(support-n@slab(model,1)[:2])*9.81e-6
        m_min=np.max(c['base_g']+(ref[0]-moment)/per_g)
        if model=='mini':
            print('Critical press change vs full at',poses[np.argmin(crit.min(axis=1)/ref[1].min(axis=1))])
        m_press=np.max(c['base_g']+(ref[1].min(axis=1)[:,None]*arm/1000-moment)/per_g)
        front,back,side=[moment[:,i].min() for i in [270,90,0]]
        print(model,'COM full height portrait 30',np.round(total[-1,:3]/total[-1,3],2))
        j=np.unravel_index(np.argmin(crit),crit.shape)
        out[model]=dict(min_press_mass_g=round(float(m_press),1),min_horizontal_mass_g=round(float(m_min),1),
          top_mass_g=round(float(top[0,3]),1),min_front_Nm=round(float(front),4),
          min_rear_Nm=round(float(back),4),min_side_Nm=round(float(side),4),
          worst_moment_ratio=round(float(np.min(moment/ref[0])),4),
          least_press_N=round(float(crit.min()),3),least_press_pose_q_h_t=poses[j[0]].tolist(),
          worst_press_threshold_ratio=round(float(np.min(crit.min(axis=1)/ref[1].min(axis=1))),4),
          support_error_mm=round(float(err),4))
        print(model,out[model])
        # Ratios relative to a fixed B03 plate of 180g under exactly the same loads.
        table={}
        for mass in range(130,int(c['solid_cm3']*1.24)+1,5):
            test=moment+(mass-c['base_g'])*per_g
            table[mass]=[round(100*float((test/ref[0]).min()),2),
                round(100*float(((test*1000/np.maximum(arm,.00001)).min(axis=1)/ref[1].min(axis=1)).min()),2)]
        out[model]['sweep']=table
    print('poses',len(poses),'directions',len(n))
    (root/'stability.json').write_text(json.dumps(out,indent=2))
if __name__=='__main__':compute()
