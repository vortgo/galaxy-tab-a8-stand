"""Slice the bench pair by default or the single adhesive guide with --glue. This does not send anything to a printer."""
import sys,re,zipfile,tempfile,json,subprocess
from pathlib import Path
w=Path(__file__).resolve().parent
sys.path.insert(0,str(w.parent))
import make
from shutil import copyfile
make.lay.root=w
(w/'tests').mkdir(exist_ok=True)
glue='--glue' in sys.argv
parts=['25L_Guide'] if glue else ['25R_Stop','35R_Pin']
for nm in parts:
 copyfile(w/'stl'/(nm+'.stl'),w/'tests'/(nm+'.stl'))
name='B10_05L_Glue_Test_PLA1' if glue else 'B10_05R_Guide_Test_PLA1'
with tempfile.TemporaryDirectory() as td:
 make.dest=Path(td)
 make.produce('fit_'+name,make.lay.row(128,[n.split('_')[0] for n in parts],gap=21),guides=True,stop=True)
 path=w/(name+'.3mf')
 with zipfile.ZipFile(w.parent/'B10_05G_Carrier_PLA1.3mf') as ref:profile=json.loads(ref.read('Metadata/project_settings.config'))
 with zipfile.ZipFile(make.dest/('fit_'+name+'.3mf')) as z,zipfile.ZipFile(path,'w',zipfile.ZIP_DEFLATED) as out:
  for k in z.namelist():
   data=z.read(k)
   if k=='Metadata/project_settings.config':
    s=json.loads(data)
    for i,group in enumerate([['brim_width','sparse_infill_pattern','exclude_object','gcode_label_objects'],['textured_plate_temp','textured_plate_temp_initial_layer','additional_cooling_fan_speed']]):
     for key in group:s[key]=profile[key]
     diff=s['different_settings_to_system']
     diff[i]=';'.join(sorted((set(diff[i].split(';'))-{''})|set(group)))
    data=json.dumps(s,indent=2).encode()
   out.writestr(k,data)
 subprocess.run([str(make.fs),'--datadir',td,'--orient','0','--arrange','0','--slice','0','--outputdir',td,str(path)],cwd=td,check=True,capture_output=True)
 g=(make.dest/'plate_1.gcode').read_text()
 assert not json.loads((make.dest/'result.json').read_text())['sliced_plates'][0]['warning_message']
 assert ';TYPE:Support' not in g and not re.search(r'^M191\b',g,re.M)
 assert set(re.findall(r'^M106 P(?:2 |101 )S(\d+)',g,re.M))=={'0'}
 assert set(re.findall(r'^EXCLUDE_OBJECT_DEFINE NAME=(.*?)_id',g,re.M))==set(parts)
 assert 'M140 S60' in g and '; sparse_infill_pattern = gyroid' in g and '; brim_width = 5' in g and set(re.findall(r'^T(\d+)\b',g,re.M))=={'0'}
 lines=[l for l in g.splitlines() if l.startswith(('; estimated printing time (normal','; total filament used [g]','; layer_height =','; enable_support =','; brim_width =','; sparse_infill_pattern =','M140 ','M10'+'6 P2 ','M106 P101 '))]
 print(name,*lines,sep='\n')
 (w/('glue-slice.txt' if glue else 'slice.txt')).write_text(name+'\n'+'\n'.join(lines)+'\n')
