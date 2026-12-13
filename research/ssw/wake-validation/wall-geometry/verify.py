import csv,itertools,json,sys
import numpy as np

def unit(x):
    return x/np.linalg.norm(x)

def interp(x,phase,n):
    lo = np.floor(x-phase)+phase
    f = x-lo
    v,g = 0.,np.zeros(3)
    for c in itertools.product([0,1], repeat=3):
        w = np.where(c,f,1-f)
        y = lo+c
        v += (y@n)*np.prod(w)
        for i in range(3):
            g[i] += (y@n)*(2*c[i]-1)*w[(i+1)%3]*w[(i+2)%3]
    return v,g

out = csv.writer(sys.stdout,lineterminator='\n')
out.writerow('axis phase sign point_error normal_L2 shear_signed stress_L2'.split())
for k,axis in enumerate([[1,0,0],[0,1,0],[0,0,-1],[1,1,0],[1,-2,3],[-3,4,5]]):
    n = unit(np.array(axis))
    t = unit(np.cross(n,np.eye(3)[np.argmin(abs(n))]))
    for j in range(8):
        phase = (np.array([1,3,5])*j%8+.25)/8
        # Affine signed distance is also the scalar Couette velocity profile.
        val,grad = interp(np.zeros(3),phase,n)
        hit = -val/(grad@n)*n
        m = unit(grad)
        for sign in [-1,1]:
            shear = np.zeros(3)
            for d,w in [(2,6),(3,-8),(4,3)]:
                y = hit+d*m
                assert np.floor(y-phase)@n+phase@n+np.minimum(n,0).sum()>=0
                shear += sign*t*interp(y,phase,n)[0]*w/d
            shear -= m*(m@shear)
            e = np.linalg.norm(shear-sign*t)
            assert max(e,np.linalg.norm(hit),np.linalg.norm(m-n))<1e-12
            out.writerow(['_'.join(map(str,axis)),j,sign,np.linalg.norm(hit),np.linalg.norm(m-n),shear@t,e])

runs = [json.loads(line) for line in sys.stdin if line.strip()]
assert len(runs)==10
assert {(a['D'],a['Re'],a['s']) for a in runs}=={(D,re,s) for D,re in [(8,.1),(12,.1),(12,20),(16,20)] for s in ([0,1] if re<1 else [0,.3,-.3])}
print('@@sphere')
out.writerow('D Re spin source exact_point exact_normal hit_rms_cells normal_rms_deg px vx py vy mz local_rms Fx Fy ME_x ME_y ME_mz error_x_pct error_y_pct error_mz_pct'.split())
for a in runs:
    D,re,s = a['D'],a['Re'],a['s']
    me = np.array(a['me'])[[0,1,3]]
    assert len(a['audit'])==(12 if re<1 else 4)
    for i,(src,p,n,x,u,y,v,t,rms) in enumerate(a['audit']):
        f = np.array([x+u,y+v,t])
        assert np.all(np.isfinite(f))
        if re<1:
            ref = np.array([240,0,0] if s==0 else [0,0,-320])
            assert np.max(abs(f[ref==0]))<1e-7
            if src=='linear' and p and n: assert rms<1e-8
        else:
            ref = me
            if not s: assert abs(y+v)+abs(t)<1e-7
            if s<0:
                b = next(b for b in runs if b['D']==D and b['s']==-s and b['Re']==20)
                _,_,_,X,U,Y,V,T,_ = b['audit'][i]
                assert np.max(abs(f-[X+U,-Y-V,-T]))<1e-7
        err = [100*(a0/b0-1) if abs(b0)>1e-7 else None for a0,b0 in zip(f,ref)]
        out.writerow([D,re,s,src,p,n,0 if p else a['stats'][0],0 if n else a['stats'][1],x,u,y,v,t,rms,*f[:2],*me,*err])
