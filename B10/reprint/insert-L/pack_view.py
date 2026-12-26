from shoe05 import *
import base64,json
from collections import defaultdict
def linecut(m):
    # Intersect the actual parts with a plane 0.3 mm off centre.
    lines=tm.intersections.mesh_plane(m,[1,0,0],[.317,0,0])
    adj=defaultdict(list)
    for seg in lines:
        a,b=[tuple(round(float(c),3) for c in p[1:]) for p in seg]
        if a==b:continue
        adj[a].append(b);adj[b].append(a)
    out=''
    assert all(len(e)==2 for e in adj.values()),[i for i in adj.items() if len(i[1])!=2][:4]
    while adj:
        begin=next(iter(adj)); prev=None;now=begin
        out+='M'
        while True:
            out+=f'{now[0]:.4f},{now[1]:.4f} '
            a,b=adj.pop(now)
            prev,now=now,(a if a!=prev else b)
            if now==begin:break
        out+='Z'
    return out
def models():
    ms={n:tm.load_mesh(next((root/'cache').glob(n+'_*.stl'))) for n in ('05','07','08','09','10')}
    ms['02']=tm.load_mesh(rep/'mid/rail.stl').apply_translation([0,0,-160])
    ms['05S2']=tm.load_mesh(here/'assembled.stl')
    import cadquery as cq
    ms['14']=mesh(cq.importers.importStep(str(rep/'finish/14L6_Shaft.step')).val())
    ms['13']=tm.load_mesh(root/'cache/K_Pinion.stl')
    assembly=json.loads((rep/'assembly/kit.json').read_text())['steps'][-1]['start']
    def mat(n):return np.array(assembly[n]+[0,0,0,1]).reshape(4,4)
    for k in ('13','14'):
        ms[k].apply_transform(np.linalg.inv(mat('05'))@mat(k))
    def pack(a):return base64.b64encode(a.tobytes()).decode()
    data={k:[pack(np.round(m.vertices*1000).astype('<i4')),pack(m.faces.astype('<u2'))] for k,m in ms.items()}
    for k in ('02','05','07','09','05S2'):data[k].append(linecut(ms[k]))
    (here/'parts.json').write_text(json.dumps(data))
if __name__=='__main__':models()
