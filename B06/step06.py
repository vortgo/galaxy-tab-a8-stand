"""Export only the turntable in its locked landscape position. No print settings."""
from pathlib import Path
import cadquery as cq
from itertools import combinations
def export(root,solids,lock):
    a=cq.Assembly(name='B06_turntable_study')
    colors={'09':'f77c32','fork':'343943','08':'f77c32','keeper':'242931'}
    names={'09':'Bayonet_rotor','fork':'Tilt_carrier','08':'Index_plunger','keeper':'Transverse_pin'}
    for n,hue in colors.items():
        s=solids[n]
        if n=='08':s=s.rotate((0,24,0),(0,24,1),lock)
        a.add(s,name=names[n],color=cq.Color(*(x/255 for x in bytes.fromhex(hue))))
    file=root/'B06_turntable.step'
    a.export(str(file))
    # Re-read STEP from disk independently and check for overlap in the assembled position.
    loaded=cq.importers.importStep(str(file)).solids().vals()
    assert len(loaded)==4 and all(s.isValid() for s in loaded)
    out=['Imported 4 valid solids. Locked landscape position.']
    for i,j in combinations(range(len(loaded)),2):
        s,t=loaded[i],loaded[j]
        inter=s.intersect(t).Volume()
        dist=s.distance(t)
        out.append(f'Solids {i+1}, {j+1}. Common volume {inter:.6f} mm3. Distance {dist:.4f} mm.')
        assert inter<1e-5 and dist>0
    (root/'step-check.txt').write_text('\n'.join(out)+'\n')
    print(*out,sep='\n')
