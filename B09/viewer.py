from pathlib import Path
src=Path('../B08/page.html').read_text()
p=Path('page.html').read_text()
s=src[src.index('const data='):src.index('const rad=')]
s=s.replace('angle,turn,cam; uniform vec2 shift;','angle,turn,swivel,axis,tip;')
s=s[:s.index('vec2 axis=')]+'''q.xy=rot(swivel)*(q.xy-vec2(axis,0))+vec2(axis,0);
q.yz=rot(tip)*(q.yz+vec2(80.95,0))-vec2(80.95,0);
q+=moveBy;
'''+s[s.index('q.xy=rot(turn)'):]
s=s.replace('q+=moveBy-center;', 'q-=center;')
t=src[src.index(' const prog='):src.index(' draw=()=>')]
t=t.replace("'cam','shift'","'swivel','axis','tip'").replace('name,group,hide,color,encoded,version','name,group,color,encoded').replace('name,group,hide,version,color','name,group,color')
p=p.replace('/*webgl*/',s).replace('/*setup*/',t).replace('/*parts*/[]',Path('geometry.json').read_text())
Path('B09.html').write_text(p)
