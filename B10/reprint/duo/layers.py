"""Generate the local interactive viewer from the G-code in the sent 3MF."""
from pathlib import Path
import math,sys,base64,re,json
from array import array
folder=Path(__file__).parent
records=[]
x=y=z=0
n=0
tool=None
width=.42
for line in Path(sys.argv[1]).read_text().splitlines():
    if line.startswith(';Z:'):
        z=float(line[3:].replace(',','.'))
        data=array('H')
        records.append([z,[],data])
    elif line.startswith(';TYPE:'):kind=line[6:]
    elif line.startswith(';WIDTH:'):width=float(line[7:].replace(',','.'))
    elif line in ['T0','T1']:tool=int(line[1:])
    elif line.startswith(('G1 ','G2 ','G3 ')):
        a,b=x,y
        vals={k:float(v) for k,v in re.findall(r'([XYIJE])([-.0-9]+)',line.split(';')[0])}
        x,y=vals.get('X',a),vals.get('Y',b)
        if z==0 or vals.get('E',0)<=0 or not ('X' in vals or 'Y' in vals):continue
        order=records[-1][1]
        if not order or order[-1]!=tool:order.append(tool)
        path=[(a,b)]
        if line.startswith(('G2 ','G3 ')):
            cx,cy=a+vals['I'],b+vals['J']
            angle=math.atan2(b-cy,a-cx)
            sign=1 if line.startswith('G3') else -1
            arc=sign*((sign*(math.atan2(y-cy,x-cx)-angle))%math.tau)
            r=math.hypot(a-cx,b-cy)
            n=max(1,math.ceil(abs(arc)*math.sqrt(r/.2)))
            for j in range(1,n):
                t=angle+arc*j/n
                path.append((cx+r*math.cos(t),cy+r*math.sin(t)))
        path.append((x,y))
        meta=tool+2*(kind.startswith('Support'))+4*(kind=='Brim')+8*(kind=='Prime tower')+16*round(100*width)
        for (u,v),(p,q) in zip(path,path[1:]):
            data.extend([meta,round(100*u),round(100*v),round(100*p),round(100*q)])
assert len(records)==385
for rec in records:rec[2]=base64.b64encode(rec[2].tobytes()).decode()
print(records[0][:2],records[95][:2],records[96][:2],records[-1][:2])
(folder/'Layers.html').write_text((folder/'layers-template.html').read_text().replace('/*DATA*/',json.dumps(records)))
