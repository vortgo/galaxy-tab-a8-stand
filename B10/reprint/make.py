"""Small rescue jobs for the B10 test print. Keep every contact dimension unchanged."""
from pathlib import Path
import xml.etree.ElementTree as ET
import json,sys,zipfile,subprocess,os,tempfile,re
dest=Path(__file__).resolve().parent
root=dest.parent
sys.path.insert(0,str(root))
import layout10 as lay
fs=Path.home()/'Applications/FlashStudio.AppImage'
def guide_brim_gap(g):
    """Nominal line-edge gap where Y=133 crosses A's straight left edge."""
    x=y=width=None
    kind=''
    crossings={'Outer wall':[], 'Brim':[]}
    for line in g.split(';Z:0.2\n',1)[1].split(';LAYER_CHANGE',1)[0].splitlines():
        if line.startswith(';WIDTH:'):width=float(line[7:])
        if line.startswith(';TYPE:'):kind=line[6:]
        if not line.startswith(('G0 ','G1 ','G2 ','G3 ')):continue
        args={k:float(v) for k,v in re.findall(r'([XYE])(-?[0-9.]+)',line.split(';')[0])}
        a,b=x,y
        x,y=args.get('X',x),args.get('Y',y)
        if kind not in crossings or None in (a,b,x,y,width) or args.get('E',0)<=0:continue
        if line.startswith('G1 ') and abs(x-a)<0.001 and 103<x<116 and min(b,y)<133<max(b,y):
            crossings[kind].append((x,width))
    bx,bw=max(crossings['Brim'])
    ax,aw=min(crossings['Outer wall'])
    return round(ax-bx-(aw+bw)/2,4)

def check_ledge_supports(g):
    """Verify both long narrow support strips are present, with no central plug."""
    layer=kind=None
    strips={}
    for line in g.splitlines():
        if line.startswith(';Z:'):layer=round(10*float(line[3:]))
        if line.startswith(';TYPE:'):kind=line[6:]
        if kind not in ('Support','Support interface') or not line.startswith(('G1 ','G2 ','G3 ')):continue
        args={k:float(v) for k,v in re.findall(r'([XYE])(-?[0-9.]+)',line.split(';')[0])}
        if args.get('E',0)<=0 or 'X' not in args or 'Y' not in args:continue
        x,y=args['X'],args['Y']
        assert (119<x<121 or 129.4<x<131.4) and 124<y<149,(layer,x,y)
        strips.setdefault((layer,x<125.2),[]).append(y)
    assert set(strips)=={(k,side) for k in range(40,101,2) for side in (False,True)}
    assert all(max(ys)-min(ys)>22 for ys in strips.values())
    print('Both supports verified from Z4.0 to Z10.0')

