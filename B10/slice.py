"""OrcaSlicer dry run on generic PLA. G-code is temporary and not for a printer."""
import subprocess,json,re,tempfile,sys
from pathlib import Path
src=Path(__file__).parent.resolve()
cfg=src/'preset'
profile=[]
for k in ('machine','process','filament'):
    profile.append(json.load(open(cfg/(k+'.json'))))
profile[2]['filament_density']=['1.24']
profile[0]['name']='B10 test volume'
profile[1]['name']='B10 test process'
profile[2]['name']='B10 test PLA'
lines=[]
with tempfile.TemporaryDirectory(prefix='B10_') as folder:
    tmp=Path(folder)
    for k,s in zip(('machine','process','filament'),profile):json.dump(s,open(tmp/(k+'.json'),'w'))
    for f in sorted((src/'plates').glob('*.3mf')):
        cmd=[str(Path.home()/'Applications/OrcaSlicer.AppImage'),'--datadir',str(tmp),'--load-settings','machine.json;process.json','--load-filaments','filament.json','--slice','0','--outputdir',folder,'--arrange','0','--orient','0',str(f)]
        r=subprocess.run(cmd,cwd=folder,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
        if r.returncode:print(r.stdout.decode()[-1500:]);sys.exit(r.returncode)
        log=json.load(open(tmp/'result.json'))
        gcode=(tmp/'plate_1.gcode').read_text()
        assert log['return_code']==0 and len(log['sliced_plates'])==1 and 'G1 X' in gcode
        get=lambda pat:re.search(pat,gcode).group(1)
        cm=float(get(r'filament used \[cm3\] = ([0-9.]+)'))
        objects=set(re.findall(r'; printing object (.+?) id:',gcode))
        lines.append(dict(plate=f.stem,volume_cm3=cm,grams=round(cm*1.24,1),height_mm=float(get('max_z_height: ([0-9.]+)')),warnings=log['warnings'],message=log['sliced_plates'][0].get('warning_message'),objects=len(objects)))
        print(lines[-1],flush=True)
json.dump(lines,open(src/'slicing.json','w'),indent=2)
print('totals',sum(v['grams'] for v in lines[1:]))
