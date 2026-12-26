from qc10 import *
from layout10 import layouts
import gzip,base64
src=(root.parent/'B08/page.html').read_text()
s=src[src.index('const data='):src.index('const rad=')]
s=s.replace('uniform vec3 moveBy,center;', 'uniform mat4 place;uniform vec3 center;')
s=s[:s.index('vec2 axis=')]+'''q=(place*vec4(p,1.)).xyz-center;
'''+s[s.index('q.xy=rot(orbit.x)'):]
t=src[src.index(' const prog='):src.index(' draw=()=>')]
t=t.replace("'moveBy'","'place'").replace('hide,color,encoded,version','desc,color,encoded,exp,plate').replace('group,hide,version,color','group,desc,exp,plate,color')
rows=[]
for n,tmesh in ts.items():
    if n.isdigit():
        tag=next(k for k in meta if k.startswith(n+'_'))
        g,col,ori,desc,ex=meta[tag]
        plate=next(k[:2] for k,vl in layouts.items() if any(n==v[0] for v in vl))
    else:g,col,desc,ex,plate='tablet',dict(display='182c3f',case='171e23',camera='272f31')[n],n,[0,0,0],''
    raw=np.round(tmesh.triangles.reshape((-1,3))*100).astype('<i2').tobytes()
    data=base64.b64encode(gzip.compress(raw,4,mtime=0)).decode()
    rows.append([n,g,desc,[j/255 for j in bytes.fromhex(col)],data,ex,plate])
page=Path('page.html').read_text().replace('/*webgl*/',s).replace('/*setup*/',t).replace('/*parts*/[]',json.dumps(rows,ensure_ascii=False))
page=page.replace('/*base*/[]',json.dumps(frame(160,0,0)['fixed'].tolist()))
Path('B10.html').write_text(page)
