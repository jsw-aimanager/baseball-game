"""Reproduce with python3 verify.py --run. Default uses the saved runs."""
import csv,sys,os,subprocess,json
import numpy as np
from pathlib import Path
jobs=Path('jobs.txt').read_text().splitlines()
def read(path):
    return list(csv.DictReader(open(path)))
def matrix(rows,keys):
    return np.array([[float(r[k]) for k in keys] for r in rows])
def offset_moment(T,F,body_offset,angles):
    """World moment coefficient at a body-fixed CM. Offset units R."""
    x,y,z=body_offset
    c,s=np.cos(angles),np.sin(angles)
    arm=np.column_stack([c*x-s*y,s*x+c*y,0*angles+z])
    return T-np.cross(arm,F)
def rms(a):
    return np.sqrt(np.mean(a*a,axis=0))
def solve(i,job):
    out=subprocess.check_output([sys.executable,'mirror.py',*job.split()],
        env=dict(os.environ,OPENBLAS_NUM_THREADS='1'),text=True)
    lines=out.splitlines()
    samples=[dict(job=i,**json.loads(s)) for s in lines[1:]]
    with open(f'job{i}.csv','w') as f:
        writer=csv.DictWriter(f,list(samples[0]),lineterminator='\n')
        writer.writeheader()
        writer.writerows(samples)
    return lines[0]
if '--run' in sys.argv:
    Path('mesh.txt').write_text(''.join(solve(i,job)+'\n' for i,job in enumerate(jobs)))
mesh=Path('mesh.txt').read_text().splitlines()
assert len(mesh)==8 and mesh[:2]==mesh[2:4]
assert [int(s.split()[-1]) for s in mesh]==[1032]*4+[1592]*4
D=[]
cols='Fy Py Vy weak Fx Tz'.split()
for i,job in enumerate(jobs):
    rows=read(f'job{i}.csv')
    assert len(rows)==192
    assert np.all(np.isfinite(matrix(rows,list(rows[0]))))
    assert all(int(r['job'])==i and int(r['j'])==j for j,r in enumerate(rows,1))
    assert np.all(matrix(rows,['free','div','shift'])<[1e-7,1e-6,1e-11])
    P,V,T,F,C=[matrix(rows,[key+c for c in 'xyz']) for key in 'PVTFC']
    assert np.max(abs(P+V-F))<1e-12
    mirror,side=map(int,[job.split()[5],job.split()[9]])
    theta=side*np.arange(1,193)*np.pi/96
    test=offset_moment(T,F,[.01,mirror*.02,-.005],theta)
    assert np.max(abs(test-C))<1e-11
    D.append((matrix(rows,cols),np.hstack([P,V,T,F,C])))
S=np.array([1,-1,1])
law=np.r_[S,S,-S,S,-S]
for i in [0,1]:
    err=np.max(abs(D[i][1]-D[i+2][1]*law),axis=0)
    print('mirror max P V T F C',err)
    assert max(err)<1e-9
old=[matrix(read(f'../shell-pair/job{i}.csv')[:192],'Cy Py Vy weak Cd Cm'.split()) for i in range(4)]
assert max(np.max(abs(D[i][0]-old[i])) for i in [0,1])<1e-8
print('order',cols)
sign=np.array([-1,-1,-1,-1,1,-1])
for level,start in [(1,0),(2,4)]:
    plus=D[start+1][0]-D[start][0]
    minus=(old[3]-old[2] if level==1 else D[7][0]-D[6][0])*sign
    resid=plus-minus
    print('level',level)
    for label,x in [('plus',plus),('minus aligned',minus),('residual',resid)]:
        print(label,'mean',np.round(x.mean(axis=0),9),'rms',np.round(rms(x),9))
    print('surface minus weak',rms(plus[:,0]-plus[:,3]),'paired mean',np.mean((plus+minus)/2,axis=0))
    print('90 180 270 360',plus[47::48,:4])
    print('first sign-change samples',(np.where(np.diff(np.sign(plus[:,0])))[0]+2)*1.875)
    if level==1:
        base=plus
    else:
        print('refinement rms',rms(plus-base))
        print('correlation',[np.corrcoef(a,b)[0,1] for a,b in zip(plus.T,base.T)])
        print('mean detectable against reflection RMS?',abs(plus[:,0].mean())>rms(resid[:,0]))
