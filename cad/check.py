"""Rebuild, validate STLs, verify rigid-body motion, and export preview meshes."""
from model import *
import trimesh as tm
from trimesh.collision import CollisionManager
from trimesh.transformations import rotation_matrix as rot, translation_matrix as tr
import itertools, math
def xf(g,t,a):
    if g=='fixed': return np.eye(4)
    m=tr([0,0,POST_Z])@rot(radians(90-t),X)@tr([0,0,OFFSET])
    return m@rot(radians(-a),Z) if g=='frame' else m
def convert(s):
    v,f=s.tessellate(.028,.1)
    return tm.Trimesh(np.array([a.toTuple() for a in v]),np.array(f))
def reference():
    return dict(case=tablet(),display=slab(-113.4,113.4,-71,71,T-.1,T+.08,3).val(),
                camera=cz(6,-1.7,.1,-109,67).val())
def validate():
    meshes={n:convert(p['shape']) for n,p in parts.items()}
    for n,s in reference().items():
        parts[n]=dict(group='frame',shape=s)
        meshes[n]=convert(s)
    for n,m in meshes.items():
        assert m.is_volume,n
    for d in ('tests','stl'):
        for file in sorted((ROOT/d).glob('*.stl')):
            m=tm.load_mesh(file)
            if not (m.is_volume and m.body_count==1 and m.is_watertight):
                raise RuntimeError(('MESH ERROR',file.name,m.body_count,m.is_watertight,m.volume))
    save_path=ROOT/'preview'/'geometry'
    save_path.mkdir(exist_ok=True)
    for n,m in meshes.items():
        m.export(save_path/(n+'.stl'))
    arm=['09_rotor','10_spindle','11_left','12_right','13_cross_key','14_cross_keeper','case','camera']
    skip={frozenset(['case','camera'])}
    key='08_orientation_key'; tilt='07_tilt_pin'
    def group(ns):
        cm=CollisionManager()
        for n in ns: cm.add_object(n,meshes[n])
        return cm
    def report(cm,t,a,ignore=()):
        for n in cm._objs:cm.set_transform(n,xf(parts[n]['group'],t,a))
        bad=cm.in_collision_internal(return_names=True)[1]
        bad={tuple(sorted(q)) for q in bad if frozenset(q) not in skip and not any(n in ignore for n in q)}
        return bad
    mm=group([n for n in meshes if n!='display'])
    cm=group([n for n in meshes if n not in ['display',tilt,key]])
    checks={}; poses=0
    for t in (0,15,30):
        for a in (0,90):
            for pair in report(mm,t,a):checks.setdefault(pair,[]).append((t,a))
            poses+=1
    print('Locked poses with overlaps:',checks,flush=True)
    for pair,ps in checks.items():
        n,m=pair
        t,a=ps[0]
        print('Volume',pair,move(parts[n]['shape'],parts[n]['group'],t,a).intersect(move(parts[m]['shape'],parts[m]['group'],t,a)).Volume(),flush=True)
    # All detents, an entire slow tilt, and the 3 full rotation arcs.
    moving=set(itertools.product((0,15,30),range(91)))|set(itertools.product(range(31),(0,90)))
    allbad={};lowest={}; gap={}
    pts=np.vstack([meshes[n].vertices for n in arm])
    for t,a in sorted(moving):
        for pair in report(cm,t,a):allbad.setdefault(pair,[]).append((t,a))
        P=tm.transform_points(pts,xf('frame',t,a))
        lowest[t]=min(lowest.get(t,1e6),P[:,2].min())
        gap[t]=max(gap.get(t,0),-P[:,0].min())
    print('Moving with overlaps', [(pair,len(ps),ps[0]) for pair,ps in allbad.items()],flush=True)
    for t in (0,15,30):
        print('Tilt',t,'min. height',lowest[t],'left reach',gap[t],flush=True)
    for file in ROOT.glob('B01_*.step'):
        solids=cq.importers.importStep(str(file)).solids().vals()
        assert len(solids)==14 and all(s.isValid() for s in solids)
        print(file.name,'valid solids',len(solids))
    # Collision-free linear access paths for keys / shafts. Exclude parts not yet present.
    def sweep(n,vec,dist,exclude=(),ref_t=0,ref_a=0):
        rest=[k for k in meshes if k!=n and k not in exclude and k!='display']
        cm=group(rest)
        for k in rest:cm.set_transform(k,xf(parts[k]['group'],ref_t,ref_a))
        other=group([n])
        for pos in np.linspace(0,dist,round(dist*2+1)):
            other.set_transform(n,xf(parts[n]['group'],ref_t,ref_a)@tr(np.array(vec)*pos))
            hit=other.in_collision_other(cm,return_names=True)[1]
            if hit:return (round(float(pos),2),sorted(hit))
    access={}
    for n,vec,dist,exclude in [
      ('03_foot_pin',X,58,()),('05_tilt_axle',X,68,['06_axle_keeper']),
      ('06_axle_keeper',Y,20,()),(tilt,X,58,()),(key,Y,21,()),
      ('13_cross_key',(-1,0,0),95,['14_cross_keeper']),('14_cross_keeper',Y,8,()),
      ('10_spindle',(0,0,-1),48,['13_cross_key','14_cross_keeper','05_tilt_axle','06_axle_keeper','07_tilt_pin','02_stem'])]:
        hit=sweep(n,vec,dist,exclude)
        if hit:access[n]=hit
    def slide(name,one,two,world_delta):
        # Relative motion from the installed pose to clear. Reverse it to assemble.
        st=group(one);mov=group(two)
        for k in one:st.set_transform(k,xf(parts[k]['group'],0,0))
        for pos in np.linspace(0,1,121):
            for k in two:mov.set_transform(k,tr(np.array(world_delta)*pos)@xf(parts[k]['group'],0,0))
            hit=mov.in_collision_other(st,return_names=True)[1]
            if hit:
                access[name]=round(float(pos),3),sorted(hit);break
    B=['01_base','02_stem','03_foot_pin']
    C=['case','camera']
    D=['11_left','12_right']
    slide('seat stem',B[:1],B[1:2],[0,0,45])
    slide('left jaw',C,D[:1],[-45,0,0])
    slide('right jaw',C,D[1:],[45,0,0])
    slide('rotor',C+D,['09_rotor'],[0,35,0])
    slide('yoke',C+D+['09_rotor'],['04_yoke'],[0,35,0])
    slide('lower head',B,C+arm[:6]+['04_yoke',key],[0,0,85])
    print('Insertion path conflicts',access,flush=True)
    out=dict(locked=poses,sweep=len(moving),paths=14,overlaps=len(checks),moving_overlaps=len(allbad),path_issues=len(access),
        angle={t:dict(lowest_mm=round(float(lowest[t]),2),left_reach_mm=round(float(gap[t]),2)) for t in (0,15,30)})
    (ROOT/'cad'/'checks.json').write_text(json.dumps(out,indent=2))
    if checks or allbad or access:raise RuntimeError('Check interference')
if __name__=='__main__':
    build();save();validate()
