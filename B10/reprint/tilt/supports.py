"""Build the 04G support viewer from the Flash Studio project and its sliced plate."""
import base64, json, math, re, sys, zipfile
import xml.etree.ElementTree as ET
from pathlib import Path
import numpy as np

here = Path(__file__).resolve().parent
source = here.parent/'B10_04G_Tilt_PLA1.3mf'
gcode = Path(sys.argv[1]).read_text()
names = ['22','11','18','23']
parts = {n: {} for n in names}
expected = set('11 12 16 18 20 22 23 24 28 29 30 31 32 33'.split())
assert set(re.findall(r'^EXCLUDE_OBJECT_DEFINE NAME=(\d+)_',gcode,re.M))==expected
assert not re.search(r'^(G91|M82)\b',gcode,re.M)
def pack(arr):
    return base64.b64encode(np.rint(np.asarray(arr)*100).astype('<i2').tobytes()).decode()

with zipfile.ZipFile(source) as z:
    assert z.testzip() is None
    doc=ET.fromstring(z.read('3D/3dmodel.model'))
    meta=ET.fromstring(z.read('Metadata/model_settings.config'))
    keys={o.get('id'):o.find('metadata[@key="name"]').get('value')[:2] for o in meta.findall('object')}
    assert len(keys)==14 and set(keys.values())==expected
    assert {a.get('value') for a in meta.findall('object/metadata[@key="extruder"]')}=={'1'}
    for item in doc.findall('.//{*}item'):
        k=keys[item.get('objectid')]
        if k not in parts:continue
        tr=np.fromstring(item.get('transform'),sep=' ')
        assert np.allclose(tr[:9],np.eye(3).flatten())
        mesh=ET.fromstring(z.read(next(n for n in z.namelist() if n.startswith('3D/Objects/'+k+'_'))))
        v=np.array([[float(p.get(key)) for key in 'xyz'] for p in mesh.find('.//{*}vertices')])
        f=np.array([[int(p.get(key)) for key in ('v1','v2','v3')] for p in mesh.find('.//{*}triangles')])
        parts[k]={'mesh':pack(v[f]),'center':tr[-3:],'segments':[]}
        assert abs(v[:,2].min()+tr[-1])<.001

x=y=0
kind=obj=None
grams={}
ranges={}
for line in gcode.splitlines():
    if line.startswith('EXCLUDE_OBJECT_START'):obj=line.split('NAME=')[1][:2]
    elif line.startswith('EXCLUDE_OBJECT_END'):obj=None
    elif line.startswith(';Z:'):height=float(line[3:])
    elif line.startswith(';HEIGHT:'):thick=float(line[8:])
    elif line.startswith(';TYPE:'):kind=line[6:]
    elif line.startswith(('G1 X','G2 X','G3 X')):
        a,b=x,y
        vals={k:float(v) for k,v in re.findall(r'([XYIJE])([-.0-9]+)',line.split(';')[0])}
        x,y=vals.get('X',a),vals.get('Y',b)
        if not kind.startswith('Support') or vals.get('E',0)<=0:continue
        assert obj in parts,obj
        grams[obj]=grams.get(obj,0)+vals['E']*math.pi*(1.75/2)**2*1.24/1000
        ranges.setdefault(obj,[]).append(height)
        z=height-thick/2
        path=[(a,b,z)]
        if line.startswith(('G2 ','G3 ')):
            cx,cy=a+vals['I'],b+vals['J']
            angle=math.atan2(b-cy,a-cx)
            sign=1 if line.startswith('G3') else -1
            arc=sign*((sign*(math.atan2(y-cy,x-cx)-angle))%math.tau)
            r=math.hypot(a-cx,b-cy)
            n=max(1,math.ceil(abs(arc)*math.sqrt(r/.32)))
            for j in range(1,n):
                t=angle+arc*j/n
                path.append((cx+r*math.cos(t),cy+r*math.sin(t),z))
        path.append((x,y,z))
        parts[obj]['segments'].extend(zip(path,path[1:]))
print('support g',grams,'total',sum(grams.values()))
print('last support layer', {i:max(v) for i,v in ranges.items()})
assert max(ranges['11'])<1 and max(ranges['18'])<4 and max(ranges['23'])<1.2
for k,p in parts.items():
    lines=np.array(p.pop('segments'))-p.pop('center')
    assert abs(lines).max()<60
    p['supports']=pack(lines)
page=(here/'template.html').read_text()
for lib in ('three','controls'):
    page=page.replace('/*'+lib+'*/',(here.parent/'tight'/(lib+'.js')).read_text())
(here/'B10_04G_Supports.html').write_text(page.replace('/*parts*/',json.dumps(parts)))
