"""Run in this directory. --run replaces all seven records sequentially."""
import numpy as np,sys,subprocess,os,json,csv
from pathlib import Path
jobs=Path('jobs.txt').read_text().splitlines()
names='Cy Py Vy weak Cd Cm'.split()
data=[]
for i,job in enumerate(jobs):
    args=job.split()
    N,T=int(args[-3]),int(args[-1])
    path=Path(f'job{i}.csv')
    if '--run' in sys.argv:
        out=subprocess.check_output([sys.executable,'pair.py',*args],
            env=dict(os.environ,OPENBLAS_NUM_THREADS='1'),text=True)
        samples=[dict(job=i,**json.loads(s)) for s in out.splitlines()]
        with path.open('w') as f:
            writer=csv.DictWriter(f,list(samples[0]),lineterminator='\n')
            writer.writeheader()
            writer.writerows(samples)
    a=list(csv.DictReader(path.open()))
    assert len(a)==N*T
    for j,r in enumerate(a,1):
        q={k:float(v) for k,v in r.items()}
        assert np.all(np.isfinite(list(q.values()))) and q['j']==j and q['job']==i
        assert q['free']<1e-7 and q['div']<1e-6 and q['rigid']<1e-12
        assert args[-4]!='ale' or q['leakage']<1e-12
        assert abs(q['Cy']-q['Py']-q['Vy'])<1e-12
    data.append(np.array([[float(r[k]) for k in names] for r in a]))
def rms(x):
    return np.sqrt(np.mean(x*x,axis=0))
def describe(label,x):
    cy,p,v,w,cd,cm=x.T
    step=360/len(x)
    print(label,'RMS',*np.round(rms(x),8),'mean',round(cy.mean(),8),
          'min/angle max/angle',round(cy.min(),8),(np.argmin(cy)+1)*step,
          round(cy.max(),8),(np.argmax(cy)+1)*step,
          'surface-weak',round(rms(cy-w),8))
def compare(label,a,b):
    describe(label,a-b)
    print('correlations Cy Py Vy weak',*[round(np.corrcoef(x,y)[0,1],6)
        for x,y in zip(a.T[:4],b.T[:4])])
s,b,sr,br,f,sc,bc=data
x,y=np.split(b-s,2)
reflected=(br-sr)*np.array([-1,-1,-1,-1,1,-1])
coarse=bc-sc
print('columns',names)
for label,m in [('smooth ALE-fixed',s[:192]-f),('first',x),('second',y),
                ('reflected',reflected),('coarse',coarse)]:describe(label,m)
compare('repeat',y,x)
compare('mirror',x,reflected)
compare('time',x[1::2],coarse)
for label,m in [('smooth',s[:192]),('bump',b[:192]),('fixed',f),('pair',x),('repeat pair',y)]:
    cy,p,v,w=m.T[:4]
    print(label,'surface-weak',round(rms(cy-w),8),'Vy and weak-Py',round(rms(v),8),round(rms(w-p),8))
for turn,m in enumerate([x,y],1):
    print('turn',turn,'at 90,180,270,360 degrees',np.round(m[47::48,:4],7))
    print('sign change end angles',1.875*(np.where(np.diff(np.sign(m[:,0])))[0]+2))
print('first sample, same phase next turn',x[0,:4],y[0,:4])
print('rms past first 45 degrees',rms(x[24:]),rms(y[24:]),rms(x[24:]-y[24:]))
print('past 45 correlation',np.corrcoef(x[24:,0],y[24:,0])[0,1])
print('late half RMS',rms(x[96:]),rms(y[96:]))
print('time after 45',rms(x[25::2]-coarse[12:]))
print('weak means',*[a[:,3].mean() for a in (x,reflected,y)])
