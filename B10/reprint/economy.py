from pathlib import Path
import tempfile,subprocess,zipfile,xml.etree.ElementTree as ET,re,json,sys
def run(i,w,d):
 src=Path('B10_03G_Carriage_PLA1.3mf') if i==1 else next(Path('/tmp/b10-estimate').glob(f'*_0{i}_*.3mf'))
 target=Path('economy')/f'W{w}D{d}'
 target.mkdir(exist_ok=True,parents=True)
 file=(target/src.name).resolve()
 with zipfile.ZipFile(src) as z,zipfile.ZipFile(file,'w',zipfile.ZIP_DEFLATED) as out:
  for k in z.namelist():
   data=z.read(k)
   if k=='Metadata/model_settings.config':
    m=ET.fromstring(data)
    for o in m.findall('object'):
     n=o.find('metadata[@key="name"]').get('value')[:2]
     if n in ['05','06','15','19','22','25','26','27']:
      for key,val in [('wall_loops',str(w)),('sparse_infill_density',str(d)+'%')]+([('bottom_shell_layers','4'),('top_shell_layers','4'),('top_shell_thickness','0.8')] if d==15 else []):
       o.insert(2,ET.Element('metadata',key=key,value=val))
    data=ET.tostring(m,encoding='utf-8',xml_declaration=True)
   out.writestr(k,data)
 with tempfile.TemporaryDirectory() as td:
  subprocess.run([str(Path.home()/'Applications/FlashStudio.AppImage'),'--datadir',td,'--orient','0','--arrange','0','--slice','0','--outputdir',td,str(file)],cwd=td,check=True,capture_output=True)
  g=(Path(td)/'plate_1.gcode').read_text()
  assert json.loads((Path(td)/'result.json').read_text())['sliced_plates'][0]['warning_message']==''
  assert '; sparse_infill_pattern = gyroid' in g and set(re.findall(r'^T(\d+)\b',g,re.M))=={'0'} and 'M140 S60' in g
  print(i,w,d,re.search(r'total filament used .g. = (.*)',g)[1],re.search(r'estimated printing time .normal mode. = (.*)',g)[1],g.count('EXCLUDE_OBJECT_DEFINE'),flush=True)
run(*map(int,sys.argv[1:]))
