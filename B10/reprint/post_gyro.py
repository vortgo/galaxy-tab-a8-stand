import make,re
from pathlib import Path
make.lay.root=make.dest/'mid'
name='B10_02G_Post5_PLA1'
make.produce(name,make.lay.row(128,'02'),foot=True)
g=(Path('/tmp/b10-retry')/name/'plate_1.gcode').read_text()
assert 'M140 S60' in g and not re.search(r'^M(?:141|191) |^M106 P2 S[1-9]',g,re.M)
for k in ('brim_width = 5','brim_object_gap = 0','brim_use_efc_outline = 1','initial_layer_speed = 18'):
 assert '; '+k+'\n' in g,k
for k in ('sparse_infill_pattern = gyroid','sparse_infill_density = 35%','wall_loops = 5'):
 assert '; '+k+'\n' in g,k
assert not re.search(r'^M106 P101 S[1-9]',g,re.M)
assert 'M109 S220 T0' in g and 'M104 S210' in g
