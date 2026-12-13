from pathlib import Path
s=Path('lock_v5.py').read_text().replace('from support_bound import bounded_offsets','from support_bound import bounded_offsets\nfrom shared_pelvis import needed_lowering,shared_profile')
a=s.index(" for side in ('Left','Right'):",s.index("def adjust("))
d=s.index("  for t,c in enumerate(correction):",a)
e=s.index(" outP,outW=fk(inroot,dst)",d)
s=s[:a]+''' inputs={}; req=[]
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
'''+s[d:e]+s[e:]
s=s.replace('if not locked or np.linalg.norm(c)<1e-7:continue','if not locked or (np.linalg.norm(c)<1e-7 and drop[t]<1e-7):continue')
s=s.replace('hip,kn,ank=pos[[j,k,a],t]; end=','hip,kn,ank=pos[[j,k,a],t]; oldhip=hip.copy();hip[1]-=drop[t];end=')
s=s.replace('pole=kn-hip;','pole=kn-oldhip;')
s=s.replace('A=swing(kn-hip,','A=swing(kn-oldhip,')
s=s.replace('outP,outW=fk(inroot,dst)','outP,outW=fk(shifted_root,dst)')
s=s.replace('return dst,info,(baseP,baseW,outP,outW)','return dst,info,(baseP,baseW,outP,outW),shifted_root,drop,required')
s=s.replace('out,marks,states=adjust(inroot,inq)','out,marks,states,shifted,drop,required=adjust(inroot,inq)')
s=s.replace("return out,marks,report,{'phase_windows'","return out,marks,report,shifted,{'pelvis_max_mm':float(max(drop)*1000),'pelvis_max_step_mm':float(max(np.abs(np.diff(drop)))*1000),'pelvis_max_second_diff_mm':float(max(np.abs(np.diff(drop,n=2)))*1000),'pelvis_need_max_mm':float(max(required)*1000),'phase_windows'")
s=s.replace('out,marks,report,stats=result(root,q)','out,marks,report,shifted,stats=result(root,q)')
s=s.replace("'root':arr(root),","'root':arr(root),'target_root':arr(shifted),")
s=s.replace('def sole_heights(Q):\n  XX,WW=fk(root,Q)','def sole_heights(Q,R0):\n  XX,WW=fk(R0,Q)')
s=s.replace('y0,y1=sole_heights(q),sole_heights(out)','y0,y1=sole_heights(q,root),sole_heights(out,shifted)')
s=s.replace('   c=c*min(1,.09/np.linalg.norm(c))','')
Path('lock_v6.py').write_text(s)
b=Path('batch_v5.py').read_text().replace('lock_v5.py','lock_v6.py').replace('v5-','v6-').replace('-v5.json','-v6.json')
Path('batch_v6.py').write_text(b)
