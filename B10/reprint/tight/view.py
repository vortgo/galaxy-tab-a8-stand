import trimesh as tm,base64
from pathlib import Path
def data(path):
 p=tm.load(path)
 return base64.b64encode(p.triangles.astype('<f4').tobytes()).decode()
Path('01T.html').write_text('''<!doctype html><meta charset=utf-8><title>01T · Основание и стойка</title>
<style>body{margin:0;overflow:hidden;background:linear-gradient(#fafafa,#d6e0e5);color:#182936;font:15px system-ui}header{position:absolute;top:4%;left:4%;pointer-events:none}b{color:#097872;letter-spacing:2px}h2{margin:6px 0}footer{position:absolute;bottom:3%;left:50%;transform:translateX(-50%);white-space:nowrap;text-align:center}button{border:none;background:white;border-radius:22px;padding:12px 18px;font:inherit;cursor:pointer}button.active{background:#096d68;color:white}p{font-size:13px}</style>
<header><b>SM-X205　 /　01T</b><h2>Основание и стойка</h2>Наклон 8°　·　Зазор 0,08 мм на сторону</header>
<footer><button class=active>В сборе</button> <button>Разобрать</button> <button>Гнездо</button> <button>Сбоку</button><p>Перетаскивание — вращение　·　Колесо — масштаб</p></footer>
<script>'''+Path('three.js').read_text()+'\n'+Path('controls.js').read_text()+'''
const T=THREE,s=new T.Scene,r=new T.WebGLRenderer({antialias:true,alpha:true}),c=new T.PerspectiveCamera(32,1,.1,3000)
document.body.appendChild(r.domElement);r.setPixelRatio(Math.min(2,devicePixelRatio));c.up.set(0,0,1)
const o=new T.OrbitControls(c,r.domElement);o.enableDamping=true
s.add(new T.HemisphereLight(0xffffff,0x939eaf,1.3));for(let [x,y,z,i] of [[-130,-100,200,1.3],[80,40,130,1.1],[100,-80,10,.5]]){let a=new T.DirectionalLight(0xffffff,i);a.position.set(x,y,z);s.add(a)}
function part(str,color){let g=new T.BufferGeometry();g.setAttribute('position',new T.BufferAttribute(new Float32Array(Uint8Array.from(atob(str),x=>x.charCodeAt(0)).buffer),3));g.computeVertexNormals();let m=new T.Mesh(g,new T.MeshStandardMaterial({color,roughness:.48}));s.add(m);return m}
let base=part("'''+data('stl/01_Tight.stl')+'''",0x303b47),post=part("'''+data('../../cache/02_Rack.stl')+'''",0x465964)
base.position.set(-68,-88,0);post.rotation.x=-8*Math.PI/180
let lift=0,goal=0
function view(i){document.querySelectorAll('button').forEach((b,j)=>b.classList.toggle('active',i==j));goal=[0,48,42,0][i];o.target.set(0,0,[80,100,35,80][i]);c.position.set(...[[286,-456,290],[310,-520,370],[104,-100,154],[540,0,81]][i]);o.update()}
document.querySelectorAll('button').forEach((b,i)=>b.onclick=()=>view(i))
onresize=()=>{r.setSize(innerWidth,innerHeight);c.aspect=innerWidth/innerHeight;c.updateProjectionMatrix()};onresize();view(0)
function draw(){lift+=(goal-lift)*.1;post.position.set(0,-33.63557676+lift*Math.sin(-post.rotation.x),1.557109+lift*Math.cos(post.rotation.x));o.update();r.render(s,c);requestAnimationFrame(draw)}draw()
</script>''')
