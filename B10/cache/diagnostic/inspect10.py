from qc10 import *
for pair in sys.argv[1:]:
 i,j=pair[:2],pair[2:]
 p=at(q=90)
 a=moved(shape(i),np.eye(4));b1=moved(shape(j),np.linalg.inv(p[i])@p[j])
 for s in a.intersect(b1).Solids():
    r=s.BoundingBox()
    print(i,j,round(s.Volume(),5),[round(getattr(r,k+e),3) for k in 'xyz' for e in ('min','max')])
