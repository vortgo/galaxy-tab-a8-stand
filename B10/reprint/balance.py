from tall import *
long=ts['02']
for hi,rail,weight in [(200,orig,245.43),(240,long,float(sys.argv[1]))]:
 ts['02']=rail
 grams={}
 for layout,mass in zip(list(make.lay.layouts.values())[1:],[weight,206.96,73.95,33.8,32.79,11.75]):
  ids=[k for k,x,y in layout]
  total=sum(ts[k].volume for k in ids)
  for k in ids:grams[k]=mass*ts[k].volume/total
 mass=sum(grams.values())+508
 centers={k:np.r_[ts[k].center_mass,1]*g for k,g in grams.items()}
 centers['case']=np.array([0,0,3.45,1])*508
 rows=[]
 corners=ts["case"].bounding_box.vertices
 for h in range(120,hi+1,4):
  for t in range(0,46,5):
   for q in ([0] if h<148 else [0,90] if h<172 else range(0,91,5)):
    p=at(h,t,q)
    x,y,z,_=sum(p[k]@r for k,r in centers.items())/mass
    top=(corners@p['case'][2,:3]).max()+p['case'][2,3]
    front=87.15+y;back=59.15-y;side=67.15-abs(x)
    rows.append([h,t,q,x,y,z,top,front,back,side,min(front,back,side),back*mass*.00981/top,side*mass*.00981/top,front*mass*.00981/top])
 a=np.array(rows)
 np.savetxt(out/f'cg{hi}.csv',a,delimiter=',',header='h,t,q,x,y,z,top,front,back,side,margin,force_back,force_side,force_front',fmt='%.4f')
 print(hi,mass,len(a),a.min(0).round(2),a.max(0).round(2))
 for j in (11,12,13):
  u=a[(a[:,2]==0)|(a[:,2]==90)]
  print(j,u[u[:,j].argmin()].round(2))
 print(a[(a[:,0]==hi)&(a[:,2]==90)&((a[:,1]==0)|(a[:,1]==45))].round(2))
