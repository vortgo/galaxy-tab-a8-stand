"""Publish projects only after checking a fresh slice of all three native 3MF files."""
from pathlib import Path
import base64, json, math, re, sys, shutil, zipfile
import xml.etree.ElementTree as ET
import numpy as np
import trimesh as tm

folder=Path(__file__).resolve().parent
rep=folder.parent
def pack(a):
    assert np.abs(a).max()<327
    return base64.b64encode(np.rint(a*100).astype('<i2').tobytes()).decode()

def verify(w,tag,ids,tool,opts):
    w=w/tag
    output=json.loads((w/'result.json').read_text())
    assert output['return_code']==0 and len(output['sliced_plates'])==1 and not output['sliced_plates'][0]['warning_message']
    g=(w/'plate_1.gcode').read_text()
    def values(rx):return re.findall('^'+rx,g,re.M)
    assert values(r'; filament: (\d+)$')==[str(tool)]
    assert set(values(r'T(\d+)\b'))=={str(tool-1)}
    weights=[float(i) for i in values(r'; filament used \[g\] = (.*)')[0].split(',')]
    assert weights[tool-1]>0 and sum(weights)==weights[tool-1]
    assert set(values(r'M140 S(\d+)'))=={'60'}
    assert set(values(r'M109 S(\d+)'))=={'220'} and set(values(r'M104 S(\d+)'))=={'210'}
    assert not values(r'M191\b') and not values(r'(?:G91|M82)\b')
    for p in (101,2):assert set(values(fr'M106 P{p} S(\d+)'))=={'0'}
    config=dict(values(r'; (\w+) = (.*)'))
    for k,v in dict(brim_width='5',brim_object_gap='0',brim_type='outer_only',layer_height='0.2',initial_layer_print_height='0.25',sparse_infill_pattern='gyroid',support_style='snug',support_type='normal(auto)',support_top_z_distance='0.25',support_object_xy_distance='0.38',**opts).items():
        assert config[k]==v,(k,config[k])
    assert ';TYPE:Brim' in g
    assert sorted(values(r'EXCLUDE_OBJECT_DEFINE NAME=([^_]+)_'))==sorted(ids)
    assert set(values(r'EXCLUDE_OBJECT_START NAME=([^_]+)_'))==set(ids)
    parts={}
    with zipfile.ZipFile(w/(tag+'.3mf')) as z:
        assert z.testzip() is None
        meta=ET.fromstring(z.read('Metadata/model_settings.config'))
        assert {k.get('value') for k in meta.findall('object/metadata[@key="extruder"]')}=={str(tool)}
        model=ET.fromstring(z.read('3D/3dmodel.model'))
        assert len(model.find('{*}build'))==len(ids)==len(meta.findall('plate/model_instance'))
        for item in model.find('{*}build'):
            ob=meta.find('./object[@id="'+item.get('objectid')+'"]')
            settings={i.get('key'):i.get('value') for i in ob.findall('metadata')}
            name=settings['name']
            k=name.split('_')[0]
            assert k in ids
            if k in ['15','19','26','27']:
                assert settings['wall_loops']=='4' and settings['sparse_infill_density']=='15%'
            data=ET.fromstring(z.read(next(n for n in z.namelist() if n.startswith('3D/Objects/'+name+'_'))))
            t=np.fromstring(item.get('transform'),sep=' ')
            assert np.allclose(t[:9],np.eye(3).flatten())
            v=np.array([[float(a.get(key)) for key in 'xyz'] for a in data.find('.//{*}vertices')])
            f=np.array([[int(a.get(key)) for key in ('v1','v2','v3')] for a in data.find('.//{*}triangles')])
            m=tm.Trimesh(v,f)
            src={'25L':rep/'retrofit05/stl','14L6':folder/'stl'}.get(k,rep.parent/'stl')
            actual=tm.load_mesh(src/(name+'.stl'))
            assert m.is_volume and np.allclose(m.extents,actual.extents,atol=.0002) and abs(m.volume-actual.volume)<.1
            if k=='14L6':
                assert name=='14L6_Shaft' and settings['enable_support']=='0'
                assert config['wall_loops']=='5' and config['sparse_infill_density']=='35%'
                placed=m.copy().apply_translation(t[-3:])
                for level,dim in [(10,7.50),(35,7.50),(62,7.30),(76,7.30)]:
                    section=tm.intersections.mesh_plane(placed,[0,0,1],[0,0,level])
                    assert np.allclose(np.ptp(section.reshape(-1,3)[:,:2],axis=0),dim,atol=.001)
            assert abs(v[:,2].min()+t[-1])<.001
            assert (v[:,:2]+t[9:11]).min()>6 and (v[:,:2]+t[9:11]).max()<250
            parts[k]=dict(mesh=pack(v[f]),center=t[-3:],segments=[],grams=0,zmax=0)
    shaft=parts.get('14L6')
    window={}
    width=.45
    x=y=0
    kind=obj=None
    for line in g.splitlines():
        if line.startswith('EXCLUDE_OBJECT_START'):obj=line.split('NAME=')[1].split('_')[0]
        elif line.startswith('EXCLUDE_OBJECT_END'):obj=None
        elif line.startswith(';Z:'):height=float(line[3:])
        elif line.startswith(';HEIGHT:'):thick=float(line[8:])
        elif line.startswith(';WIDTH:'):width=float(line[7:])
        elif line.startswith(';TYPE:'):kind=line[6:]
        elif line.startswith(('G1 ','G2 ','G3 ')):
            a,b=x,y
            vals={k:float(v) for k,v in re.findall(r'([XYIJE])([-.0-9]+)',line.split(';')[0])}
            x,y=vals.get('X',a),vals.get('Y',b)
            if vals.get('E',0)<=0 or not ('X' in vals or 'Y' in vals):continue
            if obj=='14L6' and 72<=height<=74.46:
                # The transverse key slot is open through Y. Check both edges of
                # the central strip for each full layer, including arc extrema.
                cx=shaft['center'][0]
                lo,hi=sorted((x,a))
                if line.startswith(('G2 ','G3 ')):
                    from math import atan2, tau, hypot
                    u,v=a+vals['I'],b+vals['J']
                    start=atan2(b-v,a-u)
                    sign=1 if line.startswith('G3') else -1
                    sweep=(sign*(atan2(y-v,x-u)-start))%tau
                    for angle in [0,math.pi]:
                        if (sign*(angle-start))%tau<=sweep:
                            edge=u+hypot(a-u,b-v)*math.cos(angle)
                            lo,hi=min(lo,edge),max(hi,edge)
                assert hi+width/2 < cx-1.30 or lo-width/2 > cx+1.30,(height,lo,hi,width)
                window.setdefault(height,set()).add(hi<cx)
            if not (kind or '').startswith('Support'):continue
            part=parts[obj]
            part['grams']+=vals['E']*math.pi*(1.75/2)**2*1.24/1000
            part['zmax']=max(part['zmax'],height)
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
            part['segments'].extend(zip(path,path[1:]))
    lines=[tag,'PLA T'+str(tool)+' / 220, 210 C / bed 60 C / P101=0 / P2=0 / Gyroid / brim 5 mm','g: '+str(weights),'time: '+values(r'; estimated printing time \(normal mode\) = (.*)')[0]]
    if shaft:
        assert len(window)==13 and all(s=={True,False} for s in window.values())
        lines.append('14L6  clear slot >=2.60 mm across 13 printed layers, Z %.2f to %.2f mm (toolpaths)'%(min(window),max(window)))
    for k,p in parts.items():
        edges=p.pop('segments')
        center=p.pop('center')
        assert bool(edges)==(k in ('15','19','26','27'))
        if k in ('15','19'):assert p['zmax']<1.1
        if edges:p['supports']=pack(np.array(edges)-center)
        lines.append('%s  support %.3f g  last support layer Z %.3f mm'%(k,p['grams'],p['zmax']))
    return parts,'\n'.join(lines)

def publish(w,plates):
    messages=[]
    models={}
    for plate in plates:
        parts,log=verify(w,*plate)
        models.update(parts)
        messages.append(log)
    page=(folder/'supports-template.html').read_text()
    for lib in ('three','controls'):
        page=page.replace('/*'+lib+'*/',(rep/'tight'/(lib+'.js')).read_text())
    (folder/'Supports.html').write_text(page.replace('/*parts*/',json.dumps(models)))
    text='\n\n'.join(messages)+'\n'
    print(text)
    (folder/'slicing.txt').write_text(text)
    for tag,*_ in plates:
        shutil.copyfile(w/tag/(tag+'.3mf'),rep/(tag+'.3mf'))

if __name__=='__main__':
    from prepare import plates
    publish(Path(sys.argv[1]),plates)
