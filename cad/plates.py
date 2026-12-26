"""Pack independent STL meshes as 3MF Core geometry. No machine settings."""
from pathlib import Path
import numpy as np, trimesh as tm, zipfile,xml.etree.ElementTree as ET
root=Path(__file__).resolve().parents[1]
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
        assert lo[:2].min()>=4 and hi[:2].max()<176,(tag,hi)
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
plate('00_test',[('A',39,59),('B',39,96),('C',83,64),('D',126,100),('E',75,132)])
plate('01_base',[('01',8,15)])
plate('02_stem',[('02',18,12)])
plate('03_left',[('11',26,5)])
plate('04_right',[('12',26,5)])
plate('05_hinge',[('04',27,51),('03',135,63),('10',126,96),('13',34,26)])
plate('06_orange',[('09',29,41),('05',126,44),('06',61,139),('07',134,85),('08',129,115),('14',90,139)])
