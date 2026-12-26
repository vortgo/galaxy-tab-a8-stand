"""Generate assembly diagrams from the STL cross sections in the printable archive."""
import trimesh as tm
import numpy as np
from pathlib import Path
from math import pi
root=Path(__file__).parent.resolve()
folder=root/'sample'
doc='''<!doctype html><meta charset="utf-8"><style>
* {box-sizing:border-box}body{margin:0;color:#242b33;background:#f8f7f3;font:20px/1.35 system-ui}
main{width:100%;height:100vh;display:flex}
article{width:50%;position:relative;text-align:center;display:grid;grid-template-rows:1fr 92px;align-items:center}
article+article{border-left:2px solid #d5d3d0}
svg{display:block;width:100%;height:100%}b{font-size:26px;display:block;margin:0 0 4px;letter-spacing:-.7px}article:last-child b{color:#bc4f17}
p{margin:0;padding:14px 0 20px;font-size:18px;color:#545a5d;background:#eeede9}
</style><main>'''
def cross(name,h,fill,stroke):
    m=tm.load_mesh(folder/(name+'.stl'))
    edges=tm.intersections.mesh_plane(m,[0,0,1],[0,0,h])
    adj={}
    for i,j in np.round(edges,6):
        i,j=tuple(i),tuple(j)
        if i==j:continue
        adj.setdefault(i,[]).append(j);adj.setdefault(j,[]).append(i)
    lines=[]
    while adj:
        i=next(iter(adj)); points=[i]
        while True:
            choices=adj.pop(i)
            options=[v for v in choices if v in adj]
            if not options:break
            i=options[0];points.append(i)
        lines.append(points)
    d=''.join('M'+'L'.join('%.3f %.3f'%(x,y) for x,y,z in line)+'Z' for line in lines)
    return '<path fill-rule="evenodd" d="'+d+'" stroke-width=".08" stroke="'+stroke+'" fill="'+fill+'"/>'
def component(n,color,params):
    return '<g transform="'+params+'">'+cross(n,3,'#fcedbb','#272828')+cross(n,4.2,color,'#232a31')+'</g>'
for angle,title,desc in [(0,'Начало хода','Совмести две риски напротив друг друга'),(30,'Конец хода','Рычаг поднят на 30°, шестерня прошла 90°')]:
    doc+='<article><svg viewBox="-31 -23 77 44"><g transform="scale(1 -1)">'
    doc+=cross('base_1',2,'#b1b8ba','#73797c')
    doc+=component('sector','#38404a',f'rotate({-angle})')
    doc+=component('pinion_12','#f57b32',f'translate({96/pi},0) rotate({3*angle})')
    doc+=cross('base_1',7,'#8e949a','#3e454c')
    doc+='</g></svg><p><b>'+title+'</b>'+desc+'</p></article>'
(root/'sample-view.html').write_text(doc+'</main>')
