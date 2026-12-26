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
 const color={'05B1':0xffbe15,'05S2':0xee3924,'02':0x283e51,'05':0x526a7c,'14':0xbe3025,'13':0x2d3e4a}[id] || 0x879aab;
 const m=new T.Mesh(g,new T.MeshPhongMaterial({color,specular:0x15181c,shininess:22,polygonOffset:true,polygonOffsetFactor:1,polygonOffsetUnits:1}));
 m.add(new T.LineSegments(new T.EdgesGeometry(g,32),new T.LineBasicMaterial({color:id==='05B1'?0x9c5e22:id==='05S2'?0x681b10:0x122431,transparent:true,opacity:.32})));
 meshes[id]=m;scene.add(m);
}
for(const [k,id] of Object.entries({rail:'02',wall:'05',blade:'05B1',shoe:'05S2'})) $(k).setAttribute('d',data[id][2]);
meshes["05B1"].material.emissive.setHex(0x865007);
const blade=meshes['05B1'],post=meshes['02'],shell=meshes['05'];
let mode=0,phase=1,thickness=.6,hide=false,showLabels=true,w=1,H=1,run=0;
const clamp=t=>Math.max(0,Math.min(1,t));
const mm=t=>t.toFixed(2).replace('.',',');
function label(pt,TITLE,u,v,red=false) {
 const p=pt.clone().project(cam);
 const x=(p.x+1)*w/2,y=(1-p.y)*H/2;
 const cx=Math.min(w-55,Math.max(55,w*u)),cy=H*v;
 const ink=red?'#ae3928':'#8c580b';
 $('tags').insertAdjacentHTML('beforeend','<svg><path d="M'+x+' '+y+' L'+cx+' '+cy+'" fill="none" stroke="#fff" stroke-width="3"/><path d="M'+x+' '+y+' L'+cx+' '+cy+'" fill="none" stroke="'+ink+'" stroke-width="1.25"/><circle cx="'+x+'" cy="'+y+'" r="3.5" fill="white" stroke="'+ink+'" stroke-width="1.5"/></svg><div class="label '+(red?'red':'r')+'" style="left:'+cx+'px;top:'+cy+'px">'+TITLE+'</div>');
}
function draw(){
 render.render(scene,cam);$('tags').innerHTML='';
 if(!showLabels || phase!==1) return;
 if(mode===0) {
  if(!hide)label(new T.Vector3(11.10,26,-13),'05B1 · '+mm(thickness)+' мм',w<460?.81:.765,.69);
  label(new T.Vector3(4,42,9.6),'05S2',.83,.24,true);
 }
 if(mode===2){
  label(new T.Vector3(11.10,29,-5),'42 × 8 мм',.74,.31);
  label(new T.Vector3(11.1-thickness*.5,23.5,-25),mm(thickness)+' мм',.26,.68);
 }
}
function size(){
 w=box.clientWidth;H=box.clientHeight;
 const span=mode===2?Math.max(44/w,47/(H-128)):phase===1?Math.max(85/w,96/H):Math.max(95/w,158/H);
 cam.left=-span*w/2;cam.right=span*w/2;cam.top=span*H/2;cam.bottom=-span*H/2;
 cam.updateProjectionMatrix();render.setSize(w,H,false);draw();
}
function reset(){
 const [center,dir]=mode===2?[[11,27.5,-14],[1,-.85,.45]]:phase===1?[[0,24,-8],[1,-.8,.67]]:[[0,25,12],[1,-.80,.48]];
 orbit.target.set(...center);cam.position.set(...dir).normalize().multiplyScalar(260).add(orbit.target);
 cam.zoom=1; showLabels=true;orbit.update();size();
}
function update(){
 const lift=68*(1-phase);
 const inserted=!hide && lift<19.783;
 const scale=thickness/.6;
 const shift=hide?0:-thickness/2;
 post.position.x=shift;
 blade.scale.x=scale;blade.position.set(11.1*(1-scale),0,lift);
 for(const [id,m] of Object.entries(meshes))m.visible=mode!==2||id==='05B1';
 blade.visible=!hide;
 shell.material.transparent=mode===0;
 shell.material.opacity=mode===0?.19:1;shell.material.depthWrite=mode!==0;
 shell.material.needsUpdate=true;shell.children[0].material.opacity=mode===0?.16:.34;
 $('progress').value=phase*1000;$('limit').textContent=hide?'С пластиной':'Без пластины';
 $('status').textContent=hide?'Без пластины':phase===1?'В сборе':'Установка';
 $('rail').setAttribute('transform','translate('+shift+' 0)');
 $('blade').setAttribute('transform','translate('+(11.1*(1-scale))+' 0) scale('+scale+' 1)');
 $('blade').style.visibility=inserted?'visible':'hidden';
 $('which').textContent=inserted?'Боковая 05B1':'Зазор справа';
 $('labelStrip').querySelector('circle').setAttribute('fill',inserted?'#ffbe20':'#fff');
 $('estimate').textContent=mm(1.2-(inserted?thickness:0))+' мм';
 $('formula').textContent=inserted?'1,20 − '+mm(thickness)+' мм':'22,20 − 21,00 мм';
 $('caption').textContent=mode===2?'Плоская полоса · Скосы внизу':phase!==1?'Опусти пластину сверху между стойкой и кареткой':mode===0?'Каретка показана прозрачной':'Вид со стороны правой стенки';
 for(const el of document.querySelectorAll('nav button, .choice button')){
  const on=el.dataset.mode!==undefined?+el.dataset.mode===mode:+el.dataset.mm===thickness&&!hide;el.classList.toggle('sel',on);el.setAttribute('aria-pressed',String(on))
 }
 draw();
}
function stop(){cancelAnimationFrame(run);run=0;$('play').textContent='▶　Как вставить'}
function switchMode(i){
 stop();mode=i;phase=1;if(i===2)hide=false;
 reset();update();
}
for(const button of document.querySelectorAll('nav button')) button.onclick=()=>switchMode(+button.dataset.mode);
for(const button of document.querySelectorAll('.choice button'))button.onclick=()=>{
 stop();hide=false;thickness=+button.dataset.mm;if(phase!==1){phase=1;reset()}update();
};
$('reset').onclick=reset;
$('limit').onclick=()=>{stop();hide=!hide;if(mode===2||phase!==1){mode=0;phase=1;reset()}update()};
$('progress').oninput=e=>{const before=phase;stop();phase=+e.target.value/1000;hide=false;
 if(mode!==0||before===1||phase===1){mode=0;reset()}update()};
$('play').onclick=()=>{
 if(run){stop();return}
 mode=0;hide=false;if(phase===1)phase=0;reset();
 const t0=performance.now()-phase*4400;
 function step(ts){
  phase=clamp((ts-t0)/4400);update();if(phase===1){stop();reset()}else run=requestAnimationFrame(step);
 }
 $('play').textContent='Ⅱ　Пауза';run=requestAnimationFrame(step);
};
orbit.addEventListener('change',draw);orbit.addEventListener('start',()=>{showLabels=false;draw()});
new ResizeObserver(size).observe(box);switchMode(0);window.ready=true;