def produce(base,layout,*,guides=False,attached_brim=False,ledge_supports=False,chamber22=False,stop=False,foot=False):
    with tempfile.TemporaryDirectory() as td:
        w=Path(td)
        lay.dst=w
        lay.plate('raw',layout)
        subprocess.run([str(fs),'--datadir',td,'--orient','0','--arrange','0','--outputdir',td,'--export-3mf','native.3mf',str(w/'raw.3mf')],check=True,cwd=w,capture_output=True)
        tpl=zipfile.ZipFile(root/'FlashStudio/B10_00_Fit_PLA1.3mf')
        s=json.loads(tpl.read('Metadata/project_settings.config'))
        change=dict(enable_support='0',support_type='normal(auto)',brim_type='no_brim',brim_width='4',brim_object_gap='0.1',
                layer_height='0.16',initial_layer_print_height='0.2',
                wall_loops='2' if '00A' in base else '5',sparse_infill_density='100%',sparse_infill_pattern='rectilinear',enable_prime_tower='0',initial_layer_speed='18',initial_layer_infill_speed='22',
                outer_wall_speed='32',inner_wall_speed='42',small_perimeter_speed='22',gap_infill_speed='24',sparse_infill_speed='40',
                top_surface_speed='28',internal_solid_infill_speed='35',bridge_speed='18',travel_speed='200',
                default_acceleration='1500',outer_wall_acceleration='800',inner_wall_acceleration='1200',internal_solid_infill_acceleration='1200',
                initial_layer_acceleration='450',travel_acceleration='2500')
        if foot:
            s=json.loads(zipfile.ZipFile(root/'FlashStudio/B10_01_Base_PLA1.3mf').read('Metadata/project_settings.config'))
            change=dict(brim_type='outer_only',brim_width='5',brim_object_gap='0.1')
            if base.startswith(('B10_01R_', 'B10_02G_', 'B10_03G_')):
                if base.startswith(('B10_02G_', 'B10_03G_')):
                    change.update(sparse_infill_pattern='gyroid')
                change.update(brim_width='5' if base.startswith(('B10_02G_', 'B10_03G_')) else '10',brim_object_gap='0',brim_use_efc_outline='1',
                              initial_layer_speed='18',initial_layer_infill_speed='25',initial_layer_acceleration='450')
                fp=s['different_settings_to_system']
                for k,val in [('textured_plate_temp','60'),('textured_plate_temp_initial_layer','60'),('additional_cooling_fan_speed','0')]:
                    s[k][0]=val
                    fp[1]=';'.join(sorted((set(fp[1].split(';'))-{''})|{k}))
            if base.startswith('B10_03G_'):
                change.update(exclude_object='1',gcode_label_objects='1')
        if '00A' in base:change['wall_sequence']='outer wall/inner wall'
        if guides:
            change.update(layer_height='0.2',sparse_infill_density='35%',
                          sparse_infill_pattern=s['sparse_infill_pattern'],
                          brim_type='outer_only',brim_width='6')
        if stop:
            assert guides and not attached_brim
            change.update(brim_object_gap='0',brim_use_efc_outline='1')
        if attached_brim:
            assert guides and [part[0] for part in layout]==['A']
            # Align the brim to the compensated first layer, keeping the guide nominal.
            change.update(brim_object_gap='0',brim_use_efc_outline='1')
        if ledge_supports:
            assert attached_brim
            change.update(enable_support='1',support_remove_small_overhang='0',
                support_top_z_distance='0.2',support_bottom_z_distance='0.2',
                support_speed='38',support_interface_speed='26',support_on_build_plate_only='0',
                support_interface_top_layers='3',support_object_xy_distance='0.35',
                support_style='snug',support_base_pattern_spacing='1.5',support_interface_spacing='0.2',
                support_interface_bottom_layers='2',support_bottom_interface_spacing='0.32',
                independent_support_layer_height='0')
        assert not set(change)-set(s),set(change)-set(s)
        s.update(change)
        s['different_settings_to_system'][0]=';'.join(sorted(set(s['different_settings_to_system'][0].split(';'))|set(change)))
        assert s['filament_colour'][0]=='#000000' and s['filament_type'][0]=='PLA'
        if chamber22:
            assert attached_brim and not ledge_supports and s['support_chamber_temp_control']=='1'
            s['activate_chamber_temp_control'][0]='1'
            s['chamber_temperature'][0]='22'
            fp=s['different_settings_to_system']
            fp[1]=';'.join(sorted((set(fp[1].split(';'))-{''})|{'activate_chamber_temp_control','chamber_temperature'}))
        z=zipfile.ZipFile(w/'native.3mf')
        m=ET.fromstring(z.read('Metadata/model_settings.config'))
        plate=m.find('plate')
        build=ET.fromstring(z.read('3D/3dmodel.model')).find('{*}build')
        assert len(plate.findall('model_instance'))==0
        assert len(m.findall('object'))==len(build)==len(layout)
        assert set(a.get('value') for a in m.findall('./object/metadata[@key="extruder"]'))=={'1'}
        for obj in m.findall('object'):
            nm=obj.find('./metadata[@key="name"]').get('value')
            if stop and nm.startswith(('D2_', 'E2_', 'D6_')):
                overrides={'brim_type':'no_brim'} if nm.startswith('E2_') else {
                    'brim_type':'outer_only','brim_width':'4','brim_object_gap':'0.06',
                    'wall_sequence':'outer wall/inner wall','wall_loops':'2','sparse_infill_density':'100%'}
                for k,v in overrides.items():
                    obj.insert(2,ET.Element('metadata',key=k,value=v))
            if guides and nm.startswith('C_'):
                obj.insert(2,ET.Element('metadata',key='brim_width',value='3'))
            if nm.startswith(('D_','F_')):
                for k,v in [('brim_type','outer_only'),('brim_width','4' if nm.startswith('D') else '5'),('brim_object_gap','0.1')]:
                    obj.insert(2,ET.Element('metadata',key=k,value=v))
        for ix,b in enumerate(build,1):
            ident=b.get('objectid')
            instance=ET.SubElement(plate,'model_instance')
            for key,val in (('object_id',ident),('instance_id','0'),('identify_id',str(100+ix))):
                ET.SubElement(instance,'metadata',key=key,value=val)
            ET.SubElement(m.find('assemble'),'assemble_item',object_id=ident,instance_id='0',transform=b.get('transform'),offset='0 0 0')
        target=dest/(base+'.3mf')
        with zipfile.ZipFile(target,'w',compression=zipfile.ZIP_DEFLATED) as out:
            for name in z.namelist():
                if name=='Metadata/project_settings.config':data=json.dumps(s,indent=2).encode()
                elif name=='Metadata/model_settings.config':data=ET.tostring(m,encoding='utf-8',xml_declaration=True)
                else:data=z.read(name)
                out.writestr(name,data)
        log=Path('/tmp/b10-retry')/base;log.mkdir(exist_ok=True,parents=True)
        with (log/'slice.log').open('wb') as fp:
            subprocess.run([str(fs),'--datadir',td,'--orient','0','--arrange','0','--slice','0','--outputdir',str(log),str(target)],check=True,cwd=w,stdout=fp,stderr=fp)
        g=(log/'plate_1.gcode').read_text()
        assert 'warning_message": ""' in (log/'result.json').read_text()
        assert set(re.findall(r'^T(\d+)\b',g,re.M))=={'0'}
        if chamber22:
            assert re.findall(r'^M(?:141|191) S\d+',g,re.M)==['M191 S22','M141 S0']
            assert g.index('\nM191 S22') < g.index('\n;Z:0.2\n') < g.index('\n;Z:12\n') < g.index('\nM141 S0')
        if ledge_supports:
            check_ledge_supports(g)
        elif not foot:
            assert ';TYPE:Support' not in g
        if guides:
            assert ';TYPE:Brim' in g and '; brim_type = outer_only' in g
            assert '; outer_wall_speed = 32' in g
            assert '; initial_layer_speed = 18' in g
        if attached_brim:
            assert '; brim_object_gap = 0\n' in g and '; brim_use_efc_outline = 1\n' in g
            gap=guide_brim_gap(g)
            print('A, left side, nominal brim gap (mm):',gap)
            assert -0.07<gap<=0, gap
        print(base,len(layout),'brim tags',g.count(';TYPE:Brim'),'bridge tags',g.count(';TYPE:Bridge'))
        print('\n'.join(l for l in g.splitlines() if l.startswith(('; total filament used [g]', '; estimated printing time (normal','; filament used [g]', '; layer_height =','; enable_support ='))))
def guides_plate():
    # Alternate between the handles on the 12–18.4 mm layers.
    produce('B10_00C_AC_PLA1',lay.row(128,'C A C',gap=22),guides=True)
if __name__=='__main__' and sys.argv[1:]==['AC']:
    guides_plate()
elif __name__=='__main__' and sys.argv[1:]==['A']:
    produce('B10_00D_A_PLA1',lay.row(128,'A'),guides=True,attached_brim=True)
elif __name__=='__main__' and sys.argv[1:]==['AS']:
    produce('B10_00E_A_PLA1',lay.row(128,'A'),guides=True,attached_brim=True,ledge_supports=True)
elif __name__=='__main__' and sys.argv[1:]==['A22']:
    produce('B10_00D_A_PLA1_22C',lay.row(128,'A'),guides=True,attached_brim=True,chamber22=True)
elif __name__=='__main__':
    produce('B10_00A_DEG_PLA1',lay.row(139,'D D',gap=16)+lay.row(116,'E E G G',gap=10))
    produce('B10_00B_F_PLA1',lay.row(128,'F'))
