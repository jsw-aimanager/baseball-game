from pathlib import Path
s=Path('lock_v4.py').read_text().replace('from support_phase import owner_from_source,target_offsets','from support_phase import owner_from_source,target_offsets\nfrom support_bound import bounded_offsets\nimport os')
s=s.replace('  upper=np.linalg','  proposed=correction.copy()\n  if os.environ.get("BOUND_ACTIVE")=="1": correction=bounded_offsets(owners,p,correction,anchors)\n  solves=np.zeros((N,2)); requested=np.zeros((N,2))\n  upper=np.linalg',1)
s=s.replace('   c=c*min(1,.09/np.linalg.norm(c))','   c=c*min(1,.09/np.linalg.norm(c))\n   requested[t]=c',1)
s=s.replace('   A=swing','   solves[t]=(ankle-ank)[[0,2]]\n   A=swing',1)
s=s.replace("'owners':owners,'anchors':anchors","'owners':owners,'anchors':anchors,'blended':proposed,'corrected':correction,'capped':requested,'solved':solves,'source_marks':src")
s=s.replace("if len(sys.argv)>4:",'''
if os.environ.get('CONTACT_TRACE'):
 def sole_heights(Q):
  XX,WW=fk(root,Q)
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
 y0,y1=sole_heights(q),sole_heights(out)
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
if len(sys.argv)>4:''')
Path('lock_v5.py').write_text(s)
s=Path('batch_v4.py').read_text().replace('lock_v4.py','lock_v5.py').replace('v4-','v5-').replace('-v4.json','-v5.json')
Path('batch_v5.py').write_text(s)
