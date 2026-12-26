"""Generate and validate the B10 side shims in Flash Studio without uploading."""
from pathlib import Path
import tempfile,sys,shutil,json,re,zipfile,xml.etree.ElementTree as ET
import numpy as np
import trimesh as tm

here=Path(__file__).resolve().parent
rep=here.parent
tag='B10_05B1_0468_PLA2'
names=['B04','B06','B08']
zout=[.4,.6,.8]
opts={'brim_type':'no_brim','brim_width':'0','enable_support':'0',
      'initial_layer_print_height':'0.2','layer_height':'0.2','skirt_loops':'0',
      'outer_wall_speed':'35','inner_wall_speed':'55','initial_layer_speed':'18',
      'initial_layer_infill_speed':'25','top_surface_speed':'28','internal_solid_infill_speed':'35'}
def check(file):
 g=Path(file).read_text()
 def values(rx):return re.findall('^'+rx,g,re.M)
 assert values(r'; filament: (\d+)$')==['2']
 assert set(values(r'T(\d+)\b'))=={'1'}
 weights=[float(i) for i in values(r'; filament used \[g\] = (.*)')[0].split(',')]
 assert 0<weights[1]<1.1 and sum(weights)==weights[1]
 assert set(values(r'M140 S(\d+)'))=={'60'}
 assert set(values(r'M109 S(\d+)'))=={'220'} and set(values(r'M104 S(\d+)'))=={'210'}
 assert not values(r'M191\b') and not values(r'(?:G91|M82)\b')
 for p in (101,2):assert set(values(fr'M106 P{p} S(\d+)'))=={'0'}
 cfg=dict(values(r'; (\w+) = (.*)'))
 for k,v in opts.items():
  assert cfg[k]==v,(k,cfg.get(k),v)
 assert not any(re.search('brim|skirt|raft|support|wipe tower',typ,re.I) for typ in values(';TYPE:(.*)'))
 assert sorted(values(r'EXCLUDE_OBJECT_DEFINE NAME=([^_]+)_'))==names
 assert [float(x) for x in values(r';Z:(.*)')]==[.2,.4,.6,.8]
 assert cfg['filament_colour'].split(';')[1]=='#E5322D'
 layers={k:set() for k in names}
 poss={k:[] for k in names}
 obj=None
 x,y,z=0,0,0
 for line in g.splitlines():
  if line.startswith('EXCLUDE_OBJECT_START'):obj=line.split('NAME=')[1].split('_')[0]
  elif line.startswith('EXCLUDE_OBJECT_END'):obj=None
  elif line.startswith(';Z:'):z=float(line[3:])
  elif line.startswith(('G1 ','G2 ','G3 ')):
   vals={k:float(v) for k,v in re.findall(r'([XYIJE])([-.0-9]+)',line.split(';')[0])}
   x,y=vals.get('X',x),vals.get('Y',y)
   if vals.get('E',0)<=0 or not ('X' in vals or 'Y' in vals) or not z:continue
   assert obj in names,(obj,line)
   layers[obj].add(z);poss[obj].append([x,y])
 out=[tag+' · T2 red PLA · no brim, skirt or supports, first and subsequent layers 0.20 mm.',
      'T2 220/210, bed 60, P101 and P2 off. Filament g '+str(weights),
      'Time '+str(values(r'; .*estimated printing time.*'))]
 for i,k in enumerate(names):
  assert sorted(layers[k])==[.2,.4,.6,.8][:i+2],(k,layers[k])
  pts=np.array(poss[k]);low=pts.min(axis=0);high=pts.max(axis=0)
  assert np.allclose((low+high)*.5,[66+62*i,128],atol=.4) and np.allclose(high-low,[42,8],atol=1.1),(low,high)
  out.append(f'{k} X={66+62*i} mm, Y=128 mm, Z={sorted(layers[k])}.')
 return '\n'.join(out)+'\n'
def generate():
 sys.path.insert(0,str(rep/'finish'))
 import prepare as fs
 with tempfile.TemporaryDirectory() as td:
  w=Path(td)
  fs.make.root=w/'src'
  out=fs.make.root/'stl'
  out.mkdir(parents=True)
  m=tm.load_mesh(here/'05B1_Side.stl')
  assert m.is_volume and np.allclose(m.extents,[42,8,.6])
  for k,h in zip(names,zout):
   part=m.copy().apply_scale([1,1,h/m.extents[2]])
   assert part.is_volume and np.allclose(part.extents,[42,8,h]) and abs(part.bounds[0][2])<.0001
   part.export(out/(k+'_Side.stl'))
  target=fs.create(w,tag,names,2,{**fs.redopts,**opts})
  meta=json.loads((w/tag/'result.json').read_text())
  assert meta['return_code']==0 and len(meta['sliced_plates'])==1 and not meta['sliced_plates'][0]['warning_message'],meta
  with zipfile.ZipFile(target) as f:
   assert f.testzip() is None
   conf=ET.fromstring(f.read('Metadata/model_settings.config'))
   assert [v.get('value') for v in conf.findall('object/metadata[@key="extruder"]')]==['2']*3
   assert len(conf.findall('plate/model_instance'))==3
  log=check(w/tag/'plate_1.gcode')
  print(log)
  shutil.copyfile(target,here/target.name)
  (here/'slice.txt').write_text(log)
if __name__=='__main__':
 if len(sys.argv)>1:print(check(sys.argv[1]))
 else:generate()
