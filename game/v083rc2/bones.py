import json,numpy as np,re
from pathlib import Path
from collections import Counter
a=json.loads(Path('game/v0731/mpfb-player.json').read_text('utf8'))
F=np.array(a['faces']).reshape(-1,3);idx=np.array(a['skinIndex']).reshape(-1,4);wt=np.array(a['skinWeight']).reshape(-1,4)
pos=np.array(a['positions']).reshape(-1,3)*.96
P=np.column_stack([pos,np.ones(len(pos))])
names=[a['joints'][v][0] for v in idx[:,0]]
def flag(regex):return np.array([bool(re.search(regex,n)) for n in names])
F=F[~flag('^LeftHand')[F].all(axis=1)]
torso=F[flag('Spine|Hips')[F].all(axis=1)]
def rays(tris,start,direction):
 p,q,r=tris.transpose(1,0,2);u=q-p;v=r-p;h=np.cross(direction,v);det=(u*h).sum(1)
 inv=1/np.where(abs(det)<1e-12,1,det);s=start-p;alpha=(s*h).sum(1)*inv;k=np.cross(s,u)
 beta=(k*direction).sum(1)*inv;t=(v*k).sum(1)*inv
 return np.count_nonzero((abs(det)>1e-12)&(alpha>=0)&(beta>=0)&(alpha+beta<=1)&(t>0)&(t<1))
base=Path('rc2logs')
for version in ['rc1','release']:
 d=json.loads((base/(version+'-fps.json')).read_text())
 if version=='rc1':faces=F[(flag('Arm$|Hand')&(abs(pos[:,0])>.155*.96))[F].all(axis=1)]
 else:
  faces=F[~flag('Head|Neck')[F].any(axis=1)]
  cap=json.loads(Path('cap2.json').read_text())
  faces=np.concatenate([faces,np.array(cap).reshape(-1,3)])
 edges=np.sort(np.concatenate([faces[:,[0,1]],faces[:,[1,2]],faces[:,[2,0]]]),axis=1)
 edges,n=np.unique(edges,axis=0,return_counts=True)
 shoulder=np.unique(edges[(n==1)&flag('Arm$|Shoulder|Spine')[edges].any(axis=1)])
 print(version,len(shoulder),len(faces),flush=True)
 stats=[]
 for row in d['frames']:
  bones=np.array(row['bones']).reshape(-1,4,4)
  w=sum(np.einsum('ni,nij->nj',P,bones[idx[:,i]])*wt[:,i,None] for i in range(4))
  eye=w@np.array(row['viewMatrix']).reshape(4,4)
  depth=-eye[:,2];near=row.get('near',d['near']);h=np.tan(np.deg2rad(d['fov']/2));scale=np.array([16/9*h,h])
  l,r=edges[((depth[edges[:,0]]<near)!=(depth[edges[:,1]]<near))].T
  crossings=eye[l,:2]+((near-depth[l])/(depth[r]-depth[l]))[:,None]*(eye[r,:2]-eye[l,:2])
  clip=np.sum((abs(crossings)<scale*near).all(axis=1))
  seam=np.sum((depth[shoulder]>near)&(abs(eye[shoulder,:2])<depth[shoulder,None]*scale).all(axis=1))
  hits=[]
  for side in ['Left','Right']:
   def joint(suffix):
    j=next(i for i,v in enumerate(a['joints']) if v[0]==side+suffix)
    return (np.r_[np.array(a['joints'][j][2])*.96,1]@bones[j])[:3]
   origin=joint('ForeArm');end=joint('Hand')
   hits.append(rays(w[torso,:3],origin,end-origin))
    # Count front-facing triangles crossed by the near plane in the viewport.
  subset=faces[(depth[faces].min(1)<near)&(depth[faces].max(1)>near)]
  front=0
  for tri in subset:
   p,q,r=eye[tri,:3]
   if np.dot(np.cross(q-p,r-p),p)>=0:continue
   for i,j in zip(tri,np.roll(tri,-1)):
    if (depth[i]<near)==(depth[j]<near):continue
    xy=eye[i,:2]+(near-depth[i])/(depth[j]-depth[i])*(eye[j,:2]-eye[i,:2])
    if (abs(xy)<near*scale).all():front+=1;break
  stats.append([row['section'],row['sim'],int(clip),int(seam),*hits,front])
 (base/(version+'-analysis.json')).write_text(json.dumps(stats))
 print(len(stats),[Counter(s[0] for s in stats if s[i]) for i in range(2,7)],flush=True)