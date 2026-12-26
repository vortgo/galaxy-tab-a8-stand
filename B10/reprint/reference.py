"""Illustrate the as-designed parts from their print-oriented triangles."""
from pathlib import Path
import numpy as np, cairo as c, math
out=Path(__file__).parent.resolve()
s=c.ImageSurface(c.FORMAT_ARGB32,1440,766)
g=c.Context(s)
def col(color):
 g.set_source_rgb(*(v/255 for v in bytes.fromhex(color)))
def rect(x,y,w,h,color):
 col(color);g.rectangle(x,y,w,h);g.fill()
def caption(x,y,string,size,color='213342',bold=False,center=False):
 g.select_font_face('Noto Sans',c.FONT_SLANT_NORMAL,c.FONT_WEIGHT_BOLD if bold else c.FONT_WEIGHT_NORMAL)
 g.set_font_size(size)
 col(color);g.move_to(x-(g.text_extents(string)[4]/2 if center else 0),y);g.show_text(string)
def draw(k,x,y):
 f=next((out.parent/'tests').glob(k+'_*.stl'))
 v=np.fromfile(f,offset=84,dtype=np.dtype([('n','<f4',(3,)),('points','<f4',(3,3)),('flags','<u2')]))['points'].astype(float)
 az=math.radians(-23 if k in 'DFHL' else 16)
 alt=math.radians(24 if k in 'DFHL' else 56)
 ca,sa,cb,sb=math.cos(az),math.sin(az),math.cos(alt),math.sin(alt)
 R=np.array([[ca,-sa,0],[sa*sb,ca*sb,cb],[-sa*cb,-ca*cb,sb]])
 w=v@R.T
 n=np.cross(w[:,1]-w[:,0],w[:,2]-w[:,0])
 n/=np.linalg.norm(n,axis=1)[:,None]
 lo,hi=w.min((0,1)),w.max((0,1))
 d=min(165/(hi[0]-lo[0]),156/(hi[1]-lo[1]))
 p=(w[:,:,:2]-(lo+hi)[:2]*.5)*[d,-d]+[x,y]
 g.set_line_width(.75);g.set_line_join(c.LINE_JOIN_ROUND)
 for j in w[:,:,2].mean(1).argsort():
  if n[j,2]<=0:continue
  t=.48+.65*max(0,n[j]@[-.34,.77,.53])
  g.set_source_rgb(*([.72*t,.31*t,.12*t] if k=='D' else [.28*t,.35*t,.41*t]))
  a,b,d=p[j];g.move_to(*a);g.line_to(*b);g.line_to(*d);g.close_path();g.fill_preserve();g.stroke()
rect(0,0,1440,766,'f1f1ed')
caption(34,54,'B10   /   Как выглядят детали после снятия поддержек',33,bold=True)
caption(35,91,'Расположение как на фото. Масштаб каждой детали подобран отдельно. Размеры в миллиметрах.',21)
labels={'F':('Ось основания','Ø 7,5  ×  45,8'),'G':('Чека оси','13,4'),'H':('Втулка','38'),'J':('Рейка','38'),'K':('Шестерня','20 зубьев'),'L':('Вал','36'),'A':('Направляющая','51'),'B':('Ползун','48'),'C':('Защёлка','50,7'),'D':('Палец защёлки','Ø 4,32  ×  16,7'),'E':('Чека пальца','9,7'),'I':('Уголок','24  ×  28,8')}
for i,k in enumerate('FGHJKLABCDEI'):
 x=33+i%6*231;y=113+i//6*292
 rect(x,y,219,279,'fff4e8' if k=='D' else 'ffffff')
 caption(x+12,y+36,k,30,'bf501d' if k=='D' else '355063',True)
 draw(k,x+109,y+104)
 caption(x+109,y+221,labels[k][0],20,bold=True,center=True)
 caption(x+109,y+255,labels[k][1],20,center=True)
caption(35,730,'Для D и F указаны диаметр стержня и полная длина с головкой. У обеих чек на конце две лапки.',20)
s.write_to_png(str(out/'parts.png'))
