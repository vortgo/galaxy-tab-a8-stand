"""Generate a portable comparison. Both variants use the exact sampled meshes."""
from pathlib import Path
import json
root=Path(__file__).parent.resolve()
read=lambda f:json.loads(f.read_text())
orig={r[0]:r for r in read(root.parent/'B05/geometry.json')}
current=read(root/'geometry.json')
models=[]
for row in current:
    v=orig.pop(row[0],None)
    if v==row:models.append([*row,2])
    else:
        if v:models.append([*v,0])
        models.append([*row,1])
models.extend([*row,0] for row in orig.values())
s=(root.parent/'B05/page.html').read_text()
def sub(a,b,r):
    global s
    s=s[:s.index(a)]+r+s[s.index(b,s.index(a)):]
def put(a,b):
    global s
    assert a in s,a
    s=s.replace(a,b)
put('<title>B05 · Крепление','<title>B06 · Поворотный узел')
put('<b>B05</b>', '<b id="version">B06</b>')
put('window.onresize=draw;camera(4);','window.onresize=draw;camera(5);')
put('Крепление</button>','В сборе</button><button class="camera">В разборе</button>')
put('Крепление планшета','Поворот и наклон')
put('B04 · исходное','B05 · ось')
put('B05 · компакт','B06 · байонет')
put('Поворотный диск','До оси наклона')
put('Глубина от спинки вертикального планшета до заднего края подвижного узла.', 'Оба размера отсчитаны от спинки планшета при вертикальном экране.')
put('Концепт для PLA. Плита и высота одинаковы в обоих вариантах. Прочность захватов и работа стопоров требуют проверки на печатных деталях.', 'Концепт для PLA. Основание 136 × 148 мм. У B06 стойка на 13 мм ближе к передней кромке. Люфт и прочность ещё не измерены.')
put('<div class="controls">','''<section id="explore">
  <div class="row"><label for="sep">Детали поворота</label><output id="outSep"></output></div>
  <input id="sep" type="range" min="0" max="100" step="1" value="92">
  <span class="ends"><span>В сборе</span><span>Разнести детали</span></span>
  <nav id="look"><button>Со стороны экрана</button><button class="on">Сзади</button></nav>
  <p id="method"></p>
</section>
<div class="controls">''')
put('</style>','''
#explore {display:none;padding:17px 0;border-block:1px solid #dddcd6}
#look{margin:16px 0 12px}#look button{font-size:13px}
#method{font-size:14px;line-height:1.5}
@media(min-width:781px) and (max-height:900px){
  .explode aside{padding:16px 22px;gap:10px}
  .explode #explore{padding:12px 0}
  .explode #look{margin:12px 0 8px}
  .explode #stats{margin:9px 0}
  .explode #info{min-height:0}
}
.explode #explore{display:block}.explode .controls,.explode aside>label{display:none}
#view button:last-child:not(.on){color:#a4491b;background:#ffded08c}
.stageButtons button{padding-inline:11px}
#view{flex-wrap:wrap;justify-content:center}
aside{justify-content:safe center}
@media(min-width:781px) and (max-width:1060px){#view button{padding:7px 8px;font-size:12px}.stageButtons{bottom:4%}footer{display:none}}
@media(max-width:620px){.stageButtons button{padding:7px 8px}article{min-height:max(51dvh,365px)}}
</style>''')
put('let frame=0,','let spread=.92,backview=true;\nlet frame=0,')
sub(" if(g.startsWith('lift'))","function position(", """ if(g.startsWith('lift'))return [g.endsWith('Knob')?pH:0,28-R,H-42,-(H-120)/R,0];
 if(g.startsWith('drive'))return [g.endsWith('Knob')?pT:0,D,H,3*t,0];
 const [x,y,z,roll]=mount(g);
 return [x,-z*Math.cos(t)+y*Math.sin(t),H+z*Math.sin(t)+y*Math.cos(t),Math.PI/2-t,roll];
}
function mount(g){
 const pin=g=='key',k=pin?state.K:0;
 const turn=variant&&pin?Math.max(0,60-10*k)*rad:0;
 // Rotate the B06 plunger around its own axis, 24 mm above the hub centre.
 const tx=24*Math.sin(turn),ty=24*(1-Math.cos(turn));
 const travel=3.4*clamp((k-6)/11,0,1);
 return [tx,variant?ty:k,variant?38-travel:54,g=='screen'?-state.Q*rad:turn];
}
function exploded(o){
 const [x,y,z,roll]=mount(o.group);
 const shift=spread*({'09':-53, 'fork':19,'keeper':19,'08':variant?55:19,'10':57}[o.name]||0);
 return [x-(o.name=='keeper'?36*spread:0),shift+(variant?38:54)-z,y+(!variant&&o.name=='08'?32*spread:0),Math.PI/2,roll];
}
""")
put('b=offset){','b=offset+(variant?13:0)){')
sub(" $('dims').textContent=","function sync(){",""" $('version').textContent=variant?'B06':'B05';
 $('dims').textContent=variant?'Три выступа держат диск в кольце Ø 79 мм. Короткие опоры шарнира встроены в кольцо.':'Диск Ø 74 мм вращается на сквозной оси. Отдельная скоба задаёт ориентацию планшета.';
 $('depth').textContent=variant?'96,5 мм':'112,5 мм';$('disk').textContent=variant?'38 мм':'54 мм';
 $('method').textContent=variant?'Оранжевый диск поворачивается на 90°. Штифт скользит по дуговому пазу и фиксирует диск в крайних положениях. Маленький поперечный палец удерживает штифт в корпусе.':'Ось проходит сквозь два диска. Для поворота нужно вынуть верхнюю скобу и после поворота вернуть её на место.';
 $('outSep').textContent=Math.round(spread*100)+'%';
 $('demo').textContent=playing?'Остановить':view===5?'Показать поворот':'Показать ход';
}
""")
put('(variant?1:-1)*(H-120)','(H-120)')
put("id=='H'?(variant?-R:R)","id=='H'?-R")
put("$('info').textContent=view==2?", """$('info').textContent=view===5?(variant?'Поверни штифт на 60°, оттяни на 3,4 мм, поверни экран на 90° и запри штифт. Разнесение деталей условное.':'Разнесение деталей условное. Нажми «Показать поворот», чтобы увидеть движение скобы и диска.'):view==2?""")
put('const gears=view==2,close=view===4,s=close?','const cut=view===5,gears=view==2,close=view===4,s=cut?Math.min(w/104,h/103)*zoom:close?')
put('center=close?[10,pose("slide")[1]+4,state.H-12]:gears?[12,pose("slide")[1]+(variant?18:28),state.H-25]', 'center=cut?[0,18,3]:close?[10,pose("slide")[1]+(variant?14:4),state.H-12]:gears?[12,pose("slide")[1]+18,state.H-25]')
put('const [x,y,z,theta,turn]=pose(o.group);', """if(cut&&!['fork','09','08','10','keeper'].includes(o.name))continue;
    const [x,y,z,theta,turn]=cut?exploded(o):pose(o.group);""")
