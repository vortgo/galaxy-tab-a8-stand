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
m['A']=read(out/'tests/A4_Guide.stl')+[68,-34,-12.6]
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

def draw(cx):
 view(cx,1)
 color('D93827')
 g.rectangle(cx+6.28*9,415+6.8*9,2.35*9,11.3*9);g.fill()
 g.rectangle(cx+7.08*9,415+6*9,.75*9,9);g.fill()
 for x in [7.08,7.83]:
  g.arc(cx+x*9,415+6.8*9,.8*9,0,6.284);g.fill()
draw(260)
m['C']=read(out/'open.stl')
draw(828)
txt(68,58,'1   Ползун зафиксирован',28)
txt(639,58,'2   Ручка оттянута вправо',28)
txt(76,787,'Прямая стенка 12,1 мм',23)
txt(639,787,'До центра зуба остаётся 21,5 мм',23)
txt(76,828,'Изгиб показан приближённо. Красным показана новая стенка A4.',20,'526476')
surf=s
s.write_to_png(str(out/'guide.png'))
