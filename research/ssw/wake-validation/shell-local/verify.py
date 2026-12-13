import csv,json,sys,numpy as np
prev=list(csv.DictReader(open('../shell-bump/loads.csv')))
cost=list(csv.DictReader(open('../shell-bump/quality.csv')))
cols=list(prev[0])[4:]
d={}
q=[]
for a in prev:
    if a['layers']=='10' and a['grid']=='1':
        d[0,float(a['h']),int(a['side'])]=np.array([float(a[c]) for c in cols])
fields='cells unknowns facets first jac_ratio cond bernstein_min chord_flips free weak_div iterations change cpu rss_kib pattern'
for line in sys.stdin:
    if not line.strip():continue
    a=json.loads(line)
    k,h,s=a['level'],a['height'],a['side']
    assert (k,h,s) not in d and k in [1,2]
    assert a['rad']==10 and a['Re']==20 and a['spin']==0 and a['mirror']==1 and a['outer']==32
    assert a['change']<1e-9 and a['free']<1e-6 and a['weak_div']<1e-7
    assert a['bernstein_min']>1e-6 and a['jac_ratio']>0 and a['peak']==h
    p,v,t=[np.array(a[c]) for c in ('pressure','viscous','tangent')]
    d[k,h,s]=np.r_[p,v,t,p+v,a['torque'][2],a['weak'],a['mp'],a['mv'],a['mt'],v-t,a['mv']-a['mt']]/(5*np.pi)
    q.append([k,h,s,*[a[c] for c in fields.split()]])
assert len(d)==15
def write(name,header,rows):
    with open(name+'.csv','w',newline='') as f:
        out=csv.writer(f,lineterminator='\n')
        out.writerow(header.split())
        out.writerows(rows)
write('quality','level h side '+fields,q)
write('loads','level h side '+' '.join(cols),[[*key,*z] for key,z in sorted(d.items())])
rows=[]
screen=[]
odd={}
budget=[]
for k in (0,1,2):
    z=d[k,0,1]
    if k:
        qq=[a for a in q if a[0]==k]
        assert len(set(a[-1] for a in qq))==1
        cpu=[a[-3] for a in qq]
        rss=[a[-2] for a in qq]
    else:
        qq=[a for a in cost if a['layers']=='10' and a['grid']=='1']
        cpu=[float(a['cpu']) for a in qq]
        rss=[float(a['rss_kib']) for a in qq]
    assert len(qq)==5
    budget.append([k,sum(cpu),max(rss)/1024])
    for h in (.005,.05):
        p,m=d[k,h,1]-z,d[k,h,-1]-z
        even,o=(p+m)/2,(p-m)/2
        odd[k,h]=o
        for label,x in [('plus',p),('minus',m),('even',even),('odd',o)]:
            assert np.isfinite(x).all() and abs(x[1]+x[4]-x[10])<1e-9
            rows.append([k,h,label,*x])
        floor=max(abs(z[10]),abs(z[14]),abs(even[10]),abs(even[14]),abs(o[10]-o[14]))
        ok=min(abs(o[10]),abs(o[14]))>floor and o[10]*o[14]>0 and p[10]*m[10]<0 and p[14]*m[14]<0
        screen.append([k,h,z[10],z[14],z[10]+even[10],even[10],even[14],o[10],o[14],floor,int(ok)])
write('cost','level cpu_s peak_MiB',budget)
write('screen','level h smooth weak_smooth common_raw common_delta weak_common_delta odd weak_odd floor above_floor',screen)
write('effects','level h kind '+' '.join(cols),rows)
delta=[]
for h in (.005,.05):
    for i,j in [(0,1),(1,2),(0,2)]:
        idx=[1,4,7,10,14,12]
        change=100*(odd[j,h][idx]/odd[i,h][idx]-1)
        delta.append([h,i,j,*change,int(np.max(abs(change[:5]))<=2)])
write('changes','h from to pressure_pct viscous_pct shear_pct total_pct weak_pct torque_pct within_2pct_force',delta)
