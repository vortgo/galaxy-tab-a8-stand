from pathlib import Path
import tempfile,sys,shutil,json,re,zipfile
here=Path(__file__).resolve().parent
rep=here.parent
sys.path.insert(0,str(rep/'finish'))
import prepare as fs,verify
with tempfile.TemporaryDirectory() as td:
 w=Path(td)
 tag='B10_05S2_Shim_PLA2'
 opts={**fs.redopts, 'enable_support':'0','outer_wall_speed':'35','inner_wall_speed':'65'}
 args=(tag,['05S2'],2,opts)
 fs.make.root=w/'src'
 verify.rep=fs.make.root/'reprint'
 (fs.make.root/'stl').mkdir(parents=True)
 shutil.copy(here/'05S2_Shim.stl',fs.make.root/'stl')
 target=fs.create(w,*args)
 data,log=verify.verify(w,*args)
 g=(w/tag/'plate_1.gcode').read_text()
 assert ';TYPE:Support' not in g
 layers=re.findall('^;Z:([0-9.]+)',g,re.M)
 print(log, 'layers',len(layers),layers[-1])
 with zipfile.ZipFile(target) as f:
  cfg=json.loads(f.read('Metadata/project_settings.config'))
  print([cfg[k] for k in ['wall_loops','sparse_infill_density','brim_object_gap','filament_colour']])
  assert cfg['filament_colour'][1]=='#E5322D'
 shutil.copyfile(target,here/target.name)
 (here/'slice.txt').write_text(log+'\nNo support, brim gap 0, layer count '+str(len(layers))+'\n')
