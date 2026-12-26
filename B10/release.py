from pathlib import Path
import csv,html,json,re,zipfile,os
root=Path(__file__).parent.resolve()
os.chdir(root)
# A plain 3MF contains independent objects. Recover each plate ID from the delivered file.
import xml.etree.ElementTree as ET
plate_ids={}
for f in sorted(Path('plates').glob('*.3mf')):
    with zipfile.ZipFile(f) as z:
        doc=ET.fromstring(z.read('3D/3dmodel.model'))
        for el in doc.findall('.//{*}object'):
            plate_ids[el.get('name')]=f.name
assert len(plate_ids)==48
with open('BOM.csv','w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f,delimiter=';')
    w.writerow(['№','Деталь','Кол-во','Файл','Пластина','X, мм','Y, мм','Z, мм'])
    import struct,numpy as np
    for p in sorted(Path('stl').glob('*.stl')):
        desc=json.loads((Path('cache')/(p.stem+'.json')).read_text())[3]
        v=np.fromfile(p,offset=84,dtype=np.dtype([('normal','<3f4'),('pts','<f4',(3,3)),('attr','<u2')]))['pts'].reshape(-1,3)
        w.writerow([p.stem[:2],desc,1,p.name,plate_ids[p.stem],*np.ptp(v,axis=0).round(2)])
pieces=['B10 | PLA, 0.4 mm, dry slicing 256 x 256 x 256 mm.\nModel and toolpath checks only. Physical fit and strength unverified.']
for item in ['checks','travel','locks','plates','slice','browser']:
    pieces.append('--------- '+item+' ---------\n'+Path(item+'.log').read_text())
Path('checks.txt').write_text('\n'.join(pieces))
def inline(t):
    s=html.escape(t)
    s=re.sub(r'\*\*(.*?)\*\*',r'<strong>\1</strong>',s)
    s=re.sub(r'\[(.*?)\]\((.*?)\)',r'<a href="\2">\1</a>',s)
    return s
doc=['''<!doctype html><html lang="ru"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>B10 · Печать и сборка</title>
<style>
*{box-sizing:border-box}body{margin:0 auto;background:#f9f8f5;color:#2d3337;max-width:880px;padding:24px 6% 70px;font:16px/1.58 system-ui,sans-serif}
article{background:white;padding:clamp(16px,4vw,36px);border:1px solid #e0dfd9;border-radius:20px;margin-top:12px}
h1,h2,h3{line-height:1.2;letter-spacing:-.03em;break-after:avoid}
h1{font-size:clamp(28px,4vw,38px)}h2{font-size:26px;margin:42px 0 16px;border-top:1px solid #ddd7cc;padding-top:24px}
h3{margin-top:30px;font-size:21px}a{color:#af4915;text-underline-offset:3px}
a[href*="#"]{border:1px solid #f3d9c9;color:#9e3f0b;background:#fff3e8;border-radius:6px;padding:0 4px;font-weight:650;text-decoration:none}
img{display:block;width:100%;border-radius:14px}figure{margin:18px 0;break-inside:avoid}
figcaption{color:#606566;font-size:14px;margin-top:6px}table{border-collapse:collapse;font-size:14px;width:100%;text-align:left}td,th{border-bottom:1px solid #ddd7cc;padding:8px 4px}td:last-child,th:last-child{text-align:right}
p{orphans:3;widows:3}.step b{color:#b94f14;display:inline-block;width:28px}.step{padding-left:28px;text-indent:-28px}
.step b{text-indent:0}nav{background:#f9f8f5;display:flex;gap:14px;align-items:center;font-size:14px;position:sticky;top:0;padding:12px 0;flex-wrap:wrap}
nav strong{margin-right:auto;letter-spacing:.1em}nav a{font-weight:650;text-decoration:none}
@media print{body{padding:0;font-size:11pt}nav{display:none}article{padding:0;border:0}figure{max-width:78%}h2{break-before:page}}
@media(max-width:600px){body{padding:8px;font-size:15px}table{font-size:12px}nav{gap:7px;font-size:12px}}
</style><nav><strong>SM-X205</strong><a href="B10.html">3D-модель ↗</a><a href="#s2">Печать</a><a href="#s3">Сборка</a><a href="#s4">Запуск</a></nav><article>''']
table=False
for t in Path('README.md').read_text().splitlines():
    if table and not t.startswith('|'):doc.append('</table>');table=False
    if not t:continue
    if t.startswith('|'):
        if t.startswith('|---'):continue
        tag='td' if table else 'th'
        if not table:doc.append('<table>');table=True
        doc.append('<tr>'+''.join('<'+tag+'>'+inline(k.strip())+'</'+tag+'>' for k in t[1:-1].split('|'))+'</tr>')
    elif t.startswith('#'):
        h,r=t.split(' ',1)
        idval=(' id="s'+r[0]+'"') if len(h)==2 else ''
        doc.append(f'<h{len(h)}{idval}>'+inline(r)+f'</h{len(h)}>')
    elif t.startswith('!'):
        lab,src=t[2:-1].split('](')
        doc.append(f'<figure><img src="{src}" alt="{lab}"><figcaption>{lab}</figcaption></figure>')
    elif re.match(r'^\d+\. ',t):
        k,rest=t.split('. ',1)
        doc.append('<p class="step"><b>'+k+'.</b>'+inline(rest)+'</p>')
    else:doc.append('<p>'+inline(t.replace('- ','• ',1) if t.startswith('- ') else t)+'</p>')
doc.append('</article></html>')
page='\n'.join(doc)
Path('Guide.html').write_text(page)
files=[Path(p) for p in ['B10.html','B10_Fit.html','B10.step','Guide.html','README.md','BOM.csv','checks.txt','slicing.json','assembly.png','rear.png']]
for k in ('stl/*.stl','tests/*.stl','plates/*.3mf','fig/*.jpg'):files+=sorted(Path().glob(k))
for href in re.findall(r'(?:href|src)="(.*?)"',page):
    rel=href.split('#')[0]
    assert not rel or href.startswith('https:') or Path(rel) in files,rel
assert len(set(re.findall(r'B10.html#(\d\d)',page)))==36
with zipfile.ZipFile('B10_SM-X205_PLA.zip','w',compression=zipfile.ZIP_DEFLATED,compresslevel=7) as z:
    for f in files:z.write(f,'B10/'+str(f))
with zipfile.ZipFile('B10_SM-X205_PLA.zip') as z:
    assert z.testzip() is None
    for p in files:assert p.read_bytes()==z.read('B10/'+str(p))
    print(len(z.namelist()),'files OK')
