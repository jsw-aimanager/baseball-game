from pathlib import Path
import numpy as np,json,hashlib
from PIL import Image
import argparse
a=argparse.ArgumentParser();a.add_argument('--source',type=Path,required=True);a.add_argument('--archive',type=Path,required=True);args=a.parse_args()
root=Path(__file__).resolve().parent;v=[];uv=[];faces=[]
for line in (args.source/'textured.obj').read_text().splitlines():
 a=line.split()
 if not a:continue
 if a[0]=='v':v.append(list(map(float,a[1:4])))
 if a[0]=='vt':uv.append(list(map(float,a[1:3])))
 if a[0]=='f':faces.append([[int(n.split('/')[0])-1,int(n.split('/')[1])-1] for n in a[1:]])
v=np.array(v);uv=np.array(uv)
center=np.linalg.lstsq(np.column_stack((2*v,np.ones(len(v)))),(v*v).sum(1),rcond=None)[0][:3]
r=np.linalg.norm(v-center,axis=1)
tex=np.asarray(Image.open(args.source/'texture_map.png').convert('RGB'));H,W=tex.shape[:2]
mask=(tex[:,:,0]>70)&(tex[:,:,0]>tex[:,:,1]*1.45)&(tex[:,:,0]>tex[:,:,2]*1.35)
# Uniform atlas sampling, followed by triangle barycentric inversion.
points=[];errors=[];used=set()
for face in faces:
 ids=np.array(face);tri=uv[ids[:,1]]*np.array([W,-H])+np.array([0,H])
 lo=np.maximum(0,np.floor(tri.min(0)).astype(int));hi=np.minimum([W-1,H-1],np.ceil(tri.max(0)).astype(int))
 if np.any(hi<lo):continue
 xx,yy=np.meshgrid(np.arange((lo[0]//4+1)*4,hi[0]+1,4),np.arange((lo[1]//4+1)*4,hi[1]+1,4))
 xx=xx.ravel();yy=yy.ravel();sel=mask[yy,xx];xx=xx[sel];yy=yy[sel]
 if not len(xx):continue
 M=np.column_stack((tri[0]-tri[2],tri[1]-tri[2]))
 if abs(np.linalg.det(M))<1e-8:continue
 b=(np.column_stack((xx+.5,yy+.5))-tri[2])@np.linalg.inv(M).T
 weights=np.column_stack((b,1-b.sum(1)));ok=(weights>=-1e-7).all(1)
 for xy,weight in zip(zip(xx[ok],yy[ok]),weights[ok]):
  if xy in used:continue
  used.add(xy);p=weight@v[ids[:,0]]-center;p/=np.linalg.norm(p)
  points.append(p)
  # UV inversion must reproduce the original sample's screen-independent position.
  errors.append(np.linalg.norm(weight@tri-np.array(xy)-.5))
pts=np.array(points)
out=root;out.mkdir(parents=True,exist_ok=True)
(out/'olb3-red.json').write_text(json.dumps({'points':np.round(pts,6).tolist()},separators=(',',':')))

report={'sourceSHA256':hashlib.sha256((args.archive).read_bytes()).hexdigest(),'vertices':len(v),'faces':len(faces),'points':len(pts),'sourceCenter':center.tolist(),'bounds':np.ptp(v,axis=0).tolist(),'fitRadiusMedian':float(np.median(r)),'radialResidualRMS':float(np.sqrt(np.mean((r-np.median(r))**2))),'uvRoundtripMaxPx':max(errors),'unitDirectionMaxError':float(abs(np.linalg.norm(np.round(pts,6),axis=1)-1).max())}
(out/'measurement.json').write_text(json.dumps(report,indent=2));print(report)
