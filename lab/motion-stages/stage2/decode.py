"""Stage 1 only. Decode captured local channels, map world rotations with static
bind-basis corrections, reconstruct target locals. No IK nor animation blending."""
import re,json,hashlib,sys
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation as R
a=Path(sys.argv[1]).read_text()
header,data=a.split('MOTION\n')
tokens=iter(re.findall(r'[{}]|[^\s{}]+',header)); assert next(tokens)=='HIERARCHY'
names=[]; parents=[]; offsets=[]; channels=[]
def parse(p):
 kind=next(tokens); name=next(tokens)
 if kind=='End': assert name=='Site';name=names[p]+'_tip'
 else: assert kind in ('ROOT','JOINT')
 j=len(names);names.append(name);parents.append(p);assert next(tokens)=='{'
 assert next(tokens)=='OFFSET';offsets.append([float(next(tokens))*.01 for _ in range(3)])
 channels.append([])
 if kind!='End':assert next(tokens)=='CHANNELS';channels[j]=[next(tokens) for _ in range(int(next(tokens)))]
 while True:
  t=next(tokens)
  if t=='}':break
  # prepend consumed token by using nested function with kind argument via iterator
  prepend(t,j)
def prepend(t,j):
 global tokens
 import itertools
 tokens=itertools.chain([t],tokens);parse(j)
parse(-1)
meta,dt,*vals=data.splitlines();dt=float(dt.split(':')[1]); x=np.loadtxt(vals)
assert len(x)==int(meta.split(':')[1]) and x.shape[1]==sum(map(len,channels))
start,end=map(int,sys.argv[2:4])
x=x[start:end+1];N=len(x)
M=np.diag([1.,1.,-1.])  # preserve anatomical left +X, Y up; source +Z forward
# Remove common capture-plane yaw for display only, preserve changes through the clip.
d=M@(x[-1,:3]-x[0,:3]); yaw=R.from_euler('y',np.arctan2(d[0],-d[2])).as_matrix()
J={n:i for i,n in enumerate(names)}
S=[];P=[];rest=[];k=0
for j,(p,ch,off) in enumerate(zip(parents,channels,offsets)):
 if j==0:
  assert ch[:3]==['Xposition','Yposition','Zposition']; t=x[:,:3]*.01; k+=3; ch=ch[3:]
 if ch:
  assert all(c.endswith('rotation') for c in ch)
  rot=R.from_euler(''.join(c[0] for c in ch),x[:,k:k+3],degrees=True).as_matrix();k+=3
 else:rot=np.repeat(np.eye(3)[None],N,axis=0)
 S.append(rot if p<0 else S[p]@rot)
 P.append(t if p<0 else P[p]+S[p]@off);rest.append(np.asarray(off)+(0 if p<0 else rest[p]))
S=np.array(S);P=np.array(P); rest=np.array(rest); assert k==x.shape[1]
S=(yaw@M)@S@M
P=P@(yaw@M).T; P-=P[0,0]*[1,0,1]
floor=np.quantile(P[[J['LeftToe_tip'],J['RightToe_tip']],:,1],.02)
P[:,:,1]-=floor
rest=rest@M
mapping=dict(Hips='Hips',Spine='Chest',Spine1='Chest2',Spine2='Chest4',Neck='Neck',Head='Head')
for side in ('Left','Right'):
 for to,src in zip(('Shoulder','Arm','ForeArm','Hand','UpLeg','Leg','Foot','ToeBase'),('Collar','Shoulder','Elbow','Wrist','Hip','Knee','Ankle','Toe')):
  mapping[side+to]=side+src
def unit(v):return v/np.linalg.norm(v,axis=-1,keepdims=True)
def basis(primary,ref):
 u=unit(primary); v=unit(ref-u*np.dot(ref,u));return np.column_stack((u,v,np.cross(u,v)))
def angle(a,b): return np.degrees(np.arccos(np.clip((unit(a)*unit(b)).sum(axis=-1),-1,1)))
def report(pos,W):
 result={}
 for side in ('Left','Right'):
  def bend(a,b,c):return angle(pos[b]-pos[a],pos[c]-pos[b])
  for joint,chain in [('knee',['UpLeg','Leg','Foot']),('elbow',['Arm','ForeArm','Hand'])]:
   ang=bend(*(side+c for c in chain));result[side+joint]=[round(float(v),2) for v in (min(ang),max(ang))]
 return result
sourcePos={side+tn:P[J[side+sn]] for side in ('Left','Right') for tn,sn in zip(('UpLeg','Leg','Foot','Arm','ForeArm','Hand'),('Hip','Knee','Ankle','Shoulder','Elbow','Wrist'))}
def directional(pos, W, bind, I, target_names):
 # Sign relative to the proximal segment's captured flex direction, not a medical ROM.
 out={}
 for side in ('Left','Right'):
  for joint,chain,fr in [('knee',('UpLeg','Leg','Foot'),np.array([0.,0.,1.])),('elbow',('Arm','ForeArm','Hand'),np.array([0.,0.,-1.]))]:
   i,j,k=[I[side+x] for x in chain]
   u=unit(pos[j]-pos[i]);v=unit(pos[k]-pos[j])
   f=W[i]@fr
   if target_names:
    # Use the same static calibration as in the target sampler.
    d=bind[j]-bind[i]
    ref=(bind[k]-bind[j] if joint=='elbow' else np.array([0.,0.,-1.]))
    sourceAxis=np.array([1. if side=='Left' else -1.,0.,0.]) if joint=='elbow' else np.array([0.,-1.,0.])
    srcRef=np.array([0.,0.,-1.]);f=W[i]@(basis(d,ref)@basis(sourceAxis,srcRef).T@fr)
   f=unit(f-u*(u*f).sum(axis=1,keepdims=True))
   signed=np.degrees(np.arctan2((v*f).sum(axis=1),(v*u).sum(axis=1)))
   out[side+joint]=[float(np.round(v,2)) for v in (signed.min(),signed.max())]
   out[side+joint+'_reverse_over_5deg_frames']=(np.flatnonzero(signed < -5.)+start).tolist()
 return out
