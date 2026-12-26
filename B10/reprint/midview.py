from mid import *
import base64,gzip
s=(root/'B10.html').read_text()
a=s.index('const data=')+11
rows,end=json.JSONDecoder().raw_decode(s[a:])
for row in rows:
 if row[0] in ('01','02'):
  raw=np.round(ts[row[0]].triangles.reshape((-1,3))*100).astype('<i2').tobytes()
  row[4]=base64.b64encode(gzip.compress(raw,4,mtime=0)).decode()
  row[6]='01M'
s=s[:a]+json.dumps(rows,ensure_ascii=False)+s[a+end:]
s=s.replace('B10 · SM','B10 +20 · SM').replace('<b>B10</b>','<b>B10 +20</b>')
s=s.replace('href="Guide.html"','href="../../Guide.html"').replace('max="200" value="172"','max="220" value="220"').replace('Четыре уголка, две зубчатые передачи и сменная защёлка.','Стойка 198 мм. При большом наклоне модель автоматически поднимает каретку. На стойке это нужно сделать вручную.')
s=s.replace("const part=$", """const ang=+$('t').value;
   $('h').min=Q&&ang>=45?156:Q?148:120;
   const part=$""").replace("$('h').min=Q?148:120;","").replace("Math.max(172,","Math.max(172,").replace("до 172 мм","до 172 мм").replace("value=172;setView","value=220;setView")
(out/'01M.html').write_text(s)
def low(q,t):return (156 if t==45 else 148) if q else 120
v.test('allowed',v.screen,v.body|v.ids(22,24),(at(h,t,q) for q in (0,90) for t in range(0,46,5) for h in range(low(q,t),221,4)))
v.test('turn',v.screen,v.body|v.ids(22,24),(at(h,t,q,key=3.4) for h in (172,220) for t in range(0,46,5) for q in range(0,91,2)))
assert not sum(x[2] for x in v.stats)
