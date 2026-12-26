from manual import *
from itertools import combinations
# 25 and 25L, 05 and 06 touch only at coplanar interfaces. See validate.py.
touch={frozenset(['25','25L']),frozenset(['05','06'])}
for s in motions:
 if s.code not in ('test','join'):continue
 a=CollisionManager()
 for k in s.keys():a.add_object(k,mesh[k])
 for t in np.linspace(0,1,101):
  d=move(s,t)
  if s.code=='test':
   r=flex('34',t)
   m=mesh['34']
   a.remove_object('34')
   a.add_object('34',tm.Trimesh(m.vertices*(1-r)+bent['34'].vertices*r,m.faces,process=False))
  for k in s.keys():a.set_transform(k,d[k])
  hit,pairs=a.in_collision_internal(return_names=True)
  assert not hit,(s.code,t,pairs)
 print(s.code, '101 poses within moving group OK')
for i,s in enumerate(motions):
 d=move(s,1)
 if i==len(motions)-1:break
 nxt=motions[i+1];after=move(nxt,0)
 for k in d.keys()&after.keys():
  expected=tr(nxt.delta())@d[k] if nxt.kind=='join' else d[k]
  assert np.allclose(expected,after[k]),(s.code,nxt.code,k)
for group in [poses(0,184,15),poses(1),poses(0)]:
 g=CollisionManager()
 for k,v in group.items():g.add_object(k,mesh[k],v)
 assert not any(frozenset(ab) not in touch for ab in g.in_collision_internal(return_names=True)[1])
print('All consecutive common transforms agree allowing relocation of the bench assembly. Rest positions OK.')
