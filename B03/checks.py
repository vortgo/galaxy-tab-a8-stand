"""B03 sampling. Tilt of the guide is compensated at the fork to preserve screen pitch."""
import sys
from pathlib import Path
from math import *
root=Path(__file__).parent.resolve()
sys.path.insert(0,str(root.parent/'B02'))
import travel as a
from mechanics import tr,rot,X,B,D,R
import json,numpy as np,base64,gzip,trimesh as tm
for name,g,hide,c,raw in json.loads((root/'geometry.json').read_text()):
    if name not in ('rail','foot','collar'): continue
    xyz=np.frombuffer(gzip.decompress(base64.b64decode(raw)),dtype='<i2').reshape(-1,3)*.01
    a.geo[name]=tm.Trimesh(xyz,np.arange(len(xyz)).reshape(-1,3),process=False),g
orig=a.matrices
def compensation(deg):
    w=radians(deg)
    return 130*tan(w)-39.5*(1/cos(w)-1)
def setup(deg,shift):
    w=radians(deg)
    g=tr((0,compensation(deg)-shift,160))@rot(-w,X)@tr((0,0,-160))
    def pose(h,t,q,height_open=0,tilt_open=0,key=0):
        raw=orig(h,t,q,height_open,tilt_open,key)
        d={k:g@v for k,v in raw.items()}
        d.update(base=np.eye(4),collar=tr((0,-shift,0)))
        dy=compensation(deg)-shift+(h-160)*sin(w)
        dz=(h-160)*(cos(w)-1)
        for k in ('head','key','screen'):d[k]=tr((0,dy,dz))@raw[k]
        return d
    return pose
if __name__=='__main__':
    num=0
    for deg,offset in [(0,0),(5,11),(8,18)]:
        a.matrices=setup(deg,offset)
        print('B03',deg,offset,'mm / shift along desk',round(80*sin(radians(deg)),2))
        poses=[(h,t,0) for h in (120,160,200) for t in range(31)]+[(172,t,q,0,0,17) for t in (0,10,20,30) for q in range(91)]+[(148,t,90) for t in range(31)]
        num+=a.verify('frame vs pedestal and drives',a.labels('base','collar','fixed','slide','drive','driveKnob','lift','liftKnob'),a.labels('head','screen','key','tilt'),poses)
        num+=a.verify('gear vs rack',['lift'],['rack'],[(h,0,0) for h in np.linspace(120,200,101)])
        num+=a.verify('gears of tilt',['tilt'],['quadrant'],[(160,t,0) for t in range(31)])
        for label,h,ang in [('min landscape',120,[0]),('min portrait',148,[90]),('turn',172,range(91))]:
            corners=np.vstack([a.geo[n][0].vertices for n in ('11','12')])
            v=min(np.min(corners@a.matrices(h,0,q)['screen'][2,:3]+a.matrices(h,0,q)['screen'][2,3]) for q in ang)
            print(label,'minimum z',round(v,2),'difference from base top',round(v-12,2))
    print('sampled contact issues',num)
    if num:raise RuntimeError('interference')
