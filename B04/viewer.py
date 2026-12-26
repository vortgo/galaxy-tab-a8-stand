"""Generate the self-contained comparison viewer using the B03 dial and camera controls."""
from pathlib import Path
p=Path(__file__).parent
s=(p.parent/'B03/page.html').read_text().replace('B03','B04')
def splice(start,finish,block):
    global s
    s=s[:s.index(start)]+block+s[s.index(finish,s.index(start)):]
s=s.replace('B04 · Механическая стойка','B04 · Выбор основания')
s=s.replace('<button class="camera on">Сбоку</button>', '<button class="camera">Сбоку</button><button class="camera on">Основание</button><button class="camera">Сверху</button>')
s=s.replace('<button class="camera">Стойка</button>','<button class="camera">Сзади</button>')
s=s.replace('</style>', '''
#plates{margin:10px 0 12px}
#plates button{padding:10px 5px;font-size:14px}
#stats{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin:12px 0 8px}
#stats div{padding:9px 10px;background:#eeefea;border-radius:9px}
#stats span{display:block;font-size:12px;font-weight:550;color:#505456}
#stats output{font-size:20px;letter-spacing:-.4px}
#stats output.warn{color:#ac4317}#stats output.good{color:#176553}
#massNote{font-size:13px;min-height:37px;color:#444d52}
#massVal{font-size:18px}
#dims{font-size:15px;margin-bottom:12px;line-height:1.55;min-height:47px}
#info{min-height:37px;font-size:13px}
#massReset{color:#a24519;padding:0;background:none;text-decoration:underline;text-underline-offset:2px;margin:0 6px;font-size:12px;}
.stageButtons button{padding:9px 12px} .stageButtons{left:1%;right:1%}
aside{padding:18px 24px;gap:10px}
.controls{padding:10px 0;gap:9px}
.adjust{grid-template-columns:68px 1fr;gap:15px}
.spin{height:66px;width:66px}.dial{height:60px;width:60px}
h1{font-size:25px}
@media(max-width:1050px){.stageButtons nav{display:grid;grid-template-columns:1fr 1fr 1fr}.stageButtons{bottom:4%}.stageButtons button{font-size:13px;padding:7px}footer{display:none}}
@media(max-width:780px){article{height:51dvh;min-height:415px}aside{padding:18px 22px;gap:12px}#dims{min-height:0}}
</style>''')
splice('<section><div class="start">','<div class="controls">','''<section><div class="start">B04　/　СТОЙКА 8° НАЗАД</div><h1>Форма основания</h1>
<nav id="plates"><button>B03</button><button class="on">Компакт</button><button>Полозья</button></nav>
<p id="dims"></p>
<div class="row"><label for="mass">Масса плиты</label><output id="massVal"></output></div>
<input id="mass" type="range" min="130" max="385" value="350" step="5">
<span class="ends"><span>130 г</span><button id="massReset">Вернуть расчётную массу</button><span id="maxMass"></span></span>
<div id="stats">
<div><span>Боковой толчок*</span><output id="push"></output></div>
<div><span>Нажатие на экран</span><output id="press"></output></div>
</div>
<p id="massNote">100% — порог опрокидывания B03 с плитой 180 г. Минимальное отношение за 245 позиций.</p>
</section>
''')
s=s.replace('Боковой толчок*','Горизонтальная сила').replace('Наклон ноги и место крепления выбираются до печати. Механика ещё не испытана под нагрузкой.', 'Статическая модель без скольжения. В расчёте для B03 планшет и всё над плитой весят 850 г. Реальные массы и устойчивость предстоит проверить.')
s=s.replace('let yaw=-Math.PI/2,pitch=0,zoom=1,view=3,mode=0,lean=8,offset=18;', 'let yaw=-.44,pitch=.87,zoom=1,view=4,mode=0,lean=8,offset=18;')
splice('const presets=', 'function sync(){','''
const presets=['full','mini','open'];
const cfg=/*cfg*/{},stats=/*stats*/{};
let selected='mini';
function choose(i){
 selected=presets[i];const d=cfg[selected];
 $('mass').max=Object.keys(stats[selected].sweep).at(-1);
 $('mass').value=d.base_g;
 sync();
}
function syncMount(){
 const c=cfg[selected],val=+$('mass').value;
 [...$('plates').children].forEach((el,i)=>{el.classList.toggle('on',presets[i]==selected);el.setAttribute('aria-pressed',presets[i]==selected)});
 const captions={full:'Исходная плита со скруглёнными углами.',mini:'На 19% меньше места на столе. Плита на 4 мм толще.',open:'Проём 86 мм. Габариты как у B03.'};
 $('dims').innerHTML='<b>'+c.width+' × '+c.depth+' × '+c.height+' мм</b> · '+captions[selected];
 $('massVal').textContent=val+' г';$('maxMass').textContent=$('mass').max+' г';
 const a=stats[selected].sweep[val];
 for(let i=0;i<2;i++){
   const el=$(i?'press':'push');el.textContent=(a[i]).toFixed(1).replace('.',',')+'%';
   el.className=a[i]<100?'warn':'good';
 }
}
''')
splice(" $('info').textContent=view==2?",' draw();',""" $('info').textContent=view>=4?'Чтобы увидеть всю стойку, выбери «Сзади» или «Спереди».':view==2?'Вид без ближней стенки и ручек. Нижняя шестерня ведёт каретку, верхняя задаёт наклон.':'Для смены ориентации подними ось до 172 мм. В демонстрации это сделано автоматически.';
""")
s=s.replace('const gears=view==2,s=', 'const gears=view==2,close=view>=4,s=close?Math.min(w,h)*zoom/(view==4?169:132):')
s=s.replace('center=gears?', 'center=close?[0,-14,view==4?36:0]:gears?')
s=s.replace("if((o.tablet", """if(o.group=='base'&&!o.name.startsWith(selected))continue;
    if((view===4&&!['base','fixed'].includes(o.group))||(view===5&&o.group!=='base'))continue;
    if((o.tablet""")
