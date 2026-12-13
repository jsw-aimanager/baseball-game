import sys, csv, json, math
from pathlib import Path
import numpy as np
runs=[json.loads(line) for line in sys.stdin if line.strip()]
prev=list(csv.DictReader(open('../shell-fem/results.csv')))
sc=4/(20*math.pi)
rows=[]
values={}
for a in runs:
    R,m,s=a['outer'],a['mirror'],a['spin']
    assert a['Re']==20 and a['ref']==2 and abs(a['first']-(2**.25-1))<1e-13
    assert a['weak_div']<1e-7 and a['change']<1e-9 and a['free']<1e-6
    assert a['jac_ratio']>0 and a['null_free']<1e-7
    P,V,T=[np.array(a[k]) for k in ['pressure','viscous','tangent']]
    methods={'full':np.r_[P+V,a['torque'][2]],'tangent':np.r_[P+T,a['pt']],
             'weak':np.array(a['weak']),'laplace':np.array(a['lap'])}
    old=None
    if m==1 and R<=8:
        b=next(b for b in prev if float(b['Rout'])==R and float(b['Re_D'])==20 and float(b['spin'])==s)
        old=max(abs(methods['full'][[0,1,3]]*sc-np.array([float(b[k]) for k in ['err_pct_or_Cd','Cy','Cmz']])))
        assert old<1e-6
    for name,v in methods.items():
        key=(R,m,s,name)
        assert key not in values and np.isfinite(v).all()
        values[key]=sc*v
        rows.append([R,m,s,name,*v,*values[key],*P,*V,*T,a['first'],a['cells'],a['iterations'],a['change'],a['weak_div'],a['free'],a['null_free'],old])
assert len(runs)==12
def write(name,header,data):
    with open(name+'.csv','w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(header.split())
        w.writerows(data)
write('forces','R mirror S method Fx Fy Fz Tz Cd Cy Cz Cmz Px Py Pz Vx Vy Vz tangent_x tangent_y tangent_z first cells iterations update weak_div free null_free previous_full_max_delta',rows)
agg={}
out=[]
for R,m in [(4,1),(4,-1),(8,1),(16,1)]:
    for name in methods:
        z,p,q=[values[R,m,s,name] for s in (0,.3,-.3)]
        even,odd=(p+q)/2,(p-q)/2
        assert z[0]>0 and p[1]<0<q[1] and p[3]<0<q[3]
        agg[R,m,name]=np.array([z[0],even[0],odd[1],odd[3]])
        out.append([R,m,name,*z,*even,*odd])
write('parity','R mirror method Cd0 Cy0 Cz0 Cm0 meanCd meanCy meanCz meanCm oddCd oddCy oddCz oddCm',out)
reflection=max(np.max(abs(values[4,1,s,k]-values[4,-1,-s,k]*[1,-1,1,-1])) for k in methods for s in (0,.3,-.3))
assert reflection<1e-6
checks=[]
for k in ('full','tangent','weak'):
    for r in [4,8]:
        delta=100*(agg[2*r,1,k]/agg[r,1,k]-1)
        checks.append([k+'_'+str(r)+'_to_'+str(2*r),*delta])
for r in (4,8,16):
    for k in ('full','tangent'):
        checks.append([k+'_vs_weak_'+str(r),*(100*(agg[r,1,k]/agg[r,1,'weak']-1))])
write('checks','comparison Cd0_pct meanCd_pct oddCy_pct oddCm_pct',checks)
gate=all(max(abs(x) for x in row[1:])<=2 for row in checks if row[0].endswith('_16'))
print('reflection max',reflection,'gate',gate,file=sys.stderr)
