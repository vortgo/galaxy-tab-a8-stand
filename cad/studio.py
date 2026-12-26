"""Recreate the source scene via blender --background --factory-startup --python cad/studio.py"""
import bpy as b, math, sys, json
from pathlib import Path
from mathutils import Vector, Matrix
from math import radians
root=Path(__file__).resolve().parents[1]
dst=root/'preview'
data=json.loads((root/'cad/parts.json').read_text())
b.ops.wm.read_factory_settings(use_empty=True)
sc=b.context.scene
sc.unit_settings.system='METRIC'
sc.unit_settings.scale_length=0.001
sc.unit_settings.length_unit='MILLIMETERS'
sc.render.engine='CYCLES';sc.cycles.samples=10;sc.cycles.use_denoising=True
sc.cycles.max_bounces=4
sc.world=b.data.worlds.new("Studio")
sc.world.use_nodes=True
sc.world.node_tree.nodes['Background'].inputs[0].default_value=(.48,.55,.69,1)
sc.world.node_tree.nodes['Background'].inputs[1].default_value=.55
sc.view_settings.view_transform='AgX'
sc.view_settings.look='AgX - Medium High Contrast'
sc.render.resolution_percentage=100
sc.render.image_settings.file_format='PNG'
def mat(name,c,r=.42,metal=0):
    m=b.data.materials.new(name);m.diffuse_color=(*c,1);m.use_nodes=True
    p=m.node_tree.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=r
    p.inputs['Metallic'].default_value=metal
    return m
mats={'#363c43':mat('Basalt',(.067,.080,.098),.39,.08),'#242931':mat('Ink',(.026,.031,.042)), '#ee792f':mat('Tangerine',(.91,.182,.026),.34,.10)}
case=mat('SM-X205 | Graphite',(.030,.037,.052),.28,.45)
cam=mat('Lens',(.004,.006,.013),.18,.38)
glass=mat('Screen',(.025,.115,.15),.25,.04)
nodes=glass.node_tree.nodes
L=glass.node_tree.links.new
tc=nodes.new('ShaderNodeTexCoord');mapping=nodes.new('ShaderNodeMapping')
mapping.inputs['Rotation'].default_value[2]=-.52
L(tc.outputs['Generated'],mapping.inputs['Vector'])
wave=nodes.new('ShaderNodeTexWave');wave.inputs['Scale'].default_value=.53
wave.inputs['Distortion'].default_value=1.75;wave.inputs['Detail'].default_value=1.45
wave.inputs['Detail Scale'].default_value=.92
L(mapping.outputs[0],wave.inputs['Vector'])
ramp=nodes.new('ShaderNodeValToRGB')
r=ramp.color_ramp;r.elements[0].color=(.007,.019,.045,1);r.elements[1].color=(.06,.21,.23,1)
for p,c in [(.37,(.024,.088,.166)),(.69,(.068,.20,.29)),(.75,(.22,.47,.5)),(.93,(.045,.159,.246))]:
    r.elements.new(p).color=(*c,1)
L(wave.outputs[0],ramp.inputs[0])
p=nodes['Principled BSDF'];L(ramp.outputs[0],p.inputs['Base Color']);L(ramp.outputs[0],p.inputs['Emission Color']);p.inputs['Emission Strength'].default_value=.37
def fresh(name):
    col=b.data.collections.new(name);sc.collection.children.link(col);return col
fixed=fresh('01   Base');mount=fresh('02   Tilt');holder=fresh('03   Pivot');device=fresh('04   SM-X205  •  reference only');stage=fresh('05   Studio')
def empty(n,parent,loc,col):
    ob=b.data.objects.new(n,None);col.objects.link(ob)
    ob.parent=parent;ob.location=loc;ob.empty_display_size=9;return ob
h=empty('Tilt  |  X = 90, 75, 60°',None,(0,0,170),mount);h.rotation_euler.x=radians(75)
f=empty('Bearing',h,(0,0,57),mount)
a=empty('Rotate  |  Z = 0, -90°',f,(0,0,0),holder)
objs={}
def assign(o,col):
    for c in list(o.users_collection):c.objects.unlink(o)
    col.objects.link(o)
