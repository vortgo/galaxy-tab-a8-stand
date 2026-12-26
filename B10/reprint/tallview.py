from tall import *
import base64,gzip
s=(root/'B10.html').read_text()
a=s.index('const data=')+11
rows,end=json.JSONDecoder().raw_decode(s[a:])
for row in rows:
 if row[0] in ('01','02'):
  raw=np.round(ts[row[0]].triangles.reshape((-1,3))*100).astype('<i2').tobytes()
  row[4]=base64.b64encode(gzip.compress(raw,4,mtime=0)).decode()
  row[6]='01H'
s=s[:a]+json.dumps(rows,ensure_ascii=False)+s[a+end:]
s=s.replace('B10 · SM','B10 +40 · SM').replace('<b>B10</b>','<b>B10 +40</b>')
s=s.replace('href="Guide.html"','href="../../Guide.html"').replace('max="200" value="172"','max="240" value="240"').replace('Четыре уголка, две зубчатые передачи и сменная защёлка.','Стойка 218 мм. При большом наклоне модель автоматически поднимает каретку. На стойке это нужно сделать вручную.')
s=s.replace("const part=$", """const ang=+$('t').value;
   $('h').min=Q?(ang>=45?176:ang>=40?164:ang>=35?152:148):(ang>=45?144:120);
   const part=$""").replace("$('h').min=Q?148:120;","").replace("Math.max(172,","Math.max(176,").replace("до 172 мм","до 176 мм").replace("value=172;setView","value=240;setView")
(out/'01H.html').write_text(s)
def low(q,t):return (176 if t>=45 else 164 if t>=40 else 152 if t>=35 else 148) if q else (144 if t>=45 else 120)
v.test('allowed',v.screen,v.body|v.ids(22,24),(at(h,t,q) for q in (0,90) for t in range(0,46,5) for h in range(low(q,t),241,4)))
v.test('turn',v.screen,v.body|v.ids(22,24),(at(h,t,q,key=3.4) for h in (176,240) for t in range(0,46,5) for q in range(0,91,2)))
assert not sum(x[2] for x in v.stats)
