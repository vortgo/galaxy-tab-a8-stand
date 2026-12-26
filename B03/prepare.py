"""Generate the B03 viewer using the B02 controls."""
from pathlib import Path
p=Path(__file__).parent
s=(p.parent/'B02'/'page.html').read_text()
s=s.replace('B02','B03').replace('КОНЦЕПТ　/　02','КОНЦЕПТ　/　03')
s=s.replace('let yaw=-2.22,pitch=.24,zoom=1,view=0,mode=0;', 'let yaw=-Math.PI/2,pitch=0,zoom=1,view=3,mode=0,lean=8,offset=18;')
s=s.replace('T:10,H:172,Q:0','T:10,H:160,Q:0')
s=s.replace('function pose(g){','function original(g){')
i=s.index('function sync(){')
s=s[:i]+"""
function position(a=lean,b=offset){
 const t=a*rad,c=Math.cos(t),s=Math.sin(t);
 return {c,s,t,y:130*Math.tan(t)-39.5*(1/c-1)-b};
}
function pose(g){
 const {t,s,c,y:move}=position();
 if(g=='base')return [0,0,0,0,0];
 if(g=='collar')return [0,-offset,0,0,0];
 const [x,y,z,theta,roll]=original(g);
 if(['key','head','screen'].includes(g))
    return [x,y+move+(state.H-160)*s,z+(state.H-160)*(c-1),theta,roll];
 return [x,move+y*c+(z-160)*s,160-y*s+(z-160)*c,theta-t,roll];
}
const presets=[[0,0],[5,11],[8,18]];
function choose(i){
 [lean,offset]=presets[i];sync();
}
function syncMount(){
 $('offset').value=offset;$('mountVal').textContent=offset+' мм';
 [...$('lean').children].forEach((el,i)=>{el.classList.toggle('on',presets[i][0]==lean);el.setAttribute('aria-pressed',presets[i][0]==lean)});
 const m=position(),travel=80*m.s;
 $('travel').textContent=lean?'При подъёме на весь ход экран отходит назад на '+travel.toFixed(1).replace('.',',')+' мм.':'При подъёме экран движется вертикально.';
 $('baseline').textContent='До центра основания '+(53.5-offset).toFixed(1).replace('.',',')+' мм';
}
"""+s[i:]
s=s.replace('function sync(){','function sync(){\n syncMount();')
s=s.replace('center=gears?[12,28,state.H-25]:[0,-10,149]', 'center=gears?[12,pose("slide")[1]+28,state.H-25]:[0,-10,view===3?137:149]')
s=s.replace('s=Math.min(w,h)*zoom/(gears?94:258)', 's=(gears?Math.min(w,h)/94:view===3?Math.min(w/165,h/235):Math.min(w,h)/258)*zoom')
s=s.replace('const stages=', '''[...$('lean').children].forEach((el,i)=>el.onclick=()=>choose(i));
 $('offset').oninput=e=>{offset=+e.target.value;sync()};
 const stages=''')
s=s.replace("$('show').checked=true;camera(0)", "$('show').checked=true;lean=8;offset=18;camera(3)")
s=s.replace('class="camera on">Стойка','class="camera">Стойка').replace('class="camera">Сбоку','class="camera on">Сбоку')
i=s.index('<section><div class="start">')
j=s.index('<div class="controls">',i)
s=s[:i]+'''<section><div class="start">B03　/　ГЕОМЕТРИЯ СТОЙКИ</div><h1>Наклон назад</h1>
<nav id="lean"><button>0°</button><button>5°</button><button class="on">8°</button></nav>
<div class="row"><label for="offset">Сдвиг к центру</label><output id="mountVal"></output></div>
<input id="offset" type="range" min="0" max="26" value="18" step="1">
<span class="ends"><span>0</span><span id="baseline"></span><span>26 мм</span></span>
<p id="travel"></p>
</section>
''' +s[j:]
s=s.replace('for="T">Наклон','for="T">Экран').replace('value="172"','value="160"')
s=s.replace('Модель движения. Прочность и удержание нагрузки на печатных деталях ещё не проверены.', 'Наклон ноги и место крепления выбираются до печати. Механика ещё не испытана под нагрузкой.')
s=s.replace('Обзор мышью  ·  Масштаб колесом  ·  Потяни ручку вверх или вниз','Мышь — обзор　·　Колесо — масштаб　·　Ручки можно тянуть')
s=s.replace('</style>', '''
#lean {margin:14px 0 16px}
#lean button{font-weight:640;font-size:16px}
#travel{font-size:13px;margin-top:12px;min-height:37px;color:#53585a}
#mountVal{font-size:19px}
#info{min-height:58px}
aside{padding:26px 28px;gap:16px}
.controls{gap:15px;padding:15px 0}
h1{font-size:26px}
@media(min-width:781px) and (max-height:900px){
 aside{gap:12px;padding:20px 26px}.controls{gap:13px;padding:13px 0}
 #lean{margin:10px 0}#travel{margin-top:9px}
 .spin{width:70px;height:70px}.dial{width:64px;height:64px}
 .adjust{grid-template-columns:70px 1fr;gap:16px}
 h1{font-size:24px}button{padding:9px 5px}
}
@media(min-width:781px){article{height:100dvh;position:sticky;top:0}}
@media(max-width:780px){aside{gap:14px;padding:20px 24px}#lean{margin-top:9px}#travel{min-height:0}}
</style>''')
(p/'page.html').write_text(s)
