import make,re
from pathlib import Path
make.lay.root=make.dest/'mid'
name='B10_01R_Base_PLA1'
make.produce(name,make.lay.row(128,'01'),foot=True)
g=(Path('/tmp/b10-retry')/name/'plate_1.gcode').read_text()
assert 'M140 S60' in g and not re.search(r'^M(?:141|191) |^M106 P2 S[1-9]',g,re.M)
for k in ('brim_width = 10','brim_object_gap = 0','brim_use_efc_outline = 1','initial_layer_speed = 18'):
 assert '; '+k+'\n' in g,k
