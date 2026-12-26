"""B03 uses B02's meshes. Split the base and collar, retaining the original fillets."""
from pathlib import Path
import sys, gzip, base64, json
import numpy as np
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root.parent/'B02'))
from mechanics import mesh,slab,cq
def pack(m):
    return base64.b64encode(gzip.compress(np.round(m.triangles.reshape((-1,3))*100).astype('<i2').tobytes(),4)).decode()
plate=slab(-76,76,-96,68,0,12,22).faces('>Z').edges().chamfer(2.4).faces('<Z').edges().chamfer(1)
shoulder=slab(-19,19,21,58,11,30,7).faces('>Z').edges().chamfer(2)
old=plate.union(shoulder).edges(cq.selectors.BoxSelector((-22,16,11.9),(22,60,12.1))).fillet(5)
collar=old.cut(plate)
assert collar.val().isValid() and len(collar.solids().vals())==1
ms=json.loads((root.parent/'B02'/'geometry.json').read_text())
for row in ms:
    if row[0]=='foot':row[1]='base';row[4]=pack(mesh(plate))
    if row[0]=='rail':
        # Extend the lower end into the socket. Inclining it must not expose a gap.
        rail=slab(-10.5,10.5,30,49,21,196,2.6).faces('>Z').edges().chamfer(1.2)
        row[4]=pack(mesh(rail))
ms.append(['collar','collar',False,[.204,.224,.263],pack(mesh(collar))])
(root/'geometry.json').write_text(json.dumps(ms))
