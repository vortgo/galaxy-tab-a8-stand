"""Kinematics and dimensions for the B05 study. Checks a selection of pairs."""
from compact import *
import trimesh as tm
from trimesh.transformations import translation_matrix as tr, rotation_matrix as rot
sys.path.insert(0,str(root.parent/'B03'))
from checks import setup,a
basepose=setup(8,18)
def pose(h,t,q,height_open=0,tilt_open=0,key=0):
    d=basepose(h,t,q,height_open,tilt_open,key)
    d['lift']=d['slide']@tr((0,B,-drop))@rot(-(h-120)/R,X)
    d['liftKnob']=d['lift']@tr([height_open,0,0])
    for g in ('head','key','screen'):d[g]=d[g]@tr([0,0,length-57])
    return d
def load(records):
    out={}
    for name,g,hide,c,raw in records:
        v=np.frombuffer(gzip.decompress(base64.b64decode(raw)),dtype='<i2').reshape(-1,3)*.01
        out[name]=(tm.Trimesh(v,np.arange(len(v)).reshape(-1,3)),g)
        m=out[name][0];m.update_faces(np.all(np.diff(np.sort(m.faces,axis=1),axis=1)>0,axis=1))
    return out
before=load(source.values())
after=load(json.loads((root/'geometry.json').read_text()))
def dimensions(models,world):
    r={}
    for t in (0,10,30):
        d=world(160,t,0)
        base=d['screen'][:3,3]
        p={name:tm.transform_points(m.vertices,d[g])-base for name,(m,g) in models.items()}
        selected=[n for n,(m,g) in models.items() if g not in ('base','fixed') and n not in ('case','camera','display')]
        rearmost=max(selected,key=lambda n:p[n][:,1].max())
        r[str(t)]=dict(horizontal=round(float(p[rearmost][:,1].max()),2),part=rearmost)
    r['carrier_cm3']=round(sum(m.volume for n,(m,g) in models.items() if n in ('11','12','fork','09','10','13','14','08'))/1000,2)
    r['mechanism_cm3']=round(sum(m.volume for n,(m,g) in models.items() if g not in ('base','fixed') and n not in ('case','camera','display'))/1000,2)
    return r
def run():
    assert all(m.is_volume for n,(m,g) in after.items() if n in ('11','12','fork','09','slide','backplate','sideplate'))
    v={'B04':dimensions(before,basepose),'B05':dimensions(after,pose)}
    print(json.dumps(v,indent=2));(root/'dimensions.json').write_text(json.dumps(v,indent=2))
    a.matrices=pose;a.geo=after
    count=0
    count+=a.verify('rack and pinion',['rack'],['lift'],[(h,0,0) for h in np.linspace(120,200,401)])
    count+=a.verify('carriage and rail',a.labels('fixed'),a.labels('slide','lift','drive','liftKnob','driveKnob'),[(h,10,0) for h in range(120,201)])
    positions=[(h,t,0) for h in (120,160,200) for t in range(31)]+[(172,t,q,0,0,17) for t in (0,10,20,30) for q in range(91)]+[(148,t,90) for t in range(31)]
    count+=a.verify('tablet and head vs drive and rail',a.labels('base','fixed','slide','drive','driveKnob','lift','liftKnob'),a.labels('head','screen','key','tilt'),positions)
    count+=a.verify('rotation of carrier in fork',a.labels('head'),a.labels('screen'),[(172,0,q,0,0,17) for q in range(91)])
    count+=a.verify('key insertion',a.labels('head','screen'),a.labels('key'),[(172,0,q,0,0,k) for k in range(17) for q in (0,90)])
    count+=a.verify('lock',['liftCrown'],a.labels('liftKnob'),[(h,0,0,x) for h in range(120,201,4) for x in (0,1.3,2.7)])
    count+=a.verify('diametric clearance of handwheels',a.labels('liftKnob'),a.labels('driveKnob'),[(h,t,0) for h in range(120,201,4) for t in range(0,31,5)])
    count+=a.verify('pinion travel',['sideplate','slide','backplate'],['lift','liftShaft'],[(h,0,0) for h in np.linspace(120,200,81)])
    count+=a.verify('holder and case',['11','12'],['case','camera','display','13','14','09','10'],[(160,0,0)])
    print('contacts to review',count)
    if count:raise RuntimeError('Check geometry')
if __name__=='__main__':run()
