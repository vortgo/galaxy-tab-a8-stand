const tabs=[
 ['Защёлка','A–E',[
 ['Разложи пять деталей','ABCDE','Собираем защёлку','Найди A с бортиками, B с двумя вырезами, пружину C, палец D и короткую чеку E. Цвета помогают различать детали в модели.','У E длина 9,7 мм. Более длинная чека G нужна для оси. Тонкую перемычку C оставь целой.','Поверни модель мышью или пальцем',3500],
 ['Вставь ползун','B','Заведи B сверху','Положи A бортиками к себе, карманом вниз и вправо. Введи B концом с овальным отверстием под оба бортика. Два боковых выреза должны смотреть вправо.','Сдвинь B, пока верхний вырез не окажется у верхнего края A. Ступеньки по бокам B входят под бортики.','Овальное отверстие идёт первым',3900],
 ['Поставь пружину','C','Уложи пружину C','Вставь прямоугольную пятку C в карман A со стороны бортиков. Зуб слева должен войти в верхний вырез B. Длинный флажок обхватывает наружный край.','Проверь, что круглые отверстия в C и A совпали. Если зуб упёрся, чуть сдвинь B.','Зуб в вырезе, пятка в кармане',3800],
 ['Вставь палец','D','Вставь палец D','Введи тонкий конец D со стороны пружины. Поверни его так, чтобы через поперечное окно можно было провести чеку снизу вверх.','Широкая шляпка остаётся спереди. С обратной стороны должно целиком показаться прямоугольное окно.','Нажми «Внутри», чтобы увидеть палец',3600],
 ['Переверни узел','','Удерживай шляпку D','Прижми шляпку D пальцем и поверни всю сборку обратной стороной к себе, как страницу книги. Карман окажется внизу слева.','Верх и низ остаются на месте. Проверь, что отверстие пальца открыто со стороны нижнего края.','Наружу выступает конец пальца D',3000],
 ['Зафиксируй чекой','E','Введи чеку E снизу','Возьми короткую чеку за поперечину. Проведи обе лапки снизу вверх через окно D. Слегка сожми их, если нужно.','Обе лапки должны выйти с другой стороны и раскрыться. Если чека упирается, поправь угол D и проверь окно.','Разрезной конец идёт первым',4500],
 ['Проверь ход','BC','Проверь обе фиксации','Верни узел лицевой стороной к себе. Оттяни флажок C вправо примерно на 3,5 мм. Передвинь B вверх на 18 мм и отпусти флажок. Повтори в обратную сторону.','Оба положения должны удерживаться. У пробы нет отдельного ограничителя хода, придерживай B.','',9000]
 ]],
 ['Ось','F–H',[
 ['Разложи три детали','FGH','Ось и стопор','Нужны длинная ось F, втулка H и длинная чека G. Удали ветви поддержек снаружи оси и проверь поперечное окно.','У G длина 13,4 мм. У оси F должна быть одна круглая шляпка.','Для оси нужна длинная чека',3100],
 ['Продень ось','F','Вставь F во втулку','Заведи узкий конец F слева и продвинь через H до шляпки. Поперечное окно должно полностью выйти справа.','Если ось застряла, проверь следы поддержек на стержне и входную кромку втулки.','Шляпка остаётся слева',3600],
 ['Поставь чеку','G','Вставь G лапками вперёд','Поверни F окном вверх. Вставь обе лапки G сверху вниз. Поперечина останется снаружи.','Проверь, что обе лапки раскрылись и ось не выходит из втулки. Для снятия сначала сожми лапки.','Удерживай шляпку оси',4200],
 ['Проверь вращение','F','Проверь ось','Придерживай H и поверни ось F вместе с чекой. Проверь, что ось вращается свободно и не выскальзывает.','В пробе проверяем посадку, без силовой нагрузки.','Чека вращается вместе с осью',5200]
 ]],
 ['Передача','J–L',[
 ['Разложи три детали','JKL','Зубчатая передача','Возьми отрезок рейки J, большую шестерню K и вал L с четырьмя плоскими гранями. Очисти зубья и отверстие шестерни.','Это проба зацепления. Здесь нет каретки, поэтому во время проверки держи вал рукой.','На один зуб приходится 4 мм хода',3400],
 ['Вставь вал','L','Совмести грани L и K','Вставь вал L в квадратное отверстие K. Выровняй грани и оставь примерно одинаковый вылет с обеих сторон.','Квадрат передаёт вращение. Вал и шестерня должны поворачиваться вместе.','Вал входит вдоль оси шестерни',3500],
 ['Совмести зубья','K','Подведи K к рейке','Положи J зубьями к шестерне. Совмести зуб K со впадиной J. Поддерживай вал поперёк рейки.','Небольшой зазор в зацеплении допустим. Не прижимай шестерню с усилием.','Зуб входит во впадину',3400],
 ['Прокати шестерню','KL','Проверь зацепление','Медленно крути вал L, одновременно прокатывая шестерню K вдоль зубьев J. Повтори в другую сторону.','Проверь несколько зубьев подряд. Если ход прерывается в одном месте, осмотри впадины и кромки.','Шаг 4 мм · 20 зубьев',6500]
 ]],
 ['Уголок','I',[
 ['Осмотри уголок','I','Проба верхнего угла','Найди I с маленьким загибом. Удали остатки поддержек из-под губки и проверь кромки пальцем.','Второй объект на следующем шаге показывает угол планшета без чехла в масштабе детали I.','Губка должна заходить на кромку рамки',3400],
 ['Примерь уголок','I','Примерка на корпусе','Положи выключенный планшет на мягкую поверхность экраном вверх. Осторожно надвинь I сверху на правый верхний угол.','Уголок должен сесть свободно. Если губка давит на стекло или заходит на изображение, прекрати примерку.','Схематичный фрагмент SM-X205 без чехла',4300]
 ]]
];
const V=(a=0,b=0,c=0)=>[a,b,c];
let tab=0, step=0, q=0, namesOn=true, inside=false, running=false, chain=false, zoom=1, az=0, el=0,pan=[0,0], raf=0, hold=0, speed=1, last=0;
function info(){return tabs[tab][2][step]}
function pose(){
 const u=seg(q,.08,.92),f=1-u;
 let objects={},cam,txt=info()[5],ghost='',show='',mark={},arrow=null;
 const part=(k,x=0,y=0,z=0,turn=0,flex=0)=>objects[k]=[x,y,z,turn,flex];
 const view=(x,y,z,yaw,pitch,w,h)=>cam={x,y,z,yaw,pitch,w,h};
 const pointer=(a,b)=>{if(q<.89)arrow=[a,b]};
 if(tab===0){
   if(!step){
     part('A',-38,6);part('B',-10,-9);part('C',6,6);part('D',39,38);part('E',39,14);
     view(1,0,0,-.22+.16*S(q*2*P),.18,127,83);
     mark={A:[-12,-28],B:[3,-27],C:[0,-28],D:[32,-18],E:[33,13]};
   }else{
     part('A');part('B',0,step===1?47*f:0);
     if(step>=2)part('C',0,0,step===2?30*f:0);
     if(step>=3)part('D',0,0,step===3?26*f:0);
     if(step>=5)part('E',0,step===5?-14*f:0,0,0,step===5?(seg(u,.28,.66)-seg(u,.971,1)):0);
     if(step===1){
       view(-1,23*f,-.5,-.35,.20,61,88+58*f);mark={A:[-42,18],B:[49,-9]};
       pointer(V(-17,42*f,3),V(-17,42*f-13,3));ghost='A';
     }
     if(step===2){
       view(4,0,10*f,.77,.24,72,93);mark={B:[-42,-8],C:[58,-16],A:[-38,30]};
       if(f>.15)pointer(V(6.2,-25.5,30*f-2),V(6.2,-25.5,0));
       ghost='AB';
     }
     if(step===3){
       view(6.2,-24.3,9*f-1,1.11,-.36,46,35);mark={D:[36,-20]};
       if(f>.37)pointer(V(6.2,-25.5,26*f-10.35),V(6.2,-25.5,4));
       ghost='AC';
     }
     if(step===4){
       view(1,-5,-.5,.4+(P-.76)*u,.15-.3*u,80,89);mark={D:[42,14]};ghost='A';
       txt=q<.48?'Прижми шляпку D пальцем':'Вид сзади · карман внизу слева';
     }
     if(step===5){
       view(6.2,-26-6*f,-7,P-.68,-.58+.29*u,30,26+13*f);mark={D:[-45,-16],E:[44,11]};ghost='AD';
       if(f>.33)pointer(V(6.2,-20.3-14*f,-6.96),V(6.2,-27.9,-6.96));
       txt=q<.65?'Лапки вверх, перемычка снизу':'Проверь, что обе лапки вышли наружу';
     }
     if(step===6){
       const slide=seg(q,.16,.34)-seg(q,.67,.85);
       const bend=seg(q,.045,.155)-seg(q,.35,.46)+seg(q,.55,.66)-seg(q,.86,.97);
       part('B',0,18*slide);part('C',0,0,0,0,bend);
       view(1.7,6,-1,-.28,.17,69,105);mark={B:[-37,-24],C:[41,5]};
       txt=q<.16||q>=.55&&q<.67?'Оттяни флажок вправо':q<.34?'Подними B на 18 мм':q<.46?'Отпусти флажок':q<.55?'Вторая фиксация':q<.85?'Верни B вниз на 18 мм':q<.97?'Отпусти флажок':'Первая фиксация';
       if(q<.16||q>=.55&&q<.67)arrow=[V(19,15,0),V(28,15,0)];
       if(q>=.16&&q<.34)arrow=[V(-20,17,0),V(-20,35,0)];
       if(q>=.67&&q<.85)arrow=[V(-20,35,0),V(-20,17,0)];
       ghost='A';
     }
   }
 }else if(tab===1){
   if(!step){
     part('F',-9,15);part('H',-9,-14);part('G',16,0,0);
     view(2,0,0,-.32+S(q*P*2)*.24,.23,96,63);mark={H:[-5,28],F:[0,-27],G:[26,-20]};
   }else{
     part('H');part('F',step===1?-51*f:0);
     if(step>=2)part('G',0,step===2?19*f:0,0,0,step===2?(seg(u,.33,.62)-seg(u,.976,1)):0);
     if(step===1){view(-24*f,0,0,-.30,.26,62+60*f,46);mark={F:[-8,-30],H:[1,29]};ghost='H';pointer(V(-27*f,11,0),V(14-27*f,11,0))}
     if(step===2){
       view(20,7*f,0,-.98,.21,38,33+21*f);mark={F:[26,24],G:[34,-20]};ghost='HF';
       if(f>.4)pointer(V(20.54,-7+19*f,0),V(20.54,4,0));
     }
     if(step===3){view(1,0,0,-.48,.28,66,44);mark={G:[16,-34],H:[0,28],F:[21,30]};ghost='H'}
   }
 }else if(tab===2){
   if(!step){
     part('J',-22,5);part('K',17,-4);part('L',17,20,0);
     view(-1,1,-1,.53+.26*S(q*P*2),.34,101,80);mark={J:[-10,-25],K:[25,22],L:[18,-17]};
   }else if(step===1){
     part('K');part('L',0,0,39*f);view(0,0,18*f,.97,.27,61+46*f,55);mark={K:[-14,27],L:[22,-24]};ghost='K';
   }else{
     let x=step===3?-2+12*seg(q,.02,.28)-20*seg(q,.30,.71)+8*seg(q,.74,.98):-2;
     part('J');for(const k of 'KL')part(k,x,-40/P-(step===2?15*f:0),0,(x+2)*P/40);
     view(0,-5-(step===2?7*f:0),0,-.30,.10,70,65+(step===2?18*f:0));mark={J:[22,-18],K:[-21,27],L:[33,-6]};ghost='K';
     if(step===2)pointer(V(18,-21,0),V(18,-7,0));
   }
 }else{
   if(step===0){part('I');view(3,2,0,.52+q*2*P,.36,52,48);mark={I:[25,-30]}}
   else{part('I',0,19*f);part('M');view(-5,5*f,0,-.48,-.34,66,70+14*f);mark={I:[15,-22],M:[-19,25]};ghost='I'}
 }
 return {objects,cam,txt,mark,arrow,ghost};
}
const flat=!gl&&canvas.getContext('2d');
const fx={};
if(gl){
 const pg=gl.createProgram();
 function attach(kind,text){
   let sh=gl.createShader(kind);gl.shaderSource(sh,text);gl.compileShader(sh);
   if(!gl.getShaderParameter(sh,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(sh));gl.attachShader(pg,sh)
 }
 attach(gl.VERTEX_SHADER,`#version 300 es
 layout(location=0) in vec3 p;
 uniform vec2 scale;
 out vec3 v;
 void main(){v=p;gl_Position=vec4(p.xy*scale,-p.z/240.,1.);}`);
 attach(gl.FRAGMENT_SHADER,`#version 300 es
 precision highp float;
 in vec3 v;
 uniform vec3 rgb;
 uniform float alpha;
 out vec4 col;
 void main(){
   vec3 N=normalize(cross(dFdx(v),dFdy(v)));
   vec3 l=normalize(vec3(-.44,.76,.75));
   vec3 h=normalize(l+vec3(0,0,1.));
   float light=.61+.58*max(dot(N,l),0.)+.1*N.y;
   float glaze=.135*pow(max(dot(N,h),0.),21.)+.085*pow(1.-abs(N.z),2.);
   vec3 c=rgb*light+glaze+.03*max(dot(N,normalize(vec3(.8,-.4,.15))),0.);
   col=vec4(c,alpha);
 }`);
 gl.linkProgram(pg);if(!gl.getProgramParameter(pg,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(pg));gl.useProgram(pg);
 for(const k of ['rgb','scale','alpha'])fx[k]=gl.getUniformLocation(pg,k);
 fx.buf=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,fx.buf);gl.enableVertexAttribArray(0);gl.vertexAttribPointer(0,3,gl.FLOAT,false,0,0);
 gl.enable(gl.DEPTH_TEST);gl.enable(gl.CULL_FACE);gl.enable(gl.BLEND);gl.blendFuncSeparate(gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA,gl.ONE,gl.ONE_MINUS_SRC_ALPHA);
}
function face2d(list,points,rgb,opacity){
 for(let i=0;i<points.length;i+=9){
  let [x,y,z,j,k,l,r,s,t]=points.subarray(i,i+9);
  let u=(k-y)*(t-z)-(l-z)*(s-y),v=(l-z)*(r-x)-(j-x)*(t-z),w=(j-x)*(s-y)-(k-y)*(r-x);
  if(w<=0)continue;
  const lum=.6+.6*Math.max(0,(-.36*u+.67*v+.61*w)/Math.hypot(u,v,w));
  list.push([opacity<1?500:(z+l+t)/3,x,y,j,k,r,s,'rgba('+rgb.map(e=>Math.floor(e*lum*255)).join(',')+','+opacity+')'])
 }
}
let cameraState;
function render(){
 let {objects,cam,txt,mark,arrow,ghost}=pose(),wrap=$('art');
 let w=wrap.clientWidth,h=wrap.clientHeight,dpi=Math.min(2,window.devicePixelRatio||1);
 let W=Math.round(w*dpi),H=Math.round(h*dpi);
 if(!W||!H)return;
 if(canvas.width!==W||canvas.height!==H){canvas.width=W;canvas.height=H}
 const az1=cam.yaw+az, el1=cam.pitch+el,ca=C(az1),sa=S(az1),cb=C(el1),sb=S(el1);
 const unit=Math.min(w/cam.w,h/cam.h)*zoom,px=pan[0]/unit,py=pan[1]/unit;
 function project(a){
   let x=a[0]-cam.x,y=a[1]-cam.y,z=a[2]-cam.z;
   return [w/2+unit*(ca*x+sa*z+px),h/2-unit*(cb*y-sb*(-sa*x+ca*z)-py)]
 }
 cameraState={cam,unit};
 if(gl){gl.viewport(0,0,W,H);gl.clearColor(0,0,0,0);gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);gl.uniform2f(fx.scale,2*unit/w,2*unit/h)}
 let svg='',pins={},list=[];
 const xray=inside&&step!==0,partOrder=Object.keys(objects).sort((a,b)=>+ghost.includes(a)-ghost.includes(b));
 const bendR=tab===1&&step===3?2*P*seg(q,.05,.95):0;
 for(const id of partOrder){
  let [tx,ty,tz,rz,flex]=objects[id],{a,xyz,rgb}=pieces[id],c=C(rz),s=S(rz);
  const alpha=xray&&ghost.includes(id)?.18:1;
  let minX=1e6,minY=1e6,maxX=-1e6,maxY=-1e6;
  for(let i=0;i<a.length;i+=3){
    let x=a[i],y=a[i+1],z=a[i+2];
    if(flex>0){
      if(id==='C'&&y>-19.4){
         const len=34.9,dy=3.65*flex,mu=clamp((y+19.4)/len);
         const turn=-1.5*dy/len*mu*(2-mu),dx=x-6.2,j=Math.max(0,y-15.5);
         x+=dy*.5*mu*mu*(3-mu)+(C(turn)-1)*dx-S(turn)*j;
         y+=S(turn)*dx+(C(turn)-1)*j-.60*dy*dy/len*mu*mu*mu;
      }
      if(id==='E')x-=Math.sign(x-6.2)*.218*flex*clamp((y+26.746)/3.76);
      if(id==='G')z-=Math.sign(z)*.29*flex*clamp((2.65-y)/6.36);
    }
    if(bendR&&id!=='H'){let a1=C(bendR)*y-S(bendR)*z;z=S(bendR)*y+C(bendR)*z;y=a1}
    const xx=x*c-y*s+tx-cam.x,yy=x*s+y*c+ty-cam.y,zz=z+tz-cam.z,depth=-sa*xx+ca*zz;
    const u=ca*xx+sa*zz+px,v=cb*yy-sb*depth-py;
    xyz[i]=u;xyz[i+1]=v;xyz[i+2]=sb*yy+cb*depth;
    minX=Math.min(minX,u);minY=Math.min(minY,v);maxX=Math.max(maxX,u);maxY=Math.max(maxY,v);
  }
  if(gl){
   gl.uniform1f(fx.alpha,alpha);gl.uniform3fv(fx.rgb,rgb);
   gl.bufferData(gl.ARRAY_BUFFER,xyz,gl.DYNAMIC_DRAW);
   gl.drawArrays(gl.TRIANGLES,0,a.length/3);
  }else face2d(list,xyz,rgb,alpha);
  pins[id]=[w/2+(minX+maxX)*unit/2,h/2-(minY+maxY)*unit/2,(maxX-minX)*unit/2,(maxY-minY)*unit/2];
 }
 if(flat){
  flat.setTransform(1,0,0,1,0,0);flat.clearRect(0,0,W,H);flat.setTransform(unit*dpi,0,0,-unit*dpi,W/2,H/2);
  flat.lineWidth=.55/unit;
  for(let [,x,y,j,k,r,s,tone] of list.sort((a,b)=>a[0]-b[0])){
    flat.beginPath();flat.moveTo(x,y);flat.lineTo(j,k);flat.lineTo(r,s);flat.closePath();
    flat.fillStyle=flat.strokeStyle=tone;flat.fill();flat.stroke();
  }
 }
 if(arrow&&zoom<2.1){
  let [a,b]=arrow.map(project);
  if(Math.hypot(a[0]-b[0],a[1]-b[1])>20)
    svg+='<defs><marker id="arrow" markerWidth="7" markerHeight="7" refX="5" refY="3" orient="auto"><path d="M0 0 L6 3 L0 6 1.5 3Z" fill="#c94c14"/></marker></defs><path d="M'+a.join(' ')+' L'+b.join(' ')+'" stroke="white" stroke-width="5"/><path d="M'+a.join(' ')+' L'+b.join(' ')+'" stroke="#c94c14" stroke-width="2.6" marker-end="url(#arrow)" stroke-dasharray="6 4"/>';
 }
 let used=[];
 if(namesOn){
   for(const [id,[dx,dy]] of Object.entries(mark)){
     let [x,y,rw,rh]=pins[id];
     if(id==='C'){
       const [tx,ty,tz,rz,fx]=objects.C;
       [x,y]=project(step===3?[6.2,-16,1.3]:[tx+6.2+fx*2.7,ty+(step?9:15.5),tz+1.35]);
     }
     if(id==='A'&&step>0)[x,y]=project([-12,-8,3]);
     if(id==='B'&&step>0)[x,y]=project([-4.55,objects.B[1]+24,3]);
     if(id==='F'&&step>0)[x,y]=project(step===1?[objects.F[0]-20,0,0]:[22,0,0]);
     if(id==='G'&&step>0)[x,y]=project([20.54,objects.G[1]+4.9*C(bendR),4.9*S(bendR)]);
     if(id==='K'&&step>0)[x,y]=project([objects.K[0]-8,objects.K[1]-5,5]);
     if(id==='D'&&step===5)[x,y]=project([6.2,-25.5,-10]);
     const whole=!step&&w>630,rad=w>535?15:12;
     let label=whole?names[id]:'',width=whole?Math.round(label.length*7.7+49):rad*2+1;
     const boundX=x=>clamp(x,width/2+4,w-width/2-4);
     let a=boundX(x+dx*(w>580?1:.8)),b=clamp(y+dy,rad+3,h-rad-3);
     if(!step&&id==='C'){a=boundX(x);b=clamp(y-39,rad+3,h-rad-3)}else if(!step&&Math.abs(dy)>Math.abs(dx)&&id!=='E'){
       a=boundX(x);b=clamp(y+Math.sign(dy)*(rh+31),rad+3,h-rad-3);
     }
     if(!step&&tab===0&&(id==='D'||id==='E')){
       a=boundX(x);b=clamp(y+(id==='D'?-1:1)*(rh+33),rad+3,h-rad-3);
     }
     if(step>0&&Math.abs(dx)>Math.abs(dy))a=boundX(x+Math.sign(dx)*Math.max(Math.abs(dx),Math.min(w*.17,rw+28)));
     for(let [vx,vy,vw] of used)if(Math.abs(a-vx)<(width+vw)/2+4&&Math.abs(b-vy)<rad*2+5)b=clamp(vy+(vy<h/2?1:-1)*(2*rad+9),rad+3,h-rad-3);
     if(x<0||x>w||y<0||y>h)continue;
     used.push([a,b,width]);
     const bg=step&&info()[1].includes(id)?'#be4817':'#243840';
     svg+='<path d="M'+x+' '+y+' L'+a+' '+b+'" stroke="white" stroke-width="3"/><path d="M'+x+' '+y+' L'+a+' '+b+'" stroke="'+bg+'" stroke-width="1.1"/><circle cx="'+x+'" cy="'+y+'" r="3" fill="white" stroke="'+bg+'" stroke-width="1.2"/>';
     svg+='<g transform="translate('+(a-width/2)+' '+(b-rad)+')"><rect width="'+width+'" height="'+(rad*2)+'" rx="'+rad+'" fill="'+(whole?'white':bg)+'" stroke="#20343524"/><circle cx="'+rad+'" cy="'+rad+'" r="'+(rad-.5)+'" fill="'+bg+'"/><text text-anchor="middle" x="'+rad+'" y="'+(rad+4.5)+'" font-size="13" fill="white" font-weight="680">'+id+'</text><text x="'+(rad*2+7)+'" y="'+(rad+4.5)+'" font-size="13" fill="#253b42" font-weight="630">'+label+'</text></g>';
   }
 }
 $('overlay').innerHTML=svg;
 one('#callout span').textContent=txt;
 $('side').textContent=tab===0?(C(az1)*C(el1)<-.18?'СЗАДИ':C(az1)*C(el1)>.18?'СПЕРЕДИ':'СБОКУ'):'ПРОБА '+tabs[tab][1];
 $('range').value=Math.round(q*1000);
 $('range').style.background='linear-gradient(to right,#db5e25 '+100*q+'%,#e0e3de '+100*q+'%)';
 $('progress').textContent=Math.round(100*q)+'%';
 $('ghost').disabled=step===0;
 $('ghost').classList.toggle('on',xray);
 $('labels').classList.toggle('on',namesOn);
 $('play').innerHTML=icon(running?'pause':'play');
 $('play').title=running?'Пауза':'Показать шаг';$('play').setAttribute('aria-label',$('play').title);
 $('auto').classList.toggle('on',chain);
}
function titles(){
 let seq=tabs[tab][2],desc=info(),end=step===seq.length-1;
 $('where').textContent=tabs[tab][0]+'   /   '+(step?'Шаг '+step+' из '+(seq.length-1):'Подготовка');
 one('h1').textContent=desc[2];$('directions').textContent=desc[3];$('detail').textContent=desc[4];
 $('prev').disabled=step===0;
 $('next').innerHTML=step===0?'Начать сборку '+icon('right'):end?'Сначала '+icon('again'):'Дальше '+icon('right');
 $('sequence').replaceChildren(...seq.map(([name,ids],i)=>{
  let b=document.createElement('button');b.innerHTML='<i>'+(i?i:'•')+'</i>'+name+'<span>'+(i&&ids.length===1?ids:'')+'</span>';b.className=i===step?'on':i<step?'done':'';
  b.onclick=()=>go(i,i>0);return b
 }));
 [...$('tabs').children].forEach((el,i)=>el.classList.toggle('on',tab===i));
}
function resetCamera(){az=el=0;zoom=1;pan=[0,0]}
function go(to,start=false,all=false){
 cancelAnimationFrame(raf);step=clamp(to,0,tabs[tab][2].length-1);q=0;chain=all;hold=0;
 inside=false;resetCamera();running=start;last=performance.now();titles();render();
 if(running)raf=requestAnimationFrame(loop);
}
function loop(t){
 if(!running)return;
 if(t-last>16){
  const dt=Math.max(0,Math.min(90,t-last));last=t;
  q=clamp(q+dt*speed/info()[6]);
  if(q===1){
   if(chain&&step<tabs[tab][2].length-1){
    hold+=dt;
    if(hold>=1650){go(step+1,true,true);return}
   }else{running=chain=false}
  }
  render();
 }
 if(running)raf=requestAnimationFrame(loop);
}
function toggle(){
 cancelAnimationFrame(raf);if(running){running=false;render();return}
 if(!step){go(1,true);return}
 if(q>=.999){q=0;hold=0}
 last=performance.now();running=true;raf=requestAnimationFrame(loop);render()
}
function runall(){
 if(chain){running=false;chain=false;render();return}
 go(1,true,true)
}
function stop(){running=chain=false;cancelAnimationFrame(raf)}
function advance(){go(step===tabs[tab][2].length-1?0:step+1,step!==tabs[tab][2].length-1)}
tabs.forEach(([n,k],i)=>{
 let b=document.createElement('button');b.innerHTML=n+' <small>'+k+'</small>';b.onclick=()=>{tab=i;go(0);history.replaceState(null,'','#'+['latch','pin','gear','corner'][tab])};
 $('tabs').appendChild(b)
});
$('auto').onclick=runall;
$('range').oninput=e=>{stop();q=Number(e.target.value)/1000;render()};
$('next').onclick=advance;$('prev').onclick=()=>go(step-1,step>1);
$('again').onclick=()=>go(step||1,true);$('play').onclick=toggle;
$('home').onclick=()=>{resetCamera();render()};
$('labels').onclick=()=>{namesOn=!namesOn;render()};
$('ghost').onclick=()=>{inside=!inside;render()};
$('more').onclick=()=>{zoom=clamp(zoom*1.25,.4,4.7);render()};
$('less').onclick=()=>{zoom=clamp(zoom/1.25,.4,4.7);render()};
$('mapOpen').onclick=()=>{stop();render();$('map').showModal()};
$('closeMap').onclick=()=>$('map').close();
$('map').onclick=e=>{if(e.target===$('map'))$('map').close()};
let pointers=new Map();
canvas.oncontextmenu=e=>e.preventDefault();
canvas.onpointerdown=e=>{canvas.setPointerCapture(e.pointerId);pointers.set(e.pointerId,[e.clientX,e.clientY])};
canvas.onpointermove=e=>{
 const a=pointers.get(e.pointerId);if(!a)return;
 const x=e.clientX,y=e.clientY,dx=x-a[0],dy=y-a[1];
 if(pointers.size>=2){
   const b=[...pointers.entries()].find(([k])=>k!==e.pointerId)[1];
   zoom=clamp(zoom*Math.hypot(x-b[0],y-b[1])/Math.max(1,Math.hypot(a[0]-b[0],a[1]-b[1])),.4,4.7);
   pan[0]+=dx/2;pan[1]+=dy/2
 }else if(e.shiftKey||e.buttons===2){pan[0]+=dx;pan[1]+=dy}
 else{az+=dx*.011;el+=dy*.011}
 pointers.set(e.pointerId,[x,y]);render();
};
canvas.onpointerup=canvas.onpointercancel=canvas.onlostpointercapture=e=>pointers.delete(e.pointerId);
canvas.ondblclick=()=>{resetCamera();render()};
canvas.addEventListener('wheel',e=>{
 e.preventDefault();let next=clamp(zoom*Math.exp(-e.deltaY*.0011),.4,4.7),r=canvas.getBoundingClientRect();
 const x=e.clientX-r.left-r.width/2,y=e.clientY-r.top-r.height/2;
 pan=[x+(pan[0]-x)*next/zoom,y+(pan[1]-y)*next/zoom];zoom=next;render()
},{passive:false});
window.onkeydown=e=>{
 if($('map').open||e.altKey||e.metaKey||e.ctrlKey)return;
 if(e.code==='Space'){e.preventDefault();toggle()}
 if(e.target===$('range'))return;
 if(e.key==='ArrowRight')advance();if(e.key==='ArrowLeft')go(step-1,step>1);if(e.key==='Home')go(0)
};
window.onresize=render;
tab=Math.max(0,['latch','pin','gear','corner'].indexOf(location.hash.slice(1)));
go(0);window.ready=true;
