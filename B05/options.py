from balance import *
old=load(json.loads((root.parent/'B04/geometry.json').read_text()))
b3=trials('full',old,basepose);b4=trials('mini',old,basepose)
def move(mass,dy):
    center=np.array([0,dy,0,0])
    def shifted(h,t,q):
        return {k:tr((0,dy,0))@v if k!='base' else v for k,v in pose(h,t,q).items()}
    top=trials('mini',after,shifted)
    top['m']-=s.meshes['miniCollar'][1].volume*s.rho*dy*s.n[:,1]*9.81e-6
    return top
for plus in (0,2,4,6,8,10):
    s.cfg['mini']['depth']=148+plus
    s.cfg['mini']['width']=136+plus
    for dy in (0,-1,-2,-3):
        model=move(350,dy)
        a1=metrics(b3,180,model,350);a2=metrics(b4,350,model,350)
        print(plus,dy,'min.g vs B03/B04',a1['required_plate_g'],a2['required_plate_g'], 'rel B04',a2['worst_horizontal'],a2['worst_press'])
