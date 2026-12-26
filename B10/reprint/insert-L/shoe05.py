"""B10 05S2, removable rear shoe in the coordinate system of the carriage."""
from pathlib import Path
import numpy as np
import cadquery as cq
import trimesh as tm
import math
here=Path(__file__).resolve().parent
rep=here.parent
root=rep.parent
name='05S2_Shim'
W = 14.
t = 3.10
depth = 42.
cap = 2.60
lip = 5.
rim = 7.
rear = 39.73
a = rear - t
tip = rim - depth
# Relieve just the inside corner so the ridge on the printed rim can clear it.
# The ledge ends 0.27 mm inside the 45 mm rear face of the carriage.
profile=[(a,tip+1.4),(a+.55,tip),(rear-.55,tip),(rear,tip+1.4),
         (rear,rim+.32),(rear+.60,rim),(rear+lip,rim),
         (rear+lip,rim+cap),(a,rim+cap)]
def make():
 wp=cq.Workplane('YZ',origin=(-W/2,0,0)).polyline(profile).close().extrude(W)
 return wp.edges('|X').fillet(.16).val()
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
