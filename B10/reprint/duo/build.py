"""One 6-part, 2-head plate. Inputs are the verified projects, not the stock B10 shaft."""
from pathlib import Path
import json, zipfile, sys
import xml.etree.ElementTree as ET
import numpy as np
import manifold3d as md
import trimesh as tm

out=Path(__file__).resolve().parent
rep=out.parent
sys.path.insert(0,str(rep/'finish'))
import prepare as fs

tag='B10_06D_Duo_PLA12'
# left and bottom (minimum X and Y), in mm, for the print-ready meshes
locations={'26':(32.16,6.50),'27':(6.50,57.37),'15':(79,89),'19':(146,159),'14L6':(121,121),'25L':(113,145)}
tower=(194,23)
def create(w):
    w.mkdir(parents=True,exist_ok=True)
    (w/'data').mkdir(exist_ok=True)
    # Use Flash Studio's own serializer to make a native 6-object project. It
    # accepts interleaved meshes. Avoid the rectangular packing test in layout10.
    raw=[]
    build=[]
    configs={}
    shapes={}
    for base in ('B10_07G_Upper_PLA1','B10_08G_Lower_PLA1','B10_06G_Red_PLA2'):
        with zipfile.ZipFile(rep/(base+'.3mf')) as zi:
            meta=ET.fromstring(zi.read(fs.mod))
            for o in meta.findall('object'):
                name=o.find('metadata[@key="name"]').get('value')
                key=name.split('_')[0]
                cfg={a.get('key'):a.get('value') for a in o.findall('metadata')}
                assert key in locations and cfg['extruder']==('1' if key in ['26','27'] else '2')
                configs[name]=cfg
                data=ET.fromstring(zi.read(next(n for n in zi.namelist() if n.startswith('3D/Objects/'+name+'_'))))
                v=np.array([[float(a.get(k)) for k in 'xyz'] for a in data.find('.//{*}vertices')])
                f=np.array([[int(a.get(k)) for k in ('v1','v2','v3')] for a in data.find('.//{*}triangles')])
                v=v-v.min(axis=0)+[*locations[key],0]
                assert tm.Trimesh(v,f).is_volume
                solid=md.Manifold(md.Mesh(v.astype(np.float32),f.astype(np.uint32)))
                assert solid.status()==md.Error.NoError
                shapes[key]=solid.project().simplify(.001)
                verts=''.join('<vertex x="%.6f" y="%.6f" z="%.6f"/>'%tuple(q) for q in v)
                tris=''.join('<triangle v1="%d" v2="%d" v3="%d"/>'%tuple(q) for q in f)
                idx=len(raw)+1
                raw.append(f'<object id="{idx}" type="model" name="{name}"><mesh><vertices>{verts}</vertices><triangles>{tris}</triangles></mesh></object>')
                build.append(f'<item objectid="{idx}"/>')
    assert set(shapes)==locations.keys()
    for i,(k,p) in enumerate(shapes.items()):
        x,y,X,Y=p.bounds()
        assert min(x,y,256-X,256-Y)>6.45
        for n,q in list(shapes.items())[:i]:
            assert (p.offset(5.6)^q.offset(5.6)).is_empty(),(k,n)
        assert (p.offset(8)^md.CrossSection.square([35,28]).translate(tower)).is_empty()
    model='<?xml version="1.0" encoding="UTF-8"?><model unit="millimeter" xml:lang="en-US" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02"><resources>'+''.join(raw)+'</resources><build>'+''.join(build)+'</build></model>'
    with zipfile.ZipFile(w/'raw.3mf','w',zipfile.ZIP_DEFLATED) as z:
        z.writestr('[Content_Types].xml',fs.make.lay.types)
        z.writestr('_rels/.rels',fs.make.lay.rels)
        z.writestr('3D/3dmodel.model',model)
    fs.flash(w,w/'raw.3mf',['--export-3mf','native.3mf'])
    s=fs.settings(dict(enable_prime_tower='1',support_on_build_plate_only='0',print_sequence='by layer'))
    s['wipe_tower_x'],s['wipe_tower_y']=[str(tower[0])],[str(tower[1])]
    s['filament_map']=['1','2','3','4']
    target=w/(tag+'.3mf')
    with zipfile.ZipFile(w/'native.3mf') as z,zipfile.ZipFile(target,'w',zipfile.ZIP_DEFLATED) as dst:
        m=ET.fromstring(z.read(fs.mod))
        build=ET.fromstring(z.read('3D/3dmodel.model')).find('{*}build')
        assert len(m.findall('object'))==len(build)==len(raw)==6
        assert not m.findall('./plate/model_instance') and not m.findall('./assemble/assemble_item')
        for o in m.findall('object'):
            nm=o.find('metadata[@key="name"]').get('value')
            obj=configs[nm].copy()
            obj.pop('name')
            t=obj.pop('extruder')
            o.find('metadata[@key="extruder"]').set('value',t)
            if t=='2': obj.update(fs.redopts)
            for k,v in obj.items():o.insert(2,ET.Element('metadata',key=k,value=v))
        for ix,b in enumerate(build,1):
            ident=b.get('objectid')
            ins=ET.SubElement(m.find('plate'),'model_instance')
            for key,val in [('object_id',ident),('instance_id','0'),('identify_id',str(100+ix))]:
                ET.SubElement(ins,'metadata',key=key,value=val)
            ET.SubElement(m.find('assemble'),'assemble_item',object_id=ident,instance_id='0',transform=b.get('transform'),offset='0 0 0')
        for k in z.namelist():
            if k==fs.mod:data=ET.tostring(m,encoding='utf-8',xml_declaration=True)
            elif k==fs.proj:data=json.dumps(s,indent=2).encode()
            else:data=z.read(k)
            dst.writestr(k,data)
    fs.flash(w,target,['--slice','0'])
    print((w/'result.json').read_text()[:420])
    g=(w/'plate_1.gcode').read_text()
    print('\n'.join(l[:140] for l in g.splitlines() if l.startswith(('; filament used [g]','; estimated printing time (normal','; filament:','; total layer number','; total filament used [g]','; total filament change'))))
if __name__=='__main__':create(Path(sys.argv[1]).resolve())
