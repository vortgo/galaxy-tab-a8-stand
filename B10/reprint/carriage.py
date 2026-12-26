import make,shutil
from pathlib import Path
w=make.dest/'carriage'
for sub in ['stl','tests']:(w/sub).mkdir(parents=True,exist_ok=True)
for k in '05 06 07 08 09 10'.split():
 shutil.copy(next((make.root/'stl').glob(k+'_*.stl')),w/'stl')
for k in ['F6','L6']:shutil.copy(next((make.dest/'fit2/tests').glob(k+'_*.stl')),w/'tests')
make.lay.root=w
name='B10_03G_Carriage_PLA1'
row=make.lay.row
make.produce(name,row(86,'05 06',gap=24)+row(181,'F6 07 08 09 10 L6',gap=19),foot=True)
g=(Path('/tmp/b10-retry')/name/'plate_1.gcode').read_text()
print([x for x in g.splitlines() if x.startswith(('; exclude_object','; gcode_label','; sparse_infill_pattern','; brim_width','; printing object','EXCLUDE_OBJECT','M624'))][:12])
