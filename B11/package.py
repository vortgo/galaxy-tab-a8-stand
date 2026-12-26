"""Package end-user files, with no machine commands or extra test plates."""
from pathlib import Path
import csv,zipfile,re
here=Path(__file__).resolve().parent
def contents():
    for pattern in ('*.step','*.3mf','*.html','*.csv','README.md','plates/*.3mf','stl/*.stl','checks/*.txt'):
        yield from sorted(here.glob(pattern))
if __name__=='__main__':
    dest=here/'B11_SM-X205.zip'
    with zipfile.ZipFile(dest,'w',zipfile.ZIP_DEFLATED) as z:
        for path in contents():z.write(path,path.relative_to(here))
        z.write(here.parent/'THIRD_PARTY.md', 'THIRD_PARTY.md')
    with zipfile.ZipFile(dest) as z:
        assert z.testzip() is None
        files=z.namelist()
        assert sum(k.endswith('.stl') for k in files)==37
        assert sum(k.endswith('.3mf') for k in files)==7
        assert sum(k.endswith('.step') for k in files)==3
        for link in re.findall(r'\]\(([^)#]+)',z.read('README.md').decode()):assert link in files,link
        for path in ('Assembly.html','Checklist.html'):
            for link in re.findall(r'<a [^>]*href="([^"#]+)"',z.read(path).decode()):assert link in files,link
        for r in list(csv.reader(z.read('BOM.csv').decode('utf-8-sig').splitlines(),delimiter=';'))[1:]:
            assert r[2] in files,r
        print(len(files),'artifacts, CRC / BOM / links OK',round(dest.stat().st_size/1e6,2),'MB')
