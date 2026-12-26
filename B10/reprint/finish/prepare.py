"""Generate editable single-colour B10 plates. Only local Flash Studio CLI, no upload."""
from pathlib import Path
import sys, tempfile, subprocess, re, json, zipfile, shutil
import xml.etree.ElementTree as ET
folder=Path(__file__).resolve().parent
sys.path.insert(0,str(folder.parent))
import make

proj='Metadata/project_settings.config'
mod='Metadata/model_settings.config'
with zipfile.ZipFile(make.dest/'B10_05G_Carrier_PLA1.3mf') as f:
    reference=json.loads(f.read(proj))

def flash(w,source,options):
    with (w/'flash.log').open('ab') as log:
        proc=subprocess.run([str(make.fs),'--datadir',str(w/'data'),'--orient','0','--arrange','0','--outputdir',str(w),*options,str(source)],cwd=w,stdout=log,stderr=log)
        if proc.returncode:
            print((w/'flash.log').read_text(errors='replace')[-1000:])
            proc.check_returncode()

def settings(opts):
    s=json.loads(json.dumps(reference))
    assert s['printer_model']=='Flashforge Creator 5 Pro'
    assert s['filament_type'][:2]==['PLA','PLA']
    for k in ('filament_colour','filament_multi_colour'):
        s[k][1]='#E5322D'
    for k in ('textured_plate_temp','textured_plate_temp_initial_layer','additional_cooling_fan_speed'):
        s[k][1]=s[k][0]
    diff=s['different_settings_to_system']
    diff[2]=diff[1]
    assert set(opts)<=s.keys(),set(opts)-s.keys()
    s.update(opts)
    diff[0]=';'.join(sorted(set(diff[0].split(';'))|set(opts)))
    return s

def create(here,tag,ids,tool,opts):
    w=here/tag
    for d in ('stl','tests','data'):
        (w/d).mkdir(exist_ok=True,parents=True)
    for i in ids:
        if i=='14L6':
            src=folder/'stl/14L6_Shaft.stl'
        elif i=='25L':
            src=make.dest/'retrofit05/stl/25L_Guide.stl'
        else:
            src=next((make.root/'stl').glob(i+'_*.stl'))
        shutil.copyfile(src,w/('stl' if i.isdigit() else 'tests')/src.name)
    make.lay.root=make.lay.dst=w
    layout=make.lay.row(128,ids,gap=20)
    make.lay.plate('raw',layout)
    flash(w,w/'raw.3mf',['--export-3mf','native.3mf'])
    s=settings(opts)
    target=w/(tag+'.3mf')
    with zipfile.ZipFile(w/'native.3mf') as z,zipfile.ZipFile(target,'w',zipfile.ZIP_DEFLATED) as out:
        m=ET.fromstring(z.read(mod))
        build=ET.fromstring(z.read('3D/3dmodel.model')).find('{*}build')
        assert len(m.findall('object'))==len(build)==len(ids)
        assert not m.findall('./plate/model_instance') and not m.findall('./assemble/assemble_item')
        for o in m.findall('object'):
            i=o.find('metadata[@key="name"]').get('value').split('_')[0]
            assert i in ids
            o.find('metadata[@key="extruder"]').set('value',str(tool))
            if i in ('15','19','26','27'):
                overrides={'wall_loops':'4','sparse_infill_density':'15%','bottom_shell_layers':'4','top_shell_layers':'4','top_shell_thickness':'0.8'}
            else:
                overrides={'enable_support':'0'} if i in ('25L','14L6') else {}
            for k,v in overrides.items():
                o.insert(2,ET.Element('metadata',key=k,value=v))
        for ix,b in enumerate(build,1):
            ident=b.get('objectid')
            ins=ET.SubElement(m.find('plate'),'model_instance')
            for key,val in [('object_id',ident),('instance_id','0'),('identify_id',str(100+ix))]:
                ET.SubElement(ins,'metadata',key=key,value=val)
            ET.SubElement(m.find('assemble'),'assemble_item',object_id=ident,instance_id='0',transform=b.get('transform'),offset='0 0 0')
        for key in z.namelist():
            if key==mod: data=ET.tostring(m,encoding='utf-8',xml_declaration=True)
            elif key==proj: data=json.dumps(s,indent=2).encode()
            else: data=z.read(key)
            out.writestr(key,data)
    flash(w,target,['--slice','0'])
    return target

redopts=dict(outer_wall_speed='50',inner_wall_speed='90',small_perimeter_speed='25',bridge_speed='18',top_surface_speed='45',support_on_build_plate_only='1')
plates=[
    ('B10_06G_Red_PLA2',['15','25L','14L6','19'],2,redopts),
    ('B10_07G_Upper_PLA1',['26'],1,{}),
    ('B10_08G_Lower_PLA1',['27'],1,{})]

if __name__=='__main__':
    import verify, shaft
    shaft.build()
    with tempfile.TemporaryDirectory() as td:
        w=Path(td)
        for args in plates:
            create(w,*args)
        verify.publish(w,plates)