for path in sorted((dst/'geometry').glob('*.stl')):
    n=path.stem
    b.ops.wm.stl_import(filepath=str(path),use_scene_unit=False)
    ob=b.context.object;ob.name=n;ob.data.name=n
    objs[n]=ob
    if n in data:
        info=data[n];c=mats[info['color']]
        group=info['group']
        ob.parent={'fixed':None,'head':f,'orientation':f,'frame':a}[group]
        assign(ob,{'fixed':fixed,'head':mount,'orientation':mount,'frame':holder}[group])
    else:
        ob.parent=a;assign(ob,device);c={'display':glass,'camera':cam,'case':case}[n]
    ob.data.materials.append(c)
    for poly in ob.data.polygons:poly.use_smooth=True
    ob.data.set_sharp_from_angle(angle=radians(38))
    if n in data:
        mod=ob.modifiers.new('Reflections only','BEVEL');mod.width=.23;mod.segments=3;mod.limit_method='ANGLE';mod.angle_limit=radians(40);mod.harden_normals=True
        ob.modifiers.new('Weighted normals','WEIGHTED_NORMAL')
def track(o,target):
    o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
b.ops.mesh.primitive_plane_add(size=20000,location=(0,0,-.08));ground=b.context.object;assign(ground,stage)
ground.data.materials.append(mat('Chalk',(.55,.53,.49),.8))
def light(name,loc,size,pow,c):
    ld=b.data.lights.new(name,'AREA');ld.energy=pow;ld.shape='DISK';ld.size=size;ld.color=c
    o=b.data.objects.new(name,ld);stage.objects.link(o);o.location=loc;track(o,(0,-25,120))
light('Silk',(-410,-310,650),420,7.4e6,(1,.91,.82))
light('Edge',(270,230,520),340,6.6e6,(1,.93,.84))
light('Fill',(410,-380,220),370,2.1e6,(.73,.86,1))
cd=b.data.cameras.new('Studio');cd.type='ORTHO';cd.clip_end=5000
camera=b.data.objects.new('B01',cd);stage.objects.link(camera);sc.camera=camera
def setup(name,pos,tar,view,rot,show=True,wh=(1100,1150)):
    camera.location=pos;track(camera,tar);cd.ortho_scale=view
    a.rotation_euler.z=radians(-rot)
    device.hide_render=not show;device.hide_viewport=not show
    sc.render.resolution_x,sc.render.resolution_y=wh
    sc.render.filepath=str(dst/(name+'.png'))
    b.context.view_layer.update()
for area in b.context.screen.areas:
    if area.type=='VIEW_3D':
        sp=area.spaces.active;sp.overlay.show_overlays=False;sp.clip_end=10000
        sp.shading.color_type='MATERIAL';sp.shading.show_cavity=True;sp.shading.cavity_type='BOTH'
        sp.region_3d.view_distance=490;sp.region_3d.view_location=(0,-20,148)
        sp.region_3d.view_rotation=Vector((-300,-660,240)).to_track_quat('Z','Y');sp.region_3d.view_perspective='ORTHO'
stage.hide_viewport=True
b.ops.object.select_all(action='DESELECT')
setup('01_landscape',(-330,-720,334),(0,-31,132),355,0)
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(root/'B01.blend'),compress=True)
for args in [
 ('02_rear',(397,720,360),(0,-23,151),370,90,True),
 ('01_landscape',(-330,-720,334),(0,-31,132),355,0,True),
 ('03_frame',(300,-700,319),(0,-29,137),358,0,False),
 ('04_hinge',(495,550,379),(0,-20,170),172,0,True,(1150,940))]:
    setup(*args)
    if '--quick' in sys.argv:sc.render.resolution_percentage=45;sc.cycles.samples=3
    b.ops.render.render(write_still=True)
