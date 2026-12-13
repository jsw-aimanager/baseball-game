import fitz,numpy as np,csv,json, hashlib
from pathlib import Path
d=Path('.')
doc=fitz.open(d/'lyu.pdf');draw=doc[4].get_drawings()
fig={'two':(147.4,473.77,305.,460.89,360.,336.,[428.88,437.84,446.79,455.75]),'four':(150.26,476.55,535.79,678.20,180.,338.61,[640.27,648.,655.74,663.47])}
colors=[(.93,.49,.19),(.69,.70,.71),(1.,.75,.06),(.36,.61,.83)]
sr=[.05,.10,.15,.20];out=[];fits=[];summary=[]
for key,(x0,x1,y0,y1,sweep,lx,ly) in fig.items():
 for s,color,lgy in zip(sr,colors,ly):
  matches=[a for a in draw if a['fill'] and np.linalg.norm(np.array(a['fill'])-color)<.024 and y0-.5<=a['rect'].y0<=a['rect'].y1<=y1+.5]
  to_x=lambda v:(v-x0)/(x1-x0)*sweep
  to_y=lambda v:50-100*(v-y0)/(y1-y0)
  markers=[]
  for a in matches:
   r=a['rect'];x,y=(r.x0+r.x1)/2,(r.y0+r.y1)/2
   if not (4<r.width<6 and 4<r.height<6 and len(a['items'])==4 and x0-1<x<x1+1):continue
   if abs(x-lx)<.06 and abs(y-lgy)<.06:continue
   if any(abs(x-u)<.03 and abs(y-v)<.03 for u,v in markers):continue
   markers.append((x,y));out.append([key,s,to_x(x),to_y(y)])
  curves=[a for a in matches if a['rect'].width>300 and len(a['items'])>80]
  assert len(curves)==1,(key,s,len(curves))
  path=curves[0]['items'];lines=[]
  for op,*pts in path:
   if op=='l':lines.append(pts)
   elif op=='c':
    x=[(v.x,v.y) for v in pts]
    v=np.linspace(0,1,25)[:,None];a=(1-v)**3*np.array(x[0])+3*(1-v)**2*v*np.array(x[1])+3*(1-v)*v**2*np.array(x[2])+v**3*np.array(x[3])
    lines.extend((fitz.Point(*z),fitz.Point(*w)) for z,w in zip(a[:-1],a[1:]))
  yy=[]
  for phase in np.arange(.25,sweep,.5):
   X=x0+phase/sweep*(x1-x0);y=[]
   for u,v in lines:
    if min(u.x,v.x)<=X<max(u.x,v.x):y.append(u.y+(X-u.x)/(v.x-u.x)*(v.y-u.y))
   assert len(y)>=2
   yy.append(to_y(np.mean(y)));fits.append([key,s,phase,yy[-1]])
  summary.append(dict(grip=key,s=s,nPlotted=len(markers),rawMin=float(min(to_y(y) for x,y in markers)),rawMax=float(max(to_y(y) for x,y in markers)),rawNegative=sum(to_y(y)<0 for x,y in markers),curveMean=float(np.mean(yy)),curveMin=float(np.min(yy)),curveMax=float(np.max(yy)),curveNegativeFraction=float(np.mean(np.array(yy)<0))))
print(json.dumps({'source':'https://baseball.physics.illinois.edu/LyuDragLiftSpin.pdf','sha256':hashlib.sha256((d/'lyu.pdf').read_bytes()).hexdigest(),'PDFpage':5,'figure':7,'summary':summary},indent=2))
