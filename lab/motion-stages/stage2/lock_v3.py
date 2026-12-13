"""Offline planted-sole correction; animation is still the captured motion.
Solver and regression queries use distinct coordinates (inputs, final FK)."""
from decode import *
from scipy.ndimage import median_filter
b=json.loads(Path('../stage1/neutral.json').read_text())
bones=b['joints']; I={a[0]:i for i,a in enumerate(bones)}
H=np.array([a[2] for a in bones]); par=[a[1] for a in bones]
root,q,pre,G,W=target('../stage1/neutral.json')
def fk(root,q):
 mat=R.from_quat(q.reshape(-1,4)).as_matrix().reshape(len(bones),N,3,3)
 points=[];world=[]
 for j,p in enumerate(par):
  points.append(root.copy() if p<0 else points[p]+world[p]@(H[j]-H[p]))
  world.append(mat[j] if p<0 else world[p]@mat[j])
 return np.asarray(points),np.asarray(world)
def spans(mask,mins=5):
 edges=np.flatnonzero(np.diff(np.r_[False,mask,False]))
 return [(int(a),int(z)) for a,z in zip(edges[::2],edges[1::2]) if z-a>=mins]
def unit0(x):return x/max(1e-12,np.linalg.norm(x))
def swing(old,new,mat):
 aa=unit0(old);bb=unit0(new);c=np.cross(aa,bb); d=np.dot(aa,bb)
 if np.linalg.norm(c)<1e-10:return mat
 return R.from_rotvec(unit0(c)*np.arctan2(np.linalg.norm(c),d)).as_matrix()@mat
def ease(t):
 t=np.clip(t,0,1);return t*t*(3-2*t)
def key(side):return [I[side+n] for n in ('UpLeg','Leg','Foot','ToeBase')]
# Source capture independently labels contact: heel, flat, or forefoot. No label
# is manufactured from the corrected data; ambiguous phases are counted separately.
def srcmarks(side):
 ank=J[side+'Ankle']; toe=J[side+'Toe']; r=S[ank]
 inv=np.array([0.,-.100,.064]); rear=P[ank]+r@inv
 front=P[toe]+S[toe]@np.array([0.,-.012,-.018])
 return np.stack((rear,front))
def labels(side):
 pts=srcmarks(side)
 speed=np.linalg.norm(np.gradient(pts[:,:,[0,2]],dt,axis=1),axis=-1)
 low=pts[:,:,1]-np.quantile(pts[:,:,1],.04,axis=1)[:,None]
 pitch=pts[0,:,1]-pts[1,:,1]
 masks=(low<.035)&(median_filter(speed,size=(1,5))<.58)
 masks[0]&=(pitch<.023)
 masks[1]&=(pitch>-.023)
 masks=np.array([np.logical_or.reduce([(np.arange(N)>=a)&(np.arange(N)<z) for a,z in spans(m)],axis=0) if spans(m) else np.zeros(N,dtype=bool) for m in masks])
 return masks, pts
def local_marks(side):
 # Sole zones use original weighted topological samples rather than ankle center.
 foot,toe=key(side)[2:]
 vs=np.array(b['positions']).reshape(-1,3); idx=np.array(b['skinIndex']).reshape(-1,4); weights=np.array(b['skinWeight']).reshape(-1,4)
 loc=[]
 for j,heel in [(foot,True),(toe,False)]:
  mask=((weights*(idx==j)).sum(axis=1)>.85) & (vs[:,1]<.022)
  cand=vs[mask]; z=np.quantile(cand[:,2],.72 if heel else .35)
  cand=cand[(cand[:,2]>=z) if heel else (cand[:,2]<=z)]
  loc.append(cand.mean(axis=0)-H[j])
 return np.array(loc)
def marker(G,W,side):
 i,j=key(side)[2:]
 a,z=local_marks(side)
 return np.stack([G[i]+W[i]@a,G[j]+W[j]@z])
