"""Read JSON lines from wake.py. Keep the previous 16R solution fixed."""
import sys,csv,json
import numpy as np

scale=1/(5*np.pi)
ref=np.array([2.788,1.023,1.764])
spins=(0.,.3,-.3)
d={}
def put(case,s,P,V,T,F,W):
    assert (case,s) not in d
    v=np.r_[P,V,T,F,W]*scale
    assert np.isfinite(v).all() and np.max(abs(v[:3]+v[3:6]-v[9:12]))<1e-9
    if s: assert v[10]*s<0 and v[12]*s<0 and v[14]*s<0 and v[16]*s<0
    d[case,s]=v
def vec(row,cols):
    return [float(row[k]) for k in cols.split()]
old=list(csv.DictReader(open('../shell-domain/forces.csv')))
for s in spins:
    a,b=[next(z for z in old if int(z['R'])==16 and float(z['S'])==s and int(z['mirror'])==1 and z['method']==method) for method in ['full','weak']]
    put('base',s,vec(a,'Px Py Pz'),vec(a,'Vx Vy Vz'),vec(a,'tangent_x tangent_y tangent_z'),vec(a,'Fx Fy Fz Tz'),vec(b,'Fx Fy Fz Tz'))
meta=[]
for line in sys.stdin:
    if not line.strip():continue
    a=json.loads(line)
    R,m,s,w=a['outer'],a['mirror'],a['spin'],a['wake']
    assert (R,m,w) in [(32,1,0),(16,1,1),(16,-1,1)] and s in spins
    assert a['Re']==20 and a['ref']==2 and abs(a['first']-float(old[0]['first']))<1e-13
    assert a['jac_ratio']>0 and a['change']<1e-9 and a['free']<1e-6
    assert a['weak_div']<1e-7 and a['null_free']<1e-7
    key='outer' if R==32 else ('wake' if m==1 else 'mirror')
    P,V,T=[np.array(a[k]) for k in ('pressure','viscous','tangent')]
    put(key,s,P,V,T,np.r_[P+V,a['torque'][2]],a['weak'])
    meta.append([key,s,*[a[k] for k in ('outer','first','cells','unknowns','jac_ratio','iterations','change','free','weak_div','null_free')]])
def write(name,header,rows):
    with open(name+'.csv','w',newline='') as f:
        out=csv.writer(f,lineterminator='\n')
        out.writerow(header.split())
        out.writerows(rows)
labels='P_x P_y P_z V_x V_y V_z shear_x shear_y shear_z Cd Cy Cz Cmz weak_Cd weak_Cy weak_Cz weak_Cmz'
cases=['base','outer','wake','mirror']
assert len(d)==12
sign=np.array([1,-1,1]*3+[1,-1,1,-1]*2)
reflection=max(np.max(abs(d['wake',s]-sign*d['mirror',-s])) for s in spins)
assert reflection<1e-6
write('solver','case S R first cells dofs jac_ratio iterations update free weak_div null_free',meta)
rows=[]
comparison=[]
stats={}
for k in cases:
    z,p,q=[d[k,s] for s in spins]
    e,o=(p+q)/2,(p-q)/2
    for tag,v in zip(('zero','plus','minus','mean','odd'),(z,p,q,e,o)):
        rows.append([k,tag,*v])
    a=z[[9,0,3]]
    diff=a-ref
    cancel=1-abs(diff[1]+diff[2])/(abs(diff[1])+abs(diff[2]))
    comparison.append([k,*a,*(100*diff/ref),*diff,100*cancel,z[6],z[3]-z[6]])
    stats[k]=np.array([z[9],e[9],o[10],o[12],z[13],e[13],o[14],o[16],z[0],z[3],z[6]])
write('components','case spin '+labels,rows)
write('reference','case Cd pressure viscous Cd_pct pressure_pct viscous_pct delta_total delta_p delta_v cancellation_pct shear normal_viscous',comparison)
def pct(x,y):return 100*(x/y-1)
changes=[[k,*pct(stats[k],stats['base'])] for k in cases[1:]]
write('changes','vs_base Cd0 meanCd oddCy oddCm weak_Cd0 weak_meanCd weak_oddCy weak_oddCm P0 V0 shear0',changes)
method=[[k,*pct(stats[k][:4],stats[k][4:8])] for k in cases]
write('methods','surface_vs_weak Cd0 meanCd oddCy oddCm',method)
print('reflection',reflection,'domain',max(abs(v) for v in changes[0][1:9])<=2,
      'components',max(abs(v) for v in comparison[1][5:7])<=2,'methods',max(abs(v) for v in method[1][1:])<=2,file=sys.stderr)
