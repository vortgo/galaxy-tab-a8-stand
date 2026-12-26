const $=id=>document.getElementById(id), T=THREE;
const box=$('world'),canvas=box.querySelector('canvas'),scene=new T.Scene();
const cam=new T.OrthographicCamera(-1,1,1,-1,.1,900);
cam.up.set(0,0,1);
const render=new T.WebGLRenderer({canvas,alpha:true,antialias:true});
render.setPixelRatio(Math.min(window.devicePixelRatio || 1,2));
const orbit=new T.OrbitControls(cam,canvas); orbit.minZoom=.42; orbit.maxZoom=7;
scene.add(cam,new T.HemisphereLight(0xfffefa,0xc0d3e2,.55));
for (const [x,y,z,p] of [[-2,4,3,.78],[4,2,1,.30],[1,1,-4,.56]]) {
 const l=new T.DirectionalLight(0xffffff,p);l.position.set(x,y,z);cam.add(l,l.target)
}
function decode(s){return Uint8Array.from(atob(s),x=>x.charCodeAt(0)).buffer}
const meshes={};
for(const [id,[v,f]] of Object.entries(data)){
 const raw=new T.BufferGeometry();
 raw.setAttribute('position',new T.BufferAttribute(Float32Array.from(new Int32Array(decode(v)),x=>x*.001),3));
 raw.setIndex(new T.BufferAttribute(new Uint16Array(decode(f)),1));
 const g=raw.toNonIndexed();g.computeVertexNormals();
 const color={'05S2':0xee3924,'02':0x283e51,'05':0x526a7c,'14':0xbe3025,'13':0x2d3e4a}[id] || 0x879aab;
 const m=new T.Mesh(g,new T.MeshPhongMaterial({color,specular:0x15181c,shininess:22,polygonOffset:true,polygonOffsetFactor:1,polygonOffsetUnits:1}));
 m.add(new T.LineSegments(new T.EdgesGeometry(g,32),new T.LineBasicMaterial({color:id==='05S2'?0x681b10:0x122431,transparent:true,opacity:.32})));
 meshes[id]=m;scene.add(m);
}
const well=new T.Mesh(new T.BoxGeometry(9,1.9,.05),new T.MeshBasicMaterial({color:0xffd66c}));
well.position.set(0,42.5,6.97);meshes['05S2'].add(well);
for(const [k,id] of Object.entries({rail:'02',wall:'05',pin:'09',lower:'07',shoe:'05S2'})) $(k).setAttribute('d',data[id][2]);
let mode=0,phase=1,h=0,showLabels=true,w=1,H=1,run=0;
const clamp=t=>Math.max(0,Math.min(1,t));
function label(pt,TITLE,u,v) {
 const p=pt.clone().project(cam);
 const x=(p.x+1)*w/2,y=(1-p.y)*H/2;
 const cx=Math.min(w-52,Math.max(52,w*u)),cy=H*v;
 $('tags').innerHTML='<svg><path d="M'+x+' '+y+' L'+cx+' '+cy+'" fill="none" stroke="#fff" stroke-width="3"/><path d="M'+x+' '+y+' L'+cx+' '+cy+'" fill="none" stroke="#8f3828" stroke-width="1.25"/><circle cx="'+x+'" cy="'+y+'" r="4" fill="white" stroke="#b33420" stroke-width="1.5"/></svg><div class="label r" style="left:'+cx+'px;top:'+cy+'px">'+TITLE+'</div>';
}
function draw(){
 render.render(scene,cam);$('tags').innerHTML='';
 if(!showLabels) return;
 if(mode===1) label(new T.Vector3(0,36.63,-15),'Шлифовать здесь',w<480?.22:.27,.72);
 else if(mode===2)label(well.position,'Место для клея',.72,.38);
 else if(phase===1)label(new T.Vector3(3,42.2,9.6),'Полка 5 мм',.81,.28);
}
function size(){
 w=box.clientWidth;H=box.clientHeight;
 const span=mode===0?Math.max(95/w,123/(H-35)):mode===1?Math.max(47/w,47.5/(H-132)):Math.max(38/w,35/H);
 cam.left=-span*w/2;cam.right=span*w/2;cam.top=span*H/2;cam.bottom=-span*H/2;
 cam.updateProjectionMatrix();render.setSize(w,H,false);draw();
}
function reset(){
 const [center,dir]=[[[0,36,3],[1,.7,.5]],[[0,40,-12.7],[1,-.72,.45]],[[0,41,2],[.52,.68,-1]]][mode];
 orbit.target.set(...center);cam.position.set(...dir).normalize().multiplyScalar(260).add(orbit.target);
 cam.zoom=1;showLabels=true;orbit.update();size();
}
function update(){
 const y=13*(1-clamp(phase/.20)),z=42.8*(1-clamp((phase-.20)/.58));
 const rise=clamp((phase-.78)/.22);
 const delta=phase<1?36*(rise-1):h;
 meshes['05S2'].position.set(0,y,z);meshes['02'].position.z=-delta;
 $('progress').value=phase*1000;$('limit').textContent=h?'Назад ↓':'Упор ↑';
 $('status').textContent=h?'Контакт · 173,2 мм':'Высота '+Math.round(160+delta)+' мм';
 const s=2.9+1.45*rise;
 $('crop').firstElementChild.setAttribute('x',61+31*(1-rise));
 $('plane').setAttribute('transform','translate('+(53*(1-rise))+' '+(184-69*rise)+') scale('+s+' '+(-s)+')');
 $('rail').setAttribute('transform','translate(0 '+(-delta)+')');
 $('shoe').setAttribute('transform','translate('+y+' '+z+')');
 const cy=115-4.35*(22.8-h);
 $('step').setAttribute('d','M164 '+cy+' L231 26 H252');
 $('point').setAttribute('cx',164);$('point').setAttribute('cy',cy);
 $('stepText').textContent=h?'Касание с полкой':'Ограничивает подъём';
 $('installed').style.visibility=phase===1?'visible':'hidden';
 $('motion').style.visibility=phase===1?'hidden':'visible';
 $('motionLine').textContent=phase<.2?'Подведи сзади':phase<.78?'Опусти в щель':'Проверь ход';
 $('motionSub').textContent=phase<.2?'Ниже ступеньки':phase<.78?'До опоры на край':'Без планшета';
 $('direction').setAttribute('d',phase<.2?'M337 109 h-70 m5 -5 l-5 5 l5 5':phase<.78?'M265 99 v98 m-5 -5 l5 5 l5 -5':'M265 197 v-98 m-5 5 l5 -5 l5 5');
 $('caption').textContent=mode===1?'Вращай модель мышью или пальцем':mode===2?'Вид снизу · Жёлтым отмечена зона склейки':phase<.2?'Заведи под ступеньку на высоте 124 мм':phase<.78?'Опусти до опоры на край каретки':phase<1?'Проверь ход без нагрузки':h?'Касание в модели · Не дожимай ручкой':'Вид сзади · Вращай мышью или пальцем';
 draw();
}
function stop(){cancelAnimationFrame(run);run=0;$('play').textContent='▶　Как вставить'}
function switchMode(i){
 stop();mode=i;h=0;phase=1;
 for(const el of document.querySelectorAll('nav button')){
  const on=+el.dataset.mode===mode;el.classList.toggle('sel',on);el.setAttribute('aria-pressed',String(on))
 }
 for(const [id,m] of Object.entries(meshes))m.visible=mode===0||id==='05S2';
 well.visible=mode===2;reset();update()
}
for(const button of document.querySelectorAll('nav button')) button.onclick=()=>switchMode(+button.dataset.mode);
$('reset').onclick=reset;
$('limit').onclick=()=>{if(mode)switchMode(0);stop();phase=1;h=h?0:13.2;update()};
$('progress').oninput=e=>{const p=+e.target.value/1000;if(mode)switchMode(0);stop();h=0;phase=p;update()};
$('play').onclick=()=>{
 if(run){stop();return}
 if(mode)switchMode(0);h=0;if(phase===1)phase=0;reset();
 const t0=performance.now()-phase*6100;
 function step(ts){
  phase=clamp((ts-t0)/6100);update();if(phase===1)stop();else run=requestAnimationFrame(step);
 }
 $('play').textContent='Ⅱ　Пауза';run=requestAnimationFrame(step);
};
orbit.addEventListener('change',draw);orbit.addEventListener('start',()=>{showLabels=false;draw()});
new ResizeObserver(size).observe(box);switchMode(1);window.ready=true;
