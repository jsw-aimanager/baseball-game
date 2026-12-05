from pathlib import Path
import numpy as np,json
from PIL import Image
from scipy.spatial import cKDTree
import argparse
p=argparse.ArgumentParser();p.add_argument('--source',type=Path,required=True);args=p.parse_args();root=args.source;v=[];uv=[];mapping={}
for line in (root/'textured.obj').read_text().splitlines():
 a=line.split()
 if not a:continue
 if a[0]=='v':v.append(list(map(float,a[1:4])))
 elif a[0]=='vt':uv.append(list(map(float,a[1:3])))
 elif a[0]=='f':
  for item in a[1:]:
   ids=item.split('/');mapping.setdefault(int(ids[0])-1,int(ids[1])-1)
v=np.array(v);uv=np.array(uv);center=np.linalg.lstsq(np.column_stack((2*v,np.ones(len(v)))),(v*v).sum(1),rcond=None)[0][:3]
r=np.linalg.norm(v-center,axis=1);dirs=(v-center)/r[:,None];tex=np.asarray(Image.open(root/'texture_map.png').convert('RGB'))
ids=np.array(list(mapping));coord=uv[[mapping[i] for i in ids]];xy=np.clip((coord*np.array([tex.shape[1],-tex.shape[0]])+np.array([0,tex.shape[0]])).astype(int),0,tex.shape[0]-1)
rgb=tex[xy[:,1],xy[:,0]].astype(float);red=(rgb[:,0]>70)&(rgb[:,0]>1.45*rgb[:,1])&(rgb[:,0]>1.35*rgb[:,2]);white=(rgb.min(1)>135)&(rgb.max(1)-rgb.min(1)<55)
redids=ids[red][::max(1,red.sum()//300)];whiteids=ids[white];tree=cKDTree(dirs[whiteids]);result={}
for lower,upper in [(.5,1.0),(1.,2.),(2.,3.)]:
 differences=[]
 for i in redids:
  near=tree.query_ball_point(dirs[i],upper/36.5)
  near=np.array(near,dtype=int);dist=np.linalg.norm(dirs[whiteids[near]]-dirs[i],axis=1)*36.5
  near=near[dist>=lower]
  if len(near)>=5:differences.append((r[i]-np.median(r[whiteids[near]]))*1000)
 result[str((lower,upper))]={'n':len(differences),'medianMm':float(np.median(differences)),'p05p95Mm':np.percentile(differences,[5,95]).tolist()}
Path(__file__).with_name('height512-check.json').write_text(json.dumps(result,indent=2));print(result)
