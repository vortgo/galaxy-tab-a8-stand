'use strict'
const $=id=>document.getElementById(id)
const paths={
 logo:'M3 7l9-5 9 5-9 5z M3 12l9 5 9-5 M3 17l9 5 9-5',
 menu:'M3 6h18M3 12h18M3 18h18',
 box:'M12 2l9 5v10l-9 5-9-5V7z M3 7l9 5 9-5M12 12v10M7.5 4.5l9 5',
 out:'M6 18L18 6 M6 6h12v12',
 question:'M22 12a10 10 0 1 1-20 0 10 10 0 1 1 20 0 M9 9a3 3 0 1 1 5 2c-1 1-2 1-2 3 M12 17v.1',
 check:'M5 12l4 4L19 6',circle:'M22 12a10 10 0 1 1-20 0 10 10 0 1 1 20 0 M7.5 12l3 3 6-6',
 warn:'M10.5 4a1.7 1.7 0 0 1 3 0L22 19Q23 21 20 21H4Q1 21 2 19z M12 9v5 M12 17v.2',
 arrow:'M4 12h16M13 5l7 7-7 7',back:'M20 12H4m7-7-7 7 7 7',
 down:'M9 5l7 7-7 7',plus:'M4 12h16M12 4v16',minus:'M4 12h16',x:'M5 5l14 14M19 5L5 19',
 focus:'M3 9V4h5 m8 0h5v5m0 6v5h-5m-8 0H3v-5M15 12a3 3 0 1 1-6 0 3 3 0 1 1 6 0',
 rotate:'M4 11a8 8 0 1 1 2 6 M4 4v7h7',
 expand:'M14 4h6v6M20 4l-7 7M4 14v6h6M4 20l7-7',
 shrink:'M14 4v6h6M14 10l7-7M4 14h6v6M10 14l-7 7',
 drag:'M6 8a10 5 0 1 0 12 0M6 4v5h5M12 7v10M9 14l3 3 3-3',
 play:'M7 4L20 12 7 20Z',pause:'M6 5h4v14H6z M14 5h4v14h-4z',
 home:'M3 11l9-8 9 8v10h-6v-7H9v7H3z',
 eye:'M2 12Q12 -3 22 12 12 27 2 12M15 12a3 3 0 1 1-6 0 3 3 0 0 1 6 0',
 list:'M4 5h2v2H4z M4 11h2v2H4z M4 17h2v2H4z M10 6h10M10 12h10M10 18h10'
}
function ico(k){return '<svg viewBox="0 0 24 24" fill="'+(['play','pause'].includes(k)?'currentColor':'none')+'" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="'+paths[k]+'"/></svg>'}
document.querySelectorAll('[data-i]').forEach(el=>el.insertAdjacentHTML('afterbegin',ico(el.dataset.i)))
const {parts,steps,overview}=kitData
const total=lessons.length, num=n=>String(n).padStart(2,'0')
if(steps.length!==total||lessons.some(([code],i)=>code!==steps[i].code))throw Error('Порядок моделей и инструкции различается')
const stateKey='b10.assembly.v1'
let saved={}
try{saved=JSON.parse(localStorage.getItem(stateKey)||'{}')}catch{}
let done=new Set(saved.done||[]),last=saved.last||0
function save(){try{localStorage.setItem(stateKey,JSON.stringify({done:[...done],last}))}catch{}}
let index=0,expanded=-1,view='zone',phase=0,playing=false,rate=1,raf,frame=0,fitAll=false
function chapter(i){return chapters.reduce((n,[x],j)=>i>=x?j:n,-1)}
const code=()=>index?lessons[index-1][0]:'overview'
const step=()=>steps[index-1]
const current=()=>index?step().focus:[]
const shown=()=>index?step().start:overview
const intro=()=>!index||index===total
const active=()=>view==='part'?current():Object.keys(shown())
function nav(){
 $('chapters').innerHTML=chapters.map(([a,title],j)=>{
  const ids=lessons.map((_,k)=>k+1).filter(k=>chapter(k)===j),all=ids.every(k=>done.has(k))
  return '<div class="group"><button data-ch="'+j+'" aria-expanded="'+(j===expanded)+'" class="chap '+(j===expanded?'open ':'')+(all?'done':'')+'"><span>'+(all?ico('check'):num(j+1))+'</span>'+title+ico('down')+'</button>'+
   (expanded===j?'<div class="links">'+ids.map(i=>'<button data-go="'+i+'" class="link '+(i===index?'here':'')+'" '+(i===index?'aria-current="step"':'')+'><span class="stepno">'+(done.has(i)?ico('check'):num(i))+'</span>'+lessons[i-1][1]+'</button>').join('')+'</div>':'')+'</div>'
 }).join('')
 $('count').textContent=done.size+' из '+total
 $('progress').style.width=done.size/total*100+'%'
 const link=document.querySelector('.here')||document.querySelector('.chap.open')
 if(link)link.scrollIntoView({block:'nearest'})
}
function tile(k){
 const a=parts[k],dim=String(a.dim).replace('.',',')
 const name=({'03':'Палец F6','04':'Чека G','13':'Шестерня K · 20 зубьев','14':'Вал 14L6','25L':'Упор под клей'})[k]||a.name
 return '<button class="tile" id="object" title="Рассмотреть отдельно"><img src="data:image/webp;base64,'+a.img+'" alt=""><div><b>№'+k+' · '+name+'</b><small>'+dim+' мм · Набор '+a.job+'</small><small><i class="dot '+(a.red?'red':'')+'"></i>'+(a.red?'Красный PLA · T2':'Чёрный PLA · T1')+'</small></div></button>'
}
function describe(){
 const info=$('details')
 if(!index){
  info.innerHTML='<div class="eyebrow">Samsung Galaxy Tab A8</div><h1>Сборка стойки B10</h1><p>Разложи детали на столе. Начнём с основания, затем соберём привод, рамку и захваты.</p><div class="stats"><div><strong>8</strong>этапов</div><div><strong>44</strong>шага</div><div><strong>36 + 1</strong>детали и упор</div></div>'+
   '<div class="tip">'+ico('box')+'<div><b>Подготовь комплект</b>Сними кайму и поддержки. Проверь окна под чеки и пазы. Найди три одинаковые чеки длиной 13,38 мм.</div></div>'+
   '<div class="tip">'+ico('eye')+'<div><b>Смотри со стороны экрана</b>Так определяем право и лево даже на виде сзади. Оранжевым подсвечивается деталь в руках.</div></div>'+
   '<div class="tip">'+ico('play')+'<div><b>Сначала без планшета</b>Подготовь опору под каретку и мягкую подстилку. Проверь фиксацию с макетом до установки планшета.</div></div>'
 }else{
  const [id,title,action,check,dir,min,warn]=lessons[index-1]
  const one=current().length===1
  info.innerHTML='<div class="eyebrow">Шаг '+num(index)+' из '+total+'<button id="mark" title="Изменить отметку"></button></div><h1>'+title+'</h1>'+
    (one?tile(current()[0]):id==='join'?'<div class="tile"><b>№22–25 · Поворотная опора в сборе</b></div>':'')+
    '<p>'+action+'</p><div class="check"><b>'+ico('circle')+'Как проверить</b>'+check+'</div>'+
    (warn?'<div class="warn"><b>'+ico('warn')+'Важно</b>'+warn+'</div>':'')+
    (!intro()?'<div class="legend"><i class="mark hot"></i>'+(id==='test'?'Подвижные детали':id==='join'?'Узел в руках':'Деталь в руках')+'</div>':'')
  $('mark').onclick=()=>{done.has(index)?done.delete(index):done.add(index);refresh()}
  if(one)$('object').onclick=()=>setView(view==='part'?'zone':'part')
 }
 info.scrollTop=0
 $('prev').hidden=!index
 $('next').innerHTML=(!index?(last&&last<total&&done.size<total?'Продолжить · '+num(last):'Начать сборку'):index===total?'Завершить сборку':'Готово, дальше')+ico(index===total?'check':'arrow')
 $('viewer').classList.toggle('intro',intro())
 $('player').hidden=$('modes').hidden=!canRender||intro()
 $('introHint').hidden=$('viewTitle').hidden=!intro()
 $('part').textContent=current().length===1?'Деталь':'Отдельно'
 $('viewTitle').innerHTML='<span></span>'+(index?'Собранная стойка':'Общий вид')
}
function refresh(){
 if(index){
  const yes=done.has(index)
  $('mark').classList.toggle('checked',yes)
  $('mark').innerHTML=ico(yes?'circle':'check')+(yes?'Готово':'Отметить')
  $('mark').setAttribute('aria-pressed',String(yes))
 }
 nav();save()
}
const T=THREE,V=(...a)=>new T.Vector3(...a),scene=new T.Scene(),camera=new T.OrthographicCamera(-1,1,1,-1,.1,4800),root=$('scene'),canvas=$('canvas')
camera.up.set(0,0,1)
let renderer,controls,canRender=true,objs={},stageW,stageH,tick=0,baseCenter,span,dir,cursorBounds,ghost,grid,shadow
const unpack=(s,C=Int16Array)=>new C(Uint8Array.from(atob(s),x=>x.charCodeAt(0)).buffer)
function vtx(s){return new T.BufferAttribute(Float32Array.from(unpack(s),n=>n/100),3)}
function matrix(flat){return new T.Matrix4().set(...flat,0,0,0,1)}
function linear(a,b,t){
 const ma=matrix(a),mb=matrix(b)
 const p=V().setFromMatrixPosition(ma).lerp(V().setFromMatrixPosition(mb),t)
 const q=new T.Quaternion().setFromRotationMatrix(ma).slerp(new T.Quaternion().setFromRotationMatrix(mb),t)
 return new T.Matrix4().compose(p,q,V(1,1,1))
}
function position(k,t){
 const s=step()
 if(index&&s.track&&s.focus.includes(k)){
  const r=t*(s.track.length-1),i=Math.min(s.track.length-2,Math.floor(r))
  return linear(s.track[i][k],s.track[i+1][k],r-i)
 }
 return matrix(shown()[k])
}
function morph(k,t){
 if(k==='34')return code()==='test'?Math.min(1,t/.2,(1-t)/.2):0
 if(k==='17'||k==='21')return Math.max(0,Math.min(1,(t-.15)/.4,(1-t)/.10))
 return Math.min(1,t/.25,(1-t)/.015)
}
function init(){
 renderer=new T.WebGLRenderer({canvas,antialias:true,alpha:true,powerPreference:'high-performance'})
 renderer.setPixelRatio(Math.min(2,window.devicePixelRatio))
 controls=new T.OrbitControls(camera,canvas)
 controls.enableKeys=false;controls.minZoom=.19;controls.maxZoom=22;controls.screenSpacePanning=true
 controls.addEventListener('change',schedule)
 scene.add(camera,new T.HemisphereLight(0xfffefa,0xc0d3e2,.55))
 for(const [x,y,z,p] of [[-2,4,3,.78],[4,2,1,.30],[1,1,-4,.56]]){
  const light=new T.DirectionalLight(0xffffff,p);light.position.set(x,y,z);camera.add(light,light.target)
 }
 for(const [k,obj] of Object.entries(parts)){
  const geo=new T.BufferGeometry()
  geo.setAttribute('position',vtx(obj.verts))
  geo.setIndex(new T.BufferAttribute(unpack(obj.faces,Uint16Array),1))
  if(obj.morph)geo.morphAttributes.position=[vtx(obj.morph)]
  const g=geo.toNonIndexed();g.computeVertexNormals();g.computeBoundingBox()
  const material=new T.MeshPhongMaterial({shininess:27,specular:0x15181c,side:T.DoubleSide})
  if(obj.morph)material.morphTargets=true
  const mesh=new T.Mesh(g,material)
  mesh.matrixAutoUpdate=false
  if(!obj.morph){
   let edge=new T.LineSegments(new T.EdgesGeometry(g,32),new T.LineBasicMaterial({color:0x0d1d2b,transparent:true,opacity:.36}))
   mesh.add(edge)
  }
  scene.add(mesh);objs[k]=mesh;geo.dispose()
 }
 let sheet=document.createElement('canvas');sheet.width=sheet.height=256
 let ctx=sheet.getContext('2d'),circle=ctx.createRadialGradient(128,128,10,128,128,126)
 circle.addColorStop(0,'rgba(24,49,66,.31)');circle.addColorStop(.59,'rgba(40,61,72,.19)');circle.addColorStop(1,'rgba(39,70,81,0)')
 ctx.fillStyle=circle;ctx.fillRect(0,0,256,256)
 shadow=new T.Mesh(new T.PlaneGeometry(230,245),new T.MeshBasicMaterial({map:new T.CanvasTexture(sheet),transparent:true,depthWrite:false}))
 shadow.position.set(0,-14,-.2);scene.add(shadow)
 grid=new T.GridHelper(530,26,0x829397,0xa0b0b7);grid.rotation.x=Math.PI/2;grid.position.z=-.42;grid.material.transparent=true;grid.material.opacity=.16;grid.material.depthWrite=false;scene.add(grid)
}
try{init()}catch(e){canRender=false;console.error(e);$('fallback').hidden=false;$('camera').hidden=true;$('expand').hidden=true}
function styleScene(){
 if(!canRender)return
 let show=active(),a=current()
 for(const [k,o] of Object.entries(objs)){
  o.visible=show.includes(k)
  if(!o.visible)continue
  const pick=a.includes(k),m=o.material,dim=view==='ray'&&!pick
  m.color.setHex(pick&&view!=='part'?0xf38b25:parts[k].red?0xd93728:({ '01':0x394857,'05':0x526372,'22':0x45535e,'25':0x536374,'02':0x536270,'13':0x596a76,'34':0x4f616e})[k]||0x303d49)
  m.transparent=dim;m.opacity=dim?.12:1;m.depthWrite=!dim;m.needsUpdate=true
  for(const child of o.children){child.material.opacity=dim?.16:pick?.39:.30;child.material.color.setHex(dim?0x465b68:0x08131d)}
 }
 grid.visible=shadow.visible=show.includes('01')&&(intro()||code()==='01'||code()==='02'||fitAll)
 if(code()==='01')shadow.visible=false
 for(const name of ['zone','ray','part']){
  $(name).classList.toggle('sel',name===view);$(name).setAttribute('aria-pressed',String(name===view))
 }
}
function schedule(){if(!tick&&canRender)tick=requestAnimationFrame(()=>{tick=0;paint()})}
function paint(){
 if(!canRender)return
 for(const k of active()){
  const o=objs[k]
  o.matrix.copy(position(k,phase));o.matrixWorldNeedsUpdate=true
  if(parts[k].morph)o.morphTargetInfluences[0]=current().includes(k)?morph(k,phase):0
 }
 renderer.render(scene,camera)
 labels()
}
function resize(){
 if(!canRender)return
 stageW=root.clientWidth;stageH=root.clientHeight
 renderer.setSize(stageW,stageH,false)
 aim()
}
function aim(){
 if(!stageW||!stageH||!canRender)return
 const full=intro()||fitAll,solo=view==='part'
 const select=full?active():!solo&&code()==='test'?['34','28','35','25L']:current(),compact=stageH<480
 const cameraVector=!index?[.89,-1,.46]:lessons[index-1][4]
 dir=V(...cameraVector).normalize()
 let right=V().crossVectors(dir,camera.up).normalize(),up=V().crossVectors(right,dir).normalize()
 const extent=new T.Box3()
 for(const k of select){
  const points=objs[k].geometry.getAttribute('position'),v=V()
  for(const f of solo?[phase]:[0,1]){
   const m=position(k,f)
   for(let j=0;j<points.count;j+=Math.max(1,Math.floor(points.count/1600))){
    v.fromBufferAttribute(points,j).applyMatrix4(m)
    extent.expandByPoint(V(right.dot(v),up.dot(v),dir.dot(v)))
   }
  }
 }
 const bounds=extent.getSize(V()),mid=extent.getCenter(V())
 const minSpan=full||solo?0:lessons[index-1][5]
 const w=Math.max(bounds.x*1.16,minSpan*.78),h=Math.max(bounds.y*1.16,minSpan*.64)
 const top=compact?43:67,bot=intro()?(compact?27:61):(compact?73:107)
 const padX=compact?48:70
 const scale=Math.max(w/Math.max(160,stageW-padX),h/Math.max(90,stageH-top-bot))
 baseCenter=V().addScaledVector(right,mid.x+scale*(full?0:9)).addScaledVector(up,mid.y+(top-bot)*scale/2).addScaledVector(dir,mid.z)
 span=stageH*scale
 camera.left=-stageW*scale/2;camera.right=stageW*scale/2;camera.bottom=-span/2;camera.top=span/2
 camera.position.copy(baseCenter).addScaledVector(dir,1200)
 controls.target.copy(baseCenter);camera.zoom=1;camera.updateProjectionMatrix();controls.update();schedule()
}
function setView(id){
 if(intro()||!canRender)return
 view=id;fitAll=false
 styleScene();aim()
}
function project(v){v.project(camera);return [(1+v.x)*stageW/2,(1-v.y)*stageH/2]}
function centre(k,t=phase){return objs[k].geometry.boundingBox.getCenter(V()).applyMatrix4(position(k,t))}
function labels(){
 const box=$('tags')
 if(!index){
  const mobile=stageW<510||stageH<460
  const labels=[['02','Стойка',2,-1,.0],['26','Захваты',31,1,0],['15','Ручки',25,1,.10]]
  let html='',lines=''
  for(const [k,word,i,side,offset] of labels){
   const point=centre(k)
   if(k==='02')point.z-=24
   if(k==='26')point.copy(V(113,81,0).applyMatrix4(position(k,phase)))
   const [x,y]=project(point)
   if(x<0||y<0||x>stageW||y>stageH)continue
   let dx=side===1?Math.min(stageW-(mobile?85:98),Math.max(stageW*.77,x+61)):Math.max(57,Math.min(stageW*.18,x-67))
   let dy=Math.max(62,Math.min(stageH-50,y+stageH*offset-17))
   if(Math.abs(x-dx)<42||mobile&&stageH<390&&k==='15')continue
   lines+='<path d="M'+x+' '+y+' L'+dx+' '+dy+'" stroke="#748b93" stroke-width="1.2"/><circle cx="'+x+'" cy="'+y+'" r="4" fill="#087568" stroke="white" stroke-width="1.8"/>'
   html+='<button class="tag" style="left:'+dx+'px;top:'+dy+'px" data-go="'+i+'">'+word+'</button>'
  }
  box.innerHTML='<svg class="leader">'+lines+'</svg>'+html;return
 }
 box.innerHTML=''
 if(intro()||view==='part')return
 if(code()==='05'){
  const [x,y]=project(V(-10.5,29,106).applyMatrix4(position('02')))
  const dx=x+(x>stageW*.48?-1:1)*Math.min(115,stageW*.24),dy=y-19
  if(x>0&&x<stageW&&y>0&&y<stageH){
   box.innerHTML='<svg class="leader"><path d="M'+x+' '+y+' L'+dx+' '+dy+'" stroke="#047165" stroke-width="1.7"/><circle cx="'+x+'" cy="'+y+'" r="4" fill="#087568" stroke="white" stroke-width="1.5"/></svg><span class="tag point" style="left:'+dx+'px;top:'+dy+'px">160 мм</span>'
  }
  return
 }
 if(phase>.9||['01','22','test'].includes(code()))return
 const k=current()[0]
 function pivot(t){
  if(code()==='lock')return V(-17.4,25,-40).applyMatrix4(position('23',t))
  if(code()==='bay')return V(90,0,-6).applyMatrix4(position('25',t))
  return centre(k,t)
 }
 let [ax,ay]=project(pivot(phase)),[bx,by]=project(pivot(1)),len=Math.hypot(ax-bx,ay-by)
 if(code()==='lock'||code()==='bay'){
  const lock=code()==='lock',angle=lock?60:15
  const pt=t=>project((lock?V(-17.4,28.25,-42):V(103,0,0)).applyMatrix4(position(k,t)))
  const [ax,ay]=pt(phase),[cx,cy]=pt((phase+1)/2),[tx,ty]=pt(1)
  const d='M'+ax+' '+ay+' Q'+(2*cx-(ax+tx)/2)+' '+(2*cy-(ay+ty)/2)+' '+tx+' '+ty
  box.innerHTML='<svg class="leader"><defs><marker id="arcTip" markerWidth="8" markerHeight="8" refX="6" refY="3" orient="auto"><path d="M0 0L6 3L0 6Z" fill="#047b69" stroke="white" stroke-width=".55"/></marker></defs><path d="'+d+'" stroke="white" stroke-width="6" fill="none"/><path d="'+d+'" stroke="#047b69" stroke-width="3" fill="none" marker-end="url(#arcTip)"/></svg><span class="tag point" style="left:'+Math.max(28,Math.min(stageW-36,cx))+'px;top:'+(cy-24)+'px">'+angle+'°</span>'
  return
 }
 if(len<18)return
 const sx=bx-(bx-ax)*.69,sy=by-(by-ay)*.69
 box.innerHTML='<svg class="leader"><defs><marker id="tip" markerWidth="8" markerHeight="8" refX="6" refY="3" orient="auto" markerUnits="strokeWidth"><path d="M0 0L6 3L0 6Z" fill="#047b69" stroke="white" stroke-width=".55"/></marker></defs><path d="M'+sx+' '+sy+'L'+bx+' '+by+'" stroke="white" opacity=".92" stroke-width="4"/><path d="M'+sx+' '+sy+'L'+bx+' '+by+'" stroke="#047b69" stroke-width="2.4" stroke-dasharray="6 4" marker-end="url(#tip)"/></svg>'
}
function playUI(){
 const type=playing?'pause':phase>.999?'rotate':'play'
 if($('play').dataset.type!==type){
  $('play').dataset.type=type;$('play').innerHTML=ico(type)
  const title=playing?'Пауза':phase>=1?'Повторить':'Показать движение'
  $('playTitle').textContent=title;$('play').title=title;$('play').setAttribute('aria-label',title)
 }
 $('time').value=Math.round(phase*1000);$('time').style.setProperty('--pct',phase*100+'%')
}
function stop(){playing=false;cancelAnimationFrame(raf);playUI()}
function seek(f){phase=f;stop();schedule()}
function animate(now){
 phase=Math.min(1,phase+Math.min(80,now-frame)*rate/(code()==='test'?5400:2900))
 frame=now;playUI();paint()
 if(phase===1)stop()
 else raf=requestAnimationFrame(animate)
}
function play(){
 if(intro()||!canRender)return
 if(playing)return stop()
 if(view==='part')setView('zone')
 if(phase>=1)phase=0
 playing=true;frame=performance.now();raf=requestAnimationFrame(animate);playUI()
}
function go(i){
 stop()
 if(!Number.isInteger(i))i=0
 index=Math.max(0,Math.min(total,i))
 if(index)last=index
 expanded=chapter(index)
 phase=0;view='zone';fitAll=false
 document.body.classList.remove('menu')
 history.replaceState(null,'','#'+(index||'start'))
 describe();refresh();playUI();styleScene();resize()
 window.scrollTo(0,0)
}
document.addEventListener('click',e=>{
 const target=e.target.closest('button')
 if(!target)return
 if(target.dataset.go)go(+target.dataset.go)
 if(target.dataset.ch!==undefined){const j=+target.dataset.ch;expanded=expanded===j?-1:j;nav()}
})
$('prev').onclick=()=>go(index-1)
$('next').onclick=()=>{
 if(!index)return go(last&&last<total&&done.size<total?last:1)
 done.add(index)
 if(index===total){
  const first=lessons.findIndex((_,i)=>!done.has(i+1))
  last=first<0?0:first+1
  go(0)
  return
 }
 go(index+1)
}
$('home').onclick=()=>go(0)
$('menu').onclick=()=>{document.body.classList.add('menu');nav()}
$('shade').onclick=$('hide').onclick=()=>document.body.classList.remove('menu')
$('help').onclick=()=>{stop();$('dialog').showModal()}
$('close').onclick=()=>$('dialog').close()
$('time').oninput=e=>{if(view==='part')setView('zone');seek(e.target.value/1000)}
$('before').onclick=()=>{if(view==='part')setView('zone');seek(0)};$('after').onclick=()=>{if(view==='part')setView('zone');seek(1)}
$('play').onclick=play
$('speed').onclick=()=>{rate=rate===1?.5:rate===.5?1.5:1;$('speed').textContent=String(rate).replace('.',',')+'×'}
for(const name of ['zone','ray','part'])$(name).onclick=()=>{stop();setView(name)}
function zoom(m){camera.zoom=Math.max(.19,Math.min(22,camera.zoom*m));camera.updateProjectionMatrix();schedule()}
$('plus').onclick=()=>zoom(1.3);$('minus').onclick=()=>zoom(1/1.3)
$('reset').onclick=()=>{fitAll=false;styleScene();aim()}
$('full').onclick=()=>{if(view==='part')setView('zone');fitAll=true;styleScene();aim()}
$('expand').onclick=()=>{
 const full=document.body.classList.toggle('wide')
 $('expand').innerHTML=ico(full?'shrink':'expand')
 $('expand').title=full?'Свернуть':'Развернуть модель'
 $('expand').setAttribute('aria-label',$('expand').title)
 resize()
}
document.addEventListener('keydown',e=>{
 if($('dialog').open||e.altKey||e.ctrlKey||e.metaKey)return
 if(e.key==='Escape'){document.body.classList.remove('menu');if(document.body.classList.contains('wide'))$('expand').click()}
 if(e.target.tagName==='INPUT'&&e.key.startsWith('Arrow'))return
 if(e.key==='ArrowRight'||e.key==='ArrowLeft'){e.preventDefault();go(index+(e.key==='ArrowLeft'?-1:1))}
 if(e.code==='Space'){e.preventDefault();play()}
 if(e.code==='KeyR')$('reset').click()
})
document.addEventListener('visibilitychange',()=>{if(document.hidden)stop()})
window.addEventListener('hashchange',()=>go(+location.hash.slice(1)||0))
new ResizeObserver(resize).observe(root)
go(+location.hash.slice(1)||0)
window.manualReady=true
