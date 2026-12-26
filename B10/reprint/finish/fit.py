"""Build the K + L6 fit guide from the actual mesh files for plates 00 and 03G."""
from pathlib import Path
import base64
import numpy as np
import trimesh as tm

out=Path(__file__).resolve().parent
rep=out.parent
page=(out/'fit-template.html').read_text()
parts=[]
for name,src,dims in [('K',rep.parent/'tests/K_Pinion.stl',[28.011,28.011,27.9]),
                      ('L6',rep/'carriage/tests/L6_Drive.stl',[7.5,7.5,36])]:
    m=tm.load_mesh(src)
    assert m.is_volume and np.allclose(m.extents,dims,atol=.002)
    m.apply_translation(-m.bounds.mean(axis=0))
    parts.append(m)
    page=page.replace('/*'+name+'*/',base64.b64encode(np.rint(m.triangles*1000).astype('<i2').tobytes()).decode())
assert np.allclose(tm.load_mesh(rep.parent/'tests/L_Drive.stl').extents,[7.3,7.3,36])
c=tm.collision.CollisionManager()
c.add_object('K',parts[0])
minimum=min(c.min_distance_single(parts[1],transform=tm.transformations.translation_matrix([0,0,x])) for x in np.linspace(-47,0,95))
assert abs(minimum-.16)<.001,minimum
print('K + L6 minimum nominal clearance (mm)',round(minimum,3))
for lib in ['three','controls']:
    page=page.replace('/*'+lib+'*/',(rep/'tight'/(lib+'.js')).read_text())
(out/'Fit_K_L6.html').write_text(page)
