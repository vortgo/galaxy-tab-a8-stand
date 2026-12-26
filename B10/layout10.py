"""Pack independent STL meshes as 3MF Core geometry. No machine settings."""
from pathlib import Path
import numpy as np, trimesh as tm, zipfile,xml.etree.ElementTree as ET
root=Path(__file__).resolve().parent
dst=root/'plates';dst.mkdir(exist_ok=True)
types='''<?xml version="1.0" encoding="UTF-8"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>'''
rels='''<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>'''
def plate(tag,layout):
    objects=[];build=[];rect=[]
    for i,(ident,x,y) in enumerate(layout,1):
        file=next((root/('stl' if ident.isdigit() else 'tests')).glob(ident+'_*.stl'))
        m=tm.load_mesh(file)
        m.apply_translation([x-m.bounds[0,0],y-m.bounds[0,1],-m.bounds[0,2]])
        lo,hi=m.bounds
        for a,b in rect:
            assert any(a[:2]-hi[:2]>=4) or any(lo[:2]-b[:2]>=4),(tag,ident,a,b,lo,hi)
        rect.append((lo,hi))
        assert lo[:2].min()>=4 and hi[:2].max()<251,(tag,hi)
        v=''.join('<vertex x="%.6f" y="%.6f" z="%.6f"/>'%tuple(q) for q in m.vertices)
        t=''.join('<triangle v1="%d" v2="%d" v3="%d"/>'%tuple(q) for q in m.faces)
        objects.append(f'<object id="{i}" type="model" name="{file.stem}"><mesh><vertices>{v}</vertices><triangles>{t}</triangles></mesh></object>')
        build.append(f'<item objectid="{i}"/>')
    model='''<?xml version="1.0" encoding="UTF-8"?><model unit="millimeter" xml:lang="en-US" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02"><resources>'''+''.join(objects)+'</resources><build>'+''.join(build)+'</build></model>'
    path=dst/(tag+'.3mf')
    with zipfile.ZipFile(path,'w',compression=zipfile.ZIP_DEFLATED) as z:
        z.writestr('[Content_Types].xml',types);z.writestr('_rels/.rels',rels);z.writestr('3D/3dmodel.model',model)
    with zipfile.ZipFile(path) as z:
        doc=ET.fromstring(z.read('3D/3dmodel.model'))
        assert len(doc.findall('.//{*}item'))==len(layout)
        for a in doc.findall('.//{*}mesh'):
            vv=np.array([[float(q.get(k)) for k in ('x','y','z')] for q in a.find('{*}vertices')])
            ff=np.array([[int(q.get(k)) for k in ('v1','v2','v3')] for q in a.find('{*}triangles')])
            m=tm.Trimesh(vv,ff,process=False)
            assert m.is_volume and m.is_watertight
    print(tag,len(layout),'OK')
def row(yy,ids,gap=11):
    if type(ids)==str:ids=ids.split()
    dims=[tm.load_mesh(next((root/('stl' if i.isdigit() else 'tests')).glob(i+'_*.stl'))).extents for i in ids]
    xx=(256-sum(e[0] for e in dims)-gap*(len(ids)-1))/2
    res=[]
    for d,i in zip(dims,ids):
        res.append((i,xx,yy-d[1]/2))
        xx+=d[0]+gap
    return res
layouts={
 '00_Fit':row(86,'A B C D E I')+row(153,'F G H J K L'),
 '01_Base':row(102,'01')+row(216,'02'),
 '02_Transmission':row(51,'05 06')+row(143,'22 13 18 11 14')+row(218,'15 19 23 24'),
 '03_Carrier':row(73,'25')+row(149,'28 29 31 32')+row(204,'34 35 36'),
 '04_Upper':row(128,'26'),
 '05_Lower':row(128,'27'),
 '06_Locks':row(80,'03 07 09 04 08 10 12')+row(145,'16 17 20 21 30 33')
}
if __name__=='__main__':
    assert sorted(i for k,v in layouts.items() if not k.startswith('00') for i,x,y in v)==['%02d'%j for j in range(1,37)]
    for tag,v in layouts.items():
        plate(tag,v)