s=s.replace("if(!gears&&Math.sin", "if(!close&&!gears&&Math.sin")
splice(" [...$('lean').children]"," function camera(i)", """ [...$('plates').children].forEach((el,i)=>el.onclick=()=>choose(i));
 $('mass').oninput=syncMount;$('massReset').onclick=()=>choose(presets.indexOf(selected));
 const stages=[[-2.35,.41],[-.50,.34],[-1.76,.115],[-Math.PI/2,0],[-.44,.87],[0,Math.PI/2]];
""")
s=s.replace('if(playing){settle();return}', 'if(view>=4)camera(0);if(playing){settle();return}')
s=s.replace('lean=8;offset=18;camera(3)','choose(1);camera(4)')
s=s.replace('window.onresize=draw;sync();', 'window.onresize=draw;choose(1);')
s=s.replace('Мышь — обзор　·　Колесо — масштаб　·　Ручки можно тянуть','Перетащи для обзора　·　Колесо мыши для масштаба')
s=s.replace('class="camera">Сзади','class="camera">Сзади')
s=s.replace("$('mode').children].forEach((e,i)=>e.onclick=()=>{","$('mode').children].forEach((e,i)=>e.onclick=()=>{\n  if(view>=4)camera(0);")
s=s.replace("if(playing)settle();\n  state[id]", "if(view>=4)camera(0);\n  if(playing)settle();\n  state[id]").replace("if(playing)settle();\n  clearTimeout", "if(view>=4)camera(0);\n  if(playing)settle();\n  clearTimeout")
s=s.replace("$('show').onchange=draw;", "$('show').onchange=()=>{if(view>=4)camera(0);else draw()};")
(p/'page.html').write_text(s)
for key,f in [('cfg','bases'),('stats','stability'),('parts','geometry')]:
    s=s.replace('/*'+key+'*/'+('[]' if key=='parts' else '{}'),(p/(f+'.json')).read_text())
(p/'B04.html').write_text(s)
