"""Offline planted-sole correction; animation is still the captured motion.
Solver and regression queries use distinct coordinates (inputs, final FK)."""
from decode import *
from scipy.ndimage import median_filter
from support_phase import owner_from_source,target_offsets
from support_bound import bounded_offsets
from shared_pelvis import needed_lowering,shared_profile
import os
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
 inputs={}; req=[]
 for side in ('Left','Right'):
  j,k,a,z=key(side); guards,src=labels(side); p=marker(pos,world,side)
  owners=owner_from_source(guards,src,dt)
  correction,weights,anchors=target_offsets(owners,p)
  proposed=correction.copy()
  if os.environ.get("TARGETS")=="legacy":
   tot=np.zeros(N); cor=np.zeros((N,2))
   for m,mask in enumerate(guards):
    for lf,rt in spans(mask):
     anchor=np.median(p[m,lf:min(rt,lf+4)][:,[0,2]],axis=0)
     for t0 in range(max(0,lf-4),min(N,rt+4)):
      g=ease(min((t0-lf+5)/5,(rt+4-t0)/5))
      cor[t0]+=(anchor-p[m,t0,[0,2]])*g;tot[t0]+=g
   correction=cor/np.maximum(1,tot)[:,None]
  else: correction=bounded_offsets(owners,p,correction,anchors)
  correction*=np.minimum(1,.09/np.maximum(1e-12,np.linalg.norm(correction,axis=1)))[:,None]
  upper=np.linalg.norm(H[k]-H[j]);lower=np.linalg.norm(H[a]-H[k])
  goals=pos[a].copy();goals[:,[0,2]]+=correction
  req.append(needed_lowering(pos[j],goals,upper+lower-2e-4))
  inputs[side]=(j,k,a,z,guards,src,p,owners,correction,weights,anchors,proposed,upper,lower)
 drop,required=shared_profile(req,dt)
 shifted_root=inroot.copy();shifted_root[:,1]-=drop
 for side,(j,k,a,z,guards,src,p,owners,correction,weights,anchors,proposed,upper,lower) in inputs.items():
  solves=np.zeros((N,2));requested=correction.copy()
  for t,c in enumerate(correction):
   if not locked or (np.linalg.norm(c)<1e-7 and drop[t]<1e-7):continue

   requested[t]=c
   hip,kn,ank=pos[[j,k,a],t]; oldhip=hip.copy();hip[1]-=drop[t];end=ank+np.array([c[0],0,c[1]])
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
   pole=kn-oldhip;pole-=axis*np.dot(axis,pole);pole=unit0(pole)
   if np.linalg.norm(pole)<.9:continue
   along=(upper**2-lower**2+dist**2)/(2*dist)
   knee=hip+along*axis+np.sqrt(max(0,upper**2-along**2))*pole
   ankle=hip+dist*axis
   solves[t]=(ankle-ank)[[0,2]]
   A=swing(kn-oldhip,knee-hip,world[j,t]); B=swing(ank-kn,ankle-knee,world[k,t])
   dst[j,t]=R.from_matrix(world[par[j],t].T@A).as_quat()
   dst[k,t]=R.from_matrix(A.T@B).as_quat()
   dst[a,t]=R.from_matrix(B.T@world[a,t]).as_quat()
  info[side]={'ref':guards,'weights':weights,'base':p,'owners':owners,'anchors':anchors,'blended':proposed,'corrected':correction,'capped':requested,'solved':solves,'source_marks':src}
 outP,outW=fk(shifted_root,dst)
 for side,d in info.items():d['post']=marker(outP,outW,side)
 return dst,info,(baseP,baseW,outP,outW),shifted_root,drop,required
