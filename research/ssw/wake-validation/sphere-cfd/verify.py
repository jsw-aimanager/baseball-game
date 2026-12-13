import json,sys,math,csv,statistics
def output(file,head,data):
 with open(file+'.csv','w',newline='') as f:
  w=csv.writer(f,lineterminator='\n')
  w.writerow(head.split())
  for r in data:w.writerow([round(x,10) if isinstance(x,float) else x for x in r])
a=[json.loads(l) for l in sys.stdin if l.strip()]
summary=[];surface=[];history=[]
for D in [8,12,16]:
 z,p,m=[next(v for v in a if v['D']==D and v['s']==s) for s in [0,.3,-.3]]
 for v in [z,p,m]:
  assert v['Re']==20 and v['T']==6 and .8<v['min']<=v['max']<1.2
  s=v['s'];drag,lift,side,torque=v['last']
  assert abs(side)<1e-9 and drag>0
  if s:assert lift*s<0 and torque*s<0
  else:assert max(abs(lift),abs(torque))<1e-9
  for h in v['series']:history.append([D,s,*h])
  for b in v['surface']:
   assert abs(b['sum'][2])<1e-9
   if s:assert b['sum'][1]*s<0 and b['torque']*s<0
   else:assert abs(b['sum'][1])<1e-9
   summary.append([D,s,v['N'],v['steps'],v['seconds'],v['min'],v['max'],b['h'],b['order'],drag,lift,side,torque,*b['p'][:2],*b['v'][:2],*b['sum'][:2],b['torque'],1-b['sum'][0]/drag,1-b['sum'][1]/lift if s else None])
   if b['order']==2 and b['h']==1.5:
    for r in b['rows']:surface.append([D,s,*r])
 for i,j in zip(p['series'],m['series']):
  assert max(abs(i[1]-j[1]),abs(i[2]+j[2]),abs(i[4]+j[4]))<1e-9
 for u,v in zip(p['surface'],m['surface']):
  for k,r in enumerate(u['rows']):
   other=v['rows'][-k%24]
   for i,sg in enumerate([1,1,-1,1,1,-1,1],2):
    assert abs(r[i]-sg*other[i])<1e-8
output('forces','D spin cells steps seconds rho_min rho_max h order ME_x ME_y ME_z ME_torque p_x p_y shear_x shear_y total_x total_y torque drag_deficit lift_deficit',summary)
output('trace','D spin t_end mean_x mean_y mean_z mean_torque',history)
output('ring','D spin azimuth_deg z_over_R Cp shear_x shear_y shear_z wall_x wall_y wall_z',surface)
rate=statistics.median(v['N']*v['steps']/v['seconds'] for v in a if v['D']==16)
budget=[]
for re in [100000,200000]:
 delta=3/math.sqrt(2*re)
 for scale in [1,20]:
  d=math.ceil(scale/delta)
  n=96*d**3
  steps=200*d
  budget.append([re,scale,d,n,n*304/2**30,steps,rate,n*steps/rate/86400,.5+3*.05*d/re])
output('budget','Re samples_per_delta D cells double_buffers_GiB steps_10D rate_cells_per_s days tau',budget)
