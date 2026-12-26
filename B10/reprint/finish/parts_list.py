"""Generate an offline physical checklist. Render the mesh of each actual part."""
import base64, csv, html, io, os
from pathlib import Path
import numpy as np
from PIL import Image
import trimesh as tm
import vtk
from vtk.util.numpy_support import vtk_to_numpy

rep=Path(__file__).resolve().parents[1]
stl=rep.parent/'stl'
variants={'01':rep/'tight/stl','02':rep/'mid/stl','03':rep/'carriage/tests',
          '04':rep.parent/'tests','13':rep.parent/'tests','14':rep/'finish/stl',
          '25L':rep/'retrofit05/stl'}
window=vtk.vtkRenderWindow()
window.SetOffScreenRendering(True)
window.SetSize(540,372)
renderer=vtk.vtkRenderer()
renderer.SetBackground(1,1,1)
window.AddRenderer(renderer)
camera=renderer.GetActiveCamera()
camera.ParallelProjectionOn()
def photo(src,red):
    obj=tm.load_mesh(src)
    dims=obj.extents
    reader=vtk.vtkSTLReader()
    reader.SetFileName(str(src))
    norms=vtk.vtkPolyDataNormals()
    norms.SetFeatureAngle(29)
    norms.SetInputConnection(reader.GetOutputPort())
    mapper=vtk.vtkPolyDataMapper()
    mapper.SetInputConnection(norms.GetOutputPort())
    actor=vtk.vtkActor()
    actor.SetMapper(mapper)
    prop=actor.GetProperty()
    prop.SetColor(*((.86,.19,.15) if red else (.225,.264,.316)))
    prop.SetAmbient(.38)
    prop.SetDiffuse(.76)
    prop.SetSpecular(.19)
    prop.SetSpecularPower(24)
    renderer.AddActor(actor)
    # Look down on the wide face. Make the longest span run across the card.
    axes=np.eye(3)[np.argsort(dims)[::-1]]
    view=axes.T @ np.array([.32,-.49,1.0])
    view/=np.linalg.norm(view)
    hor=np.cross(axes[1],view)
    hor/=np.linalg.norm(hor)
    up=np.cross(view,hor)
    basis=np.stack([hor,up,view])
    proj=obj.vertices@basis.T
    mid=((proj.max(0)+proj.min(0))/2)@basis
    w,h,_=np.ptp(proj,axis=0)
    camera.SetPosition(*(mid+view*max(dims)*3))
    camera.SetFocalPoint(*mid)
    camera.SetViewUp(*up)
    camera.SetParallelScale(max(h,w*372/540)*.555)
    renderer.ResetCameraClippingRange()
    window.Render()
    shot=vtk.vtkWindowToImageFilter()
    shot.SetInput(window)
    shot.ReadFrontBufferOff()
    shot.Update()
    pixels=vtk_to_numpy(shot.GetOutput().GetPointData().GetScalars()).reshape(372,540,-1)[::-1].copy()
    img=Image.fromarray(pixels).resize((360,248),Image.Resampling.LANCZOS)
    stream=io.BytesIO()
    img.save(stream,'WEBP',quality=90)
    renderer.RemoveActor(actor)
    return base64.b64encode(stream.getvalue()).decode(),float(max(dims))
with (rep/'printed.csv').open(encoding='utf-8-sig',newline='') as f:
    rows=list(csv.reader(f,delimiter=';'))[1:]
assert len(rows)==36
rows.append(['25L','Упор под клей','06D','25L_Guide','T2 красный','Напечатано'])
result=[]
for key,title,job,filename,tool,status in rows:
    photo_data,length=photo(variants.get(key,stl)/(filename+'.stl'),'T2' in tool)
    alt={'04':' · G','13':' · K','03':' · F6','14':' · 14L6'}.get(key,'')
    length=('%.2f'%length).rstrip('0').rstrip('.').replace('.',',')
    result.append(f'<label><input type=checkbox value="{key}"><strong>{key}{alt}</strong><img alt="{title}" src="data:image/webp;base64,{photo_data}"><b>{title}</b><small>{length} мм · {job} · {tool[:2]}</small></label>')
doc=(rep/'finish/checklist-template.html').read_text()
(rep/'Checklist.html').write_text(doc.replace('<!--parts-->','\n'.join(result)))
print('Rendered',len(result),'pieces.')