def result(inroot,inq):
 out,marks,states,shifted,drop,required=adjust(inroot,inq)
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
 # Measure the secondary phase-aware result using predeclared anchors; the frozen
 # 59 original windows above are retained, not replaced by this metric.
 phase=[]; lift=[]
 for side,m in marks.items():
  for j,s,e,anchor in m['anchors']:
   d=np.linalg.norm(m['post'][j,s:e][:,[0,2]]-anchor,axis=1)*1000
   phase.append([side,('heel','toe')[j],start+s,start+e-1,round(float(max(d)),2),int(start+s+np.argmax(d))])
  shift=m['post']-m['base']
  lift.append(float(np.max(np.abs(shift[:,:,1]))*1000))
 return out,marks,report,shifted,{'pelvis_max_mm':float(max(drop)*1000),'pelvis_max_step_mm':float(max(np.abs(np.diff(drop)))*1000),'pelvis_max_second_diff_mm':float(max(np.abs(np.diff(drop,n=2)))*1000),'pelvis_need_max_mm':float(max(required)*1000),'phase_windows':phase,'max_marker_height_change_mm':max(lift),'unclassified_frames' :int((~active).sum()),'coverage':ratio(),'max_added_rotation_per_frame_deg':round(float(extra),2),
                         'max_joint_displacement_mm':round(marker_displacement_stance(),2),'bone_length_residual_mm':float(seg*1000)}
out,marks,report,shifted,stats=result(root,q)
def arr(a):return np.array(a,dtype=float).round(7).tolist()
payload={'dt':dt,'start':start,'end':end,'source':Path(sys.argv[1]).stem,'root':arr(root),'target_root':arr(shifted),'a':arr(q),'b':arr(out),'contacts':report,'stats':stats,'phase':{side:d['owners'].tolist() for side,d in marks.items()},
 'check':{'left':marks['Left']['ref'].sum(axis=0).tolist(),'right':marks['Right']['ref'].sum(axis=0).tolist()},
 'markers':{side:{name:arr(m[name]) for name in ('base','post','ref')} for side,m in marks.items()}}

if os.environ.get('CONTACT_TRACE'):
 def sole_heights(Q,R0):
  XX,WW=fk(R0,Q)
  v=np.asarray(b['positions']).reshape(-1,3); ids=np.asarray(b['skinIndex']).reshape(-1,4)
  wt=np.asarray(b['skinWeight']).reshape(-1,4)
  Y={}
  for side in ('Left','Right'):
   j,a=key(side)[2:]; keep=(v[:,1]<.025)&(np.sum(wt*np.isin(ids,[j,a]),axis=1)>.98)
   assert keep.sum()>20
   vi=ids[keep];w=wt[keep]
   verts=np.einsum('vifk,vi->vfk',np.stack([np.einsum('vfij,vj->vfi',WW[vi[:,k]],v[keep]-H[vi[:,k]])+XX[vi[:,k]] for k in range(4)],axis=1),w)
   Y[side]=verts[:,:,1].min(axis=0)
  return Y
 y0,y1=sole_heights(q,root),sole_heights(out,shifted)
 trace={}
 for side,m in marks.items():
  rows=[]
  p=m['base']; X,_=fk(root,q); hi,kn,an,_=key(side)
  reach=np.linalg.norm(H[hi]-H[kn])+np.linalg.norm(H[kn]-H[an])-2e-4
  for j,k,l,a in m['anchors']:
   for t in range(k,l):
    ideal=a-p[j,t,[0,2]]
    stage=[ideal,m['blended'][t],m['corrected'][t],m['capped'][t],m['solved'][t],(m['post'][j,t]-p[j,t])[[0,2]]]
    ds=np.array(stage)
    v=X[an,t]-X[hi,t]; v[[0,2]]+=ideal
    short=max(0.,abs(v[1])-np.sqrt(max(0.,reach**2-v[0]**2-v[2]**2)))
    rows.append(dict(pelvis_lowering_if_other_leg_ignored_mm=round(float(short*1000),4),f=int(t+start),owner=j,source_height_difference=float(1000*(m['source_marks'][0,t,1]-m['source_marks'][1,t,1])),
     desired_mm=round(float(np.linalg.norm(ds[0])*1000),3),steps_mm=arr(np.linalg.norm(np.diff(ds,axis=0),axis=1)*1000),
     residual_mm=round(float(np.linalg.norm(ds[0]-ds[-1])*1000),3),
     sole_min_y_mm=[round(float(y[t]*1000),3) for y in (y0[side],y1[side])]))
  trace[side]=rows
 Path(os.environ['CONTACT_TRACE']).write_text(json.dumps(trace,separators=(',',':')))
if len(sys.argv)>4:Path(sys.argv[4]).write_text(json.dumps(payload,separators=(',',':')))
print(sys.argv[1],start,end,stats)
for row in report:print(*row)
