"""Render real B11 geometry in Blender 5.x with a procedural display and softboxes."""
import bpy, json, math, sys
from pathlib import Path
from mathutils import Matrix, Vector
root=Path(__file__).resolve().parents[1]
data=json.loads((root/'B11/cache/render.json').read_text())
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.render.engine='CYCLES'
sc.cycles.samples=10
sc.cycles.max_bounces=4
sc.cycles.use_denoising=True
sc.render.resolution_percentage=100
sc.render.image_settings.file_format='JPEG'
sc.render.image_settings.quality=95
sc.view_settings.view_transform='AgX'
sc.view_settings.look='AgX - Medium High Contrast'
sc.world=bpy.data.worlds.new('Studio sky')
sc.world.use_nodes=True
sc.world.node_tree.nodes['Background'].inputs[0].default_value=(.82,.88,1,1)
sc.world.node_tree.nodes['Background'].inputs[1].default_value=.53
def mat(name,col,rough=.39,metal=0):
    m=bpy.data.materials.new(name)
    m.use_nodes=True
    p=m.node_tree.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value=(*col,1)
    p.inputs['Roughness'].default_value=rough
    p.inputs['Metallic'].default_value=metal
    return m
black=mat('Graphite PLA',(.027,.036,.048),.39)
red=mat('Signal red PLA',(.72,.023,.009),.33)
screen=mat('Display',(.002,.003,.006),.26)
glass=mat('Tablet',(.008,.010,.014),.2,.25)
al=mat('Lens',(.03,.04,.05),.2,.76)
# An abstract landscape. Generated coordinates remain attached during rotation.
nodes=screen.node_tree.nodes
link=screen.node_tree.links.new
def node(typ):return nodes.new('ShaderNode'+typ)
def plug(sock,v):
    if isinstance(v,(float,int,tuple)):sock.default_value=v
    else:link(v,sock)
def op(kind,a,b=0):
    n=node('Math');n.operation=kind
    plug(n.inputs[0],a);plug(n.inputs[1],b)
    return n.outputs[0]
def mix(t,a,b):
    n=node('MixRGB')
    for s,v in zip(n.inputs,(t,a,b)):plug(s,v)
    return n.outputs[0]
def add(x,y):return op('ADD',x,y)
def mul(x,y):return op('MULTIPLY',x,y)
sep=node('SeparateXYZ');link(node('TexCoord').outputs['Generated'],sep.inputs[0])
x,y=sep.outputs[:2]
color=mix(y,(2.3,.55,.13,1),(.21,.32,.55,1))
dx=mul(1.60,add(x,-.68));dy=add(y,-.605)
color=mix(op('LESS_THAN',add(mul(dx,dx),mul(dy,dy)),.0156),color,(3.4,2.4,1.4,1))
for base,freq,phase,rise,rgb in [
        (.49,6,1.4,-.08,(.50,.245,.21,1)),(.40,6.9,-1.7,.03,(.24,.148,.173,1)),
        (.33,5.7,1.3,-.03,(.071,.106,.166,1)),(.235,6.5,-1.3,.01,(.022,.059,.11,1)),
        (.101,6.8,.72,.07,(.007,.019,.042,1))]:
    ridge=add(add(base,mul(x,rise)),add(mul(.079,op('SINE',add(mul(x,freq),phase))),mul(.014,op('SINE',add(mul(x,freq*2.35),phase)))))
    color=mix(op('LESS_THAN',y,ridge),color,rgb)
p=nodes.get('Principled BSDF')
link(color,p.inputs['Emission Color']);p.inputs['Emission Strength'].default_value=.94
bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.0003))
bpy.context.object.data.materials.append(mat('Chalk',(.655,.69,.72),.87))
def point(o,target):o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
for x0,y0,z0,width,power,col in [
    (-3,-4,6,4.6,610,(1,.89,.81)), (4,-1,4,3.8,400,(.85,.94,1)),(.5,4,6,3,830,(1,1,1))]:
    bpy.ops.object.light_add(type='AREA',location=(x0,y0,z0))
    light=bpy.context.object
    light.data.energy=power
    light.data.shape='DISK'
    light.data.size=width
    light.data.color=col
    point(light,(0,0,1.2))
bpy.ops.object.camera_add()
cam=sc.camera=bpy.context.object
cam.data.type='ORTHO'
cam.data.clip_end=200
meshes={}
for k,m in data['meshes'].items():
    mesh=bpy.data.meshes.new(k);mesh.from_pydata(m['verts'],[],m['faces']);mesh.update()
    mesh.materials.append(dict(display=screen,case=glass,camera=al).get(k,red if m['red'] else black))
    meshes[k]=mesh
def stand(tag,angle,x=0,y=0,tablet=False):
    for k,d in data['poses'][tag].items():
        if not tablet and k in ('display','case','camera'):continue
        obj=bpy.data.objects.new(k,meshes[k])
        sc.collection.objects.link(obj)
        obj.matrix_world=Matrix.Scale(.01,4)@Matrix.Translation((x,y,0))@Matrix.Rotation(math.radians(angle),4,'Z')@Matrix(d)
        if k not in ('display','case','camera'):
            b=obj.modifiers.new('Edge highlights','BEVEL');b.width=.15;b.segments=2
            b.limit_method='ANGLE';b.angle_limit=.5;b.harden_normals=True
def render(file,w,h,width,eye,focus):
    cam.location=Vector(eye)
    point(cam,focus)
    cam.data.ortho_scale=width
    sc.render.resolution_x=w;sc.render.resolution_y=h
    sc.render.filepath=str(root/'docs/images'/(file+'.jpg'))
    bpy.ops.render.render(write_still=True)
    for o in list(sc.objects):
        if o.type=='MESH' and o.data in meshes.values():bpy.data.objects.remove(o,do_unlink=True)
stand('front',31,-177,3,True);stand('back',221,150,0)
render('stand',1680,920,6.59,(0,-11,4.22),(0,0,1.30))
# Rotate the display content upright for portrait.
old_x,old_y=list(x.links),list(y.links)
up=op('SUBTRACT',1,x)
# Compensate for the inverted screen aspect ratio.
dx.node.inputs[0].default_value=.625
for c in old_x:link(y,c.to_socket)
for c in old_y:link(up,c.to_socket)
stand('portrait',-39,tablet=True)
render('portrait',940,880,3.91,(0,-10,3.68),(0,-.22,1.54))
stand('gear',239)
render('drive',940,880,1.69,(0,-10,4.2),(-.08,.06,1.53))
