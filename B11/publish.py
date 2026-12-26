"""Use the printed kit's animation engine, with B11 meshes and assembly order."""
from geometry import *
import json,re,zipfile
from thumbs import photo
src=rep/'assembly'
def model():
    a.mesh=load()
    a.out=here/'cache'
    def frame(op=1,h=160,t=0):
        d=poses(min(160,h),t,op=op)
        return {k:d[k] for k in a.mesh}
    a.poses=frame
    a.p=frame()
    # Slide the carriage on the loose post, then seat the foot in the base.
    a.motions[:5]=[
        a.Move('02','02',(0,0,12),'02'),
        a.Move('05','05',(0,0,-202),'02'),
        a.Move('01','01',(0,0,-43),'02'),
        a.motions[2],a.motions[3]]
    a.setup()
    a.check()
    log=(a.out/'checks.txt').read_text()
    (here/'checks/assembly.txt').write_text(log)
    # FCL may also detect exact tangency of the two unchanged moving parts
    # at half-stroke. Check the original and revised B-reps in that pose.
    hits=[l.split()[0] for l in log.splitlines()[:44] if 'OK' not in l]
    assert hits in (['06','25L'],['06','25L','test']),log
    if 'test' in hits:
        assert "{'28-22': (30, 30)}" in log
        for offset in (0,OFFSET):
            d=frame(.5)
            first,second=[q.moved(q.shape(k),T([offset-OFFSET,0,0])@d[k]) for k in ('28','22')]
            v=first.intersect(second).Volume()
            assert abs(v)<1e-6
            log+=f"28/22 at 50%, offset {offset}, STEP common volume {v:.6f} mm3\n"
        (here/'checks/assembly.txt').write_text(log)
    assert "'06-05': (60, 60)" in log and "'25L-25': (60, 60)" in log
    jobs={}
    for path in (here/'plates').glob('*.3mf'):
        with zipfile.ZipFile(path) as z:
            for k in re.findall(r'<object .*?name="(\w+?)_',z.read('3D/3dmodel.model').decode()):
                jobs[k]=path.name[:2]
    assert set(jobs)==set(a.rows),jobs
    for i,k in enumerate(a.rows):
        a.rows[k][1]=jobs[k]
        if k in ('05','02'):
            a.imgs[i],a.dims[k]=photo(next((here/'stl').glob(k+'_*.stl')),False)
    a.pack()

def pages():
    parts=json.loads((a.out/'kit.json').read_text())['parts']
    rows=[]
    for k,item in parts.items():
        name=item['name']
        dim=('%g'%item['dim']).replace('.',',')
        color='красный' if item['red'] else 'чёрный'
        rows.append(f"""<label><input type=checkbox value="{k}"><strong>{k}</strong><img alt="{name}" src="data:image/webp;base64,{item['img']}"><b>{name}</b><small>{dim} мм · {item['job']} · {color}</small></label>""")
    listing=(rep/'finish/checklist-template.html').read_text().replace('B10','B11').replace('printed.csv','BOM.csv')
    listing=listing.replace('набор и головка','номер раскладки и цвет образца').replace('Шестерня K из первой пробы подходит на место №13.','Стойка №02 и каретка №05 нужны обе из B11. Сначала надень каретку снизу.')
    (here/'Checklist.html').write_text(listing.replace('<!--parts-->','\n'.join(rows)))
    lessons=(src/'lessons.js').read_text().splitlines()
    lessons[1]=" [1,'Стойка и каретка','02'],"
    lessons[2]=" [6,'Привод высоты','13'],"
    lessons[12:17]=[
        "['02','Подготовь стойку','Поверни зубья к себе, шкалу влево. Найди два продольных паза на нижнем конце сзади. Убери заусенцы из пазов.','Стойка пока отдельно от основания. Верхний широкий упор остаётся целым.',[.62,1,.32],218],",
        "['05','Надень каретку снизу','Введи нижний конец стойки в каретку со стороны двух выступов. Совмести их с пазами. Подними каретку до 11-й риски снизу, на 160 мм. Круглая опора вала слева, если смотреть со стороны зубьев.','Каретка плавно проходит отметки 120–172 мм. Придерживай её до фиксации привода.',[-.85,-1,.27],245,'Сверху проход закрывает упор. Обе стенки уже утолщены. Если ход тугой, проверь пазы и сними заусенцы без усилия.'],",
        "['01','Вставь стойку в основание','Положи основание на стол широкой площадкой к себе. Удерживая каретку, вставь стойку в гнездо вдоль его наклона. Зубья обращены к тебе.','Верх отклонён от тебя на 8°. Через основание видно отверстие стойки. Оставь каретку на 160 мм.',[.65,-1,.6],195,'Не забивай палец. Если стойка не села до конца, сначала убери наплывы с нижней кромки.'],",
        lessons[14].replace(' из набора 03G',''),lessons[15]]
    lesson='\n'.join(lessons).replace('№34 из 05G','№34 из набора 03')
    app=(src/'app.js').read_text().replace('b10.assembly','b11.assembly').replace('B10','B11')
    app=app.replace("['02','Стойка',2,","['02','Стойка',1,").replace('Разложи детали на столе. Начнём с основания, затем соберём привод, рамку и захваты.','Сначала надень каретку снизу на свободную стойку. Затем установи основание. Отдельные вкладыши не нужны.')
    page=(src/'page.html').read_text().replace('B10','B11')
    for key,text in [('CSS',(src/'style.css').read_text()),('DATA',(a.out/'kit.json').read_text()),('LESSONS',lesson),('APP',app),('THREE',(rep/'tight/three.js').read_text()),('CONTROLS',(rep/'tight/controls.js').read_text())]:
        marker='/*'+key+'*/'+('{}' if key=='DATA' else '')
        assert page.count(marker)==1
        page=page.replace(marker,text)
    (here/'Assembly.html').write_text(page)

if __name__=='__main__':model();pages()
