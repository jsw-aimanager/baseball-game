import csv,json,sys,numpy as np
spins=[0.,.3,-.3]
tags=['zero','plus','minus','mean','odd']
previous=list(csv.DictReader(open('../shell-wall/loads.csv')))
previous_cost=list(csv.DictReader(open('../shell-wall/quality.csv')))
labels=list(previous[0])[2:]
d={(1,s):np.array([float(row[k]) for k in labels]) for s,t in zip(spins,tags)
   for row in previous if row['mesh']=='both' and row['spin']==t}
fields='first cells unknowns jac_ratio cond iterations change weak_div free null_free elapsed cpu rss_kib'.split()
q=[[1,float(row['S']),*[float(row[k]) for k in fields]] for row in previous_cost if row['mesh']=='both']
for line in sys.stdin:
    if not line.strip():continue
    a=json.loads(line)
    k,s=a['rad'],a['spin']
    assert k in (10,11) and s in spins and (k,s) not in d
    assert a['facets']==512 and a['Re']==20 and a['outer']==32 and a['mirror']==1
    assert a['jac_ratio']>0 and a['change']<1e-9 and a['weak_div']<1e-7
    assert a['free']<1e-6 and a['null_free']<1e-7
    p,v,h=[np.array(a[x]) for x in ('pressure','viscous','tangent')]
    d[k,s]=np.r_[p,v,h,p+v,a['torque'][2],a['weak'],a['mp'],a['mv'],a['mt'],v-h,a['mv']-a['mt']]/(5*np.pi)
    q.append([k,s,*[a[x] for x in fields]])
assert len(d)==len(q)==9
def write(name,header,rows):
    with open(name+'.csv','w',newline='') as f:
        out=csv.writer(f,lineterminator='\n')
        out.writerow(header.split())
        out.writerows(rows)
write('quality','case S '+' '.join(fields),q)
records=[]
cost=[]
vals={}
for k in (1,10,11):
    z,p,m=[d[k,s] for s in spins]
    e,o=(p+m)/2,(p-m)/2
    for t,a in zip(tags,[z,p,m,e,o]):
        assert np.isfinite(a).all() and len(a)==len(labels)
        assert np.max(abs(a[:3]+a[3:6]-a[9:12]))<1e-9 and abs(a[12]-a[17]-a[18])<1e-9
        records.append([k,t,*a])
    assert p[10]<0<m[10] and p[12]<0<m[12]
    vals[k]=np.r_[z[[0,3,6,9]],e[9],o[[1,4,7,10,12,18,19]]]
    gaps=100*(np.r_[z[9],e[9],o[10],o[12]]/np.r_[z[13],e[13],o[14],o[16]]-1)
    worst=max(abs(gaps))
    cpu=sum(r[-2] for r in q if r[0]==k)
    if k==1:base=worst
    cost.append([k,cpu,*gaps,worst,1000*(base-worst)/cpu])
write('loads','case spin '+' '.join(labels),records)
write('cost','case cpu_s Cd0_pct meanCd_pct oddCy_pct oddCm_pct worst_abs_pct gain_pp_per_1000_cpu_s',cost)
pairs=[(1,10),(1,11),(10,11)]
changes=[[i,j,*(100*(vals[j]/vals[i]-1))] for i,j in pairs]
write('changes','from to P0 V0 shear0 Cd0 meanCd oddPy oddVy oddShearY oddCy oddCm oddViscCm oddShearCm',changes)
print('gate',max(abs(x) for x in changes[-1][2:])<=2,file=sys.stderr)