def target(filename):
 b=json.loads(Path(filename).read_text()); bs=b['joints']; I={j[0]:i for i,j in enumerate(bs)}
 H=np.array([j[2] for j in bs]);W=[];G=[];q=[]
 scale=np.mean([np.linalg.norm(H[I[s+'UpLeg']]-H[I[s+'Leg']])+np.linalg.norm(H[I[s+'Leg']]-H[I[s+'Foot']]) for s in ('Left','Right')])/(.437439+.432142)
 # Scale root offsets once to the receiver's leg length; no foot IK in this test.
 for i,(n,p,h,tail) in enumerate(bs):
  root=n=='Hips'; sid=n[:4] if n.startswith('Left') else n[:5]; ext=n[len(sid):]
  w=S[J[mapping[n]]].copy() if n in mapping else W[p]
  if n in mapping and sid in ('Left','Right'):
   step={'Arm':('ForeArm','Elbow'),'ForeArm':('Hand','Wrist'),'Hand':(None,'Wrist_tip'),'UpLeg':('Leg','Knee'),'Leg':('Foot','Ankle'),'Foot':('ToeBase','Toe'),'ToeBase':(None,'Toe_tip')}
   if ext in step:
    child,srcEnd=step[ext]; td=(H[I[sid+child]] if child else np.asarray(tail))-H[i]
    sd=rest[J[sid+srcEnd]]-rest[J[mapping[n]]]
    ref=np.array([0.,0.,-1.]); tref=np.array([0.,0.,-1.])
    if ext in ('Foot','ToeBase'):ref=tref=np.array([0.,1.,0.])
    if ext in ('Arm','ForeArm','Hand'):
     # Source rest straight T arms; source forward in anatomical T plane.
     # Use native elbow bend direction as target's corresponding second axis.
     upper=unit(H[I[sid+'ForeArm']]-H[I[sid+'Arm']]); lower=unit(H[I[sid+'Hand']]-H[I[sid+'ForeArm']])
     tref=lower if ext=='Arm' else -upper if ext=='ForeArm' else lower
     if ext=='Hand':tref=np.cross(upper,lower); ref=np.array([0.,-1.,0.]) 
    w=w@basis(sd,ref)@basis(td,tref).T
  W.append(w)
  if root: g=P[0]*scale
  else:g=G[p]+W[p]@(H[i]-H[p])
  G.append(g)
  local=w if root else W[p].transpose(0,2,1)@w
  qs=R.from_matrix(local).as_quat()
  for j in range(1,N):
   if np.dot(qs[j-1],qs[j])<0:qs[j]*=-1
  q.append(qs)
 G=np.asarray(G)
 err=max(np.max(np.abs(np.linalg.norm(G[i]-G[p],axis=1)-np.linalg.norm(H[i]-H[p]))) for i,(_,p,*_) in enumerate(bs) if p>=0)
 # Computational continuity check; gate does not certify anatomical range on its own.
 dq=np.abs((np.asarray(q)[:,1:]*np.asarray(q)[:,:-1]).sum(axis=-1))
 speed=np.degrees(2*np.arccos(np.clip(dq,0,1)))
 contact={side: {'toeMinY_mm_before_floor_fit':round(1000*float(np.min(G[I[side+'ToeBase'],:,1])),1)} for side in ('Left','Right')}
 # Align plate to bind the viewport to captured support: constant trans only, ALL frames same.
 heights=[]
 for side in ('Left','Right'):
  i=I[side+'ToeBase']; ids=np.asarray(b['skinIndex']).reshape(-1,4); weights=np.asarray(b['skinWeight']).reshape(-1,4)
  v=np.asarray(b['positions']).reshape(-1,3); foot=I[side+'Foot']; sel=(np.sum(weights*((ids==i)|(ids==foot)),axis=1)>.98)&(v[:,1]<.025)
  pp=v[sel]; vi=ids[sel]; ww=weights[sel]
  sk=np.zeros((len(pp),N,3))
  for k in range(4):
   for j in np.unique(vi[:,k]):
    si=vi[:,k]==j
    sk[si]+=ww[si,k,None,None]*(np.einsum('fij,vj->vfi',W[j],pp[si]-H[j])+G[j])
  heights.append(sk[:,:,1].min(axis=0))
 off=float(np.quantile(np.minimum(*heights),.03))
 p=P[0]*scale; p[:,1]-=off
 metrics={'segment_error_mm':err*1000,'max_local_step_deg':float(speed.max()),'fastest_joint':bs[np.unravel_index(speed.argmax(),speed.shape)[0]][0],
          'knees_elbows':report(dict(zip(I,G)),W),'signed_flex':directional(G,np.array(W),H,I,True),'toe_floor':contact,'sole_floor_minmax_mm':[round(float(v*1000),2) for v in (np.minimum(*heights).min()-off,np.minimum(*heights).max()-off)],
          'height_m':round(max(b['positions'][1::3])-min(b['positions'][1::3]),5),
          'arm_m':round(sum(np.linalg.norm(H[I['Left'+bb]]-H[I['Left'+aa]]) for aa,bb in [('Arm','ForeArm'),('ForeArm','Hand')]),5)}
 return p, np.array(q), metrics, G, np.array(W)
