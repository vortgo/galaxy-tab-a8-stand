from pathlib import Path
import numpy as np,cairo as c
out=Path(__file__).parent.resolve()
s=c.ImageSurface(c.FORMAT_ARGB32,1160,856)
g=c.Context(s)
def color(v):g.set_source_rgb(*(a/255 for a in bytes.fromhex(v)))
def txt(x,y,t,z=22,col='18324A'):
 color(col);g.select_font_face('Noto Sans',0,1);g.set_font_size(z);g.move_to(x,y);g.show_text(t)
color('F4F7FA');g.paint()
def read(p):
 return np.fromfile(p,offset=84,dtype=[('n','<f4',(3,)),('p','<f4',(3,3)),('flags','<u2')])['p'].astype(float)
m={k:read(next((out.parents[1]/'cache').glob(k+'_*stl'))) for k in 'BCDE'}
m['A']=read(out/'tests/A2_Guide.stl')+[68,-34,-12.6]
m['P']=m['D']+[3.35,35.2,0];m['Q']=m['E']+[3.35,35.2,0]
def view(cx,d):
 faces=[]
 for k,v in m.items():
  n=np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0])
  for f in v[n[:,2]*d>0.00001]:
   faces.append((f[:,2].mean()*d,k,f))
 g.set_antialias(c.ANTIALIAS_NONE)
 for _,k,f in sorted(faces,key=lambda v:v[0]):
  color(dict(A='5A7289',B='157E80',C='F3B44E',D='25394B',E='243743',P='D93827',Q='D93827')[k])
  for i,(x,y,z) in enumerate(f):
   (g.move_to if i==0 else g.line_to)(cx+d*(x-85)*9,415-y*9)
  g.close_path();g.fill()
 g.set_antialias(c.ANTIALIAS_DEFAULT)
view(280,1);view(880,-1)
txt(42,53,'1   Вставь палец D2 спереди',27)
txt(616,53,'2   Сзади вставь чеку E2 снизу',27)
def arrow(x,y,a,b):
 color('D93827');g.set_line_width(4);g.move_to(x,y);g.line_to(a,b);g.stroke()
 v=np.array([a-x,b-y]);v=v/np.linalg.norm(v)
 g.move_to(a,b)
 for j in [1,-1]:g.line_to(*(np.array([a,b])-v*15+j*7*v[::-1]*[1,-1]))
 g.close_path();g.fill()
arrow(475,280,388,323);txt(478,279,'D2',26,'D93827')
arrow(800,476,800,382);txt(734,465,'E2',26,'D93827')
txt(64,783,'Зуб C должен полностью войти в паз B.',21)
txt(614,783,'Обе лапки чеки должны выйти наружу.',21)
txt(63,824,'Перед сдвигом ползуна сними E2 и D2. Нижние палец и чеку оставь на месте.',21)
s.write_to_png(str(out/'install.png'))
