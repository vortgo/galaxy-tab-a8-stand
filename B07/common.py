from pathlib import Path
import math,sys,base64,gzip,json
import numpy as np
root=Path(__file__).parent.resolve()
sys.path.insert(0,str(root.parent/'B06'))
import hub
import mechanics as b
from mechanics import slab,WP,poly,box,cx,cz,mesh,X,Z,R,tr,rot,cq
from hub import wedge,m,LOCK,STROKE,L
src={a[0]:a for a in json.loads((root.parent/'B06/geometry.json').read_text())}
shift=10
top_trim=8
base_move=1.75
phi=42
distance=24*b.M
dy,dz=b.polar(distance,math.radians(phi))
lift_y=28-R-shift
shrink=4
