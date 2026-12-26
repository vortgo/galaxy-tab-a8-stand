from glue import *
import base64,json
def raw(t):
 return base64.b64encode(np.rint(t.triangles*100).astype('<i2').tobytes()).decode()
items={'base':qc.ts['25'],'leaf':qc.ts['34'],'test':tm.load_mesh(rep/'deep/A.stl'),'pin':mesh(shaft),'key':qc.ts['36'].copy().apply_translation([0,0,-3]),'stop':mesh(shoe),'glue':mesh(pad),'stock':qc.ts['35']}
txt=(rep/'tilt/template.html').read_text()
page=txt[:txt.index('<header>')].replace('04G · Где снять поддержки','05R · Упор защёлки')+"""
<header><div><small>B10　/　ПРАВЫЙ КРАЙ РАМКИ</small><h1>Упор защёлки</h1></div>
<nav id="pick"><button>05G</button><button>A5</button><button>05R · Палец</button><button>05R · Сборка</button><button>05L · Упор</button><button>05L · С пружиной</button></nav></header>
<main><canvas></canvas><div id="msg"><span></span></div></main>
<footer><nav id="views"><button>Объём</button><button>Спереди</button><button>Сзади</button></nav>
<p><b>Синий — рамка · Оранжевый — упор · Жёлтый — защёлка</b><br>Тяни для поворота · Колесо для масштаба · Примерка без планшета</p></footer>
"""+txt[txt.index('<script>/*three*/'):txt.index('const keys=')].replace('/*parts*/',json.dumps({k:raw(v) for k,v in items.items()}))+txt[txt.index('function shape'):txt.index('const models=')]+"""
const models={}
for(const [k,col] of Object.entries({base:0x366b84,leaf:0xf5c453,test:0x366b84,pin:0x5449b5,key:0x2d9c75,stop:0xff591e,glue:0xff591e,stock:0x5449b5})){
 const g=shape(data[k]);g.computeVertexNormals()
 let mat=new T.MeshPhongMaterial({color:col,specular:0x101010,shininess:15})
 if(k==='test'){
  const pos=g.attributes.position,a=[]
  for(let i=0;i<pos.count;i+=3){
   const center=key=>(pos[key](i)+pos[key](i+1)+pos[key](i+2))/3, x=center("getX"),y=center("getY"),z=center("getZ")
   const c=new T.Color(x>91.11&&x<93.5&&y>=-18.11&&y<=-10.49&&z>-8.91?0xff591e:col)
   a.push(c.r,c.g,c.b,c.r,c.g,c.b,c.r,c.g,c.b)
  }
  g.setAttribute('color',new T.Float32BufferAttribute(a,3));mat.vertexColors=true;mat.color.set(0xffffff)
 }
 const m=new T.Mesh(g,mat)
 m.add(new T.LineSegments(new T.EdgesGeometry(g,32),new T.LineBasicMaterial({color:0x0d334b,transparent:true,opacity:.38})))
 scene.add(m);models[k]=m
}
"""+txt[txt.index('scene.add(camera'):txt.index('const select=')]+"""
const pick=Array.from(document.querySelectorAll('#pick button')),views=Array.from(document.querySelectorAll('#views button'))
let mode=4,v=0
function draw(){renderer.render(scene,camera)}
function show(){
 const w=box.clientWidth,h=box.clientHeight
 renderer.setSize(w,h,false)
 Object.values(models).forEach(m=>{m.visible=false;m.position.set(0,0,0)})
 ;[['base'],['test'],['base','leaf','stop','pin','key'],['base','leaf','stop','pin','key'],['base','glue'],['base','glue','leaf','stock']][mode].forEach(k=>models[k].visible=true)
 const spread=mode===3
 if(spread){models.stop.position.x=21;models.leaf.position.z=12;models.pin.position.z=37;models.key.position.y=-16}
 const target=spread?new T.Vector3(97,-11,6):new T.Vector3(89,-10,-7)
 camera.up.set(0,1,0);camera.position.copy(target).addScaledVector(new T.Vector3(...[[.65,-.38,1],[0,0,1],[0,0,-1]][v]).normalize(),300)
 orbit.target.copy(target);camera.zoom=1
 const scale=Math.max((spread?90:46)/w,(spread?95:69)/Math.max(1,h-55))
 camera.left=-w*scale/2;camera.right=-camera.left;camera.top=(h+36)*scale/2;camera.bottom=camera.top-h*scale
 camera.updateProjectionMatrix();orbit.update()
 document.querySelector('#msg span').textContent=['№25 из 05G · Упор отсутствует','A5 · Упор встроен в основание','05R · Съёмный упор и длинный палец','25R справа · 35R спереди · №36 сзади','05L · Бортик огибает правый край рамки','05L · Проверь зазор до пружины'][mode]
 for(const [a,i] of [[pick,mode],[views,v]])a.forEach((b,j)=>b.classList.toggle('on',i===j))
 draw()
}
pick.forEach((b,i)=>b.onclick=()=>{mode=i;show()});views.forEach((b,i)=>b.onclick=()=>{v=i;show()})
orbit.addEventListener('change',draw);orbit.addEventListener('start',()=>views.forEach(b=>b.classList.remove('on')))
window.onresize=show;show();window.ready=true
</script></html>"""
for lib in ['three','controls']:page=page.replace('/*'+lib+'*/',(rep/'tight'/(lib+'.js')).read_text())
(out/'Compare.html').write_text(page)
