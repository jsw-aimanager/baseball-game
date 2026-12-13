"""Run in this directory. --run rebuilds all five pairs sequentially."""
import numpy as np,sys,subprocess,os,json,csv
from pathlib import Path
jobs=Path('jobs.txt').read_text().splitlines()
old=list(csv.DictReader(open('../shell-ale/samples.csv')))
groups={}
names='Cd Cy Cz Cm Py Vy'.split()
def table(rows):
    return np.array([[float(r[k]) for k in names] for r in rows])
def rms(a):
    return np.sqrt(np.mean(a*a,axis=0))
for i,job in enumerate(jobs):
    args=job.split()
    mode=args[-3]
    N,order=map(int,args[-2:])
    path=Path(f'job{i}.csv')
    if '--run' in sys.argv:
        out=subprocess.check_output([sys.executable,'time_step.py',*args],
            env=dict(os.environ,OPENBLAS_NUM_THREADS='1'),text=True)
        samples=[dict(job=i,**json.loads(s)) for s in out.splitlines()]
        with path.open('w') as f:
            writer=csv.DictWriter(f,list(samples[0]),lineterminator='\n')
            writer.writeheader()
            writer.writerows(samples)
    a=[r for r in csv.DictReader(path.open()) if int(r['job'])==i]
    assert len(a)==N
    for j,r in enumerate(a,1):
        q={k:float(v) for k,v in r.items()}
        assert np.all(np.isfinite(list(q.values()))) and q['j']==j
        assert abs(q['dt']*N*.3-2*np.pi)<1e-12
        assert q['free']<1e-7 and q['div']<1e-6 and q['rigid']<1e-12
        assert q['err']<1e-11 and q['gcl']<1e-10
        assert mode!='ale' or q['leakage']<1e-12
        assert abs(q['Cy']-q['Py']-q['Vy'])<1e-12
    assert q['geom']<1e-12
    A=groups[order,N,mode]=table(a)
    if N==24 and order==1:
        ref=table([r for r in old if int(r['job'])==(3 if mode=='ale' else 4)])
        print('baseline',mode,np.max(abs(A-ref)))
        assert np.max(abs(A-ref))<1e-7
for order,N in [(1,24),(1,48),(2,24),(2,48),(2,96),(2,192)]:
    A,B=[groups[order,N,k] for k in ('ale','fixed')]
    if order==2 and N<=48:
        for k in ('ale','fixed'):
            assert np.allclose(groups[1,N,k][0],groups[2,N,k][0],rtol=0,atol=1e-9)
    gap=A-B
    cy=gap[:,1]
    early,late=np.split(cy,2)
    common=cy[N//24-1::N//24]
    print(order,N,'first last all common signedMean peak Cd Cm Py Vy',
          np.round([rms(early),rms(late),rms(cy),rms(common),cy.mean(),max(abs(cy)),*rms(gap)[[0,3,4,5]]],8),
          'pass',bool(max(rms(cy),rms(late))<=.011903))
    if N>24:
        print('matched refinement Cy rms',*[rms(groups[order,N,k][1::2,1]-groups[order,N//2,k][:,1]) for k in ('ale','fixed')])
