from pathlib import Path
import zipfile
here=Path(__file__).parent
files=['05S_Shim.stl','05S_Shim.step','B10_05S_Shim_PLA2.3mf','Fit05S.html','Fit05S.png','README.md','checks.txt','slice.txt','shoe05.py']
p=here/'B10_05S.zip'
with zipfile.ZipFile(p, 'w', compression=zipfile.ZIP_DEFLATED) as a:
 for name in files:a.write(here/name,name)
with zipfile.ZipFile(p) as a:assert a.testzip() is None
print('Packaged',len(files),'files, bytes',p.stat().st_size)
