import sys,json,csv
runs=[json.loads(l) for l in sys.stdin if l.strip()]
assert len(runs)==14
assert {(a['D'],a['s'],a['curved']) for a in runs}=={(d,s,c) for d in [8,12,16] for s in ([0,.3,-.3] if d==16 else [0,1]) for c in [0,1]}
def write(file,header,rows):
 with open(file+'.csv','w',newline='') as f:
  w=csv.writer(f,lineterminator='\n')
  w.writerow(header.split())
  for row in rows:w.writerow([round(x,12) if isinstance(x,float) else x for x in row])
balance=[];summary=[];parts=[]
for a in runs:
 D,s,L,re,bc=[a.get(k,0) for k in ('D','s','L','Re','exact')]
 me=a['me']
 assert a['mismatch']<1e-6
 k=3 if s and re<1 else 0
 ref=(24/re if not s else -32*s/re) if re<1 else None
 if ref:
  assert me[k]*ref>0

 c=a['curved']
 key=[D,s,L,re,bc,c]
 assert L==4 and (re,bc,a['steps'])==((20,0,1920) if D==16 else (.1,1,18*D**2))
 if c:assert max(abs(v-1) for v in a['geom'][1:])<1e-12
 links,short,m,net,peak,last,delta,res=a['balance']
 assert abs(res)<1e-7 and (c or peak<1e-10)
 assert len(a['surfs'])==(6 if D==8 else 4)
 assert abs(me[2])<1e-7
 if not s:assert abs(me[1])+abs(me[3])<1e-7
 balance.append(key+[links,short,m,net,peak,last,delta,delta-net,1e6*net/m,res])
 if s<0:
  b=next(v for v in runs if v['D']==D and v['s']==-s and v['L']==L and v['curved']==c)
  for i,sgn in [(0,1),(1,-1),(3,-1)]:assert abs(me[i]-sgn*b['me'][i])<1e-7
 summary.append(key+[a['U'],*a['geom'],*me,a['mismatch'],ref,100*(me[k]/ref-1) if ref else None,100*(a['history'][-2][1+k]/me[k]-1)])
 for n,h,o,p,v,q,t,m in a['surfs']:
  def deficit(y,j):return 100*(1-y/me[j]) if abs(me[j])>1e-6 else None
  parts.append(key+[n,h,o,p,v,q,t,m,deficit(p+v,0),deficit(q+t,1),deficit(m,3)])
write('cases','D spin_factor box Re exact_outer curved U_ref R_vol R_min R_mean R_max Fx Fy Fz Mz CV_residual Stokes_ref error_pct prev_delta_pct',summary)
write('parts','D spin_factor box Re exact_outer curved Nz h samples px vx py vy torque x_deficit_pct y_deficit_pct torque_deficit_pct',parts)

write('mass','D spin_factor box Re exact_outer curved links short initial wall_sum wall_peak_abs wall_last domain_change outer_inferred wall_ppm mass_CV_residual',balance)
