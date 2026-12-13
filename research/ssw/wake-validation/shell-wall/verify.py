"""Audit the four 32R near-wall meshes. Read solver JSONL on stdin."""
import sys,csv,json
import numpy as np
names=['base','surface','layer','both']
spins=[0.,.3,-.3]
scale=4/(20*np.pi)
old=list(csv.DictReader(open('../shell-wake/components.csv')))
d={}
mesh=[]
meta='facets edge_min edge_max first cells unknowns area jac_ratio cond weak_div free null_free iterations change elapsed cpu rss_kib hash'
for line in sys.stdin:
    if not line.strip():continue
    a=json.loads(line)
    t,n,s=a['tang'],a['rad'],a['spin']
    key=names[t+2*n]
    assert (key,s) not in d and s in spins
    assert a['Re']==20 and a['outer']==32 and a['mirror']==1 and a['ref']==2
    assert abs(a['first']-(2**.25-1)/2**n)<1e-12 and a['facets']==128*4**t
    assert abs(a['area']/(4*np.pi)-1)<.001 and a['jac_ratio']>0
    assert a['weak_div']<1e-7 and a['free']<1e-6 and a['null_free']<1e-7 and a['change']<1e-9
    p,v,h=[np.array(a[k]) for k in ('pressure','viscous','tangent')]
    z=scale*np.r_[p,v,h,p+v,a['torque'][2],a['weak'],a['mp'],a['mv'],a['mt'],v-h,a['mv']-a['mt']]
    assert np.isfinite(z).all() and abs(z[12]-z[17]-z[18])<1e-9
    assert abs(a['mp']+a['mt']-a['pt'])<1e-9
    if s:assert all(s*z[i]<0 for i in [10,12,14,16])
    if key=='base':
        row=next(row for row in old if row['case']=='outer' and row['spin']==['zero','plus','minus'][spins.index(s)])
        assert np.max(abs(z[:17]-np.array(list(row.values())[2:],float)))<1e-7
    d[key,s]=z
    mesh.append([key,s,*[a[k] for k in meta.split()]])
assert len(d)==12
def write(name,header,rows):
    with open(name+'.csv','w',newline='') as f:
        out=csv.writer(f,lineterminator='\n')
        out.writerow(header.split())
        out.writerows(rows)
write('quality','mesh S '+meta,mesh)
vectors=[]
stats={}
bench=[]
for k in names:
    z,p,q=[d[k,s] for s in spins]
    e,o=(p+q)/2,(p-q)/2
    for label,f in zip(['zero','plus','minus','mean','odd'],[z,p,q,e,o]):
        vectors.append([k,label,*f])
    stats[k]=np.r_[z[[0,3,6,9]],e[9],o[[1,4,7,10,12,19]],z[13],o[[14,16]]]
    ref=np.array([1.023,1.764,2.788])
    bench.append([k,*(100*(z[[0,3,9]]/ref-1)),z[20],z[10],e[10],e[12],
                  *(100*(np.r_[z[9],o[10],o[12]]/np.r_[z[13],o[14],o[16]]-1))])
write('loads','mesh spin Px Py Pz Vx Vy Vz shear_x shear_y shear_z Cd Cy Cz Cmz weak_Cd weak_Cy weak_Cz weak_Cmz pressure_mz viscous_mz shear_mz normal_x normal_y normal_z normal_mz',vectors)
write('diagnostics','mesh P_ref_pct V_ref_pct Cd_ref_pct normal_x Cy0 meanCy meanCm Cd_vs_weak_pct oddCy_vs_weak_pct oddCm_vs_weak_pct',bench)
rows=[]
for i,j in [(0,1),(0,2),(1,3),(2,3),(0,3)]:
    a,b=names[i],names[j]
    rows.append([a,b,*(100*(stats[b]/stats[a]-1))])
write('changes','from to Px0 Vx0 shear_x0 Cd0 meanCd oddPy oddVy oddShearY oddCy oddCm oddShearMz weakCd0 oddWeakCy oddWeakCm',rows)