def adjust(inroot,inq,locked=True):
 pos,world=fk(inroot,inq)
 baseP=pos.copy(); baseW=world.copy(); dst=inq.copy(); info={}; changes=[]
 for side in ('Left','Right'):
  j,k,a,z=key(side); guards,_=labels(side); p=marker(pos,world,side)
  correction=np.zeros((N,2)); totals=np.zeros(N); weights=np.zeros((2,N)); vectors=np.zeros((2,N,2)); loc=local_marks(side)
  for m,mask in enumerate(guards):
   for s,e in spans(mask):
    anchor=np.median(p[m,s:min(e,s+4)][:,[0,2]],axis=0)
    # Tapers outside core; preserve the sourced heel-to-toe transition.
    for t in range(max(0,s-4),min(N,e+4)):
     alpha=ease(min((t-s+5)/5,(e+4-t)/5))
     d=anchor-p[m,t,[0,2]]
     correction[t]+=d*alpha;totals[t]+=alpha;weights[m,t]=alpha;vectors[m,t]=d
  correction/=np.maximum(1,totals)[:,None]
  upper=np.linalg.norm(H[k]-H[j]); lower=np.linalg.norm(H[a]-H[k])
  for t,c in enumerate(correction):
   if not locked or totals[t]<1e-7:continue
   hip,kn,ank=pos[[j,k,a],t]
   # Solve both anchors as points on one rigid sole transform, not as two
   # separate ankle translations. Keep pitch/yaw/roll inside an 8° trust region.
   # When only one anchor is active, preserve the original foot rotation.
   rot=np.zeros(3)
   if min(weights[:,t])>1e-6:
    D=p[1,t]-p[0,t]
    Jx=np.cross(np.eye(3),D).T[[0,2]]
    delta=vectors[1,t]-vectors[0,t]
    confidence=min(weights[:,t])
    rot=confidence*np.linalg.solve(Jx.T@Jx+.008*np.eye(3),Jx.T@delta)
    rot*=min(1,np.radians(8)/max(1e-12,np.linalg.norm(rot)))
   rotmat=R.from_rotvec(rot).as_matrix()
   offsets=(p[:,t]-ank)@(rotmat-np.eye(3)).T
   c=np.sum(weights[:,t,None]*(vectors[:,t]-offsets[:,[0,2]]),axis=0)/max(1.,totals[t])
   c=c*min(1,.09/max(1e-12,np.linalg.norm(c)))
   end=ank+np.array([c[0],0,c[1]])
   v=end-hip; l=np.linalg.norm(v);axis=unit0(v)
   dist=np.clip(l,abs(upper-lower)+1e-4,upper+lower-2e-4)
   # Project XZ toward the nearest reachable ankle, preserving its Y.
   # A leg at extension has limited XZ freedom; do not drop the correction abruptly.
   if l>dist:
    v_xz=v[[0,2]]
    limit=np.sqrt(max(0.,dist**2-v[1]**2))
    ext=np.linalg.norm(v_xz)
    if ext>1e-9:
     v[[0,2]]*=min(1,limit/ext)
     axis=unit0(v);dist=np.linalg.norm(v)
   if dist<1e-8:continue
   pole=kn-hip;pole-=axis*np.dot(axis,pole);pole=unit0(pole)
   if np.linalg.norm(pole)<.9:continue
   along=(upper**2-lower**2+dist**2)/(2*dist)
   knee=hip+along*axis+np.sqrt(max(0,upper**2-along**2))*pole
   ankle=hip+dist*axis
   A=swing(kn-hip,knee-hip,world[j,t]); B=swing(ank-kn,ankle-knee,world[k,t])
   dst[j,t]=R.from_matrix(world[par[j],t].T@A).as_quat()
   dst[k,t]=R.from_matrix(A.T@B).as_quat()
   dst[a,t]=R.from_matrix(B.T@rotmat@world[a,t]).as_quat()
  info[side]={'ref':guards,'weights':weights,'base':p}
 outP,outW=fk(inroot,dst)
 for side,d in info.items():d['post']=marker(outP,outW,side)
 return dst,info,(baseP,baseW,outP,outW)
def result(inroot,inq):
 out,marks,states=adjust(inroot,inq)
 a,aw,z,zw=states; report=[]; active=np.zeros(N,dtype=bool)
 for side,o in marks.items():
  active|=o['ref'].any(axis=0)
  for k,n in enumerate(('heel','toe')):
   for s,e in spans(o['ref'][k]):
    def measure(array):
     x=array[k,s:e][:,[0,2]]
     delta=np.linalg.norm(x-x[0],axis=-1)
     return float(1000*max(delta)),int(delta.argmax()+s+start)
    drift0,fr0=measure(o['base']);drift1,fr1=measure(o['post'])
    report.append([side,n,s+start,e+start-1,round(drift0,2),round(drift1,2),fr1])
 def steps(Q):
  d=np.abs((Q[:,1:]*Q[:,:-1]).sum(axis=-1))
  return np.degrees(2*np.arccos(np.clip(d,0,1)))
 B=steps(inq);F=steps(out);extra=np.max(F-B)
 seg=max(np.max(np.abs(np.linalg.norm(z[i]-z[p],axis=1)-np.linalg.norm(H[i]-H[p]))) for i,p in enumerate(par) if p>=0)
 def errlen():
  return np.linalg.norm(z-a,axis=-1)
 def marker_displacement_stance():
  return float(np.max(errlen())*1000)
 def ratio():
  return round(float(active.mean()),3)
 return out,marks,report,{'unclassified_frames':int((~active).sum()),'coverage':ratio(),'max_added_rotation_per_frame_deg':round(float(extra),2),
                         'max_joint_displacement_mm':round(marker_displacement_stance(),2),'bone_length_residual_mm':float(seg*1000)}
out,marks,report,stats=result(root,q)
def arr(a):return np.array(a,dtype=float).round(7).tolist()
payload={'dt':dt,'start':start,'end':end,'source':Path(sys.argv[1]).stem,'root':arr(root),'a':arr(q),'b':arr(out),'contacts':report,'stats':stats,
 'check':{'left':marks['Left']['ref'].sum(axis=0).tolist(),'right':marks['Right']['ref'].sum(axis=0).tolist()},
 'markers':{side:{name:arr(m[name]) for name in ('base','post','ref')} for side,m in marks.items()}}
if len(sys.argv)>4:Path(sys.argv[4]).write_text(json.dumps(payload,separators=(',',':')))
print(sys.argv[1],start,end,stats)
for row in report:print(*row)
