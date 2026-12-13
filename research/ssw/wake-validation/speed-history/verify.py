"""Run locally in this folder. --run recomputes the six histories sequentially."""
import csv,sys,os,subprocess,json
import numpy as np
from pathlib import Path
jobs=Path('jobs.txt').read_text().splitlines()
data={}
keys='Cd Wx Px Vx Cy weak Py Vy Cm'.split()
for i,job in enumerate(jobs):
    args=job.split()
    n,direction=int(args[-3]),int(args[-1])
    path=Path(f'job{i}.csv')
    if '--run' in sys.argv:
        out=subprocess.check_output([sys.executable,'ramp.py',*args],
            env=dict(os.environ,OPENBLAS_NUM_THREADS='1'),text=True)
        samples=[dict(job=i,**json.loads(s)) for s in out.splitlines()]
        with path.open('w') as f:
            writer=csv.DictWriter(f,list(samples[0]),lineterminator='\n')
            writer.writeheader()
            writer.writerows(samples)
    a=list(csv.DictReader(path.open()))
    assert len(a)==12*n
    for j,r in enumerate(a,1):
        q={k:float(v) for k,v in r.items()}
        assert np.all(np.isfinite(list(q.values()))) and q['j']==j and q['job']==i
        assert q['free']<1e-7 and q['div']<1e-6 and q['rigid']<1e-12
        assert q['t']==j/n and q['leakage']<.0005
        assert abs(q['Cd']-q['Px']-q['Vx'])<1e-12
        assert abs(q['Cy']-q['Py']-q['Vy'])<1e-12
        if j<=4*n or j>=8*n or direction==0:assert q['U']==1
        if j==6*n:assert abs(q['U']-1-.2*direction)<1e-12
        data[n,direction,j/n]=np.array([q[k] for k in keys])
def gap(n,t):
    return data[n,1,t]-data[n,-1,t]
print('all values normalized at U=1',keys)
for n in [4,8]:
    assert max(abs(gap(n,j/n)).max() for j in range(1,n*4+1))<1e-10
    for t in [8,8.5,9,10,11,12]:
        print(n,t,'deceleration minus acceleration',np.round(gap(n,t),8))
        if n==8:
            for d in [-1,0,1]:
                print('branch',d,'Cd Cy',data[n,d,t][[0,4]])
            print('dt effect',np.round(abs(gap(n,t)-gap(4,t)),8))
