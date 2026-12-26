"""Section in the straight part of the track. Use the original assembly STL locations."""
import cairo, numpy as np
from pathlib import Path
src=Path(__file__).resolve().parent
def cut(letter):
    tri=np.fromfile(next((src.parent/'cache').glob(letter+'_*.stl')),offset=84,
       dtype=[('n','<f4',(3,)),('p','<f4',(3,3)),('flag','<u2')])['p'].astype(float)
    nxt=np.roll(tri,-1,axis=1)
    pick=(tri[:,:,1]<3)!=(nxt[:,:,1]<3)
    a=tri[pick];v=nxt[pick]-a
    segments=((a+v*((3-a[:,1:2])/v[:,1:2]))[:,[0,2]]-[79.45,-12.6]).round(4).reshape(-1,2,2)
    adj={}
    for s,t in segments:
        adj.setdefault(tuple(s),[]).append(tuple(t))
        adj.setdefault(tuple(t),[]).append(tuple(s))
    assert all(len(q)==2 for q in adj.values())
    paths=[]
    while adj:
        node=next(iter(adj));loop=[]
        while node in adj:
            loop.append(node)
            node=next((k for k in adj.pop(node) if k in adj),None)
        paths.append(loop)
    return paths
a,b=cut('A'),cut('B')
assert len(a)==2 and len(b)==1
assert all(pt in sum(a,[]) for pt in [(4.61,10.24),(6.39,10.24),(6.39,3.67)]) and (6,9.82) in b[0] and (6,4.1) in b[0]
surf=cairo.ImageSurface(cairo.FORMAT_ARGB32,1320,735);g=cairo.Context(surf)
ink='162D40'; slate='3B5369';teal='13766F';red='BA4126';grey='506172'
def color(s):g.set_source_rgb(*(v/255 for v in bytes.fromhex(s)))
def line(points,c,w=2):
    color(c);g.set_line_width(w);g.move_to(*points[0])
    for pt in points[1:]:g.line_to(*pt)
    g.stroke()
def label(x,y,s,size=22,c=ink,bold=False,center=False):
    color(c)
    g.select_font_face('Noto Sans',cairo.FONT_SLANT_NORMAL,cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    g.set_font_size(size)
    if center:x-=g.text_extents(s).x_advance/2
    g.move_to(x,y);g.show_text(s)
def xy(x,z):return (612+x*34,567-z*34)
def paint(parts,c):
    for p in parts:
        g.move_to(*xy(*p[0]))
        for pt in p[1:]:g.line_to(*xy(*pt))
        g.close_path();color(c);g.fill()
def leader(x,y,tx,ty,c=grey):
    g.set_line_cap(cairo.LINE_CAP_ROUND)
    path=[(x,y),(tx,y),(tx,ty)]
    line(path,'FFFFFF',6);line(path,c,2.4)
    for r,col in ((7,'FFFFFF'),(5,c)):
        color(col);g.arc(tx,ty,r,0,6.284);g.fill()
color('FFFFFF');g.paint()
label(46,57,'A и B   /   Поперечный разрез',34,ink,True)
label(46,94,'Номинальные размеры в прямом участке канала',22,grey)
for x,t,c in [(751,'А   Направляющая',slate),(1054,'B   Ползун',teal)]:
    color(c);g.rectangle(x,45,24,24);g.fill();label(x+36,66,t,23,c,True)
line([(45,116),(1275,116)],'D7E2E9')
paint(a,slate);paint(b,teal)
label(612,284,'B',42,'FFFFFF',True,True)
label(613,327,'Плоская сторона',23,'FFFFFF',False,True)
label(613,354,'снизу',23,'FFFFFF',False,True)
line([(612,372),(612,401)],'FFFFFF',3)
line([(603,391),(612,401),(621,391)],'FFFFFF',3)
label(333,529,'A',38,'FFFFFF',True,True);label(929,529,'A',38,'FFFFFF',True,True)
for sign in (-1,1):
    line([xy(sign*4.61,10.24),xy(sign*6.39,10.24)],'FC8758',6)
label(49,184,'Вылет полки',23,ink,True);label(49,221,'1,78 мм',30,red,True)
leader(195,216,433,219,red)
label(990,176,'Зазор под полкой',23,ink,True);label(990,214,'0,42 мм',30,red,True)
leader(972,207,*xy(5.3,10.03),red)
label(49,329,'Боковой зазор',23,ink,True);label(49,368,'0,39 мм',30,ink,True)
leader(217,361,*xy(-6.195,6.05))
label(989,368,'Зазор снизу',23,ink,True);label(989,406,'0,43 мм',30,ink,True)
leader(970,400,*xy(5.23,3.885))
line([(166,570),(1193,570)],'B7C7CF',3)
label(612,603,'Продольный паз',20,grey,False,True)
color('F1F5F7');g.rectangle(0,630,1320,105);g.fill()
label(46,671,'Проверь обе оранжевые кромки на входе и по всей длине канала.',24,ink,True)
label(46,707,'В этом сечении виден паз. Обе стороны A соединены у его торцов.',22,grey)
surf.write_to_png(str(src/'section_ab.png'))
