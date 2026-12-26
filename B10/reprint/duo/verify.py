"""Audit the local or downloaded slicer G-code before using the six-piece project."""
import re,sys,math,hashlib
from pathlib import Path
from collections import defaultdict
path=Path(sys.argv[1])
g=path.read_text()
def vals(rx):return re.findall('^'+rx,g,re.M)
cfg=dict(vals(r'; (\w+) = (.*)'))
for k,v in dict(brim_width='5',brim_object_gap='0',brim_type='outer_only',layer_height='0.2',initial_layer_print_height='0.25',sparse_infill_pattern='gyroid',support_style='snug',support_type='normal(auto)',support_top_z_distance='0.25',support_object_xy_distance='0.38',enable_prime_tower='1',filament_map='1,2,3,4',print_sequence='by layer').items():
    assert cfg[k]==v,(k,cfg.get(k))
assert set(vals(r'T(\d+)\b'))=={'0','1'}
assert set(vals(r'M140 S(\d+)'))=={'60'}
assert set(vals(r'M109 S(\d+) T(\d+)'))=={('220','0'),('220','1'),('210','0'),('210','1')}
assert not vals(r'(?:M191|G91|M82|M600|M0|PAUSE)\b')
for p in (101,2):assert set(vals(fr'M106 P{p} S(\d+)'))=={'0'}
expected={'26':0,'27':0,'15':1,'19':1,'14L6':1,'25L':1}
assert sorted(vals(r'EXCLUDE_OBJECT_DEFINE NAME=([^_]+)_'))==sorted(expected)
bounds=defaultdict(lambda:[999,999,999,-999,-999,-999])
tools=defaultdict(set)
support=defaultdict(set)
zmax=defaultdict(float)
brims=set()
planes=defaultdict(set)
swaps=0
tool=obj=kind=None
x=y=z=0
width=.45
window={}
for line in g.splitlines():
    if line.startswith('EXCLUDE_OBJECT_START'):obj=line.split('NAME=')[1].split('_')[0]
    elif line.startswith('EXCLUDE_OBJECT_END'):obj=None
    elif line.startswith(';Z:'):z=float(line[3:].replace(',', '.'))
    elif line.startswith(';TYPE:'):kind=line[6:]
    elif line.startswith(';WIDTH:'):width=float(line[7:].replace(',', '.'))
    elif line in ['T0','T1']:
        n=int(line[1:])
        if tool is not None and n!=tool:swaps+=1
        tool=n
    elif line.startswith(('G1 ','G2 ','G3 ')):
        a,b=x,y
        args={k:float(v) for k,v in re.findall(r'([XYIJE])([-.0-9]+)',line.split(';')[0])}
        x,y=args.get('X',a),args.get('Y',b)
        if args.get('E',0)<=0 or not ('X' in args or 'Y' in args) or z==0:continue
        if kind=='Prime tower':key='tower'
        elif kind.startswith('Support'):
            key=obj;support[obj].add(tool);zmax[obj]=max(zmax[obj],z)
        else:
            key=obj
            assert key in expected,(line,z,kind,obj)
            assert tool==expected[key],(obj,z,kind,tool)
            tools[key].add(tool)
            if kind=='Brim':brims.add(obj)
            else:planes[z].add(tool)
        lo,hi=sorted([x,a]);bot,top=sorted([y,b])
        if line.startswith(('G2 ','G3 ')):
            u,v=a+args['I'],b+args['J']
            start=math.atan2(b-v,a-u)
            sign=1 if line.startswith('G3') else -1
            arc=sign*(math.atan2(y-v,x-u)-start)%math.tau
            for angle in [0,math.pi/2,math.pi,3*math.pi/2]:
                if (sign*(angle-start))%math.tau<=arc:
                    r=math.hypot(a-u,b-v)
                    xx=u+r*math.cos(angle); yy=v+r*math.sin(angle)
                    lo=min(lo,xx);hi=max(hi,xx);bot=min(bot,yy);top=max(top,yy)
        v=bounds[key];r=width/2
        bounds[key]=[min(v[0],lo-r),min(v[1],bot-r),min(v[2],z),max(v[3],hi+r),max(v[4],top+r),max(v[5],z)]
        if obj=='14L6' and 72<=z<=74.46 and key!='tower':
            assert hi+r<127.6-1.30 or lo-r>127.6+1.30
            window.setdefault(z,set()).add(hi<127.6)
print('G-code',hashlib.sha256(path.read_bytes()).hexdigest())
print('Time',vals(r'; estimated printing time \(normal mode\) = (.*)')[0], 'T1/T2/T3/T4 (g)',vals(r'; filament used \[g\] = (.*)')[0])
print('Changes',swaps,'mixed model layers',sum(len(p)==2 for p in planes.values()))
for k,b in sorted(bounds.items()):
    print(k,'bounds mm',*[round(p,3) for p in b],'heads',sorted(t+1 for t in tools[k]),'support heads',sorted(t+1 for t in support[k]),'support max Z',zmax[k])
    assert min(b[:2])>=1 and max(b[3:5])<=255
assert swaps==97 and int(vals(r'; total filament change = (\d+)')[0])==swaps
assert set(bounds)==set(expected)|{'tower'} and brims==set(expected)
assert len(window)==13 and all(len(s)==2 for s in window.values())
assert not support['14L6'] and not support['25L']
assert 0<zmax['15']<1.10 and 0<zmax['19']<1.10 and zmax['26']>15 and zmax['27']>16
assert bounds['tower'][0]>185 and bounds['tower'][4]<65
print('OK. 6 objects, 6 brims. 220/210 C, bed 60 C, P101/P2 off. 14L6 key slot clear.')
