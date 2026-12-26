"""B10 05S, removable rear shoe in the coordinate system of the carriage."""
from pathlib import Path
import numpy as np
import cadquery as cq
import trimesh as tm
import math
here=Path(__file__).resolve().parent
rep=here.parent
root=rep.parent
name='05S_Shim'
W=14
t=3.10
a=39.73-t
profile=[(a,-3.15),(a+.86,-5),(39.18,-5),(39.73,-3.6),(39.73,7.28),(40.1,7.28),
         (40.50,7.0),(44.48,7.0),(44.86,7.28),(45.4,7.28),(45.4,6.66),(45.4,4.14),(45.85,3.69),
         (47.25,3.69),(47.85,4.29),(47.85,6.2),(48.65,7.0),
         (55.7,7.0),(56.7,8.0),(56.7,8.8),(55.7,9.8)]
for y in [54,51.35,48.7]:
 profile.extend([(y+.84,9.8),(y+.33,10.36),(y-.33,10.36),(y-.84,9.8)])
profile.extend([(42.,9.8),(41.20,9.60),(a,9.60)])
def make():
 wp=cq.Workplane('YZ',origin=(-W/2,0,0)).polyline(profile).close().extrude(W)
 body=wp.edges('|X').fillet(.20)
 # The glue well is on the horizontal seat only, flanked by dry rails.
 well=cq.Workplane('XY').box(9.6,2.4,.62).translate((0,42.5,6.94)).edges('|Z').fillet(.48)
 return body.cut(well).val()
def mesh(shape):
 v,f=shape.tessellate(.012,.085)
 m=tm.Trimesh([i.toTuple() for i in v],f)
 assert m.is_volume
 return m
if __name__=='__main__':
 body=make()
 assert len(body.Solids())==1 and body.isValid()
 body.exportStep(str(here/(name+'.step')))
 m=mesh(body)
 m.export(here/'assembled.stl')
 print(m.bounds,m.volume, 'mass at 1.24', m.volume*.00124)
 m.apply_transform(tm.transformations.rotation_matrix(np.pi/2,[0,1,0]))
 m.apply_translation(-m.bounds[0]);m.export(here/(name+'.stl'))
 assert tm.load_mesh(here/(name+'.stl')).is_volume
 print('bed',m.extents)
