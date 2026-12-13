"""Run from shell-ale. Default reads saved samples. --run recomputes all nine jobs."""
import csv,json,sys,subprocess,os
import numpy as np
from pathlib import Path
jobs=Path('jobs.txt').read_text().splitlines()
if '--run' in sys.argv:
    samples=[]
    for i,args in enumerate(jobs):
        raw=subprocess.check_output([sys.executable,'ale.py',*args.split()],
            env=dict(os.environ,OPENBLAS_NUM_THREADS='1'),text=True)
        samples.extend(dict(job=i,**json.loads(s)) for s in raw.splitlines())
    with open('samples.csv','w') as f:
        writer=csv.DictWriter(f,list(samples[0]),lineterminator='\n')
        writer.writeheader()
        writer.writerows(samples)
rows=list(csv.DictReader(open('samples.csv')))
prior=next(a for a in csv.DictReader(open('../shell-local/loads.csv'))
           if (a['level'],a['h'],a['side'])==('1','0.05','1'))
data={}
cols='Cd Cy Cz Cm Py Vy'.split()
for i,args in enumerate(jobs):
    b=args.split()
    height,mode,N=float(b[8]),b[-2],int(b[-1])
    a=[r for r in rows if int(r['job'])==i]
    assert len(a)==(1 if mode=='static' else N)
    def col(k):
        return np.array([float(r[k]) for r in a])
    assert np.all(np.isfinite([col(k) for k in a[0]]))
    assert np.array_equal(col('j'),np.arange(1,len(a)+1))
    phase=col('j')*2*np.pi/N
    theta=phase if mode=='ale' else phase*0
    assert np.max(abs(col('theta')-theta))<1e-12
    assert np.max(abs(col('dt')*.3*N-2*np.pi))<1e-12
    assert np.max(abs(col('Cy')-col('Py')-col('Vy')))<1e-12
    assert max(col('free'))<1e-7 and max(col('div'))<1e-6
    assert max(col('gcl'))<1e-10 and max(col('deterr'))<1e-12
    assert max(col('err'))<1e-11 and col('geom')[-1]<1e-12
    assert max(col('leakage'))<(0.003 if mode=='fixed' else 1e-12)
    for name in ['normal','probe','tip']:
        z=(col(name+'x')+1j*col(name+'y'))*np.exp(-1j*theta)
        assert max(abs(z-z[-1]))<1e-12 and np.ptp(col(name+'z'))<1e-12
        if name=='tip': assert abs(z[-1]-(1+height)*(-1+1j)/np.sqrt(2))<1e-12
    values=np.column_stack([col(k) for k in cols])
    data[mode,N,height]=values
    if mode=='static':
        diff=values[0]-np.array([float(prior[k]) for k in ['Cd','Cy','Cz','Cmz','Py','Vy']])
        print('rest max delta',max(abs(diff)),'du dp',col('du'),col('dp'))
        assert max(abs(diff))<1e-7
assert len(data)==9
def report(label,N,arr):
    print(label,N,'mean Cy, rms Cy, peak |Cy|, rms Cd, rms Cm, rms Py, rms Vy',
          *np.round([arr[:,1].mean(),np.mean(arr[:,1]**2)**.5,
                     np.max(abs(arr[:,1])),*np.mean(arr[:,[0,3,4,5]]**2,axis=0)**.5],8))
series={}
for N in [12,24]:
    a,b,c,d=[data[m,N,h] for m in ('ale','fixed') for h in (.05,0.)]
    for name,v in [('moving',a),('fixed',c),('smooth gap',b-d),('raw gap',a-c),
                   ('moving bump',a-b),('fixed bump',c-d),('interaction',(a-b)-(c-d))]:
        report(name,N,v)
        series[name,N]=v
for name in ['moving','moving bump','interaction','smooth gap']:
    report(name+' fine minus coarse',12,series[name,24][1::2]-series[name,12])
