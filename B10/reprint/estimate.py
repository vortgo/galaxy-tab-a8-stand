import make,sys
from pathlib import Path
make.dest=Path('/tmp/b10-estimate')
make.dest.mkdir(exist_ok=True)
i=int(sys.argv[1])
name,items=list(make.lay.layouts.items())[i]
items=[r for r in items if int(r[0])>10 and r[0]!='13']
make.produce('B10_03G_Estimate_'+name,items,foot=True)
