"""Small adhesive trial on the as-printed 05G bridge. All coordinates in mm."""
from build import *
# Bearing side repeats the A5 nose. The outside lip locates against the bridge edge.
block=slab(91.13,98.3,-17.5,-10.50,-8.93,-3).edges('|Z and <X and >Y').fillet(.8)
flange=slab(96.5,98.3,-17.5,-10.50,-12.3,-8.00)
pad=block.union(flange)
if __name__=='__main__':
 base=orig(25).val(); p=pad.val()
 assert p.isValid()
 print('Nominal overlap volume mm3',p.intersect(base).Volume())
 assert p.intersect(base).Volume()<1.e-6
 surface=(p.Area()+base.Area()-p.fuse(base).Area())/2
 print('Nominal contact area all faces mm2',round(surface,2))
 assert surface>50
 print('Nominal lateral gap to #34',round(p.BoundingBox().xmin-90.95,2))
 guide=group(stop=mesh(pad))
 for k in ('35','36'):check(guide,qc.ts[k])
 bending=bendmodel()
 for desc,rail,spring,travel in [('05G',qc.ts['26'],qc.ts['34'],3.65),('B5+C5',mesh(top),mesh(leaf),6.35)]:
  for z in np.linspace(25,0,51):check(guide,spring,(0,0,z))
  for d in np.linspace(0,63,127):check(guide,rail,(0,d,0))
  ref=refine(spring.copy().apply_translation([-84,0,7]))
  for t in np.linspace(0,1,71):
   bent=bending(t*travel/6.35,ref).apply_translation([84,0,-7])
   check(guide,bent)
  print(desc,'clear in 51 spring insertion, 127 rail, 71 approximate flex poses')
 print('CAD only. Adhesion, applied glue thickness, printed clearances, loads and wear untested.')
 export('25L_Guide',pad,[1,0,0],180)