put('if(!gears&&Math.sin','if(!gears&&!cut&&Math.sin')
put('[-1.85,.12]];', '[-1.85,.12],[-2.28,.32]];')
put("function camera(i){canvas.parentElement.classList.toggle('detail',i===2||i===4);", """function camera(i){
    document.body.classList.toggle('explode',i===5);
    canvas.parentElement.classList.toggle('detail',i===2||i===4||i===5);
    stages[5]=backview?[-2.28,.32]:[-.92,.26];
    """)
put(' function stop(){',""" $('sep').oninput=e=>{spread=e.target.value/100;sync()};
 [...$('look').children].forEach((el,i)=>el.onclick=()=>{
  backview=!!i;[...$('look').children].forEach((q,j)=>q.classList.toggle('on',i===j));camera(5);
 });
 function stop(){""")
put("function turn(to){return [['K',17,200],['Q',to,780],['K',0,200]]}","""function turn(to){return [['K',17,750],['Q',to,1300],['K',0,750]]}""")
put("if(playing){settle();return}\n  const prep=", """if(playing){settle();return}
  if(view===5){animate([...(state.H<172?wind('H',172,380):[]),...turn(mode?0:90)],true);return}
  const prep=""")
put("$('show').checked=true;variant=1;camera(4)", """$('show').checked=true;variant=1;spread=.92;$('sep').value=92;backview=true;
 [...$('look').children].forEach((q,j)=>q.classList.toggle('on',j===1));camera(4)""")
put('Мышь — обзор　·　Колесо — масштаб　·　Ручки можно тянуть','Мышь — обзор　·　Колесо — масштаб')
(root/'page.html').write_text(s)
(root/'B06.html').write_text(s.replace('/*parts*/[]',json.dumps(models)))
