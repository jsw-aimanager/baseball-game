"""Traction audit. Run from this directory with Python 3 and NumPy."""
import csv, itertools, sys
import numpy as np

src = sys.stdin if '-' in sys.argv else open('../curved-wall/parts.csv')
old = [r for r in csv.DictReader(src) if r['Re']=='0.1' and r['curved']==r['exact_outer']=='1']
assert len(old)==20
nu = 1/6
ex, ey, ez = np.eye(3)
grad = np.array([3.,-6.,9.])
zero = np.zeros(3)
targets = dict(constant=np.zeros(9), linear=np.r_[-4*grad/3,zero,zero],
               drag=np.r_[80*ex,160*ex,zero], spin=np.r_[zero,zero,-320*ez])
def field(x):
    r = np.linalg.norm(x,axis=1,keepdims=True)
    assert np.all(r>=R-1e-12)
    b = R/r
    p = np.full_like(r,7.)
    u = np.zeros_like(x)
    if mode=='linear':
        p += (x@grad[:,None])/R
    if mode=='drag':
        p = -1.5*nu*U*R*x[:,:1]/r**3/Q
        u = U*((1-.75*b-.25*b**3)*ex+.75*x[:,:1]*x/r**2*(b**3-b))
    if mode=='spin':
        p *= 0
        u = omega*np.cross(ez,x)*b**3
    return p,u

def sample(x,grid):
    if not grid:
        return field(x)
    # Half-integer node positions. Interpolate mass and momentum before division.
    low = np.floor(x-.5)+.5
    frac = x-low
    rho = np.zeros_like(x[:,:1])
    mom = np.zeros_like(x)
    for corner in itertools.product([0,1],repeat=3):
        p,u = field(low+corner)
        m = (1+3*Q*p)*np.prod(np.where(corner,frac,1-frac),axis=1,keepdims=True)
        rho += m
        mom += m*u
    return (rho-1)/(3*Q),mom/rho

def integrate(stage):
    wall = omega*R*np.cross(ez,n)
    if stage=='surface':
        p = field(R*n)[0]
        t = np.zeros_like(n)
        if mode=='drag':
            t = 1.5*nu*U/(R*Q)*(ex-n*n[:,:1])
        if mode=='spin':
            t = -3*nu/(R*Q)*wall
    else:
        p,t = np.zeros_like(n[:,:1]),np.zeros_like(n)
        for i in range(order):
            d = h+i
            w = np.prod([(h+j)/(j-i) for j in range(order) if i!=j])
            cp,u = sample((R+d)*n,stage=='grid')
            p += w*cp
            t += w*nu/Q*(u-(1+d/R)*wall)/d
        t -= n*np.sum(t*n,axis=1,keepdims=True)
    pressure = -p*n
    return 4*np.mean(np.c_[pressure,t,np.cross(n,pressure+t)],axis=0)

writer = csv.writer(sys.stdout,lineterminator='\n')
writer.writerow('D Nz h samples case stage px py pz vx vy vz mx my mz drag'.split())
def emit(stage,a):
    writer.writerow([D,N,h,order,mode,stage,*[format(x,'.12g') if x is not None else '' for x in [*a,a[0]+a[3]]]])

def invalid(D,N,h):
    z = np.repeat(2*(np.arange(N)+.5)/N-1,2*N)
    p = np.tile(np.arange(2*N)*np.pi/N,N)
    r = np.sqrt(1-z*z)
    low = np.floor((D/2+h)*np.c_[r*np.cos(p),r*np.sin(p),z]-.5)+.5
    bad = np.zeros(len(z),dtype=bool)
    for corner in itertools.product([0,1],repeat=3):
        bad |= np.sum((low+corner)**2,axis=1)<(D/2)**2
    return int(bad.sum())

for d in (8,12,24,48):
    for nz in (24,48):
        assert invalid(d,nz,2)==0
        print(d,nz,invalid(d,nz,1.5),file=sys.stderr)
used = 0
for D in [8,12,24,48]:
    R,U = D/2,.1*nu/D
    Q = U**2/2
    settings = {(24,2.,2),(24,2.,3),(48,2.,3)}
    if D<=12: settings.add((24,1.5,3))
    settings |= {(int(r['Nz']),float(r['h']),int(r['samples'])) for r in old if int(r['D'])==D}
    for N,h,order in sorted(settings):
        z = np.repeat(2*(np.arange(N)+.5)/N-1,2*N)
        phi = np.tile(np.arange(2*N)*np.pi/N,N)
        a = np.sqrt(1-z*z)
        n = np.c_[a*np.cos(phi),a*np.sin(phi),z]
        for mode,ref in targets.items():
            omega = U/R if mode=='spin' else 0.
            emit('exact',ref)
            surf = integrate('surface')
            radial = integrate('radial')
            grid = integrate('grid')
            for stage,v in [('surface',surf),('radial',radial),('grid',grid)]:
                emit(stage,v)
                assert np.isfinite(v).all()
                assert np.max(np.abs(v[ref==0]))<1e-7
                assert np.all(v[ref!=0]*ref[ref!=0]>0)
            # Exact midpoint-rule second moments of the actual angular stencil.
            expected = ref.copy()
            e = 1/(2*N*N)
            expected[:3] *= [1+e,1+e,1-2*e]
            expected[3] *= 1-e/2
            expected[8] *= 1+e
            assert np.max(abs(surf-expected))<1e-9
            if mode in ('linear','constant'):
                assert np.max(abs(grid-surf))<1e-7
                continue
            for r in old:
                if (int(r['D']),int(r['Nz']),float(r['h']),int(r['samples']),int(r['spin_factor']))!=(D,N,h,order,int(mode=='spin')):
                    continue
                px,py,vx,vy,mz = [float(r[k]) for k in ('px','py','vx','vy','torque')]
                assert abs(py)+abs(vy)<1e-7
                assert (px>0 and vx>0 and abs(mz)<1e-7) if mode=='drag' else (mz<0 and abs(px)+abs(vx)<1e-7)
                emit('CFD',[px,py,None,vx,vy,None,None,None,mz])
                used += 1
assert used==len(old)
