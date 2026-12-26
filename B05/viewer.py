"""Portable B04/B05 comparison, linked viewpoint and independent rack kinematics."""
from pathlib import Path
import json
root=Path(__file__).parent.resolve()
read=lambda f:json.loads(f.read_text())
orig={r[0]:r for r in read(root.parent/'B04/geometry.json')}
current=read(root/'geometry.json')
models=[]
for row in current:
    if orig[row[0]]==row:models.append([*row,2])
    else:models.extend(([*orig[row[0]],0],[*row,1]))
s=(root.parent/'B03/page.html').read_text().replace('B03','B05')
def sub(a,b,r):
    global s
    s=s[:s.index(a)]+r+s[s.index(b,s.index(a)):]
s=s.replace('B05 · Механическая стойка','B05 · Крепление')
s=s.replace('<button class="camera on">Сбоку</button>', '<button class="camera">Сбоку</button><button class="camera on">Крепление</button>')
s=s.replace('>Стойка</button>','>Сзади</button>')
s=s.replace('</style>', '''
#plates{margin:12px 0}#dims{font-size:14px;line-height:1.55;min-height:44px}
#stats{display:grid;grid-template-columns:1fr 1fr;gap:6px;margin:12px 0}
#stats div{padding:10px 12px;background:#eeefea;border-radius:9px}
#stats span{display:block;font-size:12px;font-weight:500;color:#505456}
#stats output{font-size:22px;font-weight:650;letter-spacing:-.4px}
aside{padding:22px 26px;gap:12px}.controls{gap:11px;padding:12px 0}#info{min-height:50px}
.stageButtons{left:1%;right:1%}.stageButtons button{padding:9px 13px}
@media(max-width:980px){.stageButtons button{font-size:12px;padding:8px}.stageButtons nav{flex-wrap:wrap;justify-content:center}footer{display:none}.stageButtons{bottom:3.5%}}
@media(max-width:520px){.stageButtons nav{gap:0}.stageButtons button{padding:8px 6px;font-size:11px}aside{padding:18px}}
</style>''')
sub('<section><div class="start">','<div class="controls">','''<section><div class="start">SM-X205　/　СТОЙКА 8° НАЗАД</div><h1>Крепление планшета</h1>
<nav id="plates"><button>B04 · исходное</button><button class="on">B05 · компакт</button></nav>
<p id="dims"></p>
<div id="stats">
<div><span>Глубина при 0°</span><output id="depth"></output></div>
<div><span>Поворотный диск</span><output id="disk"></output></div>
</div><small>Глубина от спинки вертикального планшета до заднего края подвижного узла.</small>
</section>
''')
s=s.replace('Наклон ноги и место крепления выбираются до печати. Механика ещё не испытана под нагрузкой.', 'Концепт для PLA. Плита и высота одинаковы в обоих вариантах. Прочность захватов и работа стопоров требуют проверки на печатных деталях.')
s=s.replace('let yaw=-Math.PI/2,pitch=0,zoom=1,view=3,mode=0,lean=8,offset=18;', 'let yaw=-1.85,pitch=.12,zoom=1,view=4,mode=0,lean=8,offset=18,variant=1;')
s=s.replace('T:10,H:160,Q:0','T:0,H:160,Q:0')
s=s.replace('B,H-34,(H-120)/R','variant?28-R:B,H-(variant?42:34),(variant?-1:1)*(H-120)/R')
s=s.replace('return [0,-57*Math.cos(t)+k*Math.sin(t),H+57*Math.sin(t)', 'const L=variant?54:57;return [0,-L*Math.cos(t)+k*Math.sin(t),H+L*Math.sin(t)')
s=s.replace('(-(H-120)*4.5)','((variant?1:-1)*(H-120)*4.5)')
sub('const presets=', 'function sync(){','''
function choose(i){variant=i;sync()}
function syncMount(){
 [...$('plates').children].forEach((el,i)=>{el.classList.toggle('on',i===variant);el.setAttribute('aria-pressed',i===variant)});
 $('dims').textContent=variant?'Шестерня подъёма под шарниром. Короче захваты и вилка, меньше диск.':'Шестерня подъёма за стойкой. Обе ручки выступают за край направляющей.';
 $('depth').textContent=variant?'112,5 мм':'133,4 мм';$('disk').textContent=variant?'Ø 74 мм':'Ø 88 мм';
}
''')
s=s.replace("const [name,group,hide,color,encoded] of data","const [name,group,hide,color,encoded,version] of data").replace("obj.push({name,group,hide,color,buf","obj.push({name,group,hide,version,color,buf")
s=s.replace("if((o.tablet", "if(o.version!=2&&o.version!=variant)continue;\n    if((o.tablet")
s=s.replace('const gears=view==2,s=', 'const gears=view==2,close=view===4,s=close?Math.min(w,h)*zoom/112:')
s=s.replace('center=gears?[12,pose("slide")[1]+28,state.H-25]', 'center=close?[10,pose("slide")[1]+4,state.H-12]:gears?[12,pose("slide")[1]+(variant?18:28),state.H-25]')
s=s.replace("if(!gears&&Math.sin", "if(!gears&&Math.sin")
sub(" [...$('lean').children]"," function camera(i)", """ [...$('plates').children].forEach((el,i)=>el.onclick=()=>choose(i));
 const stages=[[-2.65,.23],[-.50,.28],[-1.76,.115],[-Math.PI/2,0],[-1.85,.12]];
""")
s=s.replace("canvas.parentElement.classList.toggle('detail',i===2)", "canvas.parentElement.classList.toggle('detail',i===2||i===4)")
s=s.replace('lean=8;offset=18;camera(3)','variant=1;camera(4)')
s=s.replace('window.onresize=draw;sync();', 'window.onresize=draw;camera(4);')
s=s.replace('Мышь — обзор　·　Колесо — масштаб　·　Потяни ручку вверх или вниз','Мышь — обзор　·　Колесо — масштаб')
s=s.replace("spinning=true;state['p'+id]=3.2;sync();","spinning=true;state['p'+id]=3.2;sync();")
s=s.replace('*(id==\'H\'?R:60/Math.PI);last=theta;', "*(id=='H'?(variant?-R:R):60/Math.PI);last=theta;")
s=s.replace('1100),...turn(90)', '1100),...turn(90)')
s=s.replace('Вид без ближней стенки и ручек. Нижняя шестерня катится по рейке. Верхняя поворачивает сектор, связанный с экраном.', 'Ближняя стенка и ручки скрыты. Меняй высоту и наклон, чтобы увидеть движение шестерён.')
s=s.replace("view==2?'Вид", "view==2?'Вид")
s=s.replace("model.x","model.x")
(root/'page.html').write_text(s)
(root/'B05.html').write_text(s.replace('/*parts*/[]',json.dumps(models)))
